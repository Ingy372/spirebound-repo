#!/usr/bin/env python3
"""Floor 2's economy (roadmap HL8, takes over J5b for Floor 2): the same model as Floor 1's (tools/gen_economy.py),
run on the Highlands' real monsters, grounds and Highrest's shops.

What it does (called by tools/gen_economy.py, which writes the files; tools/balance.py --check runs problems()):
  * gold and loot per hour, by ground and class, from the real Floor 2 monsters (tools/gen_monsters.py) and grounds
    (maps/floor2_plan.py); a party row for each ground's party cave and for the group ground, and one for the Roost;
  * the supply check: a player of the ground's level hunting it for an hour pays for the potions, ammunition and runes
    they use, selling to NPCs only, with supplies at most balance.SUPPLY_MAX_SHARE of what they earn;
  * what each of the 14 Floor 2 materials is for: the Outfitter of Highrest buys every one, and the Quartermaster of
    Highrest turns every one into ammunition or potions (RECIPES; written to lib/spirebound/crafting_floor2.lua);
  * the experience stage above level 50 against Q149 (assumed until Jay answers: Floor 2 lasts 16 to 20 hours, and the
    jump at level 51 is smoothed): hours per level and the total.

Everything here is Claude's call, Jay can veto. Q57 (assumed): crafting is ammunition and potions only, so every
Floor 2 material goes into one of those.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "tools", ROOT / "maps"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import balance  # noqa: E402
import floor2_monsters as F2  # noqa: E402

FLOOR = 2
from highrest_people import QUARTERMASTER, OUTFITTER  # noqa: E402  (Highrest's people, HL5: Quartermaster Tavish, Outfitter Rhosyn)

# Floor 1's measured numbers, kept the same (tools/gen_economy.py asserts they match): each class's kill speed against
# a Vanguard (S1b, measured in the client 2026-11-26), the party a group level is made for, and a party's seconds to
# its next kill (measured in the Smugglers' Cellar).
CLASS_SPEED = {"Vanguard": 1.0, "Ranger (arrows)": 1.3, "Ranger (spears)": 1.3, "Arcanist/Mystic": 1.2}
PARTY = ("Vanguard", "Ranger (arrows)", "Arcanist/Mystic", "Arcanist/Mystic")
PARTY_FIND = 4.8
ROOST_PARTY = ("Vanguard", "Vanguard", "Ranger (arrows)", "Ranger (arrows)", "Arcanist/Mystic", "Arcanist/Mystic")
LOOPS = 2                       # each ground's groups stand once on each of its two loops (maps/wilds.py)
REAL_PLAY = 1.4                 # real play is about 40% slower than the model (Floor 1, Q83)
HOURS_WANTED = (16, 20)         # Q149, assumed until Jay answers: Floor 2 lasts 16 to 20 hours
STEP_AT_51 = (0.9, 1.3)         # level 51 takes 0.9 to 1.3 times as long as level 50 (Q149: the jump smoothed)

# what a Floor 2 hunter drinks and shoots (server/core-overrides/scripts/actions/items/potions.lua): strong potions from
# level 14; great ones need level 80, so nobody on Floor 2 can drink them yet
HP_POT, MP_POT, ARROW, SPEAR, BLANK_RUNE = 236, 237, 3447, 3277, 3147
HP_HEAL, MP_HEAL = 300, 150     # the middle of each potion's roll

# ---------------------------------------------------------------- the materials' uses (Claude's call, Jay can veto)
# The Quartermaster of Highrest makes these (lib/spirebound/crafting_floor2.lua, written from this table). "worth" is
# the cheapest shop price of what comes out, or for things no shop sells a value set here (as Floor 1's sniper arrows):
# onyx arrow 8 (an arrow is 3 at Highrest; onyx hits 38 to the arrow's 25), power bolt 9, enchanted spear 60 (a spear
# is 10 and breaks), burst arrow 10. A material's value to players is the gold its recipe saves, shared over the
# materials (as Floor 1's); each common one comes out at about twice what the Outfitter pays, the rare ones higher.
# "say" is what the player asks for (it must be unique and not inside another recipe's "say").
RECIPES = [
    dict(say="onyx arrows", item=7365, count=100, gold=380, needs=[("strider plume", 4), ("slinger's woven cord", 1)], worth=800),
    dict(say="power bolts", item=3450, count=100, gold=500, needs=[("stonehide plate", 3), ("cutthroat's knife belt", 2)], worth=900),
    dict(say="enchanted spears", item=7367, count=10, gold=190, needs=[("ridge cat pelt", 3), ("hornguard's helm horn", 2)], worth=600),
    dict(say="strong health potions", item=236, count=10, gold=650, needs=[("herd bull hide", 3), ("grazer horn", 2)], worth=None),
    dict(say="strong mana potions", item=237, count=10, gold=580, needs=[("blight stinger", 4), ("wyrmling scale", 1)], worth=None),
    # the rare ones: one roamer's, the two bosses' and the other roamer's, each alone in a big batch
    dict(say="burst arrows", item=3449, count=100, gold=400, needs=[("sunscale shard", 1)], worth=1000),
    dict(say="horn brew", label="20 strong health potions", item=236, count=20, gold=800, needs=[("brute horn", 2)], worth=None),
    dict(say="crown draught", label="20 strong mana potions", item=237, count=20, gold=1260, needs=[("aurochs crown-horn", 1)], worth=None),
    dict(say="fleece-wrapped spears", label="20 enchanted spears", item=7367, count=20, gold=600, needs=[("bellwether fleece", 2)], worth=1200),
]
VALUE_BAND = (1.5, 3.0)         # a common material's value to players, against what the Outfitter pays for it
RARE = {"brute horn", "aurochs crown-horn", "bellwether fleece", "sunscale shard"}


# ---------------------------------------------------------------- the game's data
def _game():
    from gen_monsters import floor_monsters
    from gen_npcs import NPCS
    import highrest_people
    monsters = floor_monsters()
    highrest = highrest_people.shops(mounts=False)                       # Highrest's shops (HL5): what a Floor 2 hunter pays
    price, buyback, cheapest = {}, {}, {}
    for rows in highrest.values():
        for _n, cid, buy, sell in rows:
            if buy:
                price[cid] = min(price.get(cid, buy), buy)
            if sell:
                buyback[cid] = max(buyback.get(cid, sell), sell)
    for rows in [d.get("shop", []) for d in NPCS.values()] + list(highrest.values()):  # the cheapest anywhere (a recipe's worth)
        for _n, cid, buy, _s in rows:
            if buy:
                cheapest[cid] = min(cheapest.get(cid, buy), buy)
    return monsters, price, buyback, cheapest


MONSTERS, PRICE, BUYBACK, CHEAPEST = _game()
MAT_ID = {name: v[0] for name, v in F2.MATERIAL_ITEMS.items()}
NPC_PRICE = F2.material_prices(MONSTERS)                     # what the Outfitter pays (HL7)


def recipes():
    """RECIPES with item ids filled in and each one's worth."""
    out = []
    for r in RECIPES:
        r = dict(r)
        r["worth"] = r["worth"] if r["worth"] is not None else CHEAPEST[r["item"]] * r["count"]
        r["needs_ids"] = [(MAT_ID[m], c) for m, c in r["needs"]]
        r.setdefault("label", f"{r['count']} {r['say']}")
        out.append(r)
    return out


RECIPE_ROWS = recipes()
MAT_VALUE = {}                                               # material -> gold it is worth to a crafting player
for _r in RECIPE_ROWS:
    _units = sum(c for _m, c in _r["needs"])
    for _m, _c in _r["needs"]:
        MAT_VALUE[_m] = max(MAT_VALUE.get(_m, 0), (_r["worth"] - _r["gold"]) / _units)


# ---------------------------------------------------------------- the model (Floor 1's, tools/gen_economy.py)
def dps(level):
    return 4 + level


def drop_value(name):
    """Average per kill: coins, what the Outfitter pays for the rest, and the materials' value to players."""
    gold = npc = mat = 0.0
    mat_ids = {v: k for k, v in MAT_ID.items()}
    for iid, chance, mx in MONSTERS[name].get("loot", []):
        avg = min(1.0, chance / 100000) * (mx + 1) / 2
        if iid == F2.GOLD:
            gold += avg
        elif iid == F2.PLAT:
            gold += avg * 100
        elif iid in mat_ids:
            npc += avg * NPC_PRICE[mat_ids[iid]]
            mat += avg * MAT_VALUE[mat_ids[iid]]
        else:
            npc += avg * BUYBACK.get(iid, 0)                 # potions it drops: no NPC buys them, counted as nothing
    return gold, npc, mat


def hit(name):
    """The monster's strongest hit (melee or its trick), as Floor 1's model uses the melee: stricter for ranged ones."""
    return max((max(abs(a[1]), abs(a[2])) for a in MONSTERS[name]["attacks"]), default=0)


def mix_of(groups, repeat=1):
    out = {}
    for g in groups:
        for m, k in g:
            out[m] = out.get(m, 0) + k * repeat
    return out


def averages(mix):
    n = sum(mix.values())
    hp = sum(MONSTERS[m]["hp"] * k for m, k in mix.items()) / n
    xp = sum(MONSTERS[m]["xp"] * k for m, k in mix.items()) / n
    dv = [sum(drop_value(m)[i] * k for m, k in mix.items()) / n for i in range(3)]
    dmg = sum(hit(m) * k for m, k in mix.items()) / n
    return n, hp, xp, dv, dmg


def supplies(voc, fight_s, kph, taken, share=1.0):
    """Gold an hour for one player's supplies. fight_s: seconds of fighting per kill; taken: damage the player takes an
    hour; share: the player's part of the attacks (1 solo)."""
    attacks = fight_s / 2 * kph * share
    hp_pots = taken * 0.35 / HP_HEAL                          # regeneration and healing spells cover ~65%
    mp_pots = taken * 0.5 / MP_HEAL                           # mages heal with spells, half of that mana from potions
    runes = kph * 0.3 * share                                 # an attack rune for about every third kill
    if voc == "Vanguard":
        return hp_pots * PRICE[HP_POT]
    if voc == "Ranger (arrows)":
        return hp_pots * PRICE[HP_POT] + attacks * PRICE[ARROW]
    if voc == "Ranger (spears)":
        return hp_pots * PRICE[HP_POT] + attacks * 0.03 * PRICE[SPEAR]
    return mp_pots * PRICE[MP_POT] + runes * PRICE[BLANK_RUNE]


def taken_per_hour(dmg, fight_s, kph):
    # half the strongest hit every 2 s while fighting, 60% of hits land, armour soaks 20% (Floor 1's model)
    return dmg / 2 * 0.6 * 0.8 * fight_s / 2 * kph


def solo_rows(c, level=None):
    lo, hi = c["levels"]
    lvl = level or (lo + hi) // 2
    mix = mix_of(c["groups"], LOOPS)
    n, hp, xp, (g, npc, mat), dmg = averages(mix)
    refill = n * 3600 / c["respawn"]
    rows = []
    for voc, speed in CLASS_SPEED.items():
        fight = hp / (dps(lvl) * speed)
        kph = min(3600 / (fight + 8), 300, refill)
        cost = supplies(voc, fight, kph, taken_per_hour(dmg, fight, kph))
        gross = (g + npc) * kph
        rows.append(dict(id=c["id"], ground=c["title"], type=c["type"], kind="solo", levels=f"{lo}-{hi}", level=lvl,
                         vocation=voc, kills_h=round(kph), base_xp_h=round(xp * kph), gold_h=round(g * kph),
                         loot_npc_h=round(npc * kph), materials_market_h=round(mat * kph), supplies_h=round(cost),
                         net_npc_h=round(gross - cost), net_with_trading_h=round(gross + mat * kph - cost),
                         supply_share=round(cost / gross, 2) if gross else 0))
    return rows


def party_rows(gid, title, gtype, levels, mix, refill, party, lvl):
    """One row per class in a party: shared experience, the loot split evenly, the damage spread over the party."""
    n, hp, xp, (g, npc, mat), dmg = averages(mix)
    group_dps = dps(lvl) * sum(CLASS_SPEED[v] for v in party)
    fight = hp / group_dps
    kph = min(3600 / (fight + PARTY_FIND), 300 * len(party), refill)
    vocs = len({v.split(" ")[0] for v in party})
    each_xp = xp * (1 + 0.50 * (len(party) - 1) + 0.10 * (vocs - 1)) / len(party) * kph   # party.lua SpirePartyShare
    taken = taken_per_hour(dmg, fight, kph) / len(party)
    rows = []
    for voc in dict.fromkeys(party):
        cost = supplies(voc, fight, kph, taken, share=1.0 / len(party))
        gross = (g + npc) * kph / len(party)
        rows.append(dict(id=gid, ground=title, type=gtype, kind=f"party of {len(party)}", levels=levels, level=lvl,
                         vocation=voc, kills_h=round(kph), base_xp_h=round(each_xp), gold_h=round(g * kph / len(party)),
                         loot_npc_h=round(npc * kph / len(party)), materials_market_h=round(mat * kph / len(party)),
                         supplies_h=round(cost), net_npc_h=round(gross - cost),
                         net_with_trading_h=round(gross + mat * kph / len(party) - cost),
                         supply_share=round(cost / gross, 2) if gross else 0))
    return rows


def rows():
    from floor2_plan import CAMPS, APEX
    from floor1_plan import CAVE_RESPAWN
    out = []
    for c in CAMPS:
        lo, hi = c["levels"]
        lvl = (lo + hi) // 2
        if c["type"] != "group":                             # a group ground is hunted by a party (Jay, 2026-11-16)
            out += solo_rows(c)
        else:
            mix = mix_of(c["groups"], LOOPS)
            out += party_rows(c["id"], c["title"], "group", f"{lo}-{hi}", mix, sum(mix.values()) * 3600 / c["respawn"],
                              PARTY, lvl)
        if c.get("den_groups"):                              # the ground's party cave, each group twice
            mix = mix_of(c["den_groups"], c.get("den_repeat", 1))
            out += party_rows(c["id"] + "_cave", f"{c['title']}: {c['den']}", "group", f"{lo}-{hi}", mix,
                              sum(mix.values()) * 3600 / CAVE_RESPAWN, PARTY, lvl)
    lo, hi = APEX["levels"]                                  # the Roost: Mesa Wyrmlings, a party of six (HL4's layout
    mix = {FLOOR2_APEX(): 24}                                # is not counted: no respawn limit)
    out += party_rows(APEX["id"], APEX["title"][0].upper() + APEX["title"][1:], "large", f"{lo}-{hi}", mix, 10 ** 6,
                      ROOST_PARTY, (lo + hi) // 2)
    return out


# HL10 mounts (design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md section 5): what The First Saddle
# costs. A halter is "a few coins and a coil of rope" (about a minute of hunting on Floor 2's first ground, solo, at
# the price the poorest class earns); an oat cake, which Wyn sells to riders afterwards, a quarter of that.
HALTER_MINUTES = 1.0
OAT_CAKE_MINUTES = 0.25


def mount_prices():
    """{'halter': gold the ropemaker asks besides the rope, 'oat_cake': Wyn's price}: from the first ground's solo rows."""
    first = min(r["levels"][0] for r in rows())
    low = min(r["net_npc_h"] for r in rows() if r["kind"] == "solo" and r["levels"][0] == first)
    def per(minutes, step):
        return max(step, int(round(low * minutes / 60 / step)) * step)
    return {"halter": per(HALTER_MINUTES, 10), "oat_cake": per(OAT_CAKE_MINUTES, 5)}


def FLOOR2_APEX():
    from floors import FLOORS
    return FLOORS[FLOOR]["apex"]


# ---------------------------------------------------------------- hours per level (Q149)
def ladder_xp(level, party=False):
    """Base experience an hour at the best Floor 2 ground for this level, for a Vanguard (Floor 1's ladder is a
    Vanguard's too). Above the last solo ground's levels (56) the hunter stays there; party=True also counts the group
    ground and the party caves in a party of four."""
    from floor2_plan import CAMPS
    top = max(c["levels"][1] for c in CAMPS if c["type"] != "group")
    best = 0
    for c in CAMPS:
        lo, hi = c["levels"]
        solo_here = c["type"] != "group" and lo <= min(level, top) <= hi
        if solo_here:
            best = max(best, next(r for r in solo_rows(c, level) if r["vocation"] == "Vanguard")["base_xp_h"])
        if party and lo <= min(level, hi) and level >= lo and (solo_here or lo <= level <= hi):
            groups, rep = (c["groups"], LOOPS) if c["type"] == "group" else (c.get("den_groups") or [], c.get("den_repeat", 1))
            if groups:
                best = max(best, party_rows(c["id"], c["title"], "group", "", mix_of(groups, rep), 10 ** 6, PARTY, level)[0]["base_xp_h"])
    return best


def timeline(party=False):
    """[(level, hours plain, hours rested)] from level 35 to 60."""
    lo, hi = 35, 60
    out = []
    for lvl in range(lo, hi):
        step = balance.xp_for(lvl + 1) - balance.xp_for(lvl)
        xp = ladder_xp(lvl, party)
        out.append((lvl, step / (xp * balance.real_stage(lvl, rested=False)), step / (xp * balance.real_stage(lvl))))
    return out


def typical(plain, rested):
    """What a player really spends (Floor 1's measure, Q83): half the hours rested, half not, and real play 40% slower."""
    return (plain + rested) / 2 * REAL_PLAY


# ---------------------------------------------------------------- checks
def problems():
    out = []
    for r in rows():
        if r["net_npc_h"] < 0:
            out.append(f"Floor 2: a {r['vocation']} ({r['kind']}) loses {-r['net_npc_h']} gold an hour at {r['ground']} selling only to NPCs")
        if r["supply_share"] > balance.SUPPLY_MAX_SHARE:
            out.append(f"Floor 2: a {r['vocation']}'s supplies at {r['ground']} eat {r['supply_share']:.0%} of what they earn "
                       f"(at most {balance.SUPPLY_MAX_SHARE:.0%})")
    rs = rows()                                              # Floor 1's rule (balance.reward_problems): a party in a
    target = balance.GROUND_TYPES["group"]["reward"]         # ground's cave out-earns a solo hunter there in experience
    for r in rs:
        if r["id"].endswith("_cave") and r["vocation"] == "Vanguard":
            solo = [x["base_xp_h"] for x in rs if x["id"] == r["id"][:-5] and x["kind"] == "solo"]
            if solo and r["base_xp_h"] < 0.95 * target * sum(solo) / len(solo):
                out.append(f"Floor 2: a party of four in {r['ground']} earns {r['base_xp_h'] / (sum(solo) / len(solo)):.2f}x "
                           f"a solo hunter there, want {target}x")
    used = {m for r in RECIPES for m, _c in r["needs"]}
    for mat in F2.MATERIAL_ITEMS:
        if mat not in used:
            out.append(f"Floor 2: {mat} is a dead drop (no recipe uses it)")
        elif mat not in NPC_PRICE:
            out.append(f"Floor 2: no NPC buys {mat}")
        else:
            ratio = MAT_VALUE[mat] / NPC_PRICE[mat]
            if ratio < VALUE_BAND[0]:
                out.append(f"Floor 2: {mat} is worth {MAT_VALUE[mat]:.0f} to a crafter, too close to the Outfitter's {NPC_PRICE[mat]}: nobody would trade it")
            if mat not in RARE and ratio > VALUE_BAND[1]:
                out.append(f"Floor 2: {mat} is worth {MAT_VALUE[mat]:.0f} to a crafter, over {VALUE_BAND[1]:g} times the Outfitter's {NPC_PRICE[mat]}")
    says = [r["say"] for r in RECIPES]
    for r in RECIPE_ROWS:
        if r["gold"] >= r["worth"]:
            out.append(f"Floor 2 recipe {r['say']}: costs {r['gold']} gold but is only worth {r['worth']}")
        if any(s != r["say"] and r["say"] in s for s in says):
            out.append(f"Floor 2 recipe {r['say']}: its name is inside another recipe's, so a player could never ask for the other")
        if BUYBACK.get(r["item"], 0) * r["count"] > r["gold"]:
            out.append(f"Floor 2 recipe {r['say']}: an NPC buys what comes out for more than the fee (a gold loop)")
    tl = timeline()
    plain = sum(h for _l, h, _r in tl)
    rested = sum(r for _l, _h, r in tl)
    t = typical(plain, rested)
    if not HOURS_WANTED[0] <= t <= HOURS_WANTED[1]:
        out.append(f"Floor 2 takes about {t:.1f} hours of real play (Q149: {HOURS_WANTED[0]} to {HOURS_WANTED[1]})")
    h50 = next(h for lvl, h, _r in tl if lvl == 50)
    h51 = next(h for lvl, h, _r in tl if lvl == 51)
    if not STEP_AT_51[0] <= h51 / h50 <= STEP_AT_51[1]:
        out.append(f"Floor 2: level 51 takes {h51 / h50:.2f} times as long as level 50 (want {STEP_AT_51[0]}-{STEP_AT_51[1]}: Q149)")
    return out


# ---------------------------------------------------------------- outputs
def _lua(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def grounds_of(mat):
    """Where a material drops, in words: the monsters and their grounds."""
    from floor2_plan import CAMPS
    who = [m for m, (mt, _c, _x) in F2.MATERIALS.items() if mt == mat]
    parts = []
    for m in who:
        gs = [c["title"] for c in CAMPS if m in mix_of(c["groups"]) or m in mix_of(c.get("den_groups") or [])]
        label = F2._label(m)
        parts.append(label + (f" ({', '.join(gs[:2])})" if gs else ""))
    return "dropped on Floor 2 by " + (parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1])


def uses_of(mat):
    return [r for r in RECIPE_ROWS if any(m == mat for m, _c in r["needs"])]


LUA_FILE = "server/data-spirebound/lib/spirebound/crafting_floor2.lua"


def lua_text():
    L = ["-- Generated by tools/economy_floor2.py (through tools/gen_economy.py): edit RECIPES there, not this file.",
         "-- Floor 2's crafting (roadmap HL8): Quartermaster Tavish of Highrest turns every Floor 2 material into ammunition",
         "-- or potions. Loaded after crafting.lua.",
         "SpireCraft.where2 = SpireCraft.where2 or {}"]
    for mat in F2.MATERIAL_ITEMS:
        if mat in NPC_PRICE:
            L.append(f"SpireCraft.where2[{MAT_ID[mat]}] = {_lua(grounds_of(mat))}")
    for r in RECIPE_ROWS:
        needs = ", ".join(f"{{ {iid}, {c} }}" for iid, c in r["needs_ids"])
        L.append(f"table.insert(SpireCraft.recipes, {{ npc = {_lua(QUARTERMASTER)}, name = {_lua(r['say'])}, "
                 f"label = {_lua(r['label'])}, item = {r['item']}, count = {r['count']}, gold = {r['gold']}, "
                 f"needs = {{ {needs} }}, worth = {r['worth']} }})")
    return "\n".join(L) + "\n"


def write_lua():
    (ROOT / LUA_FILE).write_bytes(lua_text().encode("utf-8"))


def markdown():
    rs = rows()
    tl, tlp = timeline(), timeline(party=True)
    plain, rested = sum(h for _l, h, _r in tl), sum(r for _l, _h, r in tl)
    pplain, prested = sum(h for _l, h, _r in tlp), sum(r for _l, _h, r in tlp)
    L = ["", "# Floor 2, the Highrest Highlands (levels 35 to 60)", "",
         "*Generated by `tools/economy_floor2.py` (through `tools/gen_economy.py`) from Floor 2's real monsters, grounds and "
         "Highrest's shops. Roadmap HL8. Everything here is Claude's call, Jay can veto.*", "",
         "## What Floor 2's hunters buy (Highrest's Quartermaster)",
         f"- Strong health potion {PRICE[HP_POT]} gold (Vanguards and Rangers), strong mana potion {PRICE[MP_POT]}, arrow "
         f"{PRICE[ARROW]}, spear {PRICE[SPEAR]}; blank runes {PRICE[BLANK_RUNE]} at Runewright Tesk.",
         "- Great potions need level 80, so nobody on Floor 2 drinks them: Highrest does not stock them, and the model "
         "counts strong potions.",
         "- Nothing wears out in Spirebound, so there are no repair bills: potions, ammunition and runes are the whole bill.",
         f"- {OUTFITTER} of Highrest buys the Floor 2 gear monsters drop and every Floor 2 material.", "",
         "## Gold and supplies per hour (at the middle of each ground's levels)",
         "Solo rows: one player of that class. Party rows: one member of a party (a Vanguard, a Ranger and two casters; six "
         "at the Roost), with the loot split evenly and the experience shared. Net (NPC only) sells everything to NPCs; "
         "net with trading also counts what the materials are worth to crafters.", "",
         "| Ground | Levels | Kind | Vocation | Kills/h | Base XP/h | Gold/h | Supplies/h | Supplies share | Net (NPC only) | Net with trading |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rs:
        L.append(f"| {r['ground']} | {r['levels']} | {r['kind']} | {r['vocation']} | {r['kills_h']} | {r['base_xp_h']:,} | "
                 f"{r['gold_h'] + r['loot_npc_h']:,} | {r['supplies_h']:,} | {r['supply_share']:.0%} | {r['net_npc_h']:,} | "
                 f"{r['net_with_trading_h']:,} |")
    L += ["", "The Roost row counts Mesa Wyrmlings only and no respawn limit (its layout is HL4's, still being built).", "",
          "## What every Floor 2 material is for",
          f"{OUTFITTER} of Highrest buys each one. {QUARTERMASTER} turns each one, with a fee, into "
          "ammunition or potions (ask him to \"craft\"). A material is worth to a player the gold its recipe saves, shared "
          "over its materials: that is why hunters sell them to each other rather than to the Outfitter.", "",
          "| Material | Drops from | Outfitter pays | Worth to a crafter | Turned into |", "|---|---|---|---|---|"]
    for mat in F2.MATERIAL_ITEMS:
        if mat not in NPC_PRICE:
            continue
        turned = "; ".join(f"{r['label']} ({', '.join(f'{c} {m}' for m, c in r['needs'])}, {r['gold']} gold)" for r in uses_of(mat))
        L.append(f"| {mat} | {grounds_of(mat)[len('dropped on Floor 2 by '):]} | {NPC_PRICE[mat]} | {MAT_VALUE[mat]:.0f} | {turned} |")
    L += ["", f"## Floor 2's recipes ({QUARTERMASTER} of Highrest)", "| Ask for | Makes | Fee | Materials | Worth |", "|---|---|---|---|---|"]
    for r in RECIPE_ROWS:
        L.append(f"| {r['say']} | {r['label']} | {r['gold']} | " + ", ".join(f"{c} {m}" for m, c in r["needs"]) + f" | {r['worth']:,} |")
    L += ["", "Worth: the cheapest shop price, or for what no shop sells a value set here: onyx arrow 8, power bolt 9, "
          "enchanted spear 60, burst arrow 10.", "",
          "## How long Floor 2 lasts (Q149, assumed until Jay answers: 16 to 20 hours, the jump at level 51 smoothed)",
          "The experience stage is 3x from level 21 to 60 (it was 15x from level 51: levels 51 to 60 went five times faster "
          "than 35 to 50). Floor 2's monsters give the experience that makes the floor last its target "
          f"({balance.TARGETS[FLOOR]['hours']} model hours in `tools/balance.py`). Hours by hand for a Vanguard at the best ground "
          "for each level: plain (stamina below 39 hours), rested (the engine's 1.5x while stamina is above 39 hours), and "
          "real play (half rested, half not, 40% slower than the model: Floor 1's measure).", "",
          "| Level | Hours (plain) | Hours (rested) | Real play | In a party (plain) |", "|---|---|---|---|---|"]
    for (lvl, h, r), (_l2, hp, _rp) in zip(tl, tlp):
        L.append(f"| {lvl} to {lvl + 1} | {h:.2f} | {r:.2f} | {typical(h, r):.2f} | {hp:.2f} |")
    L.append(f"| **35 to 60** | **{plain:.1f}** | **{rested:.1f}** | **{typical(plain, rested):.1f}** | **{pplain:.1f}** |")
    L += ["", f"Hunting in a party at the party caves and Bullrun Canyon: about {typical(pplain, prested):.1f} hours of real play.", "",
          "## Floor 2 checks", ("All Floor 2 checks pass." if not problems() else "**Problems:**\n" + "\n".join("- " + p for p in problems()))]
    return L, rs


if __name__ == "__main__":
    for p in problems():
        print(p)
    for lvl, h, r in timeline():
        print(lvl, round(h, 2), round(r, 2))
