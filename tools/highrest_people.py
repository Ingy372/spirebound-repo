#!/usr/bin/env python3
"""Highrest's people (roadmap HL5): Floor 2's town, its named townsfolk, their shops and the town's errands.

One table, CAST, in the same form as Hearthgate's (tools/gen_npcs.py NPCS): a name, a look, a greeting, voices, a shop.
Each person also has a voice of their own in what they say (job, the First Climb, one thing they know about the
Highlands) and a place: an NPC the map already spawns (the map's old placeholder name is renamed when the map is
written, NPC_RENAMES, read by tools/mapgen.py), a spot the town kept for them (maps/highrest_plan.py: f2_npc_*), or a
place near something in town where they are put at start-up (scripts/spirebound/highrest_people.lua).

Prices are never made up here: Floor 2's priced rows come from the Floor 2 economy's own source
(tools/gen_floor_content.py npc_defs, which tools/economy_floor2.py models), the rest are Hearthgate's prices for the
same item (tools/gen_npcs.py), and the Verdant Waycrystal's price comes from tools/crystals.py. Quest and errand
rewards are about ten minutes of hunting on the ground they send you to (data/economy_floor2.csv).

Writes:
  server/data-spirebound/npc/highrest_*.lua              one file per person
  server/data-spirebound/lib/spirebound/highrest_people.lua   what each one says and where they stand
  server/data-spirebound/lib/spirebound/highrest_quests.lua   Floor 2's jobs and errands, the Herd Road's rewards
Usage: python tools/highrest_people.py [--check]
Everything here is Claude's call (Jay can veto): names, voices, errands and reward sizes.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT / "tools", ROOT / "maps"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

DP = ROOT / "server" / "data-spirebound"
NPC_DIR = DP / "npc"
LIB = DP / "lib" / "spirebound"

# The map's placeholder names (maps/highrest_plan.py, maps/highrest.py) -> the person who stands there now.
# tools/mapgen.py applies this when it writes world/spirebound-npc.xml, so a map build keeps the people.
NPC_RENAMES = {
    "Elder of Highrest": "Elder Odila",
    "Banker of Highrest": "Banker Hollis",
    "Quartermaster of Highrest": "Quartermaster Tavish",
    "Merchant of Highrest": "Trader Gethin",
    "Outfitter of Highrest": "Outfitter Rhosyn",
    "Priest of Highrest": "Keeper Anwen",
    "Scout of Highrest": "Scout Lowen",
}
QUARTERMASTER, OUTFITTER = NPC_RENAMES["Quartermaster of Highrest"], NPC_RENAMES["Outfitter of Highrest"]
ELDER, SCOUT = NPC_RENAMES["Elder of Highrest"], NPC_RENAMES["Scout of Highrest"]

TOWN = (2105, 1210)   # Highrest's corner in the world (maps/highrest_plan.py TOWN + Floor 2's origin)


def town(x, y, z=7):
    """A place in town from maps/highrest_plan.py's own numbers (tiles from the town's corner)."""
    return (TOWN[0] + x, TOWN[1] + y, z)


# ---------------------------------------------------------------- the shops (no made-up prices)
def _rows(d, ids=None):
    return [r for r in d.get("shop", []) if ids is None or r[1] in ids]


def shops(mounts=True):
    """Each shop's rows (name, client id, buy, sell). mounts=False leaves out Wyn's oat cake (tools/economy_floor2.py
    prices it, so it reads the shops without it)."""
    import crystals
    import gen_floor_content
    import gen_gear
    from floors import FLOORS
    from gen_npcs import NPCS as HG
    base = gen_floor_content.npc_defs(2, FLOORS[2])        # Floor 2's priced rows: what tools/economy_floor2.py models
    flasks = _rows(HG["hearthgate_alchemist"], {283, 284, 285})
    # FB5 (DESIGN 3.3, Claude's call): what a Floor 2 hunter of level 30 to 55 needed and could only buy in Hearthgate, at
    # Hearthgate's prices: poison arrows and the quiver (the Fletcher's), and parcels, labels and letters for Highrest's
    # mailbox (the Postmaster's)
    fletcher = _rows(HG["hearthgate_fletcher"], {3448, 35562})
    post = _rows(HG["hearthgate_postmaster"])
    out = {
        # great potions need level 80 (potions.lua): nobody on Floor 2 can drink one, so Highrest does not stock them
        "quartermaster": [r for r in base["floor2_quartermaster"]["shop"] if r[1] not in (238, 239)] + flasks
        + gen_gear.shop_rows_f2("quartermaster") + fletcher,
        "merchant": base["floor2_merchant"]["shop"] + _rows(HG["hearthgate_merchant"], {2920, 2853, 3600}) + post,
        "outfitter": base["floor2_outfitter"]["shop"],
        # the fares between the towns (R10b): every town's Runewright sells every town's Waycrystal (tools/crystals.py)
        "runewright": [r for r in _rows(HG["hearthgate_runewright"]) if r[1] not in {i for _c, i in crystals.CRYSTALS.values()}]
        + gen_gear.shop_rows_f2("runewright") + crystals.fare_rows(),
        "inn": _rows(HG["hearthgate_innkeeper"]),
        "smith": _rows(HG["hearthgate_weaponsmith"]) + gen_gear.shop_rows_f2("smith"),          # AR4: Floor 2's bottom rungs
        "armourer": _rows(HG["hearthgate_armorer"]) + gen_gear.shop_rows_f2("armourer"),
        "rope": _rows(HG["hearthgate_merchant"], {3003, 3457}),   # FB5: the two climbing tools (rope spots and holes) at the ropewalk
        "stall": _rows(HG["hearthgate_innkeeper"], {3607, 3582, 3577}),
    }
    if mounts:   # HL10: Wyn sells oat cake once you have ridden out (lib/spirebound/mounts.lua mayBuy); price from the Floor 2 economy
        import gen_mounts
        out["stable"] = [("oat cake", gen_mounts.OAT_CAKE_ITEM[0], gen_mounts.prices()["oat_cake"], None)]
    return out


# ---------------------------------------------------------------- the cast
# kind: "bank", "priest" or None. place: ("xml", old name) | ("point", world point) | ("near", (x, y, z), radius, in town)
# job / climb / highlands: what they answer to "job", "climb" (the First Climb) and "highlands". talk: ((words), line).
# giver: hands out quests (SpireQuests.talk). gear: offers the weaponsmiths' work. craft: Floor 2's recipes.
CAST = {
    "highrest_elder": dict(
        name=ELDER, desc="the elder of Highrest's Moot", look=(148, 0, 57, 57, 76, 0), place=("xml", "Elder of Highrest"),
        where="the Moot House, at the north end of Highrest", giver=True,
        greet="Sit, |PLAYERNAME|, the Moot's benches don't bite. A herd goes as fast as its slowest ewe, and so does a story. Ask me about the {first climb}, the {highlands}, or a {quest}.",
        voices=["A herd goes as fast as its slowest ewe.", "Wind's from the mesas. The herds will come down early."],
        job="I keep the Moot: the herders' council, and the town's long memory. When the herds come home whole, I'm the one who counts them.",
        climb="I was nine when thirty-six strangers came up the herd road with rope on their backs. I walked them up to the waystation myself. Ask me for a {quest} and I'll tell it properly.",
        highlands="The herds go up to the mesas in spring and come down to the Downs before the first snow. Anything that stays up there past autumn ends as bones. Look at the mesas and you'll see how many forgot."),
    "highrest_banker": dict(
        name=NPC_RENAMES["Banker of Highrest"], desc="the banker of Highrest", look=(132, 115, 76, 35, 116, 0),
        place=("xml", "Banker of Highrest"), kind="bank", where="the Forge, at its west end",
        greet="The bank of Highrest, |PLAYERNAME|. Coin doesn't wander off in the night; sheep do. Your {balance}, {deposit}, {withdraw}, or your account {vault}.",
        voices=["Coin doesn't wander off in the night. Sheep do.", "Counted twice, written once."],
        job="I keep the town's coin. The herders still pay in fleeces half the year; I write those down too.",
        climb="Their captain's people paid for everything in good silver. My grandmother wore one of their coins on a string until the day she died.",
        highlands="Highrest pays in wool more than in gold. The bank is new; the tally sticks in the Moot House are older than the walls."),
    "highrest_quartermaster": dict(
        name=QUARTERMASTER, desc="the quartermaster of Highrest", look=(134, 95, 38, 76, 115, 0), craft=True,
        place=("xml", "Quartermaster of Highrest"), where="the Quartermaster's store on Ledge Row",
        greet="Supplies, |PLAYERNAME|. Every ounce you carry is an ounce you climb, so buy what you need and not a flask more. Ask for a {trade}, or bring Highland hides and horns and I'll {craft} them into arrows, bolts and potions.",
        voices=["Every ounce you carry is an ounce you climb.", "Strong potions and arrows! Nothing you can't lift!"],
        job="I stock what keeps climbers alive up here: strong potions, arrows, bolts, spears. And I turn your hides and horns into more of them.",
        climb="Their quartermaster, a man called Sallow, traded us rope for salt. Good rope. Bad salt. He never came back for the rest of his order.",
        highlands="Strong potions only, up here. The great ones take a level-80 stomach, and nobody on this floor has one yet. Don't waste your gold on them below."),
    "highrest_merchant": dict(
        name=NPC_RENAMES["Merchant of Highrest"], desc="the trader of Highrest", look=(128, 78, 86, 107, 115, 0),
        place=("xml", "Merchant of Highrest"), where="the trading house on Winch Lane", giver=True,
        greet="Hello hello, |PLAYERNAME|! Everything I sell came up the winch and everything you sell me goes down it. Rope, shovels, food, fishing gear: ask for a {trade}.",
        voices=["Fresh off the winch! Rope, lamps, bread!", "Prices include the climb!"],
        job="I trade whatever comes up the winch from the Downs. The price includes the climb, and the climb is steep.",
        climb="My father sold them lamp oil. Eleven casks. He said they burned it like they had somewhere to be.",
        highlands="Salt and iron come up the winch, wool and hides go down. When the winch stops, Highrest eats cheese until it starts again."),
    "highrest_outfitter": dict(
        name=OUTFITTER, desc="the outfitter of Highrest", look=(137, 79, 62, 113, 95, 0),
        place=("xml", "Outfitter of Highrest"), where="the outfitter and tailor's shop on Winch Lane",
        greet="Hides, horns, plumes and stings, |PLAYERNAME|: I buy everything this floor grows on its beasts, and the gear its cutthroats steal. Ask for a {trade}.",
        voices=["I buy hides, horns and plumes!", "A grazer horn takes a polish. A cat's pelt takes patience."],
        job="I buy what the Highlands' beasts leave behind and turn it into coats for the next fools up the herd road.",
        climb="They came up in Floor 1 wool and froze. My grandmother sold them hides; they left wearing half the Downs.",
        highlands="Grazer horn takes a polish, strider plume takes a dye, and a ridge cat's pelt takes nothing but patience. Blight wasp stings: wear gloves."),
    "highrest_priest": dict(
        name=NPC_RENAMES["Priest of Highrest"], desc="the keeper of Highrest's temple", look=(141, 0, 86, 86, 0, 0),
        place=("xml", "Priest of Highrest"), kind="priest", where="Highrest Temple, in the lap of the Crown",
        greet="Be still a moment, |PLAYERNAME|. The Crown keeps the wind off. I can {heal} you, and pray the {blessings} over you.",
        voices=["The wind takes, the Crown shelters.", "A flower for the Fallen when the herds come home."],
        job="I keep the temple on the Crown, where fallen climbers wake, and the Fallen's Rest below, where the ones who didn't wake lie.",
        climb="Some of them lie in the Fallen's Rest, between Rimside and the crags. We tend the stones still. Nobody remembers which stone is whose.",
        highlands="The wind off the mesas carries for miles up here. The herders read it like a calendar: from the north, bring the herds down; from the south, sleep in."),
    "highrest_scout": dict(
        name=SCOUT, desc="the scout of Highrest's north gate", look=(129, 58, 63, 58, 114, 0), giver=True,
        place=("xml", "Scout of Highrest"), where="Highrest's north gate, where the Pass road leaves town",
        greet="North gate. {quest}, {report}, or keep walking, |PLAYERNAME|.",
        voices=["Pass road's open. Mind the bulls.", "Eyes north."],
        job="I watch the Pass road, and I pay climbers who thin what comes down it.",
        climb="They went north through the Pass, the ones who could. Nobody came back down it. Nobody ever does.",
        highlands="The Pass is the only way up. Something with one horn keeps it. You'll hear it before you see it."),
    "highrest_innkeeper": dict(
        name="Innkeeper Morwen", desc="the innkeeper of the Tethered Ram", look=(136, 78, 96, 59, 115, 0), giver=True,
        place=("point", "f2_npc_innkeeper"), where="the Tethered Ram, the inn at the top of the Switchback, behind the bar",
        greet="Come in out of the wind, |PLAYERNAME|! Mutton stew, barley bread and a seat by the fire. Ask for a {trade}, a {quest}, or have a look at the climbers' {board} by the door.",
        voices=["Stew's hot and the fire's lit!", "Chalk your name on the board, climber!"],
        job="I keep the Tethered Ram, and the climbers' board by the door: who went up, who came down. Chalk your name on it.",
        climb="My grandfather chalked the oldest line on the board the night they left: 'Thirty-six went up. None came down.' We've never rubbed it out.",
        highlands="Mutton stew, barley bread and the cheese from the folds: that's Highland cooking. Everything else is salt and hope.",
        talk=[(("board",), "The climbers' board, by the door. Every climber who reaches Highrest chalks a line on it, and the oldest line nobody touches. Read it.")]),
    "highrest_smith": dict(
        name="Smith Garrow", desc="the smith of Highrest's forge", look=(143, 78, 76, 115, 95, 0), gear=True,
        place=("point", "f2_npc_smith"), where="the Forge, in the middle forge room",
        greet="Mind the sparks, |PLAYERNAME|. I work to the same book as the weaponsmiths below: bring shards and I'll {upgrade} your Spirebound weapon or armour, {reforge}, {retune}, {refine}, {salvage} or {replace}. Or ask for a {trade}.",
        voices=["Mind the sparks!", "Highland ore's half slag. Bring me something better."],
        job="I keep the forge. Highland ore is poor and full of slag, so what I make up here, I make from what you climbers bring me.",
        climb="Their smith worked this forge for a month. There's still a dent in my anvil from his hammer. Bigger hammer than mine, and I've a big hammer.",
        highlands="Ore comes up the winch from the Downs' old diggings, and it's half slag. The good iron on this floor walks around on four legs wearing horns."),
    "highrest_armourer": dict(
        name="Armourer Brisa", desc="the armourer of Highrest's forge", look=(139, 113, 38, 76, 96, 0), giver=True,
        place=("point", "f2_npc_armourer"), where="the Forge, in the east forge room",
        greet="Armour for the horns and the wind, |PLAYERNAME|. Ask for a {trade}, or for a {quest} if you've the nerve to prove yourself on your own ground.",
        voices=["Horns, not teeth! Dress for both ends!", "Leather, chain, brass!"],
        job="I fit armour against horns. A grazer hits you from the front, a cat from behind. Dress for both.",
        climb="Their shield-bearers left a stack of broken shields behind the forge. Horns went clean through. I keep them to show customers.",
        highlands="Up here it's horns, not teeth. Every beast on the Highlands wants to put something through you; the trick is being somewhere else when it does."),
    "highrest_runewright": dict(
        name="Runewright Tesk", desc="the runewright of Highrest", look=(130, 95, 113, 114, 76, 0), giver=True,
        place=("point", "f2_npc_runewright"), where="the Runewright's shop on Wool Lane, behind the counter",
        greet="Ah. Hm. Yes, |PLAYERNAME|. Blank runes, wands, rods, and the Verdant Waycrystal, if you want the Highlands to remember where home is. Ask for a {trade}. Or a {quest}, if you're going anywhere dangerous.",
        voices=["Verdant Waycrystals! Hold it still and it knows the way!", "Blank runes, freshly cut."],
        job="I cut runes and tune waycrystals. The Verdant one takes the Highlands' green the way the amber takes Floor 1's honey light.",
        climb="They carried no crystals; there were none then. Imagine climbing this high with no way home. Then imagine choosing it.",
        highlands="Hold a Verdant Waycrystal still for three breaths and it takes you to Highrest, or to the gate of a ground you're strong enough for. It does nothing in a fight. Nothing at all. I've had complaints."),
    "highrest_stablehand": dict(
        name="Stablehand Wyn", desc="the keeper of Highrest's stable", look=(137, 58, 68, 109, 115, 0),
        place=("point", "f2_npc_stablemaster"), where="the stable yard on Tally Lane",
        greet="Oh! A visitor. Hello, |PLAYERNAME|. The {stable}'s shut, I'm afraid. I keep it swept anyway.",
        voices=["Stalls swept, water fresh.", "One day this yard will be the busiest in town."],
        job="I keep Highrest's stable. It's shut: the stalls stand empty. I sweep them every morning all the same.",
        climb="They walked. Everybody walked, back then. The herders still do.",
        highlands="No Highland beast has ever carried a rider. Not yet. Some of the herders swear a grazer could be gentled to it, if anyone had the patience.",
        talk=[(("stable", "stables", "mount", "mounts", "ride", "riding", "horse"), "Shut, for now. No beast on the Highlands has been gentled to the saddle yet. When one is, this yard opens first, and I'll be here with the brushes.")]),
    "highrest_ropemaker": dict(
        name="Ropemaker Iwan", desc="the ropemaker of the Ropewalk", look=(128, 58, 79, 109, 115, 0),
        place=("point", "f2_npc_ropemaker"), where="the Ropewalk, the long shed on Rimside",
        greet="Forty paces of rope, |PLAYERNAME|, laid right here, twisted tight. Buy the rope before the boots. Ask for a {trade}.",
        voices=["Buy the rope before the boots!", "Forty paces, laid and twisted!"],
        job="I lay rope on this walk, forty paces at a time, the way my grandfather did. Every cliff on this floor has a rope on it somewhere. Mine, mostly.",
        climb="My grandfather laid rope for the First Climb: forty paces for every climber. One coil was never collected.",
        highlands="Every cliff on this floor has a rope on it somewhere. If it's frayed, it isn't mine."),
    "highrest_woolfactor": dict(
        name="Woolfactor Petrin", desc="the wool factor of the Old Wool Hall", look=(132, 0, 79, 79, 115, 0), giver=True,
        place=("point", "f2_npc_woolfactor"), where="the Old Wool Hall, the depot, by the weighing beam",
        greet="Oh. Hello, |PLAYERNAME|. Mind the lockers. Are you here about the wool? Nobody is ever here about the wool. Ask me for a {quest}, if you like.",
        voices=["Two hundred fleeces this season, and no buyer.", "The weighing beam doesn't lie."],
        job="I was the wool factor. I still am, in a way: I weigh the fleeces, write them in the book, and wait for a buyer who never comes up the winch.",
        climb="The weighing book has a page for them: thirty-six fleeces bought, paid in silver, never collected. I've never known what they wanted with fleeces.",
        highlands="Highrest was a wool town before it was a climbers' town. The fleeces still come in twice a year; the buyers don't."),
    "highrest_shepherdess": dict(
        name="Shepherdess Nessa", desc="a shepherdess selling cheese in Shearing Square", look=(136, 79, 0, 79, 115, 0),
        place=("near", town(41, 27), 4, True), where="the wool stall in Shearing Square",
        greet="Cheese from the folds, |PLAYERNAME|, and mutton fresh down from the Downs. Ask for a {trade}. And I'll buy your meat, if you've been hunting.",
        voices=["Fold cheese! Mutton!", "Fresh from the Downs!"],
        job="I sell what the herds give: cheese, mutton, ham. The wool goes to Petrin, who weighs it and sighs at it.",
        climb="Gran says one of them married a herder and stayed. Gran says a lot of things. But she says that one a lot.",
        highlands="The herders' camp east of town moves with the herds. If you can't see the smoke, they've gone up the mesas."),
    "highrest_winchmaster": dict(
        name="Winchmaster Bryce", desc="the master of Highrest's goods winch", look=(134, 78, 58, 58, 76, 0), giver=True,
        place=("near", (2155, 1271, 7), 4, True), where="the goods winch at the cliff edge, south of town",
        greet="Stand back from the edge, |PLAYERNAME|. And before you ask: no. Climbers are not cargo. Want a {quest}? Then I've a use for you.",
        voices=["Climbers are not cargo!", "Rope's checked every morning. Every morning."],
        job="I run the goods winch. A hundred and twenty paces down to the Downs, and the rope's checked every morning. Climbers are not cargo. I've said so twice today.",
        climb="Thirty-six of them, and not one asked to ride the winch. I liked them for that.",
        highlands="The winch drops a hundred and twenty paces. Wool, hides and ore go down; salt and iron come up. Nothing else, and nobody."),
    "highrest_herdsman": dict(
        name="Herdsman Cadoc", desc="a herdsman of the Highlands", look=(143, 58, 79, 79, 115, 0), giver=True,
        place=("near", "f2_herders_camp", 6, False), where="the herders' camp, east of Highrest on the Shelf",
        greet="Mm. {quest}, climber? Or just warming your hands, |PLAYERNAME|?",
        voices=["Easy now. Easy.", "Wind's turning."],
        job="I mind the herds. They know the safe ways better than any map. Follow them, not your nose.",
        climb="They followed the herd road because we told them to. The herds know the safe way. The mesas don't care.",
        highlands="Grazers run when they're hurt and come back when they're not. Chase one and the whole herd chases you."),
}


# ---------------------------------------------------------------- rewards: about ten minutes on the ground
def ground_rates():
    """ground id -> (mean base experience per hour, mean coins per hour) over its rows (data/economy_floor2.csv)."""
    out = {}
    with open(ROOT / "data" / "economy_floor2.csv", newline="") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["id"], []).append((float(r["base_xp_h"]), float(r["gold_h"])))
    return {g: (sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v)) for g, v in out.items()}


def reward(ground, minutes=10, scale=1.0):
    xp, gold = ground_rates()[ground]
    return dict(exp=int(round(xp * minutes / 60 * scale, -2)), gold=int(round(gold * minutes / 60 * scale, -1)))


# The Herd Road's chapters (lib/spirebound/highrest.lua has their words): the ground each is paid like, and a bit more
# for the two party fights at the end.
CHAPTER_PAY = [("f2_downs", 1.0), ("f2_flats", 1.0), ("f2_ridge", 1.0), ("f2_ridge", 1.0), ("f2_steppe", 1.0),
               ("f2_mesa", 1.0), ("f2_canyon", 1.5), ("f2_roost", 1.5)]


# ---------------------------------------------------------------- Floor 2's jobs and errands
def _report(giver, where):
    return f"Return to {giver} ({where}) and say 'report'."


def quests():
    """Every Floor 2 quest except the Herd Road's chapters. The old generated three (q2_1..q2_3) and the Hornbreaker's
    Due keep their ids and storages, so nothing already counted is lost; they are paid jobs now."""
    W = {d["name"]: d["where"] for d in CAST.values()}
    petrin, gethin, morwen, brisa = "Woolfactor Petrin", NPC_RENAMES["Merchant of Highrest"], "Innkeeper Morwen", "Armourer Brisa"
    cadoc, bryce, tesk = "Herdsman Cadoc", "Winchmaster Bryce", "Runewright Tesk"
    out = [
        # jobs (ids and storages kept from the generated ones)
        dict(id="q2_1", job=True, name="Highrest: Fleece Count", giver=petrin, storage=50201, killStorage=50211,
             target="Horned Grazer", count=30, reward=dict(gold=3000),
             offer="The herds won't come into the folds while horned grazers run wild on the Downs: they lead the ewes off. Thirty of them, and I might have a fleece count worth writing down. Will you?",
             step="Hunt Horned Grazers on the Grazing Downs (just south-west of Highrest): %d of %d.",
             report=_report(petrin, W[petrin]), thanks="The ewes are coming in. Thirty grazers! I'll write you in the book. 3,000 gold, from the Moot's purse."),
        dict(id="q2_2", job=True, name="Highrest: Clear the Flats", giver=gethin, storage=50202, killStorage=50212,
             target="Dust Strider", count=30, requires="q2_1", reward=dict(gold=4000),
             offer="Dust striders on the flats south-east of town peck the carters' mules bald. Thirty of them and the carts can come round to the winch again. Yes?",
             step="Hunt Dust Striders on Strider Flats (south-east of Highrest): %d of %d.",
             report=_report(gethin, W[gethin]), thanks="Carts are moving! The mules thank you, in their way. 4,000 gold."),
        dict(id="q2_3", job=True, name="Highrest: The Herd Bulls", giver=SCOUT, storage=50203, killStorage=50213,
             target="Herd Bull", count=3, reward=dict(gold=7000),
             offer="Herd bulls lead the packs on Hornpath Ridge and in the Bullrun. Kill the leader and the herd scatters. Three of them. Can you?",
             step="Defeat Herd Bulls (on Hornpath Ridge, north-east of Highrest, and in the Bullrun Canyon): %d of %d.",
             report=_report(SCOUT, W[SCOUT]), thanks="Three leaders down. The packs scatter. 7,000 gold."),
        dict(id="q2_horn1", job=True, name="The Hornbreaker's Due (1 of 2)", giver=SCOUT, storage=50231, killStorage=50232,
             target="Ridge Cat", count=40, reward=dict(gold=1000),
             offer="Ridge cats stalk our herders. Forty of them, and the herders will trust you. Will you?",
             step="Hunt Ridge Cats (Ridgecat Crags, west of Highrest, and Hornpath Ridge): %d of %d.",
             report=_report(SCOUT, W[SCOUT]), thanks="The herders are talking about you. Ask me again: there is one more thing."),
        dict(id="q2_horn2", job=True, name="The Hornbreaker's Due (2 of 2)", giver=SCOUT, storage=50233, killStorage=50234,
             target="Stonehide Bull", count=5, reward=dict(gear=True), requires="q2_horn1",
             offer="The stonehide bulls in the Bullrun and in the labyrinth wear horns tougher than steel. Five of them, and our smith will forge you gear from what they leave.",
             step="Defeat Stonehide Bulls (Bullrun Canyon, north of Highrest, and the labyrinth): %d of %d.",
             report=_report(SCOUT, W[SCOUT]), thanks="Smith Garrow outdid himself. This is yours."),
        # errands: a new arrival is sent to each kind of ground once (training, class, mixed, group, large)
        dict(id="h2_downs", name="Errand: Mutton for the Ram", giver=morwen, storage=52521, killStorage=52531,
             target="Horned Grazer", count=15, minLevel=35, reward=reward("f2_downs"),
             offer="The stew pot's down to bones. The Grazing Downs, just south-west of town through the gate, are full of horned grazers. Fifteen of them, and mind: they run when they're hurt and come back with friends. Your first Highland hunt?",
             step="Hunt Horned Grazers on the Grazing Downs (the training ground just south-west of Highrest): %d of %d.",
             report=_report(morwen, W[morwen]), thanks="That'll fill the pot for a week! Sit, eat. And here's your pay."),
        dict(id="h2_class_arc", vocation=1, name="Errand: Proven on Your Ground (Arcanist)", giver=brisa,
             storage=52522, killStorage=52532, target="Dust Strider", count=30, minLevel=37, reward=reward("f2_flats"),
             offer="Every climber has a ground on this floor that suits their trade. Yours is Strider Flats, south-east of town: the striders come in flocks, and your fire clears a flock in a breath. Thirty of them, and I'll believe you're an Arcanist.",
             step="Hunt Dust Striders on Strider Flats (the Arcanists' ground, south-east of Highrest): %d of %d.",
             report=_report(brisa, W[brisa]), thanks="Thirty! The flats smell of singed feathers for a mile. You're an Arcanist, all right. Paid."),
        dict(id="h2_class_van", vocation=4, name="Errand: Proven on Your Ground (Vanguard)", giver=brisa,
             storage=52523, killStorage=52533, target="Ridge Cat", count=12, minLevel=42, reward=reward("f2_crags"),
             offer="Every climber has a ground on this floor that suits their trade. Yours is Ridgecat Crags, west of town: cats that hunt alone in tight rock, and somebody has to stand and trade blows with them. Twelve, and I'll believe you're a Vanguard.",
             step="Hunt Ridge Cats in Ridgecat Crags (the Vanguards' ground, west of Highrest): %d of %d.",
             report=_report(brisa, W[brisa]), thanks="Twelve cats and you're still standing. That's what the armour's for. Paid."),
        dict(id="h2_class_mys", vocation=2, name="Errand: Proven on Your Ground (Mystic)", giver=brisa,
             storage=52524, killStorage=52534, target="Blight Wasp", count=20, minLevel=44, reward=reward("f2_gully"),
             offer="Every climber has a ground on this floor that suits their trade. Yours is Blighthive Gully, east of town: wasps that spit poison, long wearing fights, and you're the one who heals through them. Twenty, and I'll believe you're a Mystic.",
             step="Hunt Blight Wasps in Blighthive Gully (the Mystics' ground, east of Highrest): %d of %d.",
             report=_report(brisa, W[brisa]), thanks="Twenty wasps and not a sting gone bad. Mystic. Paid."),
        dict(id="h2_class_ran", vocation=3, name="Errand: Proven on Your Ground (Ranger)", giver=brisa,
             storage=52525, killStorage=52535, target="Hill Cutthroat", count=15, minLevel=48, reward=reward("f2_mesa"),
             offer="Every climber has a ground on this floor that suits their trade. Yours is Cutthroat Mesa, far north-east: cutthroats on open ledges, long sight lines, room to shoot. Fifteen of them, and I'll believe you're a Ranger.",
             step="Hunt Hill Cutthroats on Cutthroat Mesa (the Rangers' ground, far north-east of Highrest): %d of %d.",
             report=_report(brisa, W[brisa]), thanks="Fifteen, and never once in reach of a knife. Ranger. Paid."),
        dict(id="h2_ridge", name="Errand: A Lamb a Night", giver=cadoc, storage=52526, killStorage=52536,
             target="Ridge Cat", count=10, minLevel=40, reward=reward("f2_ridge"),
             offer="Ridge cats take a lamb a night from the herd on Hornpath Ridge, north-east of town. Grazers, cats and a bull share that ground: mind all three. Ten cats. Will you?",
             step="Hunt Ridge Cats on Hornpath Ridge (the mixed ground north-east of Highrest): %d of %d.",
             report=_report(cadoc, W[cadoc]), thanks="Mm. The lambs will sleep. Here."),
        dict(id="h2_canyon", name="Errand: Brake Shoes", giver=bryce, storage=52527, killStorage=52537,
             target="Stonehide Bull", count=12, minLevel=52, reward=reward("f2_canyon"),
             offer="Stonehide plate makes the only brake shoe that holds the winch on a wet day. The stonehide bulls run in Bullrun Canyon, north of town, and they run in herds: take a party of three or four, a tank, someone to heal. Twelve bulls. Will you?",
             step="With a party, defeat Stonehide Bulls in Bullrun Canyon (the group ground north of Highrest): %d of %d.",
             report=_report(bryce, W[bryce]), thanks="Twelve! The winch will hold through the wet season. Good work, and good team. Paid."),
        dict(id="h2_roost", name="Errand: Wyrm-Scale for the Crystals", giver=tesk, storage=52528, killStorage=52538,
             target="Mesa Wyrmling", count=8, minLevel=55, reward=reward("f2_roost"),
             offer="A Verdant Waycrystal is tuned against wyrm-scale, and I've run out. The Mesa Wyrm's Roost, on the tallest mesa far north-west, is the hardest ground on this floor: take six, and take it in turns to be brave. Eight wyrmlings. Will you?",
             step="With a party of up to six, defeat Mesa Wyrmlings in the Mesa Wyrm's Roost (the large-group ground, far north-west): %d of %d.",
             report=_report(tesk, W[tesk]), thanks="Hm. Yes. Scales from eight wyrmlings, the crystals will sing. Paid, with my thanks, and my astonishment."),
    ]
    for q in out:
        q["floor"], q["side"] = 2, True
    return out


# ---------------------------------------------------------------- writing
def lua_str(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def lua_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return lua_str(v)
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {lua_val(x)}" for k, x in v.items()) + " }"
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(lua_val(x) for x in v) + " }"
    raise TypeError(v)


SHOP_OF = {"highrest_quartermaster": "quartermaster", "highrest_merchant": "merchant", "highrest_outfitter": "outfitter",
           "highrest_runewright": "runewright", "highrest_innkeeper": "inn", "highrest_smith": "smith",
           "highrest_armourer": "armourer", "highrest_ropemaker": "rope", "highrest_shepherdess": "stall",
           "highrest_stablehand": "stable"}
# HL10: these people hand their words to the mounts first (lib/spirebound/mounts.lua SpireMounts.talk): Wyn's stable and
# The First Saddle, Iwan's halter
MOUNT_TALK = {"highrest_stablehand", "highrest_ropemaker"}


def check_prices(sh):
    """No buy-low/sell-high loop between any two shops in the game (Hearthgate's and Highrest's)."""
    from gen_npcs import NPCS as HG
    buys, sells = {}, {}
    for rows in [d.get("shop", []) for d in HG.values()] + list(sh.values()):
        for _n, cid, buy, sell in rows:
            if buy:
                buys[cid] = min(buys.get(cid, buy), buy)
            if sell:
                sells[cid] = max(sells.get(cid, sell), sell)
    return [f"item {c}: sells for {sells[c]} but can be bought for {buys[c]}" for c in sells if c in buys and sells[c] >= buys[c]]


NPC_TEMPLATE = '''-- Generated by tools/highrest_people.py (roadmap HL5): edit the table there, not this file.
local npcName = {name}
local npcType = Game.createNpcType(npcName)
local npcConfig = {{}}
npcConfig.name = npcName
npcConfig.description = {desc}
npcConfig.health = 100
npcConfig.maxHealth = npcConfig.health
npcConfig.walkInterval = 2000
npcConfig.walkRadius = 1  -- NPCs only listen within 3 tiles: 1 behind a counter + 1 step keeps a player at the counter in earshot
npcConfig.outfit = {{ lookType = {l0}, lookHead = {l1}, lookBody = {l2}, lookLegs = {l3}, lookFeet = {l4}, lookAddons = {l5} }}
npcConfig.flags = {{ floorchange = false }}
npcConfig.voices = {{
	interval = 45000,
	chance = 25,
{voices}}}
{shop}
local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
npcType.onThink = function(npc, interval) npcHandler:onThink(npc, interval) end
npcType.onAppear = function(npc, creature) npcHandler:onAppear(npc, creature) end
npcType.onDisappear = function(npc, creature) npcHandler:onDisappear(npc, creature) end
npcType.onMove = function(npc, creature, from, to) npcHandler:onMove(npc, creature, from, to) end
npcType.onSay = function(npc, creature, type, message) npcHandler:onSay(npc, creature, type, message) end
npcType.onCloseChannel = function(npc, player) npcHandler:onCloseChannel(npc, player) end
{trade_start}npcType.onBuyItem = function(npc, player, itemId, subType, amount, ignore, inBackpacks, totalCost)
	if SpireMounts and not SpireMounts.mayBuy(player, itemId) then -- HL10: oat cake is for riders (The First Saddle first)
		player:sendCancelMessage("Wyn keeps the oat cake for riders. Ask about the first saddle.")
		return
	end
	-- (as Hearthgate's shops: "ignore capacity" is never passed on; a purchase too heavy to carry is refused in words)
	local it = ItemType(itemId)
	if it and it:getWeight(amount) > player:getFreeCapacity() then
		player:sendCancelMessage("You can't carry that much. Make room or lighten your load first.")
		return
	end
	npc:sellItem(player, itemId, amount, subType, 0, false, inBackpacks)
end
npcType.onSellItem = function(npc, player, itemId, subtype, amount, ignore, name, totalCost)
	player:sendTextMessage(MESSAGE_TRADE, string.format("Sold %ix %s for %i gold.", amount, name, totalCost))
end
npcType.onCheckItem = function(npc, player, clientId, subType) end
{trade_end}
-- Murderers (red/black) get no service in town (DESIGN.md 6.4)
local function refuseMurderers(npc, player)
	if SpirePvP and SpirePvP.isMurderer(player) then
		npcHandler:say("I don't deal with murderers. Get out.", npc, player)
		return false
	end
	return true
end
{kind_logic}
local function creatureSayCallback(npc, player, type, msg)
	if not npcHandler:checkInteraction(npc, player) then
		return false
	end
{pre_call}	-- what this person says and does (lib/spirebound/highrest.lua): the First Climb, the Highlands, quests, the forge
	if SpireHighrest and SpireHighrest.talk(npc, npcHandler, player, msg, npcName) then
		return false
	end
{kind_call}	return true
end

npcHandler:setMessage(MESSAGE_GREET, {greet})
npcHandler:setMessage(MESSAGE_FAREWELL, "Good climbing, |PLAYERNAME|.")
npcHandler:setMessage(MESSAGE_WALKAWAY, "Good climbing.")
npcHandler:setCallback(CALLBACK_GREET, {greet_cb})
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new(), npcConfig.name, true, true, true)
npcType:register(npcConfig)
'''

PRIEST_LOGIC = '''
local HEAL_LEVEL = SpireFacts.PRIEST_HEAL_LEVEL -- free healing below this level (catch-up for new climbers)
local function priestSay(npc, player, msg)
	local pid = player:getId()
	if MsgContains(msg, "heal") then
		if player:getLevel() < HEAL_LEVEL or player:getHealth() < player:getMaxHealth() * 0.4 then
			player:addHealth(player:getMaxHealth() - player:getHealth())
			player:removeCondition(CONDITION_POISON)
			player:removeCondition(CONDITION_FIRE)
			player:removeCondition(CONDITION_ENERGY)
			player:removeCondition(CONDITION_BLEEDING)
			player:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
			npcHandler:say("Be whole again.", npc, player)
		else
			npcHandler:say("You are not hurt badly enough to need my help.", npc, player)
		end
	elseif MsgContains(msg, "bless") then
		npcHandler:say(SpireDifficulty.priestOfferText(player), npc, player)
		npcHandler:setTopic(pid, 1)
	elseif MsgContains(msg, "yes") and npcHandler:getTopic(pid) == 1 then
		local missing, cost = SpireDifficulty.priestPrice(player) -- only the prayers not yet carried are paid for (exploit review 2026-12-22)
		if #missing == 0 then
			npcHandler:say("You already carry every prayer I know.", npc, player)
		elseif player:removeMoneyBank(cost) then
			for _, i in ipairs(missing) do
				player:addBlessing(i, 1)
			end
			player:getPosition():sendMagicEffect(CONST_ME_HOLYAREA)
			npcHandler:say("It is done. Walk carefully all the same.", npc, player)
		else
			npcHandler:say("You don't have enough gold, in your backpack or the bank.", npc, player)
		end
		npcHandler:setTopic(pid, 0)
	end
end
'''

BANK_CALL = '''	if SpireVault and SpireVault.talk(npc, npcHandler, player, msg) then
		return true
	end
	npc:parseBank(msg, npc, player, npcHandler)
	npc:parseGuildBank(msg, npc, player, player:getId(), npcHandler)
	npc:parseBankMessages(msg, npc, player, npcHandler)
'''


def render(key, d, sh):
    look = list(d["look"]) + [0] * (6 - len(d["look"]))
    voices = "".join(f"\t{{ text = {lua_str(v)} }},\n" for v in d.get("voices", []))
    shop = ""
    rows = sh.get(SHOP_OF.get(key, ""), [])
    if rows:
        lines = []
        for name, cid, buy, sell in rows:
            parts = [f"itemName = {lua_str(name)}", f"clientId = {cid}"]
            if buy:
                parts.append(f"buy = {buy}")
            if sell:
                parts.append(f"sell = {sell}")
            lines.append("\t{ " + ", ".join(parts) + " },")
        shop = "npcConfig.shop = {\n" + "\n".join(lines) + "\n}\n"
    kind = d.get("kind")
    kind_logic, kind_call = "", ""
    greet_cb = "refuseMurderers"
    if kind == "priest":
        kind_logic, kind_call = PRIEST_LOGIC, "\tpriestSay(npc, player, msg)\n"
    elif kind == "bank":
        kind_call = BANK_CALL
        greet_cb = "function(npc, player) return refuseMurderers(npc, player) and NpcBankGreetCallback(npc, player) end"
    pre_call = ""
    if key == "highrest_stablehand":   # HL10: once riding is open Wyn greets you from an open yard
        greet_cb = ("function(npc, player) npcHandler:setMessage(MESSAGE_GREET, (SpireMounts and SpireMounts.ridingOpen()) "
                    "and SpireMounts.TEXT.wynGreet or " + lua_str(d["greet"]) + ") return refuseMurderers(npc, player) end")
    if key in MOUNT_TALK:
        pre_call = ("\t-- HL10: the stable, The First Saddle and the halter (lib/spirebound/mounts.lua)\n"
                    "\tif SpireMounts and SpireMounts.talk(npc, npcHandler, player, msg, npcName) then\n\t\treturn false\n\tend\n")
    tmpl = NPC_TEMPLATE
    if not rows:   # FB5: nobody without a shop list keeps the buy and sell handlers
        a, b = tmpl.index("{trade_start}"), tmpl.index("{trade_end}") + len("{trade_end}")
        tmpl = tmpl[:a] + tmpl[b:]
    tmpl = tmpl.replace("{trade_start}", "").replace("{trade_end}", "")
    return tmpl.format(name=lua_str(d["name"]), desc=lua_str(d["desc"]), l0=look[0], l1=look[1], l2=look[2],
                               l3=look[3], l4=look[4], l5=look[5], voices=voices, shop=shop, kind_logic=kind_logic,
                               kind_call=kind_call, greet=lua_str(d["greet"]), greet_cb=greet_cb, pre_call=pre_call)


def people_lua():
    L = ["-- Generated by tools/highrest_people.py (roadmap HL5): edit the table there, not this file.",
         "-- Highrest's people: what each one answers, and where they stand (lib/spirebound/highrest.lua uses it;",
         "-- scripts/spirebound/highrest_people.lua puts the ones the map does not spawn in their places at start-up).",
         "SpireHighrest = SpireHighrest or {}", "SpireHighrest.PEOPLE = {"]
    for key, d in CAST.items():
        f = dict(key=key, job=d["job"], climb=d["climb"], highlands=d["highlands"], where=d["where"])
        for flag in ("giver", "gear", "craft"):
            if d.get(flag):
                f[flag] = True
        if d.get("talk"):
            f["talk"] = [dict(words=list(w), line=line) for w, line in d["talk"]]
        kind, *rest = d["place"]
        if kind == "point":
            f["point"] = rest[0]
        elif kind == "near":
            centre, radius, in_town = rest
            if isinstance(centre, str):
                f["nearPoint"] = centre
            else:
                f["near"] = list(centre)
            f["radius"], f["inTown"] = radius, in_town
            if d.get("indoor"):
                f["indoor"] = True                  # inside a building: the nearest open tile, not the nearest roomy one
        else:
            f["map"] = rest[0]                      # spawned by the map (world/spirebound-npc.xml)
        L.append(f"\t[{lua_str(d['name'])}] = {lua_val(f)},")
    L.append("}")
    L.append("SpireHighrest.RENAMED = {")
    for old, new in NPC_RENAMES.items():
        L.append(f"\t[{lua_str(old)}] = {lua_str(new)},")
    L.append("}")
    L.append("-- where each one stands, said in the quest log and the offers (lib/spirebound/quests.lua whereText)")
    L.append("for name, p in pairs(SpireHighrest.PEOPLE) do")
    L.append("\tSpireQuests.WHERE[name] = { place = p.where, floor = 2, live = true }")
    L.append("end")
    return "\n".join(L) + "\n"


def quests_lua():
    L = ["-- Generated by tools/highrest_people.py (roadmap HL5): edit the table there, not this file.",
         "-- Floor 2's paid jobs and Highrest's errands (one to each kind of ground), and the Herd Road's rewards.",
         "SpireHighrest = SpireHighrest or {}"]
    for q in quests():
        L.append(f"table.insert(SpireQuests.list, {lua_val(q)})")
    pay = [reward(g, scale=s) for g, s in CHAPTER_PAY]
    L.append("-- the Herd Road's eight chapters: about ten minutes on the ground each one is paid like (the party fights more)")
    L.append("SpireHighrest.CHAPTER_PAY = " + lua_val(pay))
    return "\n".join(L) + "\n"


def write(path, text):
    path.write_bytes(text.encode("utf-8"))


def problems():
    sh = shops()
    out = check_prices(sh)
    names = [d["name"] for d in CAST.values()]
    if len(set(names)) != len(names):
        out.append("two people share a name")
    if not any(r[0] == "verdant waycrystal (floor 2)" for r in sh["runewright"]):
        out.append("the Runewright does not sell the Verdant Waycrystal")
    givers = {q["giver"] for q in quests()}
    for g in givers:
        if not any(d["name"] == g and d.get("giver") for d in CAST.values()):
            out.append(f"{g} gives a quest but is not marked giver")
    return out


def main(argv):
    bad = problems()
    if bad:
        print("highrest people:\n  " + "\n  ".join(bad))
        return 1
    if "--check" in argv:
        print("highrest people: ok")
        return 0
    sh = shops()
    for key, d in CAST.items():
        write(NPC_DIR / f"{key}.lua", render(key, d, sh))
    write(LIB / "highrest_people.lua", people_lua())
    write(LIB / "highrest_quests.lua", quests_lua())
    print(f"highrest people: {len(CAST)} NPCs, {len(quests())} quests written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
