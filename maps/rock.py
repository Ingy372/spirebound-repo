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

# per ground: (top ground, second ground for ledges (MW2: never the dark grass 106, which has no edge and steps in squares); the tops are green so they never read as the grey trails below, things on top: list of (ids, share of tiles, clumped))
TOPS = {
    "old_quarry": (GRASS, DIRT, [(S.STONES + [1822], 0.07, False), (CUT_STONE, 0.03, True), (S.BUSHES, 0.02, True),
                                      ([CART] + CRATES, 0.006, False)]),
    "shard_fields": (GRASS, [4584], [(S.STONES, 0.06, False), (DG.CRYSTALS + [7810, 7811], 0.04, True),
                                        (S.FERNS, 0.02, True)]),
    "burrow_hills": (GRASS, DIRT, [(S.BUSHES + S.FERNS, 0.07, True), (S.STONES, 0.04, False), (S.TREES_FIR, 0.025, True),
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
        m.__dict__.setdefault("rock_raised", set()).update((x, y, z - 1) for x, y in cells)
        cs = set(cells)
        for x, y in cells:
            # the top: one ground, with ledges of the second ground in clumps (no flat stretch of one ground)
            m.ground[(x, y, z - 1)] = rng.choice(ledge if S.noise(x * 1.3, y * 1.3, seed) > 0.62 else top)
        # MW2 (2026-12-21): where this top meets a hill players climb, a crest of bare rock rises one tile back from the
        # rim (two where the noise says), so the climbable top is walled by cliff faces, not a row of loose boulders on one
        # lawn. The rim tile between keeps its ground: Map.edge_grounds lays the crest's rock edge on it, and that edge
        # blocks, so nobody steps up; a rim tile with no crest beside it keeps its boulder.
        near = {(x, y) for x, y in cells if any((x + a, y + b) in climbable for a, b in D8)}
        crest = {(x, y) for x, y in cells if (x, y) not in near and any((x + a, y + b) in near for a, b in D8)}
        crest |= {(x, y) for x, y in cells if (x, y) not in near and (x, y) not in crest
                  and S.noise(x * 0.7, y * 0.7, seed + 5) > 0.45 and any((x + a, y + b) in crest for a, b in D8)}
        for x, y in crest:
            m.ground[(x, y, z - 1)] = MOUNTAIN
            m.clear_items(x, y, z - 1)
        rim_rock = {(x, y) for x, y in near if not any((x + a, y + b) in crest for a, b in D8)}
        m.__dict__.setdefault("rock_rims", set()).update((x, y, z - 1) for x, y in near)   # checked after finish
        for x, y in near:
            m.clear_items(x, y, z - 1)
            if (x, y) in rim_rock:
                m.put(x, y, z - 1, rng.choice(BLOCK_ROCKS))           # never a step from a climbable hill onto this
        for x, y in cells:
            if (x, y) in crest or (x, y) in near:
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


# MW2 (2026-12-21): the hill tops players climb (maps/designed.py, level 6 of a ground) were one lawn. Each now has the
# ground and the things of its place: (base ground, patch grounds, loose things on any tile, solid things at the foot of
# the rock only). Loose things never block; solid ones stand only against the rock, never two side by side, never near a
# spawn, point or stair, so the lanes keep their width (the walk test proves it).
HILL_LOOKS = {
    "old_quarry": ([4584], [4394, 4395], [(S.STONES, 0.05), (DG.DEBRIS, 0.03), ([2519, 117, 118], 0.004)],
                   CUT_STONE + [1822, CART]),
    "shard_fields": (GRASS, [4584], [(S.STONES, 0.04), ([3737] + S.FLOWERS[:3], 0.03), (DG.DEBRIS, 0.01)],
                     DG.CRYSTALS + [7810, 7811]),
    "burrow_hills": (GRASS, [103], [(S.FLOWERS, 0.035), ([3737], 0.02), (S.STONES, 0.02), ([3116, 3115], 0.006)],
                     S.BUSHES),
}
DEFAULT_HILL = (GRASS, [103], [(S.FLOWERS, 0.03), (S.STONES, 0.02)], S.BUSHES)


def dress_tops(m, z=6, box=(1000, 1000, 1400, 1400)):
    """Give every climbable hill top on Floor 1 its own ground and things (see HILL_LOOKS). Returns tiles dressed."""
    import wilds
    rng = random.Random(9151)
    B = wilds.blockers()
    raised = getattr(m, "rock_raised", set())
    x1, y1, x2, y2 = box
    tops = {(x, y) for (x, y, zz) in m.hilltops if zz == z and (x, y, zz) not in raised and x1 <= x < x2 and y1 <= y < y2}
    avoid = DG.keep_clear(m, z)
    avoid |= {(x + a, y + b) for x, y in avoid for a, b in D8}                      # a wider berth for the solid things
    stairs = {(x, y) for (x, y, zz), its in m.items.items() if zz == z and its} | \
             {(x, y) for (x, y, zz) in getattr(m, "ramp_tiles", {}) if zz in (z, z + 1)}
    stairs |= {(x + a, y + b) for x, y in stairs for a, b in D8}
    # nothing at all within 4 of a named point: the quest stones and levers (scripts/spirebound/quest_objects.lua) look
    # there for an empty 3x3 when the server starts
    bare = {(x + a, y + b) for (x, y, pz) in m.points.values() if pz == z for a in range(-4, 5) for b in range(-4, 5)}
    done = 0
    solid_at = set()
    for t in sorted(tops):
        x, y = t
        if m.ground.get((x, y, z)) not in GRASS or m.items.get((x, y, z)) or (x, y) in bare:
            continue                                          # ramps, stairs, anything already placed, and the ground
                                                              # round a point (a patch's edge pieces would fill it) keep theirs
        owner = _owner(m, x, y)
        if owner is None:
            continue                                          # hills outside the hunting grounds are the country's
        base, patch, loose, solid = HILL_LOOKS.get(owner, DEFAULT_HILL)
        seed = sum(map(ord, owner or "x")) + 3
        m.ground[(x, y, z)] = rng.choice(patch if S.noise(x * 1.2, y * 1.2, seed) > 0.66 else base)   # one ground a patch
        done += 1
        against = any((x + a, y + b) not in tops for a, b in D8)          # at the foot of the rock
        if against and (x, y) not in avoid and t not in stairs and rng.random() < 0.10 \
                and not any((x + a, y + b) in solid_at for a, b in D8):
            m.put(x, y, z, rng.choice(solid))
            solid_at.add(t)
            continue
        for ids, share in loose:
            if (x, y) not in avoid and rng.random() < share:
                ids = [i for i in ids if i not in B]
                if ids:
                    m.put(x, y, z, rng.choice(ids))
                break
    return done
