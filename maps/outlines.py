"""Wandering outlines for the hunting grounds (roadmap MW4, map review F6): every ground was a rectangle with a straight
border. Here each ground's border grows outward in bulges and tongues of the stuff it is made of (firs round Wolf
Copse and Smugglers' Ridge, rock round the stone grounds, thorn round Thornsnap Hollow, reed and dead trees round
Reedmarsh, hedge and broadleaf elsewhere), so from outside no ground reads as a box.

Only ever ADDS solid border outside the ground's rectangle: nothing inside changes (spawns, trails, gates, seals and
the danger limits stay exactly as tuned), and nothing is added on a road, a building or its surroundings, another
ground, the town, a named point or in front of a gate. Its own random numbers.
"""
import math
import random

import scenery as S
import wilds as W

STUFF = {   # border material: (things on the edge of a bulge, things inside it, ground under them)
    "firs": (W.FIRS + [3751], W.FIRS, None),
    "boulders": (W.ROCKS + [1772, 1772], W.ROCKS, None),
    "thorns": (S.THORNS + [3698], S.THORNS + [3623, 3624], None),
    "water": ([3623, 3624, 958] + W.REEDS, [3623, 3624], "deepswamp"),
    "hedge": ([3681, 3699, 3700], W.TREES_ALL_BROAD, None),
}


def _blocked(m, x, y, z, busy):
    p = (x, y, z)
    if (x, y) in busy or p not in m.ground or p in m.road_tiles or p in m.house:
        return True
    if m.ground[p] not in S.GRASS_IDS:
        return True
    return any(i not in S.SCENERY for i, _a in m.items.get(p, []))


def build(m, z=7, depth=4):
    rng = random.Random(4404)
    grounds = [L for L in getattr(m, "wilds", []) if L["c"].get("floor", 1) == 1]
    boxes = []
    for L in grounds:
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        boxes.append((L, min(xs), min(ys), max(xs), max(ys)))
    # never next to another ground, a road, a building, a named point, or in front of a gate
    busy = set()
    for (x, y, zz) in m.road_tiles:
        if zz == z:
            busy |= {(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3)}
    for (x, y, zz) in m.points.values():
        if zz == z:
            busy |= {(x + i, y + j) for i in range(-3, 4) for j in range(-3, 4)}
    from mapgen import WALL_IDS
    for (x, y, zz), lst in m.items.items():
        if zz == z and any(i in WALL_IDS for i, _a in lst):
            busy |= {(x + i, y + j) for i in range(-3, 4) for j in range(-3, 4)}
    for L, a, b, c, d in boxes:
        for gx, gy in L["gate"]:                       # the way to the gate stays wide open
            busy |= {(gx + i, gy + j) for i in range(-6, 7) for j in range(-6, 7)}
    added = 0
    for L, a, b, c, d in boxes:
        edge, inside, ground = STUFF.get(L["c"].get("wall"), (W.TREES_ALL_BROAD + [3681], W.TREES_ALL_BROAD, None))
        seed = sum(map(ord, L["id"]))
        # how far the border grows at each step round the outline: smooth waves of 0..depth tiles
        def reach(t):
            v = (math.sin(t * 0.21 + seed) + math.sin(t * 0.07 + seed * 0.3) * 1.3 + math.sin(t * 0.43 + seed * 1.7) * 0.5)
            return max(0, int(round((v + 2.8) / 5.6 * depth)))
        sides = [((x, b - 1), (0, -1)) for x in range(a, c + 1)] + [((c + 1, y), (1, 0)) for y in range(b, d + 1)] + \
                [((x, d + 1), (0, 1)) for x in range(c, a - 1, -1)] + [((a - 1, y), (-1, 0)) for y in range(d, b - 1, -1)]
        mass = set()
        for t, ((x, y), (dx, dy)) in enumerate(sides):
            for k in range(reach(t)):
                mass.add((x + dx * k, y + dy * k))
        # round the corners off: a quarter disc of border in each outer corner
        for cx, cy, sx, sy in ((a - 1, b - 1, -1, -1), (c + 1, b - 1, 1, -1), (c + 1, d + 1, 1, 1), (a - 1, d + 1, -1, 1)):
            r = reach(seed % 50) // 2 + 1
            mass |= {(cx + sx * i, cy + sy * j) for i in range(r) for j in range(r) if i * i + j * j <= r * r}
        others = [(a2, b2, c2, d2) for L2, a2, b2, c2, d2 in boxes if L2 is not L]
        mass = {t for t in mass if not _blocked(m, t[0], t[1], z, busy)
                and not any(a2 - 3 <= t[0] <= c2 + 3 and b2 - 3 <= t[1] <= d2 + 3 for a2, b2, c2, d2 in others)}
        for x, y in mass:
            m.items.pop((x, y, z), None)
            if ground:
                m.ground[(x, y, z)] = m.pick(ground)
            rim = any((x + i, y + j) not in mass and not (a <= x + i <= c and b <= y + j <= d)
                      for i in (-1, 0, 1) for j in (-1, 0, 1))
            if not ground or rng.random() < 0.35:
                m.put(x, y, z, rng.choice(edge if rim else inside))
        added += len(mass)
    return added
