"""Rock that looks like mountain (roadmap MW2, map review F4): the solid rock of the rock grounds was one flat grey floor
hundreds of tiles wide. Here every stretch of solid rock (mountain ground) at ground level becomes what the hand-made
maps draw: a mountain top one level up, its rim edged by Map.edge_grounds, cliff faces round its foot, and on top the
things a player sees from below: scrub, loose stones, ledges of a second ground, and what belongs to the place (old
quarry gear, crystal seams, burrows, a fallen fort's masonry).

Nobody walks up here (there is no way up), so nothing on top can block a path. Where a mountain top would touch a hill
top players can climb (maps/designed.py), the joining tiles carry a blocking rock, and the walk test proves it.
Runs after the grounds are built; its own random numbers, so nothing else is re-rolled.
"""
import random

import dungeon as DG
import scenery as S

MOUNTAIN = 1128
ROCKSOIL, GRAVEL, DIRT, GRASS = [4394, 4395], [4584], [103], [4526, 4515, 4517, 4518, 4519, 4520]
BLOCK_ROCKS = [1772, 1843, 1851, 1853]
CART, CRATES = 5543, [2519, 117, 118]
CUT_STONE = [1822, 2264, 2290]

# per ground: (top ground, second ground for ledges; the tops are green so they never read as the grey trails below, things on top: list of (ids, share of tiles, clumped))
TOPS = {
    "old_quarry": (GRASS, DIRT, [(S.STONES + [1822], 0.07, False), (CUT_STONE, 0.03, True), (S.BUSHES, 0.02, True),
                                      ([CART] + CRATES, 0.006, False)]),
    "shard_fields": (GRASS, [106], [(S.STONES, 0.06, False), (DG.CRYSTALS + [7810, 7811], 0.04, True),
                                        (S.FERNS, 0.02, True)]),
    "burrow_hills": (GRASS, [106], [(S.BUSHES + S.FERNS, 0.07, True), (S.STONES, 0.04, False), (S.TREES_FIR, 0.025, True),
                                   ([3116, 3115], 0.01, False)]),
    "fallen_bastion": (GRASS, DIRT, [(S.STONES, 0.05, False), (CUT_STONE + [1822], 0.035, True),
                                         (S.BUSHES + S.FERNS, 0.05, True), (S.TREES_DEAD, 0.01, True)]),
}
DEFAULT_TOP = (GRASS, DIRT, [(S.STONES, 0.06, False), (S.BUSHES + S.FERNS, 0.05, True)])
D8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]


def _owner(m, x, y):
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) == 1 and (x, y) in L["rect"]:
            return L["id"]
    return None


def raise_rock(m, box=(1000, 1000, 1400, 1400), z=7, min_size=40):
    """Turn every stretch of flat solid rock on level z inside box into a mountain top on z - 1. Returns tiles raised."""
    rng = random.Random(9137)
    x1, y1, x2, y2 = box
    flat = {(x, y) for (x, y, zz), g in m.ground.items() if zz == z and g == MOUNTAIN and x1 <= x < x2 and y1 <= y < y2
            and (x, y, z - 1) not in m.ground}
    # leave tiny bits alone (a rock or two by a path reads fine flat)
    seen, keep = set(), set()
    for t in flat:
        if t in seen:
            continue
        comp, todo = [t], [t]
        seen.add(t)
        while todo:
            x, y = todo.pop()
            for a, b in D8:
                q = (x + a, y + b)
                if q in flat and q not in seen:
                    seen.add(q); todo.append(q); comp.append(q)
        if len(comp) >= min_size:
            keep |= set(comp)
    climbable = {(x, y) for (x, y, zz) in m.ground if zz == z - 1 and (x, y) not in keep}
    raised = 0
    by_owner = {}
    for x, y in keep:
        by_owner.setdefault(_owner(m, x, y), []).append((x, y))
    for owner, cells in by_owner.items():
        top, ledge, things = TOPS.get(owner, DEFAULT_TOP)
        seed = sum(map(ord, owner or "x"))
        m.hill(sorted(cells), z - 1, ground="rocksoil")
        cs = set(cells)
        for x, y in cells:
            # the top: one ground, with ledges of the second ground in clumps (no flat stretch of one ground)
            m.ground[(x, y, z - 1)] = rng.choice(ledge if S.noise(x * 1.3, y * 1.3, seed) > 0.62 else top)
        for x, y in cells:
            if any((x + a, y + b) in climbable for a, b in D8):
                m.put(x, y, z - 1, rng.choice(BLOCK_ROCKS))           # never a step from a climbable hill onto this
                continue
            if m.items.get((x, y, z - 1)):
                continue
            for ids, share, clumped in things:
                if clumped and S.noise(x, y, seed + len(ids)) < 0.55:
                    continue
                if rng.random() < share * (2.6 if clumped else 1.5):
                    m.put(x, y, z - 1, rng.choice(ids))
                    break
        raised += len(cells)
    return raised
