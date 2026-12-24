"""The finishing pass over Floor 2 (Jay's bar: "players examining EVERYTHING"; docs/reviews/floor2-map-review-2026-12-23.md):
the rooms and caves that were bare in the middle get what they are for.

Runs at the end of maps/floor2_outlines.py, after everything else on the floor stands, with its own random numbers: nothing
already placed moves, no spawn, point, door, price or fight changes. A solid thing goes only where the free tiles round it
stay joined (floor2_spire.Dress), never within two tiles of a spawn; things that are walked over may lie near a spawn, never
on it. Coordinates are tiles from Floor 2's corner.
"""
import random

import dungeon as DG
import floor2_outlines as OL
import ground_dressing as GD
import scenery as S
import spire_foot as SF
from floor2_spire import (BONE_HEAP, BONE_PILES, BONE_TOTEM, BONE_TOTEM_2, Dress, GRATE, HIDES, OLD_BONES, RIBS, RIB_TIPS,
                          ROCKS, SKULLS, SPINES)

BENCH, TABLE, BIG_TABLE, CHEST, BARREL, CRATE, KEG = 2370, 2315, 2314, 2472, 2523, 117, 2521
STREET = {429, 430, 436, 416, 870}                      # Highrest's paving
CHAIR_S, CHAIR_E, CHAIR_N, CHAIR_W = 2362, 2363, 2364, 2365
BED, FIRE_PIT, TORCH_STAND, CANDLES, SMALL_CANDLE = 2487, 1997, 8524, 8523, 8595
VAT = (2527, 2528, 2529, 2530)                         # a great cask, 2x2: only its first piece is placed
CAULDRON, KETTLE, OVENS = 2004, 11811, [2535, 2537]
AMPHORA, POTS, SHARDS = 2904, [31119, 31120], [7180, 20185]
BUCKET, BUCKET_BIG, BASKET, CART, SHOVEL, PICK = 2873, 7142, 2855, 5543, 3457, 3456
SPEARS_N, SPEARS_W, DUMMY, TARGET, GRINDER = 26081, 26082, 5787, 5777, 35177
COFFIN = (1983, 1984)                                  # a stone coffin: head and foot, one tile each
TOMB_V, TOMB_H = 1992, 1994                            # a painted coffin, two tiles: down, or to the east
HIDE_RACKS = [2738, 2739, 2740, 2741]
FURS, BLOOD, SHAGGY = [2587, 2588, 2591], [8816, 8817], 24427
ROPE, LADDER, COILS = 20206, 5542, 3003
WOOD, AXE_LOG = 2742, 2743
EGGS, SHELLS = [13299, 13300], [13301, 13303]
STONES = list(S.STONES)
SAND, EARTH = 104, 103
STRAW = 5484
RUG = {"nw": 2572, "n": 2573, "ne": 2574, "w": 2575, "c": 2576, "e": 2577, "sw": 2578, "s": 2579, "se": 2580}


class Finish:
    def __init__(self, m, X0, Y0):
        self.m, self.X0, self.Y0 = m, X0, Y0
        self.rng = random.Random(20261223)
        self.missed = []
        self.D, self.L = {}, {}
        self.npc = {(p[0] + a, p[1] + b, p[2]) for _n, p, *_r in m.npcs for a in (-1, 0, 1) for b in (-1, 0, 1)}
        for z in (4, 5, 6, 7, 8):
            self.D[z] = Dress(m, z, DG.keep_clear(m, z), self.rng)          # solid things
            self.L[z] = Dress(m, z, DG.keep_clear(m, z, spawn_r=0), self.rng)  # things walked over

    def put(self, z, *things):
        """(x, y, item): one thing on one free tile. What does not fit is noted, never forced."""
        for x, y, iid in things:
            p = (self.X0 + x, self.Y0 + y, z)
            if p in self.m.house or p in self.npc or p in self.m.road_tiles or self.m.ground.get(p) in STREET and z == 7 and y > 200:
                self.missed.append((z, x, y, iid))
                continue
            d = self.D[z] if iid in self.D[z].block else self.L[z]
            if not d.put(self.X0 + x, self.Y0 + y, iid):
                self.missed.append((z, x, y, iid))

    def near(self, z, *things):
        """As put, but each thing may land up to two tiles from its spot (caves, where a stone may already lie there)."""
        for x, y, iid in things:
            d = self.D[z] if iid in self.D[z].block else self.L[z]
            ring = sorted(((a, b) for a in range(-2, 3) for b in range(-2, 3)), key=lambda t: abs(t[0]) + abs(t[1]))
            if not any(d.put(self.X0 + x + a, self.Y0 + y + b, iid) for a, b in ring):
                self.missed.append((z, x, y, iid))

    def straw(self, z, x0, y, x1):
        """A bed of loose straw, two tiles deep (rows y and y + 1): Tibia's straw has round corners and ragged long sides,
        so a bed is two rows, never a square. Laid where the tiles are free."""
        L = self.L[z]
        lay = {}
        for x in range(x0, x1 + 1):
            end = 0 if x == x0 else 1 if x == x1 else 2
            lay[(x, y)] = (5488, 5489, STRAW)[end]
            lay[(x, y + 1)] = (5493, 5494, STRAW)[end]
            if end == 2:
                lay[(x, y - 1)], lay[(x, y + 2)] = 5486, 5491
        for (x, yy), iid in lay.items():
            if L.free(self.X0 + x, self.Y0 + yy):
                self.m.put(self.X0 + x, self.Y0 + yy, z, iid)

    def rug(self, z, x0, y0, x1, y1):
        """A whole red carpet (inclusive box), laid only if every tile of it is free."""
        cells = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
        if not all(self.L[z].free(self.X0 + x, self.Y0 + y) for x, y in cells):
            self.missed.append((z, x0, y0, "rug"))
            return
        for x, y in cells:
            k = ("n" if y == y0 else "s" if y == y1 else "") + ("w" if x == x0 else "e" if x == x1 else "")
            self.m.put(self.X0 + x, self.Y0 + y, z, RUG[k or "c"])

    def ground(self, z, cells, gid):
        """Paint floor tiles (never a stair, wall or void tile); Map.soft_edges rounds the outline off."""
        for x, y in cells:
            if self.L[z].walk(self.X0 + x, self.Y0 + y) and (self.X0 + x, self.Y0 + y, z) not in self.stairs:
                self.m.ground[(self.X0 + x, self.Y0 + y, z)] = gid

    @property
    def stairs(self):
        return {p for n, p in self.m.points.items() if n.startswith(("stairs_", "f2_lab"))}

    def blob(self, cx, cy, r):
        return {(x, y) for x in range(int(cx - r) - 1, int(cx + r) + 2) for y in range(int(cy - r) - 1, int(cy + r) + 2)
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r}

    def strew(self, z, cells, kinds, n):
        self.L[z].scatter([(self.X0 + x, self.Y0 + y) for x, y in cells], kinds, n)

    def stand(self, z, cells, kinds, n):
        self.D[z].scatter([(self.X0 + x, self.Y0 + y) for x, y in cells], kinds, n)


# ---------------------------------------------------------------------------------------------------- the labyrinth
def _level1(F):
    z = 7
    # the feed store: four great grain casks in the corners, sack crates in islands, spilt fodder
    F.put(z, (142, 9, VAT[0]), (151, 9, VAT[0]), (142, 15, VAT[0]), (151, 14, VAT[0]))
    F.put(z, (146, 9, 118), (149, 9, KEG), (145, 17, BARREL), (149, 17, 118), (150, 17, CRATE),
          (142, 12, BASKET), (144, 11, CART), (150, 12, AMPHORA), (151, 17, SHOVEL), (148, 10, BUCKET))
    F.straw(z, 145, 14, 149)
    # the first guard room: bunks on the east side, a rug under the table's end, spare arms
    F.put(z, (178, 11, BED), (176, 9, CHEST), (178, 9, CHEST), (166, 9, SF.WEAPON_RACK), (166, 11, SF.ARMOUR_RACK),
          (175, 13, TABLE), (174, 13, CHAIR_E), (176, 13, CHAIR_W), (166, 14, KEG), (168, 9, TARGET))
    # the dipping yard: hides pegged out, kegs of lye, the hands' bench, wet straw where the beasts stood
    F.put(z, (169, 40, HIDE_RACKS[0]), (169, 42, HIDE_RACKS[2]), (178, 39, KEG), (178, 40, KEG), (178, 42, BARREL),
          (170, 37, BENCH), (176, 37, HIDE_RACKS[1]), (178, 44, AMPHORA), (171, 44, BUCKET))
    F.straw(z, 171, 39, 173)
    F.straw(z, 174, 42, 177)
    # the hay store: the last of the hay in heaps
    F.straw(z, 163, 25, 166)
    F.straw(z, 167, 28, 170)
    # the southern stalls, and what the herd dropped along the race
    for x in (126, 130, 134, 138, 142):
        F.straw(z, x, 44, x + 2)
    race = [(x, y) for x in range(125, 174) for y in range(19, 34)]
    F.strew(z, [c for c in race if F.m.ground.get((F.X0 + c[0], F.Y0 + c[1], z)) == 280], OLD_BONES + STONES + SF.STRAW[1:6], 26)
    # the branding room's far side and the race's elbow
    F.put(z, (150, 27, CRATE), (150, 29, SF.ARMOUR_RACK), (141, 30, BUCKET_BIG), (148, 27, BLOOD[0]), (145, 29, BLOOD[1]))
    # the Muster hall: something to do while a party gathers
    F.put(z, (150, 44, TARGET), (152, 44, DUMMY), (164, 44, SF.ARMOUR_RACK), (147, 42, FURS[2]))
    # the calf pen
    F.put(z, (132, 35, HIDE_RACKS[2]), (129, 34, BUCKET))
    F.straw(z, 127, 35, 130)


def _level2(F):
    z = 6
    # the barracks: the south row of bunks, chests at their feet, two tables on a carpet, arms by the walls
    for x in (132, 134, 140):
        F.put(z, (x, 16, BED), (x, 14, CHEST))
    F.rug(z, 135, 11, 137, 13)
    F.put(z, (134, 12, CHAIR_E), (138, 12, CHAIR_W), (141, 12, TABLE), (142, 12, CHAIR_W), (131, 12, TORCH_STAND), (146, 12, TORCH_STAND),
          (131, 14, SF.WEAPON_RACK), (146, 14, SF.ARMOUR_RACK), (144, 12, FURS[2]), (136, 14, BENCH), (143, 14, TARGET))
    # the kitchen: the great cauldron, bread ovens, a long table with the roast, casks, a woodpile
    F.put(z, (150, 11, CAULDRON), (160, 8, OVENS[0]), (162, 8, OVENS[1]), (153, 12, BIG_TABLE), (155, 12, BIG_TABLE),
          (157, 12, BIG_TABLE), (152, 14, BENCH), (156, 14, BENCH), (148, 9, WOOD), (148, 11, WOOD), (148, 14, AXE_LOG),
          (161, 15, VAT[0]), (149, 16, KEG), (150, 16, KEG), (152, 16, CRATE), (159, 16, AMPHORA), (154, 9, KETTLE),
          (158, 9, BUCKET_BIG), (162, 10, BASKET))
    # the armoury: a middle row of spears, the grindstone, a dummy to try them on
    F.put(z, (123, 24, SPEARS_N), (124, 27, SPEARS_N), (123, 30, SPEARS_N), (125, 29, GRINDER), (124, 32, DUMMY),
          (122, 27, TARGET), (125, 24, CHEST), (122, 29, CHEST))
    # the wash room: rinsing butts, towels on the racks, benches
    F.put(z, (122, 40, KEG), (122, 41, KEG), (122, 43, BENCH), (122, 45, BENCH), (129, 40, HIDE_RACKS[2]), (129, 42, HIDE_RACKS[3]),
          (125, 45, BUCKET_BIG), (127, 44, BUCKET), (129, 45, AMPHORA), (124, 40, BUCKET), (127, 41, BASKET))
    # the two guard rooms
    F.put(z, (165, 11, SF.WEAPON_RACK), (178, 9, BED), (176, 9, CHEST), (165, 9, CHEST), (171, 14, TARGET), (175, 13, TABLE),
          (174, 13, CHAIR_E), (175, 14, CHAIR_N), (167, 9, BENCH), (178, 12, KEG))
    F.put(z, (121, 11, SF.WEAPON_RACK), (127, 11, BED), (127, 14, CHEST), (121, 13, KEG), (122, 16, CRATE), (127, 16, BARREL))


def _level3(F):
    z = 5
    # the stair guard's room
    F.put(z, (124, 14, TABLE), (123, 14, CHAIR_E), (124, 15, CHAIR_N), (121, 12, BED), (121, 15, CHEST), (127, 9, SF.ARMOUR_RACK),
          (127, 14, SF.WEAPON_RACK), (121, 17, KEG))
    # the crypt: painted coffins down the middle between the stone ones, candles, broken jars
    F.put(z, (124, 21, TOMB_V), (124, 24, TOMB_V), (124, 28, TOMB_V), (121, 19, CANDLES), (127, 19, CANDLES),
          (123, 29, SMALL_CANDLE), (121, 30, SHARDS[0]), (127, 30, SHARDS[1]),
          (125, 27, SHARDS[0]))
    # the cistern: pillars that held its roof, water jars, a fallen ladder, the drowned climber's pack
    for x, y in ((123, 37), (128, 37), (135, 37), (123, 44), (129, 44), (139, 41)):
        F.put(z, (x, y, DG.PILLARS[(x + y) % 2]))
    F.put(z, (121, 36, AMPHORA), (140, 36, AMPHORA), (121, 45, AMPHORA), (131, 36, SHARDS[0]), (125, 45, SHARDS[1]), (136, 45, POTS[0]),
          (138, 45, CRATE), (139, 45, BARREL), (132, 45, LADDER), (137, 38, BUCKET), (126, 36, POTS[1]), (121, 39, ROPE))
    # the last guard room, under the hall: braziers either side of the stair, the guards' table and bunks
    F.put(z, (147, 39, TORCH_STAND), (153, 39, TORCH_STAND), (147, 42, TABLE), (146, 42, CHAIR_E), (148, 42, CHAIR_W),
          (155, 43, BED), (157, 43, BED), (155, 41, CHEST), (144, 40, SF.WEAPON_RACK),
          (144, 37, SF.BANNER), (158, 36, CHEST))
    F.rug(z, 151, 43, 153, 44)
    # the bone pit: the rest of the herd's dead
    pit = [(x, y) for x in range(162, 180) for y in range(36, 46)]
    F.stand(z, pit, RIBS + RIB_TIPS + [BONE_HEAP], 8)
    F.strew(z, pit, OLD_BONES + SKULLS, 16)
    # the ossuary's shelves and the reliquary's floor
    F.put(z, (178, 13, CANDLES), (178, 18, CANDLES), (177, 12, SMALL_CANDLE), (177, 20, SMALL_CANDLE), (176, 23, SMALL_CANDLE))


def _hall(F):
    """The Crowned Aurochs's hall: the herd's runs across the tiles are packed dirt with worn edges, not brown boxes. Looks
    only: the same tiles, the same walking speed, no thing that blocks."""
    m, z = F.m, 4
    import json
    from pathlib import Path
    edge = json.loads((Path(__file__).resolve().parent.parent / "tools" / "ground_edges.json").read_text())["dirt"]
    box = {(x, y) for x in range(F.X0 + 134, F.X0 + 167) for y in range(F.Y0 + 9, F.Y0 + 33)}
    run = {(x, y) for x, y in box if m.ground.get((x, y, z)) in (280, EARTH)}
    d4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for _ in range(2):                                  # no lone squares, no one-tile gaps
        run |= {(x, y) for x, y in box - run if m.ground.get((x, y, z)) == 429 and sum((x + a, y + b) in run for a, b in d4) >= 3}
        for x, y in [c for c in run if sum((c[0] + a, c[1] + b) in run for a, b in d4) <= 1]:
            run.discard((x, y))
            m.ground[(x, y, z)] = 429
    for x, y in sorted(run):                            # hooves wear no straight line: nibble the outline, spill past it
        if 0 < sum((x + a, y + b) in run for a, b in d4) < 4 and F.rng.random() < 0.2 and (x, y + 1) in run:
            run.discard((x, y))
            m.ground[(x, y, z)] = 429
    for x, y in sorted(box - run):
        if m.ground.get((x, y, z)) == 429 and any((x, y + b) in run for b in (1, -1)) and F.rng.random() < 0.22:
            run.add((x, y))
    for x, y in run:
        m.ground[(x, y, z)] = EARTH
    sides = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    corner = {"NW": ("N", "W"), "NE": ("N", "E"), "SW": ("S", "W"), "SE": ("S", "E")}
    for x, y in box - run:
        if m.ground.get((x, y, z)) not in (416, 429, 430):
            continue
        s = {d for d, (a, b) in sides.items() if (x + a, y + b) in run}
        add, used = [], set()
        for c, (a, b) in corner.items():
            if a in s and b in s:
                add.append(edge["i" + c])
                used |= {a, b}
            elif not s & {a, b} and (x + sides[b][0], y + sides[a][1]) in run:
                add.append(edge["d" + c])
        add += [edge[d] for d in "NESW" if d in s - used]
        if add:
            m.items[(x, y, z)] = [(i, b"") for i in add] + list(m.items.get((x, y, z), []))


# ------------------------------------------------------------------------------------------------------- the caves
def _cellar(F):
    """The Brood Cellar: the keepers' store room, and what the hatchery and the den were for."""
    z = 8
    F.put(z, (41, 22, AMPHORA), (43, 22, KEG), (44, 22, KEG), (48, 22, 118), (39, 24, SF.BOOKCASE_W), (39, 27, SF.BOOKCASE_W),
          (43, 25, BIG_TABLE), (45, 25, BIG_TABLE), (43, 27, BENCH), (47, 25, CHAIR_W), (44, 24, SMALL_CANDLE), (51, 25, VAT[0]),
          (41, 28, CRATE), (42, 29, CRATE), (46, 29, BARREL), (51, 28, SHARDS[0]), (40, 25, SHARDS[1]), (48, 27, COILS), (49, 24, HIDES[0]))
    F.straw(z, 47, 28, 49)                          # the cache's bedding, by their fire
    F.strew(z, [(x, y) for x in range(23, 34) for y in range(22, 41)], SHELLS + OLD_BONES + SF.STRAW[1:4] + STONES, 26)
    F.strew(z, [(x, y) for x in range(40, 52) for y in range(32, 42)], STONES + DG.DEBRIS + OLD_BONES[:3], 12)
    F.put(z, (24, 24, SHELLS[1]),
          (32, 22, 31120), (23, 32, SPINES[0]), (33, 33, BONE_PILES[0]))
    F.put(z, (34, 38, SF.STRAW[0]), (39, 41, CRATE), (34, 41, BARREL), (39, 38, TORCH_STAND))


def _dry_wells(F):
    """The Dry Wells: every chamber was a well or a cistern once. The beds are pale dust, the tools lie where they fell."""
    z = 8
    box = [(x, y) for x in range(74, 134) for y in range(143, 176)]
    F.ground(z, [c for c in box if F.m.ground.get((F.X0 + c[0], F.Y0 + c[1], z)) in (SAND, EARTH)], 351)   # the old square patches
    for cx, cy, r in ((82, 152, 3.0), (103, 150, 2.6), (125, 147, 2.4), (87, 171, 3.0), (116, 169, 3.1), (129, 166, 2.9), (122, 153, 2.3),
                      (112, 151, 1.9), (103, 161, 2.2), (92, 166, 2.2)):
        F.ground(z, F.blob(cx, cy, r), SAND)
    F.near(z, (79, 150, BUCKET_BIG), (80, 154, ROPE), (84, 149, LADDER), (85, 153, SHARDS[0]), (81, 156, BUCKET))
    F.near(z, (123, 145, BUCKET), (127, 148, SHARDS[1]), (128, 146, ROPE), (124, 149, BONE_HEAP))
    F.near(z, (84, 169, BUCKET_BIG), (89, 172, SHARDS[0]), (90, 171, AMPHORA), (85, 171, ROPE), (92, 170, SHARDS[1]))
    F.near(z, (113, 167, AMPHORA), (118, 173, SHARDS[0]), (119, 169, BUCKET_BIG), (115, 172, RIB_TIPS[1]), (113, 171, POTS[0]))
    F.near(z, (126, 164, LADDER), (131, 168, SHARDS[1]), (132, 166, AMPHORA), (128, 169, SPINES[1]), (127, 167, POTS[1]))
    # the first chamber: the well diggers' camp; the halls between: their spoil and props
    F.near(z, (99, 149, 1997), (100, 150, SF.STRAW[0]), (104, 149, CRATE), (105, 150, PICK), (104, 151, SHOVEL), (106, 151, BARREL))
    around = lambda cx, cy, r0, r1: F.blob(cx, cy, r1) - F.blob(cx, cy, r0)
    for cx, cy, r in ((82, 152, 3), (125, 147, 2.4), (87, 171, 3), (116, 169, 3), (129, 166, 3)):
        F.strew(z, around(cx, cy, r - 1.2, r + 0.6), STONES, 9)              # the well's lining, tumbled in
        F.stand(z, around(cx, cy, r - 0.2, r + 2.0), ROCKS, 4)
    cells = box
    F.strew(z, cells, STONES + OLD_BONES[:4] + SHARDS, 46)
    F.stand(z, cells, ROCKS + DG.STALAGMITES, 26)


def _hornpath(F):
    """Hornpath Hollow: the herd winters here. Each chamber is one use of it: beds, wallows, a lick, the old bulls' bones."""
    z = 8
    for x, y in ((174, 162), (188, 161), (194, 180)):                       # the beds
        F.straw(z, x - 2, y - 2, x + 2)
        F.straw(z, x - 2, y + 1, x + 1)
        F.strew(z, F.blob(x, y, 3.4), SKULLS[:2] + OLD_BONES[:3], 4)
    for x, y, r in ((210, 161, 2.7), (171, 179, 2.9), (215, 179, 2.7), (180, 170, 2.0), (199, 170, 2.2), (213, 171, 2.0)):  # wallows
        F.ground(z, F.blob(x, y, r), EARTH)
        F.strew(z, F.blob(x, y, r + 1), STONES + OLD_BONES[:3], 6)
    F.stand(z, F.blob(188, 161, 4) | F.blob(174, 162, 4), ROCKS, 6)
    F.stand(z, F.blob(210, 161, 4) | F.blob(215, 179, 4) | F.blob(194, 180, 4), ROCKS + DG.STALAGMITES, 9)
    F.stand(z, F.blob(181, 179, 4), [BONE_HEAP] + BONE_PILES + RIBS[:3], 5)   # where the old bulls go to die
    F.strew(z, F.blob(181, 179, 4), SKULLS + OLD_BONES, 11)
    F.put(z, (217, 162, BONE_TOTEM), (222, 160, SMALL_CANDLE))   # the lead bulls
    F.strew(z, F.blob(220, 162, 3.6), SKULLS, 7)
    F.stand(z, F.blob(171, 179, 4), ROCKS, 3)
    F.stand(z, [(x, y) for x in range(164, 226) for y in range(167, 174)], ROCKS + DG.STALAGMITES + SPINES[:2], 13)


def _stampede(F):
    """The Stampede Deeps: a cave worn by hooves. Rockfall along the walls, the ones that fell, trampled stone."""
    z = 8
    from floor2_grounds import BIG_STONES, PEBBLES, TRACKS
    box = [(x, y) for x in range(67, 126) for y in range(76, 109)]
    F.strew(z, box, TRACKS * 3 + PEBBLES * 2 + OLD_BONES, 95)
    F.stand(z, box, ROCKS + BIG_STONES + DG.STALAGMITES, 34)
    for cx, cy in ((96, 92), (120, 92), (84, 82), (106, 83)):                  # where the herd turned on itself
        F.stand(z, F.blob(cx, cy, 5), RIBS + [BONE_HEAP], 3)
        F.strew(z, F.blob(cx, cy, 4), SKULLS + OLD_BONES, 7)


def _blighthive(F):
    """The Blighthive: combs of eggs along the walls, webbing over everything, the husks of what was brought in."""
    z = 8
    from floor2_grounds import BLIGHT_SPOTS, HIVE_MOUNDS, HIVE_PORES
    box = [(x, y) for x in range(244, 290) for y in range(193, 222)]
    F.strew(z, box, BLIGHT_SPOTS * 2 + HIVE_PORES + DG.COBWEBS + SHELLS, 90)
    F.stand(z, box, HIVE_MOUNDS + EGGS, 26)
    for cx, cy in ((248, 197), (251, 204), (248, 211), (282, 204), (257, 218), (272, 218), (280, 218)):   # brood chambers
        F.stand(z, F.blob(cx, cy, 5), EGGS + [13298], 5)
        F.strew(z, F.blob(cx, cy, 4), SHELLS + BLIGHT_SPOTS, 6)


# ------------------------------------------------------------------------------------------------- Highrest, and water
def _highrest(F):
    z = 7
    # the Moot House: a long carpet's worth of benches for the ones who come to listen, candle stands by the board
    F.put(z, (125, 215, BENCH), (127, 215, BENCH), (131, 215, BENCH), (133, 215, BENCH), (124, 213, TORCH_STAND), (135, 214, TORCH_STAND),
          (124, 214, FURS[0]))
    # the Quartermaster's: shelves on the north wall, an open crate table, a bench for the queue
    F.put(z, (143, 250, SF.BOOKCASE_N), (144, 250, KEG), (143, 252, BIG_TABLE), (148, 252, BIG_TABLE), (149, 252, COILS),
          (144, 253, SHOVEL), (142, 254, BARREL), (148, 250, ROPE), (149, 253, BUCKET))
    # the trading house: goods laid out on a carpet
    F.rug(z, 164, 251, 166, 253)
    F.put(z, (161, 251, TABLE), (161, 253, TABLE), (160, 250, AMPHORA), (166, 250, 2979), (162, 251, POTS[0]))
    # the outfitter's: coats on stands, a fitting stool on a fur
    F.put(z, (160, 260, DUMMY), (162, 263, CHAIR_N), (160, 264, HIDE_RACKS[0]))
    # the smithy and the armoury: water butt, grindstone, a dummy and a target to try a blade on
    F.put(z, (181, 247, GRINDER), (183, 252, KEG))
    F.put(z, (186, 246, TARGET), (190, 246, DUMMY), (186, 252, BENCH), (189, 252, SF.TROPHY_STAND), (186, 248, FURS[2]))
    # the inn: stools at the bar, a carpet before the stair
    F.put(z, (115, 225, CHAIR_E), (115, 227, CHAIR_E), (115, 229, CHAIR_E), (110, 223, FURS[1]))
    # two lanes that broke off in the grass run on
    lane = lambda *cells: F.ground(z, cells, EARTH)
    lane((182, 227), (182, 228), (181, 228), (181, 229), (180, 229), (180, 230))
    lane((170, 261), (170, 262), (170, 263), (171, 263), (171, 264), (171, 265), (171, 266), (171, 267), (171, 268), (172, 268))
    # the bread garth, on the empty plot between the forge yard and the Ropewalk
    for y in (266, 268, 270):
        row = [(x, y) for x in range(184, 191) if (x, y) not in {(184, 266), (185, 266), (186, 266), (190, 268), (185, 270), (189, 270)}]
        F.ground(z, row, EARTH)
        for x, yy in row:
            F.put(z, (x, yy, (3651, 3652)[(x + y) % 2]))
    F.put(z, (183, 264, CART), (186, 264, 143), (188, 264, 143), (191, 264, SHOVEL), (183, 272, BUCKET))
    if F.L[z].free(F.X0 + 184, F.Y0 + 272):
        F.m.sign(F.X0 + 184, F.Y0 + 272, z, "The bread garth. Three rows of wheat for the whole town: what the Tethered Ram "
                 "bakes begins here.")
    # the green in the bend of the west road: shade, a bench and a bale to sit on; behind the trading house: an orchard
    F.put(z, (132, 256, 3617), (134, 259, BENCH), (130, 259, 3700), (136, 255, 142),
          (135, 261, BASKET))
    F.put(z, (173, 259, 3619), (175, 262, 3617), (173, 264, 3619), (176, 265, BENCH), (174, 266, BASKET), (177, 263, 3700))
    F.strew(z, [(x, y) for x in range(130, 141) for y in range(254, 262)] + [(x, y) for x in range(172, 183) for y in range(258, 268)],
            S.FLOWERS + STONES[:1], 14)


def _water(F):
    """The river meets the lake it feeds, with a plank footbridge where people crossed dry-shod; the manor's roof pond gets
    its bank; the bare black corners of rock beside the waterfall are closed."""
    m, X0, Y0 = F.m, F.X0, F.Y0
    for y in range(139, 144):
        for x in range(239, 246):
            p = (X0 + x, Y0 + y, 7)
            if x in (242, 243) and y in (139, 140, 141, 142, 143):
                m.items.pop(p, None)
                m.ground[p] = 408
            elif 140 <= y <= 142 and m.ground.get(p) != 4597:
                m.items.pop(p, None)
                m.ground[p] = 4597
    import json
    from pathlib import Path
    shore = json.loads((Path(__file__).resolve().parent.parent / "tools" / "ground_edges.json").read_text())["water"]
    wet = {(x, y) for x in range(9, 24) for y in range(127, 138) if m.ground.get((X0 + x, Y0 + y, 4)) in range(4597, 4626)}
    d4 = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    for x in range(9, 24):
        for y in range(127, 137):
            p = (X0 + x, Y0 + y, 4)
            if (x, y) in wet or p not in m.ground:
                continue
            s = {d for d, (a, b) in d4.items() if (x + a, y + b) in wet}
            add = []
            for a in "NS":
                for b in "WE":
                    if a in s and b in s:
                        add.append(shore["i" + a + b])
                        s -= {a, b}
                    elif a not in s and b not in s and (x + d4[b][0], y + d4[a][1]) in wet \
                            and (x + d4[b][0], y) not in wet and (x, y + d4[a][1]) not in wet:
                        add.append(shore["d" + a + b])
            add += [shore[d] for d in "NESW" if d in s]
            if add:
                old = [t for t in m.items.get(p, []) if t[0] not in shore.values()]
                m.items[p] = [(i, b"") for i in add] + old
    for x in range(258, 277):
        for y in range(100, 128):
            p = (X0 + x, Y0 + y, 7)
            if m.ground.get(p) == 1128 and m.ground.get((p[0] + 1, p[1] + 1, 7)) == 4597 and (p[0] + 1, p[1] + 1, 6) not in m.ground:
                m.ground[p] = 4395


def _ramps(F):
    """A ramp is one object, four tiles across the slope and its foot: if a road's dirt runs under the foot and other
    ground under the slope, Map.complete_objects takes the whole ramp away as half an object. Found 2026-12-23: the Bone
    Chime's hill, the chime estate's hill and the gorge wall (so the rope bridge) had a road up to a cliff and no way up.
    The four tiles get one ground."""
    m = F.m
    for (x, y, z), face in sorted(m.ramp_tiles.items()):
        if not (F.X0 <= x < F.X0 + 300 and F.Y0 <= y < F.Y0 + 300):
            continue
        dy, foot = (1, 1957) if face == 4445 else (-1, 1955)
        x0 = x if (x + 1, y, z) in m.ramp_tiles else x - 1              # the left tile of the pair
        g = m.ground[(x0, y + dy, z)]
        m.ground[(x, y, z)] = m.ground[(x, y + dy, z)] = g
        here = m.items.get((x, y + dy, z), [])
        if not any(i == foot for i, _a in here):
            m.items[(x, y + dy, z)] = [(foot, b"")]
        if foot == 1957 and x == x0 and m.ground.get((x - 1, y, z)) == 1128 and (x - 1, y, z - 1) in m.ground \
                and not m.items.get((x - 1, y, z)):
            m.items[(x - 1, y, z)] = [(4465, b"")]     # the hill goes on beside the slope (the Bone Mesa): its rock face
                                                       # fills the sliver of nothing beside the top steps


def _shut_doors(F):
    """A dresser is two tiles wide, but the estates' furnisher looks at its left tile only: Larchgate's stood across a
    bedroom's doorway and nobody could go in (the client walk, 2026-12-23). A dresser whose right half would stand in a
    doorway's way is taken out. Last of all, so no dice move."""
    m = F.m
    for (x, y, z), its in list(m.items.items()):
        if not (F.X0 <= x < F.X0 + 300 and F.Y0 <= y < F.Y0 + 300) or not any(i == 2427 for i, _a in its):
            continue
        if (x + 1, y - 1, z) in m.house and not m.items.get((x + 1, y - 1, z)) and m.items.get((x, y - 1, z)):
            m.items[(x, y, z)] = [t for t in its if t[0] != 2427]
            if not m.items[(x, y, z)]:
                del m.items[(x, y, z)]


def _lane_ends(F):
    """The lake estate's paved path stopped in open country a dozen tiles short of the herders' track: a dirt lane joins
    them."""
    for x in range(234, 248):
        y = 185 + (x // 4) % 2
        for yy in (y, y + 1):
            p = (F.X0 + x, F.Y0 + yy, 7)
            if F.m.ground.get(p) in STREET or p in F.m.road_tiles or p in F.m.house:
                continue
            if F.L[7].walk(*p[:2]) or p in F.m.items and len(F.m.items[p]) == 1 and F.m.ground.get(p) != 1128:
                F.m.items.pop(p, None)
                F.m.ground[p] = EARTH
                F.m.road_tiles.add(p)


def _flats_brakes(F):
    """Strider Flats: the thorn brakes stood on lawn, a bush to a tile, and read as a grid. The dry earth of the scrapes
    runs in under them in patches, so the brakes and the scrapes are one piece of country."""
    m = F.m
    brakes = {(x, y) for x0, y0, w, h in ((205, 252, 44, 42), (75, 140, 60, 40))      # and Dustwind Steppe's hedges
              for x in range(x0, x0 + w) for y in range(y0, y0 + h)
              if any(i in GD.BLOCKING for i, _a in m.items.get((F.X0 + x, F.Y0 + y, 7), []))}
    dry = {c for c in brakes if S.noise(c[0] * 2.3, c[1] * 2.3, 5) > 0.42}
    dry |= {(x + a, y + b) for x, y in dry for a, b in ((1, 0), (0, 1)) if (x + a + 1, y + b) in dry or (x + a, y + b + 1) in dry}
    for x, y in sorted(dry):
        p = (F.X0 + x, F.Y0 + y, 7)
        if m.ground.get(p) in OL.GRASS and p not in m.road_tiles and OL._no_wall(m, p):
            m.ground[p] = F.rng.choice((970, 971, 972))


def _outer_rock(F):
    """The outer rock of Cutthroat Mesa and Stampede Canyon followed its rectangle for 25 tiles at a stretch. Outcrops
    are added on the outside only: a wall that gets thicker can never open a way round the gate."""
    m, rng = F.m, F.rng
    O = OL.Outline(F.ctx)
    for gx, gy, gw, gh in ((205, 15, 52, 48), (66, 72, 60, 40)):
        x0, y0, x1, y1 = F.X0 + gx, F.Y0 + gy, F.X0 + gx + gw - 1, F.Y0 + gy + gh - 1
        box = (x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        inside = lambda t: box[0] - 1 <= t[0] <= box[2] + 1 and box[1] - 1 <= t[1] <= box[3] + 1
        mid = (x0 + x1) / 2, (y0 + y1) / 2

        def grow(t, step):
            """Rock on t if it and the three tiles past it are open, empty country."""
            for d in range(4):
                q = (t[0] + step[0] * d, t[1] + step[1] * d)
                its = m.items.get((*q, 7), [])
                if not O.floor(q) or q in O.prot or (d == 0 and (its and not all(i in S.SCENERY for i, _a in its))):
                    return False
            m.items.pop((*t, 7), None)
            m.ground[(*t, 7)] = OL.MOUNTAIN
            return True

        for group, length, horiz, side, a, start in OL._runs(m, box, inside):
            if group != "rock" or (a - mid[1 if horiz else 0]) * side < 0:
                continue
            step = (0, side) if horiz else (side, 0)
            at = lambda k, d: (k, a + side * d) if horiz else (a + side * d, k)
            k = start + rng.randint(0, 2)
            while k < start + length - 1:
                wide = rng.randint(2, 5)
                row = [j for j in range(k, min(k + wide, start + length)) if grow(at(j, 1), step)]
                if len(row) >= 4 and row[-1] - row[0] == len(row) - 1 and rng.random() < 0.6:
                    for j in row[1:-1]:
                        grow(at(j, 2), step)
                k += wide + rng.randint(2, 4)


def _grass_patches(F):
    """Scraps of grass on the rock grounds came out as neat rounded boxes: the smallest go, the rest lose corners and
    grow a tile here and there."""
    m, rng = F.m, F.rng
    D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for gx, gy, gw, gh in ((205, 15, 52, 48), (66, 72, 60, 40), (8, 190, 52, 48), (240, 190, 52, 48)):
        rect = {(F.X0 + x, F.Y0 + y) for x in range(gx, gx + gw) for y in range(gy, gy + gh)}
        ok = lambda t: (*t, 7) not in m.road_tiles and (*t, 6) not in m.ground and OL._no_wall(m, (*t, 7))
        grass = {t for t in rect if m.ground.get((*t, 7)) in OL.GRASS}
        todo = set(grass)
        for t0 in sorted(grass):
            if t0 not in todo:
                continue
            patch, stack = {t0}, [t0]
            while stack:
                x, y = stack.pop()
                for a, b in D4:
                    n = (x + a, y + b)
                    if n in grass and n not in patch:
                        patch.add(n)
                        stack.append(n)
            todo -= patch
            if len(patch) > 70:
                continue
            for t in sorted(patch):
                open_ = [(a, b) for a, b in D4 if (t[0] + a, t[1] + b) not in patch]
                if not ok(t) or not (len(patch) <= 9 or len(open_) >= 2 and rng.random() < 0.55):
                    continue
                for a, b in open_:
                    g = m.ground.get((t[0] + a, t[1] + b, 7))
                    if g in OL.NATURAL and g != OL.RIM:
                        m.ground[(*t, 7)] = g
                        break
            if len(patch) <= 9:
                continue
            for t in sorted(patch):
                a, b = rng.choice(D4)
                n = (t[0] + a, t[1] + b)
                if rng.random() < 0.2 and n in rect and ok(n) and m.ground.get((*n, 7)) in OL.NATURAL - {OL.RIM}:
                    m.ground[(*n, 7)] = rng.choice(sorted(OL.GRASS - {106}))


def _brick_bits(F):
    """A lone square of broken red brick (or one corner of it) on a cave or country floor is a piece of a bigger heap:
    loose stones instead. Built places keep theirs."""
    for (x, y, z), its in F.m.items.items():
        if z in (7, 8) and F.X0 <= x < F.X0 + 300 and F.Y0 <= y < F.Y0 + 300 and F.m.ground.get((x, y, z)) in OL.NATURAL | OL.GRASS | set(range(351, 356)):
            its[:] = [(1854 + (x * 7 + y * 3) % 5, a) if i in (6475, 6482) else (i, a) for i, a in its]


def _lip_trees(F):
    """A tree on the lip of a rock mass is cut in half by the rock's edge pieces. The rock blocks by itself, so the tree
    goes; the ones further in stay."""
    m = F.m
    plants = GD.BLOCKING | {i for st in GD.STYLES.values() for i in st.get("trees", [])}
    for (x, y, z) in sorted(m.items):
        if z != 7 or not (F.X0 <= x < F.X0 + 300 and F.Y0 <= y < F.Y0 + 300) or m.ground.get((x, y, z)) != OL.MOUNTAIN:
            continue
        if any(m.ground.get((x + a, y + b, z)) != OL.MOUNTAIN for a in range(-2, 2) for b in range(-2, 2)):
            left = [(i, a) for i, a in m.items[(x, y, z)] if i not in plants]
            if left:
                m.items[(x, y, z)] = left
            else:
                del m.items[(x, y, z)]


def _side_passage(F):
    """Between Ledge Row 1 and 2 a garden wall closes the back; the slot behind it was then filled with wall and read
    as one very thick wall. It is a narrow side passage, with the neighbours' things in it (Map.wall_pockets leaves a
    tile alone when something stands on it)."""
    m = F.m
    for y, iid in ((248, 3699), (249, WOOD), (250, WOOD), (251, BARREL), (252, BUCKET), (253, 3656), (254, 3655)):
        p = (F.X0 + 115, F.Y0 + y, 7)
        m.items[p] = [(iid, b"")]


def _downs_bench(F):
    """The bench and the sign by the Downs' gate stood under the trees' leaves: the trees that covered them are bushes
    now, on the same tiles, so the hedge stays closed."""
    for x, y, iid in ((75, 255, 3700), (76, 258, 3699), (75, 259, 3700), (76, 259, 3681)):
        p = (F.X0 + x, F.Y0 + y, 7)
        its = F.m.items.get(p, [])
        if any(i in GD.BLOCKING for i, _a in its):
            its[:] = [(iid, a) if i in GD.BLOCKING else (i, a) for i, a in its]
        else:
            F.missed.append((7, x, y, iid))


def _wells_bed(F):
    """The Dry Wells' widest bed had nothing on it: the cracked bottom of the biggest well, with what was dropped down it."""
    F.near(8, (121, 153, BUCKET), (123, 155, OLD_BONES[1]), (124, 152, SHARDS[0]), (120, 155, OLD_BONES[3]), (122, 151, ROPE),
           (125, 154, STONES[0]), (123, 153, STONES[1]), (112, 151, SHARDS[1]), (113, 152, OLD_BONES[2]))
    for x in range(74, 134):                         # the old floor left as a dark square under a stone
        for y in range(143, 176):
            p = (F.X0 + x, F.Y0 + y, 8)
            if F.m.ground.get(p) == EARTH and p not in F.stairs and OL._no_wall(F.m, p):
                F.m.ground[p] = 351


def build(ctx):
    F = Finish(ctx["m"], ctx["X0"], ctx["Y0"])
    F.ctx = ctx
    for part in (_level1, _level2, _level3, _hall, _cellar, _dry_wells, _hornpath, _stampede, _blighthive, _highrest, _water, _ramps,
                 _lane_ends, _wells_bed, _brick_bits, _flats_brakes, _outer_rock, _grass_patches, _lip_trees,
                 _side_passage, _downs_bench, _shut_doors):
        part(F)
    print(f"Floor 2 finish: {len(F.missed)} things did not fit" + (": " + "; ".join(map(str, F.missed)) if F.missed else ""))
    return F
