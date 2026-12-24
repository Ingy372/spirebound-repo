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
import importlib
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
# Every floor has its riddles (Floors 3-10 added 2026-12-22; check_riddles below refuses a riddle that names a place,
# a direction, a town, a role or a ground).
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
    ],    # Floors 3-5: the October pack's secrets (tools/secrets_src.csv), in order. Floors 6-10: the generator's twelve
    # kinds of secret (SECRET_WORDS), in order, set in each floor's own land. Every one points at its own secret only.
    # Revisit when each floor's map is built (the secrets are still bare trigger tiles there, as Floor 2's were before
    # HL6): the riddle and the place must agree (a scar with three lines, four bells with a hymn to follow, a ledge,
    # a pool that reflects nothing...).
    3: [
        "The oldest trunk in the wood was wounded once and healed in a scar shaped like a door. Doors are for knocking. Knock as many times as the scar has lines, and listen for what knocks back.",
        "Above the fog there is a second wood that no boot has walked, and its mother keeps it. One green rope hangs down where the trees give out at the very edge, and it is strong enough to hold you.",
        "The little lights do not wander: they walk a path, and they hate a careless foot. Follow them into the grey, step only where they have shone, and begin again each time you forget.",
        "Behind a curtain no weaver made, someone grinds roots for people who prefer not to be seen. Part what hangs there, and ask what the fog does to a wound.",
        "The fog has one stone it never quite covers. Fidget beside it and it is only a stone. Be as still as it is for three slow breaths, and it will remember that it was a door.",
        "An axe still rings in the trees after dark, though the one who swings it is lost. Speak to him when the lanterns are lit, and walk him to where he can put the axe down at last.",
        "The oldest stump in the wood is the only seat for a long way. Sit on it, and do not move again until you must. What sleeps under it hates a twitch.",
        "Where the caps grow in a perfect round, the ground has a long memory. Step inside the circle, and it will ask you to remember too.",
        "Two camps that cannot see each other share one root under the mud. It grew across a passage someone dug and forgot. Put your shoulder to it.",
        "A hooded man sells the whole wood on a single sheet, cheap, and smiles too much. Buy from him once. Afterwards, decide who else deserves the same bargain.",
        "An old fighter lives alone where no path bothers to go. He teaches nobody who cannot answer his question first. Bring your wits, and leave your blade sheathed.",
        "The soft-winged hunters of the dark keep their nests high and their pickings higher. Look up where the grey feathers fall, and search what is above them.",
    ],
    4: [
        "A bell rings on the open water where no tower stands, rocked by every wave. Its tower is still underneath it, and so are the pews. Take a deep breath beside it, and go down to pray.",
        "Where the planks run out and the water begins, something long and patient waits for whoever feeds it. Throw something tasty off the very end, and be ready for the king of the hungry.",
        "Straw men still stand in a row for archers who never came back. One handle beside them waits to be pulled. Pull it, and prove the old marksmen wrong.",
        "Smugglers carve their word where only a smuggler would look: under the boards you walk on, on the third post out from the shore. Read it there, and say it to the door with no handle.",
        "The garrison drowned with their helmets on, all but one, who lost his head along with his helm. Their armoury is still under the water, its door shut. Open it, and meet what keeps it now.",
        "One gate on the shore opens only when the water allows: a little while, a few times a day. Learn the water's habits, and be waiting when it breathes out.",
        "Not every message in a bottle is a plea for help. Some are a clerk's bill. Read the one the lake left on the shore, and find the shack it was written in.",
        "Four bells hang where the faithful used to climb, each with a voice of its own. They were rung in one order once, for one old hymn. Ring them as the hymn did, and a door will sing along.",
        "The cooks of the old keep never used the front door. Their way out began where the bread was baked. Put your hand into the cold hearth.",
        "One pier is too rotten to stand on and too stubborn to fall, and the fish in its shade have grown strange. Cast a line from it, and see what bites back.",
        "Still water shows you your own face for nothing, and asks a fee for anything more. Pay it a coin, and see what else it holds up to you.",
        "A bell that rings by day calls people in. Rung in the dark, it tells you who is coming. Climb to it after the sun is gone, and pull.",
    ],
    5: [
        "Below the sand where the crowd roared, fighters waited in the dark to hear their names. The gate they walked out through still hangs on its chain. Haul it up, and go down where they came from.",
        "The men who ran from the ring still answer to the one who led them out. His door stays sealed to anyone who is not his. Carry proof that you have met his men, and knock as one of them would.",
        "Old fighters still sit and gamble with what is left of the ones they beat. There is an empty place at their table. Take it, and roll.",
        "A supply crate that answers a knock is no crate at all. Rap on it like someone who is expected, and a back room opens for a hungry customer.",
        "A champion was carved in stone, and the stone split down the middle. Two of him are better than one, until both must fall together. Lay a hand on the crack, and bring friends who can count to ten.",
        "Generals plan their wars on a table and never clear it away. Lean over the map they left, and read where their best still stand.",
        "A passage caved in on the way to the best seat in the house. Bring a spade, dig through, and see the whole ring the way its builders did.",
        "Below the drinking there is a quieter room where the serious ones train alone. Find the rack where the bottles rest, and pull the one that is not a bottle.",
        "A trader who never speaks takes only one kind of coin: the seal a champion leaves behind. Put one in his hand, and watch his prices change.",
        "Five colours hang for five lost companies. Lower the first, then find the other four before the first is raised again.",
        "Two straw fighters stand side by side in a shed nobody opens, and they only fall together, and only if you are quick. Open the door, and practise being quick.",
        "An iron box keeps faith with those who keep faith. It opens only for one who has found a secret on every step below this one, and kept each of them to themselves.",
    ],
    6: [
        "A furnace hand hid his wages where the ash gives out and the last living trees begin, far from any wall. The heat never reached them. Neither did the tax.",
        "One stone in the cinders is never warm, and it talks under its breath. Walk the edge of the burning country, stand beside the cold one, and let it tell you what it buried.",
        "Pilgrims carried water to a shrine before the ash came. The ash has all of it now but the tip of its roof. Dig where something cold pokes up out of the grey.",
        "The best hunters on this step of the climb camped beside the fiercest hunting and ran, leaving their fire lit. It has burned ever since. Sit by it.",
        "Everyone looks down into the glowing pits. Nobody looks up at the black shelf above them. Climb where the rock is cool enough to hold.",
        "Something heavy was dropped into the one water here that does not boil, and the water kept it. Reach in where the steam stops.",
        "The little fire-born avoid one stand of trees that will not burn. Walk until the hunting goes quiet, and ask the green why it is still green.",
        "A tree burned from the inside out and still stands, a chimney of charcoal. Knock on the black ones. One of them answers in a hollow voice.",
        "A climber was cast in bronze, and the heat brought her to her knees. Her pieces lie where she fell. Put her face back where it belongs.",
        "The smiths sold what the overseers never weighed, and moved it through a crack as far from the forges as the land allows. Follow the soot that leads away from the fire.",
        "No fire-born creature will drink from one pool, and no bird calls above it. Find the water the whole burning country avoids, and look in.",
        "From the highest corner of all this smoke, someone once watched every fire at once. Climb until there is nothing above you but ash falling upward.",
    ],
    7: [
        "A glass-smuggler hid her stock where the reeds give way to the first real trees, so far from the stilts that nobody bothered to look.",
        "A crystal stands in the mud and rings when the wind passes, too softly to hear unless you stand still where the wet gives out. Listen to which way the ringing leans.",
        "Pilgrims rowed to a shrine on a dry hump, and the water rose and kept rising. Only its glass roof still catches the light. Wade out to the shine nobody else notices.",
        "Hunters made camp beside the richest mud and left in such a hurry that their boots are still standing in it. Step where they stood.",
        "The marsh is flat everywhere but one place, where a shelf of old glass stands over the water. Nobody climbs it because it looks as if it would cut you. It won't.",
        "Something precious went down where the water is clearest, and clear water hides nothing but its depth. Look straight down, then reach.",
        "Where the things that bite and the things that croak never go, trees grow out of dry ground in the middle of the wet. Walk until nothing follows you, and rest.",
        "One trunk in the marsh is a shell, hollow all the way down, and it sounds like a drum. Knock on the dead ones until one booms.",
        "A climber was carved in marsh-glass, and the mud swallowed half of her. Find the hand reaching out of the reeds, and pull.",
        "Reed-cutters with full boats and empty papers used a nook at the far edge of the wet, where the reeds stand taller than a man. Part them.",
        "Every creature here drinks from every pool but one. Its water is so still it looks like glass, because it is. Find what the marsh will not touch.",
        "Somewhere in all this flat land someone built a perch from scales shed by the greatest creature here, high enough to see every reed. Climb the glitter.",
    ],
    8: [
        "Raiders bury their winter in caches where the pines begin, well away from any wall, and mark them with nothing. Look for the snow that never drifts.",
        "A stone in the snowfield stays bare when everything round it is white, and the frost hisses through it. Walk the edges of the cold, and listen for breath that is not yours.",
        "Pilgrims climbed to a shrine through the snow every winter, until one winter none came back. The snow still has it. Find the bell the wind rings from under the drifts.",
        "The bravest hunters camped where the white pack hunts hardest, and left before dawn, so fast their fire went out under its own snow. Brush the snow off the ring of stones.",
        "Every climber looks at the white slope ahead. Nobody looks at the blue shelf of ice above it. It holds. Climb.",
        "A sledge went through the ice with its cargo still strapped on. The hole froze over, but not quite. Find the thin place, and break it.",
        "The pack never runs through one ring of dark firs. The snow there is untrodden, even by paws. Walk in, and ask why they keep away.",
        "An old pine died standing, and the frost hollowed it into a pipe. Knock on the dead ones. One rings back like ice.",
        "A climber was carved in ice, and the ice cracked in a thaw that never comes now. Find her pieces under the snow, and put her together.",
        "Raiders with stolen furs used a nook at the far edge of the cold, behind a curtain of icicles that only looks solid. Shatter the right one.",
        "Nothing drinks from one pool that never freezes, though it should. Even the great white sleepers go round it. Look in it anyway.",
        "From the highest corner of the snow, someone could watch every raider coming. The way up is cut into the ice step by step, and half the steps are gone.",
    ],
    9: [
        "A thief hid his take where the stalls run out and the dark begins, far from the lamps. He never came back for it. The little grey tenants know where.",
        "In streets full of shouting there is one stone that whispers prices. Stand beside it at the edge of the crowd, and let it tell you what nothing should cost.",
        "Pilgrims once walked through the market to a shrine, and the market grew over it, stall by stall. Someone still lights a candle behind a counter. Ask to see the back.",
        "Coin-hunters camped beside the richest pickings and left in a hurry, their ledger still open. Read the last page.",
        "Everyone looks at the stalls. Nobody looks at the rooftops above them. One roof has a way up, and it is not a ladder.",
        "Something was dropped in the canal, and the canal kept it, as it keeps everything. Find where the water goes under, and fish for more than fish.",
        "In the middle of all the noise there is a garden no customer visits, because nothing there is for sale. Walk until nobody tries to sell you anything, and sit.",
        "A dead tree stands in a courtyard, hollow, and the traders push their debts into it so they need not look at them. Knock on it. Debts knock back.",
        "A climber was cast in gold and sold off piece by piece. Her last piece still sits on somebody's stall, priced too high. Buy her back.",
        "Smugglers in a market of thieves need a nook the thieves don't know. Look behind the one stall that never seems to have a customer.",
        "There is a fountain nobody throws a coin into. Even the things that eat coins will not go near it. Find the water the greedy avoid, and look in.",
        "From the highest roof of the market you can see every stall and every pocket. The way up is by the chimneys.",
    ],
    10: [
        "A knight hid his pay where the blue halls give out and the old stone begins, as far from the gate as a man can walk. Count the doors: his is the one that was never painted.",
        "One stone in the halls hums a note too low to hear unless you stop walking. Follow the walls with your hand, and listen with your palm.",
        "Pilgrims built a shrine at the heart of the halls before the walls began to move. The walls moved on; the shrine did not. Find the room no corridor leads to twice.",
        "Treasure-hunters camped beside the deepest halls and dropped everything when the pale ones came. Their lantern is still lit. Follow it.",
        "In halls built to be walked, nobody thinks to climb. One wall has a ledge above head height that the builders forgot to finish.",
        "Something was dropped into the one channel of water in all that stone, and the water carried it as far as it could. Follow the water to where it stops.",
        "Where the armoured patrols never march and the pale ones never drift, someone grew a garden under blue glass. Walk until your footsteps are the only sound.",
        "A stone tree stands in a courtyard, carved so well it fooled its own carvers. It is hollow. Knock until it answers.",
        "A climber was carved in blue stone at the end of a hall, and the hall's guardian broke her. Gather what is left of her, and let her finish the climb.",
        "Thieves need a nook even in halls of blue stone. Theirs is behind a wall a slightly different blue from the rest. Look closely, and push.",
        "Every creature in the halls drinks from the blue pools but one. Its water does not show the ceiling. Look in, and see what it shows instead.",
        "From the highest corner of all those halls you can see how they were meant to be walked. The way up is a stair the builders hid in plain sight.",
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


# AD8: words a riddle must never hold (checked as substrings, as test_adventure.lua's AD2 test does, so "beast" counts
# as "east"): compass points, the word floor, every town, every floor's name, the townsfolk's roles and names, Floor 1's
# own places and people, and every planned ground's title.
def riddle_banned():
    import layout_floor
    words = ["north", "south", "east", "west", "floor", "Hearthgate", "Millcross", "Vesper", "Doral", "Priest",
             "Quartermaster", "Taskmaster", "Banker", "Merchant", "Outfitter", "Elder", "Scout", "Labyrinth"]
    for n, f in FLOORS.items():
        words += [f["town"], f["name"].replace("The ", "")]
    words += [t.split()[-1] for t in layout_floor.TASKMASTERS.values()]
    import importlib.util
    for n in FLOORS:
        if importlib.util.find_spec(f"floor{n}_plan") is not None:
            plan = importlib.import_module(f"floor{n}_plan")
            words += [c["title"].replace("The ", "").replace("the ", "") for c in plan.CAMPS]
    return sorted(set(words), key=str.lower)


def check_riddles():
    """Every floor has twelve riddles, all different, and none names a banned word. Raises on the first fault."""
    banned = riddle_banned()
    seen = set()
    for n in FLOORS:
        rows = RIDDLES.get(n)
        if not rows or len(rows) != 12:
            raise SystemExit(f"AD8: floor {n} has {len(rows or [])} riddles, not 12")
        for k, r in enumerate(rows, 1):
            for w in banned:
                if w.lower() in r.lower():
                    raise SystemExit(f"AD8: floor {n} riddle {k} holds the word '{w}': {r}")
            if r in seen:
                raise SystemExit(f"AD8: floor {n} riddle {k} is used twice")
            seen.add(r)
    return len(seen)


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
    print(f"riddles: {check_riddles()} checked, none names a place")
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
        if n == 2:      # PL6 (Jay, 2026-12-24: "approve pl6-batch19-floor2-fish-r2"): Floor 2's seven fish on items of
            items = [7374, 7375, 7376, 7377, 6569, 3598, 8010]      # their own (SpireFishing.OWN: each cooks as the fish above)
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
