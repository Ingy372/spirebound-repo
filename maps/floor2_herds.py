"""Floor 2's small game (roadmap HL12; DESIGN.md 3.4b; plan docs/superpowers/specs/2026-12-07-floor2-plan.md section 4):
herds of harmless grazers on the open land between the grounds, so the Highlands feel alive.

Three kinds (numbers and looks: tools/floor2_monsters.py HERDS), each in a herd that grazes together:
  Highland Roe   small deer, herds of four, on the Downs
  Fell Wether    the herders' half-wild woolly wethers, flocks of five, on the Shelf (herders' country)
  Heath Grouse   coveys of three, on both steps
Shy like Floor 1's small game (they keep away from people), and the floor's twist goes one better: when one of a herd
is hurt, the whole herd bolts at once (scripts/spirebound/floor2_herds.lua). Never on a road, never near a town, a
house, a hunting ground or its gate, a landmark or another spawn, never on the Bone Mesas, never on raised rock.
Same places every build: no randomness, and nothing taken from the map's shared random numbers.
Run by tools/mapgen.py after every floor is built (the roads and houses then stand where they finally are).
"""
from floor1_plan import spawn_time
import scenery as S

FLOOR = 2
HERDS = [  # (name, how many in a herd, the step it grazes on: "downs", "shelf" or None for both)
    ("Highland Roe", 4, "downs"),
    ("Fell Wether", 5, "shelf"),
    ("Heath Grouse", 3, None),
]
PER_KIND = 4            # herds of each kind
# HL10 (The First Saddle, design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md section 5): the Fell Pony
# herds, one coat per herd, each grazing two meadows on the Downs (when a herd bolts, a gentler finds it again at its
# other meadow). Placed after the other herds, so none of theirs moves; named points f2_pony_<coat>_<meadow>.
PONIES = [("Dun Fell Pony", 3), ("Grulla Fell Pony", 3), ("Red Dun Fell Pony", 3)]
PONY_MEADOWS = 2
PONY_GAPS = (20, 16, 12, 9, 6)  # tiles between a pony herd and any other herd (GAP first): the widest that still finds room
GAP = 20                # tiles between two herds
AWAY_GROUND = 8         # from a walled ground's wall
AWAY_GATE = 16          # from a ground's gate (the gate stays quiet)
AWAY_TOWN = 8           # from Highrest's wall and from every house's grounds
AWAY_SPAWN = 12         # from any other monster spawn or named place (landmarks, NPCs, secrets)
AWAY_ROAD = 3
RADIUS = 4              # the herd wanders this far from its spot, and so stays together
RESPAWN = 150
WALK = set(S.FLOWERS + S.FERNS + S.STONES + [106])     # flowers, ferns, pebbles and long grass: a herd grazes over them


def _ground(m, p):
    """The ground as the land laid it, before maps/floor2_outlines.py roughened the outlines (it records what it
    changed in m.outline_was): the herds and meadows are placed as they were, and every tile they stand on is still open
    afterwards, since that pass only ever takes rock away and swaps grass with earth."""
    was = getattr(m, "outline_was", {})
    return was[p] if p in was else m.ground.get(p)


def _open(m, p):
    """Plain ground at the surface a grazer can stand on: no water, nothing raised over it, nothing solid on it."""
    g = _ground(m, p)
    return (g is not None and g not in range(4597, 4645) and g != 1128 and _ground(m, (p[0], p[1], p[2] - 1)) is None
            and all(i in WALK for i, _a in m.items.get(p, [])))


def _steps():
    import floor2_country
    return floor2_country.step_of


def _herd_offsets(m, x, y, z, n):
    """n free tiles round (x, y), the spot itself first (a tight group)."""
    ring = sorted(((max(abs(a), abs(b)), abs(a) + abs(b), a, b) for a in range(-2, 3) for b in range(-2, 3)))
    out = []
    for _d, _e, a, b in ring:
        if _open(m, (x + a, y + b, z)):
            out.append((a, b))
        if len(out) == n:
            break
    return out


def candidates(m):
    """Free spots on the Downs and the Shelf for a herd: (x, y, step)."""
    from floors import origin, SIZE
    from mapgen import ID
    X0, Y0 = origin(FLOOR)
    Z = 7
    step_of = _steps()
    open_ground = set(ID["grass"]) | {4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522, 970, 971, 972}
    roads = {(x, y) for (x, y, z) in m.road_tiles if z == Z and X0 <= x < X0 + SIZE and Y0 <= y < Y0 + SIZE}
    rects, gates = [], []
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == FLOOR:
            xs = [t[0] for t in L["rect"]]
            ys = [t[1] for t in L["rect"]]
            rects.append((min(xs), min(ys), max(xs), max(ys)))
            gates += [(gx, gy) for gx, gy in L.get("gate", ())]
    towns = [zn[1:5] for zn in m.zones if zn[0] == "town" and X0 <= zn[1] < X0 + SIZE and Y0 <= zn[2] < Y0 + SIZE]
    taken = [(p[0], p[1]) for _n, p, *_r in m.monsters if p[2] == Z and X0 <= p[0] < X0 + SIZE and Y0 <= p[1] < Y0 + SIZE]
    taken += [(p[0], p[1]) for p in m.points.values() if p[2] in (Z, Z - 1) and X0 <= p[0] < X0 + SIZE and Y0 <= p[1] < Y0 + SIZE]
    taken += [(pos[0], pos[1]) for _name, pos in getattr(m, "npcs", []) if pos[2] == Z]

    def near_rect(x, y, r, d):
        return r[0] - d <= x <= r[2] + d and r[1] - d <= y <= r[3] + d

    out = []
    for ly in range(14, SIZE - 14, 2):
        for lx in range(14, SIZE - 14, 2):
            st = step_of(lx, ly)
            if st == "mesas":
                continue
            x, y = X0 + lx, Y0 + ly
            if _ground(m, (x, y, Z)) not in open_ground or not _open(m, (x, y, Z)):
                continue
            if any(near_rect(x, y, r, AWAY_GROUND) for r in rects) or any(near_rect(x, y, r, AWAY_TOWN) for r in towns):
                continue
            if any(max(abs(x - a), abs(y - b)) < AWAY_GATE for a, b in gates):
                continue
            if any((x + a, y + b) in roads for a in range(-AWAY_ROAD, AWAY_ROAD + 1) for b in range(-AWAY_ROAD, AWAY_ROAD + 1)):
                continue
            if any(max(abs(x - a), abs(y - b)) < AWAY_SPAWN for a, b in taken):
                continue
            # room to graze: the 3 x 3 round the spot is open ground at the surface
            if not all(_open(m, (x + a, y + b, Z)) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                continue
            out.append((x, y, st))
    return out


def place(m):
    """Put Floor 2's herds on the map (m.monsters). Returns [(name, (x, y, z), count)] and keeps it on m.f2_herds."""
    Z = 7
    cands = candidates(m)
    placed, spots = [], []
    for k in range(PER_KIND):
        for name, n, step in HERDS:
            pool = [c for c in cands if (step is None or c[2] == step)
                    and all(max(abs(c[0] - a), abs(c[1] - b)) >= GAP for a, b in spots)]
            if not pool:
                continue
            # the spot furthest from every herd already placed (the first one: furthest north-west on its step)
            best = max(pool, key=lambda c: (min([max(abs(c[0] - a), abs(c[1] - b)) for a, b in spots] or [0]), -c[1], -c[0]))
            offs = _herd_offsets(m, best[0], best[1], Z, n)
            kids = [(name, a, b, spawn_time(RESPAWN)) for a, b in offs]
            m.monsters.append((kids, (best[0], best[1], Z), RADIUS, len(kids), spawn_time(RESPAWN)))
            spots.append(best[:2])
            placed.append((name, (best[0], best[1], Z), len(kids)))
    m.f2_herds = placed
    for i, (name, p, _n) in enumerate(placed, 1):      # named places for the tests and the testers
        m.points[f"f2_herd_{i}"] = p
    drink = drinking_place(m, spots)
    if drink:
        m.points["f2_dusk_drink"] = drink
    m.f2_ponies = []
    for meadow in range(1, PONY_MEADOWS + 1):
        for coat, (name, n) in enumerate(PONIES, 1):
            pool = []
            for steps in (("downs",), ("downs", "shelf")):   # the Downs first; the Shelf's edge if they are full
                for gap in PONY_GAPS:   # the Downs are already well grazed: the ponies take the widest room still free
                    pool = [c for c in cands if c[2] in steps and all(max(abs(c[0] - a), abs(c[1] - b)) >= gap for a, b in spots)]
                    if pool:
                        break
                if pool:
                    break
            if not pool:
                continue
            best = max(pool, key=lambda c: (min([max(abs(c[0] - a), abs(c[1] - b)) for a, b in spots] or [0]), -c[1], -c[0]))
            offs = _herd_offsets(m, best[0], best[1], Z, n)
            kids = [(name, a, b, spawn_time(RESPAWN)) for a, b in offs]
            m.monsters.append((kids, (best[0], best[1], Z), RADIUS, len(kids), spawn_time(RESPAWN)))
            spots.append(best[:2])
            m.f2_ponies.append((name, (best[0], best[1], Z), len(kids)))
            m.points[f"f2_pony_{coat}_{meadow}"] = (best[0], best[1], Z)
    return placed


def drinking_place(m, herds=()):
    """Where a herd comes down to drink at dusk (scripts/spirebound/floor2_evening.lua): an open bank of the Hornwater's
    lake, away from roads, houses, grounds and spawns, as near the middle of the lake's shore as there is room."""
    from floors import origin, SIZE
    import floor2_country as C
    X0, Y0 = origin(FLOOR)
    Z = 7
    lcx, lcy = X0 + C.LAKE[0], Y0 + C.LAKE[1]
    water = range(4597, 4645)
    roads = {(x, y) for (x, y, z) in m.road_tiles if z == Z}
    towns = [zn[1:5] for zn in m.zones if zn[0] == "town" and X0 <= zn[1] < X0 + SIZE and Y0 <= zn[2] < Y0 + SIZE]
    rects = []
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == FLOOR:
            xs = [t[0] for t in L["rect"]]
            ys = [t[1] for t in L["rect"]]
            rects.append((min(xs), min(ys), max(xs), max(ys)))
    taken = [(p[0], p[1]) for _n, p, *_r in m.monsters if p[2] == Z] + list(herds)
    best = None
    for y in range(lcy - 40, lcy + 41):
        for x in range(lcx - 50, lcx + 51):
            if not _open(m, (x, y, Z)) or not any(_ground(m, (x + a, y + b, Z)) in water for a in (-1, 0, 1) for b in (-1, 0, 1)):
                continue
            if sum(_open(m, (x + a, y + b, Z)) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)) < 10:
                continue                                  # room on the bank for five roe
            if any((x + a, y + b) in roads for a in range(-4, 5) for b in range(-4, 5)):
                continue
            if any(r[0] - 10 <= x <= r[2] + 10 and r[1] - 10 <= y <= r[3] + 10 for r in towns + rects):
                continue
            if any(max(abs(x - a), abs(y - b)) < 10 for a, b in taken):
                continue
            d = (x - lcx) ** 2 + (y - lcy) ** 2
            if best is None or (d, y, x) < best[0]:
                best = ((d, y, x), (x, y, Z))
    return best[1] if best else None


def check(m):
    """Problems: a kind with no herd, a herd standing on a road or in a ground."""
    out = []
    placed = getattr(m, "f2_herds", [])
    for name, _n, _s in HERDS:
        if not any(p[0] == name for p in placed):
            out.append(f"Floor 2 herds: no herd of {name} found room on the open land")
    for coat in range(1, len(PONIES) + 1):
        for meadow in range(1, PONY_MEADOWS + 1):
            if f"f2_pony_{coat}_{meadow}" not in m.points:
                out.append(f"Floor 2 herds: no meadow {meadow} for the {PONIES[coat - 1][0]} herd (HL10)")
    if "f2_dusk_drink" not in m.points:
        out.append("Floor 2 herds: no open bank on the Hornwater for the herd that drinks at dusk")
    return out
