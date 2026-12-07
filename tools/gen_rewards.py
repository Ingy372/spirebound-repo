#!/usr/bin/env python3
"""Writes server/data-spirebound/scripts/spirebound/reward_data.lua from tools/floor1_rewards.py and checks its rules
(design: docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md). Never hand-edit the Lua; change the table
and rerun. `python tools/gen_rewards.py --check` only checks (tools/balance.py --check runs it too).

Checks:
  * no Floor 1 armour drop beats a class armour at tier 5, and every piece can be worn by every class;
  * a ground's armour never pays NPCs more than ARMOUR_GOLD_SHARE of its coins an hour (the gold-fountain guard);
  * Trader Osric never pays more for a piece than any NPC sells it for;
  * the one sidegrade is no stronger than the floor's best shield;
  * every boss row's limit on bad luck is reachable and no tighter than twice its expected wait;
  * every quest reward points at a real quest, keepsake and aura, and no quest gets two.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))
import floor1_rewards as R  # noqa: E402

OUT = ROOT / "server" / "data-spirebound" / "scripts" / "spirebound" / "reward_data.lua"

# armour values from Canary's items.xml (the pieces this table uses); "body" pieces are compared with class armour
ARMOR = {3375: 5, 3367: 4, 3353: 5, 3351: 6, 3369: 8, 3384: 6, 7458: 3, 3574: 1, 3357: 10, 3380: 11, 7463: 10,
         3558: 3, 3362: 2, 3557: 7, 3401: 4, 3552: 1, 7457: 2}
BODY = {3357, 3380, 7463}
SHIELD_DEF = {3430: 19, 3410: 17, 3431: 22, 3413: 23, 3425: 26, 6131: 26}
CLASS_ARMOUR_T5 = 12   # the weakest Floor 1 class armour at tier 5 (the robes: leather 4 + 3 + 5 tiers)
VOCATION_LOCKED = {3360, 3364, 3366, 3370, 3371, 3381, 3382, 3386}   # Tibia's knight/paladin-only pieces


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def quest_ids():
    text = (ROOT / "server/data-spirebound/lib/spirebound/quests.lua").read_text(encoding="utf-8")
    ids = set(re.findall(r'\{ id = "([a-z0-9_]+)", floor = 1', text))
    fc = (ROOT / "server/data-spirebound/lib/spirebound/first_climb.lua").read_text(encoding="utf-8")
    ids |= set(re.findall(r'\{ id = "(fc\d)"', fc))
    return ids, text


def price_list():
    """What Trader Osric pays: tools/junk_prices.py (which already takes in floor1_rewards.PRICES)."""
    import junk_prices
    out = {i: v for _n, i, v in junk_prices.JUNK}
    for i, (_n, v) in R.PRICES.items():
        out.setdefault(i, v)
    return out


def problems():
    out = []
    PRICE = price_list()
    for name, rows in R.ARMOUR_LOOT.items():
        for iid, chance, _m in rows:
            if iid in VOCATION_LOCKED:
                out.append(f"{name}: item {iid} is a knight/paladin-only piece (it belongs to the floors above)")
            if iid in BODY and ARMOR[iid] >= CLASS_ARMOUR_T5:
                out.append(f"{name}: body armour {iid} ({ARMOR[iid]}) is not below a class armour at tier 5")
            if iid not in ARMOR and iid not in SHIELD_DEF:
                out.append(f"{name}: item {iid} has no armour value in gen_rewards.py")
            if not 0 < chance <= 100000:
                out.append(f"{name}: chance {chance} out of range")
            if iid not in PRICE:
                out.append(f"{name}: item {iid} has no price for Trader Osric")
    for name, rows in R.EXTRA_LOOT.items():
        for iid, _c, _m in rows:
            if iid not in PRICE:
                out.append(f"{name}: extra drop {iid} has no price for Trader Osric")
    # Osric never out-pays a shop that sells the same thing
    import gen_npcs
    for d in gen_npcs.NPCS.values():
        for nm, cid, buy, _sell in d.get("shop", []):
            if buy and cid in PRICE and PRICE[cid] > buy:
                out.append(f"Trader Osric would pay {PRICE[cid]} for {nm}, which {d['name']} sells for {buy}")
    # the gold-fountain guard, on the economy model's own kills and coins an hour (Vanguard rows)
    from floor1_plan import CAMPS
    rows = {}
    with open(ROOT / "data/economy_floor1.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["vocation"] == "Vanguard":
                rows[r["id"]] = r
    gold, armour = {}, {}
    for c in CAMPS:
        r = rows.get(c["id"])
        if not r:
            continue
        per_kill = 0.0
        for n, _g, share in c["mix"]:
            for iid, chance, mx in R.ARMOUR_LOOT.get(n, []):
                per_kill += share * chance / 100000 * (mx + 1) / 2 * PRICE.get(iid, 0)
        gold[c["id"]], armour[c["id"]] = float(r["gold_h"]), per_kill * float(r["kills_h"])
    out += R.gold_share_problems(list(gold), gold, armour)
    s = R.SIDEGRADE
    if s["defense"] > R.BEST_SHIELD or s["defense"] + s["armor"] > R.BEST_SHIELD + 1:
        out.append(f"the {s['name']} ({s['defense']} defense + {s['armor']} armour) is stronger than the floor's best shield ({R.BEST_SHIELD})")
    for boss, brows in R.BOSS.items():
        for b in brows:
            wait = R.pity_wait(b["base"], b["cap"])
            if b["cap"] > 2 * wait + 1:
                out.append(f"{boss} {b['id']}: the limit on bad luck ({b['cap']} kills) is more than twice the expected wait ({wait:.1f})")
            if b["kind"] in ("item", "shield") and b["id"] not in R.ITEMS and b["id"] != s["id"]:
                out.append(f"{boss} {b['id']}: no item row")
            if b["kind"] == "aura" and b["id"] not in R.AURAS:
                out.append(f"{boss} {b['id']}: no aura row")
    ids, qtext = quest_ids()
    for qid, q in R.QUESTS.items():
        if qid not in ids:
            out.append(f"quest {qid} is not a Floor 1 quest")
        if q["kind"] == "keepsake" and q["id"] not in R.KEEPSAKES:
            out.append(f"quest {qid}: keepsake {q['id']} has no row")
        if q["kind"] == "aura" and q["id"] not in R.AURAS:
            out.append(f"quest {qid}: aura {q['id']} has no row")
        m = re.search(r'\{ id = "' + qid + r'".*?reward = \{([^}]*)\}', qtext, re.S)
        if m and re.search(r"title|addon|gear|temper", m.group(1)):
            out.append(f"quest {qid} already gives something to keep ({m.group(1).strip()})")
    return out


def render():
    L = ["-- Generated by tools/gen_rewards.py from tools/floor1_rewards.py: change the table there, not this file.",
         "-- Rewards worth keeping (docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md).",
         "SpireRewardData = {}", "", "-- boss rows: each credited fighter rolls each row once per kill; certain after `cap` misses",
         "SpireRewardData.boss = {"]
    for boss, rows in R.BOSS.items():
        L.append(f"\t[{lua_str(boss)}] = {{")
        for b in rows:
            L.append(f"\t\t{{ id = {lua_str(b['id'])}, kind = {lua_str(b['kind'])}, base = {b['base']}, cap = {b['cap']} }},")
        L.append("\t},")
    L.append("}")
    L.append("SpireRewardData.items = {")
    for iid, it in R.ITEMS.items():
        L.append(f"\t[{lua_str(iid)}] = {{ name = {lua_str(it['name'])}, item = {it['item']}, text = {lua_str(it['text'])} }},")
    s = R.SIDEGRADE
    L.append(f"\t[{lua_str(s['id'])}] = {{ name = {lua_str(s['name'])}, item = {s['item']}, text = {lua_str(s['text'])}, "
             f"defense = {s['defense']}, armor = {s['armor']} }},")
    L.append("}")
    L.append("SpireRewardData.auras = {")
    for aid, a in R.AURAS.items():
        eff = ", ".join(f"{c} or {n}" for c, n in a["effects"])
        L.append(f"\t{{ id = {lua_str(aid)}, name = {lua_str(a['name'])}, every = {a['every']}, effects = {{ {eff} }} }},")
    L.append("}")
    L.append("SpireRewardData.keepsakes = {")
    for kid, k in R.KEEPSAKES.items():
        L.append(f"\t{{ id = {lua_str(kid)}, name = {lua_str(k['name'])}, item = {k['item']}, text = {lua_str(k['text'])} }},")
    L.append("}")
    L.append("-- one thing to keep per quest that paid only gold and experience")
    L.append("SpireRewardData.quests = {")
    for qid, q in R.QUESTS.items():
        parts = [f"kind = {lua_str(q['kind'])}"]
        for k in ("id", "title", "name"):
            if k in q:
                parts.append(f"{k} = {lua_str(q[k])}")
        if "item" in q:
            parts.append(f"item = {q['item']}")
        L.append(f"\t[{lua_str(qid)}] = {{ {', '.join(parts)} }},")
    L.append("}")
    L.append("-- the armour ladder, for tests and the wiki (the drops themselves are in the monster files)")
    L.append("SpireRewardData.armour = {")
    for name, rows in R.ARMOUR_LOOT.items():
        L.append(f"\t[{lua_str(name)}] = {{ " + ", ".join(f"{{ {i}, {c} }}" for i, c, _m in rows) + " },")
    L.append("}")
    L.append("if SpireRewards and SpireRewards.init then -- scripts/spirebound/rewards.lua loaded first")
    L.append("\tSpireRewards.init()")
    L.append("end")
    return "\n".join(L) + "\n"


def main():
    probs = problems()
    for p in probs:
        print("PROBLEM:", p)
    if "--check" in sys.argv:
        sys.exit(1 if probs else 0)
    OUT.write_bytes(render().encode("utf-8"))
    print(f"wrote {OUT.name}: {sum(len(v) for v in R.ARMOUR_LOOT.values())} armour drops on {len(R.ARMOUR_LOOT)} monsters, "
          f"{sum(len(v) for v in R.BOSS.values())} boss rows, {len(R.QUESTS)} quest rewards, {len(R.KEEPSAKES)} keepsakes, "
          f"{len(R.AURAS)} auras; {len(probs)} problems")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
