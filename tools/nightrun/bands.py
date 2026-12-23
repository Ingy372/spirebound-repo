#!/usr/bin/env python3
"""What a band run says, class by class (NR16): pace beside the plan from the run's own start, deaths split by where
they happened (a solo route, a party cave, or on the way) and by what killed them, the grounds it chose, how it healed,
when it left a ground, and (for every class, the casters first) what its potions cost beside what the hunt paid.

    python tools/nightrun/bands.py <run folder> [<run folder> ...]     prints Markdown

Sources, each counted once: the night server's records (ledger.json: deaths, levels, experience), the testers' play
clocks (summary.json), the hunting laps (laps.jsonl), the head's notes (<class>_head.log), every client's own log
(client_<class>.txt: where each death happened, what it bought, sold and looted, what it drank) and the trouble list.
The party caves are the levels a ground's design marks party=True (maps/floor1_plan.py), the hunting plan's group areas.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "nightrun"), str(ROOT / "tools"), str(ROOT / "maps")]

NAME = {"vanguard": "Vanguard", "ranger": "Ranger", "arcanist": "Arcanist", "mystic": "Mystic"}
POTION = {"health potion": "health", "strong health potion": "health", "great health potion": "health",
          "mana potion": "mana", "strong mana potion": "mana", "great mana potion": "mana"}


def exp_for(level):
    l = level - 1
    return (50 * l ** 3 - 150 * l ** 2 + 400 * l) // 3


def level_of(exp):
    """The level with its fraction, from experience."""
    lv = 1
    while exp_for(lv + 1) <= exp:
        lv += 1
    return lv + (exp - exp_for(lv)) / max(1, exp_for(lv + 1) - exp_for(lv))


def plan_hours(a, b):
    import report as RP
    return (RP.target_hours(b) or 0) - (RP.target_hours(a) or 0)


def places():
    import floor1_plan as P
    import head as H
    w = H.wp()
    party = {}
    for c in P.CAMPS:
        d = getattr(P, c.get("design") or "", None)
        if isinstance(d, dict) and "levels" in d:
            party[c["id"]] = {z for z, v in d["levels"].items() if v.get("party")}
    boxes = []
    for c in P.CAMPS:
        g = c["id"]
        a, b = w.get(f"ground_{g}_nw"), w.get(f"ground_{g}_se")
        d1, d2 = w.get(f"den_{g}_nw"), w.get(f"den_{g}_se")
        boxes.append((g, c["title"], a, b, d1, d2, party.get(g, set())))
    return boxes


def where(boxes, x, y, z):
    for g, title, a, b, d1, d2, party in boxes:
        if d1 and d2 and z == d1[2] and d1[0] <= x <= d2[0] and d1[1] <= y <= d2[1]:
            return title, "party cave"
        if a and b and a[0] - 3 <= x <= b[0] + 3 and a[1] - 3 <= y <= b[1] + 3:
            return title, "party cave" if z in party else "solo"
    return "on the way", "travel"


def client_facts(f, boxes):
    """Deaths with their place and killer; potions bought (count, gold), coins looted, loot sold; potions drunk."""
    out = dict(deaths=[], bought=collections.Counter(), spent=collections.Counter(), looted=0, sold=0,
               drank=collections.Counter(), heals=0)
    if not f.exists():
        return out
    last_hit = None
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r"due to an attack by (?:an? |the )?(.+?)\.", ln)
        if m:
            last_hit = m.group(1)
        m = re.search(r"DEATH at \((\d+), (\d+), (\d+)\)", ln)
        if m:
            x, y, z = map(int, m.groups())
            out["deaths"].append(dict(at=(x, y, z), place=where(boxes, x, y, z), killer=last_hit))
            last_hit = None
        m = re.search(r"trade: bought (\d+) (.+?) at (\d+) each", ln)
        if m and m.group(2) in POTION:
            k = POTION[m.group(2)]
            out["bought"][k] += int(m.group(1))
            out["spent"][k] += int(m.group(1)) * int(m.group(3))
        m = re.search(r"trade: sold (\d+) (.+?) at (\d+) each", ln)
        if m:
            out["sold"] += int(m.group(1)) * int(m.group(3))
        m = re.search(r"You looted (?:the complete )?(\d+) gold", ln)
        if m:
            out["looted"] += int(m.group(1))
        if "drinking a potion" in ln:
            out["drank"]["health"] += 1
        if "drinking a mana potion" in ln:
            out["drank"]["mana"] += 1
        if re.search(r"heal spell: |\bcast: (dewfall|mending spark|second wind|field dressing|mend other|verdant)", ln):
            out["heals"] += 1
    return out


def unwatched(run, tag, deaths):
    """The server's deaths of this tester that came in the minutes after its client was closed at a phase's end (the
    pre-check's or the hour's: "the run's end" in its head log). A night run does not send the character home first,
    so a client closed in a fight leaves it standing among the monsters, which kill it with no one playing (found
    2026-12-22: 11 of 41 deaths in NR16 and the 2026-12-22 band hours). Returns [(seconds of day, killer)] of those."""
    import datetime
    hl = run / f"{tag}_head.log"
    ends = []
    for ln in (hl.read_text(encoding="utf-8").splitlines() if hl.exists() else []):
        if "the run's end" in ln and re.match(r"\d\d:\d\d:\d\d", ln):
            h, m, sec = map(int, ln[:8].split(":"))
            ends.append(h * 3600 + m * 60 + sec)
    out = []
    for t, _lv, k in deaths:
        d = datetime.datetime.fromtimestamp(t)
        x = d.hour * 3600 + d.minute * 60 + d.second
        if any(0 <= (x - e) % 86400 <= 420 for e in ends):
            out.append((x, k))
    return out


VOC = {"vanguard": "Vanguard", "ranger": "Ranger (arrows)", "arcanist": "Arcanist/Mystic", "mystic": "Arcanist/Mystic"}


def plan_grounds(tag):
    """[(ground id, lo, hi, the economy model's experience an hour for this class)] (data/economy_floor1.csv)."""
    import csv
    out = []
    for r in csv.DictReader(open(ROOT / "data" / "economy_floor1.csv", encoding="utf-8")):
        if r["vocation"] == VOC.get(tag):
            lo, hi = map(int, r["levels"].split("-"))
            out.append((r["id"], lo, hi, int(float(r["xp_h"]))))
    return out


def hour_of(f, boxes, temple, skip=0.0):
    """Where the hour went, from the client's own position lines (one every two seconds): seconds dead (from the death
    to the next login), in town (within 60 tiles of the temple), walking (neither town nor a ground), on a ground with
    monsters next to it or fighting, and on a ground with none; kills (its own loot lines) and each death's last
    seconds (health, whether damage was taking mana, that is a mana shield up). The file holds every client the tester
    ran, one after another, each with its own clock from 0; the first `skip` seconds (the kit-up, before the hour) are
    left out."""
    out = dict(dead=0.0, town=0.0, walk=0.0, fight=0.0, ground=0.0, kills=0, deaths=[])
    if not f.exists():
        return out
    last_t, last_kind, dead_since, recent = None, None, None, collections.deque(maxlen=60)
    seg, prev = 0, -1.0
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*(\d+\.\d+)\s+(.*)", ln)
        if not m:
            continue
        t, rest = float(m.group(1)), m.group(2)
        if t < prev - 5:                         # the next client of the night: a new clock
            seg, last_t, recent = seg + 1, None, collections.deque(maxlen=60)
        prev = t
        if seg == 0 and t < skip:
            continue
        recent.append((t, rest))
        if rest.startswith("loot: Loot of "):
            out["kills"] += 1
        if rest.startswith("DEATH at"):
            mm = re.search(r"\((\d+), (\d+), (\d+)\)", rest)
            x, y, z = map(int, mm.groups())
            hp = [int(h) for tt, r in recent if t - tt <= 12 for h in re.findall(r"health (\d+)%", r)]
            shield = any(re.search(r"You lose \d+ mana due to", r) for tt, r in recent if t - tt <= 12)
            killer = next((k for tt, r in reversed(recent) for k in re.findall(r"You lose \d+ hitpoints due to an attack by (?:an? |the )?(.+?)\.", r)), None)
            out["deaths"].append(dict(t=t, place=where(boxes, x, y, z)[0], killer=killer, low=min(hp) if hp else None,
                                      shield=shield))
            dead_since, last_t = t, None
            continue
        if rest.startswith("in game as") and dead_since is not None:
            out["dead"] += t - dead_since
            dead_since = None
        mm = re.match(r"at \((\d+), (\d+), (\d+)\)\s+health \d+%\s+in sight (\d+)\s+next to you (\d+)", rest)
        if not mm:
            continue
        x, y, z, sight, near = map(int, mm.groups())
        if last_t is not None and last_kind:
            out[last_kind] += min(10.0, t - last_t)
        place, kind = where(boxes, x, y, z)
        if kind == "travel":
            last_kind = "town" if abs(x - temple[0]) + abs(y - temple[1]) <= 60 else "walk"
        else:
            last_kind = "fight" if near or "fighting" in rest else "ground"
        last_t = t
    return out


def money(run, summary, facts, trips, boxes):
    """(The lead, 2026-12-22, for Jay's rule Q154: casters may lose money on mana "as long as the burn isnt ridiculous")
    each class's gold earned (coins looted and loot sold) against gold spent on potions, net per town trip and per hour
    hunted (on a ground, fighting or not), potions drunk a minute fighting, and mana spent per kill (the client's own
    totals, every client of the run added up)."""
    import head as H
    temple = H.places().get("temple hearthgate") or (1232, 1285, 7)
    L = ["", "**Gold earned against gold spent on potions** (each client's own lines; the casters' question, Q154):", "",
         "| Class | Town trips | Earned | Spent on potions | Net | Net per trip | Hours hunted | Net per hour hunted | "
         "Health / mana potions drunk a minute fighting | Mana spent per kill |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for tag in summary:
        f, n = facts[tag], max(1, trips[tag])
        earned = f["looted"] + f["sold"]
        spent = f["spent"]["health"] + f["spent"]["mana"]
        net = earned - spent
        skip = 60 * float(((json.loads((run / "run.json").read_text(encoding="utf-8")).get("kit_up") or {}).get(tag) or {}).get("minutes") or 0)
        h = hour_of(run / f"client_{tag}.txt", boxes, temple, skip)
        hunted = (h["ground"] + h["fight"]) / 3600
        fmin = max(1e-9, h["fight"] / 60)
        mana = kills = 0
        cf = run / f"client_{tag}.txt"
        if cf.exists():
            for ln in cf.read_text(encoding="utf-8", errors="replace").splitlines():
                m = re.search(r"WHOLE RUN: .*kills (\d+),.*mana spent (\d+)", ln)
                if m:
                    kills, mana = kills + int(m.group(1)), mana + int(m.group(2))
        L.append(f"| {NAME.get(tag, tag)} | {trips[tag]} | {earned:,} | {spent:,} | {net:,} | {net // n:,} | {hunted:.2f} | "
                 f"{(net / hunted if hunted else 0):,.0f} | {f['drank']['health'] / fmin:.2f} / {f['drank']['mana'] / fmin:.2f} | "
                 f"{(mana / kills if kills else 0):.0f} |")
    return L


def carrying(run, summary, facts, boxes):
    """(The lead, 2026-12-22) per class and level, from the head's "supplies" line after each town trip: capacity, what
    the worn gear and the bag weigh, the room left, the potions carried, and the minutes of fighting they buy at the
    drink rate this run measured (health potions for the fighters, mana potions for the casters)."""
    import head as H
    temple = H.places().get("temple hearthgate") or (1232, 1285, 7)
    L = ["", "**What each class can carry** (after each town trip; capacity from its own client, or from the vocations "
         "file where marked; minutes = potions carried / potions drunk a minute fighting this run):", "",
         "| Class | Level | Capacity | Worn gear | Bag | Room left | Health / mana potions carried | Minutes of fighting they buy |",
         "|---|---|---|---|---|---|---|---|"]
    for tag in summary:
        f = run / f"{tag}_head.log"
        if not f.exists():
            continue
        last = {}
        for ln in f.read_text(encoding="utf-8").splitlines():
            m = re.search(r"\] supplies (\{.*\})", ln)
            if m:
                d = json.loads(m.group(1))
                last[d.get("level")] = d
        if not last:
            continue
        skip = 60 * float(((json.loads((run / "run.json").read_text(encoding="utf-8")).get("kit_up") or {}).get(tag) or {}).get("minutes") or 0)
        h = hour_of(run / f"client_{tag}.txt", boxes, temple, skip)
        fmin = max(1e-9, h["fight"] / 60)
        caster = tag in ("arcanist", "mystic")
        rate = facts[tag]["drank"]["mana" if caster else "health"] / fmin
        for lv in sorted(k for k in last if k is not None):
            d = last[lv]
            carried = d["mana"] if caster else d["health"]
            mins = f"{carried / rate:.0f}" if rate > 0 else "no drinking measured"
            L.append(f"| {NAME.get(tag, tag)} | {lv} | {d['cap_total']:,.0f} oz" + (" (vocations)" if d.get("cap_from") != "client" else "")
                     + f" | {d['worn']:,.0f} oz | {d['bag']:,.0f} oz | {d['free']:,.0f} oz | {d['health']} / {d['mana']} | {mins} |")
    return L


def rotation_played(run, summary):
    """(The lead, 2026-12-22) the rotation that was really played, per class: casts, mana and damage by spell, and the
    damage each spell did for its mana (the game's "loses N hitpoints due to your attack" lines within a second of a
    cast are that spell's; the rest is the weapon's)."""
    L = ["", "**The spells each class really cast** (damage measured from the game's damage lines):", ""]
    for tag, s in summary.items():
        sp = {w: u for w, u in (s.get("spells") or {}).items() if u.get("used") or u.get("damage")}
        if not sp:
            continue
        L += [f"*{NAME.get(tag, tag)}*", "", "| Spell | Casts | Mana spent | Damage | Damage for each mana |", "|---|---|---|---|---|"]
        for w, u in sorted(sp.items(), key=lambda kv: -(kv[1].get("damage") or 0)):
            mana, dmg = u.get("mana", 0), u.get("damage", 0)
            dpm = f"{dmg / mana:.1f}" if mana else ("free" if dmg else "-")
            L.append(f"| {u.get('name') or w} | {u.get('used', 0):,} | {mana:,} | {dmg:,} | {dpm} |")
        L.append("")
    return L


def tasks_and_unlocks(run, summary):
    """(Jay, 2026-12-22) hunting tasks taken and paid (task gold an hour of play, apart from kills), quests taken and
    reported, and every unlock a tester reached and skipped, with why."""
    L = ["", "**Hunting tasks, quests and unlocks:**", ""]
    for tag in summary:
        f = run / f"{tag}_head.log"
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        hours = max(1e-9, (summary[tag].get("played") or 0) / 3600)
        paid = [int(g) for g in re.findall(r"hunting task handed in: .*?, (\d+) gold", text)]
        taken = len(re.findall(r"hunting task taken:", text))
        q_t, q_r = len(re.findall(r"quest taken:", text)), len(re.findall(r"quest reported:", text))
        skipped = sorted(set(re.findall(r"unlock skipped: ([^\n]+)", text)))
        txp = re.findall(r"TASKS (daily \d+ of \d+|past the day's dailies) paid (\d+) experience", text)
        dailies = sum(1 for k, _ in txp if k.startswith("daily"))
        L.append(f"- {NAME.get(tag, tag)}: {taken} hunting tasks taken, {len(paid)} handed in for {sum(paid):,} gold "
                 f"({sum(paid) / hours:,.0f} gold an hour of play, apart from kills) and {sum(int(x) for _, x in txp):,} "
                 f"task experience ({dailies} dailies, {len(txp) - dailies} past them; apart from kill experience); "
                 f"{q_t} quests taken, {q_r} reported.")
        for line in skipped:
            L.append(f"  - skipped: {line}")
    return L


def where_the_hour_went(run, summary, troubles, laps, boxes, ledger):
    """For each class: the hour split, kills a minute while fighting, what ended its laps, the grounds against the
    plan's best for its level, and every death (monster, ground, potions left, health, mana shield)."""
    import head as H
    temple = H.places().get("temple hearthgate") or (1232, 1285, 7)
    L = ["", "**Where each hour went** (from each client's own position every two seconds; \"fighting\" = a monster next "
         "to it or attacking; kills = its own loot lines):", "",
         "| Class | Walking | In town | Dead | On a ground, quiet | Fighting | Kills a minute fighting | What ended its laps |",
         "|---|---|---|---|---|---|---|---|"]
    detail = []
    for tag in summary:
        skip = 60 * float(((json.loads((run / "run.json").read_text(encoding="utf-8")).get("kit_up") or {}).get(tag) or {}).get("minutes") or 0)
        h = hour_of(run / f"client_{tag}.txt", boxes, temple, skip)
        tot = max(1.0, h["walk"] + h["town"] + h["dead"] + h["ground"] + h["fight"])
        pct = lambda k: f"{h[k] / 60:.0f} min ({h[k] / tot:.0%})"
        ends = collections.Counter(re.sub(r".* ended after \w+: ", "", ln.split("] ", 1)[1])
                                   for ln in (run / f"{tag}_head.log").read_text(encoding="utf-8").splitlines()
                                   if "lap of" in ln and " ended after " in ln) if (run / f"{tag}_head.log").exists() else {}
        L.append(f"| {NAME.get(tag, tag)} | {pct('walk')} | {pct('town')} | {pct('dead')} | {pct('ground')} | {pct('fight')} | "
                 f"{h['kills'] / max(1, h['fight'] / 60):.1f} | " + ", ".join(f"{k} {n}" for k, n in ends.most_common(4)) + " |")
        mine = [l for l in laps if l["tester"] == tag]
        lv = max([l["level"] for l in mine] or [0])
        lv0 = min([l["level"] for l in mine] or [0])
        plan = plan_grounds(tag)
        used = collections.Counter(l["ground"] for l in mine)
        bests = []
        for level in sorted({lv0, lv}):
            fit = [g for g in plan if g[1] <= level <= g[2]]
            if fit:
                b = max(fit, key=lambda g: g[3])
                bests.append(f"at level {level} the plan's best is {b[0]} ({b[3]:,} xp an hour)")
        chose = ", ".join(f"{g} ({next((p_[3] for p_ in plan if p_[0] == g), 0):,} in the plan; {n} laps)" for g, n in used.most_common())
        dd = [t for t in troubles if t["kind"] == "death" and t["tester"] == tag]
        dl = []
        seen = list(h["deaths"])
        for tr in dd[len(seen):]:                # a death whose client log was lost with a restart: the head's record
            w = tr["what"]
            g = re.search(r"during '(.+?)(?: hunt)?'", w)
            k = re.search(r"attack by (?:an? |the )?(.+?)\.", w)
            seen.append(dict(place=(g.group(1) if g else "?") + " (client log lost)", killer=k.group(1) if k else None,
                             low=None, shield=None))
        rec = (ledger.get("testers") or {}).get(tag, {}).get("deaths") or []
        left = unwatched(run, tag, rec)
        for _t, _lv, k in rec[len(seen):]:      # and one neither kept: the server's own record (killer only)
            seen.append(dict(place="? (no client log)" + (", killed after its client closed (not a tester's death)" if left else ""),
                             killer=k, low=None, shield=None))
            left = left[1:]
        for i, d in enumerate(seen):
            tr = dd[i]["what"] if i < len(dd) else ""
            pots = re.search(r"potions left (\d+); mana potions left (\d+)", tr) or re.search(r"potions left (\d+)", tr)
            pl = (f"{pots.group(1)} health, {pots.group(2)} mana potions left" if pots and pots.lastindex == 2
                  else f"{pots.group(1)} health potions left" if pots else "potions not recorded")
            dl.append(f"{d['killer'] or 'unknown'} at {d['place']}; {pl}; "
                      + (f"lowest health seen in its last 12 seconds {d['low']}%; " if d["low"] is not None else "")
                      + ("shield unknown" if d["shield"] is None else "damage was taking mana (shield up)" if d["shield"]
                         else "no damage taken as mana (no shield up)"))
        detail.append(f"- {NAME.get(tag, tag)}: chose {chose or 'nothing'}; " + "; ".join(bests) + "."
                      + ("" if not dl else " Deaths: " + " | ".join(dl) + "."))
    return L + ["", "**Grounds against the plan, and each death:**", ""] + detail


def section(run: Path) -> str:
    import head as H
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    summary = json.loads((run / "summary.json").read_text(encoding="utf-8")) if (run / "summary.json").exists() else {}
    ledger = json.loads((run / "ledger.json").read_text(encoding="utf-8")) if (run / "ledger.json").exists() else {}
    laps = [json.loads(x) for x in (run / "laps.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] \
        if (run / "laps.jsonl").exists() else []
    troubles = [json.loads(x) for x in (run / "troubles.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] \
        if (run / "troubles.jsonl").exists() else []
    boxes = places()
    grounds = {g["id"]: g for g in H.grounds()}
    start = meta.get("start_records") or {}
    L = [f"### From level {meta.get('from_level')}: run `{run.name}` (game commit `{meta.get('commit')}`)", ""]
    pc = meta.get("precheck") or {}
    L.append(f"Pre-check: {'passed' if pc.get('passed') else 'failed: ' + '; '.join(pc.get('why', []))}. "
             f"Kit-up: " + "; ".join(f"{NAME.get(k, k)} weapon tier {v.get('tier')} ({v.get('minutes')} min)"
                                     for k, v in (meta.get("kit_up") or {}).items()) + ".")
    L += ["", "| Class | Hours | Level, start to end | Plan's hours for that | Off by | XP per hour hunting | Deaths | Deaths per hour |"
          " Of those, killed after its client closed |",
          "|---|---|---|---|---|---|---|---|---|"]
    facts = {}
    for tag, s in summary.items():
        rec = (ledger.get("testers") or {}).get(tag, {})
        b = start.get(tag) or {}
        a_lv = level_of(b.get("experience") or exp_for(meta.get("from_level") or 1))
        z_lv = level_of(rec.get("experience") or b.get("experience") or 0)
        h = (s.get("played") or 0) / 3600
        ph = plan_hours(a_lv, z_lv)
        off = f"{(h - ph) / ph:+.0%}" if ph > 0.02 else "no level's worth gained"
        mine = [l for l in laps if l["tester"] == tag]
        xph = int(sum(l["xp"] for l in mine) * 3600 / max(60, sum(l["secs"] for l in mine)))
        d = len(rec.get("deaths") or [])
        u = len(unwatched(run, tag, rec.get("deaths") or []))
        L.append(f"| {NAME.get(tag, tag)} | {h:.2f} | {a_lv:.1f} to {z_lv:.1f} | {ph:.2f} | {off} | {xph:,} | {d} | {d / max(h, 0.01):.1f} | {u} |")
        facts[tag] = client_facts(run / f"client_{tag}.txt", boxes)
    # deaths by place and killer
    L += ["", "**Deaths by place and by what killed them** (place from each client's own log; the count beside the "
          "server's records):", ""]
    for tag in summary:
        rec = (ledger.get("testers") or {}).get(tag, {})
        ds = facts[tag]["deaths"]
        if not ds and not rec.get("deaths"):
            L.append(f"- {NAME.get(tag, tag)}: no deaths.")
            continue
        kinds = collections.Counter(x["place"][1] for x in ds)
        by = collections.Counter(f"{x['place'][0]} ({x['place'][1]})" for x in ds)
        killers = collections.Counter(k for _t, _l, k in rec.get("deaths") or [])
        L.append(f"- {NAME.get(tag, tag)}: {len(rec.get('deaths') or [])} deaths (server); places known for {len(ds)}: "
                 + ", ".join(f"{n} {k}" for k, n in kinds.most_common()) + ". Where: "
                 + ", ".join(f"{k} {n}" for k, n in by.most_common()) + ". Killed by: "
                 + ", ".join(f"{k} {n}" for k, n in killers.most_common()) + ".")
    # grounds chosen
    L += ["", "**Grounds chosen** (minutes, laps, experience; the ground's posted levels and type against the tester's level):", ""]
    for tag in summary:
        mine = [l for l in laps if l["tester"] == tag]
        per = collections.OrderedDict()
        for l in mine:
            e = per.setdefault(l["ground"], dict(secs=0, laps=0, xp=0, lv=set()))
            e["secs"] += l["secs"]
            e["laps"] += 1
            e["xp"] += l["xp"]
            e["lv"].add(l["level"])
        parts = []
        for g, e in per.items():
            gg = grounds.get(g, {})
            fit = all(gg.get("lo", 0) <= lv <= gg.get("hi", 99) + 2 for lv in e["lv"])
            parts.append(f"{gg.get('title', g)} ({gg.get('lo')}-{gg.get('hi')}, {gg.get('type')}{', ' + gg['cls'] if gg.get('cls') else ''}): "
                         f"{e['secs'] // 60} min, {e['laps']} laps, {e['xp']:,} xp" + ("" if fit else " **outside its level**"))
        L.append(f"- {NAME.get(tag, tag)}: " + ("; ".join(parts) or "no hunting lap finished") + ".")
    # healing and leaving
    L += ["", "**How it healed and when it left:**", ""]
    for tag, s in summary.items():
        sp = s.get("spells") or {}
        heal = {u["name"]: u.get("used", 0) for u in sp.values() if str(u.get("kind", "")).startswith("heal")}
        f = facts[tag]
        notes = [ln.split("] ", 1)[1] for ln in (run / f"{tag}_head.log").read_text(encoding="utf-8").splitlines()
                 if re.search(r"leaving |done with |giving up on |no level or quest progress|second stall", ln)] \
            if (run / f"{tag}_head.log").exists() else []
        L.append(f"- {NAME.get(tag, tag)}: heal spells cast " + (", ".join(f"{k} {v}" for k, v in heal.items()) or "none owned")
                 + f"; health potions drunk {f['drank']['health']}, mana potions {f['drank']['mana']}. Left a ground: "
                 + ("; ".join(notes[:6]) if notes else "never") + ".")
    # potions against income
    trips = {tag: sum(1 for ln in (run / f"{tag}_head.log").read_text(encoding="utf-8").splitlines() if "town trip:" in ln)
             if (run / f"{tag}_head.log").exists() else 0 for tag in summary}
    L += ["", "**Potions against what the hunt paid** (from each client's own trade and loot lines; per town trip):", "",
          "| Class | Town trips | Health potions bought (gold) | Mana potions bought (gold) | Coins looted + loot sold | Potion gold per trip | Income per trip | Deaths with no health potion / no mana potion left |",
          "|---|---|---|---|---|---|---|---|"]
    for tag in summary:
        f, n = facts[tag], max(1, trips[tag])
        inc = f["looted"] + f["sold"]
        dd = [t for t in troubles if t["kind"] == "death" and t["tester"] == tag]
        no_h = sum(1 for t in dd if re.search(r"potions left 0(;|$)", t["what"]))
        no_m = sum(1 for t in dd if "mana potions left 0" in t["what"])
        has_m = any("mana potions left" in t["what"] for t in dd)
        L.append(f"| {NAME.get(tag, tag)} | {trips[tag]} | {f['bought']['health']} ({f['spent']['health']:,}) | "
                 f"{f['bought']['mana']} ({f['spent']['mana']:,}) | {inc:,} | {(f['spent']['health'] + f['spent']['mana']) // n:,} | "
                 f"{inc // n:,} | {no_h} of {len(dd)} / " + (f"{no_m} of {len(dd)}" if has_m else "not recorded") + " |")
    L += money(run, summary, facts, trips, boxes)
    L += carrying(run, summary, facts, boxes)
    L += rotation_played(run, summary)
    L += tasks_and_unlocks(run, summary)
    L += where_the_hour_went(run, summary, troubles, laps, boxes, ledger)
    return "\n".join(L) + "\n"


def main(argv):
    for a in argv:
        print(section(Path(a)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
