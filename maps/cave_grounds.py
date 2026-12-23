"""A floor and a wall dressing of its own for each cave and dungeon on Floors 1 and 2.

Jay, 2026-12-23, after looking at the twelve caves: "the sunken grotto needs a different floor. they all have the same
exact floor style" and "the tile needs to look different so it stands out from the others. it doesnt have to be totally
unique every time, but we dont want every dungeon looking the same" ("same for all the other map work"). The layouts
stand; this gives each place a ground that suits what it is, from grounds Canary's hand-made map uses below ground at
about the same walking speed as the old dirt floor (speeds 100 to 125: a slower floor would change the hunt), and dresses
its dirt walls with the overlay pieces that map lays on them (tools/cave_dressing.json, learned by
tools/learn_cave_dressing.py: moss, slime, small branches, fallen debris, each only on the wall pieces it is drawn for).

Run by Map.finish (tools/mapgen.py) before the edges, so a pool's shoreline is drawn on the new floor. Each place is
found by a named point inside it (the cave a point stands in, at that level), so a reshaped cave keeps its style. Only
the old floor is repainted (dirt floor, or the stone floor of a built cave): stairs, holes, water and anything special
stay. Its own random numbers: nothing else on the map moves. The five caves Jay approved as they were (the Wallows, the
Under-Hive, the Smugglers' Cellar, the Rootcellar, the Ridge Tunnels) keep their look.
tools/cave_floor_check.py (run by the map build) fails when more than about a third of a floor's caves share one floor.
"""
import json
import random
from pathlib import Path

import dungeon as DG

ROOT = Path(__file__).resolve().parent.parent
OLD_FLOOR = set(DG.DIRT_FLOOR) | {416}               # what a cave was laid in before (natural dirt, built stone)
ROCK_SOIL = list(range(4394, 4411))                  # grey rock soil, 17 looks
GRAY_SAND = list(range(19271, 19278))                # dusty grey sand, 7 looks
STONES = [1855, 1856, 1857]                          # loose stones (walk over)
MOSSY_SPOTS = [4573, 4574, 4575]
MUSHROOMS = [3914, 3915, 3916, 3917, 3918, 3919]     # giggle, cat's food and glimmer caps (walk over)
SMALL_CRYSTALS = [15466, 14952]
STRAW = [5484, 5485, 5554, 5555]
DEBRIS = [6373, 6379, 6381] + DG.DEBRIS

# floor: ground ids (variants of one look); walls: (overlay kind, share of the dirt-wall pieces it dresses);
# bits: walk-over things on the floor (share of free floor tiles); solid: (things, one per this many tiles) in open space;
# accent: {old patch ground: new grounds}, for the patches of earth a cave's builder laid among its dirt (Floor 2's caves)
STYLES = {
    "moss":     dict(floor=[194], walls=[("moss", 0.30), ("slime", 0.10)], bits=(MOSSY_SPOTS + STONES[:1], 0.05),
                     about="wet, moss-dark earth and slimed walls round the spring lake"),
    "roots":    dict(floor=[368], walls=[("roots", 0.35), ("moss", 0.10)], bits=(MUSHROOMS + MOSSY_SPOTS, 0.04),
                     about="dark root earth, roots through the walls, caps growing in the damp"),
    "burrow":   dict(floor=[103], walls=[("debris", 0.20)], bits=(STONES + DG.BONES[:2], 0.04),
                     about="packed, dug earth, spoil heaped against the walls"),
    "den":      dict(floor=[11942], walls=[("debris", 0.12)], bits=(DG.BONES + [3111, 3105] + STRAW, 0.06),
                     about="trampled den earth strewn with bones, fur and bedding"),
    "crystal":  dict(floor=ROCK_SOIL, walls=[("debris", 0.10)], bits=(SMALL_CRYSTALS + STONES, 0.05),
                     solid=(DG.CRYSTALS, 90), about="grey crystal-flecked rock"),
    "grey_rock": dict(floor=[7356], walls=[("debris", 0.15)], bits=(STONES, 0.05), accent={103: ROCK_SOIL},
                      about="bare grey rock, rougher rock soil where the old floor had earth patches"),
    "dry_sand": dict(floor=GRAY_SAND, walls=[("debris", 0.12)], bits=(STONES + DG.BONES[:2], 0.03), accent={103: [11942]},
                     about="dry grey dust of an old well bed"),
    "hive":     dict(floor=[12851], walls=[("slime", 0.15)], bits=(DG.BONES[:2], 0.02), accent={103: [12851]},
                     about="the hive's own waxy floor"),
    "cut_stone": dict(floor=[499], walls=[], bits=(DEBRIS + STONES, 0.04), about="a mine's cut stone"),
    "flagged":  dict(floor=[543], walls=[], bits=(DEBRIS + DG.COBWEBS, 0.03), about="the old keep's flagged cellars"),
}

# (place, a named point inside it, its level, style)
PLACES = [
    ("The Sunken Grotto", "crowd_starter_east_d_1", 8, "moss"),
    ("The Root Hollow", "crowd_starter_south_d_1", 8, "roots"),
    ("The Molework", "den_burrow_hills", 8, "burrow"),
    ("The Molework, lower level", "stairs_den_burrow_hills", 9, "burrow"),
    ("The Alpha's Den", "crowd_wolf_copse_d_1", 8, "den"),
    ("Shard Grotto", "crowd_shard_fields_d_1", 8, "crystal"),
    ("The Lower Works", "crowd_old_quarry_d_4", 8, "cut_stone"),
    ("The Bastion Cellars", "crowd_fallen_bastion_d_4", 8, "flagged"),
    ("Hornpath Hollow", "stairs_den_f2_ridge", 8, "grey_rock"),
    ("The Dry Wells", "stairs_den_f2_steppe", 8, "dry_sand"),
    ("The Stampede Deeps", "stairs_den_f2_canyon", 8, "burrow"),
    ("The Blighthive", "stairs_den_f2_gully", 8, "hive"),
]

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = DG.D8


def _dressing():
    sets = json.loads((ROOT / "tools" / "cave_dressing.json").read_text(encoding="utf-8"))
    return {k: {int(w): v for w, v in t.items()} for k, t in sets.items() if k != "_about"}


def area(m, point, z, block=None):
    """The walkable floor of the cave a named point stands in (the nearest floor tile within 6 steps, at level z)."""
    import wilds
    block = wilds.blockers() if block is None else block
    px, py, _pz = m.points[point]

    def floor(p):
        g = m.ground.get(p)
        return g is not None and g not in block and g != DG.CAVE_ROCK
    start = min(((px + a, py + b, z) for a in range(-6, 7) for b in range(-6, 7) if floor((px + a, py + b, z))),
                key=lambda p: (abs(p[0] - px) + abs(p[1] - py), p), default=None)
    if start is None:
        raise ValueError(f"cave_grounds: no floor near {point} on level {z}")
    seen, todo = {start}, [start]
    while todo:
        x, y, _ = todo.pop()
        for a, b in D4:
            q = (x + a, y + b, z)
            if q not in seen and floor(q):
                seen.add(q)
                todo.append(q)
    return seen


def apply(m):
    """Repaint and dress every place in PLACES. Returns {place: tiles repainted}."""
    import wilds
    block = wilds.blockers()
    dress = _dressing()
    keep = {}
    done = {}
    for name, point, z, style in PLACES:
        if point not in m.points:
            continue                                   # a floor not built in this run
        st = STYLES[style]
        rng = random.Random(sum(map(ord, name)) * 7907 + z)
        cells = area(m, point, z, block)
        if z not in keep:
            keep[z] = DG.keep_clear(m, z)
        avoid = keep[z]
        n = 0
        for p in sorted(cells):
            if m.ground[p] in OLD_FLOOR:
                m.ground[p] = rng.choice(st["floor"])
                n += 1
            elif m.ground[p] in st.get("accent", {}):
                m.ground[p] = rng.choice(st["accent"][m.ground[p]])
                n += 1
        # the walls: overlay pieces on dirt-wall tiles that carry the wall piece alone (no torch, no lamp)
        ring = sorted({(x + a, y + b, z) for x, y, _ in cells for a, b in D8} - cells)
        for p in ring:
            its = m.items.get(p, [])
            if len(its) != 1:
                continue
            wall = its[0][0]
            for kind, share in st["walls"]:
                pick = dress.get(kind, {}).get(wall)
                if pick and rng.random() < share:
                    m.put(p[0], p[1], z, rng.choice(pick))
                    break
        # the floor: walk-over bits on free tiles, solid things only in open space, never by a spawn, stair or sign
        bits, share = st["bits"]
        for p in sorted(cells):
            if (p[0], p[1]) in avoid or m.items.get(p) or m.ground[p] not in set(st["floor"]).union(*st.get("accent", {}).values()):
                continue
            if rng.random() < share:
                m.put(p[0], p[1], z, rng.choice(bits))
        if st.get("solid"):
            things, every = st["solid"]
            free = [p for p in sorted(cells) if (p[0], p[1]) not in avoid and DG.open_space(m, p[0], p[1], z)]
            for p in rng.sample(free, min(len(free), len(cells) // every)):
                if DG.open_space(m, p[0], p[1], z):
                    m.put(p[0], p[1], z, rng.choice(things))
        done[name] = n
    m.cave_styles = done
    return done
