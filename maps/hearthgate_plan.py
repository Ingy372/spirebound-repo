"""Hearthgate v4.1 (docs/design/hearthgate_v4_plan.md, 2026-11-27): the tile plan, in one place.

Read by the builder (maps/hearthgate.py) and by the checker (tools/hearthgate_plan_check.py), so the two can never
disagree. Coordinates are town-relative: x 0..111 west to east, y 0..95 north to south (the town's top-left corner is
TOWN in maps/floor1_plan.py). Rectangles are (x, y, w, h) and include their walls. Doors are the doorway tile.

v4.1 (Jay, 2026-11-27): "make it more of an 8 sided wall instead of slightly cut corners", "the town is grey, brighten it
up some", "build the depot in the center of town in the same circular layout ... combine the depot and the spawn in
area. the home or depot of floor 1 should feel busy and alive", and the Green's pond "needs some detail work. it can also
be just a few tiles bigger". So: the corners are cut twice as deep, the ground between buildings is grass with paved
streets, and the Hearth is now the round court at the plaza's centre: the Hearthstone in the middle, twenty depot
lockers facing it, the bank and Vesper at counters on its sides. The big hall north of the plaza is the Climbers'
Temple (chapel, trading gallery, Hall of Climbers).

Why the shops sit where they do: from the Hearthstone a door must be at most 25 steps away (Jay's goal: short walks).
On a 33-tile plaza that only works where the four avenues leave it, so every shop building stands at an avenue's
mouth with its doors on the plaza side. The Crown Quarter (45 steps) hugs the street along the temple's east side.
"""

W, H = 112, 96
CUT = 24                         # the wall's corners are cut off this far: a real eight-sided city (was 12)
GATES = {"n": [(x, 0) for x in range(55, 59)], "s": [(x, 95) for x in range(55, 59)],
         "w": [(0, y) for y in range(48, 51)], "e": [(111, y) for y in range(48, 51)]}

HEARTHSTONE = (56, 49)           # spawn and respawn point, at the centre of the Hearth (temple_hearthgate)
PLAZA_C, PLAZA_R = (56.5, 49.0), 16.0


def inside_wall(x, y):
    """On or inside the city wall (the octagon)."""
    return (0 <= x < W and 0 <= y < H and x + y >= CUT and (W - 1 - x) + y >= CUT
            and x + (H - 1 - y) >= CUT and (W - 1 - x) + (H - 1 - y) >= CUT)


def wall_tiles():
    """The octagon's outline: every inside tile with an outside neighbour (2 tiles thick on the diagonals, which is
    how a diagonal wall is drawn: a staircase of pieces)."""
    out = set()
    for y in range(H):
        for x in range(W):
            if inside_wall(x, y) and any(not inside_wall(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                out.add((x, y))
    return out


def in_plaza(x, y):
    return (x - PLAZA_C[0]) ** 2 + (y - PLAZA_C[1]) ** 2 <= PLAZA_R ** 2


# ------------------------------------------------------------------ streets (painted on the grass)
# marble 409 = the avenues and the plaza, flagstone 416 = the high roads, cobble 870 = the lanes
STREETS = {
    "North Avenue": ((55, 1, 4, 11), 409),           # north gate to the temple's north archway
    "South Avenue": ((55, 65, 4, 30), 409),          # plaza to the south gate
    "West High Road": ((1, 48, 40, 3), 416),
    "East High Road": ((73, 48, 38, 3), 416),
    "North Lane": ((16, 10, 80, 2), 870),            # the Northside doors
    "Temple West Street": ((42, 12, 2, 26), 870),
    "Temple East Street": ((70, 12, 2, 27), 870),    # the Crown Quarter's doors open onto it
    "Crown Lane": ((72, 20, 33, 2), 870),            # between the two rows of Crown Row
    "Green Lane": ((10, 16, 2, 32), 870),            # Greenside's west houses
    "Lantern Lane": ((2, 59, 26, 2), 870),
    "Lantern Close": ((11, 68, 17, 3), 870),
    "Lantern Cut": ((27, 51, 3, 30), 870),           # north-south through Lantern Row
    "Southgate Lane": ((14, 81, 41, 3), 870),
    "Coach Lane": ((59, 75, 12, 3), 870),
    "Coach Cut": ((70, 78, 2, 5), 870),
    "Manor Lane": ((70, 83, 20, 2), 870),            # the houses south of the manor's grounds
    "Manor Walk": ((91, 51, 3, 1), 409),             # East High Road to the manor gate (the walk inside is the grounds)
}

# ------------------------------------------------------------------ the Hearth: the round hall at the plaza's centre
# Jay, 2026-11-27: "make the depot (middle of town) a building. make it circular as you can ... this will be the main hub
# of the city. i will set the top floor as the waypoint for teleport crystals and it will also have the monument".
# Then (same day): "flip the floor plan. i think the actual bank booths in the setup you have should be on the second
# floor". Ground floor: the Hearthstone (where you appear, and where Waycrystals bring you: point hearth_waypoint),
# the Monument, the Floor Beacon, the Arena Champion and the free stalls; the four avenues enter by archways and
# stairs go up on both sides. Second floor: sixteen lockers facing the middle from the north and south, the bank's
# counter on the west side, Broker Nell and Vesper on the east. A round red roof over it all.
HEARTH_R = 14.5                  # the wall stands on the rim of this circle round PLAZA_C


def hearth_tiles():
    """(inside, wall): every tile of the round hall, and the ring of wall round it (an inside tile with an outside
    neighbour: a staircase of pieces, like the city wall)."""
    cx, cy = PLAZA_C
    inside = {(x, y) for x in range(int(cx - HEARTH_R) - 1, int(cx + HEARTH_R) + 2)
              for y in range(int(cy - HEARTH_R) - 1, int(cy + HEARTH_R) + 2)
              if (x - cx) ** 2 + (y - cy) ** 2 <= HEARTH_R ** 2}
    wall = {(x, y) for (x, y) in inside if any((x + a, y + b) not in inside for a in (-1, 0, 1) for b in (-1, 0, 1))}
    return inside, wall


def hearth_arch(x, y):
    """The four archways where the avenues come in (ground floor only)."""
    return (55 <= x <= 58) or (48 <= y <= 50)


HEARTH_COURT = (42, 35, 30, 29)  # the hall's bounding box
# The depot floor (level 6), redone after Jay's playtest (2026-11-27: "design flaw in the banks. players use them for
# trading and showing off. if i can get behind the bank the way i am, i can steal player items"). Nobody can stand
# behind a locker or a counter any more: the lockers back onto two straight inner walls (the crescents behind them are
# sealed), and the bank and broker counters close off small rooms against the round wall that only their NPCs stand in.
DEPOT_ROWS = [(48, 42, "s"), (59, 42, "s"), (48, 56, "n"), (59, 56, "n")]    # first locker; four booths each
DEPOT_SWITCH = (54, 43)          # the locker nearest the Hearthstone: its switch tile (point depot_hearthgate)
HEARTH_INNER_WALLS = ([(x, 41) for x in range(48, 66)] + [(x, 57) for x in range(48, 66)]   # behind the lockers
                      + [(46, 43), (46, 44), (67, 43), (67, 44), (46, 54), (46, 55), (67, 54), (67, 55)]  # row ends
                      + [(x, 50) for x in (45, 46, 47)] + [(x, 50) for x in (66, 67, 68)]               # counter rooms
                      + [(46, 44), (67, 44)])
HEARTH_COUNTERS = [(47, 45, 5), (66, 45, 5)]                                 # vertical, (x, top y, length)
BANK_NPCS = {"Banker Tolliver": (46, 46), "Trader Osric": (46, 48), "Broker Nell": (67, 46)}
VESPER = (67, 48)
HEARTH_POINTS = {"depot_hearthgate": DEPOT_SWITCH, "hearth_bank": (48, 46), "hearth_trader": (48, 48),
                 "trade_hall": (48, 47), "shop_bank": (48, 46)}
HEARTH_BRAZIERS = [(54, 47), (59, 47), (54, 51), (59, 51)]   # on the corners of the Hearthstone's frame (x 54..59)
HEARTH_STAIRS = {"hearth_up_west": (45, 52, 7), "hearth_up_east": (68, 52, 7)}
# the ground floor round the Hearthstone (the lockers and bank above use the same x, y on level 6)
WAYPOINT = HEARTHSTONE          # where a Floor 1 Waycrystal brings you (tools/crystals.py TOWN_POINT)
MONUMENT = (51, 39)              # hero statue; its sign beside it; point "monument" one tile south
BEACON_BOWLS = [(62, 41), (64, 42), (66, 44), (67, 46)]
NOTICE_BOARD = (53, 37)          # against the round wall (Jay: no floating blackboards)
ARENA_STATUE = (52, 59)
STALLS = [(47, 44), (64, 54), (47, 54), (62, 59)]     # free trading stalls, 3 counters each
FOUNTAIN = (49, 32)              # in the temple garden, just north of the Hearth

# ------------------------------------------------------------------ the Climbers' Temple, north of the plaza
TEMPLE = (44, 12, 26, 19)        # interior x 45..68, y 13..29; three levels
TEMPLE_ARCHES = [(56, 12), (57, 12)] + [(x, 30) for x in range(55, 59)] + [(44, y) for y in (21, 22, 23)] + \
                [(69, y) for y in (21, 22, 23)]
TEMPLE_TOWER = (49, 18, 16, 11)  # level 3, the Hall of Climbers
TEMPLE_STAIRS = {"hearth_west": (45, 17, 7), "hearth_east": (68, 28, 7), "hearth_hall": (62, 24, 6)}
PRIEST = (61, 18)
TEMPLE_GARDEN = (44, 31, 26, 2)  # flower beds between the temple and the plaza

# ------------------------------------------------------------------ shops: six buildings at the avenue mouths
# rooms: (shop name, keeper, kind, room interior (x, y, w, h), door, side). A room's counter stands 3 tiles in from its
# door, the keeper behind it. "split" is the inner wall between the two rooms.
SHOP_BLOCKS = [
    dict(rect=(31, 38, 10, 10), style="brick", split=("y", 42), tall=True, rooms=[
        ("Weaponsmith", "Weaponsmith Garrick", "weapons", (32, 39, 8, 3), (40, 40), "e"),
        ("Armorer", "Armorer Hesta", "armor", (32, 43, 8, 4), (40, 45), "e")]),
    dict(rect=(31, 51, 10, 10), style="sand", split=("y", 56), tall=False, rooms=[
        ("General Store", "Merchant Wenna", "general", (32, 52, 8, 4), (40, 53), "e"),
        ("Quartermaster's Stores", "Quartermaster Bryn", "general", (32, 57, 8, 3), (40, 58), "e")]),
    # HB20: the two east shops are 7 wide (were 10), so Spire Manor's entrance has room for two matching guest houses
    dict(rect=(73, 39, 7, 9), style="stone", split=("y", 43), tall=True, rooms=[
        ("Runewright", "Runewright Mael", "runes", (74, 40, 5, 3), (73, 41), "w"),
        ("Fletcher", "Fletcher Tamsin", "fletcher", (74, 44, 5, 3), (73, 45), "w")]),
    dict(rect=(73, 51, 7, 10), style="timber", split=("y", 56), tall=False, rooms=[
        ("Alchemist", "Alchemist Ivo", "alchemist", (74, 52, 5, 4), (73, 53), "w"),
        ("Tailor", "Tailor Quill", "tailor", (74, 57, 5, 3), (73, 58), "w")]),
    dict(rect=(60, 65, 11, 10), style="brick", split=("y", 69), tall=True, rooms=[
        ("Housewright's Workshop", "Housewright Orla", "plain", (61, 66, 9, 3), (60, 67), "w"),
        ("Post Office", "Postmaster Hobb", "post", (61, 70, 9, 4), (60, 71), "w")]),
]
INN = dict(rect=(43, 65, 11, 13), door=(53, 67), side="e", style="timber")    # The Lantern & Lark, rooms upstairs
GUARDHOUSE = dict(rect=(60, 2, 9, 8), door=(60, 6), side="w", captain=(59, 8))

# ------------------------------------------------------------------ the Crown Quarter (north-east)
ASCENDANCY = dict(rect=(74, 22, 12, 9), door=(74, 26), side="w", npc=(78, 26))
HUNTERS_HALL = dict(rect=(74, 31, 14, 8), door=(74, 35), side="w", ladder=(86, 32))
GUILD_HALL = dict(rect=(84, 39, 13, 9), door=(90, 47), side="s", stairs=(95, 41))
TRAINING_YARD = dict(rect=(98, 37, 11, 11), gaps=[(99, 47), (100, 47)], point=(103, 42))

# ------------------------------------------------------------------ Spire Manor in its own walled grounds (south-east)
# HB20 (2026-11-28, Jay: "make those decent sized house ... try to make it uniform and pretty"): everything on one
# north-south line, x 92: the gate on the East High Road, the walk between the two guest houses, the Keeper's statue
# between their doors, the manor's front door. The grounds are the forecourt (the guest houses are its two front
# corners) and two matching side gardens, each with a small pond; the manor's own walls close it at the back (the
# city wall's cut corner leaves no room for a wall behind it).
MANOR_GROUNDS = dict(rect=(81, 52, 23, 11), gate=[(91, 52), (92, 52), (93, 52)])     # the forecourt
MANOR_AT = (81, 63)              # maps/manor.py lays the 22 x 16 house here; its door is at (92, 63)
SPIRE_GARDENS = (105, 52, 5, 10)  # a strip of public garden east of the guest houses

# ------------------------------------------------------------------ yards and green places
COACH_YARD = dict(rect=(60, 82, 10, 11), gap=(60, 87), ferro=(64, 87), carriage=(64, 86))
OLD_WELL = (2, 62, 9, 9)         # the Underkeep grate stays at (5, 66): the Underkeep's exit lands at (5, 68)
GRATE = (5, 66)
GREEN = (13, 15, 17, 20)         # Hearthgate Green, with its pond
GREEN_PATHS = [(13, 21, 17, 1), (17, 15, 1, 20)]
POND = dict(c=(24, 28), rx=4, ry=3, pier=(24, 24, 1, 3))    # the pond, and a little wooden pier from its north shore
POCKET_GARDEN = (49, 84, 5, 9)

# ------------------------------------------------------------------ 29 houses in seven streets (maps/house_plans.py
# gives every lot its own plan). (lot x, y, w, h, door side, storeys, wall style)
HOUSES = [
    ("Northside", 1600, [(25, 2, 8, 8, "s", 1, "timber"), (34, 2, 8, 8, "s", 2, "brick"), (43, 2, 8, 8, "s", 1, "sand"),
                         (70, 2, 8, 8, "s", 1, "timber"), (79, 2, 8, 8, "s", 2, "brick")]),
    # HB5: Crown Row 1+2 and 4+5 are now the two gold mansions (MANSIONS); None keeps every later house's number
    ("Crown Row", 3200, [None, None, (92, 13, 7, 7, "s", 2, "white"), None, None]),
    ("Greenside", 1800, [(2, 27, 8, 8, "e", 1, "timber"), (2, 36, 8, 8, "e", 1, "sand"), (32, 13, 8, 8, "w", 1, "brick"),
                         (32, 22, 8, 8, "w", 1, "timber"), (13, 37, 8, 8, "n", 1, "sand"), (22, 37, 8, 8, "n", 1, "brick")]),
    ("Lantern Row", 1200, [(3, 52, 7, 7, "n", 1, "brick"), (11, 52, 7, 7, "n", 1, "timber"), (19, 52, 7, 7, "n", 1, "sand"),
                           (12, 61, 7, 7, "n", 1, "timber"), (20, 61, 7, 7, "n", 1, "brick"),
                           (12, 71, 7, 7, "n", 1, "sand"), (20, 71, 7, 7, "n", 1, "timber")]),
    ("Southgate Row", 1600, [(22, 84, 8, 8, "n", 2, "sand"), (31, 84, 8, 8, "n", 1, "timber"),
                             (40, 84, 8, 8, "n", 2, "brick")]),
    ("Manor Lane", 1800, [(71, 85, 8, 8, "n", 1, "timber"), (80, 85, 8, 8, "n", 2, "white")]),
    ("Garden Row", 1800, [None]),                     # HB11: its number is Spire Manor's second guest house (GUEST_HOUSES)
]

# what a player should reach quickly; the checker measures each one (the tile in front of the door)
SERVICES = {
    "Stairs to depot + bank (W)": (46, 52), "Stairs to depot + bank (E)": (67, 52), "Priest Odran": (61, 19),
    "Weaponsmith": (41, 40), "Armorer": (41, 45), "General Store": (41, 53), "Quartermaster": (41, 58),
    "Runewright": (72, 41), "Fletcher": (72, 45), "Alchemist": (72, 53), "Tailor": (72, 58),
    "Housewright": (59, 67), "Post Office": (59, 71), "Inn": (54, 67),
    "Ascendancy": (73, 26), "Hunters' Hall": (73, 35), "Guild Hall": (90, 48), "Training Yard": (99, 48),
    "Spire Manor": (92, 51), "Coach Yard": (59, 87), "Underkeep grate": (5, 67),
}
SHOP_GOAL, CROWN_GOAL = 25, 45
CROWN = ("Ascendancy", "Hunters' Hall", "Guild Hall", "Training Yard")
SHOPS = ("Weaponsmith", "Armorer", "General Store", "Quartermaster", "Runewright", "Fletcher", "Alchemist", "Tailor",
         "Housewright", "Post Office", "Inn")

# ------------------------------------------------------------------ the gold mansions (DESIGN.md 7.3, HB5)
# Crown Row's four corner houses became two gold mansions (17 x 8, two storeys of rooms; maps/estates.py).
# (house id, name, lot top-left, wall style, plan, grand: has the banker's office)
MANSIONS = [
    (6, "Crownhill Mansion", (74, 12), "white", "mansion_s", True),
    (9, "Oakridge Mansion", (89, 23), "sand", "mansion_n", False),
]
MANSION_SIZE = (17, 8)
MANSION_BANKER = "Banker Roswyn"
MANOR_GATE_SIGN = (90, 51)       # beside the manor's gate: names its owner (scripts/spirebound/paid_houses.lua)

# ------------------------------------------------------------------ the manor's guest houses (housing design 9, HB11)
# Jay, 2026-11-28: "spire manor should also include 2 full guest houses that are located on the ground". The grounds' wall
# takes in Manor Walk and the Spire Gardens' west end (north annex, the gate moves to the East High Road) and Garden Row
# (east annex). (x, y, w, h) each; the wall runs round the whole shape.
# HB15 (Jay, 2026-11-28: "for the mannor i would like the two guest houses to be at the entrance ... try to make it
# uniform and pretty"): the shop block west of the old Manor Walk leaves no room for a matching house on that side, so
# the entrance moved east: a walled forecourt (x 84-104) centred on a new gate at x 94, the two guest houses mirror
# images either side of the path, a fountain on the axis, matching flower beds and lamps; the old east annex is the
# manor's garden with the pond.
MANOR_AXIS = 92
MANOR_ANNEXES = [(75, 62, 6, 9), (103, 62, 7, 9)]   # HB20: the side gardens, west and east of the manor
MANOR_GATE_N = [(91, 52), (92, 52), (93, 52)] + [(81, 62), (103, 62)]   # the main gate, and the side gardens' gateways
# (house id, name, top-left, wall style, w, h): door on the west wall. Guest house 2 keeps Garden Row 1's number.
GUEST_HOUSES = [(98, "Manor Guest House 1", (81, 52), "white", "e"), (29, "Manor Guest House 2", (95, 52), "white", "w")]


# N3 (Q69: "every house is the same square box"): a wing on ten of the town houses, so the streets read as built over
# years, not stamped. house number: (side, length along the wall, align: "a" start, "b" end, "c" middle). Each wing reaches
# 3 tiles out from a side with room for it (never the door's, never against the town wall or another building, measured
# 2026-12-23); the other houses stay plain boxes.
ANNEXES = {
    1: ("w", 4, "a"), 3: ("e", 4, "b"), 5: ("e", 4, "b"), 11: ("n", 5, "b"), 12: ("s", 5, "a"),
    14: ("s", 4, "c"), 15: ("s", 5, "b"), 22: ("w", 4, "a"), 23: ("s", 4, "a"), 26: ("e", 5, "b"),
}
ANNEX_REACH = {}
