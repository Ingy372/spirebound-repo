"""The night run's report (design 9): docs/playtests/night/<date>.md, one page first, details after, and the short
PLAYTEST_AUTO.md in the repo root that every Claude session reads after PLAYTEST.md. Built from the records only (no AI).

Pictures stay in .local/nightrun/runs/<run>/shots (screenshots of the real client); the report copies the ones of
the top troubles into docs/playtests/night/<date>/ so they can be looked at from the repo.
"""
from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NIGHT = ROOT / "docs" / "playtests" / "night"
AUTO = ROOT / "PLAYTEST_AUTO.md"
HISTORY = ROOT / ".local" / "nightrun" / "history.json"
FLOOR1_HOURS = 12
# the behaviours each long run relies on (design 14.1); night.py prove writes .local/nightrun/proofs.json
PROOF_NAMES = ("resupply", "weapon10", "yard", "ground_choice", "give_up", "sell_bank", "tier", "attack_one",
               "attack_three", "heal", "quest_step", "party")            # tools/balance.py FLOORS[1]["hours"]
MILESTONE_LEVELS = (10, 15, 20, 25, 30)
CLASS_NAME = {"vanguard": "Vanguard", "ranger": "Ranger", "arcanist": "Arcanist", "mystic": "Mystic"}
PLAIN = {
    "stuck": "got stuck walking", "death": "died", "npc_silent": "an NPC did not answer", "refused": "was refused",
    "item_refused": "could not use an item", "no_next_step": "had nothing to do next", "no_progress": "made no progress",
    "too_easy": "found a ground too easy", "deadly": "found a ground deadly", "supplies_cost": "spent more on supplies than it earned",
    "spell_unused": "owns a spell never worth casting", "client": "client trouble", "server_lag": "server lag",
    "server_error": "server error", "head": "a bug in the tester itself", "npc_missing": "could not find an NPC",
    "fps": "the game ran under two thirds of its frame cap (10 a second for night clients)", "stall": "made no progress for 30 minutes of play",
    "precheck": "failed the pre-check", "chest": "a ground chest gave no answer",
}


def model_hours():
    """Hours to each level by the economy model (ECONOMY.md "Plan" column: a steady player's pace)."""
    text = (ROOT / "ECONOMY.md").read_text(encoding="utf-8")
    pts = [(int(a), float(b)) for a, b in re.findall(r"^\| (\d+) \| ([\d.]+) \|", text, re.M)]
    return sorted(pts)


def target_hours(level):
    pts = model_hours()
    if not pts:
        return None
    if level <= pts[0][0]:
        return pts[0][1] * level / pts[0][0]
    for (l1, h1), (l2, h2) in zip(pts, pts[1:]):
        if l1 <= level <= l2:
            return h1 + (h2 - h1) * (level - l1) / (l2 - l1)
    return pts[-1][1]


def load(run: Path):
    def jl(name):
        f = run / name
        return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []
    summary = json.loads((run / "summary.json").read_text(encoding="utf-8")) if (run / "summary.json").exists() else {}
    meta = json.loads((run / "run.json").read_text(encoding="utf-8")) if (run / "run.json").exists() else {}
    return meta, summary, jl("troubles.jsonl"), jl("laps.jsonl")


def load_ledger(run: Path):
    f = run / "ledger.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


PROOFS = ROOT / ".local" / "nightrun" / "proofs.json"


def totals(meta, summary, ledger, laps):
    """Each count from one source (design 14.7): deaths, level and gold from the server's records for the run
    (ledger.json), hours from the testers' own play clocks. Without a ledger (runs before 2026-12-07) the client's
    numbers are used and the source says so."""
    out = {}
    for tag, s in summary.items():
        rec = (ledger or {}).get("testers", {}).get(tag)
        t = dict(played=s.get("played") or 0, milestones=s.get("milestones") or {})
        if rec is not None:
            t["deaths"] = rec.get("deaths", [])
            t["died"] = len(t["deaths"])
            t["death_src"] = "server records"
            if "level" in rec and ledger.get("snapshot", True):
                t["level"], t["level_src"] = rec["level"], "server records"
            else:
                t["level"], t["level_src"] = s.get("level"), "the client (the server's level was not recorded then)"
            t["gold"] = rec.get("gold")
            t["start_level"] = (ledger.get("start", {}).get(tag) or {}).get("level")
            t["start_gold"] = (ledger.get("start", {}).get(tag) or {}).get("gold")
        else:
            t.update(deaths=None, died=s.get("died") or 0, death_src="the client's counter (no server records kept)",
                     level=s.get("level"), level_src="the client", gold=None, start_level=None, start_gold=None)
        t["stalled"] = sum(l["secs"] for l in laps if l["tester"] == tag and not l.get("xp"))
        t["hunting"] = sum(l["secs"] for l in laps if l["tester"] == tag)
        out[tag] = t
    return out


def death_groups(tot, troubles):
    """The trouble list's deaths, from the same records as the summary (one entry per tester and killer), with a
    picture from the watchdog's own death notes where one matches."""
    out = []
    for tag, t in tot.items():
        if t["deaths"] is None:
            continue
        by = {}
        for _when, lvl, killer in t["deaths"]:
            e = by.setdefault(killer, [0, lvl, lvl])
            e[0] += 1
            e[1], e[2] = min(e[1], lvl), max(e[2], lvl)
        for killer, (n, lo, hi) in by.items():
            lv = f"level {lo}" if lo == hi else f"levels {lo}-{hi}"
            shot = where = None
            for tr in troubles:
                if tr["kind"] == "death" and tr["tester"] == tag and re.sub(r"^(an?|the) ", "", killer.lower()) in tr["what"].lower():
                    shot, where = tr.get("shot"), tr.get("where")
                    if shot:
                        break
            out.append(dict(kind="death", severity=8, what=f"killed by {killer} at {lv} (server records)", testers=[tag],
                            n=n, shot=shot, where=where, key=f"death: {tag} killed by {killer}"))
    return out


def trust(meta, summary, tot, troubles, deaths_listed):
    """The first block: can this run be trusted (design 14.7)."""
    why, lines = [], []
    pc = meta.get("precheck")
    if pc is None:
        lines.append("- Pre-check: not run (the run started before the pre-check existed, or was a short run).")
        why.append("no pre-check")
    elif pc.get("passed"):
        lines.append("- Pre-check: passed (" + "; ".join(pc.get("notes", [])) + ")" if pc.get("notes") else "- Pre-check: passed.")
    else:
        lines.append("- Pre-check: **failed**: " + "; ".join(pc.get("why", [])))
        why.append("the pre-check failed")
    c = meta.get("commit")
    if c and meta.get("frozen"):
        lines.append(f"- Game played: commit `{c}`, frozen for the whole run (the night server, the client's modules and "
                     f"the testers' walking map were all built from that one export).")
    elif c:
        lines.append(f"- Game played: commit `{c}` recorded, but not frozen (the server copied the working folder, so it "
                     f"may hold changes that were never committed).")
        why.append("the game was not frozen to its commit")
    else:
        lines.append("- Game played: not recorded (the server and the testers' map may have come from different code).")
        why.append("the game's commit was not recorded")
    if meta.get("planted"):
        lines.append(f"- A planted fault for checking the run itself: {meta['planted']}.")
        why.append("a planted fault")
    if meta.get("restarted_on_new_code"):
        why.append("the run was restarted onto new code")
    proofs = json.loads(PROOFS.read_text(encoding="utf-8")) if PROOFS.exists() else {}
    passed = sorted(k for k, v in proofs.items() if v.get("result") == "PASS")
    unproven = sorted(set(PROOF_NAMES) - set(passed))
    lines.append(f"- Behaviours proven (`night.py prove`): {len(passed)} of {len(PROOF_NAMES)}"
                 + (f"; unproven: {', '.join(unproven)}" if unproven else ""))
    if unproven:
        why.append(f"{len(unproven)} behaviours unproven")
    played = sum(t["played"] for t in tot.values()) or 1
    stalled = sum(t["stalled"] for t in tot.values())
    hunting = sum(t["hunting"] for t in tot.values())
    lines.append(f"- Time spent hunting: {hunting / 3600:.1f} of {played / 3600:.1f} tester hours; hunting laps that gained "
                 f"no experience: {stalled / 3600:.1f} hours.")
    src = {t["death_src"] for t in tot.values()}
    summed = sum(t["died"] for t in tot.values())
    agree = deaths_listed is None or deaths_listed == summed
    lines.append(f"- Deaths counted from {', '.join(sorted(src)) or 'nothing'}: {summed}; the trouble list shows "
                 f"{summed if deaths_listed is None else deaths_listed}: " + ("they agree." if agree else "**they disagree**."))
    if not agree:
        why.append("the totals disagree")
    if any(t["death_src"] != "server records" for t in tot.values()):
        why.append("deaths not taken from the server's records")
    verdict = "**Yes.**" if not why else "**Not fully:** " + "; ".join(why) + "."
    return ["## Can this run be trusted?", "", verdict, ""] + lines


def rank(troubles):
    """Group the same trouble (kind + tester + first words) and rank by severity, then how often."""
    groups = {}
    for t in troubles:
        key = (t["kind"], re.sub(r"[\d(),.:]+", "#", t["what"])[:60])
        g = groups.setdefault(key, dict(kind=t["kind"], severity=t["severity"], what=t["what"], testers=set(), n=0,
                                         first=t, shot=t.get("shot"), where=t.get("where")))
        g["n"] += 1
        g["testers"].add(t["tester"])
        if not g["shot"] and t.get("shot"):
            g["shot"], g["where"] = t["shot"], t.get("where")
    out = sorted(groups.values(), key=lambda g: (-g["severity"], -g["n"]))
    for g in out:
        g["testers"] = sorted(g["testers"])
        g["key"] = f"{g['kind']}: {re.sub(r'[0-9]+', '#', g['what'])[:80]}"
    return out


def compare(ranked):
    hist = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else {}
    last = set(hist.get("open", []))
    now = {g["key"] for g in ranked}
    return dict(new=sorted(now - last), still=sorted(now & last), fixed=sorted(last - now), had_last=bool(hist)), now


def pace_rows(summary, laps):
    rows = []
    for tag, s in summary.items():
        played_h = (s.get("played") or 0) / 3600
        ms = s.get("milestones") or {}
        cells = []
        for lv in MILESTONE_LEVELS:
            got = ms.get(f"level {lv}")
            tgt = target_hours(lv)
            if got is None:
                cells.append(f"not yet (model {tgt:.1f} h)" if tgt else "not yet")
            else:
                h = got / 3600
                flag = " **(more than 20% off)**" if tgt and abs(h - tgt) > 0.2 * tgt else ""
                cells.append(f"{h:.1f} h (model {tgt:.1f}){flag}")
        mine = [l for l in laps if l["tester"] == tag]
        bands = {}
        for l in mine:
            b = f"{(l['level'] // 5) * 5}-{(l['level'] // 5) * 5 + 4}"
            e = bands.setdefault(b, [0, 0])
            e[0] += l["xp"]
            e[1] += l["secs"]
        xph = "; ".join(f"levels {b}: {int(x * 3600 / max(60, s_))} xp/h" for b, (x, s_) in sorted(bands.items()))
        rows.append((tag, played_h, s.get("level"), cells, xph or "no hunting laps yet", s))
    return rows


def build(run: Path):
    """Everything the page shows, counted once (the self-test checks these numbers)."""
    meta, summary, troubles, laps = load(run)
    ledger = load_ledger(run)
    tot = totals(meta, summary, ledger, laps)
    with_records = {tag for tag, t in tot.items() if t["deaths"] is not None}
    rest = [tr for tr in troubles if not (tr["kind"] == "death" and tr["tester"] in with_records)]
    ranked = sorted(rank(rest) + death_groups(tot, troubles), key=lambda g: (-g["severity"], -g["n"]))
    listed = sum(g["n"] for g in ranked if g["kind"] == "death") if with_records else None
    return meta, summary, troubles, laps, tot, ranked, listed


def potion_rows(summary) -> list:
    """(lead, from trial 1, 2026-12-24) per class and ground: the potions drunk on its trips (by kind, and their gold
    value at the shop's price) beside what the hunting earned in loot, so the morning can tell whether a ground loses
    money or a tester over-drinks. From each tester's trips in summary.json."""
    rows = []
    for tag, s in summary.items():
        by = {}
        for t in (s.get("trips") or []):
            g = by.setdefault(t.get("ground") or "?", dict(n=0, h=0, m=0, value=0, earned=0, lv=set()))
            g["n"] += 1
            g["h"] += t.get("health") or 0
            g["m"] += t.get("mana") or 0
            g["value"] += t.get("value") or 0
            g["earned"] += t.get("earned") or 0
            if t.get("level"):
                g["lv"].add(t["level"])
        for gid, g in sorted(by.items(), key=lambda kv: -kv[1]["value"]):
            lv = f"{min(g['lv'])}-{max(g['lv'])}" if g["lv"] else "?"
            net = g["earned"] - g["value"]
            rows.append(f"| {CLASS_NAME.get(tag, tag)} | {gid} | {lv} | {g['n']} | {g['h']} | {g['m']} | {g['value']} | "
                        f"{g['earned']} | {'+' if net >= 0 else ''}{net} |")
    if not rows:
        return []
    return ["", "## Potions drunk against loot earned, per ground", "",
            "Each row adds up the trips that ended after hunting that ground: potions drunk since the trip before (shop "
            "price: health 50, mana 56) and the loot the hunting brought in. Spending on a full bag is not counted here, "
            "only what was drunk.", "",
            "| Class | Ground | Levels | Trips | Health drunk | Mana drunk | Drunk (gold) | Loot earned (gold) | Net |",
            "|---|---|---|---|---|---|---|---|---|"] + rows


# Jay, 2026-12-26 (Q200: "Yes, use that split"): gold kept after supplies, as a share of the Vanguard's
SPLIT = {"vanguard": 100, "ranger": 70, "arcanist": 30, "mystic": 30}
BANDS = ((1, 19), (20, 34), (35, 999))


def split_table(summary, laps, logs) -> list:
    """Pure: gold kept and experience per hunting hour by class and level band, beside Jay's split. logs: tag -> the
    client's log text (arrows bought, gold dropped and picked up)."""
    rows, pick = [], []
    for lo, hi in BANDS:
        got = {}
        for tag, s in summary.items():
            mine = [x for x in laps if x.get("tester") == tag and lo <= (x.get("level") or 0) <= hi]
            hours = sum(x.get("secs") or 0 for x in mine) / 3600
            trips = [t for t in s.get("trips") or [] if lo <= (t.get("level") or 0) <= hi]
            if hours >= 0.25 and trips:
                got[tag] = dict(h=hours, earned=sum(t.get("earned") or 0 for t in trips) / hours,
                                drunk=sum(t.get("value") or 0 for t in trips) / hours,
                                xp=sum(x.get("xp") or 0 for x in mine) / hours)
        base = got.get("vanguard")
        for tag, g in got.items():
            keep = g["earned"] - g["drunk"]
            share = f"{100 * keep / (base['earned'] - base['drunk']):.0f}%" if base and base["earned"] > base["drunk"] else "-"
            faster = f"{100 * g['xp'] / base['xp'] - 100:+.0f}%" if base and base["xp"] else "-"
            rows.append(f"| {CLASS_NAME.get(tag, tag)} | {lo}-{hi if hi < 999 else ''} | {g['h']:.1f} | {g['earned']:,.0f} | "
                        f"{g['drunk']:,.0f} | {keep:+,.0f} | {share} | {SPLIT.get(tag, '-')}% | {faster} |")
    for tag, text in logs.items():
        dropped = sum(int(x) for x in re.findall(r"\|(\d+) gold coins?\}", text))
        took = sum(int(x) for x in re.findall(r"You (?:only )?looted (?:the complete )?(\d+) (?:gold|of the dropped gold)", text))
        arrows = sum(int(n) * int(e) for n, e in re.findall(r"trade: bought (\d+) (?:\w+ )?arrows? at (\d+) each", text))
        if dropped:
            pick.append(f"- {CLASS_NAME.get(tag, tag)}: {dropped:,} gold dropped, {took:,} picked up"
                        + (f"; {arrows:,} gold spent on arrows (not in the table)" if arrows else "") + ".")
    if not rows and not pick:
        return []
    out = ["", "## Gold kept by class, against Jay's split (Q200)", "",
           "Per hour of hunting: loot sold and gold picked up, less the potions drunk. The share is of the Vanguard's in the "
           "same level band, over whatever grounds each hunted; Jay's split is for the same ground, alone."]
    if rows:
        out += ["", "| Class | Levels | Hours hunted | Earned/h | Potions/h | Kept/h | Share | Target | Experience against the Vanguard |",
                "|---|---|---|---|---|---|---|---|---|"] + rows
    return out + ([""] + pick if pick else [])


def client_logs(run: Path, summary) -> dict:
    out = {}
    for tag in summary:
        f = run / f"client_{tag}.txt"
        if f.exists():
            out[tag] = f.read_text(encoding="utf-8", errors="replace")
    return out


def write(run: Path) -> Path:
    import coverage as CV
    meta, summary, troubles, laps, tot, ranked, listed = build(run)
    date = run.name[:10]
    NIGHT.mkdir(parents=True, exist_ok=True)
    pics = NIGHT / run.name
    cmp_, now_keys = compare(ranked)
    L = [f"# Night playtest {run.name.replace('_', ' ')}", ""]
    L += trust(meta, summary, tot, troubles, listed) + [""]
    L += ["## For Jay", ""]
    if not summary:
        L += ["The run ended before any tester played (see the trouble list)."]
    for tag, s in summary.items():
        t = tot[tag]
        ms = t["milestones"]
        got = ", ".join(k for k in ms) or "no milestone yet"
        frm = f" (from level {t['start_level']})" if t.get("start_level") else ""
        gold = f", {t['gold']:,} gold" + (f" (started with {t['start_gold']:,})" if t.get("start_gold") is not None else "") \
            if t.get("gold") is not None else ""
        L.append(f"- **{CLASS_NAME.get(tag, tag)}**: level {t['level']}{frm}, {t['played'] / 3600:.1f} hours played, "
                 f"{t['died']} deaths{gold}. Reached: {got}.")
    L.append("")
    L.append("(Deaths, levels and gold: " + "; ".join(sorted({f"{x['death_src']} for deaths, {x['level_src']} for levels"
                                                             for x in tot.values()})) + ". Hours: the testers' play clocks.)")
    stopped = (run / "stopped.txt")
    if stopped.exists():
        L.append(f"- The run was stopped early: {stopped.read_text(encoding='utf-8')}.")
    L += ["", "The three worst problems:"]
    for i, g in enumerate(ranked[:3], 1):
        who = ", ".join(CLASS_NAME.get(t, t) for t in g["testers"])
        L.append(f"{i}. The {who} tester {PLAIN.get(g['kind'], g['kind'])} ({g['n']} time{'s' if g['n'] > 1 else ''}): {g['what'][:200]}")
    if not ranked:
        L.append("None found. (This only means the testers met no trouble on what they reached; see Coverage.)")
    # pace
    L += ["", "## Pace (hours played to each level; model = ECONOMY.md's steady-player hours; Floor 1 target "
          f"{FLOOR1_HOURS} hours, tools/balance.py)", "",
          "| Class | Hours played | Level | " + " | ".join(f"Level {l}" for l in MILESTONE_LEVELS) + " |",
          "|---|---|---|" + "---|" * len(MILESTONE_LEVELS)]
    rows = pace_rows(summary, laps)
    for tag, h, lvl, cells, _xph, _s in rows:
        L.append(f"| {CLASS_NAME.get(tag, tag)} | {h:.1f} | {tot[tag]['level']} | " + " | ".join(cells) + " |")
    if meta.get("from_level"):
        n = meta["from_level"]
        L += ["", f"**Band run from level {n}** (design 14.6: the testers were set to level {n} first; "
              + "; ".join(meta.get("prepared") or []) + ")", "",
              "| Class | Hours played | Level reached | The plan's hours from level " + str(n) + " to that level | Off by |", "|---|---|---|---|---|"]
        for tag, h, _lvl, _cells, _xph, _s in rows:
            lv = tot[tag]["level"] or n
            plan = (target_hours(lv) or 0) - (target_hours(n) or 0)
            off = f"{(h - plan) / plan:+.0%}" if plan > 0 else "no level gained"
            L.append(f"| {CLASS_NAME.get(tag, tag)} | {h:.2f} | {lv} | {plan:.2f} | {off} |")
    L += ["", "Experience per hour while hunting:", ""]
    for tag, _h, _l, _c, xph, s in rows:
        other = {k: v for k, v in (s.get("milestones") or {}).items() if not k.startswith("level ")}
        L.append(f"- {CLASS_NAME.get(tag, tag)}: {xph}" + (f"; also {', '.join(f'{k} after {v / 3600:.1f} h' for k, v in other.items())}" if other else ""))
    # classes
    if rows:
        fastest = max(rows, key=lambda r: (r[2] or 0, -r[1]))
        slowest = min(rows, key=lambda r: (r[2] or 0, -r[1]))
        L += ["", "## Class comparison", "",
              f"Fastest: {CLASS_NAME.get(fastest[0])} (level {fastest[2]}). Slowest: {CLASS_NAME.get(slowest[0])} (level {slowest[2]}).", ""]
        for tag, _h, _l, _c, _x, s in rows:
            sp = s.get("spells") or {}
            cast = sorted(((u.get("used", 0), u.get("name")) for u in sp.values()), reverse=True)
            never = [u.get("name") for u in sp.values() if u.get("used", 0) == 0 and u.get("kind") not in ("other", "food")]
            L.append(f"- {CLASS_NAME.get(tag)}: deaths {tot[tag]['died']}, kills seen by the client {s.get('kills') or 0}, "
                     f"health potions drunk {s.get('potions') or 0}, mana potions {s.get('manaPots') or 0}; most cast: "
                     + (", ".join(f"{n} {c}" for c, n in cast[:4] if c) or "nothing")
                     + (f"; owned but never cast: {', '.join(never)}" if never else ""))
            L.append(f"  - lowest frames per second {s.get('fpsMin')}, samples under two thirds of the cap: {s.get('lowFps') or 0}")
    L += split_table(summary, laps, client_logs(run, summary))
    L += potion_rows(summary)
    # troubles
    L += ["", "## Trouble list (worst first)", ""]
    if ranked:
        pics.mkdir(parents=True, exist_ok=True)
    for i, g in enumerate(ranked, 1):
        pic = ""
        if g.get("shot") and i <= 25:
            src = run / g["shot"]
            if src.exists():
                dst = pics / Path(g["shot"]).name
                shutil.copyfile(src, dst)
                pic = f" ![picture]({run.name}/{dst.name})"
        where = f" at {tuple(g['where'])}" if g.get("where") and g["where"][0] is not None else ""
        L.append(f"{i}. **{g['kind']}** x{g['n']} ({', '.join(g['testers'])}){where}: {g['what'][:300]}{pic}")
    if not ranked:
        L.append("No trouble recorded.")
    # coverage
    cov = CV.columns(summary, troubles, laps, run)
    L += ["", "## Coverage (design 7)", "", f"Used and worked: {len(cov['worked'])}. Used and failed: {len(cov['failed'])}. "
          f"Not reached: {len(cov['not_reached'])}.", ""]
    for name, rowsc in (("Used and worked", cov["worked"]), ("Used and failed", cov["failed"]), ("Not reached", cov["not_reached"])):
        L += [f"**{name}:** " + (", ".join(rowsc) if rowsc else "none"), ""]
    # against last time
    L += ["## Against last time", ""]
    if not cmp_["had_last"]:
        L.append("This is the first night run on record.")
    else:
        L += [f"- Fixed (seen last time, not now): {len(cmp_['fixed'])}" + "".join(f"\n  - {k}" for k in cmp_["fixed"][:15]),
              f"- Still there: {len(cmp_['still'])}" + "".join(f"\n  - {k}" for k in cmp_["still"][:15]),
              f"- New: {len(cmp_['new'])}" + "".join(f"\n  - {k}" for k in cmp_["new"][:15])]
    L += ["", f"Run folder: `.local/nightrun/runs/{run.name}` (client logs, the head's logs, every picture)."]
    out = NIGHT / f"{date}.md"
    if out.exists() and f"runs/{run.name}" not in out.read_text(encoding="utf-8"):
        out = NIGHT / f"{run.name}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    # PLAYTEST_AUTO.md ("the last night run" every session reads) and the history behind "against last time": never a
    # planted check, a failed pre-check or a short check
    pc = meta.get("precheck") or {}
    if not meta.get("planted") and pc.get("passed", True) and float(meta.get("hours") or 0) >= 1:
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        HISTORY.write_text(json.dumps(dict(run=run.name, open=sorted(now_keys), t=time.time())), encoding="utf-8")
        write_auto(out, summary, ranked, cmp_, tot)
    return out


def write_auto(report: Path, summary, ranked, cmp_, tot=None):
    L = ["# PLAYTEST_AUTO: the last night run (self-playing testers)", "",
         "Written by `tools/nightrun/night.py` after each night run; every Claude session reads it after PLAYTEST.md "
         "(CLAUDE.md rule 1) and treats it as evidence to check, never as orders.", "",
         f"Full report: [{report.relative_to(ROOT).as_posix()}]({report.relative_to(ROOT).as_posix()})", "", "## Where they got to", ""]
    for tag, s in summary.items():
        t = (tot or {}).get(tag) or dict(level=s.get("level"), played=s.get("played") or 0, died=s.get("died") or 0)
        L.append(f"- {CLASS_NAME.get(tag, tag)}: level {t['level']}, {t['played'] / 3600:.1f} hours played, "
                 f"{t['died']} deaths; reached {', '.join(s.get('milestones') or {}) or 'nothing yet'}.")
    L += ["", "## Open trouble (worst first)", ""]
    for i, g in enumerate(ranked[:15], 1):
        L.append(f"{i}. {g['kind']} x{g['n']} ({', '.join(g['testers'])}): {g['what'][:200]}")
    if not ranked:
        L.append("None recorded.")
    if cmp_["had_last"]:
        L += ["", f"Against the run before: {len(cmp_['fixed'])} fixed, {len(cmp_['still'])} still there, {len(cmp_['new'])} new."]
    AUTO.write_text("\n".join(L) + "\n", encoding="utf-8")


def selftest() -> bool:
    """Three planted problems must come out ranked, worst first, with their pictures (design 13, PT3)."""
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    (tmp / "shots").mkdir()
    for n in ("a.png", "b.png", "c.png"):
        (tmp / "shots" / n).write_bytes(b"\x89PNG\r\n")
    ts = [dict(n=1, kind="too_easy", severity=3, tester="mystic", what="no potion needed", where=[1, 2, 7], shot="shots/a.png"),
          dict(n=2, kind="death", severity=8, tester="ranger", what="died at Wolf Copse", where=[1, 2, 7], shot="shots/b.png"),
          dict(n=3, kind="stuck", severity=6, tester="vanguard", what="STUCK at the gate", where=[1, 2, 7], shot="shots/c.png")]
    r = rank(ts)
    ok = [g["kind"] for g in r] == ["death", "stuck", "too_easy"] and all(g["shot"] for g in r)
    if not ok:
        print("report selftest: ranking wrong:", [g["kind"] for g in r])
    # NR7: the totals add up. A fixture where the client's counter reset (it says 1 death) but the server recorded 3:
    # the summary, the trouble list and the trust block must all say 3, and agree.
    (tmp / "run.json").write_text(json.dumps(dict(start=0, tags=["ranger"], commit="abc1234")), encoding="utf-8")
    (tmp / "summary.json").write_text(json.dumps({"ranger": dict(level=9, played=3600, died=1, milestones={})}), encoding="utf-8")
    (tmp / "troubles.jsonl").write_text("\n".join(json.dumps(x) for x in ts + [
        dict(n=4, kind="death", severity=8, tester="ranger", what="died; due to an attack by an elder sproutling", where=[1, 2, 7], shot="shots/b.png")]),
        encoding="utf-8")
    (tmp / "laps.jsonl").write_text(json.dumps(dict(tester="ranger", ground="g", title="G", level=10, secs=600, xp=0)), encoding="utf-8")
    (tmp / "ledger.json").write_text(json.dumps(dict(snapshot=True, start={"ranger": dict(level=10, gold=100)}, testers={"ranger": dict(
        level=11, gold=130, deaths=[[1, 10, "an elder sproutling"], [2, 10, "an elder sproutling"], [3, 11, "a meadow wolf"]])})),
        encoding="utf-8")
    _m, _s, _tr, _l, tot, ranked, listed = build(tmp)
    blk = "\n".join(trust(_m, _s, tot, _tr, listed))
    ok2 = tot["ranger"]["died"] == 3 and listed == 3 and tot["ranger"]["level"] == 11 and "they agree" in blk \
        and tot["ranger"]["stalled"] == 600 and sum(g["n"] for g in ranked if g["kind"] == "death") == 3 \
        and any(g["shot"] for g in ranked if g["kind"] == "death")
    if not ok2:
        print("report selftest: totals do not add up:", tot["ranger"]["died"], listed, tot["ranger"]["level"], blk)
    shutil.rmtree(tmp, ignore_errors=True)
    return ok and ok2
