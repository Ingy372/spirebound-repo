"""The open country (roadmap MW6, map review F9 and F10): things to find between the places people go, lake shores
with reeds and a jetty, and something at the end of every road.

finds(m, box): the open country is searched for lawn with nothing on it (the finished-place checker's measure: a
stretch of one ground wider than a screen); each such stretch gets one find from a list, each with a small use: a
shepherd's hut, standing stones, a wrecked cart, a hunter's blind, a wayside shrine, a farm plot, a woodcutters' camp,
a cairn. Each carries a sign with a line worth reading (a rumour, a warning, a direction), and the ones with a fire are
rest spots. shores(m, box): reeds along lake shores and a plank jetty out into each lake big enough to fish.
road_ends(m, box): a road or trail that stops in the grass gets a waystone and a camp fire where it stops.

Function first: nothing on a road, within two tiles of a road, building, door, monster spawn, named point or another
find; never inside a hunting ground, the town or a village. Its own random numbers.
"""
import random

import dungeon as DG
import scenery as S
import spire_foot as SF

FENCE_H, FENCE_V, WHEAT, CART, CAMPFIRE, BENCH = 17233, 17232, 3605, 5543, 1996, 2370
REEDS = [3688, 3690, 3685]
WATER = {4597, 4609, 4610} | set(range(4597, 4626))

RUMOURS = {
    "hut": "A shepherd's hut. Scratched on the door: 'Lost three ewes to the wolves past the copse. Count yours.'",
    "stones": "Old standing stones. Somebody has left fresh flowers in the middle, and nobody in Hearthgate admits to it.",
    "cart": "A cart on its side, its load long gone. The wheel ruts lead off towards the bandits' road.",
    "blind": "A hunter's blind. From here you can watch the game come down to drink without being seen.",
    "shrine": "A wayside shrine. Travellers leave a coin for a safe road; the bowl is empty.",
    "farm": "A farm plot, fenced against the boars. The farmer is in town most days, selling what the boars leave.",
    "woodcut": "A woodcutters' camp: stumps, a bench, a fire someone keeps fed. The axes are out in the trees.",
    "cairn": "A cairn of stones over somebody's grave. No name, only a climber's mark cut into the top stone.",
}
KINDS = list(RUMOURS)


def _busy(m, z):
    """Tiles a find may not use: roads (and two tiles round), buildings and their surroundings, points, spawns."""
    from mapgen import WALL_IDS
    out = set()
    for (x, y, zz) in m.road_tiles:
        if zz == z:
            out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    for (x, y, zz), lst in m.items.items():
        if zz == z and any(i in WALL_IDS or i not in S.SCENERY for i, _a in lst):
            out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    out |= DG.keep_clear(m, z, spawn_r=4)
    return out


def _excluded(m, box):
    """Rectangles that are places of their own: hunting grounds, the town, villages, zones other than the open land."""
    rects = []
    for L in getattr(m, "wilds", []):
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        rects.append((min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3))
    for tier, x1, y1, x2, y2, z in m.zones:
        if tier in ("town", "bossroom", "deadzone", "contested") and (z in (None, 7)):
            rects.append((x1, y1, x2, y2))
    return rects


def _free_area(m, x, y, w, h, z, busy, rects):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            p = (xx, yy, z)
            if (xx, yy) in busy or p not in m.ground or m.ground[p] not in S.GRASS_IDS:
                return False
            if any(a <= xx <= c and b <= yy <= d for a, b, c, d in rects):
                return False
            if any(i not in S.SCENERY for i, _a in m.items.get(p, [])):
                return False
    return True


def _clear(m, x, y, w, h, z):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            m.items.pop((xx, yy, z), None)


def _find(m, kind, x, y, z, rng):
    """Build one find in the 9 x 7 box at x, y. Returns the sign spot."""
    if kind == "hut":                                      # every hut its own size, facing, walls and life inside
        w, h = rng.randint(5, 7), rng.randint(4, 6)
        side = rng.choice("sewn")
        style = rng.choice(["timber", "timber", "sand", "brick"])
        _clear(m, x - 1, y - 1, w + 3, h + 3, z)
        m.building(x + 1, y + 1, w, h, z, floor="wood", door_side=side, pz=False, style=style)
        inside = [(xx, yy) for xx in range(x + 2, x + w) for yy in range(y + 2, y + h)]
        rng.shuffle(inside)
        for (xx, yy), i in zip(inside, rng.sample([SF.BED, SF.TABLE, SF.BARREL, SF.CHEST, SF.CHAIR_S, 2535, SF.CRATES[0]], 3)):
            SF._place(m, xx, yy, z, i)
        return {"s": (x + 1 + w // 2 + 2, y + h + 2), "n": (x + 1 + w // 2 + 2, y - 1), "e": (x + w + 2, y + 1 + h // 2 + 1),
                "w": (x - 1, y + 1 + h // 2 + 1)}[side]
    if kind == "stones":
        S.standing_stones(m, x + 4, y + 3, z, n=6, radius=3)
        return (x + 8, y + 3)
    if kind == "cart":
        S.patch(m, x + 4, y + 3, 3, 2, z, "dirt", wobble=0.6)
        _clear(m, x + 1, y + 1, 7, 5, z)
        m.put(x + 4, y + 3, z, CART)
        for dx, dy, i in ((1, 1, rng.choice(SF.CRATES)), (6, 4, SF.BARREL), (2, 4, rng.choice(SF.CRATES)), (7, 2, 3114)):
            SF._place(m, x + dx, y + dy, z, i)
        return (x + 8, y + 5)
    if kind == "blind":
        for dx in range(1, 7):
            for dy in (1, 5):
                if dx not in (3, 4) or dy == 1:
                    SF._place(m, x + dx, y + dy, z, rng.choice(S.BUSHES))
        for dy in range(2, 5):
            SF._place(m, x + 1, y + dy, z, rng.choice(S.BUSHES)); SF._place(m, x + 6, y + dy, z, rng.choice(S.BUSHES))
        SF._place(m, x + 3, y + 3, z, BENCH)
        return (x + 8, y + 6)
    if kind == "shrine":                                   # an altar, a golden figure or an old stone, each kept by someone
        S.patch(m, x + 4, y + 3, rng.randint(2, 3), rng.randint(1, 2), z, rng.choice(["dirt", "gravel"]), wobble=0.5)
        _clear(m, x + 1, y + 1, 7, 5, z)
        centre = rng.choice([SF.ALTAR, SF.GOLD_STATUE, 3520, SF.PILLAR_WHITE])
        m.put(x + 4, y + 2, z, centre)
        for dx, dy in rng.sample([(2, 2), (6, 2), (2, 4), (6, 4), (3, 5), (5, 5), (4, 4), (3, 3)], rng.randint(2, 5)):
            SF._place(m, x + dx, y + dy, z, rng.choice(S.FLOWERS + [SF.BASIN] if centre != SF.ALTAR else S.FLOWERS))
        return (x + rng.choice((2, 6)), y + 5)
    if kind == "farm":                                     # plots of different sizes and crops, fenced or hedged
        fw, fh = rng.randint(7, 10), rng.randint(5, 7)
        S.patch(m, x + fw // 2, y + fh // 2, fw // 2, fh // 2, z, "dirt", wobble=0.1)
        _clear(m, x, y, fw, fh, z)
        hedge = rng.random() < 0.35
        gate = (x + rng.randint(1, fw - 2), y + fh - 1)
        for xx in range(x, x + fw):
            for yy in (y, y + fh - 1):
                if (xx, yy) != gate:
                    m.put(xx, yy, z, rng.choice(S.BUSHES) if hedge else FENCE_H)
        for yy in range(y + 1, y + fh - 1):
            for xx in (x, x + fw - 1):
                m.put(xx, yy, z, rng.choice(S.BUSHES) if hedge else FENCE_V)
        crop = rng.choice([[WHEAT], [WHEAT, WHEAT, 3681], S.FLOWERS[:4], [WHEAT] + S.FLOWERS[4:]])
        rows = rng.choice((1, 2))
        for yy in range(y + 1, y + fh - 1):
            for xx in range(x + 1, x + fw - 1):
                if (yy - y) % rows == 0 and rng.random() < 0.8:
                    m.put(xx, yy, z, rng.choice(crop))
        return (gate[0] + 1, gate[1] + 1)
    if kind == "woodcut":
        S.patch(m, x + 4, y + 3, 3, 2, z, "dirt", wobble=0.6)
        _clear(m, x + 1, y + 1, 7, 5, z)
        m.put(x + 4, y + 3, z, 1998)      # the woodcutters' fire, burning (MW6 walk: the kettle 2003 read as a blue ball)
        for dx, dy in ((1, 1), (7, 2), (2, 5), (6, 5)):
            SF._place(m, x + dx, y + dy, z, rng.choice([7957, 7960, 3605]))      # tree stumps and a sheaf
        SF._place(m, x + 2, y + 3, z, BENCH)
        return (x + 6, y + 3)
    # cairn
    S.patch(m, x + 4, y + 3, 2, 2, z, "dirt", wobble=0.5)
    _clear(m, x + 2, y + 1, 5, 5, z)
    m.put(x + 4, y + 3, z, 1822)                           # the cairn: a pile of stones (MW6 walk: the 2x2 big stone was
                                                           # dropped on the uneven patch, leaving bare dirt)
    for dx, dy in ((2, 2), (6, 2), (3, 5), (6, 4)):
        SF._place(m, x + dx, y + dy, z, rng.choice(S.STONES))
    return (x + 7, y + 5)


def finds(m, box, z=7, spacing=30):
    """One find in each open stretch of lawn (scanned on a grid), far enough from each other."""
    rng = random.Random(5150)
    busy = _busy(m, z)
    rects = _excluded(m, box)
    x1, y1, x2, y2 = box
    placed = []
    order = [(x, y) for y in range(y1 + 4, y2 - 12, 6) for x in range(x1 + 4, x2 - 12, 6)]
    rng.shuffle(order)
    k = 0
    for x, y in order:
        if any(abs(x - a) < spacing and abs(y - b) < spacing for a, b, _k in placed):
            continue
        if not _free_area(m, x - 3, y - 3, 15, 13, z, busy, rects):
            continue
        kind = KINDS[k % len(KINDS)]
        k += 1
        sx, sy = _find(m, kind, x, y, z, rng)
        if (sx, sy, z) in m.ground and not m.items.get((sx, sy, z)):
            m.sign(sx, sy, z, RUMOURS[kind])
        placed.append((x, y, kind))
        busy |= {(x + a, y + b) for a in range(-4, 14) for b in range(-4, 12)}
    return placed


def shores(m, box, z=7):
    """Reeds on some of the land tiles beside lake water, and a plank jetty into every lake of 40 tiles or more."""
    rng = random.Random(5151)
    x1, y1, x2, y2 = box
    rects = _excluded(m, box)
    water = {(x, y) for (x, y, zz), g in m.ground.items() if zz == z and g in WATER and x1 <= x < x2 and y1 <= y < y2}
    seen, lakes = set(), []
    for t in water:
        if t in seen:
            continue
        comp, todo = [t], [t]
        seen.add(t)
        while todo:
            x, y = todo.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if q in water and q not in seen:
                    seen.add(q); todo.append(q); comp.append(q)
        lakes.append(comp)
    reeds = jetties = 0
    busy = _busy(m, z)
    for lake in lakes:
        xs = [p[0] for p in lake]; ys = [p[1] for p in lake]
        if len(lake) < 40 or len(lake) > 2500 or max(xs) - min(xs) > 80:
            continue                                  # puddles and the river
        cx, cy = sum(xs) // len(xs), sum(ys) // len(ys)
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in rects):
            continue
        ls = set(lake)
        shore = sorted({(x + a, y + b) for x, y in lake for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - ls)
        for x, y in shore:
            p = (x, y, z)
            if p in m.ground and m.ground[p] in S.GRASS_IDS and not m.items.get(p) and (x, y) not in busy and \
                    rng.random() < 0.3:
                m.put(x, y, z, rng.choice(REEDS))
                reeds += 1
        # the jetty: from the shore tile nearest a road (or the south shore), three planks out over the water
        best = None
        for x, y in shore:
            if (x, y, z) not in m.ground or m.ground[(x, y, z)] not in S.GRASS_IDS:
                continue
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if all((x + a * k, y + b * k) in ls for k in range(1, 5)):
                    score = y if b == -1 else y - 100
                    if best is None or score > best[0]:
                        best = (score, x, y, a, b)
        if best:
            _s, x, y, a, b = best
            m.items.pop((x, y, z), None)
            m.ground[(x, y, z)] = 103
            for k in range(1, 4):
                m.ground[(x + a * k, y + b * k, z)] = 408
                m.items.pop((x + a * k, y + b * k, z), None)
            side = (x + b, y + a)
            if (side[0], side[1], z) in m.ground and not m.items.get((side[0], side[1], z)) and \
                    m.ground[(side[0], side[1], z)] not in WATER:
                m.sign(side[0], side[1], z, "A fishing jetty. The fish here bite at dusk; bring a rod from Hearthgate.")
            jetties += 1
    return dict(reeds=reeds, jetties=jetties)


def road_ends(m, box, z=7):
    """Where a road stops in the grass, a waystone and a fire: a rest spot instead of nothing."""
    x1, y1, x2, y2 = box
    roads = {(x, y) for (x, y, zz) in m.road_tiles if zz == z and x1 <= x < x2 and y1 <= y < y2}
    rects = _excluded(m, box)
    from mapgen import WALL_IDS
    done = 0
    for x, y in sorted(roads):
        n = sum((x + a, y + b) in roads for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if n != 1:
            continue
        if any(a <= x <= c and b <= y <= d for a, b, c, d in rects):
            continue
        near = [(x + a, y + b) for a in range(-6, 7) for b in range(-6, 7)]
        if any(any(i in WALL_IDS or i in (1949, 2012, CAMPFIRE) for i, _a in m.items.get((p[0], p[1], z), [])) for p in near):
            continue                                  # it ends at a building, a portal or a sign already
        if any((p[0], p[1], z) in m.road_tiles and abs(p[0] - x) + abs(p[1] - y) > 3 and
               sum((p[0] + a, p[1] + b) in roads for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1 for p in near):
            continue                                  # a wide road's end: handle one tile of it only
        spots = [(x + a, y + b) for a in (-2, -1, 1, 2) for b in (-2, -1, 1, 2)
                 if (x + a, y + b) not in roads and (x + a, y + b, z) in m.ground and not m.items.get((x + a, y + b, z))
                 and m.ground[(x + a, y + b, z)] in S.GRASS_IDS]
        if len(spots) < 2:
            continue
        m.put(spots[0][0], spots[0][1], z, CAMPFIRE)
        m.sign(spots[-1][0], spots[-1][1], z, "A waystone where the track gives out. Someone has camped here often.")
        done += 1
    return done


def build(m, box=(1000, 1000, 1400, 1400)):
    return dict(finds=len(finds(m, box)), ends=road_ends(m, box), **shores(m, box))


def finish(m, box=(1000, 1000, 1400, 1400)):
    """Run last, after every other builder: the meadows fill only what is still bare."""
    return meadows(m, box)


def meadows(m, box=(1000, 1000, 1400, 1400), z=7):
    """Every stretch of lawn the finished-place checker still finds bare becomes a meadow: clumps of wild flowers,
    loose stones and low ferns (all walkable, so nothing is blocked, not even in the town or the tutorial yard), with a
    shrub or young tree here and there where it stands well clear of every path, wall, door, point and spawn."""
    import finished_check as FC
    rng = random.Random(5152)
    busy = _busy(m, z)
    walkable = S.FLOWERS + S.STONES + [3737]
    n = 0
    for f in FC.bare_stretches(m, box, levels=[z]):
        x1, y1, x2, y2 = f["box"]
        seed = x1 * 7 + y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                p = (x, y, z)
                if p not in m.ground or m.items.get(p) or m.ground[p] not in S.GRASS_IDS or p in m.road_tiles:
                    continue
                v = S.noise(x * 1.6, y * 1.6, seed)
                if v > 0.58 and rng.random() < 0.35:
                    m.put(x, y, z, rng.choice(walkable))
                    n += 1
                elif v > 0.7 and (x, y) not in busy and rng.random() < 0.06:
                    m.put(x, y, z, rng.choice(S.BUSHES + S.TREES_BROAD[:2]))
                    n += 1
                elif rng.random() < 0.03:
                    m.put(x, y, z, rng.choice(walkable))
                    n += 1
    return n
