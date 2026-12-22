"""Rentable inn rooms (roadmap QA24, Q20; design docs/superpowers/specs/2026-12-21-more-houses-and-inn-rooms-design.md).

Each town's inn gets three small locked rooms upstairs, cut out of the guest floor it already has, the rest left as the
landing and corridor. Every room is an ordinary house in the engine (renting, its door, the house list, !portal and the
Fortune Hall license all work as in a house) with the tier "room" (lib/spirebound/house_tiers.lua), which gives the
portal, the license and the workshop bench but no mannequins, trophy stands or Open House.

Room numbers: 2201 up in Hearthgate's inn, 2211 up in Millcross's (hamlet houses use 2001-2199). A room's rent is about a third of the cheapest house.
"""
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "tools"))
from mapgen import FAMILIES  # noqa: E402

RENT = 150
FIXED = {2358: 2362}                     # wooden chair (movable) -> cushioned chair (fixed in place, as house plans use)
LOOSE = {2519, 2523, 2472}               # barrels and a chest: movable, so they stay out of a rented room


def room(m, hid, name, town, x1, y1, x2, y2, z, wall, door, style, bed=None):
    """A room over the floor tiles x1..x2, y1..y2; `wall` the tiles of its new wall (laid here, `door` left open in it
    and given the style's door); the door tile and the room's floor are the house; the entry is the tile beyond the door."""
    gaps = {door}
    for x, y in wall:
        m.clear_items(x, y, z)
    m.autowall([p for p in wall if p not in gaps], z, style)
    horizontal = len({y for _x, y in wall}) == 1
    m.clear_items(door[0], door[1], z)
    m.put(door[0], door[1], z, FAMILIES[style]["door_h" if horizontal else "door_v"])
    tiles = [(x, y, z) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)]
    for p in tiles:
        m.house[p] = hid
        its = m.items.get(p)
        if its:                                  # the engine drops a movable thing on a house tile (and warns): the
            its = [(FIXED.get(i, i), a) for i, a in its if i not in LOOSE]   # inn's wooden chair becomes a fixed
            if its:                                                           # cushioned one, a barrel goes to the
                m.items[p] = its                                              # landing
            else:
                del m.items[p]
    m.house[(door[0], door[1], z)] = hid
    if horizontal:
        inside_y = y1 if y1 > door[1] else y2
        entry = (door[0], door[1] + (1 if inside_y < door[1] else -1))
    else:
        inside_x = x1 if x1 > door[0] else x2
        entry = (door[0] + (1 if inside_x < door[0] else -1), door[1])
    m.houses[hid] = {"name": name, "town": town, "rent": RENT, "entry": (entry[0], entry[1], z), "size": len(tiles) + 1,
                     "rect": (x1, y1, x2 - x1 + 1, y2 - y1 + 1, z), "door": (door[0], door[1], z)}
    m.house_info[hid] = dict(tier="room", portals=[], door=(door[0], door[1], z))
    if bed and not m.items.get((bed[0], bed[1], z)):
        m.put(bed[0], bed[1], z, 2487)


def hearthgate(m, R, z):
    """The Lantern & Lark's guest floor (maps/hearthgate.py): interior x 44-52, y 66-76, a wall down x 48 with the
    corridor gap at y 70-72, the stairs up at (52, 75). Two rooms in the west half either side of the corridor, one in
    the east half's north end."""
    def P(x, y):
        return R(x, y)
    x0 = P(44, 0)[0]
    y0 = P(0, 66)[1]
    X = lambda x: x0 + x - 44          # noqa: E731
    Y = lambda y: y0 + y - 66          # noqa: E731
    room(m, 2201, "The Lantern and Lark, room 1", 1, X(44), Y(66), X(47), Y(68), z,
         [(X(x), Y(69)) for x in range(44, 48)], (X(46), Y(69)), "timber")
    room(m, 2202, "The Lantern and Lark, room 2", 1, X(44), Y(74), X(47), Y(76), z,
         [(X(x), Y(73)) for x in range(44, 48)], (X(46), Y(73)), "timber")
    room(m, 2203, "The Lantern and Lark, room 3", 1, X(49), Y(66), X(52), Y(68), z,
         [(X(x), Y(69)) for x in range(49, 53)], (X(50), Y(69)), "timber")


def millcross(m, mx, my, z):
    """Millcross Inn's guest floor (maps/layout_floor1.py): interior x mx+19..30, y my+5..12, a wall down x mx+24 with
    the gap at y 8-9, the stairs at (mx+30, my+6). Two rooms in the west half either side of the gap, one at the east
    half's south end."""
    room(m, 2211, "Millcross Inn, room 1", 2, mx + 19, my + 5, mx + 23, my + 6, z,
         [(mx + x, my + 7) for x in range(19, 24)], (mx + 21, my + 7), "white", bed=(mx + 23, my + 5))
    room(m, 2212, "Millcross Inn, room 2", 2, mx + 19, my + 11, mx + 23, my + 12, z,
         [(mx + x, my + 10) for x in range(19, 24)], (mx + 21, my + 10), "white", bed=(mx + 23, my + 11))
    room(m, 2213, "Millcross Inn, room 3", 2, mx + 25, my + 11, mx + 30, my + 12, z,
         [(mx + x, my + 10) for x in range(25, 31)], (mx + 27, my + 10), "white", bed=(mx + 30, my + 12))
