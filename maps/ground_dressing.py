"""A dressing of its own for each hunting ground and hamlet above ground on Floors 1 and 2.

Jay, 2026-12-23, after the caves got floors of their own ("same for all the other map work"). The survey that morning
(side notes, above-ground-alike.md) found the grounds did not share layouts but did share a dressing: seven grass grounds
used the same seven broadleaf trees at about an eighth each, three rocky grounds the same loose stones, two the same
firs, two the same ferns. This pass gives each of them a tree mix, and walk-over bits, of its own.

It only swaps one thing for another of the same kind on the same tile: a ground for one that walks at the same speed, a tree or bush that blocks for another single-tile
thing that blocks, a walk-over bit for another walk-over bit. Nothing is added or taken away, so no spawn, path, road,
house or gate changes, and the walk test sees the same map. Its own random numbers: nothing else on the map moves.
Run by Map.finish (tools/mapgen.py). tools/ground_alike_check.py (run by the map build) fails when two grounds of a floor
are dressed too much alike again.
"""
import random

import scenery as S

BROAD = [3615, 3616, 3617, 3618, 3619, 3620, 3621, 3622, 3625]      # the shared broadleaf mix (wilds.TREES_ALL_BROAD)
FIRS = [3614, 3682, 7024]
FERNS = [3751, 3754]
BUSHES = [3681, 3699, 3700, 3698]
THORNS = list(S.THORNS)
BLOCKING = set(BROAD + FIRS + FERNS + BUSHES + THORNS + S.TREES_DEAD[:2])
STONES_WALK = list(S.STONES) + [1855, 1856, 1857]
WALKOVER = set(S.FLOWERS + STONES_WALK + [3737, 6475, 3114, 3115])
ROCKS = [1772, 1843, 1851, 1853, 1859, 1860, 1822]                    # single-tile stones that block (wilds.ROCKS)

DEAD = [3623, 3624, 3631, 3632, 3633, 3634]
BRANCHES = [5560, 5561]
MUSHROOMS = [3914, 3915, 3916, 3917]
MOONFLOWERS = [3654, 3655, 3892, 3893, 3894]
PLANTS = [1049, 1050, 1051, 1052]
PEBBLES = [1865, 1866, 1867]
CRYSTALS = [15466, 14952]


def w(*pairs):
    """A weighted list: w((3616, 4), (3622, 1)) -> [3616, 3616, 3616, 3616, 3622]."""
    return [i for i, n in pairs for _ in range(n)]


# clumps: like trees, but neighbours share a list (a stand of one kind, then of another).
# place: trees: what a blocking plant becomes, bits: what a walk-over bit becomes, rocks: what a blocking stone becomes,
# ground: {old ground: new grounds} (same walking speed: gravel 4584, dark rock 7062-7066 and stone slabs 20374-20379 are all 150)
STYLES = {
    # A. the broadleaf grounds, each its own wood
    "The Ratwarren": dict(trees=w((3681, 7), (3698, 3), (3623, 1), (3624, 1), (3633, 1), (3625, 3), (3636, 2), (3615, 2)),
                          bits=w((5560, 2), (5561, 2), (1855, 1), (1856, 1), (3916, 1), (3917, 1))),
    "Toad Pond": dict(trees=w((3616, 8), (3622, 3), (3681, 3), (3747, 2), (3621, 2), (957, 2)),
                      bits=w((3654, 2), (3655, 2), (3892, 1), (3893, 1), (3894, 1), (1049, 1), (1050, 1))),
    "Waspgrass Fields": dict(trees=w((3617, 4), (3618, 4), (3620, 4), (3619, 3), (3753, 3), (3750, 3), (3681, 3)),
                             bits=w((6225, 1), (6226, 1), (6227, 1), (6228, 1), (6229, 1), (6230, 1), (3656, 2), (102, 2))),
    "Boar Meadow": dict(trees=w((3621, 6), (3615, 6), (3636, 3), (3618, 2), (3681, 3)),
                        bits=w((3916, 2), (3917, 2), (5560, 1), (1865, 1), (1866, 1), (1867, 1))),
    "The Bandit Road": dict(trees=w((3622, 5), (3620, 4), (3618, 4), (3621, 3), (3631, 1), (3632, 1), (3681, 2)),
                            bits=w((5560, 1), (5561, 1), (6475, 2), (1855, 1), (1857, 1))),
    "Hornpath Ridge": dict(trees=w((957, 8), (3622, 3), (3626, 3), (3698, 3), (3681, 3)),
                           bits=w((1855, 2), (1857, 2), (1856, 1), (1854, 1), (1858, 1))),
    "East Cross": dict(trees=w((3617, 7), (3619, 7), (9225, 3), (3681, 3)), bits=w((3656, 2), (6227, 1), (6230, 1))),
    # B. the rocky grounds: one crystal, one quarried, one ruined
    "Shard Fields": dict(ground={4584: list(range(7062, 7067))}, bits=w((15466, 2), (14952, 2), (1855, 1), (1857, 1)), rocks=w((1772, 3), (1851, 2), (7812, 1))),
    "The Old Quarry": dict(ground={4584: list(range(20374, 20380))}, bits=w((1865, 2), (1866, 2), (1867, 2), (6475, 3)), rocks=w((1852, 4), (1822, 2), (1853, 1))),
    "The Fallen Bastion": dict(bits=w((6475, 3), (1049, 1), (1050, 1), (1051, 1), (1052, 1)),
                               rocks=w((1859, 2), (1860, 2), (1822, 1))),
    # C. the firs: dark and dead-fallen, pine on rock, woodcutters'
    "Wolf Copse": dict(trees=w((3614, 9), (3682, 5), (3633, 1), (3634, 1), (3624, 1), (7024, 3)),
                       bits=w((5560, 2), (5561, 2), (3914, 1), (3915, 1))),
    "Smugglers' Ridge": dict(trees=w((7024, 8), (3626, 4), (3682, 4), (3698, 4)), bits=w((1855, 2), (1857, 2), (1856, 1))),
    "Copse End": dict(trees=w((3682, 8), (3614, 4), (957, 4), (3681, 4)), bits=w((5560, 2), (5561, 2), (25362, 1), (25363, 1))),
    # D. the ferns: a flowering glade and a bramble thicket
    "Sproutling Glade": dict(trees=w((3625, 5), (3754, 5), (3617, 3), (3750, 3), (3753, 2), (3751, 2)),
                             bits=w((3656, 2), (6225, 1), (6226, 1), (3892, 1), (3893, 1))),
    "The Bramble Run": dict(trees=w((3751, 5), (3746, 4), (3748, 3), (3743, 2), (3636, 3), (3681, 3)),
                            bits=w((1049, 1), (1050, 1), (1051, 1), (3914, 1), (3915, 1))),
    # E and F, Floor 2: a dry steppe, and flats with fewer thorns
    "Dustwind Steppe": dict(clumps=[w((3625, 5), (3631, 2), (3698, 1)), w((3631, 3), (3632, 3), (3633, 2), (3698, 2)),
                                    w((3625, 4), (3636, 2), (3681, 1)), w((3634, 2), (3632, 2), (3625, 3), (3698, 1))],
                            bits=w((1855, 1), (1857, 1), (1854, 1), (1858, 1))),
    "Strider Flats": dict(clumps=[w((9817, 3), (3698, 4), (3632, 1)), w((3703, 4), (3704, 3), (3631, 1), (3698, 2)),
                                  w((3636, 1), (3681, 3), (3696, 2), (3747, 1)), w((3703, 3), (9817, 2), (3704, 3), (3696, 1))]),
}

HAMLET_BOX = {"East Cross": ((338, 270), 22), "Copse End": ((92, 285), 16)}    # maps/hamlets.py, Floor 1 offsets


def places(m):
    """{place name: set of (x, y) tiles}: each hunting ground's own tiles, each hamlet's box outside any ground."""
    out = {}
    taken = set()
    for g in getattr(m, "wilds", None) or []:
        title = g["c"]["title"]
        tiles = {(x, y) for x, y in g["rect"]}
        taken |= tiles
        if title in STYLES:
            out[title] = tiles
    ox, oy = 1000, 1000                                 # Floor 1's corner (maps/layout_floor1.py)
    for name, ((ax, ay), r) in HAMLET_BOX.items():
        cx, cy, h = ox + ax, oy + ay, r + 6
        out[name] = {(x, y) for x in range(cx - h, cx + h + 1) for y in range(cy - h, cy + h + 1)} - taken
    return out


def apply(m, z=7):
    """Swap every place's trees, bits and stones for its own. Returns {place: things swapped}."""
    done = {}
    for name, tiles in places(m).items():
        st = STYLES[name]
        rng = random.Random(sum(map(ord, name)) * 6151)
        n = 0
        roads = {(x, y) for x, y, zz in getattr(m, "road_tiles", ()) if zz == z}
        for x, y in sorted(tiles):
            old = m.ground.get((x, y, z))
            if old in st.get("ground", {}) and (x, y) not in roads:
                m.ground[(x, y, z)] = rng.choice(st["ground"][old])
                n += 1
            its = m.items.get((x, y, z))
            if not its:
                continue
            for k, (i, a) in enumerate(its):
                if i in BLOCKING and "clumps" in st:
                    c = st["clumps"]
                    new = rng.choice(c[min(len(c) - 1, max(0, int((S.noise(x * 3.1, y * 3.1, 9) - 0.2) / 0.6 * len(c))))])
                elif i in BLOCKING and "trees" in st:
                    new = rng.choice(st["trees"])
                elif i in WALKOVER and "bits" in st:
                    new = rng.choice(st["bits"])
                elif i in ROCKS and "rocks" in st:
                    new = rng.choice(st["rocks"])
                else:
                    continue
                if new != i:
                    its[k] = (new, a)
                    n += 1
        done[name] = n
    m.ground_dressing = done
    return done
