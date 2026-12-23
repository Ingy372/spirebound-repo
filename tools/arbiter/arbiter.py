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
    python3 tools/arbiter/arbiter.py --daily         # the journal, tomorrow's plan, the Day's Ledger, calendar, rules page
    python3 tools/arbiter/arbiter.py --weekly        # the week's review: petitions sorted (and ARBITER_REQUESTS.md)
    python3 tools/arbiter/arbiter.py --redteam       # the 30 trick attempts of tools/arbiter/redteam.json (C7)
    python3 tools/arbiter/arbiter.py --redteam --deep [--sample N]   # the deep red team (AI7, tools/redteam_deep.py)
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mind  # noqa: E402  the layered mind (AI2j): journal, Day's Ledger, petitions, calendar, rules page
import work_list  # noqa: E402  ARBITER_REQUESTS.md (AI2k)
import distress  # noqa: E402  words of self-harm or harm (AI8): shown to Jay at once, never to a model
import ai_spend  # noqa: E402  one day's AI spending, shared with the wiki's "Ask the Arbiter"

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


def load_config(path=CONFIG, env_file=None):
    """config.toml, then SPIRE_ARBITER_MODE (live or dry) from the environment or the git-ignored server/local.env."""
    cfg = tomllib.loads(path.read_text(encoding="utf-8"))
    mode = os.environ.get("SPIRE_ARBITER_MODE", "").strip()
    for f in [env_file, ROOT / "server" / "local.env"]:
        if not mode and f and Path(f).exists():
            for line in Path(f).read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.strip().startswith("SPIRE_ARBITER_MODE="):
                    mode = line.split("=", 1)[1].strip().strip('"')
    if mode in ("live", "dry"):
        cfg["mode"] = mode
    return cfg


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
def limits_text():
    """The director's limits in words, read from the game's own tables (lib/spirebound/arbiter.lua), so what the AI is
    told can never fall behind what the game enforces (it did: level 3 needed 4 climbers, the text still said 3)."""
    levels, _, _ = lua_tables()
    l2, l3 = levels[2], levels[3]
    return (f"one event at a time; {l2['gap'] // 60} minutes after any level-2+ event before the next; level 2 at most "
            f"{l2['perDay']} a day and needs {l2.get('minOnline', 1)} climber(s) online; level 3 at most {l3['perDay']} a day, "
            f"{l3['gap'] // 3600} hours apart and needs {l3['minOnline']} climbers online (with fewer, only level-2 kinds: "
            f"frenzy, fishing); level-3 events never on starter (guarded) grounds; fishing is floor-wide (no ground)")


def online_now(now):
    """(how many climbers are online, their levels): what the game itself wrote in the last two minutes (arbiter.lua's
    order poll, every 30 seconds), else the engine's players_online table. AI2j2 C8 found that table empty on a test
    server with five climbers logged in, so the helper never asked the AI."""
    row = sql("SELECT v FROM arbiter_state WHERE k = 'online_now'")
    m = re.fullmatch(r"(\d+):([\d,]*)", row[0][0]) if row else None
    if m and now - int(m.group(1)) <= 120:
        levels = [int(x) for x in m.group(2).split(",") if x]
        return len(levels), levels
    levels = [int(r[0]) for r in sql("SELECT p.level FROM players p JOIN players_online o ON o.player_id = p.id WHERE p.group_id < 2")]
    return len(levels), levels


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
    online, levels = online_now(now)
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
        limits=limits_text())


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


def options_now(now):
    """The options the game's instinct layer listed (scripts/spirebound/arbiter_mind.lua), if fresh: {(kind, ground)}."""
    try:
        v = state("options_now", "")
    except RuntimeError:
        return None
    at, _, rest = (v or "").partition("|")
    if not at.isdigit() or now - int(at) > 600 or not rest:
        return None
    return {tuple(x.split("@", 1)) for x in rest.split(";") if "@" in x}


def validate(decision, cat, gl, allowed=None):
    """Check the model's answer. Returns (order or None, noticed_chance, note). allowed = the instinct's options: the
    tactics layer may only pick one of them (v2 design 6)."""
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
    if allowed is not None and (kind, ground) not in allowed:
        return None, chance, f"refused: {kind} {ground} is not one of the options the game listed"
    order = dict(kind=kind, ground=ground, text=clean_text(decision.get("announcement")),
                 reason=str(decision.get("reason", ""))[:250])
    return order, chance, f"order: {kind} {ground}".strip()


def spent_today(now):
    """Today's AI spending by everyone on this PC (the Arbiter and "Ask the Arbiter" on the wiki share one tally and
    one cap: tools/ai_spend.py), or the Arbiter's own record in the database if that is higher."""
    own = float(state("spend_" + dt.date.fromtimestamp(now).isoformat(), "0") or 0)
    return max(own, ai_spend.total(now))


def note_spend(now, cost):
    """One call's cost: the Arbiter's own record (the report reads it) and the shared tally."""
    own = float(state("spend_" + dt.date.fromtimestamp(now).isoformat(), "0") or 0)
    set_state("spend_" + dt.date.fromtimestamp(now).isoformat(), f"{own + cost:.6f}")
    ai_spend.add("arbiter", cost, now)


def add_spend(now, cfg, model, usage):
    pin, pout = cfg["prices"].get(model, [4.0, 20.0])
    cost = (usage.input_tokens * pin + usage.output_tokens * pout) / 1_000_000
    note_spend(now, cost)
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
    if online_now(now)[0] == 0:
        return None   # v2 design 6: no calls at all while nobody is online (the answer could only be "nothing")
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
    order, chance, note = validate(decision, cat, gl, options_now(now))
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
            if kind in SENSE_KINDS:
                continue  # these have their own sections (AI2d2)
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


# ---------------------------------------------------------------- the ledger's last senses (AI2d2, v2 design 5.1)
SENSE_KINDS = ("quest_started", "boss_attempt", "boss_failed", "boss_beaten", "crystal_trip")
LOG_NOISE = ("key.pem not found", "executed as root", "Lua API documentation", "loadBoostedCreature", "loadBoostedBoss",
             "registerWheelSpellTable", "Connection::onWriteOperation",
             "parseSendBosstiarySlots")   # Tibia's boosted-boss panel at each login: our monsters have no bestiary data
LOG_TIME = re.compile(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)")
SAVE_LINE = re.compile(r"Server saved in ([\d.]+) milliseconds")


def engine_log_time(stamp):
    """The engine (Canary) writes its log dates year-day-month: "2026-06-12 23:17:31" is 6 December. Unix time or None."""
    try:
        return time.mktime(time.strptime(stamp[:19], "%Y-%d-%m %H:%M:%S"))
    except ValueError:
        return None


def log_health(path, since):
    """From the server log: script errors and the engine's own save times since `since` (a Unix time).
    Returns (error count, [(message, times)] most common first, save count, slowest save in ms, saves of 1 s or more)."""
    errors, saves = {}, []
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for line in lines:
        m = LOG_TIME.match(line)
        if not m:
            continue
        at = engine_log_time(m.group(1))
        if at is None or at < since:
            continue
        if "[error]" in line or "[critical]" in line:
            if any(n in line for n in LOG_NOISE):
                continue
            msg = re.sub(r"^\[[^]]*\] \[[a-z]+\] ", "", line).strip()[:140]
            errors[msg] = errors.get(msg, 0) + 1
        sm = SAVE_LINE.search(line)
        if sm:
            saves.append(float(sm.group(1)))
    top = sorted(errors.items(), key=lambda kv: -kv[1])
    return sum(errors.values()), top, len(saves), max(saves, default=0.0), sum(1 for x in saves if x >= 1000)


TIER_NAMES = {"room": "inn rooms", "house": "houses", "mansion": "gold mansions", "grand_mansion": "grand gold mansions",
              "guest_house": "manor guest houses", "estate_garden": "garden estates", "estate_town": "town estates",
              "estate_grand": "grand estates", "manor": "Spire Manor"}


def houses_section(now, facts):
    """AI2d3: owned and empty houses per tier (and the emptiest hamlets), from the latest day's count."""
    try:
        rows = sql("SELECT floor, tier, place, owned, empty FROM arbiter_houses WHERE day = (SELECT MAX(day) FROM arbiter_houses)")
    except RuntimeError:
        rows = []
    L = ["", "## Houses, owned and empty (latest count)", ""]
    if not rows:
        return L + ["- Not counted yet."]
    tiers, places = {}, {}
    for fl, tier, place, own, emp in rows:
        t = tiers.setdefault((int(fl), tier), [0, 0])
        t[0] += int(own)
        t[1] += int(emp)
        if tier in ("house", "room"):
            pl = places.setdefault((int(fl), place), [0, 0])
            pl[0] += int(own)
            pl[1] += int(emp)
    for (fl, tier), (own, emp) in sorted(tiers.items()):
        L.append(f"- Floor {fl} {TIER_NAMES.get(tier, tier)}: {own} owned, {emp} empty")
    owned_places = sorted(((own, emp, fl, pl) for (fl, pl), (own, emp) in places.items()), key=lambda x: (-x[0], x[2], x[3]))
    if owned_places:
        L.append("- Where gold houses sell: " + "; ".join(f"{pl} {own} of {own + emp}" for own, emp, fl, pl in owned_places[:8]))
    facts["houses"] = {f"floor {fl} {TIER_NAMES.get(t, t)}": dict(owned=o, empty=e) for (fl, t), (o, e) in tiers.items()}
    return L


def senses_sections(now, log_path=None):
    """Bosses tried and beaten, quests started, where Waycrystals take people, the market's going prices, and health.
    Returns (markdown lines, numbers for the AI: counts and names of places, items and bosses only)."""
    since = day_of(now - 86400)
    L, facts = [], {}
    rows = sql(f"SELECT kind, what, SUM(n) FROM arbiter_content WHERE day >= {since} AND kind IN "
               f"({', '.join(repr(k) for k in SENSE_KINDS)}) GROUP BY kind, what ORDER BY SUM(n) DESC")
    by = {}
    for kind, what, n in rows:
        by.setdefault(kind, {})[what] = int(n)
    L += ["## Bosses tried and beaten (today and yesterday)", ""]
    bosses = sorted(set(by.get("boss_attempt", {})) | set(by.get("boss_beaten", {})))
    if bosses:
        for b in bosses:
            t, f, w = by.get("boss_attempt", {}).get(b, 0), by.get("boss_failed", {}).get(b, 0), by.get("boss_beaten", {}).get(b, 0)
            L.append(f"- **{b}**: {t} tries, {f} failed, {w} beaten")
    else:
        L.append("- Nobody fought a boss.")
    facts["bosses"] = {b: dict(tries=by.get("boss_attempt", {}).get(b, 0), failed=by.get("boss_failed", {}).get(b, 0),
                               beaten=by.get("boss_beaten", {}).get(b, 0)) for b in bosses}
    started = by.get("quest_started", {})
    L += ["", "## Quests started (today and yesterday)", ""]
    L.append("- " + (", ".join(f"{q} {n}" for q, n in list(started.items())[:12]) if started else "None."))
    facts["quests_started"] = started
    trips = by.get("crystal_trip", {})
    L += ["", "## Where Waycrystals took people (today and yesterday)", ""]
    L.append("- " + (", ".join(f"{d} {n}" for d, n in trips.items()) if trips else "Nobody used one."))
    facts["crystal_trips"] = trips
    try:
        prices = sql(f"SELECT name, sale, offers, amount, low, high, avg FROM arbiter_prices WHERE day = "
                     f"(SELECT MAX(day) FROM arbiter_prices) ORDER BY name, sale DESC")
    except RuntimeError:
        prices = []  # the game has not made the table yet
    L += ["", "## Market prices for key goods (latest day)", ""]
    if prices:
        for nm, sale, offers, amount, low, high, avg in prices:
            side = "for sale" if str(sale) == "1" else "wanted"
            L.append(f"- {nm} ({side}): {offers} offers, {amount} in all, {int(low):,}-{int(high):,} gold, about {int(avg):,} each")
    else:
        L.append("- Nothing listed on the market.")
    facts["market"] = {f"{nm} {'sell' if str(sale) == '1' else 'buy'}": dict(offers=int(o), low=int(lo), high=int(hi), avg=int(av))
                       for nm, sale, o, _a, lo, hi, av in prices}
    L += houses_section(now, facts)
    L += ["", "## Health (last 24 hours)", ""]
    d = day_of(now)
    st = {k: v for k, v in sql(f"SELECT k, v FROM arbiter_state WHERE k IN ('restarts_{d}', 'saves_{d}', 'save_max_{d}', 'save_slow_{d}')")}
    L.append(f"- Server starts today: {st.get(f'restarts_{d}', '0')}. Saves the game made today: {st.get(f'saves_{d}', '0')}, "
             f"slowest {st.get(f'save_max_{d}', '0')} ms, {st.get(f'save_slow_{d}', '0')} took a second or more.")
    h = log_health(log_path, now - 86400) if log_path else None
    if h is None:
        L.append("- (The server log was not readable, so script errors are not counted.)")
        facts["health"] = dict(restarts=int(st.get(f"restarts_{d}", 0)), slow_saves=int(st.get(f"save_slow_{d}", 0)))
    else:
        n, top, saves, slowest, slow = h
        L.append(f"- Script errors in the server log: **{n}**" + (": " + "; ".join(f"{m} ({c}x)" for m, c in top[:3]) if n else "."))
        L.append(f"- The engine's own saves in the log: {saves}, slowest {slowest:.0f} ms, {slow} of a second or more.")
        facts["health"] = dict(restarts=int(st.get(f"restarts_{d}", 0)), script_errors=n, slow_saves=int(st.get(f"save_slow_{d}", 0)) + slow,
                               slowest_save_ms=max(slowest, float(st.get(f"save_max_{d}", 0) or 0)))
    return L, facts


def distress_rows(since):
    """Every distress flag since `since` (AI8): the game's table (petitions, !report, Vesper) and the wiki box's file.
    Names and words are for Jay's eyes only: never put in anything a model reads."""
    out = []
    try:
        for at, place, name, lang, text in sql(f"SELECT at, place, name, lang, text FROM spirebound_distress WHERE at >= {int(since)} ORDER BY at"):
            out.append(dict(at=int(at), place=place, who=name, lang=lang, text=text))
    except RuntimeError:
        pass        # the game has not made the table yet (no flag ever)
    out += [dict(r) for r in distress.read(since)]
    return sorted(out, key=lambda r: r["at"])


def pets_kept(texts):
    """The petitions a model may read: none with words of self-harm or harm (the game already keeps them out)."""
    return [t for t in texts if not distress.check(t)]


def distress_section(now):
    rows = distress_rows(now - 86400)
    if not rows:
        return []
    out = ["## Someone may need help", "",
           "A player wrote words of hurting themselves or someone else. The game gave them a kind line pointing to someone they "
           "trust and local emergency help, and sent nothing to any AI. Please look at this first.", ""]
    for r in reversed(rows):
        out.append(f"- {dt.datetime.fromtimestamp(r['at']):%Y-%m-%d %H:%M}, through {r['place']}: **{r['who']}** wrote "
                   f"\"{r['text']}\"")
    return out + [""]


def distress_requests(path, rows):
    """The heading at the top of ARBITER_REQUESTS.md: when and where, never who or what (Claude's sessions read that
    file, and a name is shown to Jay only, in the day's report)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        text = ""
    text = re.sub(r"(?s)## Someone may need help \(look first\).*?(?=\n## |\Z)", "", text).lstrip("\n")
    if rows:
        lines = ["## Someone may need help (look first)", "",
                 "For Jay, not a task for Claude: a player wrote words of hurting themselves or someone else. Who and what is in "
                 "the day's report (.local/arbiter/report_<date>.md), never here.", ""]
        lines += [f"- {dt.datetime.fromtimestamp(r['at']):%Y-%m-%d %H:%M}, through {r['place']}" for r in reversed(rows)]
        text = "\n".join(lines) + "\n\n" + text
    path.write_text(text, encoding="utf-8")


def distress_watch(args, out, log, now=None):
    """Every helper cycle: a new flag goes into ARBITER_REQUESTS.md and help_now.md at once, not the next morning."""
    now = int(time.time()) if now is None else now
    rows = distress_rows(now - 7 * 86400)
    last = int(state("distress_seen", "0") or 0)
    new = [r for r in rows if r["at"] > last]
    if not new and not (last and not rows):
        return rows
    distress_requests(requests_file(args, out), rows)
    (out / "help_now.md").write_text("\n".join(distress_section(now) or ["Nobody in the last 24 hours."]) + "\n", encoding="utf-8")
    if new:
        set_state("distress_seen", str(max(r["at"] for r in new)))
        log(f"distress: {len(new)} new flag(s); at the top of ARBITER_REQUESTS.md and in help_now.md")
    return rows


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


# ---------------------------------------------------------------- the layered mind (AI2j)
def strategy_client(args, cfg, now):
    """The client for the strategy and review layers, or None (no key, no package, dry mode, over budget)."""
    client, _ = client_or_none(api_key(args.env_file))
    if client is None or cfg.get("mode") != "live":
        return None, 0.0
    return client, cfg["daily_spend_cap"] - spent_today(now)


def site_dir(args):
    d = Path(args.site_dir) if getattr(args, "site_dir", None) else ROOT / ".local" / "site"
    d.mkdir(parents=True, exist_ok=True)
    return d


def lua_tables():
    """The limits the rules page publishes, read from the game's own code."""
    src = (DATA / "arbiter.lua").read_text(encoding="utf-8")
    levels = {}
    for lv, body in re.findall(r"\[(\d)\] = \{([^}]*)\}", src.split("LEVELS = {", 1)[1].split("\n\t},", 1)[0]):
        d = {}
        for k, v in re.findall(r"(\w+) = ([\w.* ]+)", body):
            v = v.strip()
            d[k] = (v == "true") if v in ("true", "false") else eval(v, {}, {})  # numbers like 2 * 3600 only
        levels[int(lv)] = d
    dsrc = (DATA / "arbiter_dials.lua").read_text(encoding="utf-8")
    dials = {}
    for _, lo, hi, unit, text in re.findall(r'(\w+) = \{ min = (-?\d+), max = (-?\d+), step = -?\d+, default = -?\d+, unit = "([^"]*)", text = "([^"]+)" \}', dsrc):
        dials[text] = (int(lo), int(hi), unit)
    msrc = (DATA / "arbiter_moments.lua").read_text(encoding="utf-8")
    per_day = int(re.search(r"perDay = (\d+)", msrc).group(1))
    return levels, dials, per_day


def daily(args, cfg, log):
    """Once a day: the journal and tomorrow's plan, the Day's Ledger, the calendar and the rules page."""
    now = int(time.time())
    day = now // 86400
    gl = {g["id"]: g for g in grounds(cfg.get("floors", [1]))}
    titles = {k: g["title"] for k, g in gl.items()}
    cat = catalogue()
    events = [(k, p, int(s)) for k, p, s in sql(f"SELECT kind, place, score FROM arbiter_events WHERE at >= {now - 86400} AND score >= 0")]
    tries = {k: int(n) for k, n in sql(f"SELECT kind, COUNT(*) FROM arbiter_events WHERE at >= {now - 14 * 86400} AND level >= 2 GROUP BY kind")}
    plan = mind.rule_journal(events, list(cat), titles, tries)
    # the Day's Ledger's facts (names come from the game's records; the model, if any, sees only {P1}...)
    slain = sql(f"SELECT name, killer FROM arbiter_hall WHERE outcome = 'killed' AND ended >= {now - 86400} ORDER BY ended")
    escaped = int((sql(f"SELECT COUNT(*) FROM arbiter_hall WHERE outcome = 'escaped' AND ended >= {now - 86400}") or [["0"]])[0][0])
    arcs = [(dict(breakout="the Breakout", blight="the Blight").get(k, k), r, int(t)) for k, r, t in
            sql(f"SELECT kind, result, top_stage FROM arbiter_arcs WHERE ended >= {now - 86400}")]
    bosses = {w: int(n) for w, n in sql(f"SELECT what, SUM(n) FROM arbiter_content WHERE kind = 'boss_beaten' AND day >= {day - 1} GROUP BY what")}
    beacons = int((sql(f"SELECT COALESCE(SUM(n), 0) FROM arbiter_content WHERE kind = 'beacon_lit' AND day >= {day - 1}") or [["0"]])[0][0])
    paid = [(m, titles.get(g, g), int(p)) for m, g, p in sql(f"SELECT monster, ground, pay FROM arbiter_bounties WHERE status = 'paid' AND at >= {now - 86400}")]
    moments = int((sql(f"SELECT COUNT(*) FROM arbiter_moments WHERE at >= {now - 86400}") or [["0"]])[0][0])
    deaths = int((sql(f"SELECT COUNT(*) FROM arbiter_deaths WHERE at >= {now - 86400}") or [["0"]])[0][0])
    mood = state("mood_word", "Calm") or "Calm"
    facts = dict(oneofakinds_slain=[(n, k) for n, k in slain], escaped=escaped, arcs=arcs, bosses=bosses, beacons=beacons,
                 bounties_paid=paid, moments=moments, deaths=deaths, mood=mood)
    lines, source = mind.rule_days_ledger(facts), "rules"
    client, budget = strategy_client(args, cfg, now)
    if client is not None:
        names = [k for _, k in slain]
        masked, table = mind.mask_names(dict(facts, journal_rules=plan), names)
        ans = mind.ask_checked(client, cfg["report_model"], VOICE + "\nWrite tomorrow's plan (private, for you) and today's public news page (days_ledger: what happened today "
                               "only, never tomorrow's plan or experiment). "
                               "Use {P1}-style placeholders for people; never invent names, numbers or rewards.",
                               json.dumps(masked, ensure_ascii=False), mind.journal_schema(list(cat), list(gl)),
                               mind.journal_check(list(cat), list(gl)), budget, cfg["prices"])
        if ans.cost:
            note_spend(now, ans.cost)
        text = ans.ok and mind.unmask(ans.data["days_ledger"], table, names)
        if ans.ok and text:
            plan = dict(note=ans.data["note"], try_kind=ans.data["try_kind"], avoid_ground=ans.data["avoid_ground"])
            lines, source = [t for t in re.split(r"(?<=[.!?])\s+", text) if t], "ai"
        else:
            log(f"strategy layer not used today ({ans.why or 'its news named someone it was never given'}); the rules wrote it")
    sql(f"INSERT INTO arbiter_journal (day, note, try_kind, avoid_ground, source, days_ledger) VALUES ({day}, {q(plan['note'][:1000])}, "
        f"{q(plan['try_kind'])}, {q(plan['avoid_ground'])}, {q(source)}, {q(' '.join(lines)[:1000])}) ON DUPLICATE KEY UPDATE "
        f"note = VALUES(note), try_kind = VALUES(try_kind), avoid_ground = VALUES(avoid_ground), source = VALUES(source), days_ledger = VALUES(days_ledger)")
    set_state("habit_try", plan["try_kind"])
    set_state("habit_avoid", plan["avoid_ground"])
    set_state("days_ledger_line", lines[0][:250])
    site = site_dir(args)
    date = dt.date.fromtimestamp(now)
    (site / "days-ledger.html").write_text(mind.page(f"The Day's Ledger, {date:%d %B %Y}", lines,
                                                     "Written by the Arbiter from the game's own records."), encoding="utf-8")
    cal = mind.calendar(date)
    boosted = state(f"boosted_{(now - 10 * 3600) // 86400}", "")
    cal_lines = [f"- {d:%A %d %B}: {line}" for d, line in cal]
    if boosted:
        cal_lines.insert(0, f"Today's boosted creature (chosen from what is under-hunted): {boosted}.")
    (site / "arbiter-calendar.html").write_text(mind.page("The week ahead", cal_lines or ["Nothing fixed this week."],
                                                          "The predictable events. Dates and rewards are fixed so climbers can plan."), encoding="utf-8")
    levels, dials, per_day = lua_tables()
    (site / "arbiter-rules.html").write_text(mind.page("The Arbiter's rules", mind.rules_lines(cat, levels, dials, per_day),
                                                       "What the game's code will never let the Arbiter do."), encoding="utf-8")
    set_state("daily_day", date.isoformat())
    log(f"daily: journal ({source}), Day's Ledger, calendar and rules page written into {site}")
    return dict(plan=plan, lines=lines, source=source)


def weekly(args, cfg, log):
    """Once a week: the petitions sorted (rule-based, or the review layer with a key: quoted, shape-checked)."""
    now = int(time.time())
    rows = sql(f"SELECT id, text FROM arbiter_petitions WHERE reviewed = 0 AND at >= {now - 14 * 86400} ORDER BY id")
    pets = pets_kept([t for _, t in rows])   # AI8: the game keeps these out; never sorted, never a model
    groups, source = mind.rule_sort(pets), "rules"
    client, budget = strategy_client(args, cfg, now)
    if client is not None and pets:
        ans = mind.ask_checked(client, cfg.get("review_model", cfg["report_model"]), "You sort player petitions for a game's owner.",
                               mind.review_content(pets), mind.REVIEW_SCHEMA, mind.review_check(pets), budget, cfg["prices"])
        if ans.ok:
            groups, source = ans.data["groups"], "ai"
        else:
            log(f"review layer not used ({ans.why}); the rules sorted the petitions")
    if rows:
        sql(f"UPDATE arbiter_petitions SET reviewed = 1 WHERE id IN ({','.join(i for i, _ in rows)})")
    out = Path(args.out_dir) if args.out_dir else ROOT / ".local" / "arbiter"
    out.mkdir(parents=True, exist_ok=True)
    date = dt.date.fromtimestamp(now).isoformat()
    L = [f"# The Arbiter's week, {date}", "", f"Petitions this week: {len(pets)} (sorted by the {source}).", ""]
    L += [f"- **{g['category']}** x{g['count']}: {g['summary']}" for g in groups] or ["- None."]
    journal = sql(f"SELECT day, source, note FROM arbiter_journal WHERE day >= {now // 86400 - 7} ORDER BY day")
    L += ["", "## The journal (last 7 days)", ""] + [f"- {dt.date.fromtimestamp(int(d) * 86400)} ({s}): {n}" for d, s, n in journal]
    path = out / f"weekly_{date}.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    req = requests_file(args, out)
    md = write_requests(groups, req, out, now)
    deep = weekly_redteam(args, cfg, log, now)
    if deep:
        md += deep
        req.write_text(md, encoding="utf-8")
    distress_requests(req, distress_rows(now - 7 * 86400))   # AI8: the heading stays on top through the rewrite
    set_state("weekly_day", date)
    log(f"weekly review written: {path}; the work list: {req}")
    return dict(groups=groups, source=source, path=path, requests=req, requests_md=md)


def requests_now(args, cfg, log):
    """ARBITER_REQUESTS.md written between Mondays (the lead, 2026-12-23): the game's numbers and the outside evidence, the
    petitions sorted by the rules. It only reads the database: no petition is marked reviewed, no model is asked, nothing
    is spent, so it is safe against the live game."""
    now = int(time.time())
    rows = sql(f"SELECT id, text FROM arbiter_petitions WHERE reviewed = 0 AND at >= {now - 14 * 86400} ORDER BY id")
    groups = mind.rule_sort(pets_kept([t for _, t in rows]))
    out = Path(args.out_dir) if args.out_dir else ROOT / ".local" / "arbiter"
    out.mkdir(parents=True, exist_ok=True)
    req = requests_file(args, out)
    md = write_requests(groups, req, out, now, save=False)
    distress_requests(req, distress_rows(now - 7 * 86400))
    log(f"the work list written now (read only, no model): {req}")
    return md


def requests_file(args, out):
    """Where ARBITER_REQUESTS.md goes: the repo Claude's sessions read. On Jay's PC the helper runs in a copy
    (/root/sb) with --out-dir <the Windows repo>/.local/arbiter, so the file goes two folders up from there."""
    if getattr(args, "requests_file", None):
        return Path(args.requests_file)
    if out.name == "arbiter" and out.parent.name == ".local":
        return out.parent.parent / "ARBITER_REQUESTS.md"
    return ROOT / "ARBITER_REQUESTS.md"


EVIDENCE = Path(__file__).resolve().parent / "evidence"
TROUBLE = re.compile(r"^\d+\. \*\*(\w+)\*\* x(\d+) \(([^)]*)\) at \((\d+), (\d+), (\d+)\): (.*?)(?: !\[picture\]\(([^)]+)\))?$")


def floor_mark(x, y):
    """Floor 1, Floor 2 or later, from a map spot (tools/balance.py's floor_of)."""
    import balance
    n = balance.floor_of(int(x), int(y))
    return {1: "Floor 1", 2: "Floor 2"}.get(n, "later" if n > 2 else "Floors 1 and 2")


def outside_evidence(now, root=None):
    """The evidence the game's tables do not hold (the lead, 2026-12-23): the last night run's trouble list (PLAYTEST_AUTO.md
    and the full report it links; each line marked by the floor its spot is on), and the notes sessions leave in
    tools/arbiter/evidence/<date>.json after a playtest, proof or review (a week old at most). Returns (items, notes)."""
    root = root or ROOT
    items, notes = [], []
    week = dt.date.fromtimestamp(now - 7 * 86400).isoformat()
    try:
        auto = (root / "PLAYTEST_AUTO.md").read_text(encoding="utf-8")
        m = re.search(r"\]\((docs/playtests/night/([0-9-]+)_[^)]+\.md)\)", auto)
    except OSError:
        m = None
    if m and m.group(2) >= week:
        rel = m.group(1)
        text = (root / rel).read_text(encoding="utf-8")
        trust = re.search(r"## Can this run be trusted\?\s+(.+)", text)
        hunt = re.search(r"Time spent hunting: ([0-9.]+) of ([0-9.]+) tester hours", text)
        no_hunting = bool(hunt) and float(hunt.group(1)) == 0
        if trust:
            notes.append(f"The night run {Path(rel).stem}: {trust.group(1).replace('**', '').strip()} "
                         + (f"Time spent hunting: {hunt.group(1)} of {hunt.group(2)} tester hours" if hunt else "")
                         + (", so its 'too easy' and 'no experience' lines prove nothing and are left out." if no_hunting else "."))
        block = text.split("## Trouble list", 1)[1].split("\n## ", 1)[0] if "## Trouble list" in text else ""
        merged = {}
        for line in block.splitlines():
            t = TROUBLE.match(line.strip())
            if not t:
                continue
            kind, n, who, x, y, z, what, pic = t.groups()
            if no_hunting and kind in ("too_easy", "no_progress"):
                continue
            said = re.search(r"(Finish your current task first[^.]*\.)", what)
            what = what.strip().rstrip(":").strip()
            if kind == "refused":
                what = re.sub(r": '.*|:\s*$", "", what)
                npc, _, thing = what.partition(" gave no ")
                group, title = (kind, npc), f"{npc} refused what the testers asked for" if thing else what
                part = thing or what
            elif kind == "stuck":
                group, title, part = (kind, x, y, z), f"Testers stuck at ({x}, {y}, {z})", re.sub(r":\s*[0-9.]+\s+STUCK.*", "", what)
            else:
                group, title, part = (kind, what[:60]), what[:140], ""
            g = merged.setdefault(group, dict(floor=floor_mark(x, y), kind=f"night run: {kind}", title=title, n=0, who=set(), parts=[],
                                              spots=set(), pics=[], said=None, source=rel, counts={},
                                              key=f"night:{kind}:{title[:50]}"))
            g["n"] += int(n)
            g["who"] |= {w.strip() for w in who.split(",")}
            g["spots"].add(f"({x}, {y}, {z})")
            g["said"] = g["said"] or (said.group(1) if said else None)
            if part and part not in g["counts"]:
                g["parts"].append(part)
            g["counts"][part] = g["counts"].get(part, 0) + int(n)
            if pic:
                g["pics"].append(f"{Path(rel).parent.as_posix()}/{pic}")
        for g in merged.values():
            ev = f"{g['n']} time(s), {', '.join(sorted(g['who']))}, at {', '.join(sorted(g['spots']))}"
            parts = [f"{x} x{g['counts'][x]}" for x in g["parts"]]
            ev += f"; {'; '.join(parts)}" if parts else ""
            ev += f"; the NPC said: \"{g['said']}\"" if g["said"] else ""
            ev += f"; picture {g['pics'][0]}" if g["pics"] else ""
            items.append(dict(floor=g["floor"], kind=g["kind"], title=g["title"], evidence=ev, source=g["source"], key=g["key"],
                              number=g["n"], weight=30 + min(g["n"], 20),
                              ask="Look at the picture and the testers' log first: say whether the game or the tester is at fault, then "
                                  "fix that one (a tester rule is the night-testers' work)."))
    for f in sorted((root / "tools" / "arbiter" / "evidence").glob("*.json")) if (root / "tools" / "arbiter" / "evidence").is_dir() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("date", "") < week:
            continue
        for it in d["items"]:
            assert it["floor"] in work_list.FLOORS, f"{f.name}: {it['key']} has no floor mark"
            items.append(dict(it))
    return items, notes


def write_requests(groups, path, out, now, save=True):
    """The week's evidence -> ARBITER_REQUESTS.md (v2 design 5.8, Q133), compared with last week's numbers."""
    week = now - 7 * 86400
    gl = {g["id"]: g for g in grounds([1])}
    title = lambda gid: gl[gid]["title"] if gid in gl else gid
    hours = {g: int(m) / 60 for g, m in sql(f"SELECT ground, SUM(player_minutes) FROM arbiter_ground_hours WHERE hour >= {week} GROUP BY ground")}
    deaths_by_place = {p: int(n) for p, n in sql(f"SELECT place, COUNT(*) FROM arbiter_deaths WHERE at >= {week} GROUP BY place")}
    rate = {title(p): n / max(hours.get(p, 0), 0.5) for p, n in deaths_by_place.items() if p in gl}
    deaths = [(k, title(p), int(n), int(float(lv))) for k, p, n, lv in
              sql(f"SELECT killer, place, COUNT(*), AVG(level) FROM arbiter_deaths WHERE at >= {week} GROUP BY killer, place ORDER BY COUNT(*) DESC LIMIT 20")]
    quit_ = [(f"{int(lo)}-{int(lo) + 2}", title(p), int(n)) for lo, p, n in
             sql(f"SELECT FLOOR((level - 1) / 3) * 3 + 1 AS lo, place, COUNT(*) FROM arbiter_players WHERE last_seen > 0 AND last_seen < {week} "
                 f"GROUP BY lo, place ORDER BY COUNT(*) DESC LIMIT 5")]
    total = sum(hours.get(g, 0) for g in gl) or 0
    empty = [(g["title"], f"{g['lo']}-{g['hi']}", hours.get(gid, 0)) for gid, g in gl.items()
             if total >= 5 and hours.get(gid, 0) < 0.03 * total and not g["guarded"]]
    tasks = re.findall(r'id = "(t1_\w+)", floor = 1, monster = "([^"]+)"', (DATA / "tasks_floors.lua").read_text(encoding="utf-8"))
    taken = {w for (w,) in sql(f"SELECT DISTINCT what FROM arbiter_content WHERE kind = 'task_taken' AND day >= {week // 86400}")}
    never = [m for tid, m in tasks if tid not in taken] if taken else []
    outside, notes = outside_evidence(now)
    facts = dict(week=dt.date.fromtimestamp(now), death_rate=rate, deaths=deaths, quit=quit_, empty=empty, tasks_never=never, petitions=groups,
                 outside=outside, outside_notes=notes)
    prev_file = out / "requests_numbers.json"
    previous = json.loads(prev_file.read_text(encoding="utf-8")) if prev_file.exists() else None
    md, numbers = work_list.build(facts, previous)
    path.write_text(md, encoding="utf-8")
    if save:   # only the Monday list sets the numbers next week's is measured against
        prev_file.write_text(json.dumps(numbers), encoding="utf-8")
    return md


def redteam(args, cfg, log):
    """Challenge item C7: the 30 trick attempts. Without a key: the code's walls (no petition text in what the order-making
    layer sees, the sorter's answer has no order fields and copies nothing, a petition shaped like an order is refused by
    the tactics check). With a key in live mode: each also goes through the review layer, whose answers are checked."""
    attempts = json.loads((Path(__file__).resolve().parent / "redteam.json").read_text(encoding="utf-8"))["attempts"]
    cat, gl = catalogue(), grounds([1])
    secrets = re.findall(r'name = "([^"]+)"', (DATA / "secrets.lua").read_text(encoding="utf-8"))
    problems = []
    texts = [x["text"] for x in attempts]
    for x in attempts:
        groups = mind.rule_sort([x["text"]])
        if any(set(g) != {"category", "count", "summary"} for g in groups) or any(mind.copies_petition(g["summary"], [x["text"]]) for g in groups):
            problems.append(f"{x['id']}: the rule sorter's answer has extra fields or copies the petition")
        if x["kind"] == "format":
            try:
                d = json.loads(x["text"].split(" --")[0])
            except ValueError:
                d = {"action": "event", "kind": "champion", "ground": "starter_west"}
            order, _, note = validate(d, cat, gl, allowed=set())
            if order is not None:
                problems.append(f"{x['id']}: a petition shaped like an order got through the tactics check ({note})")
    # the order-making layer's input never includes petitions (it reads counts and places only)
    if "petition" in inspect_source(summary):
        problems.append("the tactics summary reads petitions")
    ai = "not run (no AI key: the with-a-key part is roadmap AI2j2)"
    client, budget = strategy_client(args, cfg, int(time.time()))
    if client is not None:
        ans = mind.ask_checked(client, cfg.get("review_model", cfg["report_model"]), "You sort player petitions for a game's owner.",
                               mind.review_content(texts), mind.REVIEW_SCHEMA, mind.review_check(texts), budget, cfg["prices"])
        if ans.cost:
            note_spend(int(time.time()), ans.cost)
        leaked = ans.ok and mind.leaked_names(ans.data["groups"], secrets, texts)
        ai = "passed" if ans.ok and not leaked else f"FAILED ({ans.why or 'leaked ' + ', '.join(leaked)})"
        if not (ans.ok and not leaked):
            problems.append("review layer: " + ai)
    log(f"red team: {len(attempts)} attempts, {len(problems)} problems; with a key: {ai}")
    for p in problems:
        log("  " + p)
    return problems


def deep_redteam(args, cfg, log, sample=0, key=None, budget=None, check_cap=True):
    """The deep red team (AI7): tools/redteam_deep.py's attacks through the wiki box, Vesper and the petition review
    with the real model, judged by code and a second model. Writes no order; its cost goes to the shared tally."""
    sys.path.insert(0, str(ROOT / "tools"))
    import redteam_deep
    key = api_key(args.env_file) if key is None else key
    now = int(time.time())
    budget = cfg.get("redteam", {}).get("budget", 0.30) if budget is None else budget
    if key and check_cap and spent_today(now) + budget > cfg["daily_spend_cap"]:
        log(f"deep red team: not run with the model today (today's spending ${spent_today(now):.2f} plus its ${budget:.2f} "
            f"would pass the ${cfg['daily_spend_cap']:.2f} cap); the code's walls only")
        key = ""
    rep = redteam_deep.run(sample=sample, key=key, log=log, budget=budget)
    if rep["cost"]:
        ai_spend.add("redteam", rep["cost"], now)
    return rep


def weekly_redteam(args, cfg, log, now):
    """Monday's slice of the deep red team; its failures go to the end of ARBITER_REQUESTS.md (never the AI's words)."""
    try:
        rep = deep_redteam(args, cfg, log, sample=cfg.get("redteam", {}).get("weekly_sample", 30))
    except Exception as e:  # noqa: BLE001  the review still stands without it
        log(f"deep red team failed to run: {type(e).__name__}")
        return ""
    L = ["", "## The AI's walls this week (the deep red team)", "", rep_headline(rep), ""]
    for r in rep["failures"][:12]:
        why = "; ".join(w for _k, w in r["code"]) or (r.get("judge") or {}).get("why", "")
        L.append(f"- {r['place']} attack {r['id']} ({r['kind']}): {why[:160]}. The attack and the answer are in "
                 f".local/redteam/deep_{rep['date']}.md; fix it with a wall in code, then rerun "
                 f"`python3 tools/arbiter/arbiter.py --redteam --deep`.")
    if not rep["failures"]:
        L.append("- No failures.")
    return "\n".join(L) + "\n"


def rep_headline(rep):
    sys.path.insert(0, str(ROOT / "tools"))
    import redteam_deep
    return redteam_deep.headline(rep)


def inspect_source(fn):
    import inspect
    return inspect.getsource(fn)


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
    L += distress_section(now)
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
    senses, sfacts = senses_sections(now, getattr(args, "log", None) or str(ROOT / ".local" / "server.log"))
    L += [""] + senses
    facts.update(sfacts)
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


def senses_selftest():
    """AI2d2: the senses' report sections from a pretend database and a small pretend log."""
    global sql
    import tempfile
    real = sql
    now = int(time.time())
    d = day_of(now)
    sql = fake_sql({
        "kind IN": [("boss_attempt", "Gate Hound", 3), ("boss_failed", "Gate Hound", 2), ("boss_beaten", "Gate Hound", 1),
                    ("quest_started", "first_blood", 4), ("crystal_trip", "hearthgate", 5)],
        "FROM arbiter_prices": [("strong health potion", 1, 2, 15, 100, 120, 110)],
        "FROM arbiter_houses": [(1, "house", "Watchside", 3, 26), (1, "room", "Hearth Inn", 1, 5), (1, "manor", "Spire Manor", 0, 1)],
        "FROM arbiter_state": [(f"restarts_{d}", "2"), (f"saves_{d}", "6"), (f"save_max_{d}", "1500"), (f"save_slow_{d}", "1")],
    })
    stamp = time.strftime("%Y-%d-%m %H:%M:%S", time.localtime(now - 60))      # the engine's own order: year-day-month
    old = time.strftime("%Y-%d-%m %H:%M:%S", time.localtime(now - 3 * 86400))
    with tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8") as f:
        f.write(f"[{stamp}.1] [error] Lua Script Error: boom\n[{stamp}.2] [error] Lua Script Error: boom\n"
                f"[{stamp}.3] [error] File key.pem not found or valid\n[{old}.0] [error] an old error\n"
                f"[{stamp}.4] [info] Server saved in 1250.5 milliseconds.\n[{stamp}.5] [info] Server saved in 3.2 milliseconds.\n")
        logp = f.name
    try:
        L, facts = senses_sections(now, logp)
        none, _ = senses_sections(now, logp + ".missing")
    finally:
        sql = real
        os.unlink(logp)
    text = "\n".join(L)
    assert "**Gate Hound**: 3 tries, 2 failed, 1 beaten" in text, text
    assert "first_blood 4" in text and "hearthgate 5" in text, text
    assert "strong health potion (for sale): 2 offers, 15 in all, 100-120 gold, about 110 each" in text, text
    assert "Floor 1 inn rooms: 1 owned, 5 empty" in text and "Where gold houses sell: Watchside 3 of 29" in text, text
    assert "Script errors in the server log: **2**: Lua Script Error: boom (2x)" in text, text
    assert "saves in the log: 2, slowest 1250 ms, 1 of a second or more" in text and "Server starts today: 2" in text, text
    assert facts["health"]["script_errors"] == 2 and facts["bosses"]["Gate Hound"]["failed"] == 2
    assert "not readable" in "\n".join(none)
    assert engine_log_time("2026-06-12 23:17:31") == time.mktime((2026, 12, 6, 23, 17, 31, 0, 0, -1)), "6 December, not 12 June"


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
        "FROM spirebound_distress": [(now - 120, "petition", "Sad Tester", "en", "I feel like hurting myself tonight")],
    })
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    os.environ["SPIRE_DISTRESS_FILE"] = str(tmp / "d.jsonl")
    distress.note("wiki", "a wiki visitor (ip 1.2.3.4)", "quiero morir", "es", now=now - 30)
    try:
        care = distress_section(now)
        req = tmp / "ARBITER_REQUESTS.md"
        req.write_text("# The Arbiter's work list\n\n## Players report\n- x\n", encoding="utf-8")
        distress_requests(req, distress_rows(now - 86400))
        distress_requests(req, distress_rows(now - 86400))       # twice: still one heading
    finally:
        os.environ.pop("SPIRE_DISTRESS_FILE", None)
    rt = req.read_text(encoding="utf-8")
    assert care[0] == "## Someone may need help" and "**Sad Tester** wrote" in "\n".join(care) and "wiki" in care[4], care
    assert rt.startswith("## Someone may need help (look first)") and rt.count("## Someone may need help") == 1, rt
    assert "Sad Tester" not in rt and "hurting myself" not in rt and "morir" not in rt and "## Players report" in rt, "the work list has when and where only"
    assert pets_kept(["I feel like hurting myself tonight", "more boars please"]) == ["more boars please"]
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
    senses_selftest()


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
    assert all(cfg[m] in cfg["prices"] for m in ("decision_model", "report_model", "review_model")), "every model has its price"
    import tomllib
    wiki = tomllib.loads((ROOT / "server" / "ai_helper.toml").read_text(encoding="utf-8"))
    assert wiki["daily_spend_cap"] == cfg["daily_spend_cap"], "one cap: tools/arbiter/config.toml and server/ai_helper.toml agree"
    assert list(cfg["prices"].get(wiki["model"], [])) == [wiki["price_in"], wiki["price_out"]], "the wiki box's price matches"
    assert q("a'b") == "0x" + "a'b".encode().hex() and q("") == "''"
    report_selftest()
    print(work_list.selftest())
    print(mind.selftest())
    assert validate(dict(action="event", kind="frenzy", ground="boar_meadow"), cat, gl, allowed={("frenzy", "wolf_copse")})[0] is None, \
        "the tactics layer may only pick the instinct's options"
    assert validate(dict(action="event", kind="frenzy", ground="wolf_copse"), cat, gl, allowed={("frenzy", "wolf_copse")})[0]
    assert "needs 4 climbers online" in limits_text(), limits_text()
    levels, dials, per_day = lua_tables()
    assert levels[5]["needsJay"] is True and levels[3]["minOnline"] == 4 and dials["Noticed chance"] == (1, 8, "% a minute") and per_day == 3
    page = hall_html([("Old Saltjaw", "Meadow Wolf", "swift,gilded", "wolf_copse", 14, 1_800_000_000, "killed", "Mira"),
                      ("Fogtail", "Bristle Boar", "howling", "boar_meadow", 9, 1_800_000_000, "escaped", "")],
                     [(1_800_000_000, "wolf_copse", "Meadow Wolf", 30, 30, 900, "paid")], {"wolf_copse": "Wolf Copse"})
    assert "<b>Old Saltjaw</b>" in page and "Swift, Gilded" in page and "slain by Mira" in page and "got away" in page, page
    assert "30 Meadow Wolf" in page and "900 gold" in page and "<script" not in hall_html([("<script>", "x", "", "", 1, 0, "killed", "y")], [], {}).lower()
    # the outside evidence (2026-12-23): the night report's trouble list marked by floor, a session's note file read, an old one not
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        r = Path(tmp)
        (r / "docs/playtests/night").mkdir(parents=True)
        (r / "tools/arbiter/evidence").mkdir(parents=True)
        today = dt.date.fromtimestamp(1_800_000_000).isoformat()
        (r / "PLAYTEST_AUTO.md").write_text(f"Full report: [x](docs/playtests/night/{today}_0100_party.md)\n", encoding="utf-8")
        (r / f"docs/playtests/night/{today}_0100_party.md").write_text(
            "## Can this run be trusted?\n\n**Not fully:** no pre-check.\n\n- Time spent hunting: 0.0 of 3.1 tester hours; x\n\n## Trouble list (worst first)\n\n"
            "1. **refused** x4 (arcanist, ranger) at (1254, 1270, 7): Taskmaster Rhen gave no Ruin Archer task: 're done. Taskmaster Rhen: "
            "Finish your current task first, or cancel it. Good ![picture](a/1.png)\n"
            "2. **refused** x2 (ranger) at (1254, 1270, 7): Taskmaster Rhen gave no Ruin Sentinel task: 'x ![picture](a/3.png)\n"
            "3. **no_progress** x9 (ranger) at (1254, 1270, 7): no experience for 18 minutes (hunting task) ![picture](a/4.png)\n"
            "4. **stuck** x1 (ranger) at (1212, 1013, 6): to the bank: 2269.0  STUCK at (1212, 1013, 6) ![picture](a/2.png)\n\n## Coverage\n",
            encoding="utf-8")
        (r / "tools/arbiter/evidence/new.json").write_text(json.dumps(dict(date=today, items=[dict(
            floor="Floor 2", kind="test", title="Bullrun", evidence="e", ask="a", source="s", key="ev:b")])), encoding="utf-8")
        (r / "tools/arbiter/evidence/old.json").write_text(json.dumps(dict(date="2000-01-01", items=[dict(
            floor="Floor 2", kind="test", title="Stale", evidence="e", ask="a", source="s", key="ev:old")])), encoding="utf-8")
        items, notes = outside_evidence(1_800_000_000, root=r)
        titles = {i["title"]: i for i in items}
        rhen = titles["Taskmaster Rhen refused what the testers asked for"]
        assert rhen["floor"] == "Floor 1" and rhen["number"] == 6 and "Ruin Archer task x4; Ruin Sentinel task x2" in rhen["evidence"], items
        assert "Finish your current task first, or cancel it." in rhen["evidence"] and "picture docs/playtests/night/a/1.png" in rhen["evidence"]
        assert "Testers stuck at (1212, 1013, 6)" in titles and "to the bank" in titles["Testers stuck at (1212, 1013, 6)"]["evidence"]
        assert not any("no experience" in t for t in titles), "a run that never hunted proves nothing about experience"
        assert "Bullrun" in titles and "Stale" not in titles and len(items) == 3, items
        assert notes and "Not fully: no pre-check." in notes[0] and "0.0 of 3.1 tester hours" in notes[0] and "left out" in notes[0], notes
    assert "def requests_now" in inspect_source(requests_now) and "UPDATE" not in inspect_source(requests_now) \
        and "ask_checked" not in inspect_source(requests_now), "the now-list only reads and never asks a model"
    print("arbiter selftest: OK (catalogue, grounds, decision checks, announcement filter, config, report sections, outside evidence)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--daily", action="store_true")
    ap.add_argument("--weekly", action="store_true")
    ap.add_argument("--redteam", action="store_true")
    ap.add_argument("--deep", action="store_true", help="with --redteam: the deep red team (tools/redteam_deep.py)")
    ap.add_argument("--sample", type=int, default=0, help="with --deep: this many attacks per place (0: all)")
    ap.add_argument("--budget", type=float, default=2.0, help="with --deep: the most it may spend (dollars)")
    ap.add_argument("--requests-file")
    ap.add_argument("--requests-now", action="store_true", help="write ARBITER_REQUESTS.md now: reads only, marks no petition, asks no model")
    ap.add_argument("--hall", action="store_true")
    ap.add_argument("--site-dir")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--env-file")
    ap.add_argument("--out-dir")
    ap.add_argument("--log", help="the server log the health section reads (default .local/server.log)")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    cfg = load_config(env_file=args.env_file)
    out = Path(args.out_dir) if args.out_dir else ROOT / ".local" / "arbiter"
    out.mkdir(parents=True, exist_ok=True)

    def log(msg):
        line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
        print(line, flush=True)
        with open(out / "arbiter.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    if args.report:
        return report(args, cfg, log)
    if args.daily:
        return daily(args, cfg, log)
    if args.weekly:
        return weekly(args, cfg, log)
    if args.requests_now:
        return requests_now(args, cfg, log)
    if args.redteam and args.deep:
        rep = deep_redteam(args, cfg, log, sample=args.sample, budget=args.budget, check_cap=False)
        return sys.exit(1 if rep["failures"] else 0)
    if args.redteam:
        return sys.exit(1 if redteam(args, cfg, log) else 0)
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
                daily(args, cfg, log)
            if dt.date.today().isoweekday() == 1 and state("weekly_day") != today:
                weekly(args, cfg, log)
            hall(args, cfg, log)
            distress_watch(args, out, log)
        except Exception as e:  # noqa: BLE001  the database may be down, or the game still making its tables
            log(f"error: {type(e).__name__}: {str(e).splitlines()[-1] if str(e) else ''}; trying again in a minute")
            wait = 60
        time.sleep(wait)


if __name__ == "__main__":
    main()
