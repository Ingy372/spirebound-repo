#!/usr/bin/env python3
"""Spirebound placeholder map generator (roadmap 1.7 / 1.8). No map editor needed.

Builds the world from Python layout code (maps/layout_floor1.py etc.) and writes, into .build/maps/:
  spirebound.otbm            the map (Canary / Tibia 15.11 item ids)
  spirebound-monster.xml     monster spawns
  spirebound-npc.xml         NPC spawns
  spirebound-house.xml       houses
  spirebound-zones.xml       (empty; PvP zone tiers come in task 2.2)
  world_points.lua           named positions for scripts (gates, boss rooms, landings)
  preview_z<N>.png           a quick top-down preview per floor level (needs Pillow; skipped if missing)

Placeholder art rules: only ids that exist in Canary's appearances.dat are used (checked on every build).
Walls use one family with a best-guess orientation; real maps replace all of this (MAP_REQUESTS.md).

Usage: python3 tools/mapgen.py [--check-ids path/to/appearances.dat]
"""
from __future__ import annotations

import collections
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))
import otformats as otf  # noqa: E402

OUT = ROOT / "server" / "data-spirebound" / "world"
LIB = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
PREVIEWS = ROOT / "docs" / "previews"

# ---------------------------------------------------------------- item palette (Tibia 15.11 client ids)
ID = {
    "grass": [4526, 4526, 4526, 4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522],
    "dark_grass": [106],
    "pave": [416],
    "mud": [17238],
    "dirt": [103],
    "cobble": [870],
    "wood": [408],
    "marble": [409],
    "stonefloor": [416],
    "cavefloor": [351],
    "stonetile": [429],
    "sand": [104],
    "water": [4597, 4609],  # deep-ish water, blocks walking
    "dried": [970, 971, 972],
    "jungle": [1019],
    "gravel": [4584],
    "rocksoil": [4394, 4395],
    "earth": [280],
    "swamp": [6352],
    "deepswamp": [4680, 4740, 4741],     # deep swamp: cannot be walked on (Reedmarsh's walls)
    "snow": [799, 6594, 6595],
    "blackmarble": [410],
    "mountain": [1128],
    "wall_v": 1270, "wall_h": 1271, "wall_c": 1272, "wall_p": 1273,  # brick wall family (orientation is a best guess)
    "tree": [3614],
    "bush": [3681],
    "boulder": [1772],
    "flowers": [108, 109],
    "altar": 3515,
    "locker": 3497,
    "mailbox": 3501,
    "teleport": 1949,  # magic forcefield, carries a destination
    "grate": 435,
    "sign": 2012,
    "torch": 2921,
    "table": 2315,                       # a square table (2322 is a middle piece of the built-up table: Map.table_runs)
    "fountain": 1922,
}

# Wall families: v = vertical piece, h = horizontal, pole = single post, corner = L piece, wh / wv = window pieces,
# door_h / door_v = the family's own OPEN door (walkable) for a horizontal / vertical wall: the pairings real maps use
# (counted in Canary's own map) and checked for "walkable" in the appearances file.
FAMILIES = {
    "brick":  dict(v=1270, h=1271, pole=1272, corner=1274, wh=1736, wv=1737, door_h=5099, door_v=5108),
    "stone":  dict(v=1294, h=1295, pole=1296, corner=1298, wh=1738, wv=1739, door_h=6253, door_v=6255),
    "timber": dict(v=1281, h=1282, pole=1283, corner=1285, wh=1734, wv=1735, door_h=1641, door_v=1639),
    "sand":   dict(v=1305, h=1306, pole=1307, corner=1309, wh=1744, wv=1745, door_h=1655, door_v=1657),
    "white":  dict(v=1356, h=1357, pole=1358, corner=1360, wh=1740, wv=1741, door_h=1673, door_v=1670),
    "pale":   dict(v=1450, h=1451, pole=1452, corner=1454, wh=None, wv=None, door_h=1482, door_v=1484),
}
WALL_IDS = {i for f in FAMILIES.values() for i in f.values() if i}


def WALL_EDGE(x0, y0, x1, y1):
    """(tile, the tile just outside it) for a building's top row and left column, the two corners whose ground shows
    past their piece (top right: north and east of it; bottom left: south and west of it)."""
    out = [((x, y0), (x, y0 - 1)) for x in range(x0 + 1, x1)] + [((x0, y), (x0 - 1, y)) for y in range(y0 + 1, y1)]
    return out + [((x1, y0), (x1 + 1, y0)), ((x1, y0), (x1, y0 - 1)), ((x0, y1), (x0, y1 + 1)), ((x0, y1), (x0 - 1, y1))]

WALL_IDS = {i for f in FAMILIES.values() for i in f.values() if i}

# Roofs, learned from Canary's hand-made map (2026-11-11). g = the roof tile. The edge pieces hang on the empty tiles
# around the roof and are named by where the roof is, seen from that tile: "N" = the roof is to the north (the piece
# under the roof's south edge), "SE" = the roof is only diagonally south-east (the piece off its north-west corner).
ROOFS = {
    "straw":  dict(g=1152, N=5052, S=1153, E=1154, W=5049, NW=5050, NE=5054, SE=1155, SW=5048),
    "shingle": dict(g=1197, N=1202, S=1199, E=1204, W=1205, NW=1203, NE=1201, SE=1198, SW=1200),
    "moss":   dict(g=6171, N=6163, S=6160, E=6165, W=6166, NW=6164, NE=6162, SE=6159, SW=6161),
    "red":    dict(g=8620, N=8637, S=8634, E=8639, W=8640, NW=8638, NE=8636, SE=8633, SW=8635),
}
ROOF_IDS = {i for r in ROOFS.values() for i in r.values()}
# the roof each wall style gets unless a building asks for another (checked by eye in tools/maprender.py)
ROOF_FOR = {"brick": "shingle", "stone": "shingle", "timber": "straw", "sand": "straw", "white": "red", "pale": "red"}
MOUNTAIN = 1128                         # mountain ground: solid rock; Map.edge_grounds adds its rock faces
STAIRS_UP, STAIRS_DOWN = 5258, 413      # stairs item on the lower level (walk on: up and north); stair tile above it
# 413 is an open frame: you see the stairs on the level below through it. The client never draws underground levels
# from the surface, so on z 7 over a cellar it showed an empty blue square (Jay, 2026-11-26: "fix the blue square on the
# stairs"). From the surface down, use 414: the same frame with the steps painted in (also floorchange down).
STAIRS_DOWN_SURFACE = 414
LADDER, TRAPDOOR = 1948, 369            # ladder on the lower level (use it: up); trapdoor tile above it (walk on: down)
# Outdoor hills (FLOOR1_HUNTING_PLAN.md 6.3), read from Canary's hand-made map (2026-11-14):
#   a hill top on level z stands on mountain ground at z + 1; its edge tiles carry "rocks" pieces 1100-1111 (they do not
#   block) by which sides look down; a ramp is an item on the lower level with floor change towards the hill, a second
#   piece on the tile before it, a non-blocking rock face under it, and the "stairs" ground 469 on the tile above it.
PLATEAU_EDGE = dict(N=1100, E=1101, S=1102, W=1103, dNW=1104, dNE=1105, dSE=1106, dSW=1107,
                    iNW=1108, iNE=1109, iSE=1110, iSW=1111)
RAMP_DOWN_TILE = 469
RAMPS = {  # facing (the side the hill is on): (ramp item, foot piece, foot offset dy, rock face under the ramp)
    "n": (1956, 1957, 1, 4445),
    "s": (1954, 1955, -1, 4447),
}
TILE_PZ = 0x0001
TILE_NOPVP = 0x0004


class Map:
    def __init__(self, seed=7):
        self.ground = {}  # (x,y,z) -> id
        self.items = {}  # (x,y,z) -> [(id, attrs bytes)]
        self.flags = {}  # (x,y,z) -> int
        self.house = {}  # (x,y,z) -> house id
        self.houses = {}  # id -> dict
        self.towns = []  # (id, name, (x,y,z))
        self.monsters = []  # (name, (x,y,z), radius, count, interval)
        self.npcs = []  # (name, (x,y,z))
        self.points = {}  # name -> (x,y,z)
        self.road_tiles = set()  # every tile a road or trail was laid on
        self.zones = []  # (tier, x1, y1, x2, y2, z or None for all levels); later entries win
        self.rng = random.Random(seed)
        self.buildings = []  # dict(rect=(x0, y0, w, h), z, style, top, roof): every building, for roofs and storeys
        self.wall_runs = []  # (x0, y0, w, h, z, style, gaps): every rectangle Map.walls laid, its gaps meant to be open
                             # (doorways, archways): tools/wall_check.py checks the walls stayed whole (Jay, 2026-12-22)
        self.hilltops = set()  # (x, y, z) walkable hill-top tiles (edge pieces added by edge_grounds)
        self.ramp_tiles = {}  # (x, y, z) -> rock face piece that goes under the ramp instead of a blocking one
        self.house_info = {}  # house id -> dict(tier=, portals=[(x, y, z)], tour=(x, y, z)): HouseInfo in world_points.lua

    # -- basic painting
    def pick(self, key):
        v = ID[key]
        return self.rng.choice(v) if isinstance(v, list) else v

    def fill(self, x0, y0, w, h, z, key):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.ground[(x, y, z)] = self.pick(key)

    def put(self, x, y, z, iid, attrs=b""):
        if (x, y, z) not in self.ground and z >= 7:
            raise ValueError(f"item {iid} at {(x, y, z)} has no ground")   # above ground level, items may hang in the air
        self.items.setdefault((x, y, z), []).append((iid, attrs))

    def clear_items(self, x, y, z):
        self.items.pop((x, y, z), None)

    def flag(self, x0, y0, w, h, z, f):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.flags[(x, y, z)] = self.flags.get((x, y, z), 0) | f

    def blocked(self, x, y, z):
        return any(i in (ID["wall_v"], ID["wall_h"], ID["wall_c"], ID["wall_p"]) or i in WALL_IDS or i in ID["tree"] or i in ID["boulder"]
                   for i, _ in self.items.get((x, y, z), []))

    # -- structures
    def walls(self, x0, y0, w, h, z, gaps=(), style="brick", windows=False, doors=False):
        """Rectangle outline of wall in a family (FAMILIES). gaps = set of (x,y) left open (doorways); with doors=True an
        open door is set in each gap. windows=True swaps some plain pieces for window pieces.

        Corner pieces follow the hand-made maps (counted in Canary's own map, 2026-11-11): top-left = the post,
        top-right = horizontal, bottom-left = vertical, bottom-right = the L-shaped corner piece.
        """
        f = FAMILIES[style]
        gaps = set(gaps)
        x1, y1 = x0 + w - 1, y0 + h - 1
        self.wall_runs.append((x0, y0, w, h, z, style, frozenset(gaps)))

        def near_gap(x, y):
            return any(abs(x - gx) <= 1 and abs(y - gy) <= 1 for gx, gy in gaps)

        def place(x, y, piece, door):
            if (x, y) in gaps:
                if doors:
                    self.put(x, y, z, door)
                return
            self.put(x, y, z, piece)

        for x in range(x0, x1 + 1):
            for y in (y0, y1):
                if y == y0 and x == x0:
                    piece = f["pole"]
                elif y == y1 and x == x0:
                    piece = f["v"]
                elif y == y1 and x == x1:
                    piece = f["corner"]
                elif windows and f["wh"] and 2 <= x - x0 <= w - 3 and (x - x0) % 4 == 2 and not near_gap(x, y):
                    piece = f["wh"]
                else:
                    piece = f["h"]
                place(x, y, piece, f["door_h"])
        for y in range(y0 + 1, y1):
            for x in (x0, x1):
                piece = f["v"]
                if windows and f["wv"] and 2 <= y - y0 <= h - 3 and (y - y0) % 4 == 2 and not near_gap(x, y):
                    piece = f["wv"]
                place(x, y, piece, f["door_v"])

    def roof(self, x0, y0, w, h, z, style="red"):
        """A roof over the building whose walls are the rectangle x0, y0, w, h on level z. As in the hand-made maps the
        roof sits one level up, one tile in from the top and left walls and over the bottom and right walls (the game
        draws each higher level one tile up-left, so on screen it lines up with the tops of the walls). Edge pieces
        hang on the empty tiles around it. The game hides the roof when a player walks inside."""
        r = ROOFS[style]
        rz = z - 1
        rx0, ry0, rx1, ry1 = x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1
        for y in range(ry0, ry1 + 1):
            for x in range(rx0, rx1 + 1):
                if (x, y, rz) not in self.ground:
                    here = self.items.get((x, y, rz), [])
                    self.ground[(x, y, rz)] = r["g"]
                    self.flags[(x, y, rz)] = self.flags.get((x, y, z), 0)
                    self.clear_items(x, y, rz)     # a neighbouring wing's roof edge hung here (Map.house_annex)
                    if any(i in WALL_IDS for i, _a in here):     # a taller part's upstairs wall stands here: it stays, on
                        self.items[(x, y, rz)] = [t for t in here if t[0] not in ROOF_IDS]     # the roof (Fleecegate and
                                                                 # the Heartkeep's top hall lost theirs, 2026-12-23)
        inside = lambda x, y: rx0 <= x <= rx1 and ry0 <= y <= ry1
        for y in range(ry0 - 1, ry1 + 2):
            for x in range(rx0 - 1, rx1 + 2):
                if inside(x, y) or (x, y, rz) in self.ground or \
                        any(i in WALL_IDS for i, _a in self.items.get((x, y, rz), [])):
                    continue
                n, s_, e, w_ = inside(x, y - 1), inside(x, y + 1), inside(x + 1, y), inside(x - 1, y)
                key = ("N" if n else "S" if s_ else "") + ("E" if e else "W" if w_ else "")
                if len(key) == 2:      # beside a straight edge, never two at once for a rectangle
                    key = key[0]
                if not key:
                    key = ("N" if inside(x, y - 1) or inside(x - 1, y - 1) or inside(x + 1, y - 1) else "S") +                           ("W" if inside(x - 1, y - 1) or inside(x - 1, y + 1) else "E")
                self.put(x, y, rz, r[key])
        return True

    def storey(self, x0, y0, w, h, z, floor="wood", style="brick", windows=True):
        """An upper storey on level z over the building whose walls are x0, y0, w, h one level below: the same wall
        rectangle, standing in the air on its top and left side (as the hand-made maps do), with a floor inside."""
        for y in range(y0 + 1, y0 + h):
            for x in range(x0 + 1, x0 + w):
                if self.ground.get((x, y, z)) in (STAIRS_DOWN, STAIRS_DOWN_SURFACE, TRAPDOOR):
                    continue                  # a stairwell or trapdoor already opened from below stays open
                self.ground[(x, y, z)] = self.pick(floor)
                self.clear_items(x, y, z)
        self.walls(x0, y0, w, h, z, style=style, windows=windows)
        self.flag(x0 + 1, y0 + 1, w - 1, h - 1, z, TILE_PZ)
        for b in self.buildings:
            if b["rect"] == (x0, y0, w, h) and b["z"] > z:
                b["top"] = min(b["top"], z)

    def stairs(self, x, y, z, floor="wood", name=None):
        """Stairs up from level z: step on (x, y, z) to arrive at (x, y - 1, z - 1); the stair tile above at (x, y, z - 1)
        takes you back down to (x, y + 1, z). Both landings must stay clear."""
        if name:
            self.points["stairs_" + name] = (x, y, z)
        self.clear_items(x, y, z)
        self.put(x, y, z, STAIRS_UP)
        self.ground[(x, y, z - 1)] = STAIRS_DOWN_SURFACE if z - 1 == 7 else STAIRS_DOWN
        self.clear_items(x, y, z - 1)
        if (x, y - 1, z - 1) not in self.ground:
            self.ground[(x, y - 1, z - 1)] = self.pick(floor)

    def hill(self, cells, z, ground="grass"):
        """A hill top on level z over the tiles `cells` [(x, y)]: mountain ground under every tile at z + 1, walkable ground
        on top. The way up is Map.ramp (or Map.stairs). Edge pieces and rock faces come from edge_grounds."""
        for (x, y) in cells:
            self.ground[(x, y, z + 1)] = MOUNTAIN
            self.clear_items(x, y, z + 1)
            self.ground[(x, y, z)] = self.pick(ground)
            self.clear_items(x, y, z)
            self.hilltops.add((x, y, z))

    def ramp(self, x, y, z, facing="n", width=2, name=None):
        """An outdoor ramp up a hill from level z, `width` tiles wide starting at x. facing "n": the hill top is north of the
        ramp; walk onto (x, y, z) to arrive at (x, y - 1, z - 1), and walk onto (x, y, z - 1) from the hill to come back
        down to (x, y + 1, z). facing "s" is the same turned round. The tile before the ramp holds its foot piece and must
        stay walkable; the hill (Map.hill) must already be there."""
        item, foot, fdy, face = RAMPS[facing]
        top_dy = -1 if facing == "n" else 1
        if name:
            self.points["ramp_" + name] = (x, y, z)
        for i in range(width):
            tx = x + i
            if (tx, y + top_dy, z - 1) not in self.hilltops:
                raise ValueError(f"ramp at {(tx, y, z)}: no hill top at {(tx, y + top_dy, z - 1)}")
            self.clear_items(tx, y, z)
            self.put(tx, y, z, item)
            self.ramp_tiles[(tx, y, z)] = face
            self.clear_items(tx, y + fdy, z)
            self.put(tx, y + fdy, z, foot)
            self.ground[(tx, y, z - 1)] = RAMP_DOWN_TILE
            self.clear_items(tx, y, z - 1)

    def ladder(self, x, y, z, floor="wood", name=None):
        """A ladder up from level z (use it to climb, arriving beside the trapdoor); the trapdoor above at
        (x, y, z - 1) takes you back down."""
        if name:
            self.points["ladder_" + name] = (x, y, z)
        self.clear_items(x, y, z)
        self.put(x, y, z, LADDER)
        self.ground[(x, y, z - 1)] = TRAPDOOR
        self.clear_items(x, y, z - 1)

    def building(self, x0, y0, w, h, z, floor="wood", door_side="s", pz=True, style="brick", windows=True, doors=False, door=None,
                 extra_gaps=()):
        # as in the hand-made maps, the top row and the left-hand column of walls stand on the OUTSIDE ground and the
        # bottom row and right-hand column on the floor (otherwise a little triangle of floor shows past the corners)
        outside = {(xx, y0): self.ground.get((xx, y0, z)) for xx in range(x0, x0 + w)}
        outside.update({(x0, yy): self.ground.get((x0, yy, z)) for yy in range(y0, y0 + h)})
        self.fill(x0, y0, w, h, z, floor)
        for (xx, yy), g in outside.items():
            if g is not None and g not in (4597, 4609, 4610):
                self.ground[(xx, yy, z)] = g
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                self.clear_items(xx, yy, z)  # nothing the plain grew may stand inside a building
        if door is None and door_side == "s":
            door = (x0 + w // 2, y0 + h - 1)
        elif door is None and door_side == "n":
            door = (x0 + w // 2, y0)
        elif door is None and door_side == "e":
            door = (x0 + w - 1, y0 + h // 2)
        elif door is None and door_side == "w":
            door = (x0, y0 + h // 2)
        # door_side None and no door: a hall with no main door, only the extra open archways (the Hearth)
        if door is not None:
            self.ground[(door[0], door[1], z)] = self.pick(floor)   # the doorway shows the floor, not the street
        # an open door is thinner than a wall piece, so the wall tile before it (above a west door, left of a north
        # door) shows a corner of its ground: give it the floor too
        if door is not None and door_side == "w":
            self.ground[(door[0], door[1] - 1, z)] = self.pick(floor)
        elif door is not None and door_side == "n":
            self.ground[(door[0] - 1, door[1], z)] = self.pick(floor)
        # no tree, bush or rock hugging the walls or standing in front of the door
        try:
            from scenery import SCENERY
        except ImportError:
            SCENERY = set()
        ring = [(xx, yy) for xx in range(x0 - 1, x0 + w + 1) for yy in (y0 - 1, y0 + h)]
        ring += [(xx, yy) for yy in range(y0, y0 + h) for xx in (x0 - 1, x0 + w)]
        if door is not None:
            step = {"s": (0, 1), "n": (0, -1), "e": (1, 0), "w": (-1, 0)}[door_side]
            ring += [(door[0] + step[0] * k + step[1] * d, door[1] + step[1] * k + step[0] * d) for k in (1, 2) for d in (-1, 0, 1)]
        for xx, yy in ring:
            its = self.items.get((xx, yy, z))
            if its and all(i in SCENERY for i, _a in its):
                self.clear_items(xx, yy, z)
        self.walls(x0, y0, w, h, z, gaps=({door} if door is not None else set()) | set(extra_gaps), style=style, windows=windows,
                   doors=doors)
        self.buildings.append(dict(rect=(x0, y0, w, h), z=z, style=style, top=z, roof=ROOF_FOR.get(style, "red")))
        if pz:
            self.flag(x0, y0, w, h, z, TILE_PZ)
        return door

    def house_building(self, hid, name, x0, y0, w, h, z, town, rent, door_side="s", style="brick", floor="wood", storeys=1,
                       stair_spots=None):
        door = self.building(x0, y0, w, h, z, floor=floor, door_side=door_side, style=style, doors=True)
        tiles = []
        for y in range(y0 + 1, y0 + h - 1):
            for x in range(x0 + 1, x0 + w - 1):
                self.house[(x, y, z)] = hid
                tiles.append((x, y, z))
        for k in range(1, storeys):           # upstairs, reached by stairs; part of the house (estates have up to 3 levels)
            self.storey(x0, y0, w, h, z - k, floor=floor, style=style)
            # the first flight in the back right corner, away from the door (a north door puts it at the south end);
            # the next flight in the back left corner, so the landings never meet
            sx = x0 + w - 2 if k % 2 == 1 else x0 + 2
            sy = y0 + h - 3 if door_side == "n" else y0 + 2
            if stair_spots:                    # a house plan that puts its stairs where its rooms want them (maps/estates.py)
                sx, sy = stair_spots[k - 1]
            self.stairs(sx, sy, z - k + 1, floor=floor, name=f"house_{hid}" + ("" if k == 1 else f"_{k}"))
            for y in range(y0 + 1, y0 + h - 1):
                for x in range(x0 + 1, x0 + w - 1):
                    if (x, y, z - k) in self.ground:
                        self.house[(x, y, z - k)] = hid
                        tiles.append((x, y, z - k))
        # the doorway is part of the house, so "!buyhouse" works when you stand outside and face it
        self.house[(door[0], door[1], z)] = hid
        tiles.append((door[0], door[1], z))
        entry = {"s": (door[0], door[1] + 1), "n": (door[0], door[1] - 1), "e": (door[0] + 1, door[1]), "w": (door[0] - 1, door[1])}[door_side]
        self.houses[hid] = {"name": name, "town": town, "rent": rent, "entry": (entry[0], entry[1], z), "size": len(tiles)}
        self.houses[hid]["rect"], self.houses[hid]["door"] = (x0, y0, w, h, z), (door[0], door[1], z)

    def house_annex(self, hid, side, length, beyond, align, style="brick", floor="wood", furnish=None):
        """A wing on a house built by house_building (N3, Q69: "every house is the same square box"): a smaller
        building on its `side` ("n", "s", "e", "w", never the door's), `length` tiles along that wall, reaching `beyond`
        tiles past it, at the start ("a"), end ("b") or middle ("c") of the wall. The two share the wall line, which is
        opened between them, so the house becomes an L or a T with one roof outline; the wing is part of the house.
        Map.finish's wall passes fit the pieces where the walls meet."""
        x0, y0, w, h, z = self.houses[hid]["rect"]
        along = w if side in ("n", "s") else h
        off = {"a": 0, "b": along - length, "c": (along - length) // 2}[align]
        if side == "n":
            ax, ay, aw, ah = x0 + off, y0 - beyond, length, beyond + 1
            seam = [(ax + i, y0) for i in range(1, length - 1)]
        elif side == "s":
            ax, ay, aw, ah = x0 + off, y0 + h - 1, length, beyond + 1
            seam = [(ax + i, ay) for i in range(1, length - 1)]
        elif side == "w":
            ax, ay, aw, ah = x0 - beyond, y0 + off, beyond + 1, length
            seam = [(x0, ay + i) for i in range(1, length - 1)]
        else:
            ax, ay, aw, ah = x0 + w - 1, y0 + off, beyond + 1, length
            seam = [(ax, ay + i) for i in range(1, length - 1)]
        keep = {(x, yy): list(self.items.get((x, yy, z), [])) for x in range(x0, x0 + w) for yy in range(y0, y0 + h)
                if not (x in (x0, x0 + w - 1) or yy in (y0, y0 + h - 1))}
        self.building(ax, ay, aw, ah, z, floor=floor, door_side=None, style=style)
        for (x, yy), its in keep.items():                    # the main room's furniture stays where it was
            if (x, yy, z) in self.items or its:
                self.items[(x, yy, z)] = its
        for x, yy in seam:
            self.clear_items(x, yy, z)
            self.ground[(x, yy, z)] = self.pick(floor)
        tiles = [(x, yy) for x in range(ax + 1, ax + aw - 1) for yy in range(ay + 1, ay + ah - 1)] + seam
        for x, yy in tiles:
            self.house[(x, yy, z)] = hid
        self.houses[hid]["size"] += len(set(tiles))
        self.houses[hid].setdefault("annex", []).append((ax, ay, aw, ah, z))
        if furnish:                                          # one fixed piece against the wing's far wall
            far = {"n": (ax + aw // 2, ay + 1), "s": (ax + aw // 2, ay + ah - 2),
                   "w": (ax + 1, ay + ah // 2), "e": (ax + aw - 2, ay + ah // 2)}[side]
            if not self.items.get(far + (z,)):
                self.put(far[0], far[1], z, furnish)
        return (ax, ay, aw, ah)

    def scatter(self, x0, y0, w, h, z, key, density, avoid=None):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                p = (x, y, z)
                if p in self.ground and p not in self.items and self.rng.random() < density:
                    if avoid and avoid(x, y):
                        continue
                    self.put(x, y, z, self.pick(key))

    def road(self, a, b, z, width=3, key="dirt", wind=True):
        """A road from a to b: first along x, then along y. Long stretches wind a little (zero wobble at both ends, so
        junctions meet). Where it crosses water the road becomes a wooden bridge."""
        import math
        (x1, y1), (x2, y2) = a, b

        def lay(x, y):
            for d in range(width):
                for e in range(width):
                    pass
            p = (x, y, z)
            if any(i in WALL_IDS for i, _a in self.items.get(p, [])):
                return                      # a road never eats a building's wall or door
            if p in self.ground:
                if self.ground[p] != 408:       # a road laid over a bridge keeps the bridge (map review M6)
                    self.ground[p] = 408 if self.ground[p] in (4597, 4609, 4610) else self.pick(key)
                self.clear_items(*p)
                self.road_tiles.add(p)

        def wob(length, t, seed):
            if not wind or length < 16:                   # MW6 (review F9): shorter roads wind too
                return 0
            amp = min(4.0, length / 12.0)
            return int(round(amp * math.sin(math.pi * t) * math.sin((2 + seed % 3) * math.pi * t)))

        n = abs(x2 - x1)
        for i in range(n + 1):
            x = min(x1, x2) + i
            off = wob(n, i / max(n, 1), x1 + y1)
            for d in range(width):
                lay(x, y1 + d - width // 2 + off)
        n = abs(y2 - y1)
        for i in range(n + 1):
            y = min(y1, y2) + i
            off = wob(n, i / max(n, 1), x2 + y2)
            for d in range(width):
                lay(x2 + d - width // 2 + off, y)
        if wind and x1 != x2 and y1 != y2:              # MW6: a rounded bend instead of a square corner
            sx, sy = (1 if x1 < x2 else -1), (1 if y2 > y1 else -1)
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if i * i + j * j <= 5:
                        lay(x2 - sx * abs(i) + (0 if i else 0), y1 + sy * abs(j))

    def zone(self, tier, x, y, w, h, z=None):
        self.zones.append((tier, x, y, x + w - 1, y + h - 1, z))

    def teleport(self, src, dst, name=None):
        attrs = bytes([8]) + struct.pack("<HHB", *dst)
        self.put(*src, ID["teleport"], attrs)
        if name:
            self.points[name] = src

    def sign(self, x, y, z, text):
        self.put(x, y, z, ID["sign"], bytes([6]) + otf.pstr(text))

    def depot(self, x, y, z, town, locker=None):
        self.put(x, y, z, locker or ID["locker"], bytes([10]) + struct.pack("<H", town))  # OTBM_ATTR_DEPOT_ID = 10

    # depot booths as in every Tibia depot (learned from Canary's hand-made map): a row of counters, a locker standing on
    # every other counter, and two-tile wooden railings between the lockers, so each player gets a little booth to stand
    # in. Players drop items on the counters to trade across them. face = the side the player stands on.
    BOOTH = {"s": (3499, 2321, 5315, (0, 1)), "n": (3497, 2321, 5315, (0, -1)),
             "e": (3498, 2317, 5314, (1, 0)), "w": (3500, 2320, 5314, (-1, 0))}

    def depot_booths(self, x0, y0, n, z, town, face="s", depth=2, switch=10145):
        """n booths in a row starting with the first locker at (x0, y0); railings sit before, between and after them.
        The tile in front of each locker is a depot switch (red 10145; also 452 wooden, 431 stone): it lights up when you step on it
        and tells you what your depot holds. Keep depth at 2 so nobody can be pushed out of a booth."""
        locker, counter, rail, (fx, fy) = self.BOOTH[face]
        ax, ay = (0, 1) if fx else (1, 0)                       # along the row
        for i in range(2 * n + 1):
            x, y = x0 + (i - 1) * ax, y0 + (i - 1) * ay
            self.put(x, y, z, counter)
            if i % 2:
                self.depot(x, y, z, town, locker)
                if switch:
                    self.ground[(x + fx, y + fy, z)] = switch
                continue
            for d in range(1, depth + 1):
                self.put(x + d * fx, y + d * fy, z, rail)

    def autowall(self, tiles, z, style="stone"):
        """Lay wall on every (x, y) in tiles, each piece chosen from which neighbours are wall too, by the rules the
        hand-made maps follow (counted in Canary's own map): wall to the north and west = the L corner; only east and
        south = the post; otherwise vertical runs use the vertical piece and horizontal runs the horizontal one."""
        f = FAMILIES[style]
        t = set(tiles)
        for x, y in t:
            n, e, s, w = (x, y - 1) in t, (x + 1, y) in t, (x, y + 1) in t, (x - 1, y) in t
            if n and w:
                piece = f["corner"]
            elif e and s and not n:
                piece = f["pole"] if not w else f["h"]
            elif n:
                piece = f["v"]
            elif w or e:
                piece = f["h"]
            elif s:
                piece = f["v"]
            else:
                piece = f["pole"]
            self.put(x, y, z, piece)

    def maze(self, x0, y0, cells_w, cells_h, z, floor="stonefloor", seed=1, style="stone"):
        """Perfect maze with 2-tile corridors. Returns (entry, exit) tile positions."""
        rng = random.Random(seed)
        W, H = cells_w * 3 + 1, cells_h * 3 + 1
        self.fill(x0, y0, W, H, z, floor)
        for y in range(y0, y0 + H):
            for x in range(x0, x0 + W):
                self.clear_items(x, y, z)  # nothing the plain grew may stand in the corridors
        open_ = set()
        for cy in range(cells_h):
            for cx in range(cells_w):
                for dy in (1, 2):
                    for dx in (1, 2):
                        open_.add((cx * 3 + dx, cy * 3 + dy))
        seen = {(0, 0)}
        stack = [(0, 0)]
        while stack:
            cx, cy = stack[-1]
            nbrs = [(cx + dx, cy + dy, dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= cx + dx < cells_w and 0 <= cy + dy < cells_h and (cx + dx, cy + dy) not in seen]
            if not nbrs:
                stack.pop(); continue
            nx, ny, dx, dy = rng.choice(nbrs)
            # knock down the wall between (cx,cy) and (nx,ny)
            if dx:
                wx = (max(cx, nx)) * 3
                open_.update({(wx, cy * 3 + 1), (wx, cy * 3 + 2)})
            else:
                wy = (max(cy, ny)) * 3
                open_.update({(cx * 3 + 1, wy), (cx * 3 + 2, wy)})
            seen.add((nx, ny)); stack.append((nx, ny))
        self.autowall([(x0 + x, y0 + y) for y in range(H) for x in range(W) if (x, y) not in open_], z, style)
        entry = (x0 + 1, y0 + 1, z)
        exit_ = (x0 + W - 3, y0 + H - 3, z)
        return entry, exit_

    def complete_objects(self):
        """Big objects (2x2 boulders, fountains, benches, beds, stalls...) are made of several pieces on neighbouring
        tiles. Every piece placed anywhere gets its other pieces added (tools/object_parts.json, learned from a
        hand-made map). If an object does not fit (a wall, a road, water or something solid in the way) the piece is
        removed instead: never half an object. Runs automatically before the map is written."""
        import json
        path = Path(__file__).resolve().parent / "object_parts.json"
        if not path.exists():
            return 0
        parts = {int(k): v for k, v in json.loads(path.read_text())["parts"].items()}
        soft = set(ID["flowers"]) | {102, 6225, 6226, 6227, 6228, 6229, 6230, 3656, 3737, 3751, 3754}
        kind = {}
        for key, v in ID.items():                      # ground variants of one kind (all the grasses, all the dirts...)
            for gid in (v if isinstance(v, list) else [v]):
                kind.setdefault(gid, key)
        for gid in (4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522, 106):
            kind[gid] = "grass"
        removed = 0
        for _ in range(4):
            changed = False
            for p in list(self.items):
                for iid, _a in list(self.items.get(p, [])):
                    if iid not in parts:
                        continue
                    x, y, z = p
                    g0 = self.ground.get(p)
                    need, fits = [], True
                    for dx, dy, piece in parts[iid]:
                        q = (x + dx, y + dy, z)
                        here = [i for i, _b in self.items.get(q, [])]
                        if piece in here:
                            continue
                        g = self.ground.get(q)
                        same_ground = g is not None and (g == g0 or kind.get(g, g) == kind.get(g0, g0))
                        if not same_ground or any(i not in soft for i in here) or self.house.get(q) != self.house.get(p):
                            fits = False
                            break
                        need.append((q, piece))
                    if not fits:
                        self.items[p] = [t for t in self.items[p] if t[0] != iid]
                        if not self.items[p]:
                            del self.items[p]
                        removed += 1
                        changed = True
                    elif need:
                        for q, piece in need:
                            self.clear_items(*q)
                            self.put(*q, piece)
                        changed = True
            if not changed:
                break
        return removed

    # ---------------------------------------------------------------- output
    def edge_grounds(self):
        """Soft edges where grounds meet, the way the hand-made maps do it (tools/ground_edges.json, learned by
        tools/learn_ground_edges.py): grass spills over the edge of dirt, mud, gravel, sand, roads and paving next to it,
        and every bit of land next to water gets a shoreline. Indoor floors, bridges and walls are left alone."""
        import json
        path = Path(__file__).resolve().parent / "ground_edges.json"
        if not path.exists():
            return
        sets = json.loads(path.read_text())
        grass = set(ID["grass"]) | set(ID["dark_grass"])
        water = set(ID["water"]) | set(range(4597, 4626))
        under_grass = {g for k in ("dirt", "mud", "gravel", "sand", "cobble", "pave", "earth", "rocksoil", "dried", "swamp", "deepswamp")
                       for g in ID[k]}
        under_grass |= {430, 436, 6388}          # HL1: Floor 2's town stones and scorched earth (on no other floor by grass)
        under_grass |= set(range(7062, 7067)) | set(range(20374, 20380))   # dark rock and stone slabs (maps/ground_dressing.py)
        no_shore = {408, 409} | water            # bridges, marble and water itself never get a shoreline
        # tidy the coastline first: a bit of land almost surrounded by water becomes water, a lone water tile becomes
        # land (shorelines cannot be drawn around single-tile islands and puddles)
        for _ in range(2):
            flips = []
            for (x, y, z), g in self.ground.items():
                if (x, y, z) in self.items and g not in water:
                    continue
                nbs = [self.ground.get((x + dx, y + dy, z)) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                wet = sum(1 for n in nbs if n in water)
                if g not in water and g not in (408, 409) and wet >= 6 and (x, y, z) not in self.house:
                    flips.append(((x, y, z), ID["water"][0]))
                elif g in water and wet <= 2:
                    dry = collections.Counter(n for n in nbs if n is not None and n not in water)
                    if dry:
                        flips.append(((x, y, z), dry.most_common(1)[0][0]))
            for q, ng in flips:
                self.ground[q] = ng
        d8 = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0), "NW": (-1, -1), "NE": (1, -1), "SE": (1, 1), "SW": (-1, 1)}
        adj = {"NW": ("N", "W"), "NE": ("N", "E"), "SW": ("S", "W"), "SE": ("S", "E")}

        def pieces(nb, edge):
            out, covered = [], set()
            for c, (a, b) in adj.items():
                if a in nb and b in nb:
                    out.append(edge["i" + c])
                    covered |= {a, b}
            out += [edge[d] for d in "NESW" if d in nb and d not in covered]
            out += [edge["d" + c] for c, (a, b) in adj.items() if c in nb and a not in nb and b not in nb]
            return out

        indoors = set()                      # inside a walled rectangle: the outside ground under its own walls (the
        for x0, y0, w, h, z, _s, _g in getattr(self, "wall_runs", []):   # top row and left column) draws no grass
            indoors |= {(x, y, z) for x in range(x0 + 1, x0 + w - 1) for y in range(y0 + 1, y0 + h - 1)}   # edge on the floor
        walled = {p for p, its in self.items.items() if any(i in WALL_IDS for i, _a in its)}
        for (x, y, z), g in list(self.ground.items()):
            here = self.items.get((x, y, z), [])
            if any(i in WALL_IDS for i, _a in here) or (x, y, z) in self.house:
                continue
            add = []
            if g in under_grass:
                nb = {d for d, (dx, dy) in d8.items() if self.ground.get((x + dx, y + dy, z)) in grass and
                      not ((x, y, z) in indoors and (x + dx, y + dy, z) in walled)}
                if nb:
                    add += pieces(nb, sets["grass"])
            if g not in no_shore:
                nb = {d for d, (dx, dy) in d8.items() if self.ground.get((x + dx, y + dy, z)) in water}
                if nb:
                    add += pieces(nb, sets["water"])
            if "mountain" in sets and g not in water and g != MOUNTAIN:
                nb = {d for d, (dx, dy) in d8.items() if self.ground.get((x + dx, y + dy, z)) == MOUNTAIN}
                if nb and (x, y, z) in self.ramp_tiles:
                    add.append(self.ramp_tiles[(x, y, z)])     # the way up a hill: a rock face you can walk on
                elif nb:                     # rock faces round mountain ground: they block walking like the rock
                    add += pieces(nb, sets["mountain"])
                    if (x + 1, y, z) in self.ramp_tiles and nb == {"SE"}:
                        add.remove(sets["mountain"]["dSE"])    # beside a ramp: a corner with no cliff after it
            if (x, y, z) in self.hilltops and g != RAMP_DOWN_TILE:
                nb = {d for d, (dx, dy) in d8.items()
                      if self.ground.get((x + dx, y + dy, z)) in (None, RAMP_DOWN_TILE)}
                if nb:                       # the rim of a hill top, by the sides that look down
                    add += pieces(nb, PLATEAU_EDGE)
            if add:
                self.items[(x, y, z)] = [(i, b"") for i in add] + list(here)

    # the floors whose natural grounds get soft edges against each other (soft_edges below). Add 1 to switch it on for
    # Floor 1 too.
    SOFT_EDGE_FLOORS = {1, 2}
    # which ground lies over which, lowest first (the names are sets in tools/ground_edges.json); BARE_UNDER has no
    # edge pieces of its own, so everything else spills over it
    SOFT_ORDER = [("cave", set(range(351, 356))), ("dirt", {103}), ("dry", {970, 971, 972}),
                  ("rocksoil", set(range(4394, 4411))), ("sand", {104}), ("swamp", {4680, 4740, 4741})]
    BARE_UNDER = {280, 4584, 6388, 7356} | set(range(19271, 19278)) | set(range(7062, 7067)) | set(range(20374, 20380))

    def soft_edges(self):
        """Soft edges between the natural grounds themselves (Jay's bar for Floor 2, 2026-12-23): sand over rock soil over
        dry earth over dirt, instead of square steps. Same pieces as Canary's map (tools/ground_edges.json), all of them
        walked over. Last of all and under everything already on the tile, so no object, sign or door is affected."""
        import json
        sets = json.loads((Path(__file__).resolve().parent / "ground_edges.json").read_text())
        rank = {g: 0 for g in self.BARE_UNDER}
        for k, (_name, gids) in enumerate(self.SOFT_ORDER):
            rank.update({g: k + 1 for g in gids})
        edges = [None] + [sets[name] for name, _g in self.SOFT_ORDER]
        d8 = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0), "NW": (-1, -1), "NE": (1, -1), "SE": (1, 1), "SW": (-1, 1)}
        adj = {"NW": ("N", "W"), "NE": ("N", "E"), "SW": ("S", "W"), "SE": ("S", "E")}
        walled = {p for p, its in self.items.items() if any(i in WALL_IDS for i, _a in its)}
        laid = 0
        for (x, y, z), g in list(self.ground.items()):
            floor = 1 if x < 2000 else (x - 2000) // 400 + 2
            mine = rank.get(g)
            if floor not in self.SOFT_EDGE_FLOORS or mine is None or (x, y, z) in walled or (x, y, z) in self.house:
                continue
            over = {}
            for d, (dx, dy) in d8.items():
                q = (x + dx, y + dy, z)
                r = rank.get(self.ground.get(q), 0)
                if r > mine and q not in walled:
                    over.setdefault(r, set()).add(d)
            add = []
            for r in sorted(over):                       # the lower ground's edge first, the one on top last
                nb, e, covered = over[r], edges[r], set()
                for c, (a, b) in adj.items():
                    if a in nb and b in nb:
                        add.append(e["i" + c])
                        covered |= {a, b}
                add += [e[d] for d in "NESW" if d in nb and d not in covered]
                add += [e["d" + c] for c, (a, b) in adj.items() if c in nb and a not in nb and b not in nb]
            if add:
                self.items[(x, y, z)] = [(i, b"") for i in add] + list(self.items.get((x, y, z), []))
                laid += 1
        return laid

    HEARTH_OVEN = 2535       # QA1b: every house gets a kitchen oven, a cooking station (tools/gen_depth.py FIRES)
    HEARTH_IDS = {1996, 1997, 2002, 2003, 2113, 2535, 2536, 2537, 2538, 2539, 2540, 2541, 2542, 30965}

    def house_hearths(self):
        """QA1b: an oven in every house built by house_building (a cooking station): in an empty inside corner on the
        ground storey, never next to the door; else on any empty tile along an inside wall. Returns how many."""
        made = 0
        for hid, hs in self.houses.items():
            if "rect" not in hs or self.house_info.get(hid, {}).get("tier") == "room":   # an inn room has no oven (QA24)
                continue
            x0, y0, w, h, z = hs["rect"]
            inside = [(x, y, z) for y in range(y0 + 1, y0 + h - 1) for x in range(x0 + 1, x0 + w - 1)]
            if any(i in self.HEARTH_IDS for p in inside for i, _a in self.items.get(p, [])):
                continue
            dx, dy, _dz = hs["door"]
            corners = [(x0 + 1, y0 + 1, z), (x0 + w - 2, y0 + 1, z), (x0 + 1, y0 + h - 2, z), (x0 + w - 2, y0 + h - 2, z)]
            edge = [p for p in inside if p[0] in (x0 + 1, x0 + w - 2) or p[1] in (y0 + 1, y0 + h - 2)]
            for p in corners + edge:
                if p in self.ground and not self.items.get(p) and max(abs(p[0] - dx), abs(p[1] - dy)) > 1:
                    self.put(p[0], p[1], z, self.HEARTH_OVEN)
                    self.points[f"house_oven_{hid}"] = p
                    made += 1
                    break
        self.hearths_made = made
        return made

    def finish(self):
        """Last steps before writing: a roof on every building at ground level (over its top storey), then complete
        every multi-piece object."""
        if not getattr(self, "_finished", False):
            import cave_grounds                 # Jay, 2026-12-23: no two caves dressed alike (tools/cave_floor_check.py)
            cave_grounds.apply(self)
            import ground_dressing              # ... and no two hunting grounds dressed alike (tools/ground_alike_check.py)
            ground_dressing.apply(self)
            import house_gardens                # Q186: planters in the better houses, as many as !garden counts
            planted = house_gardens.apply(self)
            short = {h: n for h, n in planted.items() if n < house_gardens.PLANTERS[h]}
            if short:
                sys.exit(f"FAIL: houses short of their garden planters (maps/house_gardens.py): {short}")
            self.wall_grounds()                 # Jay, 2026-12-22: no square of floor past a wall corner (tools/wall_check.py)
            self.wall_doors()                   # ... no doorway left as a bare hole in a wall
            self.wall_owners()                  # ... no run that changes kind of wall part way along
            self.wall_pockets()                 # ... no square of ground boxed in between two kinds of wall
            self.wall_shapes()                  # ... no post or end piece in the middle of a run
            self.wall_joins()                   # ... every room wall joined to the wall it meets, on every storey
            self.table_runs()                   # ... no lone or end-less piece of a built-up table
            self.rugs()                         # ... every carpet a whole rectangle with all its edges
            self.fence_runs()                   # ... every small fence's corner closed, no lone piece
            self.edge_grounds()
            for b in self.buildings:
                if b["z"] == 7 and b.get("roof"):
                    x0, y0, w, h = b["rect"]
                    self.roof(x0, y0, w, h, b["top"], b["roof"])
            self.house_hearths()
            self.complete_objects()
            self.chimneys()
            self.mud_ropes()                    # 2026-12-23: no mud a rope lifts a player off (onto a roof)
            self.soft_edges()                   # ... no square steps where earth, dirt, sand, rock soil and swamp meet
            self._finished = True

    MUD, EARTH = 17238, 103

    def mud_ropes(self):
        """2026-12-23 (tools/underground_check.py, the ROPE line): the game counts mud as a rope spot
        (data/global.lua ropeSpots), so a rope used on mud lifts a player to the level above, wherever there is a tile
        to stand on round the spot: from the mud under a riverside house's corner post, onto its roof. Such mud is laid
        as earth instead. Run last, after the roofs. Returns the tiles changed."""
        import wilds
        import underground_check as UC
        block = wilds.blockers()
        changed = []
        for (x, y, z), g in list(self.ground.items()):
            if g != self.MUD:
                continue
            if any((x + dx, y + dy, z - 1) in self.ground and wilds.walkable(self, (x + dx, y + dy, z - 1), block)
                   for dx, dy in UC.UPSTAIRS_ORDER):
                self.ground[(x, y, z)] = self.EARTH
                changed.append((x, y, z))
        self.mud_lifts = changed
        return changed

    RAILINGS = {9272, 9273}  # the limestone balustrade round a roof terrace (maps/manor.py, maps/floor2_houses.py)

    def chimneys(self):
        """HB14: a chimney with its smoke on the topmost tile straight over every house-set hearth: on the roof, or, where
        the top is a roof terrace (the two manors), on the railing piece above the hearth, so the terrace walk stays
        open; where it is an open balcony floor against the storey's wall, there against the wall. Left off the map while the piece waits for Jay (make_house_set.PENDING). Returns where they went."""
        import make_house_set as HS
        self.chimney_spots, self.chimney_misses = [], []
        if not HS.piece_ready("house_chimney"):
            return []
        hearth, chimney = HS.SPARE["house_hearth"], HS.SPARE["house_chimney"]
        for (x, y, z), its in list(self.items.items()):
            if not any(i == hearth for i, _a in its):
                continue
            top = min((zz for zz in range(z) if (x, y, zz) in self.ground), default=None)
            if top is None:
                self.chimney_misses.append((x, y, z))
                continue
            here = self.items.setdefault((x, y, top), [])
            if self.ground[(x, y, top)] in ROOF_IDS:
                here.append((chimney, b""))
            elif any(i in self.RAILINGS for i, _a in here):
                here[:] = [(i, a) for i, a in here if i not in self.RAILINGS] + [(chimney, b"")]
            elif not here and any(i in WALL_IDS for i, _a in self.items.get((x, y - 1, top), [])):
                here.append((chimney, b""))     # an open balcony floor against the storey's wall (Ramsfold)
            else:
                self.chimney_misses.append((x, y, z))
                continue
            self.chimney_spots.append((x, y, top))
            self.points[f"chimney_{x}_{y}"] = (x, y, top)       # test_chimneys.lua: over a hearth, on the map
        return self.chimney_spots

    def _wall_rects(self):
        """Every tile on or inside a rectangle Map.walls laid, by level."""
        out = set()
        for x0, y0, w, h, z, _s, _g in getattr(self, "wall_runs", []):
            out |= {(x, y, z) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        return out

    def wall_grounds(self):
        """The top row and left column of a building stand on the outside ground (Map.building keeps it when it is
        laid); ground painted round a building afterwards (a yard, a lane, grass over a plot) leaves the floor under
        them, which shows as a square of floor past the wall, worst at the top-right corner (Jay, 2026-12-22: "a tile
        that didnt match"). Give each such tile the ground just outside it."""
        rects = self._wall_rects()
        walled = {p for p, its in self.items.items() if any(i in WALL_IDS for i, _a in its)}
        for x0, y0, w, h, z, _s, gaps in getattr(self, "wall_runs", []):
            x1, y1 = x0 + w - 1, y0 + h - 1
            floor = self.ground.get((x0 + w // 2, y0 + h // 2, z))
            near_gap = {(gx + a, gy + b) for gx, gy in gaps for a in (-1, 0, 1) for b in (-1, 0, 1)}
            for (x, y), (ox, oy) in WALL_EDGE(x0, y0, x1, y1):
                p, o = (x, y, z), (ox, oy, z)
                if (x, y) in near_gap or floor is None or p not in self.ground or o not in self.ground or p in self.house:
                    continue
                if o in rects or o in walled:
                    continue
                if self.ground[p] == floor and self.ground[o] != floor:
                    self.ground[p] = self.ground[o]

    def wall_doors(self):
        """A one-tile opening left in the wall of a small building (a shed, a workshop, a lean-to) gets the family's
        own open door: a bare gap reads as a missing piece (Jay, 2026-12-22). Halls over 16 tiles keep open archways."""
        for x0, y0, w, h, z, style, gaps in getattr(self, "wall_runs", []):
            if w > 16 or h > 16:
                continue
            f = FAMILIES[style]
            for gx, gy in gaps:
                if (gx + 1, gy) in gaps or (gx - 1, gy) in gaps or (gx, gy + 1) in gaps or (gx, gy - 1) in gaps:
                    continue                                    # a double opening is an archway
                p = (gx, gy, z)
                if p not in self.ground or self.items.get(p):
                    continue
                self.put(gx, gy, z, f["door_h"] if gy in (y0, y0 + h - 1) else f["door_v"])

    def wall_owners(self):
        """A building's wall tile that another kind of wall was laid over (the stepped town wall over a house's corner)
        while the building's own wall runs straight on from it: the run changes kind part way, with no join (Jay,
        2026-12-22). The tile takes the building's own piece back, chosen as Map.walls chooses it."""
        kind = {i: fam for fam, f in FAMILIES.items() for i in f.values() if i}
        for b in self.buildings:
            x0, y0, w, h = b["rect"]
            z, style = b["z"], b["style"]
            if style not in FAMILIES:
                continue
            f = FAMILIES[style]
            x1, y1 = x0 + w - 1, y0 + h - 1
            rim = {(x, y) for x in range(x0, x1 + 1) for y in (y0, y1)} | {(x, y) for y in range(y0, y1 + 1) for x in (x0, x1)}
            for x, y in rim:
                p = (x, y, z)
                its = self.items.get(p, [])
                fams = {kind[i] for i, _a in its if i in kind}
                if not fams or style in fams:
                    continue
                own = [q for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if q in rim and
                       any(kind.get(i) == style for i, _a in self.items.get((q[0], q[1], z), []))]
                if not own:
                    continue
                piece = (f["pole"] if (x, y) == (x0, y0) else f["v"] if (x, y) == (x0, y1) else f["corner"] if (x, y) == (x1, y1)
                         else f["h"] if y in (y0, y1) else f["v"])
                self.items[p] = [(piece, b"")] + [(i, a) for i, a in its if i not in kind]

    def pocket_family(self, p, fam_at, outdoors):
        """The kind of wall to close p with when p is a single square of outside ground walled in on three sides by
        two kinds of wall and opening onto wider ground (not the end of a one-tile alley, which is a lane), else None."""
        x, y, z = p
        sides = {(dx, dy): fam_at.get((x + dx, y + dy, z)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        ring = [f for f in sides.values() if f]
        if len(ring) != 3 or len(set(ring)) < 2:
            return None
        (ox, oy), = [d for d, f in sides.items() if not f]
        q = (x + ox, y + oy, z)
        if not outdoors(q):
            return None
        if (q[0] + oy, q[1] + ox, z) in fam_at and (q[0] - oy, q[1] - ox, z) in fam_at:
            return None                                          # a lane between two walls goes on: not a pocket
        return max(set(ring), key=ring.count)

    def wall_pockets(self):
        """A single square of outside ground walled in on three sides by two kinds of wall (a building against the
        stepped town wall) is a corner nobody can use and reads as a stray square of grass between the walls (Jay,
        2026-12-22). It takes the wall of the kind most round it; a dead end carries no way through, so no path is cut.
        Map.wall_shapes then fits each piece to its neighbours."""
        kind = {i: fam for fam, f in FAMILIES.items() for i in f.values() if i}
        rects = self._wall_rects()
        keep = {tuple(v[:3]) for v in self.points.values() if isinstance(v, tuple) and len(v) >= 3}
        fam_at = {}
        for p, its in self.items.items():
            for i, _a in its:
                if i in kind:
                    fam_at[p] = kind[i]
                    break

        def outdoors(q):
            return q in self.ground and q not in rects and q not in fam_at

        cand = {(x + a, y + b, z) for (x, y, z) in fam_at for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        for p in sorted(cand):
            if not outdoors(p) or self.items.get(p) or p in self.house or p in keep or p in self.road_tiles:
                continue
            fam = self.pocket_family(p, fam_at, outdoors)
            if fam:
                self.put(*p, FAMILIES[fam]["v"])
                fam_at[p] = fam

    def wall_shapes(self):
        """Every wall piece whose shape does not fit its neighbours is chosen again from its family (FAMILIES): a
        post in the middle of a run (a room's corner laid over an outer wall), a horizontal piece in a vertical run
        or the other way round, an L corner with nothing to join (tools/wall_check.py SHAPE)."""
        kind = {}
        for fam, f in FAMILIES.items():
            for k in ("v", "h", "pole", "corner", "wh", "wv", "door_h", "door_v"):
                if f.get(k):
                    kind.setdefault(f[k], (fam, k))
        walls = {}
        for p, its in self.items.items():
            for i, _a in its:
                if i in kind:
                    walls[p] = (i, kind[i])
                    break
        for (x, y, z), (iid, (fam, k)) in walls.items():
            n, e, s, w = ((x, y - 1, z) in walls, (x + 1, y, z) in walls, (x, y + 1, z) in walls, (x - 1, y, z) in walls)
            f = FAMILIES[fam]
            new = None
            if k == "pole" and e and w and not (n or s):
                new = f["h"]
            elif k == "pole" and n and s and not (e or w):
                new = f["v"]
            elif k in ("h", "wh") and (n or s) and not (e or w):
                new = f["v"]
            elif k in ("v", "wv") and (e or w) and not (n or s):
                new = f["h"]
            elif k == "corner" and not (n or w):
                new = f["h"] if e else f["v"] if s else f["pole"]
            if new:
                self.items[(x, y, z)] = [(new if i == iid else i, a) for i, a in self.items[(x, y, z)]]

    JOIN_H, JOIN_V = {"h", "wh", "door_h", "pole"}, {"v", "wv", "door_v", "pole"}

    @staticmethod
    def join_piece(kind, north, west):
        """The piece a wall tile needs where another wall run ends against it (Jay, 2026-12-22: room walls that "arent
        finished"). Every piece joins towards its north and west (top-left = post, bottom-right = the L corner): a
        vertical piece with a horizontal run arriving from the west is the L corner (or, with nothing to the north, a
        horizontal piece: the run carries on east); a horizontal piece with a vertical run arriving from the north is the
        L corner (or a vertical piece). north and west are the (family, kind) of those neighbours or None."""
        if kind == "v" and west and west[1] in Map.JOIN_H:
            return "corner" if north else "h"
        if kind == "h" and north and north[1] in Map.JOIN_V:
            return "corner" if west else "v"
        return None

    def wall_joins(self):
        """Every T and L join between wall runs, on every level and between any two runs (a room's partition against
        the outer wall, a partition against another, an upper storey's rooms): the piece where one run ends against
        another is the joining piece (Map.join_piece), so no run stops short of the wall it meets, leaves an open
        corner or hangs its end into a doorway (tools/wall_check.py JOIN). Returns how many pieces changed."""
        kind = {}
        for fam, f in FAMILIES.items():
            for k in ("v", "h", "pole", "corner", "wh", "wv", "door_h", "door_v"):
                if f.get(k):
                    kind.setdefault(f[k], (fam, k))
        walls = {}
        for p, its in self.items.items():
            for i, _a in its:
                if i in kind:
                    walls[p] = (i, kind[i])
                    break
        changed = 0
        for (x, y, z), (iid, (fam, k)) in sorted(walls.items()):
            n, w = walls.get((x, y - 1, z)), walls.get((x - 1, y, z))
            new = self.join_piece(k, n and n[1], w and w[1])
            if new and FAMILIES[fam].get(new):
                piece = FAMILIES[fam][new]
                self.items[(x, y, z)] = [(piece if i == iid else i, a) for i, a in self.items[(x, y, z)]]
                walls[(x, y, z)] = (piece, (fam, new))
                changed += 1
        return changed

    # the pale wooden table that is built from pieces (Tibia's "table" 2322 to 2339): which neighbours each piece joins,
    # learned from Canary's hand-made map (a vertical run 2324 top, 2322 middle, 2325 bottom; a horizontal run 2326
    # west, 2323 middle, 2327 east; the four L corners). 2332 to 2339 join two tables and are left as laid.
    TABLE_PIECES = {"NS": 2322, "EW": 2323, "S": 2324, "N": 2325, "E": 2326, "W": 2327,
                    "NE": 2328, "NW": 2329, "ES": 2330, "SW": 2331}
    TABLE_JOINERS = set(range(2332, 2340))
    COUNTERS = {2317, 2318, 2320, 2321}               # Tibia's counter sections (a run, or a depot's row)
    SQUARE_TABLE = 2315                               # a real one-tile table

    def table_runs(self):
        """Jay, 2026-12-22 ("two broken counter tops"): a piece of the pale built-up table is never left alone or with
        the wrong ends. Every piece is chosen again from which neighbours are table too (Map.TABLE_PIECES); a piece with
        no neighbour (a desk was meant) becomes a real one-tile table, or, on a house tile, where the engine throws a
        movable table away, is taken out. Returns (pieces reshaped, lone pieces replaced or removed)."""
        fam = set(self.TABLE_PIECES.values()) | self.TABLE_JOINERS
        tiles = {p for p, its in self.items.items() if any(i in fam for i, _a in its)}
        reshaped = lone = 0
        for (x, y, z) in sorted(tiles):
            its = self.items[(x, y, z)]
            iid = next(i for i, _a in its if i in fam)
            if iid in self.TABLE_JOINERS:
                continue
            key = "".join(d for d, q in (("N", (x, y - 1, z)), ("E", (x + 1, y, z)), ("S", (x, y + 1, z)),
                                         ("W", (x - 1, y, z))) if q in tiles)
            if key == "":
                rest = [t for t in its if t[0] != iid]
                if (x, y, z) not in self.house:
                    rest.append((self.SQUARE_TABLE, b""))
                if rest:
                    self.items[(x, y, z)] = rest
                else:
                    del self.items[(x, y, z)]
                lone += 1
                continue
            new = self.TABLE_PIECES.get(key)
            if new and new != iid:                  # three or four neighbours: a joiner was meant; left as laid
                self.items[(x, y, z)] = [(new if i == iid else i, a) for i, a in its]
                reshaped += 1
        return reshaped, lone

    # the small wooden fence (yards, paddocks, farm plots): three pieces, joined the way the walls are, toward the
    # north and west: across, down, and the corner that closes a pen's south-east end
    FENCE_V, FENCE_H, FENCE_C = 17232, 17233, 17234

    @classmethod
    def fence_piece(cls, n, e, s, w):
        """The piece for a fence tile from which of its four neighbours are fence (None: nothing, a lone piece)."""
        if n and w and not e and not s:
            return cls.FENCE_C                      # the south-east corner: down meets across
        if (n or s) and e and not w:
            return cls.FENCE_V                      # a west corner: the post runs on and the rail starts east of it
        if e or w:
            return cls.FENCE_H
        if n or s:
            return cls.FENCE_V
        return None

    def fence_runs(self):
        """2026-12-22 (the half-object sweep after Jay's broken counters and rug): a pen's south-east corner laid as an
        across piece left a gap where the rails should meet (20 on Floor 1), a gate cut next to a corner left the
        corner floating, and two loose pieces stood in a Highrest street. Every piece is chosen again from its
        neighbours (Map.fence_piece); a piece with none is taken away. Returns (pieces reshaped, lone pieces removed)."""
        fam = {self.FENCE_V, self.FENCE_H, self.FENCE_C}
        tiles = {p for p, its in self.items.items() if any(i in fam for i, _a in its)}
        reshaped = lone = 0
        for (x, y, z) in sorted(tiles):
            its = self.items[(x, y, z)]
            iid = next(i for i, _a in its if i in fam)
            new = self.fence_piece(*(q in tiles for q in ((x, y - 1, z), (x + 1, y, z), (x, y + 1, z), (x - 1, y, z))))
            if new is None:
                rest = [t for t in its if t[0] != iid]
                if rest:
                    self.items[(x, y, z)] = rest
                else:
                    del self.items[(x, y, z)]
                lone += 1
            elif new != iid:
                self.items[(x, y, z)] = [(new if i == iid else i, a) for i, a in its]
                reshaped += 1
        return reshaped, lone

    # carpets: nine pieces each, as Canary's hand-made map lays them (base + 0..8 = the north-west corner, north edge,
    # north-east corner, west edge, middle, east edge, south-west corner, south edge, south-east corner)
    RUG_BASES = (2572, 5568, 5577, 5586, 4854)        # red, blue, green, brown, the other red
    RUG_KEYS = ("ES", "ESW", "SW", "NES", "NESW", "NSW", "NE", "NEW", "NW")
    RUG_WOVEN = 23453                                 # the woven middle the red carpets use (maps/furnish.py)

    @classmethod
    def rug_family(cls):
        fam = {b + i: b for b in cls.RUG_BASES for i in range(9)}
        fam[cls.RUG_WOVEN] = 2572
        return fam

    def rugs(self):
        """Jay, 2026-12-22 ("the rug is broken on this image"): every carpet is a whole rectangle with all its edges and
        corners, or is not there. Each patch of one carpet is split into rectangles (largest first); a strip one tile
        wide is widened by a row of free floor beside it (no item, not a wall, the same floor and house), or taken out
        if there is none; then every tile gets the piece its place in the rectangle calls for. Returns (rugs, removed
        tiles)."""
        fam = self.rug_family()
        tiles = {}
        for p, its in self.items.items():
            for i, _a in its:
                if i in fam:
                    tiles[p] = fam[i]
                    break

        def strip(p):
            self.items[p] = [t for t in self.items[p] if t[0] not in fam]
            if not self.items[p]:
                del self.items[p]
        for p in tiles:
            strip(p)
        rugs, removed = 0, 0
        todo = set(tiles)
        split = set()                                       # tiles left over from a patch that was split
        while todo:
            p0 = min(todo)
            base, z = tiles[p0], p0[2]
            comp, stack = {p0}, [p0]
            while stack:
                x, y, _z = stack.pop()
                for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z)):
                    if q in todo and q not in comp and tiles[q] == base:
                        comp.add(q); stack.append(q)
            best = None                                     # the largest rectangle inside the patch
            for (x0, y0, _z) in comp:
                for (x1, y1, _z2) in comp:
                    if x1 < x0 or y1 < y0:
                        continue
                    area = (x1 - x0 + 1) * (y1 - y0 + 1)
                    if best and area <= best[0]:
                        continue
                    if all((x, y, z) in comp for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)):
                        best = (area, x0, y0, x1, y1)
            _a, x0, y0, x1, y1 = best
            rect = {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
            todo -= rect
            if comp - rect:
                split |= comp - rect
            if p0 in split and len(rect) < 6:               # a scrap of a split patch: no rug at all
                removed += len(rect)
                continue
            touch = {q for q in comp - rect if any((q[0] + a, q[1] + b, z) in rect
                                                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
            todo -= touch                                   # what is left of a crossing runner stops a tile short of
            removed += len(touch)                           # this rug, so no two rugs butt into each other
            floor = self.ground.get((x0, y0, z))

            def free(row):
                return all(q in self.ground and not self.items.get(q) and q not in tiles and
                           self.ground[q] == floor and self.house.get(q) == self.house.get((x0, y0, z)) for q in row)
            if y0 == y1 and x1 > x0:                        # a runner one tile deep: add a row below, else above
                for yy in (y1 + 1, y0 - 1):
                    row = [(x, yy, z) for x in range(x0, x1 + 1)]
                    if free(row):
                        rect |= set(row); y0, y1 = min(y0, yy), max(y1, yy)
                        break
            elif x0 == x1 and y1 > y0:                      # one tile wide: a column east, else west
                for xx in (x1 + 1, x0 - 1):
                    col = [(xx, y, z) for y in range(y0, y1 + 1)]
                    if free(col):
                        rect |= set(col); x0, x1 = min(x0, xx), max(x1, xx)
                        break
            if x1 == x0 or y1 == y0:
                removed += len(rect)
                continue
            for (x, y, _z) in rect:
                key = "".join(d for d, ok in (("N", y > y0), ("E", x < x1), ("S", y < y1), ("W", x > x0)) if ok)
                piece = base + self.RUG_KEYS.index(key)
                if key == "NESW" and base == 2572:
                    piece = self.RUG_WOVEN                  # the red carpet's woven middle (MW3)
                self.items.setdefault((x, y, z), []).insert(0, (piece, b""))
            rugs += 1
        return rugs, removed

    def write(self, out=OUT):
        self.finish()
        out.mkdir(parents=True, exist_ok=True)
        root = otf.Node(0, struct.pack("<IHHII", 2, 65000, 65000, 3, 62))
        props = bytearray()
        for a, s in ((1, "Spirebound placeholder map (tools/mapgen.py)"), (11, "spirebound-monster.xml"),
                     (23, "spirebound-npc.xml"), (13, "spirebound-house.xml"), (24, "spirebound-zones.xml")):
            props += bytes([a]) + otf.pstr(s)
        md = root.add(otf.Node(2, bytes(props)))
        areas = {}
        for (x, y, z) in set(self.ground) | {p for p, l in self.items.items() if l}:
            areas.setdefault((x & ~0xFF, y & ~0xFF, z), []).append((x, y))
        for (ax, ay, z), tiles in sorted(areas.items()):
            area = md.add(otf.Node(4, struct.pack("<HHB", ax, ay, z)))
            for (x, y) in sorted(tiles):
                p = (x, y, z)
                hid = self.house.get(p)
                head = struct.pack("<BB", x & 0xFF, y & 0xFF)
                if hid:
                    head += struct.pack("<I", hid)
                attrs = b""
                if self.flags.get(p):
                    attrs += bytes([3]) + struct.pack("<I", self.flags[p])
                if p in self.ground:
                    attrs += bytes([9]) + struct.pack("<H", self.ground[p])
                tnode = area.add(otf.Node(14 if hid else 5, head + attrs))
                for iid, a in self.items.get(p, []):
                    tnode.add(otf.Node(6, struct.pack("<H", iid) + a))
        towns = md.add(otf.Node(12))
        for tid, name, (x, y, z) in self.towns:
            towns.add(otf.Node(13, struct.pack("<I", tid) + otf.pstr(name) + struct.pack("<HHB", x, y, z)))
        md.add(otf.Node(15))  # waypoints
        (out / "spirebound.otbm").write_bytes(otf.write_tree(b"OTBM", root))

        # spawns: one spawn block per monster group
        lines = ['<?xml version="1.0"?>', "<monsters>"]
        for name, (x, y, z), radius, count, interval in self.monsters:
            lines.append(f'\t<monster centerx="{x}" centery="{y}" centerz="{z}" radius="{radius}">')
            if isinstance(name, list):       # a mixed group with fixed places: [(monster, dx, dy, spawn seconds), ...]
                for mon, dx, dy, secs in name:
                    lines.append(f'\t\t<monster name="{mon}" x="{dx}" y="{dy}" z="{z}" spawntime="{secs}" />')
                lines.append("\t</monster>")
                continue
            for i in range(count):
                dx = (i % 3) - 1 if radius else 0
                dy = (i // 3) - 1 if radius else 0
                lines.append(f'\t\t<monster name="{name}" x="{dx}" y="{dy}" z="{z}" spawntime="{interval}" />')
            lines.append("\t</monster>")
        lines.append("</monsters>")
        (out / "spirebound-monster.xml").write_text("\n".join(lines) + "\n")

        lines = ['<?xml version="1.0"?>', "<npcs>"]
        from highrest_people import NPC_RENAMES   # HL5: Highrest's placeholder names are named people now
        for name, (x, y, z) in self.npcs:
            name = NPC_RENAMES.get(name, name)
            lines.append(f'\t<npc centerx="{x}" centery="{y}" centerz="{z}" radius="1">')
            lines.append(f'\t\t<npc name="{name}" x="0" y="0" z="{z}" spawntime="60" />')
            lines.append("\t</npc>")
        lines.append("</npcs>")
        (out / "spirebound-npc.xml").write_text("\n".join(lines) + "\n")

        lines = ['<?xml version="1.0"?>', "<houses>"]
        for hid, h in sorted(self.houses.items()):
            ex, ey, ez = h["entry"]
            lines.append(f'\t<house name="{h["name"]}" houseid="{hid}" entryx="{ex}" entryy="{ey}" entryz="{ez}" '
                         f'rent="{h["rent"]}" townid="{h["town"]}" size="{h["size"]}" clientid="{hid}" guildhall="false" beds="2" />')
        lines.append("</houses>")
        (out / "spirebound-house.xml").write_text("\n".join(lines) + "\n")
        (out / "spirebound-zones.xml").write_text('<?xml version="1.0"?>\n<zones />\n')

        lua = ["-- Generated by tools/mapgen.py. Named map positions for scripts. Do not edit by hand.", "WorldPoints = {"]
        for name, (x, y, z) in sorted(self.points.items()):
            lua.append(f'\t["{name}"] = Position({x}, {y}, {z}),')
        lua.append("}")
        lua.append("-- PvP zone tiers (DESIGN.md 6.3). Later rectangles win. z = -1 means every level.")
        lua.append("WorldZones = {")
        for tier, x1, y1, x2, y2, z in self.zones:
            lua.append(f'\t{{ tier = "{tier}", x1 = {x1}, y1 = {y1}, x2 = {x2}, y2 = {y2}, z = {-1 if z is None else z} }},')
        lua.append("}")
        # House doors as the map has them. Canary saves house tiles (doors included) in the database and puts the
        # saved door back on every start, so an older map's door would win; scripts/spirebound/house_doors.lua uses
        # this list to put the map's door back (Jay's playtest 2026-11-13: shops kept a "gate of expertise").
        door_ids = {f[k] for f in FAMILIES.values() for k in ("door_h", "door_v")}
        # Each house's tier, portal pads and tour start (lib/spirebound/house_portals.lua). Houses not listed are gold houses.
        lua.append("HouseInfo = {")
        for hid, inf in sorted(self.house_info.items()):
            pads = ", ".join("{ %d, %d, %d }" % p for p in inf.get("portals", []))
            tour = inf.get("tour")
            lua.append(f'\t[{hid}] = {{ tier = "{inf["tier"]}", portals = {{ {pads} }}'
                       + (f", tour = {{ {tour[0]}, {tour[1]}, {tour[2]} }}" if tour else "")
                       + (", door = {{ {}, {}, {} }}".format(*inf["door"]) if inf.get("door") else "")
                       + (", fixtures = { " + ", ".join("{ %d, %d, %d }" % p for p in inf["fixtures"]) + " }" if inf.get("fixtures") else "")
                       + " },")
        lua.append("}")
        lua.append("HouseDoors = {")
        for p in sorted(self.house):
            for iid, _ in self.items.get(p, []):
                if iid in door_ids:
                    lua.append(f"\t{{ {p[0]}, {p[1]}, {p[2]}, {iid} }},")
        lua.append("}")
        (LIB / "world_points.lua").write_text("\n".join(lua) + "\n")
        return out

    def preview(self, out=PREVIEWS):
        try:
            from PIL import Image
        except ImportError:
            print("preview skipped (pip install pillow)")
            return
        out.mkdir(parents=True, exist_ok=True)
        zs = sorted({z for (_, _, z) in self.ground})
        for z in zs:
            pts = [(x, y) for (x, y, zz) in self.ground if zz == z]
            x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
            x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
            img = Image.new("RGB", (x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0))
            px = img.load()
            for (x, y) in pts:
                p = (x, y, z)
                g = self.ground[p]
                col = {**{i: (70, 140, 60) for i in ID["grass"]}, **{i: (150, 110, 70) for i in ID["dirt"]},
                       **{i: (150, 150, 150) for i in ID["cobble"]}, **{i: (170, 120, 60) for i in ID["wood"]},
                       **{i: (230, 230, 230) for i in ID["marble"]}, **{i: (110, 110, 120) for i in ID["stonefloor"]},
                       **{i: (90, 70, 50) for i in ID["cavefloor"]}, **{i: (40, 80, 200) for i in ID["water"]},
                       **{i: (220, 200, 140) for i in ID["sand"]}, **{i: (150, 160, 70) for i in ID["dried"]},
                       **{i: (40, 110, 50) for i in ID["jungle"]}, **{i: (140, 135, 125) for i in ID["gravel"]},
                       **{i: (110, 80, 60) for i in ID["rocksoil"]}, **{i: (120, 90, 60) for i in ID["earth"]},
                       **{i: (70, 90, 60) for i in ID["swamp"]}, **{i: (90, 75, 55) for i in ID["mud"]},
                       **{i: (235, 240, 250) for i in ID["snow"]}, **{i: (40, 40, 50) for i in ID["blackmarble"]}}.get(g, (255, 0, 255))
                ids = [i for i, _ in self.items.get(p, [])]
                if any(i in (ID["wall_v"], ID["wall_h"], ID["wall_c"], ID["wall_p"]) for i in ids):
                    col = (60, 40, 30)
                elif any(i in ID["tree"] or i in ID["bush"] for i in ids):
                    col = (20, 80, 20)
                elif ID["teleport"] in ids:
                    col = (0, 255, 255)
                elif any(i in ID["boulder"] for i in ids):
                    col = (100, 100, 100)
                if self.flags.get(p, 0) & TILE_PZ and col not in ((60, 40, 30),):
                    col = tuple(min(255, c + 40) for c in col)
                px[x - x0, y - y0] = col
            # HB5: the housing quarter and Crown Row's gold mansions, each level, at 6 pixels a tile
            for name, (rx, ry, rw, rh), zs_ in (("housing_estates", (1286, 1281, 52, 55), (7, 6, 5)),
                                                ("housing_manor_roof", (1257, 1299, 23, 17), (4,)),
                                                ("housing_manor_entrance", (1249, 1286, 37, 31), (7, 6)),
                                                ("housing_mansions", (1248, 1246, 36, 22), (7, 6)),
                                                ("housing_manor_boss_room", (1160, 1008, 25, 23), (11,))):
                if z in zs_:
                    part = img.crop((rx - x0, ry - y0, rx - x0 + rw, ry - y0 + rh))
                    part.resize((rw * 6, rh * 6), Image.NEAREST).save(out / f"{name}_z{z}.png")
            scale = 2
            img = img.resize((img.width * scale, img.height * scale))
            if z == 7:  # one picture per floor on the main level
                for n in [1] + list(BUILT_FLOORS):
                    fx0 = 0 if n == 1 else (2000 + (n - 2) * 400 - x0)
                    w = 400 if n == 1 else 300
                    img.crop((fx0 * scale, 0, (fx0 + w) * scale, w * scale)).save(out / f"floor{n}_z7.png")
            else:
                img.save(out / f"all_floors_z{z}.png")


def movable_in_houses(m: Map):
    """Every item on a house tile that the appearances file does not mark immovable: the engine throws it away when
    the map loads (IOMap::loadMap "Movable item ... in house"). None when no appearances file is on this machine."""
    import appearances
    import os
    local = Path(os.environ["SPIRE_LOCAL"]) if os.environ.get("SPIRE_LOCAL") else ROOT / ".local"
    things = local / "client" / "data" / "things" / "1511"
    found = sorted(things.glob("appearances-*.dat")) if things.exists() else []
    if not found:
        return None
    items = appearances.load(str(found[0]))
    out = []
    for p, hid in m.house.items():
        for iid, _a in m.items.get(p, []):
            flags = items.get(iid, ({},))[0]
            if iid in items and not flags.get("unmove") and not flags.get("bank"):
                out.append(f"movable item {iid} in house {hid} at {p}")
    return out


def blocked_floors(m: Map):
    """2026-12-23 (a house cat's spawn could not be stood on): every house tile whose ground blocks the way (a house
    floor nobody can walk on), and every NPC whose spawn tile blocks. None when no appearances file is on this machine."""
    import wilds
    try:
        block = wilds.blockers()
    except Exception:                                  # noqa: BLE001 - no appearances file: the hand list is no proof
        return None
    if wilds.appearances_file(ROOT) is None:
        return None
    WATERY = set(ID["water"]) | set(range(4597, 4645))   # a house's pond (the manor's roof garden) is water on purpose
    out = [f"house {hid} floor at {p} is ground {m.ground[p]}, which blocks the way"
           for p, hid in sorted(m.house.items()) if m.ground.get(p) in block and m.ground.get(p) not in WATERY]
    out += [f"{name}'s spawn at {pos} is ground {m.ground.get(pos)}, which blocks the way"
            for name, pos in m.npcs if m.ground.get(pos) in block]
    return out


def check_ids(m: Map, appearances_path: str):
    import appearances
    items = appearances.load(appearances_path)
    bad = []
    for p, g in m.ground.items():
        if g not in items or "bank" not in items[g][0]:
            bad.append(f"ground {g} at {p} is not a ground tile")
    for p, lst in m.items.items():
        for iid, _ in lst:
            if iid not in items:
                bad.append(f"item {iid} at {p} does not exist")
    return sorted(set(bad))[:50]


BUILT_FLOORS = range(2, 11)  # floors 2-10 have generated maps (phase 4: 2-5, phase 5: 6-10)


def link_floors(m):
    """Stairs up from each boss room to the next floor's landing, and portals back down from each floor town."""
    for n in [1] + list(BUILT_FLOORS):
        src, dst = m.points.get(f"stair_floor{n + 1}_src"), m.points.get(f"floor{n + 1}_landing")
        if src and dst:
            m.teleport(src, dst, f"stair_floor{n + 1}")
    for n in BUILT_FLOORS:
        down = m.points.get(f"f{n}_down_src")
        back = m.points["temple_hearthgate"] if n == 2 else m.points.get(f"f{n - 1}_temple")
        if down and back:
            m.teleport(down, (back[0], back[1] + 2, back[2]), f"f{n}_down")


def main(argv):
    import layout_floor1
    import layout_floor
    m = Map()
    layout_floor1.build(m)
    import lighting                         # Floor 1 lit at night: streets, roads; some caves dark (maps/lighting.py)
    lighting.build(m, (layout_floor1.X0, layout_floor1.Y0, layout_floor1.SIZE, layout_floor1.SIZE),
                   (layout_floor1.X0 + layout_floor1.TOWN["x"], layout_floor1.Y0 + layout_floor1.TOWN["y"]))
    for n in BUILT_FLOORS:
        layout_floor.build(m, n)
    lighting.build_floor2(m)                # HL12: Floor 2's roads, lanes, Highrest and the Pass lit at night
    import floor2_herds                     # HL12: Floor 2's small game, herds of grazers on the Downs and the Shelf
    floor2_herds.place(m)
    link_floors(m)
    m.finish()
    import estates                          # HB12: a house set piece that the finished furniture walls in comes out
    import den_mouths                       # Floor 2's four ways down: nothing tall drawn over them
    den_mouths.open_up(m)
    import highrest_stills                  # HB12: the same pieces in Highrest's rooms and yards
    highrest_stills.place(m)
    kept, out = estates.settle_stills(m)
    print(f"house set pieces: {kept} placed, {out} taken out where they would wall a tile in")
    if getattr(m, "chimney_misses", None):    # HB14: every house-set hearth gets its chimney once the piece is in
        sys.exit("FAIL: a hearth with no roof, terrace railing or balcony wall above it for its chimney: " +
                 ", ".join(map(str, m.chimney_misses)) + " (Map.chimneys in tools/mapgen.py)")
    if getattr(m, "chimney_spots", None):
        print(f"chimneys: {len(m.chimney_spots)} over the house-set hearths")
    import plain_signs                      # Jay, 2026-12-28: a sign leads to something; scenery signs go, last of all
    gone = plain_signs.lift(m)
    if gone < 10:
        sys.exit(f"FAIL: only {gone} scenery signs found to lift out (maps/plain_signs.py): were their words changed?")
    print(f"scenery signs lifted out: {gone}")
    unlit = lighting.check_floor2(m) + den_mouths.check(m)        # HL12: the build fails while a Floor 2 road tile is left in the dark
    if unlit:
        more = f"\n... and {len(unlit) - 40} more" if len(unlit) > 40 else ""
        sys.exit("FAIL: Floor 2 lighting:\n" + "\n".join(unlit[:40]) + more)
    if getattr(m, "wilds", None):           # the walk test for the hunting grounds (FLOOR1_WILDS_PLAN.md 5.2.9)
        import wilds
        import designed
        problems = wilds.check(m, m.points["temple_hearthgate"]) + wilds.check_caves(m) + designed.check(m)
        problems += wilds.check_seals(m, m.points["temple_hearthgate"])     # map review M1
        for fl in sorted({L["c"].get("floor", 1) for L in m.wilds} - {1}):   # R13b/S6: planned floors, from their temple
            problems += wilds.check(m, m.points[f"f{fl}_temple"], floor=fl)
        for fl in BUILT_FLOORS:             # HL1: a floor's own land (maps/layout_floor.py hooks) checks its landmarks
            for mod in layout_floor.hooks(fl).values():
                if hasattr(mod, "walk_check"):
                    problems += mod.walk_check(m, m.points[f"f{fl}_temple"])
        if problems:
            sys.exit("FAIL: hunting-ground walk test:\n" + "\n".join(problems))
        print(f"walk test: {len(m.wilds)} hunting grounds pass")
        import hunt_routes                  # G9: real walking directions for !hunt, signposts at the turns
        routes, posts, problems = hunt_routes.run(m)
        if problems:
            sys.exit("FAIL: hunting directions:\n" + "\n".join(problems))
        print(f"hunt routes: {len(routes)} grounds, {posts} signposts")
        wilds.lua_data(m, LIB / "wilds_data.lua")
        import finished_check               # MW8: the finished-place standard (docs/reviews/floor1-map-review-2026-12-06.md)
        found = finished_check.run(m)       # MW8: the build fails if Floor 1 slides back past these limits
        counts = {r: sum(1 for f in found if f["rule"] == r) for r in ("BARE", "STRAIGHT", "TWIN")}
        print("finished-place check: " + ", ".join(f"{counts[r]} {r.lower()}" for r in counts) + " (python tools/finished_check.py)")
        over = [r for r, limit in finished_check.LIMITS.items() if counts[r] > limit]
        if over:
            sys.exit("FAIL: finished-place check over its limits (" + ", ".join(f"{r}: {counts[r]} > {finished_check.LIMITS[r]}"
                                                                                for r in over) + "): python tools/finished_check.py")
        for fl, limits in finished_check.FLOOR_LIMITS.items():     # HL1: the other floors never slide back either
            found = finished_check.run(m, floor=fl)
            counts = {r: sum(1 for f in found if f["rule"] == r) for r in ("BARE", "STRAIGHT", "TWIN")}
            print(f"finished-place check, Floor {fl}: " + ", ".join(f"{counts[r]} {r.lower()}" for r in counts) +
                  f" (python tools/finished_check.py --floor {fl})")
            over = [r for r, limit in limits.items() if counts[r] > limit]
            if over:
                sys.exit(f"FAIL: Floor {fl} finished-place check over its limits (" +
                         ", ".join(f"{r}: {counts[r]} > {limits[r]}" for r in over) + ")")
        import wall_check                   # Jay, 2026-12-22: no floor past a corner, no hole, no stray piece in a wall
        m.finish()
        found = wall_check.check(m)
        print("wall check: " + ", ".join(f"{v} {k.lower()}" for k, v in wall_check.counts(found).items()) +
              " (python tools/wall_check.py)")
        if found:
            for f in found[:20]:
                print("  " + wall_check.describe(f))
            sys.exit("FAIL: wall faults on Floors 1 and 2 (python tools/wall_check.py)")
        import half_check                   # Jay, 2026-12-22: no lone counter top, no half a bench
        found = half_check.check(m)
        print("half-object check: " + ", ".join(f"{v} {k.lower()}" for k, v in half_check.counts(found).items()) +
              " (python tools/half_check.py)")
        if found:
            for f in found[:20]:
                print("  " + half_check.describe(f))
            sys.exit("FAIL: half objects on Floors 1 and 2 (python tools/half_check.py)")
        import underground_check            # night run 2026-12-23: a walker stuck below ground; every cave has a way up
        found = underground_check.check(m)
        print("way-up check: " + ", ".join(f"{v} {k.lower()}" for k, v in underground_check.counts(found).items()) +
              " (python tools/underground_check.py)")
        if found:
            for f in found[:20]:
                print("  " + underground_check.describe(f))
            sys.exit("FAIL: places below ground on Floors 1 and 2 with no way up (python tools/underground_check.py)")
        import cave_floor_check             # Jay, 2026-12-23: "we dont want every dungeon looking the same"
        found = cave_floor_check.check(m)
        print("cave floor check: " + cave_floor_check.summary(m) + " (python tools/cave_floor_check.py)")
        if found:
            for f in found:
                print("  " + cave_floor_check.describe(f))
            sys.exit("FAIL: too many caves on one floor laid in the same ground (python tools/cave_floor_check.py)")
        import cave_light_check             # MW8, 2026-12-23: caves with no light that were never meant to be dark
        found = cave_light_check.check(m)
        print("cave light check: " + cave_light_check.summary(m) + " (python tools/cave_light_check.py)")
        if found:
            for f in found:
                print("  " + cave_light_check.describe(f))
            sys.exit("FAIL: caves left in the dark (python tools/cave_light_check.py)")
        import ground_alike_check           # Jay, 2026-12-23: "same for all the other map work"
        if ground_alike_check.report(m):
            sys.exit("FAIL: hunting grounds on one floor dressed alike (python tools/ground_alike_check.py)")
        loose = movable_in_houses(m)        # the engine drops (and warns about) a movable thing on a house tile
        if loose is None:
            print("house tiles: no appearances file here, movable-item check skipped")
        elif loose:
            print("\n".join(loose[:20]))
            sys.exit(f"FAIL: {len(loose)} movable items on house tiles (the engine throws them away on boot)")
        else:
            print("house tiles: nothing movable on any (python tools/mapgen.py)")
        stuck = blocked_floors(m)            # 2026-12-23: the house set's first floors blocked the way (~540 tiles)
        if stuck:
            print("\n".join(stuck[:20]))
            sys.exit(f"FAIL: {len(stuck)} house floors or NPC spawns that cannot be stood on")
        elif stuck is not None:
            print("house floors and NPC spawns: every one can be stood on (python tools/mapgen.py)")
    out = m.write()
    m.preview()
    print(f"map: {len(m.ground)} tiles, {sum(len(v) for v in m.items.values())} items, {len(m.houses)} houses, "
          f"{len(m.monsters)} spawn groups, {len(m.npcs)} npcs -> {out}")
    if "--check-ids" in argv:
        path = argv[argv.index("--check-ids") + 1]
        bad = check_ids(m, path)
        if bad:
            print("\n".join(bad)); sys.exit("FAIL: bad item ids")
        print("item ids: all valid")


if __name__ == "__main__":
    main(sys.argv[1:])
