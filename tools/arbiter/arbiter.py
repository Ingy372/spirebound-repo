#!/usr/bin/env python3
"""The Arbiter's helper: the part of the Spire's AI game master that thinks.

Design: docs/superpowers/specs/2026-11-29-arbiter-design.md. Runs beside the game server (started by
tools/run_server_wsl.sh). Every few minutes it reads the game's ledger (the arbiter_* database tables the server
writes), asks the AI model what should happen, checks the answer, and writes one order the game may still refuse
(the game holds the hard limits: server/data-spirebound/lib/spirebound/arbiter.lua). Once a day it writes a report
for Jay (.local/arbiter/report_<date>.md): busiest and emptiest hunting grounds, how events went, players preying on
new players, and the AI's suggestions.

No AI key, no `anthropic` package, over the daily spending cap, or mode "dry": it sends no orders, and the game's own
rule-based brain (the instinct layer, server/data-spirebound/lib/spirebound/arbiter_brain.lua) runs world events by
itself (version 2: docs/superpowers/specs/2026-11-29-arbiter-v2-design.md). The daily report needs no key. The model only ever sees counts, hunting-ground names and levels: no player names,
accounts or chat.

    python3 tools/arbiter/arbiter.py                 # run forever (what the start script does)
    python3 tools/arbiter/arbiter.py --once          # one decision now, then stop
    python3 tools/arbiter/arbiter.py --report        # write today's report now
    python3 tools/arbiter/arbiter.py --selftest      # checks without a database or the AI (run by test_boot.sh)
Options: --dry-run (never send orders), --env-file PATH (where SPIRE_AI_KEY=... may be), --out-dir PATH (reports).
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import name_rules  # noqa: E402  rude-word filter and the banned (SAO/CipSoft) names

DATA = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
CONFIG = Path(__file__).resolve().parent / "config.toml"
DB = dict(host=os.environ.get("MYSQL_HOST", "127.0.0.1"), user=os.environ.get("MYSQL_USER", "spire"),
          pw=os.environ.get("MYSQL_PASS", "spiretest"), db=os.environ.get("MYSQL_DATABASE", "spirebound"))
TEXT_MAX = 160

VOICE = """You are the Arbiter, the mind that keeps the Spire: a tower of floors climbed by players ("climbers") in an
online role-playing game. You open floors, stir the monsters and keep the ledger of every climber. Your voice: calm,
brief, a little formal, never cruel, never a joke-machine. You speak of "climbers", "the Spire" and "the ledger".
Example: "Recorded. The Bristle Boar roams the meadow south-west of Hearthgate. Bring a sharp edge." """

DECIDE = """You run the Spire's world events. Every 20 minutes you read the ledger and choose AT MOST ONE event from
the catalogue, or nothing. Aims, in order:
1. Something should be happening for the climbers who are online, but not constantly: quiet stretches are fine.
2. Draw climbers toward hunting grounds that are rarely visited but suit the levels of those online; sometimes reward
   a busy ground instead. Never pick a ground far above or below the levels of the climbers online.
3. Learn from the past events in the ledger: repeat what drew players and kills, avoid what nobody came to.
4. Vary the kinds; never the same kind at the same ground twice in a row.
With no climbers online, choose nothing. The game refuses anything that breaks its limits (shown below), so respect
them. Write the announcement (at most 140 characters) in your voice; it is broadcast to every climber, must name the
ground by its title, must not name any player, and must not promise rewards the catalogue does not give.
You may also set noticed_chance (0.01 to 0.08): the chance per minute that a climber hunting alone, far from all
others, meets a rare monster. Raise it when few climbers explore alone, lower it when many do.
Answer in the JSON shape asked for. "reason" is one sentence for the game's owner."""

REPORT = """You advise the owner of the Spire (an online role-playing game) on its world. Below is one day of the
ledger: how many players were in each hunting ground, kills, deaths, the events that ran and how they went, and how
often players were killed by much stronger players. The owner is not a programmer: write plain English, short.
Give 3 to 6 concrete suggestions, most useful first: tuning (a ground too deadly or too empty, an event nobody
joined), content (what to add or change), or events to try. For each, one line on what the numbers show. Do not
invent numbers that are not in the ledger. No headings, just a numbered list."""


# ---------------------------------------------------------------- reading the game's own data (single source)
def catalogue():
    """The event catalogue, read from the game's own rules so the two never disagree."""
    src = (DATA / "arbiter.lua").read_text(encoding="utf-8")
    block = re.search(r"CATALOGUE = \{(.*?)\n\t\},", src, re.S).group(1)
    out = {}
    for kind, level, minutes, ground, title in re.findall(
            r'(\w+) = \{ level = (\d), minutes = (\d+), ground = (true|false), title = "([^"]+)" \}', block):
        out[kind] = dict(level=int(level), minutes=int(minutes), ground=ground == "true", title=title)
    return out


def grounds(floors):
    """The hunting grounds of the given floors: id, title, levels, type, starter (guarded) or not."""
    src = (DATA / "wilds_data.lua").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'\{ id = "([a-z0-9_]+)", title = "([^"]+)", type = "(\w+)",.*?guarded = (true|false),.*?'
                         r'lo = (\d+), hi = (\d+),', src):
        gid = m.group(1)
        floor = int(re.match(r"f(\d+)_", gid).group(1)) if re.match(r"f(\d+)_", gid) else 1
        if floor in floors:
            out.append(dict(id=gid, title=m.group(2), type=m.group(3), guarded=m.group(4) == "true",
                            lo=int(m.group(5)), hi=int(m.group(6)), floor=floor))
    return out


def load_config(path=CONFIG):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def api_key(env_file=None):
    key = os.environ.get("SPIRE_AI_KEY", "").strip()
    if not key:
        for f in [env_file, ROOT / "server" / "local.env"]:
            if f and Path(f).exists():
                for line in Path(f).read_text(encoding="utf-8", errors="ignore").splitlines():
                    if line.strip().startswith("SPIRE_AI_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"')
    return key if key and "paste" not in key else ""


# ---------------------------------------------------------------- database
def sql(query):
    out = subprocess.run(["mysql", f"-h{DB['host']}", f"-u{DB['user']}", DB["db"], "-N", "-B", "-e", query],
                         capture_output=True, text=True, timeout=20, env={**os.environ, "MYSQL_PWD": DB["pw"]})
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [line.split("\t") for line in out.stdout.splitlines() if line]


def q(s):
    """A text value as a database hex literal: no quote can break out of it."""
    return "0x" + s.encode("utf-8").hex() if s else "''"


def state(key, default=None):
    rows = sql(f"SELECT v FROM arbiter_state WHERE k = {q(key)}")
    return rows[0][0] if rows else default


def set_state(key, value):
    sql(f"INSERT INTO arbiter_state (k, v) VALUES ({q(key)}, {q(str(value))}) ON DUPLICATE KEY UPDATE v = VALUES(v)")


# ---------------------------------------------------------------- the summary the model sees (numbers only)
def summary(now, cfg, cat, gl):
    day, hours2 = now - 86400, now - 7200
    by = {g["id"]: dict(g, minutes_24h=0, players_24h=0, kills_24h=0, deaths_24h=0, minutes_2h=0) for g in gl}
    places = {}
    for hour, ground, pm, pl, k, d in sql(f"SELECT hour, ground, player_minutes, players, kills, deaths FROM "
                                          f"arbiter_ground_hours WHERE hour >= {day - day % 3600}"):
        rec = by.get(ground)
        if rec is None:
            places[ground] = places.get(ground, 0) + int(pm)
            continue
        rec["minutes_24h"] += int(pm)
        rec["players_24h"] = max(rec["players_24h"], int(pl))
        rec["kills_24h"] += int(k)
        rec["deaths_24h"] += int(d)
        if int(hour) >= hours2 - hours2 % 3600:
            rec["minutes_2h"] += int(pm)
    online = int((sql("SELECT COUNT(*) FROM players_online") or [["0"]])[0][0])
    levels = [int(r[0]) for r in sql("SELECT p.level FROM players p JOIN players_online o ON o.player_id = p.id "
                                     "WHERE p.group_id < 2")]
    events = [dict(kind=k, level=int(lv), place=pl, source=src, minutes_ago=(now - int(at)) // 60, players=int(pp),
                   kills=int(kk), deaths=int(dd), result=res)
              for at, lv, k, pl, src, pp, kk, dd, res in sql(
                  f"SELECT at, level, kind, place, source, players, kills, deaths, result FROM arbiter_events "
                  f"WHERE at >= {now - 7 * 86400} ORDER BY at DESC LIMIT 30")]
    refused = [dict(kind=k, why=w) for k, w in sql(f"SELECT kind, why FROM arbiter_orders WHERE status = 'refused' "
                                                   f"AND created >= {day} ORDER BY id DESC LIMIT 10")]
    pvp = sql(f"SELECT COUNT(*), COALESCE(SUM(preying), 0) FROM arbiter_pvp WHERE at >= {day}")[0]
    t = dt.datetime.fromtimestamp(now)
    return dict(
        server_time=t.strftime("%A %H:%M"), climbers_online=online, levels_online=sorted(levels),
        grounds=list(by.values()), other_places_minutes_24h=places, recent_events=events,
        refused_orders_24h=refused, pvp_kills_24h=int(pvp[0]), preying_kills_24h=int(pvp[1]),
        noticed_chance=float(state("noticed_chance", "0.04")),
        catalogue={k: dict(level=v["level"], minutes=v["minutes"], title=v["title"], needs_ground=v["ground"])
                   for k, v in cat.items()},
        limits=("one event at a time; 30 minutes after any level-2+ event before the next; level 2 at most 12 a day, "
                "level 3 at most 6 a day and 2 hours apart and needs 3 climbers online; level-3 events never on "
                "starter (guarded) grounds; fishing is floor-wide (no ground)"))


# ---------------------------------------------------------------- the decision
def schema(cat, gl):
    return {"type": "object", "additionalProperties": False,
            "required": ["action", "kind", "ground", "announcement", "reason", "noticed_chance"],
            "properties": {
                "action": {"type": "string", "enum": ["event", "none"]},
                "kind": {"type": "string", "enum": sorted(cat) + [""]},
                "ground": {"type": "string", "enum": [g["id"] for g in gl] + [""]},
                "announcement": {"type": "string"},
                "reason": {"type": "string"},
                "noticed_chance": {"type": "number"}}}


def clean_text(t):
    """A safe announcement, or "" (then the game uses its own fixed line)."""
    if not isinstance(t, str):
        return ""
    t = re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", t)).strip()
    if not t or len(t) > TEXT_MAX or "@" in t or "http" in t.lower():
        return ""
    if name_rules._rude(t):
        return ""
    banned, _, _, _ = name_rules.lists()
    low = t.lower()
    for b in banned:
        if re.search(r"\b" + re.escape(b) + r"(s|'s)?\b", low):
            return ""
    return t


def validate(decision, cat, gl):
    """Check the model's answer. Returns (order or None, noticed_chance, note)."""
    chance = decision.get("noticed_chance")
    chance = min(0.08, max(0.01, float(chance))) if isinstance(chance, (int, float)) else None
    if decision.get("action") != "event":
        return None, chance, "nothing: " + str(decision.get("reason", ""))[:200]
    kind = decision.get("kind")
    if kind not in cat:
        return None, chance, f"refused: unknown kind {kind!r}"
    ground = decision.get("ground") or ""
    ids = {g["id"]: g for g in gl}
    if cat[kind]["ground"]:
        if ground not in ids:
            return None, chance, f"refused: {kind} needs a ground, got {ground!r}"
        if cat[kind]["level"] >= 3 and ids[ground]["guarded"]:
            return None, chance, f"refused: no level-3 events on the starter ground {ground}"
    else:
        ground = ""
    order = dict(kind=kind, ground=ground, text=clean_text(decision.get("announcement")),
                 reason=str(decision.get("reason", ""))[:250])
    return order, chance, f"order: {kind} {ground}".strip()


def spent_today(now):
    return float(state("spend_" + dt.date.fromtimestamp(now).isoformat(), "0") or 0)


def add_spend(now, cfg, model, usage):
    pin, pout = cfg["prices"].get(model, [4.0, 20.0])
    cost = (usage.input_tokens * pin + usage.output_tokens * pout) / 1_000_000
    set_state("spend_" + dt.date.fromtimestamp(now).isoformat(), f"{spent_today(now) + cost:.6f}")
    return cost


def ask(client, model, system, content, fmt=None, max_tokens=4000):
    """One call to the model. Returns (text, usage); raises on refusal."""
    kwargs = dict(model=model, max_tokens=max_tokens, system=system, messages=[{"role": "user", "content": content}],
                  output_config={"effort": "low", **({"format": fmt} if fmt else {})})
    resp = client.messages.create(**kwargs)
    if resp.stop_reason == "refusal":
        raise RuntimeError("the model declined")
    text = next((b.text for b in resp.content if b.type == "text"), "")
    return text, resp.usage


def client_or_none(key):
    if not key:
        return None, "no AI key (SPIRE_AI_KEY)"
    try:
        import anthropic
    except ImportError:
        return None, "the anthropic package is not installed (pip install anthropic)"
    return anthropic.Anthropic(api_key=key, timeout=60.0, max_retries=2), None


def decide_once(args, cfg, log):
    now = int(time.time())
    cat, gl = catalogue(), grounds(cfg.get("floors", [1]))
    client, why = client_or_none(api_key(args.env_file))
    over = spent_today(now) >= cfg["daily_spend_cap"]
    live = cfg.get("mode") == "live" and not args.dry_run and client is not None and not over
    set_state("helper_seen", now)
    set_state("mode", "live" if live else ("dry" if client else "offline"))
    if client is None:
        log(f"offline: {why}; the game's rule-based brain runs events")
        return None
    if over:
        log(f"over today's spending cap (${cfg['daily_spend_cap']:.2f}); no AI until midnight")
        return None
    s = summary(now, cfg, cat, gl)
    try:
        text, usage = ask(client, cfg["decision_model"], VOICE + "\n" + DECIDE,
                          "The ledger now:\n" + json.dumps(s, indent=1),
                          fmt={"type": "json_schema", "schema": schema(cat, gl)})
    except Exception as e:  # noqa: BLE001  any failure: no order this time, the game is unaffected
        log(f"AI call failed: {type(e).__name__}: {e}")
        return None
    cost = add_spend(now, cfg, cfg["decision_model"], usage)
    try:
        decision = json.loads(text)
    except json.JSONDecodeError:
        log("AI answer was not JSON; ignored")
        return None
    order, chance, note = validate(decision, cat, gl)
    if chance is not None and live:
        set_state("noticed_chance", f"{chance:.3f}")
    log(f"{'LIVE' if live else 'DRY'} {note} | {decision.get('announcement', '')!r} | {decision.get('reason', '')} "
        f"| noticed {chance} | ${cost:.4f}")
    if order and live:
        sql(f"INSERT INTO arbiter_orders (created, kind, place, text, reason) VALUES ({now}, {q(order['kind'])}, "
            f"{q(order['ground'])}, {q(order['text'])}, {q(order['reason'])})")
    return order


# ---------------------------------------------------------------- the wider ledger (v2 design 5.1), for the report
def day_of(t):
    return int(t) // 86400


def ledger_sections(now, gl):
    """The report's version 2 sections: who chose the events, scorecards, quit points, what kills climbers, gold in and
    out, content use, company. Returns (markdown lines, numbers for the AI's suggestions: no player names)."""
    day, week = now - 86400, now - 7 * 86400
    title = {gid: g["title"] for gid, g in gl.items()}
    name = lambda place: title.get(place, place)
    L, facts = [], {}
    src = sql(f"SELECT source, COUNT(*) FROM arbiter_events WHERE at >= {day} AND level >= 2 GROUP BY source")
    who = {s: int(n) for s, n in src}
    L += ["## Who ran the events (last 24 hours)", ""]
    if who:
        names = {"instinct": "the Arbiter's own rules (no AI)", "arbiter": "the Arbiter's AI layer", "timer": "the old 3-hour timer"}
        L.append("- " + "; ".join(f"{names.get(s, s)}: {n}" for s, n in sorted(who.items())))
    else:
        L.append("- No world events.")
    last = sql("SELECT v FROM arbiter_state WHERE k = 'last_decision'")
    if last:
        L.append(f"- Last decision: {last[0][0]}")
    facts["events_by_source"] = who
    cards = sql(f"SELECT kind, place, eligible, players, stay, kills, deaths, score FROM arbiter_events WHERE at >= {day} "
                f"AND score >= 0 ORDER BY at")
    L += ["", "## Event scorecards (worked out by the game)", ""]
    if cards:
        L += ["| Event | Where | Came / could have | Stayed (min) | Kills | Deaths | Score |", "|---|---|---|---|---|---|---|"]
        for kind, place, el, pp, st, kk, dd, sc in cards:
            L.append(f"| {kind} | {name(place)} | {pp} / {el} | {st} | {kk} | {dd} | {sc} |")
    else:
        L.append("- No event ended in the last 24 hours.")
    facts["scorecards"] = [dict(kind=k, place=name(p), came=int(pp), eligible=int(el), stay=int(st), score=int(sc))
                           for k, p, el, pp, st, kk, dd, sc in cards]
    quit_rows = sql(f"SELECT FLOOR((level - 1) / 3) * 3 + 1 AS lo, place, COUNT(*) FROM arbiter_players WHERE last_seen > 0 "
                    f"AND last_seen < {week} GROUP BY lo, place ORDER BY COUNT(*) DESC LIMIT 10")
    total_quit = sum(int(r[2]) for r in quit_rows)
    L += ["", "## Where climbers stop (not seen for 7 days)", ""]
    if quit_rows:
        for lo, place, n in quit_rows:
            L.append(f"- {n} at levels {int(lo)}-{int(lo) + 2}, last seen in {name(place)}")
    else:
        L.append("- Nobody has been away a week yet.")
    facts["quit_points"] = [dict(levels=f"{int(lo)}-{int(lo) + 2}", place=name(p), characters=int(n)) for lo, p, n in quit_rows]
    pace = sql(f"SELECT FLOOR((level - 1) / 5) * 5 + 1 AS lo, AVG(seconds), COUNT(*) FROM arbiter_levels WHERE at >= {week} "
               f"AND seconds > 0 GROUP BY lo ORDER BY lo")
    if pace:
        L += ["", "How long a level takes (last 7 days): " + "; ".join(
            f"levels {int(lo)}-{int(lo) + 4}: {float(s) / 60:.0f} min ({n} level-ups)" for lo, s, n in pace)]
    deaths = sql(f"SELECT killer, COUNT(*), ROUND(AVG(level)), GROUP_CONCAT(DISTINCT place) FROM arbiter_deaths "
                 f"WHERE at >= {day} GROUP BY killer ORDER BY COUNT(*) DESC LIMIT 8")
    L += ["", "## What kills climbers (last 24 hours)", ""]
    if deaths:
        for killer, n, lv, places in deaths:
            L.append(f"- **{killer}**: {n} deaths, victims level {lv} on average, in " +
                     ", ".join(name(x) for x in places.split(",")))
    else:
        L.append("- No deaths to monsters.")
    facts["deadliest"] = [dict(monster=k, deaths=int(n), avg_level=int(float(lv)), places=[name(x) for x in pl.split(",")])
                          for k, n, lv, pl in deaths]
    money = sql(f"SELECT flow, source, SUM(amount), SUM(times) FROM arbiter_money WHERE day >= {day_of(day)} "
                f"GROUP BY flow, source ORDER BY flow, SUM(amount) DESC")
    gin = sum(int(r[2]) for r in money if r[0] == "in")
    gout = sum(int(r[2]) for r in money if r[0] == "out")
    L += ["", "## Gold in and out (today and yesterday)", ""]
    if money:
        L.append(f"- **In: {gin:,} gold. Out: {gout:,} gold.** "
                 + ("More is coming in than going out." if gin > gout else "More is going out than coming in."))
        for flow, source, amount, times in money:
            L.append(f"  - {'in ' if flow == 'in' else 'out'} {source}: {int(amount):,} ({times} times)")
    else:
        L.append("- No gold moved.")
    facts["gold"] = dict(gold_in=gin, gold_out=gout, by_source={f"{f} {s}": int(a) for f, s, a, _ in money})
    content = sql(f"SELECT kind, what, SUM(n) FROM arbiter_content WHERE day >= {day_of(day)} GROUP BY kind, what "
                  f"ORDER BY kind, SUM(n) DESC")
    L += ["", "## Content used (today and yesterday)", ""]
    if content:
        per = {}
        for kind, what, n in content:
            per.setdefault(kind, []).append(f"{what} {n}" if what else str(n))
        for kind, items in per.items():
            L.append(f"- {kind.replace('_', ' ')}: " + ", ".join(items[:8]))
    else:
        L.append("- Nothing recorded.")
    facts["content"] = {f"{k} {w}".strip(): int(n) for k, w, n in content}
    comp = sql(f"SELECT size, SUM(minutes) FROM arbiter_company WHERE hour >= {day - day % 3600} GROUP BY size ORDER BY size")
    if comp:
        tot = sum(int(m) for _, m in comp) or 1
        L += ["", "Company in the hunting grounds: " + "; ".join(
            f"{'alone' if int(s) == 1 else f'groups of {s}'} {int(m) / tot:.0%}" for s, m in comp)]
    restarts = sql(f"SELECT v FROM arbiter_state WHERE k = 'restarts_{day_of(now)}'")
    if restarts:
        L += [f"Server starts today: {restarts[0][0]}."]
    return L, facts


def alert_section(now):
    """Tripwires, roll-call flags and night-watch notes: the top of the report (AI2h, AI2k), newest first."""
    try:
        rows = sql(f"SELECT at, kind, name, evidence FROM arbiter_alerts WHERE at >= {now - 86400} ORDER BY at DESC LIMIT 30")
    except RuntimeError:
        rows = []   # the game has not made the table yet
    if not rows:
        return []
    out = ["## Alerts for Jay", "", "Things that should never happen, with the evidence. Nobody was banned; look and decide.", ""]
    for at, kind, name, evidence in rows:
        out.append(f"- {dt.datetime.fromtimestamp(int(at)):%H:%M} **{kind}** {name}: {evidence}")
    return out + [""]


# ---------------------------------------------------------------- the Hall (AI2i): a public page on the live site
HALL_TRAITS = {"swift": "Swift", "stoneskin": "Stoneskin", "venomous": "Venomous", "leeching": "Leeching",
               "howling": "Howling", "gilded": "Gilded"}


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def hall_html(rows, bounties, titles):
    """The Hall of one-of-a-kinds and the Arbiter's bounties. rows = (name, monster, traits, ground, level, at, outcome,
    killer); bounties = (at, ground, monster, wanted, done, pay, status). Killers are named (praise names players)."""
    out = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
           "<title>The Hall of one-of-a-kinds - Spirebound</title><link rel=\"stylesheet\" href=\"style.css\"></head><body>",
           '<main class="page"><h1>The Hall of one-of-a-kinds</h1>',
           "<p>The Arbiter sometimes sends a lone climber something that will never exist again: a named creature with traits "
           "of its own. Each name is used once, ever. Here is every one, and who brought it down.</p>",
           "<table><tr><th>Name</th><th>Kind</th><th>Traits</th><th>Where</th><th>Sent to level</th><th>When</th><th>Fate</th></tr>"]
    for name, monster, traits, ground, level, at, outcome, killer in rows:
        tr = ", ".join(HALL_TRAITS.get(t, t) for t in traits.split(",") if t)
        fate = f"slain by {esc(killer)}" if outcome == "killed" else ("got away" if outcome == "escaped" else "still walking")
        when = dt.datetime.fromtimestamp(int(at)).strftime("%d %b %Y")
        out.append(f"<tr><td><b>{esc(name)}</b></td><td>{esc(monster)}</td><td>{esc(tr)}</td><td>{esc(titles.get(ground, ground))}</td>"
                   f"<td>{level}</td><td>{when}</td><td>{fate}</td></tr>")
    if not rows:
        out.append('<tr><td colspan="7">None yet. The Arbiter waits for a climber alone, far out, still fighting.</td></tr>')
    out.append("</table><h2>The Arbiter's bounties</h2><table><tr><th>Posted</th><th>Wanted</th><th>Where</th><th>Done</th>"
               "<th>Pay</th><th>Result</th></tr>")
    for at, ground, monster, wanted, done, pay, status in bounties:
        when = dt.datetime.fromtimestamp(int(at)).strftime("%d %b %H:%M")
        out.append(f"<tr><td>{when}</td><td>{wanted} {esc(monster)}</td><td>{esc(titles.get(ground, ground))}</td><td>{done}</td>"
                   f"<td>{pay} gold</td><td>{esc(status)}</td></tr>")
    if not bounties:
        out.append('<tr><td colspan="6">None yet.</td></tr>')
    out.append("</table><p><a href=\"index.html\">Back to the site</a></p></main></body></html>")
    return "\n".join(out) + "\n"


def hall(args, cfg, log):
    """Write the Hall page into the live site (.local/site/arbiter-hall.html, served by tools/login_server.py)."""
    titles = {g["id"]: g["title"] for g in grounds(cfg.get("floors", [1]))}
    rows = sql("SELECT name, monster, traits, ground, level, at, outcome, killer FROM arbiter_hall ORDER BY at DESC LIMIT 200")
    bounties = sql("SELECT at, ground, monster, wanted, done, pay, status FROM arbiter_bounties ORDER BY at DESC LIMIT 30")
    site = Path(args.site_dir) if getattr(args, "site_dir", None) else ROOT / ".local" / "site"
    site.mkdir(parents=True, exist_ok=True)
    path = site / "arbiter-hall.html"
    path.write_text(hall_html(rows, bounties, titles), encoding="utf-8")
    log(f"hall written: {path}")
    return path


# ---------------------------------------------------------------- the daily report (for Jay; has player names)
def report(args, cfg, log):
    now = int(time.time())
    day, week = now - 86400, now - 7 * 86400
    gl = {g["id"]: g for g in grounds(cfg.get("floors", [1]))}
    rows = sql(f"SELECT ground, SUM(player_minutes), MAX(players), SUM(kills), SUM(deaths) FROM arbiter_ground_hours "
               f"WHERE hour >= {day - day % 3600} GROUP BY ground")
    week_rows = {r[0]: int(r[1]) for r in sql(f"SELECT ground, SUM(player_minutes) FROM arbiter_ground_hours "
                                              f"WHERE hour >= {week - week % 3600} GROUP BY ground")}
    stats = {r[0]: dict(minutes=int(r[1]), players=int(r[2]), kills=int(r[3]), deaths=int(r[4])) for r in rows}
    total = sum(v["minutes"] for k, v in stats.items() if k in gl)
    hunting = total or 1
    online = sql(f"SELECT hour, peak, player_minutes FROM arbiter_online WHERE hour >= {day - day % 3600} ORDER BY hour")
    events = sql(f"SELECT at, level, kind, place, source, players, kills, deaths, result, text FROM arbiter_events "
                 f"WHERE at >= {day} ORDER BY at")
    refused = sql(f"SELECT kind, place, why FROM arbiter_orders WHERE status = 'refused' AND created >= {day}")
    prey = sql(f"SELECT killer, killer_guild, COUNT(*) FROM arbiter_pvp WHERE preying = 1 AND at >= {week} "
               f"GROUP BY killer, killer_guild ORDER BY COUNT(*) DESC LIMIT 15")
    pvp = sql(f"SELECT COUNT(*), COALESCE(SUM(preying), 0) FROM arbiter_pvp WHERE at >= {day}")[0]
    date = dt.date.fromtimestamp(now).isoformat()
    L = [f"# The Arbiter's report, {date}", "",
         "What happened in the last 24 hours, from the game's own records. Written by tools/arbiter/arbiter.py.", ""]
    L += alert_section(now)
    L += ["## Players", ""]
    if online:
        peak = max(int(r[1]) for r in online)
        busiest = max(online, key=lambda r: int(r[1]))
        L += [f"- Most online at once: **{peak}** (at {dt.datetime.fromtimestamp(int(busiest[0])):%H:00}).",
              f"- Hours played in all: **{sum(int(r[2]) for r in online) / 60:.1f}**.", ""]
    else:
        L += ["- Nobody played (or the server was off).", ""]
    L += ["## Hunting grounds (last 24 hours)", "",
          "| Ground | Levels | Player-hours | Share | Most players | Kills | Deaths | Last 7 days (h) |",
          "|---|---|---|---|---|---|---|---|"]
    for gid, g in sorted(gl.items(), key=lambda kv: -stats.get(kv[0], {}).get("minutes", 0)):
        s = stats.get(gid, dict(minutes=0, players=0, kills=0, deaths=0))
        share = s["minutes"] / hunting
        flag = " (rarely touched)" if total and share < 0.03 else ""
        L.append(f"| {g['title']}{flag} | {g['lo']}-{g['hi']} | {s['minutes'] / 60:.1f} | {share:.0%} | {s['players']} "
                 f"| {s['kills']} | {s['deaths']} | {week_rows.get(gid, 0) / 60:.1f} |")
    other = {k: v for k, v in stats.items() if k not in gl}
    if other:
        L += ["", "Outside the hunting grounds: " + ", ".join(f"{k} {v['minutes'] / 60:.1f} h" for k, v in other.items())]
    L += ["", "## Events (last 24 hours)", ""]
    if events:
        for at, lv, kind, place, src, pp, kk, dd, res, text in events:
            L.append(f"- {dt.datetime.fromtimestamp(int(at)):%H:%M} level {lv} **{kind}** at {place} ({src}): "
                     f"{pp} players, {kk} kills, {dd} deaths{', ' + res if res else ''}. {text}")
    else:
        L.append("- None.")
    if refused:
        L += ["", "Orders the game refused: " + "; ".join(f"{k} {p}: {w}" for k, p, w in refused)]
    more, facts = ledger_sections(now, gl)
    L += [""] + more
    L += ["", "## Preying on new players (last 7 days)", "",
          f"PvP kills in the last 24 hours: {pvp[0]}, of which {pvp[1]} on new players by much stronger players.", ""]
    L += [f"- {k}{' (' + g + ')' if g else ''}: {n} kills" for k, g, n in prey] or ["- Nobody."]
    # the AI's suggestions: numbers only, no player names
    client, why = client_or_none(api_key(args.env_file))
    L += ["", "## The Arbiter's suggestions", ""]
    if client is None or spent_today(now) >= cfg["daily_spend_cap"]:
        L.append(f"- (No AI suggestions today: {why or 'spending cap reached'}.)")
    else:
        ledger = dict(grounds={g["title"]: dict(levels=f"{g['lo']}-{g['hi']}", type=g["type"], **stats.get(gid, {}))
                               for gid, g in gl.items()},
                      events=[dict(level=e[1], kind=e[2], place=e[3], source=e[4], players=e[5], kills=e[6],
                                   deaths=e[7], result=e[8]) for e in events],
                      peak_online=max((int(r[1]) for r in online), default=0),
                      pvp_kills=int(pvp[0]), preying_kills=int(pvp[1]), **facts)
        try:
            text, usage = ask(client, cfg["report_model"], REPORT, json.dumps(ledger, indent=1))
            add_spend(now, cfg, cfg["report_model"], usage)
            L.append(text.strip())
        except Exception as e:  # noqa: BLE001
            L.append(f"- (The AI could not be reached: {type(e).__name__}.)")
    out = Path(args.out_dir) if args.out_dir else ROOT / ".local" / "arbiter"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"report_{date}.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    set_state("report_day", date)
    log(f"report written: {path}")
    return path


# ---------------------------------------------------------------- self-test (no database, no AI)
def fake_sql(answers):
    """A stand-in for the database: the first answer whose key appears in the query."""
    def run(query):
        for key, rows in answers.items():
            if key in query:
                return [list(map(str, r)) for r in rows]
        return []
    return run


def report_selftest():
    global sql
    real = sql
    now = 1_800_000_000
    sql = fake_sql({
        "GROUP BY source": [("instinct", 3), ("timer", 0)],
        "last_decision": [("Rule-based choice: frenzy at wolf_copse",)],
        "score >= 0": [("frenzy", "wolf_copse", 4, 2, 15, 30, 1, 48)],
        "FROM arbiter_players": [(7, "wasp_fields", 9), (13, "burrow_hills", 2)],
        "FROM arbiter_levels": [(1, 600, 12)],
        "FROM arbiter_deaths": [("Ember Wasp", 5, 9, "wasp_fields,starter_south")],
        "FROM arbiter_money": [("in", "loot", 5200, 40), ("in", "rewards: quests", 800, 3), ("out", "NPC shops", 2600, 9)],
        "FROM arbiter_content": [("secret_found", "well_vein", 1), ("task_taken", "f1_rats", 4)],
        "FROM arbiter_company": [(1, 300), (3, 100)],
        "FROM arbiter_alerts": [(now - 60, "tripwire_gold", "Loadbot 845", "500000 gold in 20 seconds")],
    })
    try:
        gl = {"wolf_copse": dict(title="Wolf Copse"), "wasp_fields": dict(title="Waspgrass Fields")}
        L, facts = ledger_sections(now, gl)
        alerts = alert_section(now)
    finally:
        sql = real
    assert alerts[0] == "## Alerts for Jay" and "**tripwire_gold** Loadbot 845" in alerts[4], alerts
    text = "\n".join(L)
    assert "9 at levels 7-9, last seen in Waspgrass Fields" in text, text
    assert "**Ember Wasp**: 5 deaths" in text and "In: 6,000 gold. Out: 2,600 gold." in text, text
    assert "the Arbiter's own rules (no AI): 3" in text and "| frenzy | Wolf Copse | 2 / 4 | 15 |" in text, text
    assert facts["gold"]["gold_in"] == 6000 and facts["quit_points"][0]["characters"] == 9
    assert "alone 75%" in text and "secret found: well_vein 1" in text, text
    assert not any(k in json.dumps(facts) for k in ("Loadbot", "player")), "the AI's numbers carry no names"


def selftest():
    cat = catalogue()
    assert set(cat) == {"frenzy", "fishing", "incursion", "champion"}, cat
    assert cat["incursion"]["level"] == 3 and cat["fishing"]["ground"] is False
    gl = grounds([1])
    ids = {g["id"]: g for g in gl}
    assert "boar_meadow" in ids and ids["starter_west"]["guarded"] and not any(g["floor"] != 1 for g in gl), ids.keys()
    assert all(g["lo"] <= g["hi"] for g in gl)
    sch = schema(cat, gl)
    assert "boar_meadow" in sch["properties"]["ground"]["enum"] and sch["additionalProperties"] is False
    o, c, _ = validate(dict(action="event", kind="frenzy", ground="boar_meadow", announcement="The meadow stirs.",
                            reason="empty ground", noticed_chance=0.5), cat, gl)
    assert o == dict(kind="frenzy", ground="boar_meadow", text="The meadow stirs.", reason="empty ground") and c == 0.08
    assert validate(dict(action="event", kind="meteor", ground=""), cat, gl)[0] is None, "unknown kind"
    assert validate(dict(action="event", kind="incursion", ground="starter_west"), cat, gl)[0] is None, "starter"
    assert validate(dict(action="event", kind="frenzy", ground="the_moon"), cat, gl)[0] is None, "no such ground"
    assert validate(dict(action="none", reason="quiet"), cat, gl)[0] is None
    assert validate(dict(action="event", kind="fishing", ground="boar_meadow"), cat, gl)[0]["ground"] == ""
    assert clean_text("  Recorded.\nThe Spire\tstirs. ") == "Recorded. The Spire stirs."
    assert clean_text("x" * 200) == "", "too long"
    assert clean_text("Kirito walks the meadow") == "", "banned name"
    assert clean_text("visit http://spam") == "", "links"
    assert clean_text("You stupid fuck") == "", "rude"
    cfg = load_config()
    assert cfg["mode"] in ("dry", "live") and cfg["daily_spend_cap"] > 0
    assert cfg["decision_model"] in cfg["prices"] and cfg["report_model"] in cfg["prices"]
    assert q("a'b") == "0x" + "a'b".encode().hex() and q("") == "''"
    report_selftest()
    page = hall_html([("Old Saltjaw", "Meadow Wolf", "swift,gilded", "wolf_copse", 14, 1_800_000_000, "killed", "Mira"),
                      ("Fogtail", "Bristle Boar", "howling", "boar_meadow", 9, 1_800_000_000, "escaped", "")],
                     [(1_800_000_000, "wolf_copse", "Meadow Wolf", 30, 30, 900, "paid")], {"wolf_copse": "Wolf Copse"})
    assert "<b>Old Saltjaw</b>" in page and "Swift, Gilded" in page and "slain by Mira" in page and "got away" in page, page
    assert "30 Meadow Wolf" in page and "900 gold" in page and "<script" not in hall_html([("<script>", "x", "", "", 1, 0, "killed", "y")], [], {}).lower()
    print("arbiter selftest: OK (catalogue, grounds, decision checks, announcement filter, config, report sections)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--hall", action="store_true")
    ap.add_argument("--site-dir")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--env-file")
    ap.add_argument("--out-dir")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    cfg = load_config()
    out = Path(args.out_dir) if args.out_dir else ROOT / ".local" / "arbiter"
    out.mkdir(parents=True, exist_ok=True)

    def log(msg):
        line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
        print(line, flush=True)
        with open(out / "arbiter.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    if args.report:
        return report(args, cfg, log)
    if args.hall:
        return hall(args, cfg, log)
    if args.once:
        return decide_once(args, cfg, log)
    log(f"the Arbiter's helper starts (mode {cfg['mode']}, every {cfg['every_minutes']} min)")
    while True:
        wait = cfg["every_minutes"] * 60
        try:
            decide_once(args, cfg, log)
            today = dt.date.today().isoformat()
            if dt.datetime.now().hour >= cfg["report"]["hour"] and state("report_day") != today:
                report(args, cfg, log)
            hall(args, cfg, log)
        except Exception as e:  # noqa: BLE001  the database may be down, or the game still making its tables
            log(f"error: {type(e).__name__}: {str(e).splitlines()[-1] if str(e) else ''}; trying again in a minute")
            wait = 60
        time.sleep(wait)


if __name__ == "__main__":
    main()
