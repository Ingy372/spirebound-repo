#!/usr/bin/env python3
"""Writes server/data-spirebound/scripts/spirebound/reward_data.lua from tools/floor1_rewards.py and checks its rules
(design: docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md). Never hand-edit the Lua; change the table
and rerun. `python tools/gen_rewards.py --check` only checks (tools/balance.py --check runs it too).

Checks:
  * no Floor 1 armour drop beats a class armour at tier 5, and every piece can be worn by every class;
  * a ground's armour never pays NPCs more than ARMOUR_GOLD_SHARE of its coins an hour (the gold-fountain guard),
    priced at the best price any shop on an open floor pays (balance.OPEN_FLOORS; CR6), and a warning names what
    opening the next floor would break;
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


def shop_offers():
    """CR6: what every shop pays, by floor: {floor: {item id: (gold, shop name)}}, the best price on each floor. Floor 1:
    tools/gen_npcs.py; Floor 2: Highrest's ladder sellers (tools/gen_gear.py); every floor's own people
    (tools/gen_floor_content.py: its outfitter buys the floor's gear)."""
    import gen_npcs
    import gen_gear
    import gen_floor_content
    out = {}

    def offer(n, cid, gold, shop):
        if gold and gold > out.setdefault(n, {}).get(cid, (0, ""))[0]:
            out[n][cid] = (gold, shop)
    for d in gen_npcs.NPCS.values():
        for _nm, cid, _buy, sell in d.get("shop", []):
            offer(1, cid, sell, d["name"])
    for shop_name in gen_gear.SELLERS_F2:
        for _nm, cid, _buy, sell in gen_gear.shop_rows_f2(shop_name):
            offer(2, cid, sell, shop_name)
    for n, f in gen_floor_content.FLOORS.items():
        for d in gen_floor_content.npc_defs(n, f).values():
            for _nm, cid, _buy, sell in d.get("shop", []):
                offer(n, cid, sell, d["name"])
    return out


def open_price_list(floors):
    """Trader Osric's prices, raised wherever a shop on one of `floors` pays more (the price a seller would get)."""
    price = price_list()
    offers = shop_offers()
    for n in floors:
        for cid, (gold, _shop) in offers.get(n, {}).items():
            if cid in price and gold > price[cid]:
                price[cid] = gold
    return price


def open_floors():
    import balance
    return tuple(balance.OPEN_FLOORS)


def fountain_problems(PRICE):
    """The gold-fountain guard on the economy model's own kills and coins an hour (Vanguard rows), at these prices."""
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
    return R.gold_share_problems(list(gold), gold, armour)


def next_floor_warnings():
    """What opening the next floor would break: the guard at that floor's prices too (a warning, not a failure)."""
    floors = open_floors()
    import gen_floor_content
    later = sorted(n for n in gen_floor_content.FLOORS if n > max(floors))
    if not later:
        return []
    nxt = later[0]
    now = set(fountain_problems(open_price_list(floors)))
    offers = shop_offers().get(nxt, {})
    base = price_list()
    dearer = sorted((cid, g, shop) for cid, (g, shop) in offers.items() if cid in base and g > base[cid])
    out = []
    for p in fountain_problems(open_price_list(floors + (nxt,))):
        if p not in now:
            out.append(f"opening Floor {nxt} would break the gold-fountain guard: {p}")
    if out:
        out.append("  (Floor %d shops that pay more than Trader Osric: %s)" % (nxt, ", ".join(
            f"{shop} {g} for item {cid} (Osric {base[cid]})" for cid, g, shop in dearer)))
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
    # the gold-fountain guard, at the best price any shop on an open floor pays (CR6: Floor 3's outfitter pays 1,800 for
    # plate armour, Osric 400)
    out += fountain_problems(open_price_list(open_floors()))
    out += outfitter_problems()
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


def outfitter_problems():
    """CR6b: no floor's outfitter pays more for a piece that also drops on a lower floor than the best shop down there."""
    import gen_floor_content as F
    out = []
    for n, f in F.FLOORS.items():
        for d in F.npc_defs(n, f).values():
            if not d["name"].startswith("Outfitter"):
                continue
            for nm, cid, _buy, sell in d.get("shop", []):
                if sell and cid in F.lower_drops(n):
                    low = F.lower_best_price(n, cid, {})
                    if low and sell > low:
                        out.append(f"{d['name']} (Floor {n}) pays {sell} for {nm}, which drops lower down and sells there for {low}")
    return out


def selftest():
    """CR6: the guard really uses an open floor's dearer shop (a pretend shop that pays 1,800 for plate armour and the
    steel helmet, as Floor 3's outfitter once did, turns Floor 1 grounds into gold fountains and the check fails).
    CR6b: with every floor open the guard passes, and no outfitter out-pays a lower floor for a piece that drops there."""
    import balance
    global shop_offers
    saved, real = balance.OPEN_FLOORS, shop_offers
    try:
        balance.OPEN_FLOORS = (1, 2)
        base = problems()

        def pretend():
            o = real()
            o[99] = {3357: (1800, "a pretend outfitter"), 3351: (1800, "a pretend outfitter")}
            return o
        shop_offers = pretend
        balance.OPEN_FLOORS = (1, 2, 99)
        caught = [p for p in problems() if p not in base and "armour drops pay" in p]
        shop_offers = real
        balance.OPEN_FLOORS = tuple(range(1, 11))
        every = [p for p in problems() if "armour drops pay" in p]
    finally:
        balance.OPEN_FLOORS, shop_offers = saved, real
    outfit = outfitter_problems()
    ok = bool(caught) and not every and not outfit
    if ok:
        print("gen_rewards selftest: ok, a dearer shop on an open floor is caught (" + "; ".join(caught) + "), every floor "
              "open passes, no outfitter out-pays a lower floor")
    else:
        print("gen_rewards selftest: FAILED", "a dearer shop was not caught" if not caught else "", "; ".join(every + outfit))
    return ok


def main():
    probs = problems()
    for p in probs:
        print("PROBLEM:", p)
    for w in next_floor_warnings():
        print("WARNING:", w)
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--check" in sys.argv:
        sys.exit(1 if probs else 0)
    OUT.write_bytes(render().encode("utf-8"))
    print(f"wrote {OUT.name}: {sum(len(v) for v in R.ARMOUR_LOOT.values())} armour drops on {len(R.ARMOUR_LOOT)} monsters, "
          f"{sum(len(v) for v in R.BOSS.values())} boss rows, {len(R.QUESTS)} quest rewards, {len(R.KEEPSAKES)} keepsakes, "
          f"{len(R.AURAS)} auras; {len(probs)} problems")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
