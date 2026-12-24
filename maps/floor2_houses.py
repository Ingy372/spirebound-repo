"""Floor 2's houses (roadmap HL11; DESIGN.md 7.3-7.6, docs/superpowers/specs/2026-11-28-housing-design.md): the six
estates, the two gold mansions and Floor 2's Spire Manor, each on a site of its own round Highrest.

  The Tarnside lane   on the lake's south shore: Tarnside (the grand estate, three storeys, a lake terrace) and
                      Reedbank (a garden estate with a reed garden down to the water). The lane ends at a little pier.
  Chimefoot           a short lane from the Pass road north to the foot of the Chime Mesa: Chimefoot (a town estate)
                      and Mesashade (a garden estate), rock gardens under the mesa's face, the lane ending at a cairn
                      and a bench where the chime can be heard.
  Barn Lane           the herders' track from the barn down to the west road, outside Highrest's west wall: Haybarn
                      (a garden estate) and Larchgate (a town estate), their orchards and kitchen plots across the lane.
  Herders' Row        the track from the east road to the herders' camp, outside the east wall: the two gold mansions,
                      Fleecegate and Ramsfold (the grand one, with Banker Odran), their walled gardens across the track.
  Hornwater Manor     Floor 2's Spire Manor, on the Hornwater's north bank at the end of the riverside walk: four
                      storeys (great hall, kitchen and dining hall, steward's office with a private depot, gallery,
                      library and training hall, the master suite and a guest wing, the roof garden with six portals
                      and a fish pond), a walled forecourt, the larger kitchen garden of Floors 2-3 and a lawn to the river.

Every plan is drawn here as a picture (one character a tile) and is its own: no two alike and none copied from Floor 1.
The pictures: W outer wall, D the front door, # an inner wall, : a doorway in it, S stairs up from this storey, letters
the rooms (h hall, k kitchen, d dining, o office, b bedroom, B second bedroom, p portal room, t trophy room, s study,
l lounge). Estates and mansions are furnished by maps/estates.py's fitter (fixtures, not owner furniture), the manor
here. Walls only through Map.house_building / Map.storey / Map.autowall; roofs come from Map.finish (turf on timber,
slate on stone: Highrest's look).

Hooked in by maps/layout_floor.py (HOOKS[2]["houses"]): build(ctx) runs after the land, the town, the grounds and the
secrets stand, and returns the town zones its houses need on every storey. House ids 220-229 (Highrest's own are
200-205). When a house here moves, the saved tile_store rows for its id must be cleared (CLAUDE.md, house tiles).
"""
import random

import scenery as S
import dungeon as DG
import estates as EST

Z = 7
WATERS = set(range(4597, 4645))
MOUNTAIN = 1128
GRAVEL = "gravel"
FENCE_H, FENCE_V = 17233, 17232
LAMP_POST, BENCH, WELL, CAIRN, TROUGH = 8660, 2370, 1930, 8503, 2524
LARCH = [3614, 3682]
HAY = 143
VEG_SOIL, MELON, PUMPKIN = 103, 3593, 2683
TELESCOPE, FOUNTAIN = 3488, 1922
PLANKS = 408
SLABS = (430, 429)                                   # Highrest's street slabs

# ------------------------------------------------------------------------------------------------ house ids and names
TARNSIDE, REEDBANK, CHIMEFOOT, MESASHADE, HAYBARN, LARCHGATE, FLEECEGATE, RAMSFOLD, MANOR = 220, 221, 222, 223, 224, 225, 226, 227, 229
MANOR_NAME = "Hornwater Manor"
BANKER = "Banker Odran"
STEWARD, HOUSEKEEPER = "Steward Bramwell", "Housekeeper Tansy"

# ------------------------------------------------------------------------------------------------ the plans
PICTURES = {
    # Reedbank, a garden estate: the hall down the west side, the portal room across the north, kitchen and bedroom
    # behind (14 x 10, one storey)
    "f2_reedbank": dict(grade="estate_garden", storeys=[[
        "WWWWWWWWWWWWWW",
        "Whhhh#pppppppW",
        "Whhhh:pppppppW",
        "Whhhh#pppppppW",
        "Whhhh########W",
        "Dhhhh:kkk#bbbW",
        "Whhhh#kkk:bbbW",
        "Whhhh#kkk#bbbW",
        "Whhhh#kkk#bbbW",
        "WWWWWWWWWWWWWW"]]),
    # Haybarn, a garden estate: kitchen and bedroom to the north behind their own doors, the hall and the portal room
    # to the south (12 x 12, one storey)
    "f2_haybarn": dict(grade="estate_garden", storeys=[[
        "WWWWWWWWWWWW",
        "Wkkkkk#bbbbW",
        "Wkkkkk#bbbbW",
        "Wkkkkk#bbbbW",
        "Wkkkkk#bbbbW",
        "W##:#####:#W",
        "Dhhhhh#ppppW",
        "Whhhhh:ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "WWWWWWWWWWWW"]]),
    # Mesashade, a garden estate: one long hall across the south (a hearth hall), three rooms off it to the north
    # (15 x 10, one storey)
    "f2_mesashade": dict(grade="estate_garden", storeys=[[
        "WWWWWWWWWWWWWWW",
        "Wpppp#kkkk#bbbW",
        "Wpppp#kkkk#bbbW",
        "Wpppp#kkkk#bbbW",
        "W##:####:###:#W",
        "DhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhW",
        "WWWWWWWWWWWWWWW"]]),
    # Chimefoot, a town estate: kitchen, a sitting room with the stair, the hall and the portal room below; above, a
    # bedroom and a study, a second bedroom with the bath and the trophy room (12 x 13, two storeys)
    "f2_chimefoot": dict(grade="estate_town", storeys=[[
        "WWWWWWWWWWWW",
        "Wkkkkk#llllW",
        "Wkkkkk#lllSW",
        "Wkkkkk:llllW",
        "W##:#####:#W",
        "Whhhhh#ppppW",
        "Dhhhhh:ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "Whhhhh#ppppW",
        "WWWWWWWWWWWW"], [
        "WWWWWWWWWWWW",
        "Wbbbbb#ssssW",
        "Wbbbbb#ssssW",
        "Wbbbbb:ssssW",
        "Wbbbbb#ssssW",
        "W####:###:#W",
        "WBBBBB#ttttW",
        "WBBBBB#ttttW",
        "WBBBBB#ttttW",
        "WBBBBB#ttttW",
        "WBBBBB#ttttW",
        "WBBBBB#ttttW",
        "WWWWWWWWWWWW"]]),
    # Larchgate, a town estate: a tall hall down the west side, the kitchen (with the stair) and portal room east;
    # upstairs one long sitting room across the north and two bedrooms (14 x 12, two storeys)
    "f2_larchgate": dict(grade="estate_town", storeys=[[
        "WWWWWWWWWWWWWW",
        "Whhhhhh#kkkkkW",
        "Whhhhhh#kkkSkW",
        "Whhhhhh:kkkkkW",
        "Whhhhhh#kkkkkW",
        "Whhhhhh######W",
        "Dhhhhhh:pppppW",
        "Whhhhhh#pppppW",
        "Whhhhhh#pppppW",
        "Whhhhhh#pppppW",
        "Whhhhhh#pppppW",
        "WWWWWWWWWWWWWW"], [
        "WWWWWWWWWWWWWW",
        "WllllllllllllW",
        "WllllllllllllW",
        "WllllllllllllW",
        "W###:####:###W",
        "Wbbbbbb#BBBBBW",
        "Wbbbbbb#BBBBBW",
        "Wbbbbbb#BBBBBW",
        "Wbbbbbb#BBBBBW",
        "Wbbbbbb#BBBBBW",
        "Wbbbbbb#BBBBBW",
        "WWWWWWWWWWWWWW"]]),
    # Tarnside, the grand estate: kitchen and a portal room of four, a great hall across the whole south; a trophy
    # gallery the width of the house on the first floor; a study and a bedroom over a lounge at the top (16 x 13)
    "f2_tarnside": dict(grade="estate_grand", storeys=[[
        "WWWWWWWWWWWWWWWW",
        "Wkkkkk#ppppppppW",
        "WkkkSk#ppppppppW",
        "Wkkkkk#ppppppppW",
        "Wkkkkk#ppppppppW",
        "W##:#####:#####W",
        "DhhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhhW",
        "WhhhhhhhhhhhhhhW",
        "WWWWWWWWWWWWWWWW"], [
        "WWWWWWWWWWWWWWWW",
        "Wbbbbbb#lllllllW",
        "Wbbbbbb#lllllllW",
        "Wbbbbbb:lllllllW",
        "Wbbbbbb#lllllllW",
        "W####:#####:###W",
        "WttttttttttttttW",
        "WttttttttttttttW",
        "WtSttttttttttttW",
        "WttttttttttttttW",
        "WttttttttttttttW",
        "WttttttttttttttW",
        "WWWWWWWWWWWWWWWW"], [
        "WWWWWWWWWWWWWWWW",
        "Wssssss#BBBBBBBW",
        "Wssssss#BBBBBBBW",
        "Wssssss:BBBBBBBW",
        "Wssssss#BBBBBBBW",
        "W###:#######:##W",
        "WllllllllllllllW",
        "WllllllllllllllW",
        "WllllllllllllllW",
        "WllllllllllllllW",
        "WllllllllllllllW",
        "WllllllllllllllW",
        "WWWWWWWWWWWWWWWW"]]),
}
ROLES = {"h": "hall", "k": "kitchen", "d": "dining", "o": "office", "b": "bedroom", "B": "bedroom2", "p": "portals",
         "t": "trophy", "s": "study", "l": "lounge"}


def plan_from_picture(name, pic):
    """An estates.PLANS entry from a picture: walls as single-tile pieces (doorways as gaps), rooms as rectangles."""
    storeys, stairs, door = [], [], None
    h = len(pic["storeys"][0])
    w = len(pic["storeys"][0][0])
    for k, rows in enumerate(pic["storeys"]):
        if len(rows) != h or any(len(r) != w for r in rows):
            raise ValueError(f"{name} storey {k}: rows are not {w} x {h}")
        cells = {}
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                cells[(x, y)] = c
        walls, tiles = [], {}
        for (x, y), c in cells.items():
            if c == "D":
                side = "w" if x == 0 else "e" if x == w - 1 else "n" if y == 0 else "s"
                if door and door[1] != side:
                    raise ValueError(f"{name}: two doors")
                door = ((x, y), side)
            elif c == "#":
                walls.append(("v", x, y, y, ()))
            elif c == ":":
                horiz = cells.get((x - 1, y)) in "#W" and cells.get((x + 1, y)) in "#W"
                walls.append(("h", y, x, x, (x,)) if horiz else ("v", x, y, y, (y,)))
            elif c == "S":
                stairs.append((x, y))
                near = [cells.get(q) for q in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1))]
                c = next(n for n in near if n in ROLES)
                tiles.setdefault(c, []).append((x, y))
            elif c in ROLES:
                tiles.setdefault(c, []).append((x, y))
            elif c != "W":
                raise ValueError(f"{name}: unknown {c!r} at {(x, y)}")
        rooms = {}
        for c, ts in tiles.items():
            xs, ys = [t[0] for t in ts], [t[1] for t in ts]
            rect = (min(xs), min(ys), max(xs), max(ys))
            if len(ts) != (rect[2] - rect[0] + 1) * (rect[3] - rect[1] + 1):
                raise ValueError(f"{name} storey {k}: room {c} is not a rectangle")
            rooms[ROLES[c]] = rect
        storeys.append(dict(walls=walls, rooms=rooms))
    (dx, dy), side = door
    want = {"w": (0, h // 2), "e": (w - 1, h // 2), "n": (w // 2, 0), "s": (w // 2, h - 1)}[side]
    if (dx, dy) != want:
        raise ValueError(f"{name}: the door must be at {want} for a {side} door (Map.house_building puts it there)")
    if len(stairs) != len(storeys) - 1:
        raise ValueError(f"{name}: {len(storeys)} storeys need {len(storeys) - 1} stairs, found {len(stairs)}")
    for k, (sx, sy) in enumerate(stairs):                   # each flight lands on the storey above, clear of walls
        above = pic["storeys"][k + 1]
        if above[sy][sx] not in ROLES or above[sy - 1][sx] not in ROLES:
            raise ValueError(f"{name}: the stair at {(sx, sy)} lands in a wall upstairs")
    return dict(w=w, h=h, stairs=stairs, door=side, storeys=storeys)


PLANS = {name: plan_from_picture(name, pic) for name, pic in PICTURES.items()}


def _register():
    for name, P in PLANS.items():
        EST.PLANS[name] = P


# ------------------------------------------------------------------------------------------------ the sites (world)
X0, Y0 = 2000, 1000
# (hid, name, grade, plan, (x0, y0), door side, wall style)
ESTATES = [
    (TARNSIDE, "Tarnside Estate", "estate_grand", "f2_tarnside", (2272, 1170), "w", "stone"),
    (REEDBANK, "Reedbank Estate", "estate_garden", "f2_reedbank", (2251, 1168), "e", "timber"),
    (CHIMEFOOT, "Chimefoot Estate", "estate_town", "f2_chimefoot", (2214, 1079), "w", "stone"),
    (MESASHADE, "Mesashade Estate", "estate_garden", "f2_mesashade", (2195, 1080), "e", "timber"),
    (HAYBARN, "Haybarn Estate", "estate_garden", "f2_haybarn", (2089, 1212), "w", "timber"),
    (LARCHGATE, "Larchgate Estate", "estate_town", "f2_larchgate", (2088, 1226), "w", "stone"),
]
MANSIONS = [   # (hid, name, shape, (x0, y0), style, grand, rows of its garden across the track)
    (FLEECEGATE, "Fleecegate Mansion", "fleecegate", (2196, 1212), "timber", False, (1216, 1222)),
    (RAMSFOLD, "Ramsfold Mansion", "ramsfold", (2196, 1226), "stone", True, (1227, 1237)),
]
ROOF = {"stone": "shingle", "timber": "moss"}        # slate on stone, turf on timber (Highrest's look)
MANOR_AT = (2009, 1123)                              # the manor's top-left wall corner
MW, MH = 26, 15


_WALLS = None


def _wall_ids():
    global _WALLS
    if _WALLS is None:
        import mapgen
        _WALLS = set(mapgen.WALL_IDS)
    return _WALLS


class Site:
    """What a site may and may not touch: never a road, a house, water, rock or a raised top, never a hunting ground
    (with a margin) or the sight of a ground's gate."""

    def __init__(self, ctx):
        self.ctx, self.m = ctx, ctx["m"]
        self.grounds = ctx.get("grounds") or []
        self.gates = [p for k, p in self.m.points.items() if k.startswith("gate_f2_") and p[2] == Z]
        self.keep = set()                            # tiles nothing may be scattered on (fronts, paths, gateways)
        self.zones = []

    def bad(self, x, y, roads_ok=False):
        m, p = self.m, (x, y, Z)
        if p not in m.ground:
            return "no ground"
        if m.ground[p] in WATERS:
            return "water"
        if m.ground[p] == MOUNTAIN or (x, y, Z - 1) in m.ground and (x, y, Z - 1) not in m.house:
            return "rock"
        if p in m.house:
            return "a house"
        if any(i in _wall_ids() for i, _a in m.items.get(p, [])):
            return "a wall"
        if p in m.road_tiles and not roads_ok:
            return "a road"
        for gx, gy, gw, gh in self.grounds:
            if gx - 3 <= x < gx + gw + 3 and gy - 3 <= y < gy + gh + 3:
                return "a hunting ground"
        for gx, gy, _gz in self.gates:
            if abs(gx - x) <= 8 and abs(gy - y) <= 6:
                return "the sight of a ground's gate"
        return None

    def need(self, x0, y0, w, h, what, roads_ok=False):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                why = self.bad(x, y, roads_ok)
                if why:
                    raise ValueError(f"Floor 2 houses: {what} at {(x, y)} would stand on {why}")

    def clear(self, x0, y0, w, h, ground=None):
        m = self.m
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                p = (x, y, Z)
                if p in m.ground and p not in m.road_tiles and p not in m.house:
                    m.clear_items(*p)
                    if ground:
                        m.ground[p] = ground(x, y)

    def put(self, x, y, iid, z=Z):
        p = (x, y, z)
        g = self.m.ground.get(p)
        if g in WATERS or g == MOUNTAIN or (x, y, z - 1) in self.m.ground or p in self.m.house:
            return False
        if g is not None and not self.m.items.get(p) and p not in self.m.road_tiles and (x, y) not in self.keep:
            self.m.put(x, y, z, iid)
            return True
        return False

    def lane(self, pts, width=2):
        """A paved lane in Highrest's slabs (a road: the lamps and the walk test know it)."""
        before = set(self.m.road_tiles)
        for a, b in zip(pts, pts[1:]):
            self.m.road(a, b, Z, width=width, key=GRAVEL, wind=False)
        for p in self.m.road_tiles - before:
            if self.m.ground.get(p) not in (PLANKS,) and self.m.ground.get(p) not in WATERS:
                self.m.ground[p] = SLABS[(p[0] * 3 + p[1] * 5) % 7 < 2]

    def grass(self, x, y):
        return self.m.pick("grass")


def _fence(T, x0, y0, x1, y1, gaps=()):
    """A rail fence round the rectangle (x0, y0)-(x1, y1) inclusive, open at the gaps."""
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) not in gaps:
                T.put(x, y, FENCE_H)
    for y in range(y0 + 1, y1):
        for x in (x0, x1):
            if (x, y) not in gaps:
                T.put(x, y, FENCE_V)


def _beds(T, x0, y0, x1, y1, rng, kind="flowers"):
    """Garden beds inside a rectangle: rows of vegetables on turned soil, or clumps of flowers."""
    m = T.m
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x, y) in T.keep or m.items.get((x, y, Z)):
                continue
            if kind == "veg":
                if x % 2 == 0:
                    m.ground[(x, y, Z)] = VEG_SOIL
                    if y % 2 == 0:
                        T.put(x, y, rng.choice([MELON, PUMPKIN]))
            elif (x + 2 * y) % 3 == 0:
                T.put(x, y, rng.choice(S.FLOWERS))


def _door_front(T, hid, depth=2):
    """The doorway and the tiles before it stay clear (two deep, three wide)."""
    dx, dy, _z = T.m.houses[hid]["door"]
    ex, ey, _ = T.m.houses[hid]["entry"]
    sx, sy = ex - dx, ey - dy
    for k in range(1, depth + 1):
        for d in (-1, 0, 1):
            q = (dx + sx * k + sy * d, dy + sy * k + sx * d)
            T.keep.add(q)
            T.m.clear_items(q[0], q[1], Z)


def _lamps(T, spots):
    for x, y in spots:
        T.put(x, y, LAMP_POST)


def _estate(T, hid, name, grade, plan, at, side, style):
    P = PLANS[plan]
    x0, y0 = at
    T.need(x0 - 1, y0 - 1, P["w"] + 2, P["h"] + 2, name)
    T.clear(x0 - 1, y0 - 1, P["w"] + 2, P["h"] + 2)
    EST.estate(T.m, hid, name, x0, y0, Z, side, style, grade, plan, floor_no=2, town=T.ctx["town_id"])
    T.m.buildings[-1]["roof"] = ROOF[style]
    _door_front(T, hid)
    T.zones += [(x0, y0, P["w"], P["h"], Z - k) for k in range(len(P["storeys"]))]


# ------------------------------------------------------------------------------------------------ the gold mansions
# HL11 pass 2 (the lead, 2026-12-07: plain rectangles with two bare plank rooms "look poorer than an 8,500-coin estate
# next door"): each gold mansion has an outline of its own, drawn as a picture of its bounding box (' ' = outside): W
# outer wall, D the door, # an inner wall, : a doorway, S stairs up, the rooms k kitchen (a built-in hearth and the
# oven), r store room, h hall, m loom room, o the banker's office, d dining room, b / B bedrooms, s sitting room. Like
# Floor 1's gold mansions it starts with the built-in pieces only (beds, the oven, one portal pad, the exercise dummy,
# the banker's counter; here also the kitchen hearth and Fleecegate's loom); the owner furnishes the rest.
#   parts = the rectangles (x, y, w, h, storeys, roof) the outline is made of, for the roofs (None = open above).
SHAPES = {
    # Fleecegate: a herder's mansion, an L: the loom room in its own north wing, the fold yard in the angle of the L
    "fleecegate": dict(parts=[(0, 0, 8, 5, 1, "moss"), (0, 4, 14, 8, 2, "moss")], storeys=[[
        "WWWWWWWW      ",
        "WmmmmmmW      ",
        "WmmmmmmW      ",
        "WmmmmmmW      ",
        "W###:##WWWWWWW",
        "Wkkkk#hhhhhhhW",
        "Wkkkk:hhhhhShW",
        "Wkkkk#hhhhhhhW",
        "W#:###hhhhhhhD",
        "Wrrrr:hhhhhhhW",
        "Wrrrr#hhhhhhhW",
        "WWWWWWWWWWWWWW"], [
        "              ",
        "              ",
        "              ",
        "              ",
        "WWWWWWWWWWWWWW",
        "Wbbbbb#BBBBBBW",
        "Wbbbbb:BBBBBBW",
        "Wbbbbb#BBBBBBW",
        "Wbbbbb#BBBBBBW",
        "Wbbbbb#BBBBBBW",
        "Wbbbbb#BBBBBBW",
        "WWWWWWWWWWWWWW"]]),
    # Ramsfold: the richest house on the floor, an L: the banker's office and the dining room in the main block, the
    # kitchen and store in a south wing whose roof is a balcony off the upstairs sitting room, and in the angle a walled
    # garden with a well, its wall joined to the house's
    "ramsfold": dict(parts=[(0, 0, 13, 8, 2, "shingle"), (0, 7, 8, 6, 1, None)], balcony=(0, 7, 8, 6),
                     garden=(8, 8, 12, 12, (12, 10)), storeys=[[
        "WWWWWWWWWWWWW",
        "Wooooo#dddddW",
        "Wooooo#ddddSW",
        "Wooooo#dddddW",
        "W###:###:###W",
        "WhhhhhhhhhhhD",
        "WhhhhhhhhhhhW",
        "W#:#####WWWWW",
        "Wkkk#rrW     ",
        "Wkkk:rrW     ",
        "Wkkk#rrW     ",
        "Wkkk#rrW     ",
        "WWWWWWWW     "], [
        "WWWWWWWWWWWWW",
        "Wbbbbbb#BBBBW",
        "Wbbbbbb#BBBBW",
        "Wbbbbbb:BBBBW",
        "W###:####:##W",
        "WsssssssssssW",
        "WsssssssssssW",
        "W##:####WWWWW"]]),
}
SHAPE_ROLES = {"h": "hall", "k": "kitchen", "r": "store", "m": "loom", "o": "office", "d": "dining", "b": "bedroom",
               "B": "bedroom2", "s": "sitting"}


def _shape_cells(rows):
    return {(x, y): c for y, r in enumerate(rows) for x, c in enumerate(r) if c != " "}


def _shaped_mansion(T, hid, name, shape, at, style, grand, grades):
    """A gold mansion from SHAPES[shape], top-left corner at `at`: on each level the outline, the inner walls, the
    doorways (and Ramsfold's garden wall) go through one Map.autowall so every corner and junction takes its proper
    piece; the upper storey over the two-storey part; roofs per part; the house's tiles; then the built-in pieces."""
    import mapgen
    m = T.m
    S_ = SHAPES[shape]
    x0, y0 = at
    fam = mapgen.FAMILIES[style]
    for (px, py, pw, ph, _n, _r) in S_["parts"]:
        T.need(x0 + px - 1, y0 + py - 1, pw + 2, ph + 2, name)
    for (px, py, pw, ph, _n, _r) in S_["parts"]:
        T.clear(x0 + px - 1, y0 + py - 1, pw + 2, ph + 2)
    tiles_house, stairs_abs, door = [], [], None
    for k, rows in enumerate(S_["storeys"]):
        z = Z - k
        cells = _shape_cells(rows)
        walls, gaps = [], []
        for (x, y), c in cells.items():
            ax, ay = x0 + x, y0 + y
            outside_nw = (x, y - 1) not in cells or (x - 1, y) not in cells
            m.clear_items(ax, ay, z)
            if c in "WD":
                walls.append((ax, ay))
                if c == "D":
                    door = (ax, ay)
                    tiles_house.append((ax, ay, z))
                if c == "D" or not outside_nw:       # top and left walls stand on the outside ground (upstairs: in the air)
                    m.ground[(ax, ay, z)] = m.pick("wood")
                continue
            m.ground[(ax, ay, z)] = m.pick("wood")
            tiles_house.append((ax, ay, z))
            if c == "#":
                walls.append((ax, ay))
            elif c == ":":
                gaps.append((ax, ay))
            elif c == "S":
                stairs_abs.append((ax, ay, z))
        extra, gate = [], None
        if k == 0 and S_.get("garden"):                      # the garden wall, joined to the house's own walls
            gx0, gy0, gx1, gy1, gt = S_["garden"]
            extra = [(x0 + gx1, y0 + y) for y in range(gy0, gy1 + 1)] + [(x0 + x, y0 + gy1) for x in range(gx0, gx1)]
            gate = (x0 + gt[0], y0 + gt[1])
            for (ax, ay) in extra:
                m.clear_items(ax, ay, z)
        m.autowall(walls + gaps + extra, z, style)
        for g in gaps + ([door] if k == 0 and door else []) + ([gate] if gate else []):   # doorways open
            m.clear_items(g[0], g[1], z)
        if k == 0 and door:
            ws = set(walls)
            vertical = (door[0], door[1] - 1) in ws and (door[0], door[1] + 1) in ws
            m.put(door[0], door[1], z, fam["door_v"] if vertical else fam["door_h"])
        if gate:
            m.put(gate[0], gate[1], z, fam["door_v"])
        m.flag(x0, y0, max(len(r) for r in rows), len(rows), z, mapgen.TILE_PZ)
    if S_.get("balcony"):                                    # the open balcony over the one-storey wing
        bx, by, bw, bh = S_["balcony"]
        bz = Z - 1
        for yy in range(by + 1, by + bh):
            for xx in range(bx + 1, bx + bw):
                p = (x0 + xx, y0 + yy, bz)
                m.ground[p] = 416
                m.clear_items(*p)
                tiles_house.append(p)
                if yy == by + bh - 1:
                    m.put(p[0], p[1], bz, 9273)
                elif xx in (bx + 1, bx + bw - 1):
                    m.put(p[0], p[1], bz, 9272)
        m.flag(x0 + bx + 1, y0 + by + 1, bw - 1, bh - 1, bz, mapgen.TILE_PZ)
    for (px, py, pw, ph, n, roof) in S_["parts"]:
        m.buildings.append(dict(rect=(x0 + px, y0 + py, pw, ph), z=Z, style=style, top=Z - n + 1, roof=roof))
    for (sx, sy, z) in stairs_abs:
        m.stairs(sx, sy, z, floor="wood", name=f"house_{hid}" + ("" if z == Z else f"_{Z - z + 1}"))
    for p in tiles_house:
        m.house[p] = hid
    dx, dy = door
    W_ = max(len(r) for r in S_["storeys"][0])
    H_ = len(S_["storeys"][0])
    g = grades["grand_mansion" if grand else "mansion"]
    m.houses[hid] = {"name": name, "town": T.ctx["town_id"], "rent": g["rent"], "entry": (dx + 1, dy, Z),
                     "rect": (x0, y0, W_, H_, Z), "door": (dx, dy, Z)}
    rects = []                                               # each level's rooms as rectangles, for the fitter
    for rows in S_["storeys"]:
        cells = _shape_cells(rows)
        rr = {}
        for (x, y), c in cells.items():
            if c == "S":
                c = next(cells[q] for q in ((x - 1, y), (x + 1, y), (x, y + 1)) if cells.get(q) in SHAPE_ROLES)
            if c in SHAPE_ROLES:
                rr.setdefault(SHAPE_ROLES[c], []).append((x, y))
        rects.append({role: (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))
                      for role, ps in rr.items()})
    f = EST.Fitter(m, hid, x0, y0, W_, H_, Z, False)
    f.reserve_stairs([(sx - x0, sy - y0) for (sx, sy, _z) in stairs_abs], Z)
    sp = EST._set()
    pads = []
    for k, rr in enumerate(rects):
        z = Z - k
        for role in ("bedroom", "bedroom2"):                 # the beds, as in Floor 1's gold mansions
            if role in rr:
                rx0, ry0, rx1, ry1 = rr[role]
                for i in range(1 if role == "bedroom" else 2):
                    f.first([(x, ry0) for x in range(rx0 + 1 + 2 * i, rx1)] + [(rx0, ry0)], z, EST.BED, tall=True)
        if "kitchen" in rr:                                  # the kitchen: a built-in hearth and the oven
            kx0, ky0, kx1, ky1 = rr["kitchen"]
            for x in range(kx0 + 1, kx1 + 1):
                ax, ay = f.P(x, ky0)
                if f.put_abs(ax, ay, z, sp["house_hearth"]):
                    f.keep |= {(ax - 1, ay, z), (ax, ay + 1, z), (ax - 1, ay + 1, z)}
                    break
            EST._oven(f, z, [(x, y) for y in range(ky0, ky1 + 1) for x in (kx1, kx0)])
        if "office" in rr and grand:                         # the banker behind his counter (as at Crownhill)
            ox0, oy0, ox1, oy1 = rr["office"]
            for x in range(ox0, ox1 + 1):
                ax, ay = f.P(x, oy0 + 2)
                f.keep.add((ax, ay, z))
                S.counter(m, ax, ay, 1, z)
            bx, by = f.P(ox0 + 1, oy0 + 1)
            m.npcs.append((BANKER, (bx, by, z)))
            m.points[f"house_banker_{hid}"] = (bx, by, z)
            f.keep.add((bx, by, z))
        if k == 0 and "hall" in rr:                          # one portal pad by the hall's wall, and the dummy
            for c in EST._edge(rr["hall"])[1:]:
                ax, ay = f.P(*c)
                if f.put_abs(ax, ay, z, EST.PAD, EST.PAD_ATTR):
                    pads = [(ax, ay, z)]
                    break
            EST._dummy(f, z, {"hall": rr["hall"]})
        if "loom" in rr:                                     # Fleecegate's loom room: the house's own loom
            lx0, ly0, lx1, ly1 = rr["loom"]
            ax, ay = f.P(lx0 + 2, ly0)
            m.put(ax, ay, z, 21821, EST.LOCK)
            f.fixed.append((ax, ay, z))
            f.keep.add((ax, ay, z))
    f.take_fixtures_out()
    m.house.pop(m.points.get(f"house_banker_{hid}"), None)
    m.houses[hid]["size"] = sum(1 for v in m.house.values() if v == hid)
    m.house_info[hid] = dict(tier="grand_mansion" if grand else "mansion", portals=pads, floor=2)
    T.zones += [(x0, y0, W_ + 1, H_ + 1, Z - k) for k in range(len(S_["storeys"]))]
    _door_front(T, hid)
    m.sign(dx + 1, dy - 2, Z, f"{name}, a {'grand ' if grand else ''}gold mansion of Highrest. Two storeys, "
           + ("a loom room in its own wing and a fold yard, " if shape == "fleecegate" else
              "a balcony over the kitchen wing, a walled garden with a well, Banker Odran in his office, ")
           + "a kitchen with its hearth and oven, one portal, an exercise dummy. Stand at the door and say !buyhouse; "
           "weekly rent from the bank.")


def _fold_yard(T, rng, x0, y0):
    """Fleecegate's fold yard in the angle of its L: a rail fence, a gate to the track, hay, fleece bales, a trough."""
    m = T.m
    gx0, gy0, gx1, gy1 = x0 + 8, y0, x0 + 13, y0 + 3
    T.need(gx0, gy0, gx1 - gx0 + 1, gy1 - gy0 + 1, "Fleecegate's fold yard")
    T.clear(gx0, gy0, gx1 - gx0 + 1, gy1 - gy0 + 1, lambda x, y: 103 if (x + y) % 3 else m.pick("grass"))
    _fence(T, gx0, gy0, gx1, gy1, gaps={(gx1, gy0 + 2)})
    T.keep |= {(gx1 - 1, gy0 + 2)}
    for (x, y, iid) in ((gx0 + 1, gy0 + 1, 143), (gx0 + 2, gy0 + 1, 142), (gx0 + 1, gy0 + 2, 142), (gx1 - 1, gy0 + 1, TROUGH)):
        T.put(x, y, iid)
    m.sign(gx1 + 1, gy0 + 1, Z, "Fleecegate's fold yard.")


def _walled_garden(T, rng, x0, y0):
    """Ramsfold's walled garden in the angle of its L (the wall is laid with the house's): a well, beds, a bench."""
    m = T.m
    gx0, gy0, gx1, gy1 = x0 + 8, y0 + 8, x0 + 11, y0 + 11
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            m.ground[(x, y, Z)] = m.pick("grass")
    T.keep |= {(gx1, y0 + 10)}
    T.put(gx0 + 1, gy0, WELL)
    T.put(gx0, gy1, BENCH)
    _beds(T, gx0 + 2, gy0 + 2, gx1, gy1, rng)
    m.sign(x0 + 13, y0 + 9, Z, "Ramsfold's walled garden.")


# ------------------------------------------------------------------------------------------------ the sites
def _tarnside_lane(T, rng):
    """The lake's south shore: a lane north from the herders' track to a pier, Reedbank to the west of it (door east),
    Tarnside to the east (door west); their gardens run down to the water."""
    m = T.m
    lane_x = 2266
    shore = next(y for y in range(1175, 1140, -1) if m.ground.get((lane_x, y, Z)) in WATERS)
    _estate(T, *ESTATES[1])
    _estate(T, *ESTATES[0])
    T.lane([(2247, 1186), (lane_x, 1186), (lane_x, shore + 2)])
    for y in range(shore - 2, shore + 2):                 # the pier: planks two tiles out into the lake
        for x in (lane_x, lane_x + 1):
            if m.ground.get((x, y, Z)) in WATERS or y > shore:
                m.ground[(x, y, Z)] = PLANKS
                m.clear_items(x, y, Z)
                T.keep.add((x, y))
    T.put(lane_x - 1, shore + 1, BENCH)
    m.sign(lane_x + 2, shore + 2, Z, "The Tarnside lane. Tarnside Estate (east) and Reedbank Estate (west), sold in the Spire "
           "Shop: say !tour at a door to look inside.")
    # Reedbank's reed garden: between the house and the water, a fence with its gate on the lane, reeds at the shore
    rb = m.houses[REEDBANK]["rect"]
    gx0, gx1, gy0, gy1 = rb[0] - 1, lane_x - 2, shore + 1, rb[1] - 2
    T.clear(gx0, gy0, gx1 - gx0 + 1, gy1 - gy0 + 1, lambda x, y: m.pick("grass") if m.ground.get((x, y, Z)) not in WATERS
            else m.ground[(x, y, Z)])
    _fence(T, gx0, gy0, gx1, gy1, gaps={(gx1, gy1 - 1)})
    _beds(T, gx0 + 2, gy0 + 2, gx1 - 2, gy1 - 1, rng)
    T.put(gx0 + 2, gy0 + 1, BENCH)
    T.put(gx1 - 2, gy0 + 1, rng.choice(S.TREES_BROAD[:3]))
    for x in range(gx0 + 1, gx1):                         # reeds along the water's edge
        y = next((yy for yy in range(gy0 + 1, gy1) if m.ground.get((x, yy - 1, Z)) in WATERS or yy == gy0 + 1), gy0 + 1)
        if x % 3:
            T.put(x, y, rng.choice([3688, 3690, 3685]))
    # Tarnside's lake terrace: flagstones, a fountain, benches and a telescope looking over the water
    ts = m.houses[TARNSIDE]["rect"]
    tx0, tx1, ty0, ty1 = ts[0], ts[0] + ts[2] - 1, shore + 1, ts[1] - 2
    for y in range(ty0, ty1 + 1):
        for x in range(tx0, tx1 + 1):
            if m.ground.get((x, y, Z)) not in WATERS:
                walk = x == (tx0 + tx1) // 2 or x == (tx0 + tx1) // 2 + 1 or y == ty0 + 2
                m.ground[(x, y, Z)] = 416 if walk else m.pick("grass")
                m.clear_items(x, y, Z)
                if walk:
                    T.keep.add((x, y))
    _fence(T, tx0 - 1, ty0, tx1 + 1, ty1 + 1, gaps={(tx0 - 1, ty1)})
    mid = (tx0 + tx1) // 2
    T.keep -= {(mid, ty0 + 5), (mid + 1, ty0 + 5)}
    T.m.put(mid, ty0 + 5, Z, EST.FOUNTAIN)
    T.put(mid - 2, ty0 + 1, BENCH)
    T.put(mid + 3, ty0 + 1, BENCH)
    T.put(tx1 - 1, ty0 + 1, TELESCOPE)
    T.put(tx0 + 1, ty0 + 4, rng.choice(S.TREES_BROAD[:3]))
    T.put(tx1 - 1, ty1 - 1, rng.choice(S.TREES_BROAD[:3]))
    _beds(T, tx0 + 1, ty0 + 3, mid - 2, ty1, rng)
    _beds(T, mid + 3, ty0 + 3, tx1 - 1, ty1, rng)
    _lamps(T, [(lane_x - 1, 1184), (lane_x + 2, 1176), (lane_x - 1, 1168), (lane_x + 2, shore + 3)])
    m.points["f2_tarnside_lane"] = (lane_x, 1180, Z)


def _chimefoot(T, rng):
    """Under the Chime Mesa: a lane north from the Pass road, Mesashade west of it (door east), Chimefoot east of it
    (door west); rock gardens under the mesa's face; the lane ends at a cairn and a bench below the chime."""
    m = T.m
    lane_x = 2211
    _estate(T, *ESTATES[3])
    _estate(T, *ESTATES[2])
    road_y = next(y for y in range(1092, 1105) if (lane_x, y, Z) in m.road_tiles)
    T.lane([(lane_x, road_y), (lane_x, 1072)])
    T.clear(lane_x - 2, 1068, 6, 4)
    T.put(lane_x - 1, 1069, CAIRN)
    T.put(lane_x + 2, 1070, BENCH)
    m.sign(lane_x + 3, 1071, Z, "Chimefoot. Listen: on a still evening the bone chime on the mesa can be heard from here.")
    m.sign(lane_x + 2, road_y - 2, Z, "Chimefoot lane. Chimefoot Estate (east) and Mesashade Estate (west), sold in the Spire "
           "Shop: say !tour at a door to look inside.")
    # rock gardens north of each house: a rail fence, loose stones and heather, a larch, a bench by the gate
    for hid in (MESASHADE, CHIMEFOOT):
        x0, y0, w, h, _z = m.houses[hid]["rect"]
        gy0, gy1 = 1073, y0 - 2
        gx0, gx1 = x0, x0 + w - 1
        while any(T.bad(gx0, y) for y in range(gy0, gy1 + 1)):      # keep off the mesa's face
            gx0 += 1
        T.clear(gx0, gy0, gx1 - gx0 + 1, gy1 - gy0 + 1)
        gate = (gx1, gy1 - 1) if hid == MESASHADE else (gx0, gy1 - 1)
        _fence(T, gx0, gy0, gx1, gy1, gaps={gate})
        T.keep.add((gate[0] + (-1 if hid == MESASHADE else 1), gate[1]))
        for y in range(gy0 + 1, gy1):
            for x in range(gx0 + 1, gx1):
                m.ground[(x, y, Z)] = m.pick("grass") if rng.random() < 0.7 else rng.choice([4394, 4395])
                r = rng.random()
                if r < 0.16:
                    T.put(x, y, rng.choice(S.STONES))
                elif r < 0.34:
                    T.put(x, y, rng.choice(S.FLOWERS))
        T.put(gx0 + 2 if hid == MESASHADE else gx1 - 2, gy0 + 1, rng.choice(LARCH))
        T.put((gx0 + gx1) // 2, gy1 - 1, BENCH)
    _lamps(T, [(lane_x - 1, road_y - 3), (lane_x + 2, 1088), (lane_x - 1, 1078), (lane_x + 2, 1073)])
    m.points["f2_chimefoot_lane"] = (lane_x, 1084, Z)


def _barn_lane(T, rng):
    """Outside Highrest's west wall, on the herders' track from the barn to the west road: Haybarn and Larchgate east of
    the track (doors west), their orchard and kitchen plots across it."""
    m = T.m
    _estate(T, *ESTATES[4])
    _estate(T, *ESTATES[5])
    for hid in (HAYBARN, LARCHGATE):                      # a short gravel walk from the track to each door
        dx, dy, _ = m.houses[hid]["door"]
        tx = next(x for x in range(dx - 1, dx - 10, -1) if (x, dy, Z) in m.road_tiles)
        for x in range(tx + 1, dx):
            m.ground[(x, dy, Z)] = 416
            m.clear_items(x, dy, Z)
            T.keep.add((x, dy))
        x0, y0, w, h, _z = m.houses[hid]["rect"]
        for y in range(y0, y0 + h):                       # a rail fence along the track, open at the walk
            if abs(y - dy) > 1:
                T.put(tx + 2, y, FENCE_V)
        _beds(T, tx + 3, y0 + 1, x0 - 2, dy - 2, rng)
        _beds(T, tx + 3, dy + 2, x0 - 2, y0 + h - 2, rng)
        _lamps(T, [(tx + 1, dy - 2), (tx + 1, dy + 2)])
    # across the track: Haybarn's orchard and Larchgate's kitchen garden
    orch = (2063, 1213, 2078, 1223)
    T.need(orch[0], orch[1], orch[2] - orch[0] + 1, orch[3] - orch[1] + 1, "Haybarn's orchard")
    T.clear(orch[0], orch[1], orch[2] - orch[0] + 1, orch[3] - orch[1] + 1, T.grass)
    _fence(T, *orch, gaps={(orch[2], 1218)})
    for y in range(orch[1] + 2, orch[3] - 1, 3):
        for x in range(orch[0] + 2, orch[2] - 1, 3):
            T.put(x, y, rng.choice(S.TREES_BROAD[:3]))
    T.put(orch[2] - 2, orch[1] + 1, BENCH)
    for y in (orch[1] + 1, orch[3] - 1):
        T.put(orch[0] + 1, y, HAY)
    T.m.sign(orch[2] + 1, 1216, Z, "Haybarn's orchard.")
    kit = (2063, 1227, 2078, 1236)
    T.need(kit[0], kit[1], kit[2] - kit[0] + 1, kit[3] - kit[1] + 1, "Larchgate's kitchen garden")
    T.clear(kit[0], kit[1], kit[2] - kit[0] + 1, kit[3] - kit[1] + 1, T.grass)
    _fence(T, *kit, gaps={(kit[2], 1232)})
    T.keep |= {(x, 1232) for x in range(kit[0] + 1, kit[2])}
    _beds(T, kit[0] + 1, kit[1] + 1, kit[2] - 1, kit[3] - 1, rng, kind="veg")
    T.put(kit[0] + 2, 1232, WELL)
    T.put(kit[0] + 1, kit[3] - 1, TROUGH)
    T.m.sign(kit[2] + 1, 1230, Z, "Larchgate's kitchen garden.")
    T.m.sign(2086, 1210, Z, "Barn Lane. Haybarn Estate and Larchgate Estate, sold in the Spire Shop: say !tour at a door "
             "to look inside.")
    m.points["f2_barn_lane"] = (2083, 1224, Z)


def _herders_row(T, rng, grades):
    """Outside Highrest's east wall, on the track to the herders' camp: the two gold mansions (doors east), their walled
    gardens across the track."""
    m = T.m
    for hid, name, shape, at, style, grand, (ry0, ry1) in MANSIONS:
        if shape == "ramsfold":
            T.need(at[0] + 8, at[1] + 8, 5, 5, "Ramsfold's walled garden")
        _shaped_mansion(T, hid, name, shape, at, style, grand, grades)
        if shape == "fleecegate":
            _fold_yard(T, rng, *at)
        else:
            _walled_garden(T, rng, *at)
        dx, dy, _ = m.houses[hid]["door"]
        tx = next(x for x in range(dx + 1, dx + 10) if (x, dy, Z) in m.road_tiles)
        for x in range(dx + 1, tx):
            m.ground[(x, dy, Z)] = 416
            T.keep.add((x, dy))
        _lamps(T, [(tx - 1, dy - 2), (tx - 1, dy + 2)])
        # the garden across the track: a fence with a gate opposite the door, a lawn, beds, a tree, a bench
        far = max(x for x in range(tx, tx + 8) for y in range(ry0, ry1 + 1) if (x, y, Z) in m.road_tiles) + 1
        g = (far + 1, ry0, far + 12, ry1)
        for x in range(tx, g[0]):                          # the walk crosses the track to the garden gate
            if (x, dy, Z) not in m.road_tiles:
                m.ground[(x, dy, Z)] = 416
                m.clear_items(x, dy, Z)
                T.keep.add((x, dy))
        T.need(g[0], g[1], g[2] - g[0] + 1, g[3] - g[1] + 1, f"{name}'s garden")
        T.clear(g[0], g[1], g[2] - g[0] + 1, g[3] - g[1] + 1, T.grass)
        _fence(T, *g, gaps={(g[0], dy)})
        T.keep |= {(g[0] + 1, dy), (g[0] + 2, dy)}
        _beds(T, g[0] + 1, g[1] + 1, g[2] - 1, g[3] - 1, rng)
        T.put(g[2] - 2, (g[1] + g[3]) // 2, rng.choice(S.TREES_BROAD[:3]))
        T.put(g[0] + 3, g[1] + 1, BENCH)
        if grand:
            T.put(g[2] - 3, g[3] - 1, EST.FOUNTAIN)
        T.m.sign(g[0], dy - 1, Z, f"{name}'s garden.")
    m.points["f2_herders_row"] = (2214, 1226, Z)


# ------------------------------------------------------------------------------------------------ Hornwater Manor
def _wall(m, x0, y0, z, tiles, style="stone"):
    m.autowall([(x0 + x, y0 + y) for x, y in tiles], z, style)


def manor(T, rng):
    """Floor 2's Spire Manor (DESIGN.md 7.6: Floors 2-3 add a larger kitchen garden and a guest wing). 26 x 15, the
    front door in the east wall onto the forecourt, a back door from the dining hall to the kitchen garden; four
    storeys, the last the roof garden."""
    import struct
    m = T.m
    x0, y0 = MANOR_AT
    W, H = MW, MH
    z = Z
    hid = MANOR
    T.need(x0 - 1, y0 - 1, W + 2, H + 2, MANOR_NAME)
    T.clear(x0 - 1, y0 - 1, W + 2, H + 2)
    P = lambda x, y, zz, iid: S.prop(m, x0 + x, y0 + y, zz, iid)      # noqa: E731
    sp = EST._set()
    back = (x0 + 4, y0 + H - 1)
    door = m.building(x0, y0, W, H, z, floor="wood", door_side="e", style="stone", doors=True, extra_gaps={back})
    m.buildings[-1]["roof"] = None                       # the roof is the garden
    # ---------------------------------------------------------------- level 1 (rows 1-13): kitchen (north-west), dining
    # hall (south-west, the back door), the great hall (middle), the steward's office, the entrance hall and the pantry
    _wall(m, x0, y0, z, [(8, y) for y in range(1, H - 1) if y not in (4, 10)])
    _wall(m, x0, y0, z, [(x, 7) for x in range(1, 8) if x != 4])
    _wall(m, x0, y0, z, [(18, y) for y in range(1, H - 1) if y != 7])
    _wall(m, x0, y0, z, [(x, 4) for x in range(19, W - 1) if x != 21])
    _wall(m, x0, y0, z, [(x, 11) for x in range(19, W - 1) if x != 21])
    for yy in range(1, H - 1):                           # the great hall's slate floor, the rest boards
        for xx in range(9, 18):
            m.ground[(x0 + xx, y0 + yy, z)] = sp["floor_stone"]
    for k, n in enumerate(("nw", "ne", "sw", "se")):
        m.ground[(x0 + 13 + k % 2, y0 + 7 + k // 2, z)] = sp["floor_stone_ring_" + n]
    # kitchen (the larger kitchen of Floors 2-3): two ovens either side of the hearth, a work table, barrels, a crate
    P(1, 1, z, EST.OVEN)
    P(7, 1, z, EST.OVEN)
    m.put(x0 + 4, y0 + 1, z, sp["house_hearth"])
    for tx in (3, 4, 5):
        P(tx, 4, z, EST.TABLE)
    P(1, 5, z, EST.BARREL)
    P(1, 6, z, EST.BARREL)
    P(7, 6, z, 2519)
    m.points["house_oven_%d" % hid] = (x0 + 1, y0 + 1, z)
    # dining hall: a long table for eight, the back door in its south wall
    for ty in range(9, 13):
        P(5, ty, z, EST.TABLE)
        P(6, ty, z, EST.TABLE)
        P(4, ty, z, EST.CHAIR_E)
        P(7, ty, z, EST.CHAIR_W)
    P(1, 8, z, EST.DRESSER)
    P(1, 13, z, EST.CLOCK)
    # the great hall: a fountain on the north side, the gold ring, pillars, round tables, a bench, the songbird
    m.put(x0 + 13, y0 + 3, z, FOUNTAIN)
    for px, py in ((10, 2), (16, 2), (10, 12), (16, 12)):
        P(px, py, z, 2153)
    for cx in (11, 15):
        P(cx, 10, z, EST.ROUND_TABLE)
        P(cx - 1, 10, z, EST.CHAIR_E)
        P(cx + 1, 10, z, EST.CHAIR_W)
    P(13, 13, z, EST.BENCH)
    P(9, 1, z, EST.POT_A)
    P(17, 1, z, EST.POT_B)
    m.put(x0 + 17, y0 + 5, z, sp["house_songbird"])
    for xx in (11, 15):
        m.put(x0 + xx, y0 + 6, z, sp["house_chandelier"])
    # steward's office: the private depot, the mailbox, a desk; the stair up in its north-east corner
    m.depot(x0 + 19, y0 + 1, z, T.ctx["town_id"])
    m.depot(x0 + 20, y0 + 1, z, T.ctx["town_id"])
    m.put(x0 + 21, y0 + 1, z, EST.MAILBOX)
    P(19, 3, z, EST.TABLE)
    m.npcs.append((STEWARD, (x0 + 20, y0 + 2, z)))
    m.points[f"manor_steward_{hid}"] = (x0 + 20, y0 + 2, z)
    # entrance hall: a runner from the door to the great hall, the house plate, flowers
    S.carpet(m, x0 + 19, y0 + 7, 6, 1, z)
    m.put(door[0], door[1] - 1, z, sp["house_plate"])
    P(19, 5, z, EST.POT_A)
    P(24, 10, z, EST.POT_B)
    # the pantry: the housekeeper behind her counter
    for xx in range(19, 25):
        S.counter(m, x0 + xx, y0 + 12, 1, z)
    m.npcs.append((HOUSEKEEPER, (x0 + 22, y0 + 13, z)))
    m.points[f"manor_housekeeper_{hid}"] = (x0 + 22, y0 + 13, z)
    DG.hang(m, x0, y0, W, H, z, every=3, h_item=EST.WALL_ART[1], v_item=DG.LAMP_V, offset=2)
    m.stairs(x0 + 23, y0 + 2, z, floor="wood", name=f"manor_{hid}_1")
    # ---------------------------------------------------------------- level 2: gallery (north), library, training hall
    z2 = z - 1
    m.storey(x0, y0, W, H, z2, floor="wood", style="stone")
    _wall(m, x0, y0, z2, [(x, 7) for x in range(1, W - 1) if x not in (4, 15, 21)])
    _wall(m, x0, y0, z2, [(12, y) for y in range(8, H - 1)])
    S.carpet(m, x0 + 3, y0 + 3, 18, 2, z2)
    for px in (3, 6, 9, 12, 15, 18):
        P(px, 1, z2, EST.TROPHY_STAND)
    for px in (5, 9, 13, 17):
        P(px, 6, z2, EST.ARMOUR_RACK if px in (5, 17) else EST.WEAPON_RACK)
    DG.hang(m, x0, y0, W, H, z2, every=3, h_item=2670, v_item=DG.LAMP_V, offset=3)
    m.points[f"manor_gallery_{hid}"] = (x0 + 10, y0 + 3, z2)
    for px in (5, 7, 9):                                 # the library: shelves, a reading table, the stair up
        P(px, 8, z2, EST.BOOKCASE_N)
    P(1, 13, z2, EST.BOOKCASE_W)
    P(7, 11, z2, EST.BIG_TABLE)
    P(6, 11, z2, EST.CHAIR_E)
    P(9, 11, z2, EST.CHAIR_W)
    P(11, 13, z2, EST.CLOCK)
    for px, iid in zip((15, 18, 21), (28559, 28561, 28563)):   # the training hall: three dummies
        m.put(x0 + px, y0 + 9, z2, iid)
    P(14, 13, z2, EST.BENCH)
    P(24, 13, z2, EST.CHEST)
    m.points[f"manor_training_{hid}"] = (x0 + 18, y0 + 11, z2)
    m.stairs(x0 + 2, y0 + 10, z2, floor="wood", name=f"manor_{hid}_2")
    # ---------------------------------------------------------------- level 3: master suite, sitting room, day room,
    # the guest wing (two guest rooms)
    z3 = z - 2
    m.storey(x0, y0, W, H, z3, floor="wood", style="stone")
    _wall(m, x0, y0, z3, [(x, 6) for x in range(1, 9) if x != 5])
    _wall(m, x0, y0, z3, [(9, y) for y in range(1, H - 1) if y not in (3, 10)])
    _wall(m, x0, y0, z3, [(17, y) for y in range(1, H - 1) if y not in (4, 11)])
    _wall(m, x0, y0, z3, [(x, 7) for x in range(18, W - 1)])
    P(2, 1, z3, EST.BED)
    P(5, 1, z3, EST.DRESSER)
    P(7, 1, z3, EST.WARDROBE)
    P(1, 4, z3, EST.CHEST)
    P(8, 5, z3, EST.POT_A)
    EST.lay_rug(m, (x0 + 3, y0 + 3, x0 + 6, y0 + 4), z3, "grand")
    P(5, 11, z3, EST.ROUND_TABLE)                        # the sitting room round the stair's head
    P(4, 11, z3, EST.CHAIR_E)
    P(6, 11, z3, EST.CHAIR_W)
    P(8, 13, z3, EST.CLOCK)
    P(5, 13, z3, EST.BENCH)
    for px in (11, 13):                                  # the day room: books, a table, the stair to the roof
        P(px, 1, z3, EST.BOOKCASE_N)
    P(12, 8, z3, EST.BIG_TABLE)
    P(11, 8, z3, EST.CHAIR_E)
    P(14, 8, z3, EST.CHAIR_W)
    P(10, 13, z3, EST.POT_A)
    P(16, 13, z3, EST.POT_B)
    EST.lay_rug(m, (x0 + 11, y0 + 10, x0 + 15, y0 + 12), z3, "town")
    for gy in (1, 8):                                    # the guest wing
        P(20, gy, z3, EST.BED)
        P(23, gy, z3, EST.DRESSER)
        P(24, gy + 4, z3, EST.CHEST)
        P(19, gy + 5, z3, EST.POT_B)
    m.points[f"manor_suite_{hid}"] = (x0 + 4, y0 + 3, z3)
    m.points[f"manor_guest_wing_{hid}"] = (x0 + 21, y0 + 4, z3)
    DG.hang(m, x0, y0, W, H, z3, every=4, h_item=EST.WALL_ART[0], v_item=DG.LAMP_V, offset=3)
    m.stairs(x0 + 15, y0 + 3, z3, floor="wood", name=f"manor_{hid}_3")
    # ---------------------------------------------------------------- level 4: the roof garden and the portal dais
    tz = z - 3
    for yy in range(y0 + 1, y0 + H):
        for xx in range(x0 + 1, x0 + W):
            if (xx, yy, tz) not in m.ground:
                lawn = x0 + 3 <= xx <= x0 + W - 4 and y0 + 3 <= yy <= y0 + H - 4
                m.ground[(xx, yy, tz)] = m.pick("grass") if lawn else 416
    for xx in range(x0 + 1, x0 + W):
        for yy in (y0 + 1, y0 + H - 1):
            m.put(xx, yy, tz, 9273)
    for yy in range(y0 + 2, y0 + H - 1):
        for xx in (x0 + 1, x0 + W - 1):
            m.put(xx, yy, tz, 9272)
    for px in range(4, 9):                               # the fish pond (!pond)
        for py in range(7, 11):
            if (px, py) not in ((4, 7), (8, 7), (4, 10), (8, 10)):
                m.ground[(x0 + px, y0 + py, tz)] = m.pick("water")
    P(11, 10, tz, FOUNTAIN)
    for px, py in ((4, 3), (21, 11)):
        P(px, py, tz, EST.BENCH)
    for px, py in ((3, 4), (22, 3), (3, 12), (22, 12)):
        P(px, py, tz, S.TREES_BROAD[0])
    P(23, 7, tz, TELESCOPE)
    S.sprinkle(m, x0 + 3, y0 + 3, W - 6, H - 6, tz, S.FLOWERS, 0.08, seed=229)
    pads = []
    for px in range(16, 22):                             # the portal dais: two rows of three
        for py in range(4, 10):
            m.ground[(x0 + px, y0 + py, tz)] = 416
            m.clear_items(x0 + px, y0 + py, tz)
    for py in (6, 8):
        for px in (17, 19, 21):
            m.put(x0 + px, y0 + py, tz, EST.PAD, EST.PAD_ATTR)
            pads.append((x0 + px, y0 + py, tz))
    m.points[f"manor_portal_room_{hid}"] = (x0 + 19, y0 + 5, tz)
    m.sign(x0 + 16, y0 + 4, tz, "The portal room. Six portals: the owner points each by standing at a spot and saying "
           "!portal set <1-6> (two free moves each a season, then a rising fee); step on one to travel. Up to 10 guests may "
           "use them. !manor recall at any hunting ground's gate brings the owner back here.")
    m.flag(x0 + 1, y0 + 1, W - 1, H - 1, tz, 0x0001)
    # ---------------------------------------------------------------- the house itself and its fixtures
    tiles = []
    for zz in (z, z2, z3, tz):
        for yy in range(y0 + 1, y0 + H):
            for xx in range(x0 + 1, x0 + W):
                if (xx, yy, zz) in m.ground and not (zz == z and (xx == x0 + W - 1 or yy == y0 + H - 1)):
                    m.house[(xx, yy, zz)] = hid
                    tiles.append((xx, yy, zz))
    # HB12: the house set's still pieces (fixed, so they may stand on house tiles), each where it leaves the way open
    R = lambda a, b, c, d: (x0 + a, y0 + b, x0 + c, y0 + d)                     # noqa: E731
    for rect, zz, names, inside in (
            (R(1, 1, 7, 6), z, ("house_kettle_stand", "house_pantry_shelf", "house_herb_rack"), False),   # kitchen
            (R(1, 8, 11, 13), z2, ("house_map_table",), False),                                          # library
            (R(1, 1, 24, 6), z2, ("house_shard_chime",), False),                                         # gallery
            (R(1, 1, 8, 5), z3, ("house_wash_stand", "house_hound_bed"), False),                         # master suite
            (R(18, 1, 24, 6), z3, ("house_wash_stand",), False),                                         # guest rooms
            (R(18, 8, 24, 13), z3, ("house_wash_stand",), False),
            (R(2, 2, 23, 12), tz, ("house_bee_skep", "house_dovecote", "house_clothes_line"), True)):    # roof garden
        EST.place_still(m, hid, rect, zz, names, inside)
    lock = bytes([4]) + struct.pack("<H", EST.FIXTURE_AID)
    movable = EST.MOVABLE | {2519, 28561, 28563}
    fixed = []
    for pos in list(tiles):
        its = m.items.get(pos)
        if its and any(i in movable for i, _a in its):
            fixed.append(pos)
            m.items[pos] = [(i, lock if i in movable else a_) for i, a_ in its]
            m.house.pop(pos, None)
            tiles.remove(pos)
    for pos in [(x0 + 20, y0 + 2, z), (x0 + 22, y0 + 13, z)]:           # the staff stand off the house's tiles
        m.house.pop(pos, None)
    m.house[(door[0], door[1], z)] = hid
    m.houses[hid] = {"name": MANOR_NAME, "town": T.ctx["town_id"], "rent": 0, "entry": (door[0] + 1, door[1], z),
                     "size": sum(1 for v in m.house.values() if v == hid), "rect": (x0, y0, W, H, z),
                     "door": (door[0], door[1], z)}
    m.house_info[hid] = dict(tier="manor", portals=pads, tour=(x0 + 13, y0 + 9, z), door=(door[0], door[1], z), fixtures=fixed,
                             floor=2)
    m.points[f"spire_manor_{hid}"] = (x0 + 13, y0 + 9, z)
    T.zones += [(x0, y0, W + 1, H + 1, zz) for zz in (z, z2, z3, tz)]
    _door_front(T, hid)
    T.keep |= {(back[0] + d, back[1] + k) for k in (1, 2) for d in (-1, 0, 1)}
    return door


def _manor_grounds(T, rng):
    """The forecourt (walled, the gate on the riverside walk), the larger kitchen garden behind the house (its gate
    facing the back door) and the path from it down to a landing stage on the Hornwater."""
    m = T.m
    x0, y0 = MANOR_AT
    dx, dy, _ = m.houses[MANOR]["door"]
    # the forecourt: flagstones from the door to the gate, a rail fence, the Keeper's statue, a fountain, lamps
    fx0, fx1, fy0, fy1 = x0 + MW + 1, x0 + MW + 11, dy - 5, dy + 4
    T.need(fx0, fy0, fx1 - fx0 + 2, fy1 - fy0 + 1, "the manor's forecourt")
    T.clear(fx0, fy0, fx1 - fx0 + 1, fy1 - fy0 + 1, T.grass)
    for x in range(x0 + MW, fx1 + 1):
        for y in (dy - 1, dy, dy + 1):
            m.ground[(x, y, Z)] = 416
            T.keep.add((x, y))
    _fence(T, fx0, fy0, fx1, fy1, gaps={(fx1, dy - 1), (fx1, dy), (fx1, dy + 1)})
    T.put(fx0 + 5, dy - 3, EST._set()["house_statue"])
    T.put(fx0 + 5, dy + 3, EST.FOUNTAIN)
    _beds(T, fx0 + 1, fy0 + 1, fx0 + 3, dy - 3, rng)
    _beds(T, fx0 + 1, dy + 3, fx0 + 3, fy1 - 1, rng)
    _lamps(T, [(fx1 + 1, dy - 2), (fx1 + 1, dy + 2), (fx0 + 1, dy - 2), (fx0 + 1, dy + 2)])
    m.sign(fx1 + 1, dy - 3, Z, f"{MANOR_NAME}, Floor 2's Spire Manor. Four floors: a great hall, a steward with a private "
           "depot, a housekeeper, a gallery, a library, a training hall, a guest wing, a roof garden with six portals and a "
           "fish pond, and its own boss room. Its deed is sold in the Spire Shop (!shop); while it is for sale, say !tour at "
           "the door to look inside.")
    m.points[f"manor_gate_sign_{MANOR}"] = (fx1 + 1, dy - 3, Z)
    m.sign(fx1 + 1, dy + 3, Z, "The Estates of Highrest")
    m.points["estates_plaque_2"] = (fx1 + 1, dy + 3, Z)
    m.points["f2_manor_gate"] = (fx1 + 2, dy, Z)
    # the riverside walk: from the Pass road along the north bank to the gate
    T.lane([(2152, 1126), (fx1 + 3, 1126), (fx1 + 3, dy)])
    T.lane([(fx1 + 3, dy), (fx1 + 1, dy)])
    # the kitchen garden (larger on Floors 2-3) behind the house, its gate facing the back door
    kx0, ky0, kx1, ky1 = x0, y0 + MH + 1, x0 + 18, y0 + MH + 10
    bx = x0 + 4
    T.need(kx0, ky0, kx1 - kx0 + 1, ky1 - ky0 + 1, "the manor's kitchen garden")
    T.clear(kx0, ky0, kx1 - kx0 + 1, ky1 - ky0 + 1, T.grass)
    gate_s = (kx1 - 2, ky1)
    _fence(T, kx0, ky0, kx1, ky1, gaps={(bx, ky0), gate_s})
    for y in range(ky0, ky1 + 1):                          # a flagstone walk from the back door through the garden
        m.ground[(bx, y, Z)] = 416
        T.keep.add((bx, y))
    for x in range(bx, gate_s[0] + 1):
        m.ground[(x, ky1 - 1, Z)] = 416
        T.keep.add((x, ky1 - 1))
    T.keep.add(gate_s)
    _beds(T, kx0 + 6, ky0 + 3, kx1 - 1, ky1 - 3, rng, kind="veg")
    _beds(T, kx0 + 1, ky0 + 1, bx - 1, ky1 - 2, rng)
    T.put(kx0 + 9, ky0 + 1, WELL)
    T.put(kx0 + 13, ky0 + 1, TROUGH)
    T.put(kx0 + 16, ky0 + 1, BENCH)
    m.sign(bx + 1, ky0 - 1, Z, f"{MANOR_NAME}'s kitchen garden.")
    # from the garden's south gate down to the river: a path and a landing stage
    gx = gate_s[0]
    land = next((y for y in range(ky1 + 1, ky1 + 32) if m.ground.get((gx, y, Z)) in WATERS), None)
    end = (land - 1) if land else ky1 + 4
    for y in range(ky1 + 1, end + 1):
        for x in (gx, gx + 1):
            if not T.bad(x, y, roads_ok=True):
                m.ground[(x, y, Z)] = 416
                m.clear_items(x, y, Z)
                T.keep.add((x, y))
    if land:
        for y in range(land, land + 2):
            for x in (gx, gx + 1):
                if m.ground.get((x, y, Z)) in WATERS:
                    m.ground[(x, y, Z)] = PLANKS
                    T.keep.add((x, y))
    T.put(gx - 1, end, BENCH)
    m.points[f"manor_landing_{MANOR}"] = (gx, end, Z)


def _boss_room(T):
    """The manor's own boss room (no sigil needed; the shared per-character boss lock): level 11 below Floor 2, a
    marble hall with a light that takes you back to the great hall."""
    m = T.m
    for (bx0, by0) in ((2010, 1180), (2040, 1180), (2070, 1180), (2010, 1210), (2100, 1100)):
        if not any((xx, yy, 11) in m.ground for xx in range(bx0 - 2, bx0 + 23) for yy in range(by0 - 2, by0 + 21)):
            break
    else:
        raise ValueError("Floor 2 houses: no room on level 11 for the manor's boss room")
    mz = 11
    m.fill(bx0, by0, 21, 19, mz, "blackmarble")
    m.walls(bx0, by0, 21, 19, mz, style="stone")
    DG.flagstones(m, bx0 + 3, by0 + 3, 15, 13, mz, 351)
    for yy in range(by0 + 7, by0 + 12):                  # the summoning dais in the middle, in dark marble
        for xx in range(bx0 + 8, bx0 + 13):
            m.ground[(xx, yy, mz)] = 410
    for qx, qy in ((6, 5), (14, 5), (6, 13), (14, 13)):  # pillar pairs to fight round
        S.prop(m, bx0 + qx, by0 + qy, mz, 2153)
    for qx, qy in ((10, 4), (4, 9), (16, 9)):            # old bones and rubble on the floor (walkable)
        S.prop(m, bx0 + qx, by0 + qy, mz, (3115, 1781, 3114)[qx % 3])
    hid = MANOR
    m.points[f"manor_boss_room_{hid}"] = (bx0 + 10, by0 + 7, mz)
    m.points[f"manor_boss_entry_{hid}"] = (bx0 + 10, by0 + 14, mz)
    m.points[f"manor_boss_nw_{hid}"] = (bx0 + 1, by0 + 1, mz)
    m.points[f"manor_boss_se_{hid}"] = (bx0 + 19, by0 + 17, mz)
    m.teleport((bx0 + 10, by0 + 17, mz), m.points[f"spire_manor_{hid}"], f"manor_boss_exit_{hid}")
    for qx, qy in ((2, 2), (18, 2), (2, 16), (18, 16)):
        S.prop(m, bx0 + qx, by0 + qy, mz, 2153)
    m.sign(bx0 + 9, by0 + 17, mz, f"{MANOR_NAME}'s boss room. When the fight is over, step on the light to go back to the great hall.")
    DG.hang(m, bx0, by0, 21, 19, mz, every=4, h_item=DG.TORCH_H, v_item=DG.TORCH_V)
    for qx, qy in ((5, 6), (15, 6), (5, 12), (15, 12)):  # the torches hang on two walls only: coal basins square round the dais
        S.prop(m, bx0 + qx, by0 + qy, mz, DG.COAL_BASIN)
    m.zone("bossroom", bx0, by0, 21, 19, mz)


# ------------------------------------------------------------------------------------------------ the hook
def build(ctx):
    """Builds every Floor 2 house; returns the town zones (x, y, w, h, z) for them, every storey."""
    import os
    import csv
    import house_ladder
    _register()
    T = Site(ctx)
    rng = random.Random(2211)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "balance_floors.csv")) as fh:
        rows = [{k: (int(v) if k in ("floor", "gold_h", "supplies_h") else v) for k, v in r.items()} for r in csv.DictReader(fh)]
    grades = house_ladder.ladder(rows)[2]["grades"]
    manor(T, rng)
    _manor_grounds(T, rng)
    _boss_room(T)
    _tarnside_lane(T, rng)
    _chimefoot(T, rng)
    _barn_lane(T, rng)
    _herders_row(T, rng, grades)
    import highrest_lanes                                 # HL14: Highrest's outskirts, gold houses on new lanes
    highrest_lanes.build(T)
    ctx["house_keep"] = T.keep
    return T.zones


def finish(ctx):
    """After the land's last dressing: nothing stands on a door front, a walk, a lane or a gateway of these houses."""
    m = ctx["m"]
    for (x, y) in ctx.get("house_keep", ()):
        p = (x, y, Z)
        its = m.items.get(p)
        if its and not any(i in _wall_ids() or i in (FENCE_H, FENCE_V, LAMP_POST, BENCH, EST.FOUNTAIN, EST.PAD)
                           for i, _a in its):
            m.clear_items(*p)
