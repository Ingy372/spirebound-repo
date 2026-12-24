"""Estates, the estate quarter and the gold mansions (DESIGN.md 7.3-7.6; docs/superpowers/specs/2026-11-28-housing-design.md).

Jay, 2026-11-28: "make another paid for house that is still decent for a range of prices from 10$-50 per house. it wouldnt
be a spire manor to any degree, but a good sized house varying in 1-3 stories" and "it should be worth the money"; gold
mansions "dont have any special features except maybe a bank in the big expensive ones."

quarter(m, ...)  the Estates of Hearthgate: a walled, safe quarter outside the east gate with a lane down the middle and
                 six estates, each with a hedged front garden, a gate, a path, a lamp and flower beds.
estate(m, ...)   one paid house from a PLAN: real rooms on every storey (hall, kitchen, bedrooms, a portal room with its
                 pads side by side, a trophy corner, a study...), so no two estates are alike. Garden estates (1 storey)
                 are clearly bigger than a big gold house, town estates (2) bigger again, Highcrest (3) the biggest.
mansion(m, ...)  a gold mansion: 2 storeys of rooms, fixed furniture, one portal pad, one dummy; the grand one has a
                 banker in his own office.

Plans are drawn with the front door on the WEST wall (x = 0) and mirrored for an east door. Coordinates are inside the
house rectangle: walls at x = 0 and w - 1, y = 0 and h - 1. A room is (x0, y0, x1, y1) inclusive; an inner wall is
("v", x, y0, y1, gaps) or ("h", y, x0, x1, gaps). Furniture the engine counts as movable (tables, chests, barrels, the
dummy) stands on a tile taken out of the house and carries the fixture lock (as in maps/manor.py).
"""
import struct

import scenery as S

# Jay, 2026-11-28: "i want to use the blue portal instead. i relate that style portal (the pink one) to a boss teleport."
PAD, PAD_AID = 1949, 59910             # the blue "magic forcefield" (walkable, can't be moved): lib/spirebound/house_portals.lua
FIXTURE_AID = 59900                    # scripts/spirebound/manor.lua refuses to let anyone move an item carrying it
BED, BOOKCASE_N, BOOKCASE_W, DRESSER, BENCH, WARDROBE = 2487, 2437, 2438, 2427, 2370, 2441
CHAIR_S, CHAIR_E, CHAIR_N, CHAIR_W = 2362, 2363, 2364, 2365
TABLE, ROUND_TABLE, BIG_TABLE, CHEST, POT_A, POT_B, CLOCK, DRAWER = 2315, 2316, 2314, 2472, 316, 321, 2445, 2431
DUMMY, MAILBOX, TROPHY_STAND, ARMOUR_RACK, WEAPON_RACK, BARREL, OVEN = 28559, 3501, 872, 6112, 6110, 2523, 2535
HEDGE, FLAGSTONE, LAMP_POST = 3681, 416, 8660
# section 8 of the housing design: lived-in rooms with ordinary Tibia things (paintings, tapestries, wall lamps on north
# and west walls, a laid table with candles, a chest at the foot of each bed, a bath in the bigger houses)
WALL_LAMP_H, WALL_LAMP_V = 2910, 2908
WALL_ART = [2654, 2657, 2642, 2596, 2601]            # tapestries and paintings (hang on a north wall)
CANDLES, PLATE, FOOD = 2912, 2905, [3582, 3600, 3607]
BATH, FOUNTAIN = 26077, 6389                 # the wooden tub with water in it; a small ornamented fountain
MOVABLE = {TABLE, ROUND_TABLE, BIG_TABLE, CHEST, POT_A, POT_B, CLOCK, DRAWER, DUMMY, TROPHY_STAND, ARMOUR_RACK, WEAPON_RACK,
           WARDROBE, BARREL, BATH, *S.FLOWERS}
LOCK = bytes([4]) + struct.pack("<H", FIXTURE_AID)          # OTBM_ATTR_ACTION_ID
PAD_ATTR = bytes([4]) + struct.pack("<H", PAD_AID)

GRADES = {
    "estate_garden": dict(label="garden estate", portals=2, price=1500),
    "estate_town": dict(label="town estate", portals=3, price=3000),
    "estate_grand": dict(label="grand estate", portals=4, price=5000),
}

# ---------------------------------------------------------------- the plans (front door on the west wall)
# Each storey: walls, rooms {role: rect}. Roles: hall, kitchen, bedroom, bedroom2, portals, trophy, study, lounge, dining,
# office.
PLANS = {
    # garden estates, 13 x 11, one storey, door (0, 5)
    "garden_a": dict(w=13, h=11, stairs=[], storeys=[dict(
        walls=[("v", 5, 1, 9, (2, 7)), ("h", 4, 6, 11, (9,))],
        rooms={"hall": (1, 1, 4, 9), "portals": (6, 1, 11, 3), "bedroom": (6, 5, 11, 9)})]),
    "garden_b": dict(w=13, h=11, stairs=[], storeys=[dict(
        walls=[("h", 4, 1, 11, (3, 9)), ("v", 6, 1, 3, ()), ("v", 7, 5, 9, (7,))],
        rooms={"kitchen": (1, 1, 5, 3), "portals": (7, 1, 11, 3), "hall": (1, 5, 6, 9), "bedroom": (8, 5, 11, 9)})]),
    "garden_c": dict(w=13, h=11, stairs=[], storeys=[dict(
        walls=[("v", 7, 1, 9, (3, 8)), ("h", 6, 1, 6, (3,)), ("h", 5, 8, 11, (10,))],
        rooms={"hall": (1, 1, 6, 5), "kitchen": (1, 7, 6, 9), "portals": (8, 1, 11, 4), "bedroom": (8, 6, 11, 9)})]),
    # town estates, 13 x 12, two storeys, door (0, 6)
    "town_a": dict(w=13, h=12, stairs=[(10, 2)], storeys=[
        dict(walls=[("v", 6, 1, 10, (3, 8)), ("h", 5, 7, 11, (9,))],
             rooms={"hall": (1, 1, 5, 10), "kitchen": (7, 1, 11, 4), "portals": (7, 6, 11, 10)}),
        dict(walls=[("v", 6, 1, 10, (3, 8)), ("h", 6, 7, 11, (8,)), ("h", 5, 1, 5, (3,))],
             rooms={"bedroom": (7, 1, 11, 5), "bedroom2": (7, 7, 11, 10), "study": (1, 1, 5, 4), "trophy": (1, 6, 5, 10)})]),
    "town_b": dict(w=13, h=12, stairs=[(10, 2)], storeys=[
        dict(walls=[("h", 4, 1, 11, (3, 8)), ("v", 6, 1, 3, ()), ("v", 5, 5, 10, (8,))],
             rooms={"kitchen": (1, 1, 5, 3), "lounge": (7, 1, 11, 3), "hall": (1, 5, 4, 10), "portals": (6, 5, 11, 10)}),
        dict(walls=[("h", 5, 1, 11, (2, 9)), ("v", 6, 1, 4, (3,)), ("v", 6, 6, 10, ())],
             rooms={"bedroom": (1, 1, 5, 4), "trophy": (7, 1, 11, 4), "bedroom2": (1, 6, 5, 10), "study": (7, 6, 11, 10)})]),
    # the grand estate, 15 x 13, three storeys, door (0, 6)
    "grand": dict(w=15, h=13, stairs=[(12, 2), (2, 10)], storeys=[
        dict(walls=[("v", 7, 1, 11, (3, 9)), ("h", 5, 8, 13, (10,))],
             rooms={"hall": (1, 1, 6, 11), "kitchen": (8, 1, 13, 4), "portals": (8, 6, 13, 11)}),
        dict(walls=[("v", 7, 1, 11, (2, 8)), ("h", 6, 1, 6, (4,)), ("h", 6, 8, 13, (11,))],
             rooms={"study": (1, 1, 6, 5), "lounge": (1, 7, 6, 11), "bedroom": (8, 1, 13, 5), "bedroom2": (8, 7, 13, 11)}),
        dict(walls=[("h", 6, 1, 13, (3, 11)), ("v", 7, 1, 5, (3,)), ("v", 7, 7, 11, (9,))],
             rooms={"bedroom": (1, 1, 6, 5), "trophy": (8, 1, 13, 5), "lounge": (1, 7, 6, 11), "study": (8, 7, 13, 11)})]),
    # gold mansions, 17 x 8: a south door (Crownhill, with the banker's office) and a north door (Oakridge)
    "mansion_s": dict(w=17, h=8, stairs=[(14, 2)], door="s", storeys=[
        dict(walls=[("v", 5, 1, 6, (5,)), ("v", 11, 1, 6, (5,))],
             rooms={"office": (1, 1, 4, 6), "hall": (6, 1, 10, 6), "dining": (12, 1, 15, 6)}),
        dict(walls=[("v", 5, 1, 6, (4,)), ("v", 11, 1, 6, (4,))],
             rooms={"bedroom": (1, 1, 4, 6), "study": (6, 1, 10, 6), "bedroom2": (12, 1, 15, 6)})]),
    "mansion_n": dict(w=17, h=8, stairs=[(14, 5)], door="n", storeys=[
        dict(walls=[("v", 6, 1, 6, (2,)), ("v", 11, 1, 6, (2,))],
             rooms={"lounge": (1, 1, 5, 6), "hall": (7, 1, 10, 6), "dining": (12, 1, 15, 6)}),
        dict(walls=[("v", 6, 1, 6, (3,)), ("v", 11, 1, 6, (3,))],
             rooms={"bedroom": (1, 1, 5, 6), "study": (7, 1, 10, 6), "bedroom2": (12, 1, 15, 6)})]),
}


class Fitter:
    """Places walls and furniture inside a house_building rectangle, in the plan's own coordinates."""

    def __init__(self, m, hid, x0, y0, w, h, z, mirror):
        self.m, self.hid, self.x0, self.y0, self.w, self.h, self.z, self.mirror = m, hid, x0, y0, w, h, z, mirror
        door = m.houses[hid]["door"]
        self.keep = {(door[0] + dx, door[1] + dy, z) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        self.keep |= {(door[0] + 2 * dx, door[1] + 2 * dy, z) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))}
        self.fixed = []
        self.stairkeep = set()

    def X(self, x):
        return self.x0 + (self.w - 1 - x if self.mirror else x)

    def P(self, x, y):
        return self.X(x), self.y0 + y

    def reserve_stairs(self, spots, z):
        for k, (sx, sy) in enumerate(spots):
            ax, ay = self.P(sx, sy)
            zz = z - k
            s = {(ax + dx, ay + dy, zz) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            s |= {(ax + dx, ay + dy, zz - 1) for dx in (-1, 0, 1) for dy in (-2, -1, 0, 1)}
            self.keep |= s
            self.stairkeep |= s

    def walls(self, walls, z, style):
        tiles, gaps_at = [], []
        for kind, a, b0, b1, gaps in walls:
            for b in range(b0, b1 + 1):
                x, y = (a, b) if kind == "v" else (b, a)
                p = self.P(x, y)
                if b in gaps:
                    gaps_at.append((p, kind))
                elif (p[0], p[1], z) not in self.stairkeep:     # never wall in a stair or its landing
                    tiles.append(p)
        self.m.autowall(tiles, z, style)
        for p in tiles:
            self.keep.add((p[0], p[1], z))
        for (gx, gy), kind in gaps_at:          # a doorway and the tiles in front of and behind it stay clear
            d = [(1, 0), (-1, 0)] if kind == "v" else [(0, 1), (0, -1)]
            self.keep |= {(gx, gy, z)} | {(gx + dx, gy + dy, z) for dx, dy in d}

    def free(self, x, y, z):
        """Nothing stands here yet (a rug or a floor border is not in the way: furniture stands on it)."""
        p = (x, y, z)
        its = self.m.items.get(p)
        if its and not all(i in _floorlike() for i, _a in its):
            return False
        return p in self.m.ground and p not in self.keep and self.m.house.get(p) == self.hid

    def put_abs(self, x, y, z, iid, attrs=b"", tall=False):
        spots = [(x, y)] + ([(x, y + 1)] if tall else [])
        if not all(self.free(sx, sy, z) for sx, sy in spots):
            return False
        if iid in MOVABLE:
            attrs = LOCK
            self.fixed.append((x, y, z))
        self.m.put(x, y, z, iid, attrs)
        return True

    def first(self, cands, z, iid, attrs=b"", tall=False):
        for x, y in cands:
            ax, ay = self.P(x, y)
            if self.put_abs(ax, ay, z, iid, attrs, tall):
                return (ax, ay)
        return None

    def take_fixtures_out(self):
        """A movable piece on a house tile would be thrown away by the engine: its tile leaves the house. First, a house set
        piece that the furniture placed after it has made into a wall comes out again (HB12)."""
        for p, iid in getattr(self, "stills", []):
            its = self.m.items.get(p, [])
            rest = [t for t in its if t[0] != iid]
            self.m.items[p] = rest
            if not leaves_way_open(self.m, self.hid, p[0], p[1], p[2]):
                if not rest:
                    self.m.items.pop(p, None)
                continue
            self.m.items[p] = its
        for p in self.fixed:
            self.m.house.pop(p, None)
        self.m.houses[self.hid]["size"] = sum(1 for v in self.m.house.values() if v == self.hid)


def _edge(rect):
    """The room's tiles along its walls, north row first, then west/east columns, then the south row."""
    x0, y0, x1, y1 = rect
    out = [(x, y0) for x in range(x0, x1 + 1)]
    out += [(x0, y) for y in range(y0 + 1, y1 + 1)] + [(x1, y) for y in range(y0 + 1, y1 + 1)]
    out += [(x, y1) for x in range(x0 + 1, x1)]
    return out


def _centre(rect):
    x0, y0, x1, y1 = rect
    return (x0 + x1) // 2, (y0 + y1) // 2


def _oven(f, z, cands):
    """The kitchen oven, a cooking station (QA1b); its point is what the cooking test and the dev checks look up."""
    if f.m.points.get(f"house_oven_{f.hid}"):
        return
    d = f.first(cands, z, OVEN)
    if d:
        f.m.points[f"house_oven_{f.hid}"] = (d[0], d[1], z)


def _lay_table(f, z, rect):
    """Plates, food and a lit candelabrum on the tables of a room (they stand on the table's fixture tile, locked)."""
    x0, y0, x1, y1 = rect
    tops = []
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ax, ay = f.P(x, y)
            its = [i for i, _a in f.m.items.get((ax, ay, z), [])]
            if its and its[0] in (TABLE, BIG_TABLE, ROUND_TABLE):
                tops.append((ax, ay))
    for i, (ax, ay) in enumerate(tops):
        f.m.put(ax, ay, z, CANDLES if i == 0 else (PLATE if i % 2 else FOOD[i % 3]), LOCK)


def _hang_room(f, z, rect, k):
    """Wall lamps on a room's west wall and a painting or tapestry on its north wall (never south or east: CLAUDE.md)."""
    import dungeon as DG
    xs = [f.P(rect[0], 0)[0], f.P(rect[2], 0)[0]]
    ax0, ax1 = min(xs), max(xs)
    ay0, ay1 = f.y0 + rect[1], f.y0 + rect[3]
    w, h = ax1 - ax0 + 3, ay1 - ay0 + 3
    DG.hang(f.m, ax0 - 1, ay0 - 1, w, h, z, every=4, h_item=WALL_ART[(f.hid + k) % len(WALL_ART)], v_item=WALL_LAMP_V, offset=2)
    DG.hang(f.m, ax0 - 1, ay0 - 1, w, h, z, every=4, h_item=WALL_LAMP_H, v_item=WALL_LAMP_V, offset=4)


def _furnish(f, z, role, rect, ctx):
    x0, y0, x1, y1 = rect
    cx, cy = _centre(rect)
    edge = _edge(rect)
    if role == "hall":
        for dy in (0, 1):
            f.first([(cx, cy + dy - 1)], z, TABLE)
            f.first([(cx - 1, cy + dy - 1)], z, CHAIR_E)
            f.first([(cx + 1, cy + dy - 1)], z, CHAIR_W)
        for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            f.first([c], z, POT_A if c[0] == x0 else POT_B)
        if ctx.get("ground") and ctx.get("mailbox", True) is not None:
            ctx["mailbox"] = ctx.get("mailbox") or f.first([(x0, y0 + 1), (x0 + 1, y0), (x1, y0 + 1)], z, MAILBOX)
        if ctx.get("ground") and not ctx.get("trophy_room"):
            for c in edge[1:]:
                if ctx.get("stands", 0) >= 2:
                    break
                if f.first([c], z, TROPHY_STAND):
                    ctx["stands"] = ctx.get("stands", 0) + 1
    elif role == "kitchen":
        _oven(f, z, edge)
        f.first([(cx, cy)], z, TABLE)
        f.first([(cx - 1, cy)], z, CHAIR_E)
        f.first([(cx + 1, cy)], z, CHAIR_W)
        for c in edge[::-1][:4]:
            f.first([c], z, BARREL)
        _still(f, z, edge, ("house_kettle_stand", "house_pantry_shelf", "house_herb_rack"))
    elif role in ("bedroom", "bedroom2"):
        beds = 1 if role == "bedroom" else 2
        for i in range(beds):
            spot = f.first([(x, y0) for x in range(x0 + 1 + 2 * i, x1)] + [(x0, y0)], z, BED, tall=True)
            if spot:                                   # a chest at the foot of the bed
                f.put_abs(spot[0], spot[1] + 2, z, CHEST)
        if role == "bedroom2" and ctx.get("bath"):
            f.first([c for c in edge if c[1] == y1] + edge, z, BATH)
        f.first([c for c in edge if c[1] == y0], z, DRESSER)
        f.first([c for c in edge if c[0] in (x0, x1)], z, WARDROBE)
        f.first([(x1, y1), (x0, y1)], z, POT_B)
        _still(f, z, edge, ("house_wash_stand",))
    elif role == "portals":
        n = ctx["portals"]
        pads = []
        for row in (cy, cy + 2, cy - 2, cy + 1, cy - 1):
            if len(pads) >= n:
                break
            for x in range(x0 + 1, x1 + 1, 2):
                if len(pads) < n:
                    ax, ay = f.P(x, row)
                    if f.free(ax, ay - 1, z) and f.put_abs(ax, ay, z, PAD, PAD_ATTR):
                        pads.append((ax, ay, z))
                        f.keep.add((ax, ay - 1, z))          # the way onto a pad stays open
        ctx["pads"] = pads
        for c in edge:
            ax, ay = f.P(*c)
            if f.free(ax, ay, z):
                f.m.sign(ax, ay, z, f"{n} house portals. The owner points each one at a spot by standing there and saying "
                         "!portal set <number>; step on a portal to travel. Two free moves per portal each season, then a "
                         "rising fee. Up to 4 guests may use them.")
                f.keep.add((ax, ay, z))
                break
    elif role == "trophy":
        ctx["trophy_room"] = True
        for c in edge[: max(1, len(edge) // 2)]:
            if ctx.get("stands", 0) >= 6:
                break
            if f.first([c], z, TROPHY_STAND):
                ctx["stands"] = ctx.get("stands", 0) + 1
        for _ in range(3):
            f.first(edge[::-1], z, ARMOUR_RACK)
        _still(f, z, edge[::-1], ("house_hound_bed",))
    elif role == "study":
        for c in [c for c in edge if c[1] == y0][:3]:
            f.first([c], z, BOOKCASE_N)
        f.first([(cx, cy)], z, BIG_TABLE)
        f.first([(cx - 1, cy)], z, CHAIR_E)
        f.first([(cx + 2, cy)], z, CHAIR_W)
        f.first([(x1, y1), (x0, y1)], z, CLOCK)
        _still(f, z, [c for c in edge if c[1] == y1] + edge, ("house_map_table",))
    elif role == "lounge":
        f.first([(cx, cy)], z, ROUND_TABLE)
        f.first([(cx - 1, cy)], z, CHAIR_E)
        f.first([(cx + 1, cy)], z, CHAIR_W)
        f.first([(cx, cy + 1)], z, CHAIR_N)
        f.first([c for c in edge if c[1] == y1], z, BENCH)
        f.first([(x0, y0), (x1, y0)], z, POT_A)
        _still(f, z, edge, ("house_shard_chime",))
    elif role == "dining":                        # a long table where the stairs leave room for it, and the kitchen oven
        _oven(f, z, [c for c in edge if c[1] == y0] + edge)
        for row in (cy, y1 - 1, y0 + 1):
            fits = [x for x in range(x0 + 1, x1) if all(f.free(*f.P(x, row + d), z) for d in (-1, 0, 1))]
            if len(fits) >= 2:
                for x in fits:
                    f.first([(x, row)], z, TABLE)
                    f.first([(x, row - 1)], z, CHAIR_S)
                    f.first([(x, row + 1)], z, CHAIR_N)
                break
        f.first([(x0, y1), (x1, y1)], z, CLOCK)
        _still(f, z, edge, ("house_kettle_stand", "house_pantry_shelf"))


def _still(f, z, cands, names):
    """HB12: the house set's still pieces (one tile, solid, fixed) against a room's walls, each where it leaves every
    walkable tile round it reachable from the others; a piece with no such spot is left out."""
    sp = _set()
    for name in names:
        for c in cands:
            ax, ay = f.P(*c)
            if f.free(ax, ay, z) and leaves_way_open(f.m, f.hid, ax, ay, z) and f.put_abs(ax, ay, z, sp[name]):
                f.stills = getattr(f, "stills", []) + [((ax, ay, z), sp[name])]
                break


_SOLID = None

# The house set pieces drawn bigger than their tile (their picture reaches past the left or top half of its 64 px cell in
# art/houseset/game/house_set_N.png): the tiles they draw over, as offsets from their own. A still piece there hides.
_DRAWS_OVER = {"house_hearth": ((-1, 0),), "house_songbird": ((-1, 0),),
               "house_statue": ((-1, 0), (0, -1), (-1, -1)), "house_chandelier": ((-1, 0), (0, -1), (-1, -1)),
               "house_chimney": ((-1, 0), (0, -1), (-1, -1))}


def under_big_piece(m, x, y, z):
    """Whether a big house set piece draws over (x, y, z): it stands east, south or south-east of it."""
    sp = _set()
    big = {sp[k]: v for k, v in _DRAWS_OVER.items() if k in sp}
    for iid, offs in big.items():
        for dx, dy in offs:
            if any(i == iid for i, _a in m.items.get((x - dx, y - dy, z), [])):
                return True
    return False


def _walk_ok(m, hid, p):
    global _SOLID
    if _SOLID is None:
        import wilds
        _SOLID = wilds.blockers()
    if p not in m.ground or m.ground[p] in _SOLID or (hid is not None and m.house.get(p) != hid):
        return False
    return not any(i in _SOLID for i, _a in m.items.get(p, []))


def leaves_way_open(m, hid, ax, ay, z, box=None):
    """A solid piece on (ax, ay) must not cut any walkable tile round it off from the others (walking inside house `hid`,
    or anywhere when hid is None), nor stand beside a stair, a ladder or a doorway."""
    me = (ax, ay, z)
    if under_big_piece(m, ax, ay, z):                          # hidden under a hearth, a statue or a chandelier
        return False
    near = [(ax + dx, ay + dy, z) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)]
    import mapgen
    beside_not = {mapgen.STAIRS_UP, mapgen.STAIRS_DOWN, mapgen.STAIRS_DOWN_SURFACE, mapgen.LADDER, mapgen.TRAPDOOR}
    beside_not |= {f[k] for f in mapgen.FAMILIES.values() for k in ("door_h", "door_v")}
    doors = {tuple(h["door"]) for h in m.houses.values() if h.get("door")}
    for q in near:                                             # never beside a way up or down, or a door
        if q in doors or m.ground.get(q) in beside_not or any(i in beside_not for i, _a in m.items.get(q, [])):
            return False
    near = [q for q in near if _walk_ok(m, hid, q)]
    if not near:
        return False
    seen, todo = {near[0]}, [near[0]]
    while todo and len(seen) < 3000:
        x, y, _ = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy, z)
                if box is not None and max(abs(q[0] - ax), abs(q[1] - ay)) > box:
                    continue
                if q != me and q not in seen and _walk_ok(m, hid, q):
                    seen.add(q)
                    todo.append(q)
    return all(n in seen for n in near)


def place_still(m, hid, rect, z, names, inside=False):
    """HB12 for hand-built houses (the manors): each named piece on the first free tile along the absolute room rect's
    walls (then anywhere inside it when `inside`) that leaves the way open."""
    sp = _set()
    x0, y0, x1, y1 = rect
    cands = _edge(rect) + ([(x, y) for y in range(y0 + 1, y1) for x in range(x0 + 1, x1)] if inside else [])
    if inside:                                                 # an open garden: start from its far corner, then round
        cands = cands[::-1]
    placed = []
    for name in names:
        for x, y in cands:
            p = (x, y, z)
            if inside and any(max(abs(x - q[0]), abs(y - q[1])) < 4 for q in placed):     # a garden's pieces spread out
                continue
            if p in m.ground and not m.items.get(p) and m.house.get(p) == hid and leaves_way_open(m, hid, x, y, z):
                m.put(x, y, z, sp[name])
                placed.append(p)
                break
    return placed


def settle_stills(m):
    """HB12, run by tools/mapgen.py once Map.finish has completed every object: the furniture is now in its final shape (a
    bed gains its second piece, a piece with no room is dropped), so each house set still piece that now walls a tile off
    from the rest comes out. Returns how many stayed and how many came out."""
    import make_house_set as HS
    still = {HS.SPARE[n] for n in HS.STILL}
    kept = out = 0
    for p in [p for p, its in m.items.items() if any(i in still for i, _a in its)]:
        its = m.items[p]
        rest = [t for t in its if t[0] not in still]
        m.items[p] = rest
        if leaves_way_open(m, None, p[0], p[1], p[2], box=12):
            m.items[p] = its
            kept += 1
        else:
            out += 1
            if not rest:
                m.items.pop(p, None)
    return kept, out


GARDEN_STILL = ("house_bee_skep", "house_dovecote", "house_clothes_line", "house_herb_rack")


def _dummy(f, z, rooms):
    for role in ("trophy", "hall", "lounge", "dining"):
        if role in rooms:
            for c in _edge(rooms[role]):
                d = f.first([c], z, DUMMY)
                if d:
                    return d
    return None


# ---------------------------------------------------------------- the first custom house set on the map (housing design 8)
def _set():
    import make_house_set as HS
    return HS.SPARE


_FLOORLIKE = None


def _floorlike():
    """The rug and border pieces: furniture may stand on them."""
    global _FLOORLIKE
    if _FLOORLIKE is None:
        _FLOORLIKE = {v for k, v in _set().items() if k.startswith(("rug_", "floor_parquet_border_"))}
    return _FLOORLIKE


def lay_rug(m, rect, z, way):
    """A Spire rug of nine pieces over the absolute rect (x0, y0, x1, y1), under whatever stands there (HOUSE_SET H3)."""
    sp = _set()
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = ("n" if y == y0 else "s" if y == y1 else "") + ("w" if x == x0 else "e" if x == x1 else "")
            if (x, y, z) in m.ground:
                m.items.setdefault((x, y, z), []).insert(0, (sp[f"rug_{way}_{n or 'c'}"], b""))


def lay_floor(m, rect, z, base, border=True):
    """A custom floor over the absolute rect; the parquet gets its dark border round the edge."""
    sp = _set()
    x0, y0, x1, y1 = rect
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x, y, z) not in m.ground:
                continue
            m.ground[(x, y, z)] = sp[base]
            side = ("n" if y == y0 else "s" if y == y1 else "") + ("w" if x == x0 else "e" if x == x1 else "")
            if border and side:
                m.items.setdefault((x, y, z), []).insert(0, (sp[f"floor_parquet_border_{side}"], b""))


def _abs(f, rect):
    xs = [f.P(rect[0], 0)[0], f.P(rect[2], 0)[0]]
    return min(xs), f.y0 + rect[1], max(xs), f.y0 + rect[3]


def dress_floor(m, f, z, grade, rooms):
    """Before the furniture: the parquet (town and grand estates), the rug, and the hearth against the hall's north wall."""
    sp = _set()
    way = {"estate_garden": "garden", "estate_town": "town", "estate_grand": "grand"}[grade]
    hall = _abs(f, rooms["hall"])
    if grade != "estate_garden":
        lay_floor(m, hall, z, "floor_parquet")
    w, h = hall[2] - hall[0] + 1, hall[3] - hall[1] + 1
    rw, rh = min(4, w - 2), min(3, h - 2)
    if rw >= 2 and rh >= 2:
        rx, ry = hall[0] + (w - rw) // 2, hall[3] - rh            # the rug in the hall's lower half
        lay_rug(m, (rx, ry, rx + rw - 1, ry + rh - 1), z, way)
    for x in range(hall[0] + 2, hall[2] + 1):                      # the hearth against the hall's north wall
        if f.put_abs(x, hall[1], z, sp["house_hearth"]):
            f.keep |= {(x - 1, hall[1], z), (x, hall[1] + 1, z), (x - 1, hall[1] + 1, z)}   # its left half and hearthstone
            break


def dress_set(m, f, z, grade, rooms, door, side, cat=None):
    """Place the set in a paid house by grade: garden estates a hearth, a green rug and a house plate; town estates add
    the parquet with its border, a chandelier and a red rug; the grand estate a blue rug, the songbird and the cat."""
    sp = _set()
    hall = _abs(f, rooms["hall"])
    if grade != "estate_garden":                                   # the chandelier over the hall's middle
        m.put((hall[0] + hall[2]) // 2, hall[1] + 2, z, sp["house_chandelier"])
    if grade == "estate_grand":
        for x, y in [(hall[2], yy) for yy in range(hall[1] + 1, hall[3])]:
            if f.put_abs(x, y, z, sp["house_songbird"]):
                break
        if cat:
            m.npcs.append((cat, ((hall[0] + hall[2]) // 2, hall[3] - 1, z)))
    dx, dy, dz = door                                              # the house plate on the wall beside the front door
    m.put(dx, dy - 1, dz, sp["house_plate"])


def estate(m, hid, name, x0, y0, z, side, style, grade, plan, floor_no=1, town=1, cat=None):
    """A paid house built from PLANS[plan] with its front door on `side` ("w" or "e"). Returns the door position."""
    g, P = GRADES[grade], PLANS[plan]
    w, h, levels = P["w"], P["h"], len(P["storeys"])
    mirror = side == "e"
    floor = "marble" if style == "white" else "wood"
    stairs = [((x0 + (w - 1 - sx if mirror else sx)), y0 + sy) for sx, sy in P["stairs"]]
    m.house_building(hid, name, x0, y0, w, h, z, town=town, rent=0, door_side=side, style=style, floor=floor, storeys=levels,
                     stair_spots=stairs or None)
    f = Fitter(m, hid, x0, y0, w, h, z, mirror)
    f.reserve_stairs(P["stairs"], z)
    ctx = {"portals": g["portals"], "bath": levels > 1}
    for k, st in enumerate(P["storeys"]):
        zz = z - k
        f.walls(st["walls"], zz, style)
        ctx["ground"] = k == 0
        if k == 0:
            dress_floor(m, f, zz, grade, st["rooms"])
        for role in ("portals", "trophy", "kitchen", "hall", "bedroom", "bedroom2", "study", "lounge"):
            if role in st["rooms"]:
                _furnish(f, zz, role, st["rooms"][role], ctx)
        for i, (role, rect) in enumerate(st["rooms"].items()):
            if role in ("hall", "kitchen"):
                _lay_table(f, zz, rect)
            _hang_room(f, zz, rect, i + k)
        if k == 0:
            _dummy(f, zz, st["rooms"])
    hall = P["storeys"][0]["rooms"]["hall"]
    for c in _edge(hall):
        ax, ay = f.P(*c)
        if f.free(ax, ay, z):
            m.sign(ax, ay, z, f"{name}, a {g['label']} ({g['price']} Spire Coins in the Spire Shop, no rent, kept by your account "
                   f"across seasons). {levels} storey{'s' if levels > 1 else ''}, {g['portals']} portals, a mailbox, 3 mannequins "
                   "(!mannequin), 6 trophy stands (!trophies), an exercise dummy, a kitchen oven, a Summoning Circle (!summon with "
                   "a Boss Sigil), Open House for 4 hours a day. Say !house inside for the list.")
            f.keep.add((ax, ay, z))
            break
    dress_set(m, f, z, grade, P["storeys"][0]["rooms"], m.houses[hid]["door"], side,
              cat=cat or ("Saffron" if grade == "estate_grand" and floor_no == 1 else None))
    f.take_fixtures_out()
    tour = None
    hx0, hy0, hx1, hy1 = hall
    for c in [(x, y) for y in range(hy0, hy1 + 1) for x in range(hx0, hx1 + 1)]:
        ax, ay = f.P(*c)
        p = (ax, ay, z)
        its = m.items.get(p) or []
        if p in m.ground and all(i in _floorlike() for i, _a in its) and m.house.get(p) == hid and p not in f.keep:
            tour = p
            break
    if tour is None:                                    # a full hall: any open tile of the house on the ground storey
        for p, v in sorted(m.house.items()):
            if v == hid and p[2] == z and all(i in _floorlike() for i, _a in m.items.get(p, [])) and p not in f.keep:
                tour = p
                break
    if len(ctx.get("pads", [])) < g["portals"]:
        raise ValueError(f"{name}: only {len(ctx.get('pads', []))} of {g['portals']} portal pads fit")
    m.house_info[hid] = dict(tier=grade, portals=ctx["pads"], tour=tour, floor=floor_no, door=m.houses[hid]["door"], fixtures=f.fixed)
    return m.houses[hid]["door"]


def front_garden(m, x0, y0, w, h, z, side, depth, rng, fountain=False):
    """The hedged front garden between a house (walls x0..x0+w-1) and its lane, `depth` tiles deep: a hedge on the lane
    side and both ends with a gate at the path, a flagstone path to the door, a lamp, flower beds and a tree. Nothing
    stands within 1 tile of the house or 2 tiles in front of its door. side = the house's door side."""
    door_y = y0 + h // 2
    cols = list(range(x0 - depth, x0)) if side == "w" else list(range(x0 + w, x0 + w + depth))
    lane_x = cols[0] if side == "w" else cols[-1]
    near = cols[-1] if side == "w" else cols[0]            # the column against the house wall stays clear
    for x in cols:
        for y in range(y0, y0 + h):
            m.ground[(x, y, z)] = m.pick("grass")
            m.clear_items(x, y, z)
        m.ground[(x, door_y, z)] = FLAGSTONE
    for y in range(y0, y0 + h):
        if abs(y - door_y) == 1:
            m.put(lane_x, y, z, LAMP_POST)                       # a lamp either side of the gate
        elif y != door_y:
            m.put(lane_x, y, z, HEDGE)
    for x in cols:
        if x not in (lane_x, near):
            m.put(x, y0, z, HEDGE)
            m.put(x, y0 + h - 1, z, HEDGE)
    inner = [(x, y) for x in cols for y in range(y0 + 1, y0 + h - 1) if x not in (lane_x, near) and abs(y - door_y) >= 2]
    step = 1 if side == "w" else -1
    lamp = (lane_x + step, door_y - 2)                         # a bench under the north wall of the garden
    tree = (lane_x + step, door_y + 3)
    if lamp in inner:
        m.put(lamp[0], lamp[1], z, BENCH)
    well = (lane_x + 2 * step, y0 + 2)
    if fountain and well in inner:
        m.put(well[0], well[1], z, FOUNTAIN)
        inner.remove(well)
        keeper = (lane_x + 2 * step, y0 + h - 3)                   # the grand estate's garden: the Keeper's statue
        if keeper in inner:
            m.put(keeper[0], keeper[1], z, _set()["house_statue"])
            inner.remove(keeper)
    if tree in inner:
        m.put(tree[0], tree[1], z, rng.choice(S.TREES_BROAD[:3]))
    # HB12: one garden piece from the house set (bee skep, dovecote, clothes line or herb rack), turn and turn about
    spot = next(((x, y) for (x, y) in inner[::-1] if (x, y) not in (lamp, tree) and leaves_way_open(m, None, x, y, z)), None)
    if spot:
        m.put(spot[0], spot[1], z, _set()[GARDEN_STILL[(x0 // 3 + y0) % len(GARDEN_STILL)]])
        inner.remove(spot)
    for (x, y) in inner:
        if (x, y) not in (lamp, tree) and (x + y) % 2 == 0:
            m.put(x, y, z, rng.choice(S.FLOWERS))


def quarter(m, x0, y0, w, h, z, estates, rng):
    """The Estates of Hearthgate: a low white wall round a green quarter, a gate in its north wall on the lane, the lane
    down the middle, and the estates with their front gardens either side. estates = [(hid, name, (hx, hy), side, style,
    grade, plan)]. Returns the gate's middle (x, y)."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            m.ground[(x, y, z)] = m.pick("grass")
            m.clear_items(x, y, z)
    lane_x = x0 + w // 2 - 1
    gate = {(lane_x + i, y0) for i in range(3)}
    m.walls(x0, y0, w, h, z, gaps=gate, style="white")
    for y in range(y0, y0 + h - 1):
        for i in range(3):
            m.ground[(lane_x + i, y, z)] = 870                           # a cobbled lane
            m.road_tiles.add((lane_x + i, y, z))
    for hid, name, (hx, hy), side, style, grade, plan in estates:
        P = PLANS[plan]
        estate(m, hid, name, hx, hy, z, side, style, grade, plan)
        depth = (hx - (lane_x + 3)) if side == "w" else (lane_x - (hx + P["w"]))
        front_garden(m, hx, hy, P["w"], P["h"], z, side, depth, rng, fountain=grade == "estate_grand")
    _quarter_green(m, x0, y0, w, h, z, lane_x, rng)
    plaque = (lane_x - 1, y0 + 1)
    m.sign(plaque[0], plaque[1], z, "The Estates of Hearthgate")
    m.points["estates_plaque"] = (plaque[0], plaque[1], z)
    m.points["estates_gate"] = (lane_x + 1, y0 - 1, z)
    for lvl in (z, z - 1, z - 2):
        m.zone("town", x0, y0, w, h, lvl)
    return lane_x + 1, y0


def _quarter_green(m, x0, y0, w, h, z, lane_x, rng):
    """HB16: the quarter's lawn dressed: a paved square with a fountain, benches and lamps at the lane's south end, and
    trees along the inside of the wall wherever nothing stands within a tile (CLAUDE.md clutter rules)."""
    sq_y = y0 + h - 3                                       # the last two rows before the south wall
    for yy in (sq_y, sq_y + 1):
        for xx in range(lane_x - 4, lane_x + 7):
            if (xx, yy, z) in m.ground and not m.items.get((xx, yy, z)):
                m.ground[(xx, yy, z)] = FLAGSTONE
                m.road_tiles.add((xx, yy, z))
    m.put(lane_x + 1, sq_y, z, FOUNTAIN)
    for xx in (lane_x - 3, lane_x + 5):
        m.put(xx, sq_y + 1, z, BENCH)
    for xx in (lane_x - 4, lane_x + 6):
        m.put(xx, sq_y, z, LAMP_POST)

    def clear_round(xx, yy):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                p = (xx + a, yy + b, z)
                if p in m.house or m.items.get(p) or p in m.road_tiles or m.ground.get(p) in (FLAGSTONE, 870):
                    return False
        return True
    spots = [(x0 + 2, yy) for yy in range(y0 + 3, y0 + h - 3, 4)] + [(x0 + w - 3, yy) for yy in range(y0 + 3, y0 + h - 3, 4)]
    spots += [(xx, y0 + h - 3) for xx in range(x0 + 3, x0 + w - 3, 4)]
    for xx, yy in spots:
        if clear_round(xx, yy):
            m.put(xx, yy, z, rng.choice(S.TREES_BROAD[:3]))


def mansion(m, hid, name, x0, y0, z, style, rent, plan, grand=False, banker=None, floor_no=1, town=1):
    """A gold mansion from PLANS[plan]: rooms on both storeys, one portal pad, one dummy; the grand one a banker's office."""
    P = PLANS[plan]
    w, h, side = P["w"], P["h"], P["door"]
    floor = "marble" if style == "white" else "wood"
    stairs = [(x0 + sx, y0 + sy) for sx, sy in P["stairs"]]
    m.house_building(hid, name, x0, y0, w, h, z, town=town, rent=rent, door_side=side, style=style, floor=floor, storeys=2,
                     stair_spots=stairs)
    f = Fitter(m, hid, x0, y0, w, h, z, False)
    f.reserve_stairs(P["stairs"], z)
    ctx = {"portals": 1, "mailbox": None}
    pads = []
    for k, st in enumerate(P["storeys"]):
        zz = z - k
        f.walls(st["walls"], zz, style)
        ctx["ground"] = k == 0
        rooms = st["rooms"]
        if "office" in rooms and grand and banker:
            ox0, oy0, ox1, oy1 = rooms["office"]
            for x in range(ox0, ox1 + 1):                        # the counter across the office, the banker behind it
                ax, ay = f.P(x, oy0 + 2)
                f.keep.add((ax, ay, zz))
                S.counter(m, ax, ay, 1, zz)
            bx, by = f.P(ox0 + 1, oy0 + 1)
            m.npcs.append((banker, (bx, by, zz)))
            m.points[f"house_banker_{hid}"] = (bx, by, zz)
            f.keep.add((bx, by, zz))
            f.first([(ox1, oy0), (ox0, oy0)], zz, CHEST)
            f.first([(ox0, oy1), (ox1, oy1)], zz, POT_A)
            f.first([(ox1, oy1)], zz, POT_B)
        if k == 0 and "hall" in rooms:
            for c in _edge(rooms["hall"])[1:]:
                ax, ay = f.P(*c)
                if f.put_abs(ax, ay, zz, PAD, PAD_ATTR):
                    pads = [(ax, ay, zz)]
                    break
        # housing design 10 (Jay, 2026-11-28: "the only ones you have to pre-furnish are the estates and manor"): a gold
        # mansion keeps its rooms, its beds, the portal, the dummy, the oven and the banker's office; the owner decorates
        for role in ("bedroom", "bedroom2"):
            if role in rooms:
                rx0, ry0, rx1, ry1 = rooms[role]
                for i in range(1 if role == "bedroom" else 2):
                    f.first([(x, ry0) for x in range(rx0 + 1 + 2 * i, rx1)], zz, BED, tall=True)
        if "dining" in rooms:
            _oven(f, zz, [c for c in _edge(rooms["dining"]) if c[1] == rooms["dining"][1]])
        if k == 0:
            _dummy(f, zz, rooms)
    f.take_fixtures_out()
    m.house_info[hid] = dict(tier="grand_mansion" if grand else "mansion", portals=pads, floor=floor_no)
    return m.houses[hid]["door"]


GUEST_W, GUEST_H = 9, 10          # HB20 (Jay: "make those decent sized house"): 7 x 8 inside, two storeys, two rooms each
# in the plan's own coordinates, front door at (0, 5) on the west wall (mirrored for an east door)
GUEST_PLAN = dict(stairs=[(6, 2)], storeys=[
    dict(walls=[("h", 4, 1, 7, (2,))], rooms={"kitchen": (1, 1, 7, 3), "hall": (1, 5, 7, 8)}),
    dict(walls=[("h", 4, 1, 7, (4,))], rooms={"lounge": (1, 1, 7, 3), "bedroom": (1, 5, 7, 8)})])


def guest_house(m, hid, name, x0, y0, z, style, side):
    """One of Spire Manor's two guest houses at its entrance (housing design 9-10): two storeys; downstairs a hall (the
    hearth, a rug, a table, one blue portal) and a kitchen, upstairs a sitting room and a bedroom; its door faces the
    walk (side "e" or "w"; the two are mirror images). The manor's owner keeps it or lets it for gold
    (scripts/spirebound/guest_houses.lua)."""
    w, h = GUEST_W, GUEST_H
    mirror = side == "e"
    f = None
    sx, sy = GUEST_PLAN["stairs"][0]
    m.house_building(hid, name, x0, y0, w, h, z, town=1, rent=0, door_side=side, style=style, floor="wood", storeys=2,
                     stair_spots=[(x0 + (w - 1 - sx if mirror else sx), y0 + sy)])
    f = Fitter(m, hid, x0, y0, w, h, z, mirror)
    f.reserve_stairs(GUEST_PLAN["stairs"], z)
    sp = _set()
    ctx = {"portals": 1, "mailbox": None}
    pads = []
    for k, st in enumerate(GUEST_PLAN["storeys"]):
        zz = z - k
        f.walls(st["walls"], zz, style)
        rooms = st["rooms"]
        ctx["ground"] = k == 0
        if k == 0:
            hx, hy = f.P(4, 5)                            # the hearth in the middle of the hall's north wall
            if f.put_abs(hx, hy, zz, sp["house_hearth"]):
                f.keep |= {(hx - 1, hy, zz), (hx, hy + 1, zz), (hx - 1, hy + 1, zz)}
            r0, r1 = f.P(3, 6), f.P(5, 7)                 # a green rug in front of it
            lay_rug(m, (min(r0[0], r1[0]), r0[1], max(r0[0], r1[0]), r1[1]), zz, "garden")
            px, py = f.P(4, 8)                            # the portal at the hall's south wall, facing the hearth
            if f.put_abs(px, py, zz, PAD, PAD_ATTR):
                pads = [(px, py, zz)]
                f.keep.add((px, py - 1, zz))
            for y in (6, 7):                              # a table with chairs by the far wall
                f.first([(6, y)], zz, TABLE)
                f.first([(7, y)], zz, CHAIR_W)
            f.first([(1, 8)], zz, POT_A)
            f.first([(7, 8)], zz, POT_B)
            _furnish(f, zz, "kitchen", rooms["kitchen"], ctx)
            _lay_table(f, zz, rooms["hall"])
        else:
            _furnish(f, zz, "bedroom", rooms["bedroom"], ctx)
            _furnish(f, zz, "lounge", rooms["lounge"], ctx)
        for rect in rooms.values():
            _hang_room(f, zz, rect, k)
    for c in [(1, 7), (1, 8), (2, 8)]:
        ax, ay = f.P(*c)
        if f.free(ax, ay, z):
            m.sign(ax, ay, z, f"{name}, part of Spire Manor. Its owner keeps it for guests, or lets it for gold with "
                   "!manor let; when it is to let, a tenant says !rent at its door. One portal (!portal).")
            f.keep.add((ax, ay, z))
            break
    dx, dy, dz = m.houses[hid]["door"]                    # the house plate beside the front door
    m.put(dx, dy - 1, dz, sp["house_plate"])
    f.take_fixtures_out()
    m.house_info[hid] = dict(tier="guest_house", portals=pads, door=m.houses[hid]["door"], fixtures=f.fixed)
    return m.houses[hid]["door"]
