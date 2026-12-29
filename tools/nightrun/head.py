"""The night run's head (design 6.2): a plain-rules planner that decides what a sensible player would do next and hands
the client (the hands, client/modules/game_autopilot/hands.lua) its next errand. No AI model is ever called.

What it may know (design 6.4, the fairness rule): what is on its screen (the state the client writes: position,
health, bag, chat and NPC lines, the spells it saw used), its "Next upgrade" line (!upgrade), what NPCs say (it follows
the {keywords} in their lines, as the game teaches), and the public wiki: the town map with its NPCs and the hunting
guide's grounds and levels (maps/floor1_plan.py CAMPS, world_points). It never reads the server's database or log to
decide anything; those are read only afterwards, for the report.
"""
from __future__ import annotations

import json
import re
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps"), str(ROOT / "tools" / "nightrun")]
import autopilot as AP  # noqa: E402
import grok_tester as GT  # noqa: E402
import party_play as PP  # noqa: E402
from floor1_plan import CAMPS  # noqa: E402
import client as NC  # noqa: E402
import watchdog as WD  # noqa: E402
import highrest_people as HP  # noqa: E402  (HL5: Floor 2's town, its quest givers)
from floor2_plan import CAMPS as F2_CAMPS, APEX as F2_APEX  # noqa: E402  (HL13: Floor 2's hunting guide)

# who hands out quests, by floor: a "Next" line that says "see X" or "report to X" sends the tester to X with the quest
# words (HL5 adds Highrest's people, the Herd Road's Elder Odila first; testers reach Floor 2 with HL13)
QUEST_GIVERS = ("Hunter Brannoch", "Captain Dorrow", "Miller Agna", "Fisher Corwin") +     tuple(d["name"] for d in HP.CAST.values() if d.get("giver"))

CLASSES = {"vanguard": "Vanguard", "ranger": "Ranger", "arcanist": "Arcanist", "mystic": "Mystic"}
COINS = {3031: 1, 3035: 100, 3043: 10000}
HP_POTIONS, MANA_POTIONS = (266, 236, 239), (268, 237, 238)
ARROWS = (3447, 3446, 3448)
# tier costs as Weaponsmith Garrick and the Upgrade window state them (lib/spirebound/gear_data.lua, Floor 1)
SHARDS_PER_TIER = 3
TIER_GRADE = {1: "rough", 2: "rough", 3: "cut", 4: "cut", 5: "flawless"}
TIER_GOLD = {1: 500, 2: 1000, 3: 2000, 4: 3500, 5: 6000}
# what a thing costs in town (the dearer shop where two sell it: Quartermaster Bryn, Fletcher Tamsin)
PRICE = {"health potion": 50, "mana potion": 56, "ham": 8, "arrow": 2}
# ground chests (scripts/spirebound/chests.lua): a player opens the chest of a ground when a lap passes near it, then
# leaves it for the 20 hours it takes to fill again; the waits are kept between runs, per character (lead, 2026-12-21)
CHEST_REACH = 45            # tiles of walk from where a lap step ends: a chest that close is "passed"
CHEST_WAIT = 20 * 3600
CHEST_MEMORY = NC.OUT / "chests.json"
CHEST_OPENED = re.compile(r"You found .+'s chest|The chest has filled again")
CHEST_EMPTY = re.compile(r"The chest is empty\. It fills again in about (\d+) hours")
CHEST_LOCKED = re.compile(r"The chest's lock is beyond you yet")  # below the ground's levels (exploit review 2026-12-22)
STALL_SECONDS = 1800      # design 14.3: 30 minutes of play without level or quest progress
# HL12: Floor 2's small game and evening (scripts/spirebound/floor2_herds.lua, floor2_evening.lua). Testers reach Floor 2
# with HL13; a tester standing on Floor 2 then, once every two hours of play, hunts a herd on the open land for a moment
# (one hit makes the whole herd bolt, and its alarm line reaches the client log) and uses the herders' fire (a supper
# and a tale at night, "the fire is cold" by day: either line proves the evening works). Coverage: floor2_herds.lua,
# floor2_evening.lua in tools/nightrun/coverage.json.
FLOOR2_BOX = (2000, 1000, 300)
FLOOR2_LIFE_EVERY = 7200


def on_floor2(st):
    x0, y0, size = FLOOR2_BOX
    return bool(st) and x0 <= st.get("x", 0) < x0 + size and y0 <= st.get("y", 0) < y0 + size


def floor_of(st):
    return 2 if on_floor2(st) else 1


# ------------------------------------------------------------------ HL13: the testers play Floor 2
# What a player learns of Floor 2 from the game and its public guide: the arrival ledge's sign ("Highrest is east along
# the road ... to the inn and the temple"), the town's people where they stand (the town map), the hunting guide's eight
# grounds with their levels and classes (maps/floor2_plan.py CAMPS) and the quest log (Journal, Quests tab).
F2_LEVEL = 35                       # Floor 2's levels (maps/floor2_plan.py: 35-60)
F2_TEMPLE, F2_LEDGE = "f2_temple", "f2_arrival_ledge"
VERDANT, VERDANT_PRICE = 11454, 730  # the Verdant Waycrystal (lib/spirebound/crystals_data.lua), Runewright Tesk sells it
VERDANT_KEEP = 1                    # one always kept for the way back up after a death (a death wakes you in Hearthgate)
F2_SELLERS = ("Outfitter Rhosyn", "Smith Garrow", "Armourer Brisa", "Trader Gethin", "Quartermaster Tavish")
F2_BANKER = "Banker Hollis"
F2_BUY = (("Innkeeper Morwen", ("ham",)), ("Quartermaster Tavish", ("arrow", "health potion", "mana potion")))
F2_PRICE = dict(PRICE, arrow=3)     # Quartermaster Tavish's arrows
WYN = "Stablehand Wyn"
# A lone tester never walks into a boss that needs a party (lead, HL13): each boss's room as its named point and a
# radius. walk() refuses any planned step inside one, and selftest fails when Floor 2 gets a boss this table lacks.
NEEDS_PARTY = {
    "Horn Brute": dict(point="f2_pass_arena", radius=13,
                       why="the Pass's boss: five Pilots at level 45 needed seven minutes (Floor 2 walk, round 6)"),
    "Crowned Aurochs": dict(point="f2_boss_spawn", radius=16,
                            why="Floor 2's guardian behind the labyrinth: a raid of about ten (roadmap FW4)"),
}
PARTY_TYPES = ("group", "large")    # a ground for a party (DESIGN.md 9.4): never chosen alone


_zones = None


def zone_at(pos):
    """The zone tier of a tile (world_points.lua WorldZones; later entries win, as lib/spirebound/pvp.lua reads them):
    what the client's floor banner shows a player ("Safe zone" in a town)."""
    global _zones
    if _zones is None:
        text = (ROOT / "server/data-spirebound/lib/spirebound/world_points.lua").read_text(encoding="utf-8")
        body = text[text.find("WorldZones"):]
        _zones = [(m[0], int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5])) for m in re.findall(
            r'tier = "(\w+)", x1 = (\d+), y1 = (\d+), x2 = (\d+), y2 = (\d+), z = (-?\d+)', body)]
    tier, rank = "open", 99   # boss rooms, then towns, win; otherwise later entries win (SpirePvP.tierOf, 2026-12-22)
    for t, x1, y1, x2, y2, z in _zones:
        if x1 <= pos[0] <= x2 and y1 <= pos[1] <= y2 and (z == -1 or z == pos[2]):
            r = {"bossroom": 1, "town": 2}.get(t, 99)
            if r <= rank:
                tier, rank = t, r
    return tier


def party_room(pos):
    """The boss whose room this position is in, or None."""
    w = wp()
    for boss, r in NEEDS_PARTY.items():
        c = w.get(r["point"])
        if c and pos and pos[2] == c[2] and max(abs(pos[0] - c[0]), abs(pos[1] - c[1])) <= r["radius"]:
            return boss
    return None


_f2_places = None


def f2_places():
    """Highrest's people where they stand (the spawn file, or the named point or square they keep to:
    tools/highrest_people.py CAST "place"): name -> the tile in front of them."""
    global _f2_places
    with _lock:
        if _f2_places is None:
            out, w = {}, wp()
            npc = (ROOT / "server/data-spirebound/world/spirebound-npc.xml").read_text(encoding="utf-8")
            spawned = {}
            for cx, cy, cz, body in re.findall(r'<npc centerx="(\d+)" centery="(\d+)" centerz="(\d+)"[^>]*>(.*?)</npc>', npc, re.S):
                for name, x, y in re.findall(r'name="([^"]+)" x="(-?\d+)" y="(-?\d+)"', body):
                    spawned[name] = (int(cx) + int(x), int(cy) + int(y), int(cz))
            for d in HP.CAST.values():
                kind, *where = d["place"]
                pos = None
                if kind == "xml":
                    pos = spawned.get(HP.NPC_RENAMES.get(where[0], where[0])) or spawned.get(d["name"])
                elif kind == "point":
                    pos = w.get(where[0])
                elif kind == "near":
                    pos = w.get(where[0]) if isinstance(where[0], str) else where[0]
                if pos:
                    out[d["name"]] = (pos[0], pos[1] + 1, pos[2])
            _f2_places = out
    return _f2_places
COUNTERS = ("died", "kills", "potions", "manaPots")
FOOD_IDS = {3577, 3578, 3582, 3585, 3586, 3587, 3588, 3589, 3590, 3591, 3592, 3593, 3595, 3600, 3601, 3606, 3607, 3725}
# never sold, so they do not make the bag "full": coins, potions, empty flasks, arrows, spears, rope, shovel, rod, torch,
# Waycrystals (amber, verdant), The First Saddle's halter and oat cakes
KEEP_IDS = {3031, 3035, 3043, 266, 236, 239, 268, 237, 238, 283, 284, 285, 3447, 3446, 3448, 3277, 3003, 3457, 3483, 2920,
            3251, 11454, 12307, 12802} | FOOD_IDS
# what to carry out of town, by class: (health potions, mana potions, food, arrows)
# Casters (Jay, 2026-12-09): "for the play test, mystics and arcanists should be using mana shields and using almost
# solely magic potions. their healings bots should be set to use magic spells to heal their health. this is how most
# casters play. its probably not that the monsters or fields are to hard. the casters are very weak without mana
# shields." So they carry mana potions and only a handful of plain health potions (the ones their class may drink); the
# client keeps Mana Ward up and heals with spells (client/modules/game_autopilot/autopilot.lua useKit).
# food: 4 hams, not 10 (NR16, 2026-12-21: a ham weighs 20 oz, and ten of them with the potions left every level 28 tester
# "carrying too much", so it walked back to town after each lap)
SUPPLY = {"Vanguard": (25, 8, 4, 0), "Ranger": (20, 15, 4, 300), "Arcanist": (4, 70, 4, 0), "Mystic": (4, 70, 4, 0)}
CASTERS = ("Arcanist", "Mystic")
CASTER_HP_FLOOR = 10          # health potions a caster buys before any mana (two emergencies; trial 1's Mystic deaths)
# (Jay, 2026-12-22: "hold as many potions as they can carry or as much as their money can buy. this is how a lot of
# players will do to build up quick xp, long hunting trips. make sure to bank extra gold and have them use it if its ever
# needed") a tester fills its bag with potions up to what it can carry (its free capacity less the room it keeps for
# loot) or what its gold and bank can buy, whichever comes first, split between health and mana as its last trips drank
# them. SUPPLY is the least it buys when it can afford it, and the split it starts from. Weights: the game's own items
# file (weights.py).
LOOT_ROOM_SHARE, LOOT_ROOM_MIN = 0.2, 60     # a fifth of its capacity (at least 60 oz) stays free for loot
GO_HOME_OZ = 40                              # under this much free capacity it goes home: "carrying too much"


# (Jay, 2026-12-22: "bot should priorities full inventories and selling until x amount of gold is reached, then purchase
# this gear or do this this quest, then grind as long as possible and as quickly to this level, if money falls below x,
# lean back towards making money") the goals, in order. Below its class's money floor for its level (gold in the purse
# and the bank together) a tester is in the money phase: it hunts the ground that paid it the most gold an hour and
# carries every trip until its bag or its weight is full. At or above the floor it spends (the purchase list, in order,
# whenever it can afford one: blessings from level 30, the barracks weapon at level 10, the next weapon tier at
# Garrick, the quest the Journal names next) and then grinds: the ground that gave it the most experience an hour, the
# longest trips its potions allow. It falls back to the money phase when its gold drops under the floor.
# (Claude's call, Jay can veto: the floors hold two full trips of potions, and from level 30 the 10,000 gold blessings
# as well; the casters' higher, since their mana costs more.) Level band starts -> gold.
MONEY_FLOOR = {
    "Vanguard": ((1, 200), (10, 1500), (20, 4000), (30, 15000)),
    "Ranger":   ((1, 200), (10, 1500), (20, 4000), (30, 15000)),
    "Arcanist": ((1, 300), (10, 2500), (20, 6000), (30, 20000)),
    "Mystic":   ((1, 300), (10, 2500), (20, 6000), (30, 20000)),
}
PURCHASES = ("blessings with !bless (level 30 and up, after every death)", "the level 10 weapon from Captain Dorrow",
             "the next weapon tier at Weaponsmith Garrick", "the quest the Journal's Next line names")


# (Jay, 2026-12-22: "they should loot whatever items are lucrative for selling") the game's autoloot takes everything, so
# a tester leaves heavy junk behind as a player does: when its free capacity falls under the room it keeps for loot, it
# drops what pays under LOOT_FLOOR gold an ounce at the shops (prices it has seen them pay). Anything no shop has paid
# for stays (it may be a quest's), and potions, food, arrows, coins and keepers are never dropped. (Claude's call, Jay
# can veto.)
LOOT_FLOOR = 2


def junk(bag, price_of, weight_of, keep, tight: bool) -> list[int]:
    """Pure: the item ids to drop: price_of(id) is the gold a shop paid for one (None: no shop has paid for it),
    weight_of(id) its ounces. Nothing is dropped while there is room."""
    out = []
    for i, _n in bag:
        if i in keep or i in out:
            continue
        w, p = weight_of(i), price_of(i)
        if not tight or not w or not p:
            continue
        if p / w < LOOT_FLOOR:
            out.append(i)
    return out


# (Jay, 2026-12-22: "they should also take on tasks (they give more xp per hour)") a tester always holds the hunting
# task of the ground it is about to grind: taken at the floor's taskmaster on the town trip before it leaves, handed
# in on the next town trip once done, and the next one taken. A ground with an open task wins when its experience an
# hour is within a tenth of the best. Task money is counted apart from kills in the report.
TASKS_LUA = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "tasks_floors.lua"
TASKMASTER = {1: "Taskmaster Rhen", 2: "Taskmaster Doral"}
TASK_CLOSE = 0.9


def task_list(text: str | None = None) -> list[dict]:
    """Pure on its argument: every hunting task (id, floor, monster, count, gold, points, minLevel) from the generated
    task table."""
    text = text if text is not None else TASKS_LUA.read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'\{ id = "(\w+)", floor = (\d+), monster = "([^"]+)", count = (\d+), gold = (\d+), '
                         r'points = (\d+)([^}]*)\}', text):
        lv = re.search(r"minLevel = (\d+)", m.group(7))
        out.append(dict(id=m.group(1), floor=int(m.group(2)), monster=m.group(3), count=int(m.group(4)),
                        gold=int(m.group(5)), points=int(m.group(6)), minLevel=int(lv.group(1)) if lv else 0))
    return out


def ground_monsters(camp: dict) -> list[tuple[str, float]]:
    """Pure: a ground's monsters with their share, the most common first (its mix, or its groups counted)."""
    if camp.get("mix"):
        out = [(n, sh) for n, _k, sh in camp["mix"]]
    else:
        counts: dict[str, int] = {}
        for grp in camp.get("groups") or []:
            for n, k in grp:
                counts[n] = counts.get(n, 0) + k
        tot = sum(counts.values()) or 1
        out = [(n, k / tot) for n, k in counts.items()]
    return sorted(out, key=lambda t: -t[1])


def task_for(camp: dict, tasks: list[dict], level: int, cooling: dict, now: float) -> dict | None:
    """Pure: the task to hold for this ground: the most common monster's task there that the level allows and that is
    not waiting out its day."""
    by = {t["monster"]: t for t in tasks}
    for name, _share in ground_monsters(camp):
        t = by.get(name)
        if t and level >= t["minLevel"] and cooling.get(t["id"], 0) <= now:
            return t
    return None


def stairs_down(at, points=None):
    """Pure on `points`: the foot of the nearest staircase that leads down from this upper floor (within 25 tiles)."""
    feet = [v for k, v in (points or wp()).items() if k.startswith("stairs_") and v[2] == at[2] + 1
            and max(abs(v[0] - at[0]), abs(v[1] - at[1])) <= 25]
    return min(feet, key=lambda p: abs(p[0] - at[0]) + abs(p[1] - at[1])) if feet else None


MANA_RESERVE = 10     # (Jay, 2026-12-26: town when "potions drop below 10 potions left")


def dry_rule(marks: dict, carried) -> dict:
    """Pure: the leave-the-hunt marks, never above half of what was carried out of town. (Climb of 26 December: both
    casters could only pay for a few health potions, so their mana potions were under the mark from the first step of
    every hunt; the client then walked home through the monsters without striking back, and 42 deaths followed.) A
    kind it carried none of sets no mark: a player without potions fights on and heals with spells."""
    if carried is None:
        return marks
    have = {"health": carried[0], "mana": carried[1]}
    # (four-hour test, 2026-12-26: a poor Arcanist carried 2 mana potions, turned home after the first and walked six
    # minutes for every minute of hunting, so it never earned its way out) a caster that could not even pay for
    # MANA_RESERVE mana potions hunts on with its wand and the mana that comes back; its health potions send it home
    if "mana" in marks and "health" not in marks and have["mana"] < MANA_RESERVE:
        return {"health": max(1, min(3, have["health"] // 2))} if have["health"] > 0 else {}
    return {k: min(v, max(1, have[k] // 2)) for k, v in marks.items() if have[k] > 0}


REST_AT = 0.7         # a tester with no potion rests before a hunt under this share of its health
REST_MOST = 240       # and never longer than this many seconds at a time
BROKE_UNDER = 3       # without a potion it hunts grounds that top out at least this many levels under its own


def broke_grounds(gs, lvl, health_potions, mana_potions):
    """Pure: the easier grounds a player without a single potion goes to, hardest first; [] when it has a potion or none
    is easier. (Four-hour test, 26 December: an Arcanist of level 15 with no potion and no gold for one went from lost
    fight to lost fight in grounds of its own level, 13 deaths, and so never earned the gold for the next potion.)"""
    if health_potions + mana_potions > 0:
        return []
    return sorted((g for g in gs if g["hi"] <= lvl - BROKE_UNDER), key=lambda g: -g["hi"])


def needs_rest(health, most, health_potions) -> bool:
    """Pure: hurt, and no health potion to mend it: it rests first, as a player would."""
    return health_potions == 0 and bool(most) and health < REST_AT * most


def caster_floor(have: int, budget: int, price: int) -> int:
    """Pure: health potions a caster buys before any mana: up to CASTER_HP_FLOOR, but never more than a third of its
    money (26 December: 180 gold all went on 4 health potions, and it hunted with no mana)."""
    return max(0, min(CASTER_HP_FLOOR - have, budget // 3 // price))


def money_floor(cls: str, level: int) -> int:
    """Pure: the class's money floor at this level (MONEY_FLOOR)."""
    floor = 0
    for start, gold in MONEY_FLOOR.get(cls, ()):
        if level >= start:
            floor = gold
    return floor


def phase_of(cls: str, level: int, gold: int) -> str:
    """Pure: 'money' below the floor, else 'grind' (spending happens on the town trips of either)."""
    return "money" if gold < money_floor(cls, level) else "grind"


def health_share(base_h: int, base_m: int, drank_h: int, drank_m: int) -> float:
    """Pure: the share of health potions among the potions to carry: what it drank on its trips so far, starting from
    SUPPLY's split (counted as one trip's worth), so a first trip follows SUPPLY and later trips its own drinking."""
    return (base_h + drank_h) / max(1, base_h + base_m + drank_h + drank_m)


QUEST_REACH = 8        # quests more than this many levels under the tester's own are not gone back for
# (lead, 2026-12-25) tester -> the ground it hunts now. On 24 December two lone testers hunted the same ground at once: they
# blocked each other in one-wide passages (5 STUCK lines) and took each other's kills, so neither's pace meant anything
HUNTING = {}


def free_grounds(gs, tag):
    """Those no other tester is hunting; all of them when every one is taken."""
    taken = {g for t, g in list(HUNTING.items()) if t != tag}
    return [g for g in gs if g["id"] not in taken] or gs


ONLY_GROUNDS = ()      # night.py run --grounds a,b: every lap on these grounds (NF2's caster death measuring)


def coin_value(st) -> int:
    """Pure: the gold, platinum and crystal coins in the bag, in gold."""
    return sum({3031: 1, 3035: 100, 3043: 10000}.get(i, 0) * n for i, n in ((st or {}).get("bagIds") or []))


def trip_earned(loot_value, coins_now, coins_after_last) -> int:
    """Pure: what a trip's hunting earned: its loot's selling value plus the coins picked up since the last trip
    (none counted when there was no last trip to measure from)."""
    return max(0, int(loot_value or 0)) + (max(0, coins_now - coins_after_last) if coins_after_last is not None else 0)


def least_room(left_oz: float, least_oz: float) -> float:
    """(lead, 2026-12-25) the room for the least potions when the loot share would not leave it: the caster run of 24
    December bought 70 mana potions, left town with 36 oz free and was "carrying too much" (under GO_HOME_OZ) after one
    hunt. So LOOT_ROOM_MIN stays free above the going-home mark, but never less than a third of the least potions.
    (lead, 2026-12-26: a Vanguard with 1,793 gold and 112 oz free bought 6 health potions, under the 10 Jay sends them
    home at) and up to three fifths of the least come before half of that loot room."""
    return max(0, min(least_oz, left_oz, max(least_oz / 3, left_oz - GO_HOME_OZ - LOOT_ROOM_MIN,
                                             min(least_oz * 0.6, left_oz - GO_HOME_OZ - LOOT_ROOM_MIN / 2))))


def fill(room_oz: float, gold: int, share_h: float, have_h: int, have_m: int, oz_h: float, oz_m: float,
         price_h: int, price_m: int, least_h: int = 0, least_m: int = 0) -> tuple[int, int]:
    """Pure: health and mana potions to buy: as many as the room and the gold allow, so that what it then carries is
    split share_h : 1 - share_h (never less than least_h / least_m while they fit); potions it already has weigh nothing
    more."""
    best = (0, 0)
    # (night run 2026-12-23) the least (a caster's 70 mana potions) may not fit the room or the purse: then every size
    # failed and it bought nothing at all, and the casters left town dry 60 times with 8,000 gold in the bank. A least
    # that cannot be met is dropped: it fills what fits, split by share
    need_h, need_m = max(0, least_h - have_h), max(0, least_m - have_m)
    if need_h * oz_h + need_m * oz_m > room_oz or need_h * price_h + need_m * price_m > gold:
        least_h = least_m = 0
    lo, hi = 0, int(max(0, room_oz) / max(0.01, min(oz_h, oz_m))) + 1
    while lo <= hi:                                     # the largest total that fits both the room and the gold
        k = (lo + hi) // 2
        total = have_h + have_m + k
        want_h = max(least_h, round(total * share_h))
        want_m = max(least_m, total - want_h)
        bh, bm = max(0, want_h - have_h), max(0, want_m - have_m)
        if bh * oz_h + bm * oz_m <= room_oz + 1e-9 and bh * price_h + bm * price_m <= gold:
            best, lo = (bh, bm), k + 1
        else:
            hi = k - 1
    # (pre-check 2026-12-26) a poor tester whose mix was out of balance could not afford to put the whole mix right, so
    # every size failed and it bought nothing: the Vanguard with 4 health and 5 mana potions and 151 gold. What is left
    # of the room and the gold goes on the kind it is shortest of, one at a time, as a player spends his last coins
    bh, bm = best
    while True:
        total = have_h + have_m + bh + bm + 1
        kind = "h" if share_h * total - (have_h + bh) >= (1 - share_h) * total - (have_m + bm) else "m"
        nh, nm = bh + (kind == "h"), bm + (kind == "m")
        if nh * oz_h + nm * oz_m > room_oz + 1e-9 or nh * price_h + nm * price_m > gold:
            return bh, bm
        bh, bm = nh, nm


def tier_level_needed(said: str) -> int | None:
    """Pure: the level Garrick names when a tier is too high to wear ("Tier 5 needs level 30 to wear"), or None."""
    m = re.search(r"Tier \d+ needs level (\d+) to wear", said)
    return int(m.group(1)) if m else None


# How the tester passes each Arrival Yard gate (scripts/spirebound/tutorial.lua SpireTutorial.STEPS). The self-test
# (night.py selftest) fails when the yard gets a gate this table does not know, so a new gate is never met at night.
PREFER = {"Vanguard": ("sword", "axe", "club", "mace"), "Ranger": ("bow", "crossbow", "spear"),
          "Arcanist": ("wand",), "Mystic": ("rod",)}       # the weapon kind each class picks when an NPC asks
YARD_GATES = {
    "kill": "beats a rat in the granary cellar",
    "loot": "gets the rat's cheese by autoloot and eats food as it likes, the cheese too (NR6b: the gate stays open)",
    "spells": "says !spells",
    "potion": "drinks the yard's health potion",
    "journal": "opens the Journal and clicks its Upgrade tab, as a player presses J and a tab",
}
JOURNAL_STEP = {"do": "journaltab", "tab": "Upgrade", "name": "yard_journal"}
YARD = dict(hole=(1285, 1340, 7), cellar_up=(1285, 1340, 8), door=(1285, 1346, 8), pen=(1294, 1348, 8))   # maps/layout_floor1.py granary stairs

_lock = threading.Lock()
_places = None


def places():
    global _places
    with _lock:
        if _places is None:
            _places = GT.places(AP.world_points())
    return _places


def wp():
    return AP.world_points()


def count(st, ids):
    ids = set(ids) if not isinstance(ids, int) else {ids}
    return sum(n for i, n in st.get("bagIds", []) if i in ids)


def coins(st):
    return sum(COINS.get(i, 0) * n for i, n in st.get("bagIds", []))


def here(st):
    return (st["x"], st["y"], st["z"])


def party_levels(gid):
    """The levels of a ground that are party caves ("party=True" in its design in maps/floor1_plan.py or floor2_plan.py,
    the hunting plan's group areas): a solo hunter does not go there (NR16)."""
    import floor1_plan as P1
    import floor2_plan as P2
    for plan in (P1, P2):
        for c in plan.CAMPS:
            if c["id"] == gid:
                d = getattr(plan, c.get("design") or "", None)
                if isinstance(d, dict) and "levels" in d:
                    return {z for z, v in d["levels"].items() if v.get("party")}
                return set()
    return set()


def grounds(floor=1):
    """The hunting guide (public): id, title, levels, type, class, for one floor (HL13: Floor 2's eight grounds, their
    caves under them, and the Mesa Wyrm's Roost for a large party)."""
    if floor == 2:
        out = [dict(id=c["id"], title=c["title"], lo=c["levels"][0], hi=c["levels"][1], type=c["type"], cls=c.get("cls"),
                    cave=c.get("den"), floor=2) for c in F2_CAMPS]
        return out + [dict(id=F2_APEX["id"], title=F2_APEX["title"], lo=F2_APEX["levels"][0], hi=F2_APEX["levels"][1],
                           type=F2_APEX["type"], cls=None, cave=None, floor=2)]
    return [dict(id=c["id"], title=c["title"], lo=c["levels"][0], hi=c["levels"][1], type=c["type"], cls=c.get("cls"))
            for c in CAMPS]


def camp_of(gid):
    """The plan's camp of a ground id (Floor 1 or Floor 2), or None."""
    for c in list(CAMPS) + list(F2_CAMPS):
        if c["id"] == gid:
            return c
    return None


def npc_named(name):
    for k, v in places().items():
        if k.lower() == f"npc {name.lower()}":
            return v
    # (NR19, 2026-12-28) Vesper stands upstairs in The Hearth but is on no guide list: every errand to her was skipped in silence
    return UPSTAIRS.get(name) or f2_places().get(name)           # HL13: Highrest's people


UPSTAIRS = {"Broker Nell": (1243, 1282, 6), "Vesper": (1243, 1284, 6), "Banker Tolliver": (1222, 1282, 6), "Trader Osric": (1222, 1284, 6)}     # (maps/hearthgate_plan.py)


def nearest_npc(prefix, frm):
    cands = [(k, v) for k, v in places().items() if k.startswith(f"NPC {prefix}") and v[2] == frm[2]]
    return min(cands, key=lambda kv: abs(kv[1][0] - frm[0]) + abs(kv[1][1] - frm[1])) if cands else (None, None)


def braces(text):
    return [b.strip().lower() for b in re.findall(r"\{([^}]+)\}", text)]


def chest_memory():
    try:
        return json.loads(CHEST_MEMORY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def chest_remember(character, gid, ready):
    with _lock:
        m = chest_memory()
        m.setdefault(character, {})[gid] = round(ready)
        CHEST_MEMORY.parent.mkdir(parents=True, exist_ok=True)
        CHEST_MEMORY.write_text(json.dumps(m, indent=1, sort_keys=True), encoding="utf-8")


def chest_spot(gid, frm):
    """(chest, the walkable tile beside it with the shortest walk from frm, that walk) for the ground's chest when it
    lies on frm's floor within CHEST_REACH tiles of walk; else None."""
    c = wp().get(f"chest_{gid}")
    if not c or c[2] != frm[2] or max(abs(c[0] - frm[0]), abs(c[1] - frm[1])) > CHEST_REACH:
        return None
    best = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            b = (c[0] + dx, c[1] + dy, c[2])
            if (dx or dy) and PP.planner().ok(b):
                path = PP.planner().path(tuple(frm), b, lim=CHEST_REACH + 5)
                if path is not None and len(path) - 1 <= CHEST_REACH and (best is None or len(path) < len(best[2])):
                    best = (tuple(c), b, path)
    return best


HIRE_SPARE = 2000      # gold kept for the next supply trip when hiring companions (Claude's call)
_COMPANION_PRICE = {}


def companion_price(level):
    """The game's price of one companion for an hour at this level (scripts/spirebound/companion_data.lua)."""
    if not _COMPANION_PRICE:
        f = NC.ROOT / "server" / "data-spirebound" / "scripts" / "spirebound" / "companion_data.lua"
        for m in re.finditer(r"\[(\d+)\] = \{ price = (\d+)", f.read_text(encoding="utf-8")):
            _COMPANION_PRICE[int(m.group(1))] = int(m.group(2))
    keys = sorted(_COMPANION_PRICE)
    return _COMPANION_PRICE[min(keys, key=lambda k: abs(k - level))] if keys else 1000


OVEN, MEAT, SEARED = (1222, 1302, 7), 3577, 22187   # the Lantern & Lark's kitchen oven (read from the built map: maps/hearthgate.py's R(46, 66) lands one row north), raw meat, Seared Meat
STEP_DOWN = 6          # (lead, 2026-12-23) a ground stepped down to tops out at most this many levels under its own


class Tester:
    """One self-playing tester: the head for one class, driving one client."""

    def __init__(self, tag, character, account, out: Path, watchdog: "WD.Watchdog"):
        self.tag, self.cls = tag, CLASSES[tag]
        self.client = NC.Client(tag, character, account)
        self.client.keep = out / f"client_{tag}.txt"   # every client's log, in order (NR16)
        self.out, self.wd = out, watchdog
        self.ground_stats = {}         # ground id -> {secs, xp, gold, deaths, laps}
        self.task = None               # the hunting task it holds (task_errand); none at the start
        try:                           # lines an earlier run left in the client's log are not this run's (heard_log)
            self._heard_at = NC.path(tag, 2).stat().st_size
        except OSError:
            self._heard_at = 0
        self.upgrade_line = ""
        self.milestones = {}           # name -> seconds of play when reached
        self.t0 = None
        self.played = 0.0
        self.last_upgrade_check = 0
        self.errands = []
        self.talked = set()
        self.reported = {}             # quest "Next" line -> seconds of play of the last visit
        self.below_due = {}            # FB22: Floor 2 quests whose giver stands in Hearthgate: giver -> words to say
        self.stop_flag = threading.Event()
        self.failures = 0
        # the client's counters start again from 0 when it restarts: the head keeps the night's totals (triage
        # 2026-12-07: the report said 4 Ranger deaths, the database 265)
        self.base, self.last_raw = {}, {}
        self.avoid = {}                # ground id -> seconds of play until which it is not chosen
        self.death_times = {}          # ground id -> [seconds of play of each death there]
        self.last_town_why = None
        # NR9 (design 14.3): no wasted hours
        self.progress_mark = None      # (level, Next line, milestones) at the last progress
        self.progress_at = 0.0         # seconds of play at the last progress
        self.stalls = 0
        self.current_ground = None
        self.ran_low = 0               # seconds of play when it first needed potions (a town trip for them was due)
        self.bought_potions = 0        # health and mana potions bought this run (the pre-check asks for some)
        self.chests_opened = 0         # ground chests opened this run

    # ------------------------------------------------------------------ plumbing
    @property
    def st(self):
        return self.client.state or {}

    def spells_total(self):
        """The night's spell counts (casts, mana, damage, times weighed) across client restarts."""
        out = {w: dict(u) for w, u in getattr(self, "spell_base", {}).items()}
        for w, u in (self.st.get("spells") or {}).items():
            b = out.setdefault(w, dict(u, used=0, mana=0, damage=0, considered=0))
            for k in ("used", "mana", "damage", "considered"):
                b[k] = (b.get(k) or 0) + (u.get(k) or 0)
        return out

    def total(self, k):
        """The night's total of a client counter (deaths, kills, potions...), across client restarts."""
        return self.base.get(k, 0) + (self.st.get(k) or 0)

    def note(self, s):
        line = f"{time.strftime('%H:%M:%S')} [{self.tag}] {s}"
        print(line, flush=True)
        with open(self.out / f"{self.tag}_head.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def play(self, steps, label, limit=900):
        if self.stop_flag.is_set():
            raise StopRun()
        # (lead, 2026-12-23: "the run stops on time") past the run's end nothing new is played: last night's run went
        # on 11 minutes, finishing laps and town trips after 05:55 and into the raid session's window
        if time.time() > getattr(self, "end", 1e18):
            raise StopRun()
        before = dict(self.st)
        t = time.time()
        # the wait grows with the batch: each step's own time limit plus the fighting a walk may add (NR16: seven walking
        # steps in a wolf stream outran a flat 15 minutes)
        limit = max(limit, sum((s.get('timeout') or s.get('seconds') or 10) + 100 for s in steps) + 60)
        # (full run 2026-12-24: --stop-at 06:55 ended at 07:05, a lap begun before the end played out) a batch never
        # waits past the run's end
        limit = min(limit, max(30, getattr(self, "end", 1e18) - time.time()))
        try:
            st = self.client.play(steps, limit)
        except NC.ClientStuck:
            if time.time() >= getattr(self, "end", 1e18):
                raise StopRun()                      # the run's end came mid-batch: not a stuck client
            raise
        self.played += time.time() - t
        for k in COUNTERS:
            raw = st.get(k) or 0
            if raw < self.last_raw.get(k, 0):            # a new client: what the old one counted stays counted
                self.base[k] = self.base.get(k, 0) + self.last_raw[k]
            self.last_raw[k] = raw
        # (full run 2026-12-24: the report showed the Mystic casting Frost Strike 23 times in 5.5 hours; its log had 622)
        # spell counts reset with each new client too: what the old one counted stays counted
        sp = st.get("spells") or {}
        last = getattr(self, "last_spells", {})
        if any((u.get("used") or 0) < (last.get(w, {}).get("used") or 0) for w, u in sp.items()) or (last and not sp):
            base = getattr(self, "spell_base", {})
            for w, u in last.items():
                b = base.setdefault(w, dict(u, used=0, mana=0, damage=0, considered=0))
                for k in ("used", "mana", "damage", "considered"):
                    b[k] = (b.get(k) or 0) + (u.get(k) or 0)
            self.spell_base = base
        if sp:
            self.last_spells = {w: dict(u) for w, u in sp.items()}
        self.wd.after_batch(self, label, before, st)
        self.check_milestones(st)
        return st

    def walk(self, goal, fight=True, label="walk"):
        st = self.st
        if not st:
            return st
        steps = PP.walk_steps(here(st), tuple(goal), fight=fight)
        inside = next((b for b in [party_room(tuple(goal))] + [party_room(tuple(s["to"])) for s in steps if s.get("to")] if b), None)
        if inside:                                   # HL13: a lone tester never walks in on a boss that needs a party
            self.wd.trouble(self, "party_only", f"{label}: the way to {tuple(goal)} goes into the {inside}'s room "
                            f"({NEEDS_PARTY[inside]['why']}): not walking it alone")
            return st
        return self.play(steps, label)

    def to_npc(self, pos, label, name=None, again=False):
        """Walk until the NPC is within talking range (2 tiles), as a player stops at a shop counter: the map gets it
        close, then it walks to where it sees the NPC standing."""
        st = self.st
        name = name or label.replace("to ", "", 1)
        steps = PP.walk_steps(here(st), tuple(PP.beside(pos)), fight=True)
        for s_ in steps:
            s_["near"], s_["npc"] = list(pos), name
        st = self.play(steps, label)
        if st and pos[2] == 7 and st.get("z", 7) < 7 and not on_floor2(st) and not again:
            self.surface()                           # a staircase on the way took it upstairs: down, and on to the shop
            return self.to_npc(pos, label, name, again=True)
        return st

    def say(self, text, wait=2):
        return self.play([{"do": "say", "text": text}, {"do": "wait", "seconds": wait}], f"say {text}")

    def messages(self, st=None):
        return (st or self.st).get("messages", [])

    def check_milestones(self, st):
        # AR4: the client compares every piece it carries by its look (attack, "+N% damage", whom it is for) and wears
        # the better one; a weapon changed in the hand is the Armoury's ladder at work, and worth a line in the report
        for n in st.get("notes") or []:
            m = re.match(r"equip: put on (.+?) \(left (\d+) over (-?\d+)\)", n)
            if m and m.group(1) != self.__dict__.get("last_weapon"):
                self.last_weapon = m.group(1)
                self.milestones.setdefault(f"weapon {m.group(1)}", round(self.played))
                self.note(f"LADDER changed weapon to {m.group(1)} (damage {m.group(2)} over {m.group(3)})")
        lvl = st.get("level", 0)
        for m in (10, 15, 20, 25, 30):
            if lvl >= m and f"level {m}" not in self.milestones:
                self.milestones[f"level {m}"] = round(self.played)
                self.note(f"MILESTONE level {m} after {self.played / 3600:.2f} hours played")

    # ------------------------------------------------------------------ talking to NPCs (the {keyword} way)
    def converse(self, npc_name, goals, first=None, turns=6):
        """Walk to an NPC, say hi, then answer with the {keyword} from its lines that best fits our goals."""
        pos = npc_named(npc_name)
        if not pos:
            self.wd.trouble(self, "npc_missing", f"no {npc_name} on the town map")
            return []
        self.to_npc(pos, f"to {npc_name}")
        st = self.play([{"do": "greet", "npc": npc_name, "text": "hi", "within": 2, "timeout": 12},
                        {"do": "wait", "seconds": 2}], f"hi {npc_name}")
        self.heard_all = list(self.messages(st))     # every line of the conversation, the game's status lines too
        heard = [m for m in self.messages(st) if m.startswith(npc_name)]
        if not heard:
            # NR8 (2026-12-21): a player who is not answered walks right up to the NPC and says hi again. On the night
            # server Registrar Maelis let the first "hi"s of a new character go unanswered for 15 to 30 seconds after it
            # reached him (from any side; later the same tiles worked), and the tester, which said hi once, stopped
            # there for the night.
            where = here(self.st)
            steps = PP.walk_steps(where, tuple(PP.beside(pos)), fight=True)
            for s_ in steps:
                s_["near"], s_["npc"], s_["within"] = list(pos), npc_name, 1
            self.play(steps, f"closer to {npc_name}")
            for n_ in range(3):                      # and again a few seconds later, as a player does
                # (f2_stable proof, 2026-12-23: Ropemaker Iwan let four plain "hi"s from beside his counter go by while
                # his chatter came through) by name from the second try: the game's greeting rule (npc_pick.lua) lets a
                # player pick an NPC by saying its name
                greet = "hi" if n_ == 0 else f"hi {npc_name.split()[-1].lower()}"
                # (2026-12-23) said once the NPC is within 2 tiles (a pacing shopkeeper a step too far hears nothing)
                st = self.play([{"do": "wait", "seconds": 6 if n_ else 1},
                                {"do": "greet", "npc": npc_name, "text": greet, "within": 2, "timeout": 20},
                                {"do": "wait", "seconds": 2}], f"hi {npc_name} again")
                self.heard_all = list(self.messages(st))
                heard = [m for m in self.messages(st) if m.startswith(npc_name)]
                if heard:
                    break
            if heard:
                self.note(f"{npc_name} answered only from closer: not from {where}, yes from {here(st)}"
                          + ("" if greet == "hi" else f" (and only when named: '{greet}')"))
        if not heard:
            self.wd.trouble(self, "npc_silent", f"{npc_name} did not answer 'hi', even from next to it")
            return []
        said = list(heard)
        queue = list(first or [])
        for _ in range(turns):
            words = queue.pop(0) if queue else None
            if not words:
                offered = braces(" ".join(heard))
                words = next((g for g in goals if g in offered), None)
                if not words and re.search(r"which (kind|one)|\bor\b.*\?", " ".join(heard[-1:]).lower()):
                    # a question with choices ("Which kind: {bow} or {crossbow} or {spear}?"): what this class prefers,
                    # else the first one offered, as a player answers
                    pref = [w for w in PREFER.get(self.cls, ()) if w in offered]
                    choices = [o for o in braces(heard[-1]) if o not in ("quest", "report", "trade", "bye", "no", "hunt")]
                    words = (pref or choices or [None])[0]
                if not words:
                    break
            st = self.play([{"do": "npc", "text": words}, {"do": "wait", "seconds": 2}], f"{npc_name}: {words}")
            self.heard_all += self.messages(st)
            heard = [m for m in self.messages(st) if m.startswith(npc_name)]
            said += [f"> {words}"] + heard
            if not heard:
                break
        self.play([{"do": "npc", "text": "bye"}], "bye")
        self.note(f"talked to {npc_name}: " + " | ".join(s[:160] for s in said[-6:]))
        return said

    # ------------------------------------------------------------------ the Arrival Yard, the Registrar, the Proving
    def yard(self):
        st = self.st
        self.note("Arrival Yard: the rat cellar, loot, !spells, a potion, the Journal, the Registrar")
        if st["z"] == 7:   # the granary's stairs: walk onto them and arrive one floor down
            self.play(PP.segment_steps("down", YARD["cellar_up"], here(st)), "down the granary stairs")
        if self.st["z"] == 8:
            # a careful newcomer holds the stair room's doorway, where only a few rats can reach it at once, fights
            # what comes next to it, and steps back into the safe room to rest when hurt
            self.play([{"do": "walk", "to": list(YARD["door"]), "fight": True, "timeout": 30}], "to the cellar doorway")
            for _ in range(8):
                st = self.play([{"do": "hunt", "seconds": 20, "radius": 3, "stand": True, "home": list(YARD["cellar_up"])}], "rats")
                if count(st, 3607) > 0 or "Well done" in " ".join(self.messages(st)):
                    break
                if st["health"] < 0.6 * st["maxHealth"]:
                    self.play([{"do": "walk", "to": list(YARD["cellar_up"]), "fight": False, "timeout": 20},
                               {"do": "wait", "seconds": 30}], "rest in the stair room")
            up = PP.segment_steps("up", YARD["cellar_up"], here(self.st))
            self.play(up, "up the granary stairs")
        self.say("!spells")
        if count(self.st, 266):                      # (it may already have drunk it in the cellar fight)
            self.play([{"do": "drink", "id": 266}, {"do": "wait", "seconds": 2}], "drink the yard potion")
        self.play([dict(JOURNAL_STEP), {"do": "wait", "seconds": 1}], "open the Journal (the yard's fifth gate)")
        reg = places()["tutorial registrar"]
        self.walk(reg, label="to the Registrar")
        said = self.converse("Registrar Maelis", [self.cls.lower(), "yes", "normal"], first=[self.cls.lower(), "yes", "normal", "yes"])
        st = self.st
        if st.get("vocation", 0) == 0:
            self.wd.trouble(self, "refused", "the Registrar did not give a class: " + " | ".join(said[-3:]))

    def proving(self):
        self.note("the Proving: rats, then Bramblejaw in a pit")
        w = wp()
        self.play([{"do": "hunt", "seconds": 40, "radius": 8, "home": list(w["proving_arrival"])}], "proving rats")
        if self.elka_room():
            return self.elka()
        if self.st["z"] != 9:
            return                                   # the Proving is already won: on to Hearthgate
        self.walk(w["proving_entry"], label="onto the glowing stone")
        for _ in range(8):
            if self.st["z"] != 9 or self.elka_room():
                break
            st = self.play([{"do": "hunt", "seconds": 40, "radius": 9}], "Bramblejaw")
            if st["z"] != 9 or self.elka_room():
                break
            if any("yes" in braces(m) for m in self.messages(st)):
                self.play([{"do": "npc", "text": "yes"}], "yes")
        if self.elka_room():
            self.elka()

    def elka_room(self):
        """Is it in Doorwarden Elka's room, where Bramblejaw's victors arrive (2026-12-28)?"""
        a, b, st = wp()["welcome_nw"], wp()["welcome_se"], self.st
        return st["z"] == a[2] and a[0] <= st["x"] <= b[0] and a[1] <= st["y"] <= b[1]

    def elka(self):
        """Elka speaks first; it takes her town tour, asks every last question she names, and walks into the blue portal."""
        self.note("Doorwarden Elka: the town tour and the last questions")
        st = self.play([{"do": "wait", "seconds": 5}], "Elka speaks first")
        first = " ".join(m for m in self.messages(st) if m.startswith("Doorwarden Elka"))
        if "tour" not in " ".join(self.heard_log()[-25:]).lower():
            self.wd.trouble(self, "refused", "Doorwarden Elka said nothing to a newcomer: " + first[-200:])
            self.play([{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}], "hi")
        st = self.play([{"do": "npc", "text": "tour"}, {"do": "wait", "seconds": 2}, {"do": "npc", "text": "yes"},
                        {"do": "wait", "seconds": 2}, {"do": "npc", "text": "questions"}, {"do": "wait", "seconds": 2}], "take the tour")
        asked = [w for m in self.messages(st) if "Ask away" in m for w in braces(m)]
        for w in dict.fromkeys(asked):
            st = self.play([{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}], f"ask Elka about {w}")
            if not any(m.startswith("Doorwarden Elka") and "Ask away" not in m for m in self.messages(st)):
                self.wd.trouble(self, "refused", f"Doorwarden Elka has no answer to '{w}'")
        for _ in range(3):
            if not self.elka_room():
                return
            self.walk(wp()["welcome_exit"], label="up the blue portal")
            self.play([{"do": "wait", "seconds": 3}], "up")

    # ------------------------------------------------------------------ town errands
    def read_upgrade(self):
        st = self.play([{"do": "say", "text": "!upgrade"}, {"do": "wait", "seconds": 2}, {"do": "closeui"}], "!upgrade")
        self.upgrade_window = list(self.messages(st))
        lines = [m for m in self.messages(st) if m.startswith(("Next", "Reach level", "Floor 1 is done"))]
        self.last_upgrade_check = time.time()
        if lines:
            if lines[-1] != self.upgrade_line:
                self.note(f"Next upgrade: {lines[-1]}")
            self.upgrade_line = lines[-1]
        else:
            self.wd.trouble(self, "no_next_step", "!upgrade gave no 'Next' line")
        return self.upgrade_line

    def want(self):
        """What it carried out of town last time (wants() sets it; SUPPLY before the first trip)."""
        return getattr(self, "_want", None) or SUPPLY[self.cls]

    def phase(self):
        """The goal it follows now (phase_of): its purse and its bank against its class's floor for its level."""
        st = self.st or {}
        p = phase_of(self.cls, st.get("level", 1), coins(st) + (getattr(self, "funds", 0) or 0))
        if p != getattr(self, "_phase", None):
            self._phase = p
            self.note(f"phase: {p} (gold {coins(st) + (getattr(self, 'funds', 0) or 0):,}, floor "
                      f"{money_floor(self.cls, st.get('level', 1)):,} at level {st.get('level', 1)})")
        return p

    def learn_prices(self, st):
        """What the shops paid, from the client's own lines ("sold 3 rat tail for 12 gold"), by item name."""
        prices = self.__dict__.setdefault("prices", {})
        for m in self.messages(st):
            mm = re.match(r"sold (\d+) (.+?) for (\d+) gold", m or "")
            if mm and int(mm.group(1)) > 0:
                prices[mm.group(2).lower()] = int(mm.group(3)) // int(mm.group(1))

    def drop_junk(self):
        import weights as WT
        st = self.st
        cap_total = st.get("capTotal") or WT.capacity(self.cls, st.get("level", 1))
        tight = st.get("cap", 999) < max(LOOT_ROOM_MIN, LOOT_ROOM_SHARE * cap_total)
        prices = self.__dict__.get("prices", {})

        def price(i):
            return prices.get((WT.name(i) or "").lower())
        ids = junk(st.get("bagIds", []), price, lambda i: WT.weight(i), KEEP_IDS | set(HP_POTIONS) | set(MANA_POTIONS)
                   | set(ARROWS), tight)
        if ids:
            self.note(f"leaving junk behind: {', '.join(WT.name(i) or str(i) for i in ids)}")
            self.play([{"do": "drop", "ids": ids}], "drop junk")

    def supplies_note(self, st):
        """(The lead, 2026-12-22) one line per town trip for the report's carrying table: level, capacity, what the
        bag and the worn gear weigh, the potions carried and the room left."""
        import weights as WT
        cap_total = st.get("capTotal") or WT.capacity(self.cls, st.get("level", 1))
        bag = sum((WT.weight(i, 0) or 0) * max(1, n) for i, n in st.get("bagIds", []))
        free = st.get("cap", 0)
        self.note("supplies " + json.dumps(dict(level=st.get("level"), cap_total=round(cap_total, 1),
                  cap_from="client" if st.get("capTotal") else "vocations", free=round(free, 1), bag=round(bag, 1),
                  worn=round(max(0, cap_total - free - bag), 1), health=count(st, HP_POTIONS), mana=count(st, MANA_POTIONS),
                  phase=self.phase())))

    def rest_up(self):
        """Hurt and without a health potion: it holds its spot and heals with spells as its mana comes back (the hunt step
        standing still does both, and strikes whatever comes next to it) until it is mended or REST_MOST is up."""
        t = self.played
        st = self.st
        if not needs_rest(st.get("health", 0), st.get("maxHealth", 0), count(st, HP_POTIONS)):
            return
        before, dead = st["health"], self.total("died")
        while needs_rest(st.get("health", 0), st.get("maxHealth", 0), count(st, HP_POTIONS)) \
                and self.played - t < REST_MOST and self.total("died") == dead:
            was = self.played
            st = self.play([{"do": "hunt", "seconds": 30, "radius": 2, "stand": True, "home": list(here(st))}], "rest")
            if self.played <= was:                   # the clock must move, or this would never end
                break
        self.note(f"rested {self.played - t:.0f} s with no health potion: health {before} to {st.get('health')} "
                  f"of {st.get('maxHealth')}")

    def leave_below(self):
        """The client's rule for leaving a hunt dry (dry_rule), from what the tester really carried out of town."""
        return dry_rule(self.leave_marks(), getattr(self, "trip_left", None))

    def leave_marks(self):
        """The hunt step's 'leaveBelow' (client autopilot.lua handlers.hunt): a hunt is left, as a player leaves, when
        its potions are gone; a few are kept for the walk back. Fighters go by health potions, casters by mana."""
        hp, mp = self.want()[0], self.want()[1]
        if self.cls in CASTERS:
            # (r13b-floor's Old Quarry hunts, 2026-12-23: the walk out from the far end cost up to 10 mana potions, and a
            # caster turning at 7 of 70 ran dry and died on the way; turning at 20 brought six of six out alive)
            return {"mana": max(10, round(mp * 0.29))}
        # (Jay, 2026-12-26: town only "if supplies get dangerously low. potions drop below 10 potions left or something
        # along those lines. the bot can stop the hunt instead of dying, travel home and sell, resupply")
        out = {"health": 10}
        # (r13b-floor's Bullrun Canyon party hunts, 2026-12-24: a level 56 Vanguard's 40 strong mana potions lasted six
        # or seven minutes, then the party died three hunts of three; turning at 15 brought them back but two reached
        # the gate on 0, turning at 20 of 40 is safe) a Vanguard that carries a real mana stock goes home by mana too
        if self.cls == "Vanguard" and mp >= 16:
            out["mana"] = round(mp * 0.5)
        return out

    def needs_town(self):
        st = self.st
        hp, mp = count(st, HP_POTIONS), count(st, MANA_POTIONS)
        want = self.want()
        # (Jay, 2026-12-26: "they should be doing tasks. they can leave the hunting ground upon task completion. the only
        # other time they should be in town is if supplies get dangerously low") the finished task sends it home; a full
        # bag, weight or a weapon tier waits for that while a task is open
        task = getattr(self, "task", None)
        if task and self.task_done():
            return "the hunting task is done"
        marks, low = self.leave_below(), None
        if self.cls in CASTERS:
            if "mana" in marks and mp < marks["mana"]:
                low = "low on mana potions"
            elif "health" in marks and hp < marks["health"]:
                low = "low on health potions"
        elif "health" in marks and hp < marks["health"]:
            low = "low on health potions"
        if low:
            self.ran_low = self.ran_low or self.played
            return low
        if task and not (want[3] and count(st, ARROWS) < 40):
            return None
        if st.get("cap", 999) < GO_HOME_OZ:
            return "carrying too much"
        # only stacks it would sell count: potions, food, arrows, coins and tools stay whatever happens (triage
        # 2026-12-07: the Vanguard's bag of keepers sent it to town every 3 minutes all night)
        if sum(1 for i, _ in st.get("bagIds", []) if i not in KEEP_IDS) >= 14:
            return "backpack nearly full"
        # (proof 2026-12-23: 35 minutes of "You cannot put more objects in this container" with fewer than 14 stacks to
        # sell) the game's own word that the bag is full sends it too
        if any("cannot put more objects in this container" in m for m in self.heard_log()[-30:]) \
                and self.played - self.__dict__.get("full_trip", -1e9) > 300:
            self.full_trip = self.played
            return "backpack full"
        # a poor caster goes back once what it carries pays for MANA_RESERVE mana potions, not for one or two
        poor = self.cls in CASTERS and coin_value(st) + st.get("lootValue", 0) < MANA_RESERVE * PRICE["mana potion"]
        if (mp if self.cls in CASTERS else hp) == 0 and not poor:   # it carried none out: a trip when it can pay for some (town_due)
            self.ran_low = self.ran_low or self.played
            return "low on mana potions" if self.cls in CASTERS else "low on health potions"
        if want[3] and count(st, ARROWS) < 40:
            return "low on arrows"
        # (Jay, 2026-12-22: "full inventories and selling") no trip for loot alone: the bag and its weight decide; a goal
        # sends it too: the next weapon tier, once it is affordable and it may wear it
        ready = self.tier_ready()
        if ready and self.phase() == "grind" and st.get("level", 1) >= self.__dict__.get("tier_level", {}).get(ready, 0) \
                and self.__dict__.get("tries", {}).get(f"tier{ready}", 0) < 3:
            return f"the next weapon tier ({ready}) is ready"
        return None

    def wants(self, money, price=None):
        """What it still needs from town, within the money it has, shared out as a player would: food first (without it
        nobody heals between fights), a few health potions, arrows (at most two fifths of the money), then the rest on
        potions. (Pre-check 2026-12-07: wanting 300 arrows at an assumed 3 gold each spent all 660 gold on arrows and
        left none for potions.)"""
        st, want = self.st, self.want()
        each = price or PRICE
        need = {"ham": want[2] - sum(n for i, n in st.get("bagIds", []) if i in FOOD_IDS),
                "health potion": want[0] - count(st, HP_POTIONS), "mana potion": want[1] - count(st, MANA_POTIONS),
                "arrow": want[3] - count(st, ARROWS)}
        budget = max(0, money - min(100, money // 5))   # a poor player still buys food and a few potions
        plan = {}

        def take(name, k, cap=None):
            nonlocal budget
            room = budget if cap is None else min(budget, cap)
            k = min(k, need[name] - plan.get(name, 0), room // each[name])
            if k > 0:
                plan[name] = plan.get(name, 0) + k
                budget -= k * each[name]

        take("ham", need["ham"], cap=max(3 * each["ham"], budget * 15 // 100))
        take("arrow", need["arrow"], cap=budget * 40 // 100)
        import weights as WT
        oz = lambda i, d: WT.weight(i, d) or d
        cap_total = st.get("capTotal") or WT.capacity(self.cls, st.get("level", 1))
        room = (st.get("cap", 0) - max(LOOT_ROOM_MIN, LOOT_ROOM_SHARE * cap_total)
                - plan.get("ham", 0) * oz(3582, 20.0) - plan.get("arrow", 0) * oz(3447, 0.7))
        base = SUPPLY[self.cls]
        # (night run 2026-12-23) the Ranger's arrows and loot left less than the loot share free, so it bought no potions
        # at all: the room kept for loot never comes before the least potions it needs
        least_oz = max(0, base[0] - count(st, HP_POTIONS)) * oz(266, 2.7) + max(0, base[1] - count(st, MANA_POTIONS)) * oz(268, 2.7)
        if room < least_oz:
            left = st.get("cap", 0) - plan.get("ham", 0) * oz(3582, 20.0) - plan.get("arrow", 0) * oz(3447, 0.7)
            room = least_room(left, least_oz)
        drank = getattr(self, "drank", (0, 0))
        # (lead, from trial 1, 2026-12-24: both Mystic deaths came on 0 or 1 health potions) a caster buys a floor of
        # health potions first, enough for two emergencies, then mana, then the rest of the split
        floor_h = 0
        if self.cls in CASTERS:
            floor_h = max(0, min(caster_floor(count(st, HP_POTIONS), budget, each["health potion"]),
                                 int(max(0, room) // oz(266, 2.7))))
            budget -= floor_h * each["health potion"]
            room -= floor_h * oz(266, 2.7)
        bh, bm = fill(room, budget, health_share(base[0], base[1], drank[0], drank[1]), count(st, HP_POTIONS) + floor_h,
                      count(st, MANA_POTIONS), oz(266, 2.7), oz(268, 2.7), each["health potion"], each["mana potion"],
                      least_h=base[0], least_m=base[1])
        bh += floor_h
        cap = getattr(self, "potion_cap", None)          # (raid session, 2026-12-23) a boss trip carries a player's load
        if cap:
            bh = max(0, min(bh, cap[0] - count(st, HP_POTIONS)))
            bm = max(0, min(bm, cap[1] - count(st, MANA_POTIONS)))
        for n, k in (("health potion", bh), ("mana potion", bm)):
            if k > 0:
                plan[n] = k
                budget -= k * each[n]
        self._want = (count(st, HP_POTIONS) + bh, count(st, MANA_POTIONS) + bm, base[2], base[3])
        return [[n, k] for n, k in plan.items() if k > 0]

    def town_due(self):
        """A town trip now? Not again within 20 minutes for supplies it could not afford last time."""
        why = self.needs_town()
        recent = self.played - getattr(self, "last_town", -1e9) < 1200
        # a full bag or too much weight sends it at once, unless the last trip was for the same thing and did not fix it
        # (2026-12-22) "recent" holds back only a trip for supplies the last one could not afford: the Ranger, out of
        # potions 11 minutes after a trip that had bought them, was kept hunting dry and died
        short = getattr(self, "last_trip_short", True)
        if why and "task is done" in why and self.played - getattr(self, "last_town", -1e9) < 300:
            return None                              # it was just in town and could not hand it in: not round and round
        if why and (not recent or "task is done" in why or (("carrying" in why or "full" in why) and why != self.last_town_why)
                    or ("low on" in why and not short)):
            self.last_town_why = why
            return why
        return None

    def cook_meal(self):
        """(lead, 2026-12-23, roadmap FB4 c) a player with raw meat cooks it at the Lantern & Lark's oven before selling
        anything, then eats the dish for its boost (Seared Meat: Cooking 0, the spiced meal for 30 minutes of play). The
        first time it finds the recipe through Try new; after that it picks the dish and presses Cook."""
        st = self.st
        if not st or floor_of(st) != 1 or count(st, (MEAT,)) == 0 or self.played - getattr(self, "meal_at", -1e9) < 1800:
            return
        # (trial 1, 2026-12-23: on a town trip to Millcross all four walked for the Hearthgate inn's oven, 110 tiles east,
        # and stood 9 minutes each at a walk's timeout) only on a Hearthgate trip, by a planned walk
        me = here(st)
        if me[2] != OVEN[2] or max(abs(me[0] - OVEN[0]), abs(me[1] - OVEN[1])) > 40:
            return
        to = (OVEN[0] + 1, OVEN[1] + 1, OVEN[2])
        steps = PP.walk_steps(me, to)
        steps[-1].update({"near": list(OVEN), "within": 1})
        self.play(steps, "to the inn's oven")
        steps = [{"do": "use", "at": list(OVEN)}, {"do": "wait", "seconds": 1}]
        if getattr(self, "cook_known", False):
            steps += [{"do": "modal", "choice": "seared meat", "button": "Cook", "timeout": 6}]
        else:
            steps += [{"do": "modal", "button": "Try new", "timeout": 6},
                      {"do": "modal", "choice": "meat", "button": "Add", "timeout": 6},
                      {"do": "modal", "button": "Cook these", "timeout": 6}]
        steps += [{"do": "modal", "button": "Close", "timeout": 6}, {"do": "wait", "seconds": 1}]
        had = count(st, (SEARED,))
        st = self.play(steps, "cook at the oven")
        said = " | ".join(m for m in self.messages(st) if "seared" in m.lower() or "cook" in m.lower() or "recipe" in m.lower())
        if count(st, (SEARED,)) > had:
            self.cook_known = True
            st = self.play([{"do": "useitem", "id": SEARED}, {"do": "wait", "seconds": 1}], "eat the seared meat")
            self.meal_at = self.played
            self.meals = getattr(self, "meals", 0) + 1
            self.note(f"cooked and ate Seared Meat at the inn's oven ({said[-120:]})")
        else:
            self.meal_at = self.played                   # not tried again for half an hour
            self.wd.trouble(self, "cooking", f"no dish from the inn's oven: {said[-200:] or 'nothing said'}")

    def town(self, why):
        before = count(self.st, HP_POTIONS) + count(self.st, MANA_POTIONS)
        try:
            try:
                self.cook_meal()
            except StopRun:
                raise
            except Exception as e:                       # cooking must never end the run
                self.wd.trouble(self, "errand", f"cooking failed: {e!r}")
            self._town(why)
            self.town_errands()
            try:
                self.snowball()
            except StopRun:
                raise
            except Exception as e:                       # a ten-minute event must never end the run
                self.wd.trouble(self, "errand", f"snowball fight failed: {e!r}")
        finally:
            self.bought_potions += max(0, count(self.st, HP_POTIONS) + count(self.st, MANA_POTIONS) - before)

    SNOW_START = "Snowball Fight in the towns for 10 minutes!"

    def snowball(self):
        """J9 (scripts/spirebound/mini_events.lua): in town while a Snowball Fight is on (its call heard in the last ten
        minutes), the tester joins with !snowball and throws a few times, one every 2 to 3 seconds; testers in the same
        town throw at each other. Noted as SNOWBALL lines."""
        heard = self.heard_log()
        at = max((i for i, m in enumerate(heard) if m.startswith(self.SNOW_START)), default=None)
        if at is None or getattr(self, "snow_seen", None) == at:
            return
        if time.time() - getattr(self, "snow_heard_t", 0) > 600 and getattr(self, "snow_heard_i", None) != at:
            self.snow_heard_i, self.snow_heard_t = at, time.time()
        if time.time() - self.snow_heard_t > 600:
            return
        self.snow_seen = at
        steps = [{"do": "say", "text": "!snowball"}, {"do": "wait", "seconds": 2}]
        for _ in range(5):
            steps += [{"do": "say", "text": "!snowball"}, {"do": "wait", "seconds": 2.5}]
        st = self.play(steps, "snowball fight")
        said = [m for m in self.messages(st) if "snowball" in m.lower() or m.startswith("Hit ")]
        joined = any(m.startswith("You joined the Snowball Fight!") for m in self.heard_log()[-40:])
        hits = sum(m.startswith("Hit ") for m in self.heard_log()[-40:])
        self.note(f"SNOWBALL joined {joined}; hits {hits}; {' | '.join(said[-3:])}")
        if not joined and not said:                  # (an ended fight answers; only silence is a fault)
            self.wd.trouble(self, "refused", "the Snowball Fight did not take the tester: " + " | ".join(said[-3:]))

    def town_errands(self):
        """(Jay, 2026-12-22) on every town trip: the quests, tiers and unlocks its level now allows (unlocks.py), then
        the hunting task for the ground it picks next."""
        try:
            if not getattr(self, "errands_wait", False):   # (the pre-check measures hunting: far quests come after it)
                self.unlock_errands()
        except Exception as e:                         # an errand must never end the run: a trouble for the report
            self.wd.trouble(self, "errand", f"unlock errands failed: {e!r}")
        self.next_ground = self.pick_ground()
        try:
            self.task_errand(self.next_ground)
        except Exception as e:
            self.wd.trouble(self, "errand", f"task errand failed: {e!r}")

    def unlock_errands(self):
        """(Jay, 2026-12-22) the quests its level allows (unlocks.py "played" rows of its class and floor): a finished one
        is reported, then each giver with work at its level is asked once per level, at most three people a trip. A
        skipped row is noted once when its level is reached, with its reason, for the report."""
        import unlocks as UL
        st, lvl, floor = self.st, self.st.get("level", 1), floor_of(self.st)
        hunted = self.__dict__.get("_hunted") or UL.hunted_monsters()
        self._hunted = hunted
        held = self.__dict__.setdefault("quests_held", {})       # quest name -> its row
        asked = self.__dict__.setdefault("quests_asked", set())  # (giver, level)
        noted = self.__dict__.setdefault("unlocks_noted", set())
        rows = [r for r in UL.rows(self.cls, hunted) if r["level"] <= lvl]
        for r in rows:
            if r["how"].startswith("skipped") and r["name"] not in noted:
                noted.add(r["name"])
                self.note(f"unlock skipped: {r['name']} (level {r['level']}, {r['who']}): {r['how'][9:]}")
        heard = " | ".join(self.heard_log()[-400:])
        visits = 0
        for name, r in list(held.items()):                      # (1) report what is done
            if f"{name}: done!" in heard and visits < 3:
                visits += 1
                said = self.npc_talk(r["who"], ["report"], f"report {name}")
                if said and "nothing to report" not in said.lower() and "not done yet" not in said.lower():
                    self.note(f"quest reported: {name} to {r['who']}")
                    del held[name]
        givers = []
        # (lead, 2026-12-23: "quest givers and the taskmaster are visited only when there is something to hand in or
        # take at this level, not every trip") a giver is visited only for a quest of theirs it has not been offered yet;
        # every level-up used to send it round all of them again (12 to 16 minutes a trip with no experience)
        offered = self.__dict__.setdefault("quests_offered", set())
        for r in rows:                                           # (2) ask for the work its level allows
            q = r.get("quest")
            # (Floor 2's jobs and errands go through its quest log: f2_errand)
            if not q or r["how"] != "played" or q["floor"] != floor or floor != 1 or r["name"] in held:
                continue
            if r["name"] in offered or r["who"] in givers or r["who"] == "Guide Pell":
                continue
            # (trial 2, 2026-12-24: the level 20 Ranger spent its first 15 minutes walking to Miller Agna across the map
            # for a low quest and was told "I have no work for you right now"; the pre-check failed) a player does not
            # go back for work more than QUEST_REACH levels under its own
            if lvl - r["level"] > QUEST_REACH:
                continue
            givers.append(r["who"])
        for who in givers[:max(0, 3 - visits)]:
            asked.add((who, lvl))
            offered.update(r["name"] for r in rows if r["who"] == who)
            word = "quest"
            said = self.npc_talk(who, [word, "yes"], f"quest from {who}")
            if "It's in your quest log" in said:
                for r in rows:
                    q = r.get("quest")
                    # the giver names the quest it gives ("... Sluice-Keeper's Seal. Say {yes}"): that name first
                    if q and r["who"] == who and r["name"] not in held and (r["name"].lower() in said.lower() or (
                            q["target"] and q["target"].lower()[:-1] in said.lower())):
                        held[r["name"]] = r
                        self.note(f"quest taken: {r['name']} from {who} ({r['what']})")
                        break
                else:
                    self.note(f"quest taken from {who}, but which one is not clear: {said[-120:]}")

    def npc_talk(self, who, words, label):
        """Walk to someone, say hi and the words in turn; what they said back."""
        pos = npc_named(who)
        if not pos:
            return ""
        self.to_npc(pos, f"to {who}", who)
        talk = [{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}]
        for w in list(words) + ["bye"]:
            talk += [{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}]
        st = self.play(talk, label)
        said = " ".join(m for m in self.messages(st) if m.startswith(who))
        if not said:          # (proof 2026-12-23: Miller Agna, greeted fine at the start, said nothing at the report) once more
            self.to_npc(pos, f"to {who}, again", who)
            talk[0] = {"do": "say", "text": f"hi {who.split()[-1].lower()}"}   # by name (npc_pick.lua), as in converse
            st = self.play([{"do": "closeui"}, {"do": "wait", "seconds": 2}] + talk, label + ", again")
            said = " ".join(m for m in self.messages(st) if m.startswith(who))
        return said

    def task_errand(self, g):
        """Hand in a finished hunting task and hold the one of ground g (task_for), at the floor's taskmaster."""
        st = self.st
        floor = floor_of(st)
        master = TASKMASTER.get(floor)
        camp = camp_of(g["id"]) if g else None
        if not master or not camp or not npc_named(master):
            return
        cooling = self.__dict__.setdefault("task_cooling", {})
        held = getattr(self, "task", None)
        done = held and any(f"Task complete: {held['count']} {held['monster']}s" in m for m in self.heard_since_task())
        want = task_for(camp, [t for t in task_list() if t["floor"] == floor], st.get("level", 1), cooling, self.played)
        if held and not done and want and held["monster"] == want["monster"]:
            return                                   # it already holds this ground's task
        words = []
        if done:
            words.append("report")
        elif held:
            return                                   # (lead, 2026-12-23) held and not done: no trip to the taskmaster
        if want:
            words.append(want["monster"].lower())
        if not words:
            return
        self.to_npc(npc_named(master), f"to {master}", master)
        talk = [{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}]
        for w in words + ["bye"]:
            talk += [{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}]
        st = self.play(talk + [{"do": "closeui"}], "hunting task")
        said = " ".join(m for m in self.messages(st) if m.startswith(master))
        if not said:                                 # (2026-12-23) Bounty Warden Cass, 4 tiles off, answered instead
            self.to_npc(npc_named(master), f"to {master}", master)
            st = self.play(talk + [{"do": "closeui"}], "hunting task, again")
            said = " ".join(m for m in self.messages(st) if m.startswith(master))
        if "Finish your current task first" in said and not held and want:
            # (Arbiter list, 2026-12-23: twelve refusals) a character carries an earlier run's task into this one, which
            # the tester never took: it drops that one and takes this ground's, in the same talk
            again = [{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}]
            for w in ["cancel", want["monster"].lower(), "bye"]:
                again += [{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}]
            st = self.play(again + [{"do": "closeui"}], "hunting task, an earlier run's dropped")
            said = " ".join(m for m in self.messages(st) if m.startswith(master))
            self.note(f"hunting task: an earlier run's task dropped at {master}")
        # (Q170, 2026-12-23) "Good work: daily task N of 3. <gold> gold ..., <xp> experience and ..." for the day's first
        # three, "Good work. ..." after them; the day turns at the 10:00 save
        paid = re.search(r"Good work(?:: daily task (\d+) of (\d+))?\. (\d+) gold", said)
        if paid and held:
            gold = int(paid.group(3))
            xpm = re.search(r"(\d+) experience", said[paid.start():])
            xp = int(xpm.group(1)) if xpm else 0
            daily = f"daily {paid.group(1)} of {paid.group(2)}" if paid.group(1) else "past the day's dailies"
            self.note(f"hunting task handed in: {held['count']} {held['monster']}s, {gold} gold")
            self.note(f"TASKS {daily} paid {xp} experience")
            self.task_xp = getattr(self, "task_xp", 0) + xp
            gs = self.ground_stats.setdefault(held.get("ground", ""), dict(secs=0, xp=0, gold=0, deaths=0, laps=0))
            gs["task_gold"] = gs.get("task_gold", 0) + gold
            gs["task_xp"] = gs.get("task_xp", 0) + xp
            self.task_money = getattr(self, "task_money", 0) + gold
            cooling[held["id"]] = self.played + 20 * 3600
            self.task = None
        elif "Task dropped" in said and held:   # (trial 1: after dropping an earlier run's task it holds none)
            self.note(f"hunting task dropped: {held['monster']} (for {g['title']})")
            self.task = None
        if want and f"Hunt {want['count']} {want['monster']}s" in said:
            self.task = dict(want, ground=g["id"], kills=0, taken=self.played)
            self.task_mark = len(self.heard_log())
            self.note(f"hunting task taken: {want['count']} {want['monster']}s for {g['title']}")
        elif want and "recently" in said:
            cooling[want["id"]] = self.played + 3600
            self.note(f"hunting task {want['monster']}: done recently; another ground's task until then")
        elif want and not self.task:
            cooling[want["id"]] = self.played + 3600     # not asked again for an hour of play
            self.wd.trouble(self, "refused", f"{master} gave no {want['monster']} task: {said[-160:]}")

    def heard_log(self):
        """Every game line heard this run (the client keeps the last few per state: added up here)."""
        log = self.__dict__.setdefault("_heard", [])
        # (proof 2026-12-23: a quest's "done!" came mid-lap and had left the client's last few lines by the lap's end,
        # so the tester hunted on for 35 minutes) the client's own log holds every line: read on from where it was left
        try:
            f = NC.path(self.tag, 2)
            with open(f, "rb") as fh:
                fh.seek(0, 2)
                end = fh.tell()
                at = self.__dict__.get("_heard_at", 0)
                if at > end:
                    at = 0                                  # a new client run started the file again
                fh.seek(at)
                chunk = fh.read().decode("utf-8", "replace")
                self._heard_at = end
            for line in chunk.splitlines():
                m = re.match(r"\s*[\d.]+\s+message: (.*)", line)
                if m and m.group(1) not in log[-40:]:
                    log.append(m.group(1))
        except OSError:
            pass
        for m in self.messages():
            if not log or m not in log[-40:]:
                log.append(m)
        return log

    def task_done(self):
        """The game's own word that the held hunting task is complete."""
        t = getattr(self, "task", None)
        return bool(t) and any(f"Task complete: {t['count']} {t['monster']}s" in m for m in self.heard_since_task())

    def heard_since_task(self):
        return self.heard_log()[getattr(self, "task_mark", 0):]

    def _town(self, why):
        if on_floor2(self.st):
            return self._town_f2(why)
        self.note(f"town trip: {why}")
        st = self.st
        start_gold = coins(st)
        last = getattr(self, "trip_left", None)
        if last:                                         # what the last trip drank, added up over the run
            d = getattr(self, "drank", (0, 0))
            dh, dm = max(0, last[0] - count(st, HP_POTIONS)), max(0, last[1] - count(st, MANA_POTIONS))
            self.drank = (d[0] + dh, d[1] + dm)
            # (lead, from trial 1, 2026-12-24) per trip: what was drunk since the last one and its gold value, beside
            # what the hunting earned, by ground; the report adds them up (do Floor 1's level-20 grounds lose money,
            # or do the testers over-drink?)
            value = dh * PRICE["health potion"] + dm * PRICE["mana potion"]
            # (lead, 2026-12-24, from the combat session's money page: coins were left out) loot earned = what the bag's
            # loot sells for on arrival, plus the coins carried now less those carried when the last trip ended
            earned = trip_earned(st.get("lootValue", 0), coin_value(st), getattr(self, "coins_after_trip", None))
            self.wd.earned[self.tag], self.wd.drunk[self.tag] = earned, value
            self.trips = getattr(self, "trips", [])
            self.trips.append(dict(ground=getattr(self, "trip_ground", None), level=st.get("level"), health=dh, mana=dm,
                                   value=value, earned=earned))
            self.note(f"TRIP drank {dh} health and {dm} mana potions ({value} gold) since the last trip; the hunting "
                      f"earned about {earned} gold ({getattr(self, 'trip_ground', None)})")
        self.walk(places()["temple hearthgate"], label="to town")
        self.play([{"do": "drop", "ids": [3577]}], "drop meat")
        self.change_gold()
        for seller in ("Merchant Wenna", "Armorer Hesta", "Weaponsmith Garrick", "Fletcher Tamsin"):
            pos = npc_named(seller)
            if pos:
                self.to_npc(pos, f"to {seller}")
                # neighbouring shopkeepers answer together and the last window opened wins (triage 2026-12-06):
                # so it also asks every window for the supplies it still needs, as a player buys where it sees them
                self.play([{"do": "trade", "sell": ["*"], "buy": self.wants(coins(self.st) + getattr(self, "funds", 0))},
                           {"do": "wait", "seconds": 1}], f"sell at {seller}")
        self.sell_upstairs()
        self.learn_prices(self.st)
        bank_name, bank = nearest_npc("Banker", self.st and here(self.st))
        funds = coins(self.st)
        # (2026-12-23 proof fill_up) Banker Ansel by the guild hall gave no answer to a tester beside him, so it never
        # learnt its bank gold and bought nothing (one bank answer in the whole 3-hour band run): when a banker is
        # silent it goes to the next one (Tolliver in the market, Roswyn), as a player would
        tried = []
        for name, pos in ([(bank_name, bank)] if bank else []) + [("NPC Banker Tolliver", (1222, 1282, 6)),
                                                                  ("NPC Banker Roswyn", (1252, 1250, 7))]:
            if name in tried or len(tried) >= 3:
                continue
            tried.append(name)
            self.to_npc(pos, "to the bank", name.replace("NPC ", ""))
            talk = [{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}]
            for w in ("deposit all", "yes", "balance", "bye"):
                talk += [{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}]
            st = self.play(talk, "bank")
            heard = None
            for m in self.messages(st):
                mm = re.search(r"balance is ([\d,]+) gold", m.lower())
                if mm:
                    heard = int(mm.group(1).replace(",", ""))
            if heard is not None:
                funds = heard
                break
            self.note(f"bank: {name.replace('NPC ', '')} gave no balance; trying another banker")
        self.funds = funds
        funds -= self.bless_up(funds + coins(self.st))
        plan = self.wants(funds + coins(self.st))          # the shops take coins from the bank as well
        # (2026-12-26: a Mystic with 44 gold failed the pre-check for buying no 45 gold potion) judged by its money, never
        # by what it chose to buy, so a tester that has the gold and buys none still fails
        self.too_poor = funds + coins(self.st) < PRICE["health potion"] + PRICE["ham"]
        for npc, sells in (("Innkeeper Roan", ("ham",)), ("Fletcher Tamsin", ("arrow",)),
                           ("Alchemist Ivo", ("health potion", "mana potion"))):
            buy = [[n, k] for n, k in plan if n in sells]
            flasks = "Alchemist" in npc and count(self.st, (283, 284, 285)) > 0   # NR16: 74 flasks weighed 111 oz
            if not buy and not flasks:
                continue
            pos = npc_named(npc)
            if pos:
                self.to_npc(pos, f"to {npc}")
                self.play([{"do": "trade", "buy": buy, "sell": ["empty potion flask"] if "Alchemist" in npc else []},
                           {"do": "wait", "seconds": 1}], f"buy at {npc}")
        end = self.st
        self.trip_left = (count(end, HP_POTIONS), count(end, MANA_POTIONS))
        self.supplies_note(end)
        self.last_trip_short = self.needs_town() is not None and "low on" in (self.needs_town() or "")
        self.wd.town_trip(self, start_gold, funds, end)
        self.coins_after_trip = coin_value(end)

    def bless_up(self, money):
        """From level 30 a death costs experience and items unless the player carries blessings; the game says so on
        reaching 30 ("Say !bless to buy blessings that soften it"), and a player who hunts there buys them, again after
        every death. (Jay, 2026-12-22: "when a bot is dying, its not having item protection on. so its losing its bag
        and everything its wearing"; 2026-12-28: "you shouldnt have to talk to someone for a blessing, we need to use
        the command !bless".) Returns the gold spent."""
        st = self.st
        if not st or (st.get("level") or 0) < 30 or getattr(self, "blessed_at", None) == self.total("died"):
            return 0
        self.blessed_at = self.total("died")   # (not again until the next death: no gold is no gold)
        st = self.play([{"do": "say", "text": "!bless"}, {"do": "wait", "seconds": 2}], "!bless")
        said = " ".join(self.messages(st))
        got = re.search(r"You are blessed, for ([\d,]+) gold", said)
        if got or "already carry every blessing" in said:
            spent = int(got.group(1).replace(",", "")) if got else 0
            self.note(f"blessings: {'bought for ' + format(spent, ',') + ' gold' if spent else 'already carried'}")
            return spent
        self.wd.trouble(self, "refused", "!bless gave no blessings: " + said[-200:])
        return 0

    def change_gold(self):
        """A hundred gold coins or more become platinum with a right-click, as a player tidies the bag (Jay,
        2026-12-09: a right-click on gold gave crosshairs; the client now uses coins on the spot)."""
        g0 = count(self.st, 3031)
        if g0 >= 100:
            st = self.play([{"do": "rightclick", "id": 3031}, {"do": "wait", "seconds": 1}], "change gold to platinum")
            if any("crosshairs" in m for m in self.messages(st)):
                self.wd.trouble(self, "item_refused", "a right-click on 100 gold coins gave crosshairs, not platinum")
            elif count(st, 3031) >= g0:
                self.wd.trouble(self, "item_refused", "a right-click on 100 gold coins did not change them to platinum: "
                                + " | ".join(m for m in self.messages(st) if "use" in m.lower())[:200])

    def visit_vesper(self):
        """AI3: Vesper, on the same upper floor of The Hearth as Trader Osric, sells riddles: the riddle of a secret on
        this floor the player has not found and nobody has sold, for half what selling it pays, from the bank, one a
        day. A player who goes upstairs to sell asks her once a day what she has and buys the cheapest one the bank can
        pay for; every answer must be one of her own lines (lib/spirebound/broker.lua)."""
        day = time.strftime("%Y-%m-%d")
        pos = npc_named("Vesper")
        if not self.st or not pos or getattr(self, "riddle_day", None) == day or self.st.get("z") != pos[2]:
            return
        self.riddle_day = day
        self.to_npc(pos, "to Vesper", "Vesper")
        st = self.play([{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2},
                        {"do": "npc", "text": "riddles"}, {"do": "wait", "seconds": 2}], "Vesper's riddles")
        said = " ".join(m for m in self.messages(st) if m.startswith("Vesper"))
        if "nothing for you on this floor" in said:
            self.note("riddle: nothing for sale on this floor")
            return
        m = re.search(r"the gold from your bank: (.+?)\. Say \{?buy", said)
        offers = sorted((int(p), n.strip()) for n, p in re.findall(r"([^,]+?) \((\d+) gold\)", m.group(1))) if m else []
        if not offers:
            self.wd.trouble(self, "refused", "Vesper offered no riddles and did not say why: " + said[:200])
            return
        price, name = offers[0]
        st = self.play([{"do": "npc", "text": "buy " + name.lower()}, {"do": "wait", "seconds": 2},
                        {"do": "npc", "text": "bye"}, {"do": "wait", "seconds": 1}], "buy a riddle")
        said = " ".join(m for m in self.messages(st) if m.startswith("Vesper"))
        if "Your Journal keeps it" in said:
            self.note(f"riddle: bought {name} for {price:,} gold")
        elif "One riddle a day" in said:
            self.note("riddle: one a day (already bought today)")
        elif "your bank holds less" in said:
            self.note(f"riddle: not enough gold in the bank for {name} ({price:,} gold)")
        else:
            self.wd.trouble(self, "refused", f"Vesper sold no riddle ({name}, {price} gold): " + said[:200])

    def sell_upstairs(self):
        """Trader Osric buys the creature loot (rat tails, slime, herbs...) no shop downstairs takes. He stands on The
        Hearth's upper floor (the sign there: "Trader Osric buys your loot"); up the west stairs, sell, back down.
        (NR8 proof sell_bank, 2026-12-07: without him the bag filled with loot nobody else buys.)"""
        st = self.st
        if not st or not any(i not in KEEP_IDS for i, _ in st.get("bagIds", [])):
            return
        w = wp()
        trader, stairs = w.get("hearth_trader"), w.get("stairs_hearth_up_west")
        if not trader or not stairs:
            return
        self.play(PP.segment_steps("up", stairs, here(st)), "up to The Hearth's bank floor")
        if self.st.get("z") != stairs[2] - 1:
            self.wd.trouble(self, "stuck", f"could not climb The Hearth's west stairs at {stairs} to Trader Osric")
            return
        steps = PP.walk_steps(here(self.st), tuple(trader), fight=False)
        for s_ in steps:
            s_["near"], s_["npc"] = [1222, 1284, 6], "Trader Osric"
        self.play(steps, "to Trader Osric")
        self.play([{"do": "trade", "sell": ["*"]}, {"do": "wait", "seconds": 1}], "sell at Trader Osric")
        self.visit_vesper()
        self.play(PP.segment_steps("down", stairs, here(self.st)), "down from The Hearth's bank floor")

    def tier_ready(self):
        """What the Upgrade window (!upgrade) shows a player: the weapon's tier and the shards carried. A tier is ready
        when the shards for it are in the bag, whatever the Next line puts first (NR8 proof tier: a quest step came
        first and the tier was never taken; NF6 is the game side)."""
        text = chr(10).join(getattr(self, "upgrade_window", []))
        m, s = re.search(r"tier (\d)/(\d)", text), re.search(r"SHARDS\s+rough (\d+), cut (\d+), flawless (\d+)", text)
        if not m or not s or "WEAPON  none" in text or "WEAPON  lost" in text:
            return None
        tier, top = int(m.group(1)), int(m.group(2))
        if tier >= top:
            return None
        grade = TIER_GRADE[tier + 1]
        have = {"rough": int(s.group(1)), "cut": int(s.group(2)), "flawless": int(s.group(3))}[grade]
        gold = TIER_GOLD[tier + 1]
        funds = getattr(self, "funds", None)    # not to the bank yet: Garrick takes it from the bank too, so let him say
        if have >= SHARDS_PER_TIER and (funds is None or coins(self.st) + funds >= gold):
            return tier + 1
        return None

    def upgrade_errand(self):
        """Do what the "Next upgrade" line says, when it can be done now."""
        line = self.upgrade_line.lower()
        lvl = self.st.get("level", 1)
        tries = self.__dict__.setdefault("tries", {})
        if "captain dorrow" in line and "ask for a weapon" in line and lvl >= 10 and tries.get("weapon", 0) < 3:
            tries["weapon"] = tries.get("weapon", 0) + 1
            said = self.converse("Captain Dorrow", ["weapon", "yes", self.cls.lower()], first=["weapon"])
            self.read_upgrade()
            if "ask for a weapon" in self.upgrade_line.lower():
                self.wd.trouble(self, "refused", "Captain Dorrow did not give the level 10 weapon: " + " | ".join(said[-3:]))
            else:
                self.milestones.setdefault("level 10 weapon", round(self.played))
            return True
        m = re.search(r"take (\d+) (.+?) and (\d+) gold to weaponsmith garrick: tier (\d+)", line)
        m2 = re.search(r"tier (\d+) is ready at weaponsmith garrick", line)       # the Next line's wording since NF6
        ready = int(m.group(4)) if m else int(m2.group(1)) if m2 else self.tier_ready()
        wait = self.__dict__.setdefault("tier_level", {})
        if ready and tries.get(f"tier{ready}", 0) < 3 and lvl >= wait.get(ready, 0):
            tries[f"tier{ready}"] = tries.get(f"tier{ready}", 0) + 1
            said = self.converse("Weaponsmith Garrick", ["tier", "upgrade", "yes", "temper"], first=["upgrade"])
            # (level 28 band run, 2026-12-22) "Tier 5 needs level 30 to wear, and you are level 29": asked three times a
            # trip all run. Once he names a level, it waits for that level, and the tries start again there
            need = tier_level_needed(" ".join(said))
            if need and need > lvl:
                wait[ready], tries[f"tier{ready}"] = need, 0
                self.note(f"Weaponsmith Garrick: tier {ready} needs level {need}; asking again then")
                return True
            self.read_upgrade()
            text = chr(10).join(getattr(self, "upgrade_window", []))
            if re.search(rf"tier {ready}/\d", text):
                self.milestones.setdefault(f"tier {ready}", round(self.played))
            else:
                self.wd.trouble(self, "refused", f"Weaponsmith Garrick did not make tier {ready}: " + " | ".join(said[-3:]))
            return True
        for npc in QUEST_GIVERS:
            key = f"quest {npc} {line[:40]}"
            # once per "Next" line, but a "then report to" line is tried again every 20 minutes of play: the first
            # visit is often before the hunt is done (triage 2026-12-07: the Arcanist reported once, too early, and
            # then hunted Wolf Copse for the quest until level 19)
            last = self.reported.get(key)
            if npc.lower() in line and (last is None or ("report to" in line and self.played - last > 1200))                     and ("see " + npc.lower() in line or "report to " + npc.lower() in line):
                self.reported[key] = self.played
                self.converse(npc, ["quest", "mission", "task", "report", "yes", "iron", "temper", "climb"],
                              first=["report", "quest"] if "report to " + npc.lower() in line else ["quest"])   # NR16
                self.read_upgrade()
                return True
        return False

    def pick_ground(self):
        """A player's choice: the guide's grounds for its level (own class grounds and open ones), corrected by what
        it measured there itself; every fitting ground gets tried at least once."""
        lvl = self.st.get("level", 1)
        if ONLY_GROUNDS:                             # (NF2 measuring, 2026-12-24) a run held to named grounds: the one
            held = [g for g in grounds(floor_of(self.st)) if g["id"] in ONLY_GROUNDS]   # with the least time on it next
            if held:
                held = free_grounds(held, self.tag)
                return min(held, key=lambda g: self.ground_stats.get(g["id"], {}).get("secs", 0))
        guide = grounds(floor_of(self.st))           # HL13: the guide of the floor it stands on
        solo = [g for g in guide if g["cls"] in (None, self.cls) and g["type"] in ("training", "class", "mixed")]
        easy = [g for g in broke_grounds(solo, lvl, count(self.st, HP_POTIONS), count(self.st, MANA_POTIONS))
                if self.avoid.get(g["id"], 0) <= self.played]
        if easy:
            return free_grounds(easy, self.tag)[0]
        fits = [g for g in solo if g["lo"] <= lvl <= g["hi"] + 2]
        if not fits:
            if floor_of(self.st) == 1:
                fits = [g for g in guide if g["lo"] <= lvl] or guide[:1]
            else:                                    # (Floor 2: past every band it stays on the hardest ground open to
                fits = [g for g in solo if g["lo"] <= lvl] or solo[:1]   # its class: never another class's or a party's
        # a ground that keeps killing it or holding it up is left alone for a while, as a player goes elsewhere
        # (triage 2026-12-07: the Ranger went back to Sproutling Glade 268 times and died 265 times)
        ok = [g for g in fits if self.avoid.get(g["id"], 0) <= self.played]
        if not ok:
            # (lead, 2026-12-23: "after two deaths in a ground with potions bought, step down one ground, never far below
            # level") one ground down, its top level at most STEP_DOWN under its own; the Mystic went to Sproutling Glade
            # (levels 5-10) at level 23 and still died there. Past that it goes back to the ground it left longest ago
            easier = [g for g in solo if lvl - STEP_DOWN <= g["hi"] < lvl and self.avoid.get(g["id"], 0) <= self.played]
            near = fits + [g for g in solo if lvl - STEP_DOWN <= g["hi"] < lvl]
            ok = [max(easier, key=lambda g: (g["hi"], g["lo"]))] if easier else \
                [min(near, key=lambda g: self.avoid.get(g["id"], 0))]
        fits = free_grounds(ok, self.tag)
        held = getattr(self, "task", None)           # (Jay, 2026-12-26) it stays with its task's ground until it is done
        for g in fits:
            if held and held.get("ground") == g["id"]:
                return g
        line = (self.upgrade_line + " " + getattr(self, "quest_text", "")).lower()   # (HL13: Floor 2's quest log)
        for g in fits:                                       # a quest that names a ground goes first
            if g["title"].lower() in line:
                return g
        wanted = {r["quest"]["target"] for r in getattr(self, "quests_held", {}).values() if r.get("quest")}
        for g in fits:                                       # (Jay, 2026-12-22) then a ground with a held quest's monster
            camp = camp_of(g["id"])
            if camp and wanted & {n for n, _ in ground_monsters(camp)}:
                return g
        untried = [g for g in fits if g["id"] not in self.ground_stats]
        if untried:
            return max(untried, key=lambda g: g["lo"])
        money = self.phase() == "money"

        def value(g):                                    # money phase: gold an hour (coins and loot); grind: experience
            s = self.ground_stats[g["id"]]
            per = ((s["gold"] + s.get("loot", 0) + s.get("task_gold", 0)) if money else s["xp"] + s.get("task_xp", 0)) \
                * 3600 / max(60, s["secs"])
            return per * (0.5 if s["deaths"] >= 2 else 1)
        best = max(fits, key=value)
        held = getattr(self, "task", None)
        for g in fits:                                   # (Jay, 2026-12-22) a ground with the task it holds, when close
            camp = camp_of(g["id"])
            if held and camp and held["monster"] in [n for n, _ in ground_monsters(camp)] \
                    and value(g) >= TASK_CLOSE * value(best):
                return g
        return best


    def hire_companions(self, g):
        """AI4: before a ground with a party cave, a lone tester with gold to spare hires a shieldbearer and a mender at the
        Company Board (!company, its Hire button, the kind), as a player alone would. True while they are with it."""
        if time.time() < getattr(self, "hired_until", 0):
            return True
        st = self.st
        if not st:
            return False
        # (lead, 2026-12-23, from the AI6 check: no night run ever hired, because 3,000 gold had to be in the bag right
        # after the town trip had spent it on supplies) the game takes the fee from the bank too (SC.hire: money + bank),
        # so the bank counts; the bar is the real price of the two at its level, with a supply trip's worth left over
        lvl = st.get("level") or 0
        money = coins(st) + getattr(self, "funds", 0)
        need = 2 * companion_price(lvl) + HIRE_SPARE
        why = None
        if lvl < g["lo"]:
            why = f"level {lvl} is under the ground's {g['lo']}"
        elif money < need:
            why = f"{money:,} gold carried and banked, under the {need:,} two companions and a supply trip need at level {lvl}"
        if why:
            if self.played - getattr(self, "hire_skip_noted", -1e9) > 1800:
                self.hire_skip_noted = self.played
                self.wd.trouble(self, "companions", f"no companions hired before {g['title']}'s party cave: {why}")
            return False
        steps = []
        for kind in ("Shieldbearer", "Mender"):
            steps += [{"do": "say", "text": "!company"}, {"do": "modal", "button": "Hire", "timeout": 6},
                      {"do": "modal", "choice": kind, "button": "Hire", "timeout": 6}, {"do": "wait", "seconds": 1}]
        st = self.play(steps, "hire companions")
        said = " | ".join(m for m in self.messages(st) if "hire" in m.lower() or "compan" in m.lower())
        if "already have 2 companions between them" in said:
            # (trial 1, 2026-12-23) the testers share accounts and the game allows two companions an account: the first
            # to hire takes them; the others stop asking (a set-up limit, not the game's fault)
            self.hired_until = time.time() + 1e9
            self.note(f"COMPANIONS: this account's two companions are with another tester; not hiring")
            return
        if re.search(r"hired for an hour", said):
            self.hired_until = time.time() + 3300
            self.note(f"COMPANIONS hired a shieldbearer and a mender before {g['title']}: {said}")
            return True
        self.wd.trouble(self, "companions", f"hiring companions before {g['title']} gave no hire: {said or 'nothing said'}")
        self.hired_until = time.time() + 1800   # not tried again for half an hour
        return False

    def chest_stop(self, g):
        """Open the ground's chest if this lap step ended near it and it is not known to be filling (once, then the
        20-hour wait, read from the game's own answer and kept between runs). True when it walked to the chest."""
        st = self.st
        if not st or st.get("z") is None:
            return False
        who = self.client.character
        if chest_memory().get(who, {}).get(g["id"], 0) > time.time():
            return False
        if (st.get("level") or 0) < g["lo"]:  # the chest opens only at the ground's levels: a player doesn't try below them
            return False
        spot = chest_spot(g["id"], here(st))
        if not spot:
            return False
        c, b, _path = spot
        self.note(f"CHEST passing {g['title']}'s chest at {c}: opening it")
        st = self.play(PP.walk_steps(here(self.st), b) + [{"do": "use", "at": list(c), "click": True}, {"do": "wait", "seconds": 2}],
                       f"{g['title']} chest")
        said = " | ".join(m for m in self.messages(st) if "chest" in m.lower())
        if CHEST_OPENED.search(said):
            chest_remember(who, g["id"], time.time() + CHEST_WAIT)
            self.chests_opened += 1
            self.note(f"CHEST opened {g['title']}'s chest: {said}")
        elif CHEST_LOCKED.search(said):  # should not happen (checked above): a trouble, and left for 8 hours
            chest_remember(who, g["id"], time.time() + 8 * 3600)
            self.wd.trouble(self, "chest", f"{g['title']}'s chest refused a level {st.get('level')} tester: {said}")
        elif CHEST_EMPTY.search(said):
            hours = int(CHEST_EMPTY.search(said).group(1))
            chest_remember(who, g["id"], time.time() + hours * 3600)
            self.note(f"CHEST {g['title']}'s chest is still filling ({hours} hours): leaving it until then")
        else:
            # no answer (not reached, or the game refused): not tried again this run, and a trouble for the report
            chest_remember(who, g["id"], time.time() + 8 * 3600)
            self.wd.trouble(self, "chest", f"{g['title']}'s chest at {c} gave no answer from {here(self.st)}: "
                            f"{said or 'nothing said'}")
        return True

    def vines(self, goal, steps, label):
        """(trial 1 and the Floor 1 map session, 2026-12-24: the Mystic stood STUCK three times in Thornsnap Hollow) the
        ground's vine walls (ground_features.lua vineWalls: some of the 8 grow across the trails at a time; not on the
        built map, so the planner walks into them). Stopped short of the goal beside a wall: a tester with a sword or
        an axe (the Vanguard) uses the vines, which cuts them, and walks on; any other class uses them twice, which tears them
        with bare hands (2026-12-28: a Ranger was shut in between two walls). Noted (coverage: Thornsnap Hollow's vines)."""
        st = self.st
        me = here(st)
        if not st or max(abs(me[0] - goal[0]), abs(me[1] - goal[1])) <= 3 or me[2] != goal[2]:
            return
        path = PP.planner().path(tuple(me), tuple(goal), lim=400, allow_end=True) or []
        tiles = {tuple(v): k.rsplit("_", 1)[0] for k, v in PP.wp().items() if k.startswith("feat_vine_")}
        for n, p in enumerate(path[:16]):          # every place a wall can stand on the way, the nearest first
            if n and tuple(p) in tiles:
                wall = [v for v, w in tiles.items() if w == tiles[tuple(p)]] if self.cls == "Vanguard" else [p, p]
                st = self.play([{"do": "walk", "to": list(path[n - 1]), "timeout": 15}]
                               + [x for v in wall for x in ({"do": "use", "at": list(v)}, {"do": "wait", "seconds": 1})], "cut the vines")
                if any("hack through the vines" in m or "tear through the vines with" in m for m in self.messages(st)):
                    self.note(f"VINES: cut True at {tuple(p)} ({label})")
                    self.play(PP.walk_steps(here(self.st), tuple(goal)) + [s for s in steps if s.get("do") == "hunt"],
                              label + ", past the vines")
                    return True
                self.note(f"VINES: cut False at {tuple(p)} ({label})")

    def hunt_lap(self, g):
        st = self.st
        b_xp, b_gold, b_dead, t = st.get("experience", 0), coins(st), self.total("died"), self.played
        b_loot = st.get("lootValue", 0)
        gate = wp().get(f"gate_{g['id']}") or wp()[f"camp_{g['id']}"]
        self.current_ground = g["id"]
        self.note(f"hunting {g['title']} (levels {g['lo']}-{g['hi']}) at level {st.get('level')}")
        # AI4: alone with hired companions, a tester also hunts the ground's party cave (alone without them: never)
        skip = party_levels(g["id"])
        if skip and self.hire_companions(g):
            skip = set()                             # (proof 2026-12-23: None broke the lap plan the first time one hired)
        for kind, p in PP.lap_plan(g["id"], skip_z=skip):
            st = self.st
            steps = PP.segment_steps(kind, p, here(st))
            for s in steps:
                if s.get("do") == "hunt":
                    s["seconds"], s["home"] = 90, list(gate)
                    s["leaveBelow"] = self.leave_below()
                    s["speed"] = self.phase() == "grind"   # (rule e) mana potions for speed on a grind trip only
            lost0 = self.st.get("fightsLost", 0)
            self.play(steps, f"{g['title']} {kind}")
            self.vines(p, steps, f"{g['title']} {kind}")
            self.heard_log()
            # (run of 24 December: with a full bag the Vanguard picked up 9,151 of the 28,765 gold that dropped) a full
            # stack of gold becomes one platinum coin between fights, which makes room for the next hundred
            if count(self.st, 3031) >= 100 and self.st.get("died", 0) == st.get("died", 0):
                self.change_gold()
            if getattr(self, "task", None):
                for m in self.messages():
                    mm = re.match(rf"{re.escape(self.task['monster'])} task: (\d+) of \d+, \d+ left", m)
                    if mm:
                        self.task["kills"] = max(self.task["kills"], int(mm.group(1)))
            if kind == "hunt":
                self.chest_stop(g)
                self.drop_junk()
            if self.st.get("fightsLost", 0) > lost0:         # (Jay, 2026-12-22) a lost fight: off this ground for 20 min
                self.avoid[g["id"]] = self.played + 1200
                self.note(f"lost a fight in {g['title']}: leaving it for 20 minutes of play")
                break
            why = self.town_due() or ("a death" if self.total("died") > b_dead else None) \
                or ("the run's end" if time.time() > getattr(self, "end", 1e18) else None)
            if why:
                self.note(f"lap of {g['title']} ended after {kind}: {why}")   # NR16: why a lap stopped
                break
            if self.played - t > 1500:                       # 25 minutes on one lap: something holds it up
                self.avoid[g["id"]] = self.played + 1800
                self.note(f"giving up on {g['title']} for 30 minutes of play: the lap took over 25 minutes")
                break
        st = self.st
        s = self.ground_stats.setdefault(g["id"], dict(secs=0, xp=0, gold=0, deaths=0, laps=0, title=g["title"]))
        s["secs"] += self.played - t
        s["xp"] += st.get("experience", 0) - b_xp
        s["gold"] += coins(st) - b_gold
        s["loot"] = s.get("loot", 0) + max(0, st.get("lootValue", 0) - b_loot)
        died = self.total("died") - b_dead
        s["deaths"] += died
        s["laps"] += 1
        lv = st.get("level")
        if lv:
            s["lv_lo"], s["lv_hi"] = min(s.get("lv_lo", lv), lv), max(s.get("lv_hi", lv), lv)
        if died > 0:
            times = [x for x in self.death_times.get(g["id"], []) if self.played - x < 3600] + [self.played] * died
            self.death_times[g["id"]] = times
            if len(times) > 3:                           # design 14.3: more than three in an hour ends it for the run
                self.avoid[g["id"]] = 1e12
                self.note(f"done with {g['title']} for the rest of the run: {len(times)} deaths there within an hour")
                self.wd.trouble(self, "deadly", f"{len(times)} deaths in {g['title']} within an hour: left for the rest of the run")
            elif len(times) >= 2:
                self.avoid[g["id"]] = self.played + 2700
                self.note(f"leaving {g['title']} for 45 minutes of play: {len(times)} deaths there within an hour")
        self.wd.hunt_done(self, g, s, self.played - t, st.get("experience", 0) - b_xp)

    def surface(self):
        st = self.st
        if on_floor2(st) and st["z"] == 6:          # HL13: up on a Floor 2 mesa or ridge: down the nearest ramp
            ramps = [v for k, v in wp().items() if k.startswith("ramp_f2_") and v[2] == 7]
            if ramps:
                r = min(ramps, key=lambda p: abs(p[0] - st["x"]) + abs(p[1] - st["y"]))
                self.note(f"on a Floor 2 height at {here(st)}: down the ramp at {r}")
                return self.play(PP.segment_steps("down", r, here(st)), "down a ramp")
        if not on_floor2(st) and st["z"] < 7:       # (climb of 26 December: 1,612 tries to go UP from The Hearth's
            down = stairs_down(here(st))             # upper floor, five tester hours) upstairs is not a cave: back down
            if down:
                self.note(f"upstairs at {here(st)}: down the stairs at {down}")
                return self.play(PP.segment_steps("down", down, here(st)), "back downstairs")
        ups = [v for k, v in wp().items() if k.startswith("stairs_") and v[2] == st["z"]]
        if not ups:
            self.wd.trouble(self, "stuck", f"underground at {here(st)} and no known way up")
            raise StopRun()
        up = min(ups, key=lambda p: abs(p[0] - st["x"]) + abs(p[1] - st["y"]))
        self.note(f"in a cave at {here(st)}: up the stairs at {up}")
        self.play(PP.segment_steps("up", up, here(st)), "up to the surface")

    # ------------------------------------------------------------------ the loop
    def step(self):
        st = self.st
        if st.get("vocation", 0) == 0:
            self.yard_tries = getattr(self, "yard_tries", 0) + 1
            if self.yard_tries > 3:
                self.wd.trouble(self, "no_next_step", "three tries and still no class: the Arrival Yard beat this tester")
                raise StopRun()
            if st["z"] in (7, 8) and 1270 <= st["x"] <= 1333:
                return self.yard()
        if st["z"] == 9 and 1270 <= st["x"] <= 1310 and 1336 <= st["y"] <= 1360:
            return self.proving()
        if st["z"] != 7:                             # in a cave (it logged out there): back up the nearest stairs
            return self.surface()
        if on_floor2(st):                            # HL13
            self.f2_climber = True
            if "Floor 2 arrival" not in self.milestones:
                return self.arrive_f2()
        elif getattr(self, "f2_climber", False) and st.get("level", 0) >= F2_LEVEL:
            return self.back_to_floor2()             # a death on Floor 2 wakes it in Hearthgate: back up
        if time.time() - self.last_upgrade_check > 900 or not self.upgrade_line:
            self.read_upgrade()
        if self.stalled():
            return
        why = self.town_due()
        if why:
            self.last_town = self.played
            return self.town(why)
        if on_floor2(st):
            if self.f2_errand():                     # Floor 2's quest log and the stable (Floor 1's Next line errands
                return                               # send it to Floor 1's people)
        elif self.upgrade_errand():
            return
        if on_floor2(st) and self.played - getattr(self, "f2_life_at", -1e12) > FLOOR2_LIFE_EVERY:
            return self.floor2_life()
        g, self.next_ground = getattr(self, "next_ground", None) or self.pick_ground(), None
        if g and g["id"] in {x for t, x in list(HUNTING.items()) if t != self.tag}:
            g = self.pick_ground()                       # (chosen before a town trip, taken by another tester since)
        # (Jay, 2026-12-26: "they should be doing tasks") no task held and the taskmaster close by: it takes one first
        rhen = npc_named(TASKMASTER.get(floor_of(st)) or "")
        if g and rhen and not getattr(self, "task", None) and self.played - getattr(self, "task_try", -1e9) > 600 \
                and max(abs(rhen[0] - st["x"]), abs(rhen[1] - st["y"])) <= 60:
            self.task_try = self.played
            self.task_errand(g)
        self.rest_up()
        self.trip_ground = g and g.get("id")
        HUNTING[self.tag] = self.trip_ground
        try:
            self.hunt_lap(g)
        finally:
            HUNTING.pop(self.tag, None)

    # ------------------------------------------------------------------ HL13: Floor 2
    def arrive_f2(self):
        """The first moment on Floor 2: the ledge where the stair from Floor 1 comes out is a safe place (lead's call,
        2026-12-08), and its sign says the way: east along the road, through the West Gate, up the Switchback to the
        temple. It walks that and notes both."""
        st, w = self.st, wp()
        ledge = w.get(F2_LEDGE)
        if ledge and st["z"] == ledge[2] and max(abs(st["x"] - ledge[0]), abs(st["y"] - ledge[1])) <= 4:
            # the design's safe zone is the town tier (no fights: lib/spirebound/pvp.lua), what the client's banner shows;
            # an engine protection zone (pz, monsters kept off too) is noted as well (proof f2_arrival, 2026-12-09)
            tier = zone_at(here(st))
            safe = tier == "town" or bool(st.get("pz"))
            self.note(f"Floor 2: arrived on the ledge at {here(st)}: {'a safe zone' if safe else 'NOT a safe zone'} "
                      f"(zone {tier}, protection zone {bool(st.get('pz'))})")
            if not safe:
                self.wd.trouble(self, "unsafe", f"Floor 2's arrival ledge at {here(st)} is not a protection zone")
        temple = w[F2_TEMPLE]
        self.walk(temple, label="along the road to Highrest's temple")
        st = self.st
        d = max(abs(st["x"] - temple[0]), abs(st["y"] - temple[1]))
        if st["z"] == temple[2] and d <= 6:
            self.note(f"Floor 2: reached Highrest's temple after {self.played / 60:.0f} minutes of play")
        else:
            self.wd.trouble(self, "stuck", f"Floor 2: could not walk from the ledge to Highrest's temple (at {here(st)})")
        self.milestones.setdefault("Floor 2 arrival", round(self.played))

    def crystal_home(self, why):
        """Hold a Verdant Waycrystal still: Floor 2's town (lib/spirebound/crystals.lua; the menu's first choice).
        True when it arrived in Highrest."""
        if count(self.st, VERDANT) < 1:
            return False
        self.play([{"do": "wait", "seconds": 11}], "clear of the fight (the crystal's 10 s lock)")
        st = self.play([{"do": "useitem", "id": VERDANT, "gap": 2}, {"do": "modal", "choice": "town", "timeout": 6},
                        {"do": "wait", "seconds": 6}], f"Verdant Waycrystal ({why})")
        temple = wp()[F2_TEMPLE]
        ok = on_floor2(st) and st["z"] == temple[2] and max(abs(st["x"] - temple[0]), abs(st["y"] - temple[1])) <= 8
        said = [m for m in self.messages(st) if m.startswith(("dialog:", "The crystal", "You can't", "That floor"))]
        self.note(f"Waycrystal to Highrest ({why}): {'arrived' if ok else 'did not arrive'}; " + " | ".join(said[-3:]))
        if not ok:
            self.wd.trouble(self, "item_refused", f"the Verdant Waycrystal did not take it to Highrest ({why}): " + " | ".join(said[-3:]))
        return ok

    def back_to_floor2(self):
        """A Floor 2 climber who wakes in Hearthgate (a death on Floor 2 sends you to your home temple, Hearthgate) goes
        back up with the spare Verdant Waycrystal it keeps; without one it stays on Floor 1 and says so."""
        for giver, words in list(getattr(self, "below_due", {}).items()):   # FB22: The Long Reach's giver is down here
            del self.below_due[giver]
            self.note(f"in Hearthgate: {giver} first (a Floor 2 quest of hers waits in the quest log)")
            self.converse(giver, words, first=[words[0]])
        self.note(f"in Hearthgate at level {self.st.get('level')}: back up to Floor 2")
        if not self.crystal_home("back up after waking in Hearthgate"):
            self.wd.trouble(self, "stuck", "a Floor 2 climber woke in Hearthgate with no Verdant Waycrystal (only Highrest "
                            "sells them): it hunts Floor 1 instead")
            self.f2_climber = False

    def _town_f2(self, why):
        """Highrest: sell the loot (Outfitter Rhosyn buys the Highland creatures' parts), the bank (Banker Hollis), food
        at the inn, potions and arrows from Quartermaster Tavish, and a spare Verdant Waycrystal from Runewright Tesk.
        From far out with two crystals it rides one home; one is always kept for the way back up after a death."""
        self.note(f"Floor 2 town trip: {why}")
        st, temple = self.st, wp()[F2_TEMPLE]
        start_gold = coins(st)
        far = max(abs(st["x"] - temple[0]), abs(st["y"] - temple[1])) > 45
        if not (far and count(st, VERDANT) > VERDANT_KEEP and self.crystal_home(why)):
            self.walk(temple, label="to Highrest")
        self.play([{"do": "drop", "ids": [3577]}], "drop meat")
        for seller in F2_SELLERS:
            pos = npc_named(seller)
            if pos:
                self.to_npc(pos, f"to {seller}")
                self.play([{"do": "trade", "sell": ["*"]}, {"do": "wait", "seconds": 1}], f"sell at {seller}")
        funds = coins(self.st)
        bank = npc_named(F2_BANKER)
        if bank:
            self.to_npc(bank, "to the bank", F2_BANKER)
            talk = [{"do": "say", "text": "hi"}, {"do": "wait", "seconds": 2}]
            for w_ in ("deposit all", "yes", "balance", "bye"):
                talk += [{"do": "npc", "text": w_}, {"do": "wait", "seconds": 2}]
            st = self.play(talk, "bank")
            for m in self.messages(st):
                mm = re.search(r"balance is ([\d,]+) gold", m.lower())
                if mm:
                    funds = int(mm.group(1).replace(",", ""))
            self.funds = funds
        money = funds + coins(self.st)
        crystals = count(self.st, VERDANT)
        spare = max(0, 2 - crystals) if money >= 2 * VERDANT_PRICE + 2500 else max(0, VERDANT_KEEP - crystals)
        if spare and money >= spare * VERDANT_PRICE + 500:
            pos = npc_named("Runewright Tesk")
            if pos:
                self.to_npc(pos, "to Runewright Tesk")
                self.play([{"do": "trade", "buy": [["verdant waycrystal (floor 2)", spare]]}, {"do": "wait", "seconds": 1}],
                          "buy a Verdant Waycrystal")
                money -= spare * VERDANT_PRICE
        plan = self.wants(money, F2_PRICE)
        for npc, sells in F2_BUY:
            buy = [[n, k] for n, k in plan if n in sells]
            if not buy:
                continue
            pos = npc_named(npc)
            if pos:
                self.to_npc(pos, f"to {npc}")
                self.play([{"do": "trade", "buy": buy, "sell": ["empty potion flask"] if "Quartermaster" in npc else []},
                           {"do": "wait", "seconds": 1}], f"buy at {npc}")
        self.wd.town_trip(self, start_gold, funds, self.st)
        self.coins_after_trip = coin_value(self.st)

    def f2_errand(self):
        """Floor 2's quests come from the quest log (Journal, Quests tab): a quest ready to report goes to its giver,
        an available one is asked for, and the grounds named by the ones in progress go first in pick_ground. Then,
        once a run, the stable: The First Saddle (tools/nightrun/saddle.py) and Wyn's board of mounts."""
        if self.played - getattr(self, "f2_log_at", -1e12) >= 900:
            self.f2_log_at = self.played
            st = self.play([{"do": "journaltab", "tab": "Quests", "name": "f2_quests"}, {"do": "wait", "seconds": 1}],
                           "the quest log")
            quests = quest_log(self.messages(st))
            self.quest_text = " ".join(q["text"] for q in quests if q["section"] == "In progress")
            self.note("quest log: " + ("; ".join(f"{q['section']}: {q['name']}" for q in quests) or "no Floor 2 quests"))
            for section, words in (("Ready to report", ["report", "yes"]),
                                   ("Available", ["quest", "yes", "report", "mission", "task"])):
                for q in quests:
                    key = f"f2 {section} {q['name']}"
                    last = self.reported.get(key)
                    if q["section"] != section or not npc_named(q["giver"]) or (last is not None and self.played - last < 1800):
                        continue
                    if below_giver(q["giver"]):
                        # FB22: The Long Reach is a Floor 2 quest whose giver, Bounty Warden Cass, stands in Hearthgate.
                        # A tester never walks between floors for a talk: it is kept for the next time it wakes there.
                        if q["giver"] not in self.below_due:
                            self.note(f"quest log: {q['name']} waits for {q['giver']} in Hearthgate (next time down there)")
                        self.below_due[q["giver"]] = words
                        continue
                    self.reported[key] = self.played
                    self.converse(q["giver"], words, first=[words[0]])
                    return True
        if not getattr(self, "f2_stable_done", False):
            self.f2_stable_done = True
            import saddle as SD
            self.note("Floor 2: the stable: The First Saddle, then Wyn's board")
            SD.first_saddle(self, wp, npc_named)
            said = self.converse(WYN, ["board"], first=["board"])
            if not any("board" in s.lower() or "mount" in s.lower() for s in said[1:]):
                self.wd.trouble(self, "refused", f"{WYN} did not show the board of mounts: " + " | ".join(said[-2:]))
            return True
        # HL15: the board's other beasts (tools/nightrun/saddle.py wild_beasts): the yearling, the steer at dusk (again
        # half an hour of play later while it is still to do), the hart only once the game said the chime and fir were found
        left = getattr(self, "wild_left", None)
        if left is None or (left and self.played - getattr(self, "wild_at", -1e12) >= 1800):
            self.wild_at = self.played
            import saddle as SD
            self.note("Floor 2: the board's other beasts: " + ", ".join(left if left is not None else ["all three"]))
            SD.wild_beasts(self, wp)
            return True
        return False

    def floor2_life(self):
        """HL12: a herd on the open land and the herders' fire (see FLOOR2_LIFE_EVERY)."""
        self.f2_life_at = self.played
        w, st = wp(), self.st
        herds = [v for k, v in w.items() if k.startswith("f2_herd_")]
        if herds:
            h = min(herds, key=lambda p: abs(p[0] - st["x"]) + abs(p[1] - st["y"]))
            self.note(f"Floor 2: a herd grazing at {tuple(h)}: hunting it for a moment (it should bolt)")
            self.walk(h, label="to a herd")
            self.play([{"do": "hunt", "seconds": 20, "radius": 5, "home": list(h), "herd": True}], "a Floor 2 herd")
        camp = w.get("f2_herders_camp")
        if camp:
            self.note("Floor 2: to the herders' fire")
            self.walk((camp[0], camp[1] - 1, camp[2]), label="to the herders' camp")
            self.play([{"do": "use", "at": [camp[0], camp[1] - 2, camp[2]]}, {"do": "wait", "seconds": 2}], "the herders' fire")

    def stalled(self):
        """Design 14.3: no level or quest progress for 30 minutes of play: change content; after a second stall, back to
        town and resupplied, and carry on. Each stall is noted once."""
        mark = (self.st.get("level"), self.upgrade_line, tuple(sorted(self.milestones)))
        if mark != self.progress_mark:
            self.progress_mark, self.progress_at = mark, self.played
            return False
        if self.played - self.progress_at < STALL_SECONDS:
            return False
        self.stalls += 1
        self.progress_at = self.played
        where = self.current_ground
        if self.stalls == 1:
            if where:
                self.avoid[where] = self.played + 3600
            self.upgrade_line = ""                       # a quest that names a ground no longer holds it there
            self.wd.trouble(self, "stall", f"no level or quest progress for {STALL_SECONDS // 60} minutes of play at level "
                            f"{self.st.get('level')} ({where or 'no ground'}): trying other content")
            return False
        self.wd.trouble(self, "stall", f"a second stall at level {self.st.get('level')} ({where or 'no ground'}): back to "
                        f"town, resupplied, carrying on")
        self.stalls = 0
        if where:
            self.avoid[where] = self.played + 3600
        self.last_town = self.played
        self.town("a reset after a second stall")
        return True

    def run(self, seconds, until_level=None):
        self.t0 = time.time()
        end = self.end = time.time() + seconds
        while time.time() < end and not self.stop_flag.is_set():
            try:
                if not self.client.alive():
                    self.note("starting the client")
                    with START_ONE:                  # one client at a time reads the run file (night.py starts them 25 s
                        self.client.start()          # apart too; after the 06:05 save three started in the same second)
                    self.wd.started(self)
                if until_level and self.st.get("level", 0) >= until_level and "level 10 weapon" in self.milestones \
                        and any(k.startswith("tier") for k in self.milestones):
                    self.note("goal reached")
                    break
                self.step()
            except StopRun:
                break
            except (NC.ClientGone, NC.ClientStuck) as e:
                if self.stop_flag.is_set():
                    break                            # the stop button closed it
                # (climb of 26 December: the 06:05 server save cost three testers the last three hours) a client lost
                # to a server restart is not the tester's failure, up to six times
                saved = time.time() - getattr(self, "server_back", -1e9) < 1800 and getattr(self, "save_fails", 0) < 6
                self.save_fails = getattr(self, "save_fails", 0) + (1 if saved else 0)
                self.failures += 0 if saved else 1
                self.wd.trouble(self, "client", str(e))
                self.client.kill()
                if self.failures >= 3:
                    self.wd.trouble(self, "client", "three client failures: this tester stops for the night")
                    break
                time.sleep(10)
            except Exception as e:  # a bug in the head is trouble too, never a silent stop
                self.failures += 1
                self.wd.trouble(self, "head", f"{type(e).__name__}: {e}")
                if self.failures >= 3:
                    break
                time.sleep(5)
        try:
            self.client.stop()
        except Exception:
            pass


START_ONE = threading.Lock()


class StopRun(Exception):
    pass


QUEST_LINE = re.compile(r"^\s*Floor (\d+) - (.+?) \(from ([^)]+)\): (.*)$")


def below_giver(name):
    """FB22: does this quest giver stand on Floor 1 (Hearthgate's map), not in Highrest? Such a giver of a Floor 2
    quest (Bounty Warden Cass, The Long Reach) is visited when the tester is next in Hearthgate, never walked to."""
    return f2_places().get(name) is None and any(k.lower() == f"npc {name.lower()}" for k in places())


def reach_selftest(quests_text=None) -> bool:
    """FB22: The Long Reach (the Challenge's 7x7, from Bounty Warden Cass) is still a Floor 2 quest for a Vanguard
    whose giver stands in Hearthgate, and the rules still keep it for the next time down there."""
    text = quests_text if quests_text is not None else (
        ROOT / "server/data-spirebound/lib/spirebound/quests.lua").read_text(encoding="utf-8")
    bad = []
    if len(re.findall(r'id = "ch_[123]", name = "The Long Reach \(\d of 3\)"', text)) != 3:
        bad.append("The Long Reach no longer has its three steps (lib/spirebound/quests.lua)")
    m = re.search(r'q\.floor, q\.side, q\.vocation, q\.minLevel, q\.needsFloor, q\.giver = (\d+), true, (\d+), (\d+), (\d+), "([^"]+)"', text)
    if not m:
        bad.append("The Long Reach's floor, class, level and giver line changed (lib/spirebound/quests.lua)")
    else:
        floor, voc, level, _, giver = m.groups()
        if floor != "2" or voc != "4":
            bad.append(f"The Long Reach is now floor {floor}, class {voc}: the quest log rule reads Floor 2 lines for a Vanguard")
        if not below_giver(giver):
            bad.append(f"{giver} no longer stands in Hearthgate: f2_errand's hold-over (below_giver) no longer fits")
        if int(level) < F2_LEVEL - 10:
            bad.append(f"The Long Reach opens at level {level}, long before a tester climbs to Floor 2 ({F2_LEVEL})")
    src = Path(__file__).read_text(encoding="utf-8")
    if "if below_giver(q[\"giver\"]):" not in src or "getattr(self, \"below_due\", {}).items()" not in src:
        bad.append("head.py lost the hold-over for a Floor 2 quest whose giver stands in Hearthgate")
    if bad:
        print("nightrun Long Reach selftest: " + "; ".join(bad))
    return not bad


def quest_log(messages, floor=2):
    """The quest log's lines for one floor (lib/spirebound/journal.lua SpireJournal.quests: a heading, then
    "  Floor 2 - <name> (from <giver>): <step>" lines): [{section, name, giver, text}]."""
    out, section = [], None
    for m in messages:
        if not m.startswith("journal: "):
            continue
        line = m[len("journal: "):]
        mm = QUEST_LINE.match(line)
        if not mm:
            if line.strip() and not line.startswith(" "):
                section = line.strip()
            continue
        if int(mm.group(1)) == floor:
            out.append(dict(section=section, name=mm.group(2), giver=mm.group(3), text=mm.group(4)))
    return out


def floor2_selftest() -> bool:
    """HL13: the Floor 2 rules still match the game. Every boss Floor 2 spawns is in NEEDS_PARTY with a real room,
    no ground a lone tester may choose overlaps a boss room, every ground has its gate and corners, every Highrest
    person the rules use stands somewhere, the Verdant Waycrystal's id and town are the game's, and the quest log's
    line format still reads."""
    bad, w = [], wp()
    f2 = (ROOT / "server/data-spirebound/scripts/spirebound/bosses_floor2.lua").read_text(encoding="utf-8")
    for boss in re.findall(r'SpireBoss\.spawn\("([^"]+)"\)', f2):
        if boss not in NEEDS_PARTY:
            bad.append(f"Floor 2 spawns the {boss}: add it to NEEDS_PARTY (head.py) so a lone tester keeps out")
    for boss, r in NEEDS_PARTY.items():
        if r["point"] not in w:
            bad.append(f"the {boss}'s room point {r['point']} is not on the map")
    for g in grounds(2):
        if g["type"] in PARTY_TYPES:
            continue
        if f"gate_{g['id']}" not in w or f"ground_{g['id']}_nw" not in w:
            bad.append(f"{g['title']} has no gate or corners on the map")
            continue
        (x0, y0, z), (x1, y1, _) = w[f"ground_{g['id']}_nw"], w[f"ground_{g['id']}_se"]
        for boss, r in NEEDS_PARTY.items():
            c = w.get(r["point"])
            if c and c[2] == z and x0 - r["radius"] <= c[0] <= x1 + r["radius"] and y0 - r["radius"] <= c[1] <= y1 + r["radius"]:
                bad.append(f"{g['title']} (a lone tester's ground) touches the {boss}'s room")
    classes = {g["cls"] for g in grounds(2) if g["type"] == "class"}
    if classes != set(CLASSES.values()):
        bad.append(f"Floor 2's class grounds are for {sorted(c for c in classes if c)}, not one for each class")
    people = [n for n, _ in F2_BUY] + list(F2_SELLERS) + [F2_BANKER, WYN, "Runewright Tesk"]
    for n in people:
        if not f2_places().get(n):
            bad.append(f"{n} stands nowhere the town map shows")
    cd = (ROOT / "server/data-spirebound/lib/spirebound/crystals_data.lua").read_text(encoding="utf-8")
    if f'[{VERDANT}] = {{ floor = 2' not in cd or f'price = {VERDANT_PRICE}, town = "{F2_TEMPLE}"' not in cd:
        bad.append("the Verdant Waycrystal's id, price or town changed (crystals_data.lua)")
    tesk = (ROOT / "server/data-spirebound/npc/highrest_runewright.lua").read_text(encoding="utf-8")
    if f"clientId = {VERDANT}" not in tesk:
        bad.append("Runewright Tesk no longer sells the Verdant Waycrystal")
    jr = (ROOT / "server/data-spirebound/lib/spirebound/journal.lua").read_text(encoding="utf-8")
    if 'string.format("Floor %d - %s (from %s)", q.floor, q.name, q.giver)' not in jr:
        bad.append("the quest log's line format changed (journal.lua SpireJournal.quests)")
    sample = ["journal: Ready to report", "journal:   Floor 2 - Highrest: Fleece Count (from Woolfactor Petrin): Return to "
              "Woolfactor Petrin and say 'report'.", "journal: In progress",
              "journal:   Floor 2 - Highrest: Clear the Flats (from Trader Gethin): Hunt Dust Striders on Strider Flats: 3 of 30."]
    got = quest_log(sample)
    if [(q["section"], q["giver"]) for q in got] != [("Ready to report", "Woolfactor Petrin"), ("In progress", "Trader Gethin")]:
        bad.append(f"quest_log misreads the log: {got}")
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    for need in ("function handlers.modal(", "remember('journal: '", "state.pz ="):
        if need not in pilot:
            bad.append(f"the client lost {need!r} (autopilot.lua)")
    if bad:
        print("nightrun Floor 2 selftest: " + "; ".join(bad))
    return not bad


def yard_selftest(text=None, journal=None) -> bool:
    """Every gate in the yard's real list has a way through here, and the Journal step presses a tab that exists."""
    text = text if text is not None else (ROOT / "server/data-spirebound/scripts/spirebound/tutorial.lua").read_text(encoding="utf-8")
    m = re.search(r"STEPS\s*=\s*\{([^}]*)\}", text)
    gates = re.findall(r'"(\w+)"', m.group(1)) if m else []
    unknown = [g for g in gates if g not in YARD_GATES]
    journal = journal if journal is not None else (ROOT / "client/modules/game_spirebound/journal.lua").read_text(encoding="utf-8")
    tabs = re.findall(r"\{ '\w+', '([^']+)' \}", journal)
    ok = bool(gates) and not unknown and JOURNAL_STEP["tab"] in tabs
    if not ok:
        print(f"nightrun yard selftest: gates {gates}, not handled {unknown}, Journal tab {JOURNAL_STEP['tab']!r} in {tabs[:3]}...")
    # NR6(b): the testers eat the rat's cheese like any food, which is only safe while the yard writes the loot step down
    # as soon as the autolooted cheese is seen (SpireTutorial.noteCheese)
    if "loot" in gates and "noteCheese" not in text:
        print("nightrun yard selftest: the testers eat the rat's cheese, but tutorial.lua no longer writes the loot step "
              "down when the cheese is seen (SpireTutorial.noteCheese): an eaten cheese would keep the loot gate shut")
        ok = False
    return ok


# ------------------------------------------------------------------ NR11: testers keep up with the game (design 14.5)
# What the testers can answer when an NPC offers {choices}: converse() follows the {keyword} that fits its goals, and
# PREFER picks a weapon kind. A question in the game whose choices hold none of these has no answer here.
KNOWN_ANSWERS = {"yes", "no", "normal", "vanguard", "ranger", "arcanist", "mystic", "quest", "report", "mission", "task",
                 "trade", "weapon", "upgrade", "tier", "temper", "deposit", "balance", "withdraw", "hunt"} \
    | {k for kinds in PREFER.values() for k in kinds}
# questions the testers rightly never answer, each with its reason (a new entry needs one)
NOT_FOR_TESTERS = {
    "questions or ready": "Doorwarden Elka after the tour is taken: Tester.elka asks every question she names and walks into the portal",
    "cancel or field rat": "Taskmaster Rhen on the town tour with another task already held: the tour's direction starts without one (quests.py tour)",
    "supplies or shards": "Quartermaster Reyne at the Stair Camp (FU3, on the map): the testers buy from Hearthgate's shops and Garrick; the camp's supplies and shard trade are not played yet",
    "board or bounty": "bounties: not built into the night run yet (coverage: Bounty Warden Cass)",
    "board or bounty or marks or wares": "bounties and Blood Marks at Bounty Warden Cass: player against player, which the testers never play (design 18)",
    "tasks or cancel or shop": "tasks: the task errand says the monster's name and report itself (head.py task_errand)",
    "kennel or errand": "the kennel keeper (FU2, on the map): the kennel stays closed until there is a beast to keep, and its errand is not played yet",
}
QUESTION_FILES = ("server/data-spirebound/npc", "server/data-spirebound/scripts/spirebound", "server/data-spirebound/lib/spirebound")


def npc_questions(files=None):
    """(file, text, choices) for every English line in the game that asks a question with {choices}."""
    out = []
    if files is None:
        files = []
        for d in QUESTION_FILES:
            files += [f for f in sorted((ROOT / d).glob("*.lua")) if not f.name.startswith(("i18n_", "test_"))]
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace") if isinstance(f, Path) else f
        for s in re.findall(r'"((?:[^"\\\n]|\\.)*)"', text):
            if "?" not in s or " ou {" in s:              # questions only; the Portuguese and Spanish lines are copies
                continue
            choices = re.findall(r"\{([a-z' -]+)\}", s)
            if len(choices) >= 2:
                out.append((getattr(f, "name", "planted"), s, choices))
    return out


def question_selftest(files=None) -> bool:
    """Every NPC question with {choices} offers at least one the testers can answer, and every Floor 1 weapon kind
    Captain Dorrow can offer a class (gear_data.lua) has an answer in PREFER."""
    bad = []
    for name, s, choices in npc_questions(files):
        key = " or ".join(choices)
        if not set(choices) & KNOWN_ANSWERS and key not in NOT_FOR_TESTERS:
            bad.append(f"{name}: {s[:90]!r} (choices {choices})")
    if files is None:
        gd = (ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua").read_text(encoding="utf-8")
        voc = {1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard"}
        for v, fam in re.findall(r'floor = 1, vocation = (\d), family = "(\w+)", source = "main"', gd):
            if fam not in PREFER.get(voc[int(v)], ()):
                bad.append(f"gear_data.lua: Captain Dorrow can offer a {voc[int(v)]} a {fam}, PREFER has no answer for it")
    if bad:
        print("nightrun question selftest: questions the testers cannot answer (add the answer in tools/nightrun/head.py, "
              "or the question to NOT_FOR_TESTERS with its reason):\n  " + "\n  ".join(bad))
    return not bad


def dodge_selftest(bosses_text=None) -> bool:
    """The testers step out of a boss's warned attack (Floor 2 second walk, 2026-12-08). The client cannot read the
    warning smoke off a tile, so the autopilot goes by the boss's warning yell (WARN_WORDS in
    client/modules/game_autopilot/autopilot.lua): every attack in scripts/spirebound/bosses_floor2.lua that marks tiles
    (SpireBoss.markTiles) must yell words the autopilot knows."""
    text = bosses_text if bosses_text is not None else "\n".join(
        (ROOT / "server/data-spirebound/scripts/spirebound" / f).read_text(encoding="utf-8")
        for f in ("bosses_floor2.lua", "underkeep_bosses.lua"))   # FB1: the Underkeep's flood marks tiles too
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    m = re.search(r"WARN_WORDS\s*=\s*\{(.*?)\n\}", pilot, re.S)
    words = re.findall(r"\['([^']+)'\]\s*=\s*'\w+'", m.group(1)) if m else []
    silent = []
    for chunk in re.split(r"\nfunction ", text):
        if not any("SpireBoss.markTiles(" in ln.split("--", 1)[0] for ln in chunk.splitlines()):
            continue                                      # (a comment that names it is not an attack)
        said = " ".join(re.findall(r'say\(\s*(?:rows and )?"([^"]*)', chunk) + re.findall(r'or "([^"]*)"', chunk))
        if not any(w in said for w in words):
            silent.append(chunk.split("(", 1)[0].strip())
    # round 4 (2026-12-08): a later dodge keeps out of a laid stamp's squares until it lands
    ok = (bool(words) and not silent and "heardWarning(name, text)" in pilot and "dodge(player)" in pilot
          and "stampSquares" in pilot
          and "kite(player)" in pilot and "cls == 'Ranger'" in pilot    # round 7: a Ranger keeps its distance and kites
          and "['spits drain sickness at'] = 'leave'" in pilot and "d.kind == 'leave'" in pilot   # FB1: the carrier walks away
          and "name == g_game.getCharacterName() and potionRefused(text, true)" in pilot)   # 2026-12-09: a spoken refusal counts
    if not ok:
        print(f"nightrun dodge selftest: boss attacks that mark tiles without a warning the autopilot knows: {silent or '-'}"
              f" (warning words: {words})")
    return ok


def caster_selftest() -> bool:
    """Jay, 2026-12-09: casters hunt behind a mana shield, heal with spells and carry mostly mana potions. The client must
    still know the shield by the spellbook's own words (tools/gen_spellbook.py) and cast it, and the supplies must hold."""
    bad = []
    gs = (ROOT / "tools/gen_spellbook.py").read_text(encoding="utf-8")
    m = re.search(r'"manashield": "([^"]+)"', gs)
    hands = (ROOT / "client/modules/game_autopilot/hands.lua").read_text(encoding="utf-8")
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    if not m or f"d:find('^{m.group(1).lower()}')" not in hands:
        bad.append("the client no longer knows the mana shield by its spellbook text")
    if "cast(e, 'mana shield')" not in pilot or "PlayerStates.ManaShield" not in pilot:
        bad.append("the client no longer keeps the mana shield up")
    # NR2 (2026-12-21): walks are planned on the map file the night server loads, not a rebuild from the sources
    ap = (ROOT / "tools/autopilot.py").read_text(encoding="utf-8")
    if "otbm_map.read(otbm_map.MAP)" not in ap:
        bad.append("the testers no longer plan their walks on the server's own map file (tools/autopilot.py Planner, NR2)")
    # NR1 (2026-12-21): the Vanguard never cast Second Wind because its attack spells spent the mana the heal needs
    if "local reserve = math.max(" not in pilot or "kit.heal[1].mana or 0" not in pilot:
        bad.append("attack spells no longer keep the mana for the cheapest heal (autopilot.lua useKit, NR1)")
    for c in CASTERS:
        hp, mp = SUPPLY[c][0], SUPPLY[c][1]
        if hp > 5 or mp < 50:
            bad.append(f"{c} supplies are not mana first ({hp} health, {mp} mana)")
    sp = (ROOT / "server/data-spirebound/lib/spirebound/spells.lua").read_text(encoding="utf-8")
    shields = re.findall(r'voc = \{ (\w) \}, level = (\d+)[^\n]*kind = "manashield"', sp)
    if not any(v == "M" for v, _ in shields):
        bad.append("the Mystic has no mana shield spell (Jay, Q155, 2026-12-14: both casters have one)")
    if not any(v == "A" for v, _ in shields):
        bad.append("the Arcanist has no mana shield spell any more (lib/spirebound/spells.lua)")
    if bad:
        print("nightrun caster selftest: " + "; ".join(bad))
    return not bad


# AR4: what the client reads from a ladder piece's look (client/modules/game_autopilot/hands.lua H.readLook): whom it
# is for and its level, and the damage a weapon adds. The same patterns as the Lua, in Python.
LOOK_FOR = re.compile(r" for (an? [a-z ]+?|any class), level (\d+)")
LOOK_ADDS = re.compile(r"adds (\d+)% to your damage")
CLASS_WORDS = ("vanguard", "ranger", "arcanist", "mystic", "any class")


def ladder_selftest(text=None) -> bool:
    """Every ladder piece's look says whom it is for and its level, and a weapon that adds damage says how much, so the
    tester can compare, refuse another class's piece and change to a better found one. A new kind of piece whose look
    the client cannot read fails here."""
    text = text or (ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua").read_text(encoding="utf-8")
    bad, n = [], 0
    hands = (ROOT / "client/modules/game_autopilot/hands.lua").read_text(encoding="utf-8")
    ks = re.search(r"local KINDSLOT = \{(.*?)\}", hands, re.S)
    kindslots = set(re.findall(r"(\w+) = InventorySlot", ks.group(1))) if ks else set()
    for m in re.finditer(r'\[(\d+)\] = \{ kind = "(weapon|armour)", name = "([^"]+)"[^\n]*?(?:pbase = ([\d.]+))?[^\n]*?look = "([^"]*)"', text):
        iid, kind, name, pbase, look = m.groups()
        n += 1
        f = LOOK_FOR.search(look.lower())
        if not f or not any(c in f.group(1) for c in CLASS_WORDS):
            bad.append(f"{name}: the look does not say whom it is for and its level ({look[:60]})")
        pct = round(float(pbase or 0) * 100)
        if kind == "weapon" and pct > 0:
            a = LOOK_ADDS.search(look)
            if not a or int(a.group(1)) != pct:
                bad.append(f"{name}: adds {pct}% damage but its look does not say so")
        # AR5: the client puts a piece in its slot by the kind its look names first ("Body armour for ...", hands.lua
        # KINDSLOT), so our own ranger's cloak, silkweave skirt and ember-bound grimoire are worn though their names say
        # nothing of a slot
        if kind == "armour":
            low = "you see it. " + look.lower()          # as the client reads it (hands.lua slotWord, kindWord)
            k = (re.search(r"[.\n]\s*[a-z]+ ([a-z]+) for (?:an? [a-z]|any class)", low)
                 or re.search(r"[.\n]\s*([a-z]+) for (?:an? [a-z]|any class)", low))
            if not k or k.group(1) not in kindslots:
                bad.append(f"{name}: the client cannot tell which slot its look ({look[:40]}) goes in")
    # AR5: every rung on the ladder is a real item the testers can meet (none left without a picture)
    for m in re.finditer(r'\{ item = nil, name = "([^"]+)"', text):
        bad.append(f"{m.group(1)}: on the ladder with no item")
    note = "equip: put on jagged sword (left 25 over 22)"
    if not re.match(r"equip: put on (.+?) \(left (\d+) over (-?\d+)\)", note):
        bad.append("the client's equip note no longer matches the head's pattern")
    for b_ in bad[:10]:
        print("nightrun ladder selftest:", b_)
    ok = not bad and n >= 40
    print(f"nightrun ladder selftest: {n} ladder looks read, {len(bad)} problem(s)")
    return ok


def dry_selftest() -> bool:
    """The three faults of the climb of 26 December: hunts left at the first step, no mana bought, lost upstairs."""
    bad = []
    if dry_rule({"mana": 20}, (4, 0)) != {"health": 2} or dry_rule({"mana": 20}, (10, 2)) != {"health": 3} \
            or dry_rule({"mana": 20}, (0, 2)) != {} or dry_rule({"mana": 20}, (4, 12)) != {"mana": 6} \
            or dry_rule({"health": 10}, (6, 0)) != {"health": 3}:
        bad.append("a hunt entered with few potions is left at its first step again")
    if dry_rule({"mana": 20}, (10, 70)) != {"mana": 20} or dry_rule({"health": 3}, None) != {"health": 3}:
        bad.append("a full bag no longer turns home at its mark")
    if caster_floor(0, 180, 50) != 1 or caster_floor(0, 5000, 50) != CASTER_HP_FLOOR:
        bad.append("a poor caster spends all its money on health potions")
    gs = [dict(id="a", hi=10), dict(id="b", hi=16), dict(id="c", hi=12)]
    if [g["id"] for g in broke_grounds(gs, 15, 0, 0)] != ["c", "a"] or broke_grounds(gs, 15, 0, 1) \
            or broke_grounds(gs, 5, 0, 0):
        bad.append("a tester without a potion hunts grounds of its own level")
    if not needs_rest(50, 200, 0) or needs_rest(50, 200, 2) or needs_rest(190, 200, 0) or needs_rest(0, 0, 0):
        bad.append("a hurt tester without a potion goes hunting without resting")
    if stairs_down((1244, 1287, 6)) != tuple(wp()["stairs_hearth_up_east"]):
        bad.append(f"no way down from The Hearth's upper floor: {stairs_down((1244, 1287, 6))}")
    for b in bad:
        print("  dry_selftest:", b)
    return not bad


def sharing_selftest() -> bool:
    """(2026-12-25) two lone testers never pick one ground while another fits, and the least potions leave room for loot."""
    bad, a, b = [], dict(id="a"), dict(id="b")
    HUNTING.clear()
    HUNTING["arcanist"] = "a"
    if free_grounds([a, b], "mystic") != [b] or free_grounds([a, b], "arcanist") != [a, b] or free_grounds([a], "mystic") != [a]:
        bad.append("two testers would share a hunting ground")
    HUNTING.clear()
    # a poor tester buys what it can: 2 health potions at 45 for 120 gold, 2 mana potions at 50 for 125; nothing for 30
    if (fill(40, 120, 0.76, 4, 5, 2.7, 2.7, 45, 50) != (2, 0) or fill(40, 125, 0.05, 6, 4, 2.7, 2.7, 45, 50) != (0, 2)
            or fill(40, 30, 0.76, 4, 5, 2.7, 2.7, 45, 50) != (0, 0)):
        bad.append("a poor tester with an unbalanced mix buys no potions")
    if least_room(230, 200) != 130 or least_room(90, 180) != 60 or least_room(20, 200) != 20 or least_room(500, 200) != 200 or least_room(112, 89) != 42:
        bad.append("the least potions no longer leave room for loot")
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    if "if plan.fair and worth then NightHands.considered(e) end" not in pilot:
        bad.append("spells the rotation sets aside are counted as never cast again")
    if bad:
        print("nightrun sharing selftest: " + "; ".join(bad))
    return not bad


def keepup_selftest() -> bool:
    """NR11: the real game passes, and a planted new yard gate and a planted new NPC question both fail."""
    ok = (yard_selftest() and question_selftest() and dodge_selftest() and floor2_selftest() and caster_selftest()
          and ladder_selftest() and reach_selftest() and sharing_selftest()
          and dry_selftest())
    print("nightrun Long Reach selftest: planting a giver who stands in Highrest (must be caught)...")
    real_q = (ROOT / "server/data-spirebound/lib/spirebound/quests.lua").read_text(encoding="utf-8")
    if reach_selftest(real_q.replace('true, 4, 35, 2, "Bounty Warden Cass"', 'true, 4, 35, 2, "Scout Lowen"', 1)):
        print("nightrun Long Reach selftest: the planted giver was MISSED")
        ok = False
    real_gear = (ROOT / "server/data-spirebound/lib/spirebound/gear_data.lua").read_text(encoding="utf-8")
    print("nightrun ladder selftest: planting a weapon whose look hides whom it is for (must be caught)...")
    if ladder_selftest(text=real_gear.replace("Sword (one-handed) for a Vanguard, level 1.", "A fine old sabre.", 1)):
        print("nightrun ladder selftest: the planted look was MISSED")
        ok = False
    print("nightrun ladder selftest: planting a ladder rung with no item (must be caught)...")
    if ladder_selftest(text=real_gear.replace("{ item = 8029,", "{ item = nil,", 1)):
        print("nightrun ladder selftest: the planted rung was MISSED")
        ok = False
    print("nightrun Floor 2 selftest: planting a new Floor 2 boss NEEDS_PARTY does not know (must be caught)...")
    saved = NEEDS_PARTY.pop("Horn Brute")
    try:
        if floor2_selftest():
            print("nightrun Floor 2 selftest: the planted boss was MISSED")
            ok = False
    finally:
        NEEDS_PARTY["Horn Brute"] = saved
    f2 = (ROOT / "server/data-spirebound/scripts/spirebound/bosses_floor2.lua").read_text(encoding="utf-8")
    print("nightrun dodge selftest: planting a boss attack whose warning the autopilot does not know (must be caught)...")
    planted = f2 + ('\nfunction F2.plantedSlam(boss)\n\tboss:say("The boss roars!", TALKTYPE_MONSTER_YELL)\n'
                    '\tSpireBoss.markTiles(boss:getId(), {}, -1, -2)\nend\n')
    if dodge_selftest(bosses_text=planted):
        print("nightrun dodge selftest: the planted silent attack was MISSED")
        ok = False
    real = (ROOT / "server/data-spirebound/scripts/spirebound/tutorial.lua").read_text(encoding="utf-8")
    planted_gate = re.sub(r"(STEPS\s*=\s*\{)", r'\1 "ring_the_bell",', real, count=1)
    planted_q = 'say("The bridge is out. Will you {swim} or {climb} round it?")'
    print("nightrun keep-up selftest: planting a new yard gate and a new NPC question (both must be caught)...")
    caught_gate = not yard_selftest(text=planted_gate)
    caught_gate = caught_gate and not yard_selftest(text=real.replace("noteCheese", "noteNothing"))   # NR6(b)
    caught_q = not question_selftest(files=[planted_q])
    if not (caught_gate and caught_q):
        print(f"nightrun keep-up selftest: the planted gate was {'caught' if caught_gate else 'MISSED'}, the planted "
              f"question {'caught' if caught_q else 'MISSED'}")
    return ok and caught_gate and caught_q