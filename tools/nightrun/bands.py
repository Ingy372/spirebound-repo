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
    L += ["", "| Class | Hours | Level, start to end | Plan's hours for that | Off by | XP per hour hunting | Deaths | Deaths per hour |",
          "|---|---|---|---|---|---|---|---|"]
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
        L.append(f"| {NAME.get(tag, tag)} | {h:.2f} | {a_lv:.1f} to {z_lv:.1f} | {ph:.2f} | {off} | {xph:,} | {d} | {d / max(h, 0.01):.1f} |")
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
    return "\n".join(L) + "\n"


def main(argv):
    for a in argv:
        print(section(Path(a)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
