#!/usr/bin/env python3
"""Generates the per-floor content for floors 2-10 from maps/floors.py (roadmap phases 4-5):
  - town NPCs (priest, banker, quartermaster, merchant, outfitter, two quest givers) -> server/data-spirebound/npc/floor<N>_*.lua
  - story quests, secrets, fish, perks, floor areas, house towns -> server/data-spirebound/lib/spirebound/floor_content.lua
  - quest-log entries -> server/data-spirebound/lib/core/quests/catalog/q<N>_<k>.lua (+ init.lua list)
Only floors whose map exists (tools/mapgen.py BUILT_FLOORS) are wired into the world, but content is generated for all.
Usage: python3 tools/gen_floor_content.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "maps"))
sys.path.insert(0, str(ROOT / "tools"))
from floors import FLOORS, origin, SIZE  # noqa: E402
import gen_npcs  # noqa: E402
import gen_monsters  # noqa: E402

DP = ROOT / "server" / "data-spirebound"
NPC_DIR = DP / "npc"
CATALOG = DP / "lib" / "core" / "quests" / "catalog"

PERKS = {
    2: [("field_medic", "Field Medic", "+15% healing from potions"), ("deep_reserves", "Deep Reserves", "+10% maximum mana")],
    3: [("fog_sense", "Fog Sense", "5% chance to avoid a hit completely"), ("hunters_eye", "Hunter's Eye", "3% chance of a critical hit (+50% damage)")],
    4: [("iron_will", "Iron Will", "-8% physical damage taken"), ("second_wind_perk", "Second Wind", "heal 15% when dropping below 25% (every 5 min)")],
    5: [("executioner", "Executioner", "+10% damage to targets under 30% health"), ("bulwark", "Bulwark", "+5% damage reduction")],
    6: [("ember_skin", "Ember Skin", "+10% fire protection"), ("forgehand", "Forgehand", "+5% melee and distance skill")],
    7: [("marsh_walker", "Marsh Walker", "+15 speed"), ("toxin_ward", "Toxin Ward", "+10% earth protection")],
    8: [("frost_blood", "Frost Blood", "+10% ice protection"), ("winter_vigor", "Winter Vigor", "+5% maximum health")],
    9: [("haggler", "Haggler", "+8% coins from monsters"), ("lucky_find", "Lucky Find", "+3% loot chance")],
    10: [("cobalt_heart", "Cobalt Heart", "+5% maximum health and mana"), ("ruinbreaker", "Ruinbreaker's Edge", "+5% damage to bosses")],
}
TIERS = ["large", "large", "medium", "medium", "small", "medium", "large", "medium", "small", "small", "small", "small"]
SECRET_WORDS = ["Hidden Cache", "Whispering Stone", "Lost Shrine", "Old Camp", "Forgotten Ledge", "Sunken Box", "Quiet Grove",
                "Hollow Tree", "Broken Statue", "Smuggler's Nook", "Silent Pool", "Last Lookout"]


# AD8 (Jay, 2026-11-27: "the only hints i want for the secrets need to be coded in thick riddles"): a floor listed here
# gets riddles in place of the old directions, one per secret in order, in the voice of Floor 1's thirteen
# (lib/spirebound/secrets.lua). A riddle names no place, direction or NPC (test_adventure.lua AD2 checks it).
# Floors 3-10 still use the old hints until they are written.
RIDDLES = {
    2: [
        "Where the townsfolk stand and haggle, one stone is thirstier than the rest. The water left long ago. The room it filled did not.",
        "The pack runs where the carts run. Their mother does not. Climb where no wheel could follow, carry a rope, and meet who leads the leaders.",
        "The faithful wore it smooth with their palms. Wear it a little more, and the stones will remember the order they knelt in.",
        "Something small is crying for a herd it will never see again. Walk where it wanders, as slowly as it does, and the land will fold open for you both.",
        "Someone painted a warning where the land gives up. Warnings are for the careful. Be the other kind, once.",
        "The wind plays an instrument made from the last herd that stayed too long. Play it yourself, and see who comes to listen.",
        "A great one lay down and was eaten from the inside out, until only its shape was left. Something lives in that shape now. Go in anyway.",
        "A trader who pays no rent keeps no hours and no roof. Look where the animals sleep and the people do not, and bring coin.",
        "One tree in a thousand wears a scar on purpose. Whoever cut it wanted to be followed, but only by the patient.",
        "Someone drew the herd on stone before anyone climbed this high. The pictures sleep in the dark. Bring them a little fire.",
        "An army that lost its war left its colours folded under canvas that gave up standing. Lift what has fallen.",
        "Count your steps where ropes hold the wood over nothing. Whoever built it hid something under the step that creaks.",
    ],
}

HINTS = {
    "Hidden Cache": "Someone hid supplies where the {land} meets the woods, far from {town}'s walls.",
    "Whispering Stone": "A stone hums when you stand beside it. Listen along the edges of {name}.",
    "Lost Shrine": "Pilgrims once walked from {town} to a shrine the {land} has since swallowed.",
    "Old Camp": "Hunters camped near the best grounds of {name}, then left in a hurry.",
    "Forgotten Ledge": "Look where the ground of {name} rises and nobody bothers to climb.",
    "Sunken Box": "Something was dropped near water on {name} and never fetched.",
    "Quiet Grove": "Where the monsters of {name} never seem to wander, the trees keep a secret.",
    "Hollow Tree": "One tree on {name} is hollow. Knock on the old ones.",
    "Broken Statue": "A statue of a forgotten climber lies broken somewhere in the {land}.",
    "Smuggler's Nook": "Smugglers from {town} used a nook on the far side of the floor.",
    "Silent Pool": "Monsters and birds alike avoid one pool on {name}.",
    "Last Lookout": "From the highest corner of {name} you can see the whole floor.",
}


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def old_secrets():
    out = {}
    with open(ROOT / "tools" / "secrets_src.csv", newline="") as f:
        for r in csv.DictReader(f):
            out.setdefault(int(r["floor"]), []).append((r["name"], r["tier"].lower().replace("mid", "medium"), r["trigger"]))
    return out


def lower_drops(n):
    """Gear that also drops below floor n: Floor 1's armour loot (tools/floor1_rewards.py) and the gear of floors 2 to n-1."""
    import floor1_rewards
    out = {iid for rows in floor1_rewards.ARMOUR_LOOT.values() for iid, _c, _m in rows}
    for k in range(2, n):
        out |= set(gen_monsters.GEAR.get(k, []))
    return out


def lower_best_price(n, g, town_buy):
    """The best price any shop below floor n pays for g: Trader Osric and Hearthgate's shops, Highrest's ladder sellers,
    and the outfitters of the floors in between."""
    import junk_prices
    import floor1_rewards
    import gen_gear
    best = max([v for _nm, i, v in junk_prices.JUNK if i == g] + [v for i, (_nm, v) in floor1_rewards.PRICES.items() if i == g] + [0])
    for d in gen_npcs.NPCS.values():
        best = max([best] + [sell or 0 for _nm, cid, _b, sell in d.get("shop", []) if cid == g])
    for shop_name in gen_gear.SELLERS_F2:
        best = max([best] + [sell or 0 for _nm, cid, _b, sell in gen_gear.shop_rows_f2(shop_name) if cid == g])
    for k in range(2, n):
        if g in gen_monsters.GEAR.get(k, []):
            best = max(best, outfitter_price(k, g, town_buy))
    return best


def outfitter_price(n, g, town_buy):
    """What floor n's outfitter pays for a piece of the floor's gear. Never more than Hearthgate sells it for, and (CR6b,
    2026-12-21) never more for a piece that also drops on a lower floor than the best shop down there pays: otherwise
    opening a floor turns the lower grounds where it drops into gold fountains (Floor 3's 1,800 for plate armour and the
    steel helmet did that to the Old Quarry and the Fallen Bastion). The piece is still worth hunting up here for the
    floor's other drops."""
    price = 2000 * n * n // 10
    if g in town_buy:
        price = min(price, max(1, town_buy[g] // 3))
    if g in lower_drops(n):
        low = lower_best_price(n, g, town_buy)
        if low:
            price = min(price, low)
    return price


def npc_defs(n, f):
    town = f["town"]
    gear = gen_monsters.GEAR.get(n, [])
    gear_names = {3352: "chain helmet", 3359: "brass armor", 3282: "morning star", 3426: "studded shield", 3357: "plate armor",
                  3351: "steel helmet", 3279: "war hammer", 3065: "terra rod", 3068: "crystal wand", 3370: "knight armor",
                  3371: "knight legs", 3303: "great axe", 3070: "moonlight rod", 3072: "wand of decay", 3381: "crown armor",
                  3382: "crown legs", 3385: "crown helmet", 3281: "giant sword", 3067: "hailstorm rod", 3073: "wand of cosmic energy",
                  3364: "golden legs", 3392: "royal helmet", 3415: "guardian shield", 3280: "fire sword", 3422: "great shield",
                  3360: "golden armor", 3366: "magic plate armor"}
    out = {}
    out[f"floor{n}_priest"] = dict(name=f"Priest of {town}", desc=f"the priest of {town}", look=(57,), kind="priest",
                                   greet=f"Peace, |PLAYERNAME|. I can {{heal}} you, and offer {{blessings}}.", voices=[])
    out[f"floor{n}_banker"] = dict(name=f"Banker of {town}", desc=f"the banker of {town}", look=(132, 115, 76, 35, 116, 0),
                                   kind="bank", greet="Welcome, |PLAYERNAME|. Your {balance}? {Deposit}? {Withdraw}?", voices=[])
    out[f"floor{n}_quartermaster"] = dict(name=f"Quartermaster of {town}", desc="the quartermaster", look=(131, 95, 95, 95, 95, 0),
                                          greet="Supplies, |PLAYERNAME|? Ask for a {trade}.", voices=[],
                                          shop=[("health potion", 266, 50, None), ("mana potion", 268, 56, None),
                                                ("strong health potion", 236, 115, None), ("strong mana potion", 237, 108, None),
                                                ("great health potion", 239, 225, None), ("great mana potion", 238, 144, None),
                                                ("arrow", 3447, 3, None), ("bolt", 3446, 4, None), ("spear", 3277, 10, 3)])
    out[f"floor{n}_merchant"] = dict(name=f"Merchant of {town}", desc="the merchant", look=(136, 78, 86, 107, 115, 0),
                                     greet="Hello, |PLAYERNAME|! Ask for a {trade}.", voices=[],
                                     shop=[("rope", 3003, 50, 15), ("shovel", 3457, 50, 8), ("backpack", 2854, 20, None),
                                           ("fishing rod", 3483, 150, 40), ("worm", 3492, 1, None), ("ham", 3582, 8, None)])
    shop = []
    town_buy = {}
    for d in gen_npcs.NPCS.values():
        for _nm, cid, buy, _sell in d.get("shop", []):
            if buy:
                town_buy[cid] = min(town_buy.get(cid, buy), buy)
    import gen_gear                      # AR4: Highrest's Floor 2 ladder rows count too (no buy-low, sell-high loop)
    for shop_name in gen_gear.SELLERS_F2:
        for _nm, cid, buy, _sell in gen_gear.shop_rows_f2(shop_name):
            town_buy[cid] = min(town_buy.get(cid, buy), buy)
    for g in gear:
        price = outfitter_price(n, g, town_buy)
        shop.append((gear_names.get(g, "item"), g, None, price))  # buys only: floor gear is earned by hunting
    if n == gen_monsters.floor2.FLOOR:   # HL7: Floor 2's trade materials, until HL8 gives them uses
        shop += gen_monsters.floor2.outfitter_rows(gen_monsters.floor_monsters())
    out[f"floor{n}_outfitter"] = dict(name=f"Outfitter of {town}", desc="the outfitter", look=(139, 113, 38, 76, 96, 0),
                                      greet=("I buy the gear and the hides, horns and stings you bring off this floor, |PLAYERNAME|. Ask for a {trade}."
                                             if n == gen_monsters.floor2.FLOOR else "I buy the gear you find on this floor, |PLAYERNAME|. Ask for a {trade}."), voices=[],
                                      shop=shop)
    return out


def quest_rows(n, f):
    town = f["town"]
    elder, scout = f"Elder of {town}", f"Scout of {town}"
    base = 50000 + n * 100
    q = []
    q.append(dict(id=f"q{n}_1", floor=n, name=f"{town}: Thinning the Herd", giver=elder, storage=base + 1, killStorage=base + 11,
                  target=f["camp"][0], count=30, gold=1500 * n,
                  offer=f"The {f['camp'][0].lower()}s are everywhere. Thin them out: 30 of them. Will you?",
                  step=f"Hunt {f['camp'][0]}s on Floor {n}: %d of %d.", report=f"Return to {elder} in {town} and say 'report'.",
                  thanks="Well done. The roads are safer already."))
    q.append(dict(id=f"q{n}_2", floor=n, name=f"{town}: Clearing the Road", giver=elder, storage=base + 2, killStorage=base + 12,
                  target=f["camp"][2], count=30, gold=2000 * n, requires=f"q{n}_1",
                  offer=f"Now the {f['camp'][2].lower()}s. 30 more, and the traders can come back. Yes?",
                  step=f"Hunt {f['camp'][2]}s on Floor {n}: %d of %d.", report=f"Return to {elder} in {town} and say 'report'.",
                  thanks="The traders will sing about you."))
    q.append(dict(id=f"q{n}_3", floor=n, name=f"{town}: The Elite", giver=scout, storage=base + 3, killStorage=base + 13,
                  target=f["elite"], count=3, gold=3500 * n,
                  offer=f"Scouts report {f['elite'].lower()}s leading the packs. Bring down three. Can you?",
                  step=f"Defeat {f['elite']}s on Floor {n}: %d of %d.", report=f"Return to {scout} at {town}'s north gate and say 'report'.",
                  thanks="Three leaders down. The packs scatter."))
    return q


# The game's own quest log (and so the client's Quest Log and Quest Tracker) lists every quest in SpireQuests.list, one
# mission each. G3 (2026-11-24): a hand-kept list here had left Pell's quest and 15 more out, so the tracker never
# showed them.
CATALOG_INIT = """-- Generated by tools/gen_floor_content.py. Every quest in SpireQuests.list (lib/spirebound/quests.lua and
-- floor_content.lua) gets a quest-log entry with one mission; the text comes from SpireQuests.logText.
local quests = {}
for i, q in ipairs(SpireQuests.list) do
	quests[i] = {
		name = q.name,
		startStorageId = q.storage,
		startStorageValue = 1,
		missions = {
			[1] = {
				name = q.name,
				storageId = q.storage,
				missionId = i,
				startValue = 1,
				endValue = 3,
				description = function(player)
					return SpireQuests.logText(q, SpireQuests.state(player, q), SpireQuests.progress(player, q))
				end,
			},
		},
	}
end
return quests
"""


def main():
    lua = ["-- Generated by tools/gen_floor_content.py from maps/floors.py. Do not edit by hand.",
           "-- Floors 2-10: story quests, secrets, fish, perks, floor areas and house towns."]
    olds = old_secrets()
    for f_old in CATALOG.glob("*.lua"):            # (older versions wrote one file per quest)
        if f_old.name != "init.lua":
            f_old.unlink()
    for n, f in FLOORS.items():
        x0, y0 = origin(n)
        lua.append(f"table.insert(Floors.areas, {{ floor = {n}, x1 = {x0}, y1 = {y0}, x2 = {x0 + SIZE - 1}, y2 = {y0 + SIZE - 1} }})")
        lua.append(f"SpireHouses.floorTown[{n}] = {n + 1}")
        # quests (Floor 2's are Highrest's own: tools/highrest_people.py, HL5)
        for q in (quest_rows(n, f) if n != 2 else []):
            fields = [f"id = {lua_str(q['id'])}", f"floor = {n}", f"name = {lua_str(q['name'])}", f"giver = {lua_str(q['giver'])}",
                      f"storage = {q['storage']}", f"killStorage = {q['killStorage']}", f"target = {lua_str(q['target'])}",
                      f"count = {q['count']}", f"reward = {{ gold = {q['gold']} }}", f"offer = {lua_str(q['offer'])}",
                      f"step = {lua_str(q['step'])}", f"report = {lua_str(q['report'])}", f"thanks = {lua_str(q['thanks'])}"]
            if q.get("requires"):
                fields.append(f"requires = {lua_str(q['requires'])}")
            lua.append("table.insert(SpireQuests.list, { " + ", ".join(fields) + " })")
        # perks
        perks = PERKS[n]
        lua.append(f"SpireQuests.PERKS[{n}] = {{ " + ", ".join(
            f"{{ key = {lua_str(k)}, name = {lua_str(nm)}, text = {lua_str(t)} }}" for k, nm, t in perks) + " }")
        # secrets
        names = olds.get(n, [])
        for k in range(12):
            if k < len(names):
                nm, tier, trig = names[k]
                hint = trig[0].upper() + trig[1:] + "."
            else:
                nm, tier = f"{f['town']} {SECRET_WORDS[k]}", TIERS[k]
                land = {"grass": "grassland", "jungle": "fogwood", "sand": "lakeshore", "gravel": "gravel flats",
                        "rocksoil": "ashlands", "swamp": "marsh", "snow": "snowfields", "cobble": "streets",
                        "stonefloor": "halls"}.get(f["biome"][0], "wilds")
                hint = HINTS[SECRET_WORDS[k]].format(land=land, town=f["town"], name=f["name"])
            if n in RIDDLES:
                hint = RIDDLES[n][k]
            reward_gold = {"small": 300, "medium": 900, "large": 2000}[tier] * n
            lua.append(f"table.insert(SpireSecrets.list, {{ id = \"f{n}s{k + 1}\", floor = {n}, tier = {lua_str(tier)}, name = {lua_str(nm)}, "
                       f"hint = {lua_str(hint)}, point = \"f{n}_secret_{k + 1}\", reward = {{ gold = {reward_gold} }} }})")
        # fish
        fish = f["fish"]
        weights = [45, 25, 12, 8, 5, 4, 0.3]
        rows = []
        items = [3578, 7159, 3579, 3581, 7158, 3580, 3580]
        for i, nm in enumerate(fish):
            extra = ", night = true" if i == 5 else (", legendary = true" if i == 6 else "")
            kg = (0.2 * n, 1.0 * n) if i < 6 else (8 * n, 12 * n)
            rows.append(f"{{ id = \"f{n}_fish{i + 1}\", name = {lua_str(nm)}, item = {items[i]}, weight = {weights[i]}, kg = {{ {kg[0]:.1f}, {kg[1]:.1f} }}{extra} }}")
        rows.append(f"{{ id = \"f{n}_purse\", name = \"a sunken purse\", item = 3035, count = {3 + n}, weight = 2, treasure = true }}")
        rows.append("{ id = \"junk\", name = \"old boots\", item = 3123, weight = 8, junk = true }")
        lua.append(f"SpireFishing.tables[{n}] = {{ " + ", ".join(rows) + " }")
        # NPCs (Floor 2's town has named people instead: tools/highrest_people.py, HL5; npc_defs(2) stays the
        # source of Floor 2's priced rows, which tools/economy_floor2.py models)
        if n == 2:
            continue
        for key, d in npc_defs(n, f).items():
            (NPC_DIR / f"{key}.lua").write_text(gen_npcs.render(d))
        for role, nm in (("elder", f"Elder of {f['town']}"), ("scout", f"Scout of {f['town']}")):
            (NPC_DIR / f"floor{n}_{role}.lua").write_text(QUEST_NPC.replace("@NAME@", nm).replace("@TOWN@", f["town"]))
    (DP / "lib" / "spirebound" / "floor_content.lua").write_text("\n".join(lua) + "\n")
    (CATALOG / "init.lua").write_text(CATALOG_INIT)
    print(f"floors {min(FLOORS)}-{max(FLOORS)}: quests, {12 * len(FLOORS)} secrets, NPCs written")


QUEST_NPC = '''-- Generated by tools/gen_floor_content.py: story quest giver.
local npcName = "@NAME@"
local npcType = Game.createNpcType(npcName)
local npcConfig = {}
npcConfig.name = npcName
npcConfig.description = "a resident of @TOWN@"
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 0
npcConfig.walkRadius = 0
npcConfig.outfit = { lookType = 133, lookHead = 78, lookBody = 88, lookLegs = 96, lookFeet = 115, lookAddons = 0 }
npcConfig.flags = { floorchange = false }
local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end
local function creatureSayCallback(npc, player, type, msg)
	if not npcHandler:checkInteraction(npc, player) then
		return false
	end
	SpireQuests.talk(npc, npcHandler, player, msg, npcName)
	return true
end
npcHandler:setMessage(MESSAGE_GREET, "Welcome to @TOWN@, |PLAYERNAME|. Looking for a {quest}? Or here to {report}?")
npcHandler:setMessage(MESSAGE_FAREWELL, "Climb well.")
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
'''

if __name__ == "__main__":
    main()
