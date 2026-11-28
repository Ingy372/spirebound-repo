"""Estates and gold mansions (DESIGN.md 7.3-7.6; docs/superpowers/specs/2026-11-28-housing-design.md).

Jay, 2026-11-28: "make another paid for house that is still decent for a range of prices from 10$-50 per house. it wouldnt
be a spire manor to any degree, but a good sized house varying in 1-3 stories"; gold mansions "dont have any special
features except maybe a bank in the big expensive ones."

estate(m, ...)  a paid house (garden 1 storey / town 2 / grand 3): fully furnished with fixed furniture, its portal pads,
                an exercise dummy, a mailbox, signs that say what each feature does (read on a !tour), and the spot a
                tour starts on.
mansion(m, ...) a gold mansion, 2 storeys, fixed furniture, one portal pad and one dummy; the grand one has a banker.

Both use Map.house_building (walls, storeys, stairs, roof) and record the house's tier, pads and tour spot in
m.house_info (HouseInfo in world_points.lua). Furniture the engine counts as movable (tables, chests, pots, the dummy)
stands on a tile taken out of the house and carries the fixture lock (as in maps/manor.py), so it can't be carried off.
Every house also gets a kitchen oven from Map.house_hearths.
"""
import struct

import scenery as S

PAD, PAD_AID = 10840, 59910            # a "dimensional portal" (walkable, can't be moved): lib/spirebound/house_portals.lua
FIXTURE_AID = 59900                    # scripts/spirebound/manor.lua refuses to let anyone move an item carrying it
BED, BOOKCASE_N, BOOKCASE_W, DRESSER, BENCH, WARDROBE = 2487, 2437, 2438, 2427, 2370, 2441
CHAIR_S, CHAIR_E, CHAIR_N, CHAIR_W = 2362, 2363, 2364, 2365
TABLE, ROUND_TABLE, BIG_TABLE, CHEST, POT_A, POT_B, CLOCK, DRAWER = 2315, 2316, 2314, 2472, 316, 321, 2445, 2431
DUMMY, MAILBOX, TROPHY_STAND, ARMOUR_RACK = 28559, 3501, 872, 6112
MOVABLE = {TABLE, ROUND_TABLE, BIG_TABLE, CHEST, POT_A, POT_B, CLOCK, DRAWER, DUMMY, TROPHY_STAND, ARMOUR_RACK, WARDROBE,
           *S.FLOWERS}
LOCK = bytes([4]) + struct.pack("<H", FIXTURE_AID)          # OTBM_ATTR_ACTION_ID
PAD_ATTR = bytes([4]) + struct.pack("<H", PAD_AID)

GRADES = {
    "estate_garden": dict(label="garden estate", portals=2, price=1500),
    "estate_town": dict(label="town estate", portals=3, price=3000),
    "estate_grand": dict(label="grand estate", portals=4, price=5000),
}


class Fitter:
    """Places furniture inside a house_building rectangle. (a, b) = a tiles along the door wall, b tiles deep."""

    def __init__(self, m, hid, x0, y0, w, h, z, side, storeys):
        self.m, self.hid, self.z, self.side, self.storeys = m, hid, z, side, storeys
        self.ix0, self.iy0, self.iw, self.ih = x0 + 1, y0 + 1, w - 2, h - 2
        self.A, self.B = (self.iw, self.ih) if side in ("n", "s") else (self.ih, self.iw)
        door = m.houses[hid]["door"]
        self.keep = {(door[0] + dx, door[1] + dy, z) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        self.keep |= {(door[0] + 2 * dx, door[1] + 2 * dy, z) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))}
        sy = y0 + h - 3 if side == "n" else y0 + 2       # Map.house_building's stair corners and landings
        for k in range(1, storeys):
            sx = x0 + w - 2 if k % 2 == 1 else x0 + 2
            zz = z - k + 1
            self.keep |= {(sx + dx, sy + dy, zz) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            self.keep |= {(sx + dx, sy + dy, zz - 1) for dx in (-1, 0, 1) for dy in (-2, -1, 0, 1)}
        self.fixed = []

    def at(self, a, b):
        if self.side == "n":
            return self.ix0 + a, self.iy0 + b
        if self.side == "s":
            return self.ix0 + a, self.iy0 + self.ih - 1 - b
        if self.side == "w":
            return self.ix0 + b, self.iy0 + a
        return self.ix0 + self.iw - 1 - b, self.iy0 + a

    def free(self, x, y, z):
        p = (x, y, z)
        return p in self.m.ground and not self.m.items.get(p) and p not in self.keep and self.m.house.get(p) == self.hid

    def put(self, x, y, z, iid, attrs=b"", tall=False):
        spots = [(x, y)] + ([(x, y + 1)] if tall else [])
        if not all(self.free(sx, sy, z) for sx, sy in spots):
            return False
        if iid in MOVABLE:
            attrs = LOCK
            self.fixed.append((x, y, z))
        self.m.put(x, y, z, iid, attrs)
        return True

    def first(self, cands, z, iid, attrs=b"", tall=False):
        """Put iid on the first free spot of cands [(a, b)]; returns the (x, y) used or None."""
        for a, b in cands:
            if 0 <= a < self.A and 0 <= b < self.B:
                x, y = self.at(a, b)
                if self.put(x, y, z, iid, attrs, tall):
                    return (x, y)
        return None

    def take_fixtures_out(self):
        """A movable piece on a house tile would be thrown away by the engine: its tile leaves the house."""
        for p in self.fixed:
            self.m.house.pop(p, None)
        self.m.houses[self.hid]["size"] = sum(1 for v in self.m.house.values() if v == self.hid)


def _pads(f, z, n):
    """n portal pads in a row along the back wall of the entry level (a lit row of 'dimensional portals')."""
    pads = []
    row = f.B - 1
    for b in (row, row - 1, row - 2):
        for a in range(1, f.A - 1, 2):
            if len(pads) < n:
                x, y = f.at(a, b)
                if f.put(x, y, z, PAD, PAD_ATTR):
                    pads.append((x, y, z))
        if len(pads) >= n:
            break
    if len(pads) < n:
        raise ValueError(f"house {f.hid}: only {len(pads)} of {n} portal pads fit")
    return pads


def _sign(f, z, cands, text):
    """A sign on a free spot along a wall (b = 0 row first): what the feature beside it does."""
    for a, b in cands:
        if 0 <= a < f.A and 0 <= b < f.B:
            x, y = f.at(a, b)
            if f.free(x, y, z):
                f.m.sign(x, y, z, text)
                return (x, y)
    return None


def estate(m, hid, name, x0, y0, w, h, z, side, style, storeys, grade, floor_no=1):
    """A paid house. Returns the door position."""
    g = GRADES[grade]
    floor = "marble" if style == "white" else "wood"
    m.house_building(hid, name, x0, y0, w, h, z, town=1, rent=0, door_side=side, style=style, floor=floor, storeys=storeys)
    f = Fitter(m, hid, x0, y0, w, h, z, side, storeys)
    A, B = f.A, f.B
    pads = _pads(f, z, g["portals"])
    _sign(f, z, [(0, B - 2), (A - 1, B - 2), (0, B - 3)],
          f"{g['portals']} house portals. The owner points each one at a spot by standing there and saying !portal set <number>; "
          "step on a portal to travel. Two free moves per portal each season, then a rising fee. Up to 4 guests may use them.")
    # the front room: a long table with chairs, the dummy in a corner, the mailbox by the door
    mid = A // 2
    for b in (2, 3):
        f.first([(mid - 1, b)], z, TABLE)
        f.first([(mid, b)], z, TABLE)
    f.first([(mid - 2, 2)], z, CHAIR_E)
    f.first([(mid + 1, 2)], z, CHAIR_W)
    f.first([(mid - 2, 3)], z, CHAIR_E)
    f.first([(mid + 1, 3)], z, CHAIR_W)
    d = f.first([(A - 1, 1), (0, 1), (A - 1, 2)], z, DUMMY)
    _sign(f, z, [(A - 1, 0), (A - 2, 0), (0, 0)], "An exercise dummy: train your skills here at the town's rate (use it with a training weapon).")
    f.first([(1, 0), (0, 0), (2, 0)], z, MAILBOX)
    f.first([(0, 2), (0, 3)], z, TROPHY_STAND)
    f.first([(A - 1, 3), (A - 1, 4)], z, TROPHY_STAND)
    f.first([(0, 4), (A - 1, 5)], z, ARMOUR_RACK)
    _sign(f, z, [(1, 0), (2, 0), (3, 0)], f"{name}, a {g['label']} ({g['price']} Spire Coins in the Spire Shop, no rent, kept by "
          "your account across seasons). A mailbox, 3 mannequins (!mannequin), 6 trophy stands (!trophies), a Summoning "
          "Circle (!summon with a Boss Sigil), a kitchen oven, Open House for 4 hours a day. Say !house inside for the list.")
    # upstairs (or the back of a one-storey estate): beds, wardrobes, a reading corner
    top = z - (storeys - 1)
    for k in range(1, storeys):
        zz = z - k
        f.first([(1, 1), (A - 2, 1), (1, 3)], zz, BED, tall=True)
        f.first([(3, 1), (A - 4, 1)], zz, BED, tall=True)
        f.first([(0, 1), (0, 2)], zz, DRESSER)
        f.first([(A - 1, 1), (A - 1, 2)], zz, WARDROBE)
        f.first([(2, B - 1), (3, B - 1)], zz, BOOKCASE_N if f.side in ("n", "s") else BOOKCASE_W)
        f.first([(mid, B - 3), (mid, 3)], zz, ROUND_TABLE)
        f.first([(mid - 1, B - 3), (mid - 1, 3)], zz, CHAIR_E)
        f.first([(mid + 1, B - 3), (mid + 1, 3)], zz, CHAIR_W)
        f.first([(A - 2, B - 1), (1, B - 1)], zz, POT_A)
    if storeys == 1:
        f.first([(A - 2, B - 4), (A - 2, B - 5), (1, B - 4)], z, BED, tall=True)
        f.first([(A - 1, B - 4), (A - 1, B - 5)], z, DRESSER)
    f.first([(0, 1), (A - 1, 1)], z, POT_B)
    f.take_fixtures_out()
    tour = None
    for a, b in ((mid, 1), (mid - 1, 1), (mid, 4), (1, 1)):
        x, y = f.at(a, b)
        if (x, y, z) in m.ground and not m.items.get((x, y, z)) and m.house.get((x, y, z)) == hid:
            tour = (x, y, z)
            break
    m.house_info[hid] = dict(tier=grade, portals=pads, tour=tour, floor=floor_no, top=top, dummy=d, door=m.houses[hid]["door"])
    return m.houses[hid]["door"]


def mansion(m, hid, name, x0, y0, w, h, z, side, style, rent, grand=False, banker=None, floor_no=1):
    """A gold mansion: 2 storeys, fixed furniture, one portal pad, one dummy; the grand one has a banker by its door."""
    floor = "marble" if style == "white" else "wood"
    m.house_building(hid, name, x0, y0, w, h, z, town=1, rent=rent, door_side=side, style=style, floor=floor, storeys=2)
    f = Fitter(m, hid, x0, y0, w, h, z, side, 2)
    A, B = f.A, f.B
    pads = _pads(f, z, 1)
    mid = A // 2
    for a in range(mid - 2, mid + 2):
        f.first([(a, 3)], z, TABLE)
    for a in range(mid - 2, mid + 2):
        f.first([(a, 2)], z, CHAIR_S)
        f.first([(a, 4)], z, CHAIR_N)
    f.first([(1, 1), (A - 2, 1)], z, DUMMY)
    for a in (0, A - 1):
        f.first([(a, 2), (a, 3)], z, TROPHY_STAND)
    f.first([(2, 0), (3, 0)], z, BOOKCASE_N if side in ("n", "s") else BOOKCASE_W)
    f.first([(A - 3, 0), (A - 4, 0)], z, CLOCK)
    if grand and banker:
        bx, by = f.at(A - 2, 2)
        m.npcs.append((banker, (bx, by, z)))
        m.points[f"house_banker_{hid}"] = (bx, by, z)
        f.keep.add((bx, by, z))
    zz = z - 1
    for a in (1, 4, A - 5, A - 2):
        f.first([(a, 1)], zz, BED, tall=True)
    f.first([(0, 1), (0, 2)], zz, DRESSER)
    f.first([(A - 1, 1), (A - 1, 2)], zz, WARDROBE)
    f.first([(mid, B - 2)], zz, BIG_TABLE)
    f.first([(mid - 1, B - 2)], zz, CHAIR_E)
    f.first([(mid + 1, B - 2)], zz, CHAIR_W)
    f.first([(2, B - 1), (3, B - 1)], zz, BOOKCASE_N if side in ("n", "s") else BOOKCASE_W)
    f.take_fixtures_out()
    m.house_info[hid] = dict(tier="grand_mansion" if grand else "mansion", portals=pads, floor=floor_no)
    return m.houses[hid]["door"]
