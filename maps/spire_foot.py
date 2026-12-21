"""The foot of the Spire on Floor 1 (roadmap MW1, map review F1 and F2): the Gate Hound's yard, the gatehouse, the
labyrinth's rooms and dead ends, the tower that holds it all, and the Axe-Lord's two halls.

Runs after maps/layout_floor1.py has laid the Pass, the three maze levels and the two halls (it finds them by their named
points), and only dresses and encloses them: no named point, spawn, teleport or seal moves, so the boss scripts and the
seal test see the same places. Uses its own random numbers, so nothing else on the map is re-rolled.

What each place is for (function first):
  the Pass            the Gate Hound's kennel yard: its howl hits a ring two tiles round it, so the pit stays open and
                      everything stands on the flagstone rim
  the gatehouse       the quiet room between the Hound and the maze: regroup, read the warning, no monsters
  the maze            three levels of guard packs; rooms break the corridors into places a party can fight in, and every
                      dead end holds something (a climber who did not make it, a carving, a cache of old gear)
  the stair hall      the Axe-Lord's public hall: an aisle to the throne before the sealed stair, pillar pairs to pull
                      the summoned guards round, braziers, banners, the trophies of everyone it has beaten
  the private hall    the same boss for one party: a ring of pillars round a duelling floor, so it does not look like
                      the stair hall
"""
import random
import struct

import dungeon as DG

# ---- things used here (all fixed in place: "unmove" in the game's appearances file, or carrying the fixture lock)
FIXTURE = bytes([4]) + struct.pack("<H", 59900)       # action id 59900: scripts refuse to let anyone move it
BLACK_MARBLE, WHITE_MARBLE, BORDER_TILE, DIAMOND_TILE, GOLD_TILE, GREY_TILE, COBBLE = 410, 409, 430, 417, 418, 429, 436
PILLAR_GREY, PILLAR_WHITE, PILLAR_STONE = 2152, 2153, 2263
BASIN, FIRE_BOX = 2113, 2115
BANNER = 8526
THRONE = 8529
ARCHER_STATUES = [2104, 2105, 2106, 2107]
GOLD_STATUE = 2027
SPEAR_RACKS = [2291, 2292, 2293, 2294, 2296, 2298]
STONE_BLOCK, BLOODY_BLOCK = 3520, 3519
ALTAR = 3515
TAPESTRY = {"red": (2654, 2655), "blue": (2657, 2658), "green": (2645, 2646), "white": (2665, 2666)}
DRAPES_H, DRAPES_V = 8533, 8534
CHAINS_H, CHAINS_V = 5483, 5482
STRAW = [5484, 5485, 5486, 5487, 5488, 5489, 5490, 5491, 5492, 5493, 5494]
NEST = [5497, 5498]
FIRE_PIT = 1997
# furniture the engine counts as movable: placed with the fixture lock
TABLE, BIG_TABLE, BENCH, CHEST, BARREL = 2315, 2314, 2370, 2472, 2523
CHAIR_S, CHAIR_E, CHAIR_N, CHAIR_W = 2362, 2363, 2364, 2365
BOOKCASE_N, BOOKCASE_W = 2437, 2438
ARMOUR_RACK, WEAPON_RACK, TROPHY_STAND = 6112, 6110, 872
CRATES = [2519, 117, 118]
BED = 2487
MOVABLE = {TABLE, BIG_TABLE, BENCH, CHEST, BARREL, CHAIR_S, CHAIR_E, CHAIR_N, CHAIR_W, BOOKCASE_N, BOOKCASE_W, ARMOUR_RACK,
           WEAPON_RACK, TROPHY_STAND, BED, *CRATES}
KEEP = {1949, 2012, 1772}                              # teleports, signs, the sealing boulders: never touched

# what the climbers left in the maze's dead ends: read on the carvings (Map.sign)
CARVINGS = [
    "Scratched into the stone: 'Forty-one turns from the gate. I counted every one. The walls do not stay where you count them.'",
    "Carved deep: 'The Axe-Lord sits before the stair and lets you see it. That is the cruelty.'",
    "A list of names, most of them crossed out. The last one is not finished.",
    "Someone has cut an arrow into the wall, pointing back the way you came. Under it: 'No shame.'",
    "'The archers stand behind the stone ones. Kill the menders first.' The hand is steady; the blood beside it is not.",
    "A tally of days, five to a bundle. It stops at twenty-three.",
    "'Whoever built this tower wanted us to climb it. Ask yourself why.'",
    "Burnt into the wall with a torch: 'The Hound was the easy part.'",
]


def _rng():
    return random.Random(1771)


def _items(m, x, y, z):
    return [i for i, _a in m.items.get((x, y, z), [])]


def _put(m, x, y, z, iid):
    m.put(x, y, z, iid, FIXTURE if iid in MOVABLE else b"")


def _wall_pieces():
    from mapgen import FAMILIES
    return {f[k] for f in FAMILIES.values() for k in ("v", "h", "pole", "corner", "wh", "wv") if f[k]}


def _strip(m, x0, y0, x1, y1, z, keep_walls=True):
    """Take the old dressing out of a room (inclusive box): everything except walls, teleports, signs and boulders."""
    walls = _wall_pieces()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            lst = m.items.get((x, y, z))
            if not lst:
                continue
            kept = [(i, a) for i, a in lst if i in KEEP or (keep_walls and i in walls)]   # old lamps on walls go too
            if kept:
                m.items[(x, y, z)] = kept
            else:
                del m.items[(x, y, z)]


def _paint(m, x0, y0, x1, y1, z, gid, only=None):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x, y, z) in m.ground and (only is None or m.ground[(x, y, z)] in only):
                m.ground[(x, y, z)] = gid


def _hang(m, x0, y0, x1, y1, z, every, kinds, offset=1, skip=()):
    """Hang things on the north wall (row y0 - 1) and west wall (column x0 - 1) of a room whose floor is x0..x1, y0..y1:
    kinds is a list of (horizontal piece, vertical piece) used in turn."""
    from mapgen import FAMILIES
    hs = {f["h"] for f in FAMILIES.values()} | {f["wh"] for f in FAMILIES.values() if f["wh"]}
    vs = {f["v"] for f in FAMILIES.values()} | {f["wv"] for f in FAMILIES.values() if f["wv"]}
    k = 0
    for x in range(x0 + offset, x1 + 1, every):
        if (x, y0 - 1) not in skip and any(i in hs for i in _items(m, x, y0 - 1, z)):
            m.put(x, y0 - 1, z, kinds[k % len(kinds)][0]); k += 1
    for y in range(y0 + offset, y1 + 1, every):
        if (x0 - 1, y) not in skip and any(i in vs for i in _items(m, x0 - 1, y, z)):
            m.put(x0 - 1, y, z, kinds[k % len(kinds)][1]); k += 1


def _free(m, x, y, z):
    return (x, y, z) in m.ground and not m.items.get((x, y, z))


def _place(m, x, y, z, iid, avoid=()):
    if (x, y) in avoid or not _free(m, x, y, z):
        return False
    _put(m, x, y, z, iid)
    return True


# ------------------------------------------------------------------------------------------------ the Pass
def gate_hound_yard(m, px, py, z=7):
    """The Pass (24 x 20, walls on its rim): the Hound's kennel yard. The dirt pit (px+3..px+20, py+3..py+16) stays open
    for the howl; the kennel, chains, banners and the bones of the beaten stand on the flagstone rim."""
    rng = _rng()
    avoid = DG.keep_clear(m, z)
    _strip(m, px + 1, py + 1, px + 22, py + 18, z)
    # the rim: grey flagstones round a pit of trampled earth, a darker ring where the Hound paces
    _paint(m, px + 1, py + 1, px + 22, py + 18, z, GREY_TILE, only={416, 429, 351, 352, 353, 354, 355})
    _paint(m, px + 3, py + 3, px + 20, py + 16, z, 351)
    for y in range(py + 4, py + 16):
        for x in range(px + 4, px + 20):
            d = ((x - (px + 11.5)) / 7.0) ** 2 + ((y - (py + 9.5)) / 5.2) ** 2
            if 0.72 < d < 1.05:
                m.ground[(x, y, z)] = rng.choice([352, 353, 354])
    # four pillars and four fire basins on the rim (as before: they were the arena's bones)
    for qx, qy in ((px + 2, py + 2), (px + 21, py + 2), (px + 2, py + 17), (px + 21, py + 17)):
        _place(m, qx, qy, z, PILLAR_STONE, avoid)
    for qx, qy in ((px + 9, py + 2), (px + 16, py + 2), (px + 9, py + 17), (px + 16, py + 17)):
        _place(m, qx, qy, z, BASIN, avoid)
    # banners on the rim either side of the north gate (the way to the labyrinth) and the south gate (the way in)
    for qx, qy in ((px + 10, py + 1), (px + 15, py + 1), (px + 10, py + 18), (px + 15, py + 18)):
        _place(m, qx, qy, z, BANNER, avoid)
    # the kennel in the north-east corner: straw bedding, two nests, chains on the walls, gnawed bones
    for y in range(py + 1, py + 5):
        for x in range(px + 17, px + 23):
            if _free(m, x, y, z) and (x, y) not in avoid and rng.random() < 0.8:
                m.put(x, y, z, rng.choice(STRAW))
    for i, (qx, qy) in enumerate(((px + 19, py + 1), (px + 21, py + 3))):
        if (qx, qy) not in avoid:
            m.items.pop((qx, qy, z), None)
            _place(m, qx, qy, z, NEST[i], avoid)
    _hang(m, px + 17, py + 1, px + 22, py + 18, z, 3, [(CHAINS_H, CHAINS_V)])
    _hang(m, px + 1, py + 1, px + 22, py + 18, z, 6, [(CHAINS_H, CHAINS_V), (DG.TORCH_H, DG.TORCH_V)], offset=3)
    # the bones of those who came alone (the sign at the gate warned them), heaped against the rim
    for _ in range(26):
        x, y = rng.randint(px + 1, px + 22), rng.randint(py + 1, py + 18)
        if px + 3 <= x <= px + 20 and py + 3 <= y <= py + 16 and rng.random() < 0.8:
            continue                                   # mostly on the rim, a few in the pit
        _place(m, x, y, z, rng.choice(DG.BONES), avoid)
    hound_pit(m, px, py, z, rng, avoid)


BALL_CHAINS = (5471, 5472)
HOUND_PILLARS = ((6, 6), (17, 6), (6, 13), (17, 13))


def hound_pit(m, px, py, z, rng, avoid):
    """MW1 (2026-12-21): the pit was bare dirt. The fight now has its own shape:
      four stone pillars in the pit, each on a square of flagstones, a few steps from where the Hound is chained; its
        howl (a ring two tiles round it) no longer reaches a tile with a pillar between it and the Hound
        (SpireBoss.howlTiles), so a party that drags it to a pillar can shelter in turns;
      the Hound's stake in the middle: a black slab with the broken chain and ball lying on it, its bed of straw beside;
      four drag tracks of kicked-up grit from the stake to the pillars (where it has chased people), and the bones of the
        ones who did not make it to a pillar lying in the open between them.
    The spawn tile and the two gateways stay clear; nothing solid stands within two tiles of the spawn."""
    cx, cy = px + 12, py + 9                          # the spawn (layout_floor1: gate_hound_spawn)
    keep = {(cx + a, cy + b) for a in range(-2, 3) for b in range(-2, 3)}
    # the drag tracks first (under everything)
    for ox, oy in HOUND_PILLARS:
        tx, ty = px + ox, py + oy
        n = max(abs(tx - cx), abs(ty - cy))
        for k in range(n + 1):
            x = round(cx + (tx - cx) * k / n); y = round(cy + (ty - cy) * k / n)
            if 2 <= k <= n - 2 and rng.random() < 0.55 and not m.items.get((x, y, z)):
                m.put(x, y, z, rng.choice(DG.DEBRIS))     # earth and grit kicked up along the way
    # the pillars, each on its own square of grey flagstones
    for ox, oy in HOUND_PILLARS:
        tx, ty = px + ox, py + oy
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                m.ground[(tx + a, ty + b, z)] = GREY_TILE
                m.items.pop((tx + a, ty + b, z), None)
        _put(m, tx, ty, z, DG.PILLAR)
    # the stake: a slab of black marble round the spawn, the broken chain and ball on it (both walked over)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            m.ground[(cx + a, cy + b, z)] = BLACK_MARBLE
            m.items.pop((cx + a, cy + b, z), None)
    m.put(cx - 1, cy, z, BALL_CHAINS[0])
    m.put(cx + 1, cy + 1, z, BALL_CHAINS[1])
    m.put(cx + 1, cy - 1, z, rng.choice(DG.BONES))
    # bones in the open between the pillars, never inside the keep-clear square round the stake
    spots = [(px + x, py + y) for x in range(4, 20) for y in range(4, 16)]
    rng.shuffle(spots)
    k = 0
    for x, y in spots:
        if k >= 10:
            break
        if (x, y) in keep or (x, y) in avoid or any(abs(x - px - ox) <= 1 and abs(y - py - oy) <= 1 for ox, oy in HOUND_PILLARS):
            continue
        if not m.items.get((x, y, z)):
            m.put(x, y, z, rng.choice(DG.BONES)); k += 1


# ------------------------------------------------------------------------------------------------ the tower
def _maze_walls(m, lx, ly, w, h, z, family="stone"):
    from mapgen import FAMILIES
    f = FAMILIES[family]
    pieces = {f["v"], f["h"], f["pole"], f["corner"]}
    return {(x, y) for y in range(ly, ly + h) for x in range(lx, lx + w) if any(i in pieces for i in _items(m, x, y, z))}


def _rewall(m, tiles, z, style="stone"):
    """Clear every listed tile of its wall (and whatever hung on it) and lay the set again with Map.autowall, so every
    junction gets the right piece after rooms were opened up."""
    walls = _wall_pieces()
    for x, y in tiles:
        lst = [t for t in m.items.get((x, y, z), []) if t[0] not in walls and t[0] not in (DG.LAMP_H, DG.LAMP_V, DG.TORCH_H,
                                                                                            DG.TORCH_V, CHAINS_H, CHAINS_V)]
        if lst:
            m.items[(x, y, z)] = lst
        else:
            m.items.pop((x, y, z), None)
    m.autowall(sorted(tiles), z, style)


def _cells(lx, ly, cw, ch):
    return [(cx, cy) for cy in range(ch) for cx in range(cw)]


def _cell_open(m, lx, ly, cx, cy, z, walls):
    """Which sides of a maze cell (3 x 3 tiles per cell, walls on multiples of 3) are open."""
    x0, y0 = lx + cx * 3, ly + cy * 3
    return {"n": (x0 + 1, y0) not in walls, "s": (x0 + 1, y0 + 3) not in walls,
            "w": (x0, y0 + 1) not in walls, "e": (x0 + 3, y0 + 1) not in walls}


MAZE_ROOMS = {   # per level: (cell x, cell y, cells wide, cells high, purpose)
    7: [(2, 1, 2, 2, "guardroom"), (9, 5, 3, 2, "barracks"), (4, 6, 2, 2, "collapse")],
    6: [(6, 2, 3, 2, "library"), (1, 6, 2, 2, "cells"), (10, 1, 2, 2, "collapse")],
    5: [(5, 4, 3, 2, "shrine"), (10, 6, 2, 3, "armoury"), (1, 1, 2, 2, "cells")],
}


def labyrinth(m, lx, ly, cw=14, ch=10, levels=(7, 6, 5), floors=None):
    """Rooms that break up the corridors, something in every dead end, and the corridors lit again."""
    rng = _rng()
    W, H = cw * 3 + 1, ch * 3 + 1
    report = {}
    for z in levels:
        walls = _maze_walls(m, lx, ly, W, H, z)
        avoid = DG.keep_clear(m, z)
        rooms = []
        for cx, cy, rw, rh, purpose in MAZE_ROOMS[z]:
            x0, y0, x1, y1 = lx + cx * 3 + 1, ly + cy * 3 + 1, lx + (cx + rw) * 3 - 1, ly + (cy + rh) * 3 - 1
            inner = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
            walls -= inner
            rooms.append((x0, y0, x1, y1, purpose))
        _rewall(m, walls, z)
        # what was a wall inside a room: plain floor now
        for x0, y0, x1, y1, purpose in rooms:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    m.items[(x, y, z)] = [t for t in m.items.get((x, y, z), []) if t[0] not in _wall_pieces()]
                    if not m.items[(x, y, z)]:
                        del m.items[(x, y, z)]
            _room(m, x0, y0, x1, y1, z, purpose, rng, avoid)
        # every dead end holds something
        walls = _maze_walls(m, lx, ly, W, H, z)
        n_dead = 0
        carvings = list(CARVINGS)
        rng.shuffle(carvings)
        for k, (cx, cy) in enumerate(_cells(lx, ly, cw, ch)):
            sides = _cell_open(m, lx, ly, cx, cy, z, walls)
            if sum(sides.values()) != 1:
                continue
            x0, y0 = lx + cx * 3 + 1, ly + cy * 3 + 1
            tiles = [(x0, y0), (x0 + 1, y0), (x0, y0 + 1), (x0 + 1, y0 + 1)]
            if any(t in avoid for t in tiles):
                continue
            open_side = next(s for s, v in sides.items() if v)
            back = {"n": [(x0, y0 + 1), (x0 + 1, y0 + 1)], "s": [(x0, y0), (x0 + 1, y0)],
                    "w": [(x0 + 1, y0), (x0 + 1, y0 + 1)], "e": [(x0, y0), (x0, y0 + 1)]}[open_side]
            kind = n_dead % 4
            n_dead += 1
            bx, by = back[0]
            if kind == 0:                                  # a climber who did not make it
                _place(m, bx, by, z, 3114); _place(m, back[1][0], back[1][1], z, rng.choice([3115, 3116, 5018]))
            elif kind == 1 and carvings:                   # a carving on the wall: readable
                if _free(m, bx, by, z):
                    m.sign(bx, by, z, carvings.pop())
            elif kind == 2:                                # an old camp: a cold fire and a bedroll of straw
                _place(m, bx, by, z, FIRE_PIT); _place(m, back[1][0], back[1][1], z, rng.choice(STRAW))
            else:                                          # a cache of old gear, long since picked over
                _place(m, bx, by, z, rng.choice(CRATES)); _place(m, back[1][0], back[1][1], z, BARREL)
        report[z] = n_dead
        # lamps on the corridor walls again (more than before: the maze is under a roof now)
        rs = m.rng.getstate()
        m.rng.seed(4242 + z)
        DG.hang_maze(m, lx, ly, W, H, z, share=0.11, h_item=DG.LAMP_H, v_item=DG.LAMP_V)
        m.rng.setstate(rs)
    return report


def _room(m, x0, y0, x1, y1, z, purpose, rng, avoid):
    """Furnish one opened-up room of the maze for what it is. Solid things only along the walls, so the room stays a
    place to fight in and every way through it stays open."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    rim = [(x, y0) for x in range(x0 + 1, x1)] + [(x, y1) for x in range(x0 + 1, x1)]
    side = [(x0, y) for y in range(y0 + 1, y1)] + [(x1, y) for y in range(y0 + 1, y1)]
    corners = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]

    def along(spots, kinds, every=2):
        for i, (x, y) in enumerate(spots):
            if i % every == 0:
                _place(m, x, y, z, kinds[(i // every) % len(kinds)], avoid)

    # rooms keep their ways in open: nothing solid on a tile next to a doorway in the room's outline
    walls = _maze_walls(m, x0 - 1, y0 - 1, w + 2, h + 2, z)
    doorways = {(x, y) for x in range(x0 - 1, x1 + 2) for y in range(y0 - 1, y1 + 2)
                if (x in (x0 - 1, x1 + 1) or y in (y0 - 1, y1 + 1)) and (x, y) not in walls}
    near_door = {(x + a, y + b) for x, y in doorways for a in (-1, 0, 1) for b in (-1, 0, 1)}
    avoid = set(avoid) | near_door
    if purpose == "guardroom":
        _paint(m, x0, y0, x1, y1, z, GREY_TILE)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        for x, y, i in ((cx, cy, TABLE), (cx - 1, cy, CHAIR_E), (cx + 1, cy, CHAIR_W), (cx, cy - 1, CHAIR_S)):
            _place(m, x, y, z, i, avoid)
        along(corners, [WEAPON_RACK, ARMOUR_RACK, BARREL, CHEST], 1)
    elif purpose == "barracks":
        _paint(m, x0, y0, x1, y1, z, 408)                  # planks
        along(rim[: len(rim) // 2], [BED], 3)
        along(side, [CHEST, CRATES[0]], 2)
        _place(m, (x0 + x1) // 2, (y0 + y1) // 2 + 1, z, FIRE_PIT, avoid)
    elif purpose == "collapse":                            # part of the ceiling came down: rubble, dust, a broken pillar
        for x, y in corners + side[::2]:
            _place(m, x, y, z, rng.choice(DG.RUBBLE + [STONE_BLOCK]), avoid)
        for _ in range(8):
            _place(m, rng.randint(x0, x1), rng.randint(y0, y1), z, rng.choice(DG.DEBRIS), avoid)
    elif purpose == "library":                             # the tower's record room: shelves, a reading table
        _paint(m, x0, y0, x1, y1, z, DIAMOND_TILE)
        along([(x, y0) for x in range(x0, x1 + 1)], [BOOKCASE_N], 2)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 1
        for x, y, i in ((cx, cy, BIG_TABLE), (cx, cy + 1, CHAIR_N)):
            _place(m, x, y, z, i, avoid)
    elif purpose == "cells":                               # prison cells: chains, straw, a skeleton still in irons
        for x, y in rim:
            if rng.random() < 0.5:
                _place(m, x, y, z, rng.choice(STRAW), avoid)
        _place(m, x0 + 1, y0, z, 3114, avoid)
        for x, y in side[::3]:
            _place(m, x, y, z, rng.choice(NEST), avoid)
    elif purpose == "shrine":                              # an altar to whatever the builders prayed to
        _paint(m, x0, y0, x1, y1, z, WHITE_MARBLE)
        cx = (x0 + x1) // 2
        _place(m, cx, y0, z, ALTAR, avoid)
        _place(m, cx - 2, y0, z, BASIN, avoid); _place(m, cx + 2, y0, z, BASIN, avoid)
        along([(x0, y1), (x1, y1)], [GOLD_STATUE], 1)
    elif purpose == "armoury":
        _paint(m, x0, y0, x1, y1, z, GREY_TILE)
        along(side, SPEAR_RACKS, 2)
        along(rim, [ARMOUR_RACK, WEAPON_RACK], 3)


def gatehouse(m, gx, gy, gw, gh, cx0, maze, z=7):
    """The gatehouse at the labyrinth's foot (the walled corridor from the Pass runs through it, x cx0..cx0+5). Quiet
    rooms either side of the corridor: a guardroom and the old barracks to the west, a store and a shrine to the east.
    Its walls join the maze's south wall and the corridor's walls (laid again together by Map.autowall)."""
    rng = _rng()
    x1, y1 = gx + gw - 1, gy + gh - 1
    cw_l, cw_r = cx0, cx0 + 5                             # the corridor's walls
    # clear the meadow inside and one tile round (nothing natural against a wall)
    from scenery import SCENERY
    for y in range(gy - 1, y1 + 2):
        for x in range(gx - 1, x1 + 2):
            p = (x, y, z)
            its = m.items.get(p, [])
            if gx <= x <= x1 and gy < y <= y1 and not (cw_l <= x <= cw_r):
                m.items.pop(p, None)
                m.ground[p] = GREY_TILE
            elif its and all(i in SCENERY for i in [i for i, _a in its]):
                m.items.pop(p, None)
    outline = {(gx, y) for y in range(gy, y1 + 1)} | {(x1, y) for y in range(gy, y1 + 1)} | {(x, y1) for x in range(gx, x1 + 1)}
    # inner walls: the corridor's own walls (already there) and the walls between the rooms
    mid = gy + gh // 2
    inner = {(x, mid) for x in range(gx + 1, cw_l)} | {(x, mid) for x in range(cw_r + 1, x1)}
    corridor = {(x, y) for x in (cw_l, cw_r) for y in range(gy, y1 + 3)}
    door_w1, door_w2 = (cw_l, gy + gh // 4), (cw_l, mid + gh // 4)
    door_e1, door_e2 = (cw_r, gy + gh // 4), (cw_r, mid + gh // 4)
    gate = {(x, y1) for x in range(cw_l + 1, cw_r)}
    walls = (outline | inner | corridor | _maze_walls(m, *maze, z)) - {door_w1, door_w2, door_e1, door_e2} - gate
    for x, y in corridor | outline | inner:              # walls indoors stand on the floor, never on the meadow
        if (x, y, z) in m.ground and m.ground[(x, y, z)] in __import__("scenery").GRASS_IDS:
            m.ground[(x, y, z)] = 416
    for p in (door_w1, door_w2, door_e1, door_e2):
        m.ground[(p[0], p[1], z)] = GREY_TILE
    _rewall(m, walls, z)
    avoid = DG.keep_clear(m, z) | {(p[0] + a, p[1] + b) for p in (door_w1, door_w2, door_e1, door_e2) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    # west, north: the guardroom (two tables, the duty roster, racks, a fire box against the west wall)
    _hang(m, gx + 1, gy + 1, cw_l - 1, mid - 1, z, 4, [(DG.LAMP_H, DG.LAMP_V), (TAPESTRY["red"][0], TAPESTRY["red"][1])])
    for tx, ty in (((gx + cw_l) // 2 - 3, gy + 5), ((gx + cw_l) // 2 + 2, gy + 8)):
        for x, y, i in ((tx, ty, TABLE), (tx - 1, ty, CHAIR_E), (tx + 1, ty, CHAIR_W), (tx, ty - 1, CHAIR_S), (tx, ty + 1, CHAIR_N)):
            _place(m, x, y, z, i, avoid)
    for x in range(gx + 1, cw_l, 2):
        _place(m, x, gy + 1, z, WEAPON_RACK if (x // 2) % 2 else ARMOUR_RACK, avoid)
    _place(m, gx + 1, gy + 6, z, FIRE_BOX, avoid)
    for x, y in ((gx + 1, mid - 1), (gx + 2, mid - 1), (gx + 1, mid - 2)):
        _place(m, x, y, z, BARREL, avoid)
    m.sign(cw_l - 1, mid - 1, z, "The duty roster of the last watch, nailed to the wall: four names, and beside each one the "
           "same word, written by four different hands: 'Up.'") if _free(m, cw_l - 1, mid - 1, z) else None
    # west, south: the old barracks (planked floor, two rows of bunks, a chest at the foot of each, a table between)
    _paint(m, gx + 1, mid + 1, cw_l - 1, y1 - 1, z, 408)
    _hang(m, gx + 1, mid + 1, cw_l - 1, y1 - 1, z, 4, [(DG.LAMP_H, DG.LAMP_V)])
    for x in range(gx + 1, cw_l - 1, 2):
        _place(m, x, mid + 1, z, BED, avoid)
        _place(m, x, mid + 3, z, CHEST, avoid)
        _place(m, x, y1 - 2, z, BED, avoid)
    tx = (gx + cw_l) // 2
    for x, y, i in ((tx, mid + 6, BIG_TABLE), (tx - 1, mid + 6, BENCH), (tx + 2, mid + 6, BENCH)):
        _place(m, x, y, z, i, avoid)
    _place(m, gx + 1, mid + 6, z, FIRE_PIT, avoid)
    # east, north: the store (crates, barrels and racks of old shields along the walls)
    _hang(m, cw_r + 1, gy + 1, x1 - 1, mid - 1, z, 4, [(DG.LAMP_H, DG.LAMP_V)])
    for y in range(gy + 1, mid):
        for x in (x1 - 1, x1 - 2, cw_r + 1):
            if rng.random() < (0.6 if x != cw_r + 1 else 0.3):
                _place(m, x, y, z, rng.choice(CRATES + [BARREL, BARREL]), avoid)
    _place(m, (cw_r + x1) // 2, gy + 1, z, ARMOUR_RACK, avoid)
    # east, south: a small shrine where the climbers prayed before going in (benches facing the altar)
    _paint(m, cw_r + 1, mid + 1, x1 - 1, y1 - 1, z, WHITE_MARBLE)
    _hang(m, cw_r + 1, mid + 1, x1 - 1, y1 - 1, z, 3, [(TAPESTRY["white"][0], TAPESTRY["white"][1]), (DG.LAMP_H, DG.LAMP_V)])
    sx = (cw_r + 1 + x1 - 1) // 2
    _place(m, sx, mid + 1, z, ALTAR, avoid)
    _place(m, sx - 2, mid + 1, z, BASIN, avoid); _place(m, sx + 2, mid + 1, z, BASIN, avoid)
    _place(m, cw_r + 2, mid + 1, z, GOLD_STATUE, avoid); _place(m, x1 - 1, mid + 1, z, GOLD_STATUE, avoid)
    for y in range(mid + 4, y1 - 1, 2):
        for x in (sx - 2, sx - 1, sx + 1, sx + 2):
            _place(m, x, y, z, BENCH, avoid)
    # the corridor: banners at the gate, lamps along it, a warning before the maze
    for y in range(gy + 2, y1, 5):
        for x, piece in ((cw_l, DG.LAMP_V),):
            if any(i in _wall_pieces() for i in _items(m, x, y, z)):
                m.put(x, y, z, piece)
    m.sign(cw_l + 1, gy + 2, z, "The gatehouse of the Spire. Beyond this door the labyrinth climbs three levels to the "
           "Axe-Lord's hall. Its guards stand in packs: rest here, and go in together.") if _free(m, cw_l + 1, gy + 2, z) else None
    return walls


def storeys(m, gx, gy, gw, gh, maze, levels=(6, 5), floor=GREY_TILE):
    """The gatehouse's upper levels (nobody goes there: they make the tower stand on its foot instead of a hall floating
    over the meadow). The walls join the maze level's own south wall."""
    x1, y1 = gx + gw - 1, gy + gh - 1
    for z in levels:
        for y in range(gy + 1, y1):
            for x in range(gx + 1, x1):
                m.ground[(x, y, z)] = floor
                m.items.pop((x, y, z), None)
        outline = {(gx, y) for y in range(gy, y1 + 1)} | {(x1, y) for y in range(gy, y1 + 1)} | {(x, y1) for x in range(gx, x1 + 1)}
        for x, y in outline:
            m.ground.setdefault((x, y, z), floor)
        _rewall(m, outline | _maze_walls(m, *maze, z), z)
        _hang(m, gx + 1, gy + 1, x1 - 1, y1 - 1, z, 6, [(DG.LAMP_H, DG.LAMP_V)])
        rng = random.Random(z)                              # the tower's old stores: sealed off, half fallen in
        for _ in range(gw * gh // 9):
            x, y = rng.randint(gx + 1, x1 - 1), rng.randint(gy + 1, y1 - 1)
            _place(m, x, y, z, rng.choice(CRATES + [BARREL] + DG.RUBBLE + DG.DEBRIS + DG.COBWEBS))


def tower_roof(m, tiles, z, style="shingle"):
    """A roof on level z over a set of wall-rectangle footprints [(x0, y0, w, h)] joined into one shape: the same rule as
    Map.roof (one tile in from the top and left walls, over the bottom and right ones), edge pieces round the outline."""
    from mapgen import ROOFS
    r = ROOFS[style]
    cells = set()
    for x0, y0, w, h in tiles:
        cells |= {(x, y) for x in range(x0 + 1, x0 + w) for y in range(y0 + 1, y0 + h)}
    for x, y in cells:
        if (x, y, z) not in m.ground:
            m.ground[(x, y, z)] = r["g"]
    ring = {(x + a, y + b) for x, y in cells for a in (-1, 0, 1) for b in (-1, 0, 1)} - cells
    for x, y in sorted(ring):
        if (x, y, z) in m.ground:
            continue
        n, s, e, w = (x, y - 1) in cells, (x, y + 1) in cells, (x + 1, y) in cells, (x - 1, y) in cells
        key = ("N" if n else "S" if s else "") + ("E" if e else "W" if w else "")
        if len(key) == 2:
            key = key[0]
        if not key:
            key = ("N" if any((x + a, y - 1) in cells for a in (-1, 0, 1)) else "S") + \
                  ("W" if any((x - 1, y + b) in cells for b in (-1, 1)) else "E")
        m.put(x, y, z, r[key])


def rooftop(m, rects, z, spire, spire_levels=(2, 1)):
    """The tower's top seen from outside: a walled roof walk on level z over the joined footprints (the parapet stands
    where the walls below stand), flagstones laid in panels, beacon fires and banners at the corners; and the Spire
    itself rising from the middle (`spire` = its wall rectangle), two more levels with its own roof. Nobody walks here:
    it is the silhouette every player sees from the Pass and from far off."""
    full = set()
    for x0, y0, w, h in rects:
        full |= {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
    rim = {(x, y) for x, y in full if any((x + a, y + b) not in full for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, y in full:
        m.ground[(x, y, z)] = BORDER_TILE if (x % 7 == 0 or y % 7 == 0) else GREY_TILE
        m.items.pop((x, y, z), None)
    m.autowall(sorted(rim), z, "stone")
    for x, y in sorted(full - rim):
        near_rim = any((x + a, y + b) in rim for a in (-1, 0, 1) for b in (-1, 0, 1))
        if near_rim and (x + y) % 9 == 0:
            _put(m, x, y, z, BASIN if (x // 9) % 2 else BANNER)
    sx, sy, sw, sh = spire
    for lv in spire_levels:
        for y in range(sy, sy + sh):
            for x in range(sx, sx + sw):
                m.ground[(x, y, lv)] = GREY_TILE
                m.items.pop((x, y, lv), None)
        m.walls(sx, sy, sw, sh, lv, style="stone", windows=True)
        rng = random.Random(lv)                            # the Spire's sealed upper rooms: stores and dust
        for _ in range(sw * sh // 8):
            _place(m, rng.randint(sx + 1, sx + sw - 2), rng.randint(sy + 1, sy + sh - 2), lv,
                   rng.choice(CRATES + [BARREL] + DG.DEBRIS + DG.COBWEBS))
    m.roof(sx, sy, sw, sh, spire_levels[-1], "shingle")


# ------------------------------------------------------------------------------------------------ the halls
def stair_hall(m, bx, by, z=4):
    """The Axe-Lord's public hall (30 x 24, the stair chamber behind its north wall). An aisle of bordered tiles from the
    way in to a diamond-tiled dais; the Axe-Lord's throne before the sealed stair; pillar pairs on both sides to pull the
    summoned guards round; stone archers along the walls; braziers; banners; the racks of weapons it took from climbers."""
    rng = _rng()
    x0, y0, x1, y1 = bx + 1, by + 3, bx + 28, by + 22          # the hall floor (row by+1 is the stair chamber)
    _strip(m, x0, y0, x1, y1, z)
    avoid = DG.keep_clear(m, z)
    _paint(m, x0, y0, x1, y1, z, GREY_TILE)
    _paint(m, x0 + 2, y0 + 4, x1 - 2, y1, z, BLACK_MARBLE)                                  # a grey walk along the walls
    cx = bx + 15
    _paint(m, cx - 2, y0 + 4, cx + 2, y1, z, BORDER_TILE)                                    # the aisle
    _paint(m, cx - 9, y0, cx + 9, y0 + 3, z, DIAMOND_TILE)                                   # the dais
    _paint(m, cx - 1, y0, cx + 1, y0 + 1, z, GOLD_TILE)
    _place(m, cx, y0 + 1, z, THRONE)                                                         # walkable: the stair stays open
    for qx in (cx - 3, cx + 3):
        _place(m, qx, y0, z, BANNER, avoid)
    for qx in (cx - 9, cx + 9):
        _place(m, qx, y0 + 3, z, BASIN, avoid)
    # pillar pairs: cover from the marks, and a way to drag the guards round (they come at 60 per cent)
    for qy in (y0 + 7, y0 + 13):
        for qx in (cx - 8, cx - 7, cx + 7, cx + 8):
            _place(m, qx, qy, z, PILLAR_GREY, avoid)
    # a processional: braziers either side of the aisle, every four steps
    for qy in range(y0 + 6, y1 - 2, 4):
        for qx in (cx - 4, cx + 4):
            _place(m, qx, qy, z, BASIN, avoid)
    # stone archers along both walls, a brazier between each pair
    for i, qy in enumerate(range(y0 + 5, y1 - 1, 4)):
        _place(m, x0, qy, z, ARCHER_STATUES[i % 2], avoid)
        _place(m, x1, qy, z, ARCHER_STATUES[2 + i % 2], avoid)
        _place(m, x0, qy + 2, z, BASIN, avoid)
        _place(m, x1, qy + 2, z, BASIN, avoid)
    # the trophies: racks of taken spears and axes in the corners of the dais
    for qx, qy in ((x0, y0), (x0 + 1, y0), (x1, y0), (x1 - 1, y0)):
        _place(m, qx, qy, z, rng.choice(SPEAR_RACKS), avoid)
    _place(m, x0 + 2, y0, z, TROPHY_STAND, avoid); _place(m, x1 - 2, y0, z, TROPHY_STAND, avoid)
    # on the walls: red tapestries and torches on the north wall, drapes and torches on the west
    _hang(m, x0, y0, x1, y1, z, 3, [(TAPESTRY["red"][0], TAPESTRY["red"][1]), (DG.TORCH_H, DG.TORCH_V)], offset=1,
          skip={(cx, y0 - 1)})
    # what is left of the ones who lost: bones in front of the dais, a bloody stone where the axe falls
    for _ in range(14):
        _place(m, rng.randint(cx - 7, cx + 7), rng.randint(y0 + 4, y0 + 10), z, rng.choice(DG.BONES), avoid)
    _place(m, cx + 4, y0 + 5, z, BLOODY_BLOCK, avoid)
    # layered detail: a grey inlay round each pillar pair, the beaten hung in chains between the archers, the wreck of
    # the last party's gear by the way in, and the Axe-Lord's own words cut into the front of the dais
    for qy in (y0 + 7, y0 + 13):
        for px_ in (cx - 8, cx + 7):
            for y in range(qy - 1, qy + 2):
                for x in range(px_ - 1, px_ + 3):
                    if m.ground.get((x, y, z)) == BLACK_MARBLE:
                        m.ground[(x, y, z)] = GREY_TILE
    for qy in range(y0 + 7, y1 - 1, 4):
        for wx, piece in ((x0 - 1, CHAINS_V), (x1 + 1, None)):
            if piece and any(i in _wall_pieces() for i in _items(m, wx, qy, z)):
                m.put(wx, qy, z, piece)
            _place(m, wx + (1 if wx < x0 else -1), qy, z, rng.choice(DG.BONES), avoid)
    for dx, dy, i in ((-6, -2, rng.choice(SPEAR_RACKS)), (-5, -1, 3114), (5, -2, STONE_BLOCK), (6, -1, rng.choice(DG.BONES)),
                      (-7, -1, rng.choice(DG.DEBRIS)), (7, -2, rng.choice(DG.DEBRIS))):
        _place(m, cx + dx, y1 + dy, z, i, avoid)
    for x in range(cx - 8, cx + 9):
        if m.ground.get((x, y0 + 3, z)) == DIAMOND_TILE and x not in range(cx - 2, cx + 3):
            m.ground[(x, y0 + 3, z)] = GOLD_TILE
    if _free(m, cx - 2, y0 + 4, z):
        m.sign(cx - 2, y0 + 4, z, "Cut into the front of the dais: 'Every climber reaches this step. I am the reason so few "
               "reach the next.'")


def private_hall(m, qx, qy, z=4):
    """The Axe-Lord's private hall (30 x 24): a duelling floor inside a ring of pillars, the way out in the south. A plan
    of its own (review rule 3): round, not long; white and blue, not black and red."""
    rng = _rng()
    x0, y0, x1, y1 = qx + 1, qy + 1, qx + 28, qy + 22
    _strip(m, x0, y0, x1, y1, z)
    avoid = DG.keep_clear(m, z)
    _paint(m, x0, y0, x1, y1, z, GREY_TILE)
    cx, cy = qx + 15, qy + 10
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / 10.5) ** 2 + ((y - cy) / 8.0) ** 2
            if d <= 1.0:
                m.ground[(x, y, z)] = WHITE_MARBLE if d > 0.8 else BORDER_TILE if (x == cx or y == cy) else BLACK_MARBLE
    import math
    for k in range(10):                                        # ten pillars round the ring, gaps between them
        a = 2 * math.pi * k / 10                      # none on the middle line: the way to the exit stays open
        _place(m, int(round(cx + 11.5 * math.cos(a))), int(round(cy + 8.8 * math.sin(a))), z, PILLAR_WHITE, avoid)
    for qx_, qy_ in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
        _place(m, qx_, qy_, z, FIRE_BOX, avoid)
    for qx_ in (cx - 4, cx + 4):
        _place(m, qx_, y0, z, GOLD_STATUE, avoid)
    for qx_ in range(cx - 2, cx + 3, 2):
        _place(m, qx_, y0, z, rng.choice(SPEAR_RACKS), avoid)
    for qx_ in (x0 + 4, x1 - 4):
        _place(m, qx_, y1, z, BANNER, avoid)
    _hang(m, x0, y0, x1, y1, z, 3, [(TAPESTRY["blue"][0], TAPESTRY["blue"][1]), (DG.TORCH_H, DG.TORCH_V)], offset=1)
    # second look (2026-12-07): the duelling floor was bare. What earlier challengers left on it, all walked over (the
    # fight keeps its room), and along the side walls the arms of those who lost, racked as trophies
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            d = ((x - cx) / 10.5) ** 2 + ((y - cy) / 8.0) ** 2
            if d <= 0.8 and x != cx and y != cy and (x, y) not in avoid and not m.items.get((x, y, z)) and rng.random() < 0.07:
                m.put(x, y, z, rng.choice(DG.BONES + DG.DEBRIS))
    for y in range(y0 + 3, y1 - 2, 3):
        _place(m, x0, y, z, rng.choice([ARMOUR_RACK, WEAPON_RACK] + SPEAR_RACKS[:2]), avoid)
        _place(m, x1, y, z, rng.choice([ARMOUR_RACK, WEAPON_RACK] + SPEAR_RACKS[2:4]), avoid)


# ------------------------------------------------------------------------------------------------ everything
def build(m):
    """Find the places by their named points and finish them. Returns a short report."""
    state = m.rng.getstate()
    px, py, _ = m.points["pass_arena"]; px, py = px - 12, py - 10
    bx, by, bz = m.points["boss_room_floor1_nw"]; bx, by = bx - 1, by - 1
    qx, qy, _ = m.points["boss_private_floor1_nw"]; qx, qy = qx - 1, qy - 1
    lx, ly = px - 10, by - 2
    gate_hound_yard(m, px, py)
    stair_hall(m, bx, by, bz)
    private_hall(m, qx, qy, bz)
    rep = labyrinth(m, lx, ly)
    gx, gy, gw, gh = qx, ly + 30, 30, qy + 24 - (ly + 30)
    gatehouse(m, gx, gy, gw, gh, px + 10, (lx, ly, 43, 31))
    storeys(m, gx, gy, gw, gh, (lx, ly, 43, 31))
    rooftop(m, [(lx, ly, 43, 31), (gx, gy, gw, gh)], bz - 1, (lx + 13, ly + 8, 17, 15))
    m.rng.setstate(state)
    m.spire_foot = dict(gatehouse=(gx, gy, gw, gh), maze=(lx, ly, 43, 31), dead_ends=rep)
    return m.spire_foot
