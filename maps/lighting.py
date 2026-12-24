"""Night lighting for Floor 1 (Jay, 2026-11-27): "all pathways (roads) and everything in the city should be well lit and
visible even at night. ... we had a 'lower class or poor' section of the city. its fine if its not lit as well as the
rest of the city. put some torches in dungeons, and make some completely dark. players have light spells, torches, and
sources of light to illuminate the areas they want to see better in."

What this does (run by tools/mapgen.py once Floor 1 is built, before Map.finish):
  * Every road and street tile must lie within a few tiles of a light. Where one does not, a lit lamp post goes on the
    verge beside it (the free tile that covers the most dark road), never on the road, never in a building, never next
    to a door, never in a gap between two solid things (it would close the way), never next to another lamp.
  * Hearthgate's streets and plaza: a light within 3 tiles of every tile (bright).
  * Lantern Row, the poor quarter in the south-west (cheap houses, tight lanes, the Old Well Yard): within 6 (dim,
    pools of light with darker gaps between).
  * Floor 1's roads, village lanes and gate trails outside the walled hunting grounds: within 4. Not the hunting grounds
    themselves (the challenge stays), and not the stretch of the Millcross road whose lanterns the Town Works lights (a
    lamp post there would spoil that deed).
  * Dungeons (Claude's call, Jay can veto): the starter and early caves, boss halls, story rooms and the Underkeep keep
    their wall torches; the deeper caves in DARK are pitch black (no torch, lamp or fire basin at all). Their hub signs
    say so, so nobody walks in without a light by surprise.
"""
from __future__ import annotations

import hearthgate_plan as HP
import scenery as S

LAMP_POST = 8660
WALL_LAMP_H, WALL_LAMP_V = 2910, 2908                # lit wall lamps (on a horizontal / vertical wall piece)
# brightness of the lights our builders place (read from appearances.dat: street lamp 7, wall lamps and torch bearers 6,
# coal basin 8, a kettle over a campfire 5; the bare stone fire ring 1996 gives none and is not here: Floor 2 first walk,
# 2026-12-08). Fixed here so the map comes out the same with or without the client files.
LIGHT = {8660: 7, 2910: 6, 2908: 6, 2941: 6, 2931: 6, 2113: 8, 2117: 7, 2003: 5}
DARK_ONLY = {2910, 2908, 2941, 2931, 2113, 2117}    # what a dark level must not have (decorative lights only)
LAMP_UNLIT = 8659                                  # the Road Lanterns deed (maps/floor1_features.py)

REACH_TOWN, REACH_POOR, REACH_ROAD = 3, 6, 4

# hunting grounds whose lower levels are pitch dark (the deeper ones, levels 17-30): bring a light
DARK = {
    "shard_fields": "Shard Grotto",
    "old_quarry": "The Lower Works",
    "fallen_bastion": "The Bastion Cellars",
}
DARK_SIGN = "Below is pitch dark: no torches. Bring a light."


def _door_ids():
    from mapgen import FAMILIES
    out = {v for f in FAMILIES.values() for k, v in f.items() if k.startswith("door") and v}
    try:
        from mapgen import OPEN_DOOR
        out |= {v for v in OPEN_DOOR.values() if isinstance(v, int)}
    except ImportError:
        pass
    return out


def _lights(m, z):
    return {(x, y) for (x, y, zz), items in m.items.items() if zz == z and any(i in LIGHT for i, _a in items)}


def light_paths(m, tiles, z, reach, banned=frozenset(), doors=frozenset(), post=LAMP_POST, walls=True, first=(),
                squares=False, open_sky=False, round_to=None):
    """Put lamp posts beside the path tiles (a set of (x, y)) so each lies within `reach` tiles of a light. Returns the
    number of lamps placed. post: what stands on the verge (Floor 2's country has its own lanterns); walls: also hang
    lamps on street-facing walls where no post fits; first: (x, y, item) lights placed before the rest, each on the
    free verge tile nearest that spot (Floor 2's cairn lamps at the road junctions); squares: a post may stand out in
    a wide open square (Floor 2's towns); open_sky: never under raised rock or on a rock face (Floor 2's cliffs and
    mesas); round_to: a light is a circle, so a tile also has to lie within this many tiles of one as the crow flies
    (reach alone is a square, whose corners the light does not fill)."""
    lights = _lights(m, z)
    tiles = set(tiles)
    inb = set()                                           # inside a building (walls included): never
    for bd in m.buildings:
        if bd["z"] <= z <= bd.get("top", bd["z"]):
            bx, by, bw, bh = bd["rect"]
            inb |= {(x, y) for x in range(bx, bx + bw) for y in range(by, by + bh)}
    banned = set(banned) | inb

    def lit(t):
        return any(max(abs(t[0] - a), abs(t[1] - b)) <= reach and
                   (round_to is None or (t[0] - a) ** 2 + (t[1] - b) ** 2 <= round_to ** 2) for a, b in near(t, reach))

    grid = {}

    def add(p):
        lights.add(p)
        grid.setdefault((p[0] // 16, p[1] // 16), []).append(p)

    for p in list(lights):
        grid.setdefault((p[0] // 16, p[1] // 16), []).append(p)

    def near(t, r):
        for gx in range((t[0] - r) // 16, (t[0] + r) // 16 + 1):
            for gy in range((t[1] - r) // 16, (t[1] + r) // 16 + 1):
                yield from grid.get((gx, gy), ())

    def blocked(x, y):
        return (x, y, z) not in m.ground or bool(m.items.get((x, y, z))) or (x, y) in lights

    def under_rock(x, y):
        return open_sky and ((x, y, z - 1) in m.ground or m.ground.get((x, y, z)) in ROCK_FACE)

    def ok(x, y):
        if (x, y) in tiles or (x, y) in banned or not S.free(m, x, y, z) or under_rock(x, y):
            return False
        if not any((x + a, y + b) in tiles for a in (-1, 0, 1) for b in (-1, 0, 1)):
            return False                                  # only on the verge, right beside the path
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                q = (x + a, y + b, z)
                if (q[0], q[1]) in lights or any(i in doors for i, _a in m.items.get(q, [])):
                    return False
        if (blocked(x, y - 1) and blocked(x, y + 1)) or (blocked(x - 1, y) and blocked(x + 1, y)):
            return False                                  # a gap between two solid things: a lamp would close it
        return True

    placed = 0
    for (fx, fy, item) in first:
        spots = sorted(((max(abs(a), abs(b)), abs(a) + abs(b), fx + a, fy + b) for a in range(-3, 4) for b in range(-3, 4)))
        spot = next(((x, y) for _d, _e, x, y in spots if ok(x, y)), None)
        if spot and not any(max(abs(spot[0] - u), abs(spot[1] - v)) <= 4 for u, v in near(spot, 4)):
            m.put(spot[0], spot[1], z, item)
            add(spot)
            placed += 1
    for t in sorted(tiles, key=lambda p: (p[1], p[0])):
        if lit(t):
            continue
        best, score = None, 0
        for a in range(-reach, reach + 1):
            for b in range(-reach, reach + 1):
                x, y = t[0] + a, t[1] + b
                if not ok(x, y):
                    continue
                s = sum(1 for u in range(-reach, reach + 1) for v in range(-reach, reach + 1)
                        if (x + u, y + v) in tiles and not lit((x + u, y + v)))
                s = s * 100 - (abs(a) + abs(b))           # cover the most dark road; ties: the spot nearest the gap
                if round_to is not None and any(max(abs(x - u), abs(y - v)) <= 3 for u, v in near((x, y), 3)):
                    s -= 100000                           # topping up: beside another lamp only when nothing else will do
                if best is None or s > score:
                    best, score = (x, y), s
        if best:
            m.put(best[0], best[1], z, post)
            add(best)
            placed += 1
    # a square too wide to light from its edges (Highrest's market): a post out in the open, on a tile whose eight
    # neighbours are all open paving, so it never narrows a way
    def open_spot(x, y):
        if (x, y) not in tiles or (x, y) in banned or not S.free(m, x, y, z) or (x, y) in lights or under_rock(x, y):
            return False
        if any(max(abs(x - u), abs(y - v)) <= 2 for u, v in near((x, y), 2)):
            return False
        return all((x + a, y + b) in tiles and S.free(m, x + a, y + b, z) for a in (-1, 0, 1) for b in (-1, 0, 1))

    for t in (sorted(tiles, key=lambda p: (p[1], p[0])) if squares else ()):
        if lit(t):
            continue
        best, score = None, 0
        for a in range(-reach, reach + 1):
            for b in range(-reach, reach + 1):
                x, y = t[0] + a, t[1] + b
                if not open_spot(x, y):
                    continue
                sc = sum(1 for u in range(-reach, reach + 1) for v in range(-reach, reach + 1)
                         if (x + u, y + v) in tiles and not lit((x + u, y + v))) * 100 - (abs(a) + abs(b))
                if best is None or sc > score:
                    best, score = (x, y), sc
        if best:
            m.put(best[0], best[1], z, post)
            add(best)
            placed += 1
    # where no post fits (a street squeezed between buildings): a lamp on a wall that faces the street. Seen from
    # outside only on a south wall (street below it) or an east wall (street right of it), and only on a plain piece
    # (never a window, corner or door), as the house door lamps do (maps/hearthgate_dress.py)
    from mapgen import FAMILIES
    plain_h = {f["h"] for f in FAMILIES.values()}
    plain_v = {f["v"] for f in FAMILIES.values()}
    for t in (sorted(tiles, key=lambda p: (p[1], p[0])) if walls else ()):
        if lit(t):
            continue
        best = None
        for r in range(1, reach + 1):
            for a in range(-r, r + 1):
                for (x, y, kind, face) in ((t[0] + a, t[1] - r, "h", (0, 1)), (t[0] - r, t[1] + a, "v", (1, 0))):
                    have = [i for i, _a in m.items.get((x, y, z), [])]
                    if not have or have[-1] not in (plain_h if kind == "h" else plain_v) or (x, y) in lights:
                        continue
                    if (x + face[0], y + face[1]) not in tiles and not S.free(m, x + face[0], y + face[1], z):
                        continue
                    if any(max(abs(x - u), abs(y - v)) < 3 for u, v in near((x, y), 3)):
                        continue
                    best = (x, y, kind)
                    break
                if best:
                    break
            if best:
                break
        if best:
            m.put(best[0], best[1], z, WALL_LAMP_H if best[2] == "h" else WALL_LAMP_V)
            add(best[:2])
            placed += 1
    left = sorted(t for t in tiles if not lit(t))
    m.dark_left = getattr(m, "dark_left", []) + [(x, y, z) for (x, y) in left]
    return placed


def light_town(m, tx, ty, Z):
    """Hearthgate's streets and plaza bright, Lantern Row dim."""
    inside, _w = HP.hearth_tiles()
    streets = {(x, y) for (r, _g) in HP.STREETS.values() for x in range(r[0], r[0] + r[2]) for y in range(r[1], r[1] + r[3])}
    plaza = {(x, y) for x in range(HP.W) for y in range(HP.H) if HP.in_plaza(x, y) and (x, y) not in inside}
    paths = streets | plaza
    poor = {(x, y) for (x, y) in paths if poor_quarter(x, y)}
    hall = {(tx + x, ty + y) for (x, y) in inside}
    doors = _door_ids()
    n_main = light_paths(m, {(tx + x, ty + y) for (x, y) in paths - poor}, Z, REACH_TOWN, banned=hall, doors=doors)
    n_poor = light_paths(m, {(tx + x, ty + y) for (x, y) in poor}, Z, REACH_POOR, banned=hall, doors=doors)
    return n_main, n_poor


def poor_quarter(x, y):
    """Lantern Row and the Old Well Yard (town coordinates): the south-west corner inside the wall."""
    return 1 <= x <= 30 and 51 <= y <= 80


def light_roads(m, bounds, town_rect, z_top=7):
    """Floor 1's roads and trails at the surface, outside the town and the walled hunting grounds."""
    x0, y0, w, h = bounds
    tx, ty, tw, th = town_rect
    grounds = set()
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == 1:
            grounds |= L["rect"]
    doors = _door_ids()
    total = 0
    for z in sorted({t[2] for t in m.road_tiles if t[2] <= z_top}):
        deed = [(x, y) for (x, y, zz), items in m.items.items() if zz == z and any(i == LAMP_UNLIT for i, _a in items)]
        tiles = {(x, y) for (x, y, zz) in m.road_tiles if zz == z
                 and x0 <= x < x0 + w and y0 <= y < y0 + h
                 and not (tx <= x < tx + tw and ty <= y < ty + th)
                 and (x, y) not in grounds
                 and not any(max(abs(x - a), abs(y - b)) <= 8 for a, b in deed)}
        total += light_paths(m, tiles, z, REACH_ROAD, banned=grounds, doors=doors)
        if z == z_top:                                    # Hearthgate's approaches: closer lights (see REACH_APPROACH)
            near_town = {(x, y) for x, y in tiles
                         if tx - APPROACH <= x < tx + tw + APPROACH and ty - APPROACH <= y < ty + th + APPROACH}
            total += light_paths(m, near_town, z, REACH_APPROACH, banned=grounds, doors=doors)
    return total


# The first night out (first-hour play, 2026-12-23): the road east of Hearthgate's east gate met REACH_ROAD and still read
# as dark in the client, its lamps 9 to 14 tiles apart. The roads a new player walks first, within APPROACH tiles of the
# town, get a light within REACH_APPROACH instead.
APPROACH, REACH_APPROACH = 30, 3

# The first grounds' trails at night (same play: Sproutling Glade was black but for the ring round the player, and the
# starting torch is the unlit one). Their trails and clearings get lanterns on poles at the edge of the way, enough to
# walk by, not to light the whole ground: a lantern only where it lights at least TRAIL_GAIN tiles no lantern reaches.
FIRST_GROUNDS = ("starter_south", "starter_east")      # Sproutling Glade, Toad Pond
TRAIL_REACH, TRAIL_GAIN = 3, 16


def light_trails(m, ids=FIRST_GROUNDS):
    """Lanterns along the surface trails of the first grounds (no dice: the same map every build). Returns the count."""
    import dungeon as DG
    n = 0
    r = range(-TRAIL_REACH, TRAIL_REACH + 1)
    for L in getattr(m, "wilds", []):
        if L["id"] not in ids or not L.get("open"):
            continue
        z = 7
        cells = set(L["open"])
        keep = DG.keep_clear(m, z) | set(L.get("gate", ()))
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        lights = {q for q in _lights(m, z) if min(xs) - 8 <= q[0] <= max(xs) + 8 and min(ys) - 8 <= q[1] <= max(ys) + 8}
        dark = {c for c in cells if not any((c[0] + a, c[1] + b) in lights for a in r for b in r)}
        # a lantern on a tile of the way whose eight neighbours are all open ground, so it never narrows a path to nothing
        spots = sorted(c for c in cells if c not in keep and DG.open_space(m, c[0], c[1], z)
                       and any((c[0] + a, c[1] + b) not in cells for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)))
        while dark:
            best = max(((sum((p[0] + a, p[1] + b) in dark for a in r for b in r), p) for p in spots
                        if not any(max(abs(p[0] - q[0]), abs(p[1] - q[1])) < 2 * TRAIL_REACH for q in lights)),
                       default=(0, None))
            if best[0] < TRAIL_GAIN:
                break
            p = best[1]
            m.put(p[0], p[1], z, F2_POLE)
            lights.add(p)
            n += 1
            dark -= {(p[0] + a, p[1] + b) for a in r for b in r}
    return n


def darken(m):
    """The DARK grounds' lower levels: no decorative light at all. Returns the number of lights taken out."""
    n = 0
    for L in getattr(m, "wilds", []):
        if L["id"] not in DARK:
            continue
        for z, cells in L["levels"].items():
            if z <= 7:
                continue
            xs = [t[0] for t in L["boxes"][z]]
            ys = [t[1] for t in L["boxes"][z]]
            for x in range(min(xs) - 1, max(xs) + 2):
                for y in range(min(ys) - 1, max(ys) + 2):
                    items = m.items.get((x, y, z))
                    if items and any(i in DARK_ONLY for i, _a in items):
                        m.items[(x, y, z)] = [(i, a) for i, a in items if i not in DARK_ONLY]
                        n += 1
    return n


def check(m):
    """Problems for the walk test: a light left in a dark level."""
    out = []
    for L in getattr(m, "wilds", []):
        if L["id"] in DARK:
            for z in L["levels"]:
                if z > 7:
                    for (x, y) in L["levels"][z]:
                        if any(i in DARK_ONLY for i, _a in m.items.get((x, y, z), [])):
                            out.append(f"lighting: a light in the dark level {DARK[L['id']]} at {x},{y},{z}")
    return out


def _box(m, nw, se):
    """The (x, y, z) tiles of the square between two named points (none when either is missing)."""
    if nw not in m.points or se not in m.points:
        return set()
    (x0, y0, z), (x1, y1, _z) = m.points[nw], m.points[se]
    return {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def build(m, bounds, town, Z=7):
    """Floor 1's night lighting. bounds = (x0, y0, w, h) of the floor, town = (tx, ty) of Hearthgate's corner."""
    tx, ty = town
    dark = darken(m)
    from floor1_features import _hub_line
    for L in getattr(m, "wilds", []):
        if L["id"] in DARK and any(z > 7 for z in L["levels"]):
            _hub_line(m, L, DARK_SIGN)
    n_main, n_poor = light_town(m, tx, ty, Z)
    n_road = light_roads(m, bounds, (tx, ty, HP.W, HP.H))
    # every Floor 1 cave not dark on purpose, lit as Floor 2's are (the lead, 2026-12-23, after the cave walk: the siege
    # hall, the arena and the boss vaults must be readable, players have to see the warning marks); the siege's throne
    # square stays free of basins, since holding it is the siege
    light_caves(m, 1, avoid=_box(m, "siege_throne_nw", "siege_throne_se"))
    n_trail = light_trails(m)
    print(f"lighting: {n_main} lamp posts in Hearthgate, {n_poor} in Lantern Row, {n_road} along the roads, {n_trail} on the first grounds' trails; "
          f"{dark} lights taken out of the dark caves; {len(getattr(m, 'dark_left', []))} path tiles left unlit")


# ===================================================================================================== Floor 2 (HL12)
# Floor 2, the Highlands (roadmap HL12; Jay's rule above holds on every floor). Run by tools/mapgen.py after every floor
# is built, so it reads the roads as they finally stand: a road, spur, lane or street added later (the houses' lanes,
# a new path to a landmark) is in m.road_tiles and gets its lights on the next build, with no list to keep.
#   * Highrest and the houses' grounds (every "town" zone): a light within 3 tiles (the town's own gold lamp posts, and
#     wall lamps where the street is squeezed between houses).
#   * The country's roads, spurs and paths: within 5, plainer and sparser than in town: herders' lanterns on poles on
#     the verge, and a cairn lamp (a stone fire basin) at every road junction first.
#   * The Pass: coal basins along the canyon up to the Horn Brute's basin, torches on the lane's wall to the tower.
#   * Never inside a hunting ground (the walled grounds' rectangles), never in a dark cave.
# check_floor2() fails the map build when a Floor 2 road tile is left unlit or a light stands in a dark cave.
F2_POLE = 2109          # a lantern on a pole (Tibia's plain "street lamp"): the herders' lanterns along the country roads
F2_CAIRN = 2115         # a stone coal basin: the cairn lamps at the junctions
F2_BASIN = 2113         # coal basins up the Pass's canyon
TORCH_H, TORCH_V = 2941, 2931
LIGHT.update({F2_POLE: 7, F2_CAIRN: 7})
DARK_ONLY |= {F2_POLE, F2_CAIRN}
REACH_COUNTRY = 5
ROCK_FACE = {1128}      # the cliff and rock ground under the raised land
JUNCTION_RING = 4       # a road tile is at a junction when the road leaves the ring this far round it three or more ways
JUNCTION_GAP = 10       # junctions closer than this are one crossing

# Floor 2's party caves (Claude's call, Jay can veto): the two deepest are pitch dark, the two shallower keep torches.
DARK.update({
    "f2_steppe": "The Dry Wells",           # under Dustwind Steppe (46-54): a dry riverbed of well shafts, no fire down there
    "f2_canyon": "The Stampede Deeps",      # under Bullrun Canyon (52-60), the floor's hardest ground: the herds' dark
})


def _floor_box(n):
    from floors import origin, SIZE
    x0, y0 = origin(n)
    return x0, y0, SIZE


def _in_rect(x, y, r):
    return r[0] <= x <= r[2] and r[1] <= y <= r[3]


def junctions(tiles, ring=JUNCTION_RING):
    """The middles of the road junctions among `tiles` (a set of (x, y)): places where, on the square ring `ring` tiles
    round a road tile, the road crosses it in three or more separate stretches."""
    order = ([(a, -ring) for a in range(-ring, ring)] + [(ring, b) for b in range(-ring, ring)] +
             [(a, ring) for a in range(ring, -ring, -1)] + [(-ring, b) for b in range(ring, -ring, -1)])
    hits = set()
    for (x, y) in tiles:
        on = [(x + a, y + b) in tiles for a, b in order]
        if all(on) or not any(on):
            continue
        k = on.index(False)
        on = on[k:] + on[:k]
        runs = sum(1 for i in range(len(on)) if on[i] and not on[i - 1])
        if runs >= 3:
            hits.add((x, y))
    out, seen = [], set()
    for h in sorted(hits):
        if h in seen:
            continue
        grp, todo = [], [h]
        seen.add(h)
        while todo:
            c = todo.pop()
            grp.append(c)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    q = (c[0] + a, c[1] + b)
                    if q in hits and q not in seen:
                        seen.add(q)
                        todo.append(q)
        cx = sum(p[0] for p in grp) / len(grp)
        cy = sum(p[1] for p in grp) / len(grp)
        out.append((len(grp), min(grp, key=lambda p: ((p[0] - cx) ** 2 + (p[1] - cy) ** 2, p))))
    # one junction, one cairn: places closer than JUNCTION_GAP are the same crossing seen twice (wide roads)
    keep = []
    for _n, p in sorted(out, key=lambda t: (-t[0], t[1])):
        if all(max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= JUNCTION_GAP for q in keep):
            keep.append(p)
    return sorted(keep)


def _f2_areas(m, n=2):
    """(country road tiles, town road tiles, ground rect tiles) of floor n at the surface, by z: {z: (country, town)}."""
    x0, y0, size = _floor_box(n)
    grounds = set()
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == n:
            grounds |= L["rect"]
    towns = [zn[1:5] for zn in m.zones if zn[0] == "town" and zn[5] in (7, None)
             and x0 <= zn[1] < x0 + size and y0 <= zn[2] < y0 + size]
    out = {}
    for (x, y, z) in m.road_tiles:
        if not (x0 <= x < x0 + size and y0 <= y < y0 + size) or (x, y) in grounds:
            continue
        country, town = out.setdefault(z, (set(), set()))
        (town if any(_in_rect(x, y, r) for r in towns) else country).add((x, y))
    return out, grounds


def _pass_paths(m, n=2):
    """The Pass's canyon and lane (world (x, y) at z 7), if the tower part built them."""
    sp = getattr(m, "floor2_spire", None)
    if n != 2 or not sp or "pass_" not in sp:
        return set(), set(), set()
    x0, y0, _s = _floor_box(n)
    w = lambda cells: {(x0 + x, y0 + y) for (x, y) in cells}
    return w(sp["pass_"]["canyon"]), w(sp["pass_"]["lane"]), w(sp["pass_"]["arena"])


def build_floor2(m, n=2):
    """Floor 2's night lighting (see above). Returns a dict of counts and prints one line."""
    from floor1_features import _hub_line
    dark = darken(m)
    signs = 0
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == n and L["id"] in DARK and any(z > 7 for z in L["levels"]):
            signs += bool(_hub_line(m, L, DARK_SIGN))
    areas, grounds = _f2_areas(m, n)
    doors = _door_ids()
    counts = dict(town=0, country=0, cairns=0, pass_=0, dark=dark, signs=signs)
    for z, (country, town) in sorted(areas.items()):
        houses = {(x, y) for (x, y, zz) in m.house if zz == z}
        ramps = {(x, y) for (x, y, zz) in getattr(m, "ramp_tiles", ()) if zz == z}
        banned = grounds | houses | ramps
        counts["town"] += light_paths(m, town, z, REACH_TOWN, banned=banned, doors=doors, squares=True, open_sky=True)
        cairns = [(x, y, F2_CAIRN) for (x, y) in junctions(country | town) if (x, y) in country]
        counts["country"] += light_paths(m, country, z, REACH_COUNTRY, banned=banned, doors=doors, post=F2_POLE,
                                         walls=False, first=cairns, open_sky=True)
    canyon, lane, arena = _pass_paths(m, n)
    if canyon:
        from mapgen import FAMILIES
        z = 7
        banned = arena | lane | grounds
        counts["pass_"] += light_paths(m, canyon, z, 4, banned=banned, doors=doors, post=F2_BASIN, walls=False, squares=True,
                                       open_sky=True)
        # the lane to the tower door: a torch on its west wall every five tiles (seen from the lane: wall west of it)
        piece = FAMILIES["stone"]["v"]
        xs = sorted({x for x, _y in lane})
        for y in sorted({y for _x, y in lane}):
            wx = xs[0]
            its = [i for i, _a in m.items.get((wx, y, z), [])]
            if y % 5 == 0 and its and its[-1] == piece:
                m.put(wx, y, z, TORCH_V)
                counts["pass_"] += 1
    counts["gaps"] = _light_gaps(m, n, areas, grounds, doors)
    counts["switchback"] = len(switchback_lamps(m, n))
    light_caves(m, n)
    x0, y0, size = _floor_box(n)
    counts["cairns"] = sum(1 for (x, y, z), its in m.items.items() if x0 <= x < x0 + size and y0 <= y < y0 + size
                           and any(i == F2_CAIRN for i, _a in its))
    m.f2_lit = dict(counts)
    print(f"lighting, Floor {n}: {counts['town']} lamps in Highrest and the house lanes, {counts['country']} lights on "
          f"the country roads ({counts['cairns']} cairn lamps at junctions), {counts['pass_']} in the Pass, "
          f"{counts['switchback']} on the Switchback for the lamplighter; "
          f"{dark} lights taken out of the dark caves; {len(check_floor2(m, n))} problems")
    return counts


ROUND = 5.5             # a road tile this far from its light still gets about a quarter of it
ROUND_LIMIT = 6         # the pass aims for ROUND; the build fails past this, where a lantern gives a fifth of its light
PAVING = {429, 430, 436, 416, 870}                     # laid paths that are not on the road list: garden walks, avenues


def garden_walks(m, n=2):
    """Paved walks outside the town streets (the Spire Manor's avenue and garden, the mansions' yards), as (x, y) at z 7:
    not in a building, a hunting ground or the tower."""
    x0, y0, size = _floor_box(n)
    out = {(x, y) for (x, y, z), g in m.ground.items() if z == 7 and g in PAVING and x0 <= x < x0 + size
           and y0 + 92 <= y < y0 + size and (x, y, z) not in m.road_tiles and (x, y, z) not in m.house}
    for bd in m.buildings:
        bx, by, bw, bh = bd["rect"]
        out -= {(x, y) for x in range(bx, bx + bw) for y in range(by, by + bh)}
    for L in getattr(m, "wilds", []):
        out -= L["rect"]
    return out


def gate_tiles(m, n=2):
    """The gate openings of the floor's hunting grounds."""
    return set().union(*(set(L["gate"]) for L in getattr(m, "wilds", []) if L["c"].get("floor", 1) == n))


def den_ways(m, n=2):
    """{ground: the passage to its party cave's way down, with the lane before it}, as (x, y) at z 7."""
    out = {}
    for L in getattr(m, "wilds", []):
        p = m.points.get(f"den_{L['id']}")
        if p and L["c"].get("floor", 1) == n:
            out[L["id"]] = {(p[0], p[1] - k) for k in range(4)}
    return out


def _light_gaps(m, n, areas, grounds, doors):
    """What the first pass leaves dim (HL2 and HL3, 2026-12-24, measured as the round light it is): road bends between two
    lamps, the gate openings of the hunting grounds, the paved garden walks, and the mouths of the party caves, each
    marked with a stone basin (the caves below stay as dark as their signs say)."""
    houses = {(x, y) for (x, y, z) in m.house if z == 7}
    ramps = {(x, y) for (x, y, z) in getattr(m, "ramp_tiles", ()) if z == 7}
    banned = grounds | houses | ramps | {(x, y) for (x, y, z) in m.road_tiles if z == 7}
    country = set(areas.get(7, (set(), set()))[0])
    dens = 0
    for gid, way in sorted(den_ways(m, n).items()):
        dens += light_paths(m, way, 7, 4, banned=houses | ramps, doors=doors, post=F2_CAIRN, walls=False, open_sky=True)
    walks = light_paths(m, garden_walks(m, n), 7, REACH_ROAD, banned=banned, doors=doors, walls=False, open_sky=True,
                        round_to=ROUND)
    roads = light_paths(m, country | gate_tiles(m, n), 7, REACH_COUNTRY, banned=banned, doors=doors, post=F2_POLE,
                        walls=False, open_sky=True, round_to=ROUND)
    print(f"lighting, Floor {n}, the gaps: {roads} lanterns at road bends and gates, {walks} lamps on garden walks, "
          f"{dens} basins at the party caves' mouths")
    return roads + walks + dens


def switchback_lamps(m, n=2):
    """The lamp posts along Highrest's Switchback, in order from the West Gate up: named points f2_switchback_lamp_<i>
    for the evening event that lights them one by one at dusk (scripts/spirebound/floor2_evening.lua)."""
    import highrest_plan as HRP
    x0, y0, _s = _floor_box(n)
    ox, oy = x0 + HRP.TOWN[0], y0 + HRP.TOWN[1]
    pts = next((p for name, _g, p, _w in HRP.STREETS if name == "the Switchback"), None)
    if not pts:
        return []
    pts = [(ox + x, oy + y) for x, y in pts]
    found = {}
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for x in range(min(ax, bx) - 3, max(ax, bx) + 4):
            for y in range(min(ay, by) - 3, max(ay, by) + 4):
                if any(i == LAMP_POST for i, _a in m.items.get((x, y, 7), [])):
                    found[(x, y)] = True

    def along(p):                                     # how far up the Switchback the lamp stands
        best, run = None, 0.0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            seg = abs(bx - ax) + abs(by - ay)
            t = 0.0 if seg == 0 else max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / float(seg * seg)))
            cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
            d = max(abs(p[0] - cx), abs(p[1] - cy))
            if best is None or d < best[0]:
                best = (d, run + t * seg)
            run += seg
        return best[1]

    lamps = sorted(found, key=lambda p: (along(p), p))
    for i, (x, y) in enumerate(lamps, 1):
        m.points[f"f2_switchback_lamp_{i}"] = (x, y, 7)
    return lamps


# ===================================================================================================== caves (MW8)
# The Floor 1 cave walk (2026-12-23) found caves with no light that were never meant to be dark, and rooms lit only on
# their outer walls. Every cave that is not dark on purpose gets light across its rooms: a torch on a wall that faces
# the floor where one reaches the dark, else a coal basin out in the open. No dice: nothing else on the map moves.
CAVE_REACH = 5                                         # a floor tile counts as lit with a light within 5 tiles
CAVE_MIN = 25                                          # smaller patches are nooks
CAVE_SLACK = 0.05                                      # share of a cave's floor that may stay further from a light
COVERED = {1: (), 2: ("f2_apex_cave_exit",)}           # caves inside a hill, on ground level: found by a point in them
DARK_PLACES = {                                        # dark on purpose, besides the DARK grounds
    "f2_grotto_pictures_floor": "the waterfall grotto (HL6: hold fire to the herd pictures)",
    "sealed_cut_entry": "the Sealed Cut (Jay, 2026-11-27: a secret for climbers who bring a light)",
}


def caves(m, n, block=None):
    """[(set of (x, y), z)] of every walkable place below ground on floor n that is meant to be lit."""
    import wilds
    block = wilds.blockers() if block is None else block
    from finished_check import floor_box                   # _floor_box does not know Floor 1
    x0, y0, x1, y1 = floor_box(n)
    dark = set()
    for L in getattr(m, "wilds", []):
        if L["id"] in DARK:
            for z in L["levels"]:
                if z > 7:
                    xs, ys = [t[0] for t in L["boxes"][z]], [t[1] for t in L["boxes"][z]]
                    dark |= {(x, y, z) for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1)}
    dark |= {m.points[k] for k in DARK_PLACES if k in m.points}
    starts = [p for p in sorted(m.ground) if p[2] >= 8 and x0 <= p[0] < x1 and y0 <= p[1] < y1]
    starts += [(x + a, y + b, z) for k in COVERED.get(n, ()) if k in m.points for x, y, z in [m.points[k]]
               for a in (-1, 0, 1) for b in (-1, 0, 1)]
    seen, out = set(), []
    for p in starts:
        if p in seen or not wilds.walkable(m, p, block):
            continue
        seen.add(p)
        cells, todo = {p}, [p]
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    q = (x + a, y + b, z)
                    if q not in seen and wilds.walkable(m, q, block):
                        seen.add(q)
                        cells.add(q)
                        todo.append(q)
        near = {(x + a, y + b, z) for x, y, z in cells for a in (-1, 0, 1) for b in (-1, 0, 1)}
        if len(cells) >= CAVE_MIN and not near & dark and not any(m.house.get(q) for q in cells):
            out.append(({(x, y) for x, y, _z in cells}, p[2]))
    return out


def unlit(m, cells, z):
    """The floor tiles of a cave with no light within CAVE_REACH tiles."""
    r = range(-CAVE_REACH, CAVE_REACH + 1)
    lit = set()
    xs, ys = [x for x, _y in cells], [y for _x, y in cells]
    for x in range(min(xs) - CAVE_REACH, max(xs) + CAVE_REACH + 1):
        for y in range(min(ys) - CAVE_REACH, max(ys) + CAVE_REACH + 1):
            if any(i in LIGHT for i, _a in m.items.get((x, y, z), [])):
                lit |= {(x + a, y + b) for a in r for b in r}
    return cells - lit


def light_cave(m, cells, z, avoid=()):
    """Light a cave until every tile that can be reached is lit. Returns (torches, basins) put up. avoid: (x, y) tiles
    no basin may stand on (a scripted square such as the siege's throne)."""
    import dungeon as DG
    from mapgen import FAMILIES
    north = {f["h"] for f in FAMILIES.values()} | {DG.CAVE_STRAIGHT["S"]}
    west = {f["v"] for f in FAMILIES.values()} | {DG.CAVE_STRAIGHT["E"]}
    keep = DG.keep_clear(m, z) | set(avoid)
    dark = unlit(m, cells, z)
    walls = {}
    for x, y in cells:
        for p, pieces, item in (((x, y - 1), north, TORCH_H), ((x - 1, y), west, TORCH_V)):
            its = [i for i, _a in m.items.get((*p, z), [])]
            if len(its) == 1 and its[0] in pieces:
                walls[p] = item
    # a basin on an empty tile whose eight neighbours can all be walked on can never close a way (bones may lie there)
    open_ = {c for c in cells if c not in keep and DG.floor_free(m, *c, z)
             and all((c[0] + a, c[1] + b) in cells for a, b in DG.D8)}
    r = range(-CAVE_REACH, CAVE_REACH + 1)
    done = [0, 0]
    while dark:
        reach = lambda p: sum((p[0] + a, p[1] + b) in dark for a in r for b in r)
        best = max(((reach(p) * (3 if k == 0 else 2), -k, p) for k, s in enumerate((walls, open_)) for p in s),
                   default=(0, 0, None))                       # a wall torch is taken before a basin of the same worth
        if best[0] < 12:                                       # what is left is a nook of a few tiles
            break
        p = best[2]
        if best[1] == 0:
            m.put(*p, z, walls.pop(p))
            done[0] += 1
        else:
            m.put(*p, z, F2_BASIN)
            open_ -= {(p[0] + a, p[1] + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
            done[1] += 1
        dark -= {(p[0] + a, p[1] + b) for a in r for b in r}
    return done


def light_caves(m, n, avoid=()):
    """Every cave of floor n that is not dark on purpose. avoid: (x, y, z) tiles no basin may stand on."""
    avoid = set(avoid)
    got = [light_cave(m, cells, z, {(x, y) for x, y, az in avoid if az == z}) for cells, z in caves(m, n)]
    print(f"cave lights, Floor {n}: {len(got)} places, {sum(a for a, _b in got)} torches and {sum(b for _a, b in got)} "
          "coal basins added")
    return got


def check_floor2(m, n=2):
    """Problems for the map build: a Floor 2 road, street, lane or Pass path tile with no light near it (3 tiles in a
    town zone, 5 in the country, 4 in the Pass), or a light in one of Floor 2's dark caves."""
    out = []
    areas, _g = _f2_areas(m, n)
    canyon, _lane, _arena = _pass_paths(m, n)
    sets = [(z, country, REACH_COUNTRY) for z, (country, _t) in areas.items()]
    sets += [(z, town, REACH_TOWN) for z, (_c, town) in areas.items()]
    if canyon:
        sets.append((7, canyon - set().union(*(c for c, _t in areas.values())), 4))
    for z, tiles, reach in sets:
        lights = _lights(m, z)
        grid = {}
        for (a, b) in lights:
            grid.setdefault((a // 8, b // 8), []).append((a, b))
        for (x, y) in sorted(tiles, key=lambda p: (p[1], p[0])):
            near = (q for gx in range((x - reach) // 8, (x + reach) // 8 + 1)
                    for gy in range((y - reach) // 8, (y + reach) // 8 + 1) for q in grid.get((gx, gy), ()))
            if not any(max(abs(x - a), abs(y - b)) <= reach for a, b in near):
                out.append(f"lighting: Floor {n} path tile {x},{y},{z} has no light within {reach} tiles")
    lights = _lights(m, 7)                                # HL2 and HL3: what the gaps pass lit stays lit, as round light
    country = set(areas.get(7, (set(), set()))[0])
    dens = set().union(*den_ways(m, n).values()) if den_ways(m, n) else set()
    for what, tiles, far in (("road", country, ROUND_LIMIT), ("gate", gate_tiles(m, n), ROUND_LIMIT),
                             ("garden walk", garden_walks(m, n), ROUND_LIMIT), ("cave mouth", dens, ROUND_LIMIT)):
        for (x, y) in sorted(tiles, key=lambda p: (p[1], p[0])):
            if not any((x - a) ** 2 + (y - b) ** 2 <= far * far for a, b in lights):
                out.append(f"lighting: Floor {n} {what} tile {x},{y},7 is dim: no light within {far} tiles")
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == n and L["id"] in DARK:
            for z in L["levels"]:
                if z > 7:
                    xs = [t[0] for t in L["boxes"][z]]
                    ys = [t[1] for t in L["boxes"][z]]
                    for x in range(min(xs) - 1, max(xs) + 2):
                        for y in range(min(ys) - 1, max(ys) + 2):
                            if any(i in DARK_ONLY for i, _a in m.items.get((x, y, z), [])):
                                out.append(f"lighting: a light in the dark cave {DARK[L['id']]} at {x},{y},{z}")
    return out
