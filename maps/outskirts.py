"""The town's outskirts (roadmap MW3, map review F12): homes outside the wall get a path from their door to the nearest
road and a fenced kitchen garden behind them; street trees along the roads beside them; and the town wall's diagonal
stretches (a staircase of pieces, as a diagonal wall is drawn) are broken up by squat towers, so the eight-sided wall
(Jay, 2026-11-27) reads as a fortified wall instead of a staircase.

Function first: a path never crosses a building, a road or a door; a garden only goes where every tile is open grass
with nothing but scenery on it, two tiles clear of every wall and door; a tower only where nothing but grass and scenery
stands round it, never on a gate, road or street. Its own random numbers.
"""
import random
from collections import deque

import scenery as S

FENCE_H, FENCE_V, FENCE_C, WHEAT = 17233, 17232, 17234, 3605
DIRT = 103
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _open_grass(m, x, y, z):
    p = (x, y, z)
    if p not in m.ground or m.ground[p] not in S.GRASS_IDS or p in m.house or p in m.road_tiles:
        return False
    return all(i in S.SCENERY for i, _a in m.items.get(p, []))


def _near_wall(m, x, y, z, d=1):
    from mapgen import WALL_IDS
    return any(i in WALL_IDS for a in range(-d, d + 1) for b in range(-d, d + 1) for i, _x in m.items.get((x + a, y + b, z), []))


def house_paths(m, houses, z=7, reach=30):
    """A one-tile dirt path from each listed house's entry to the nearest road tile (breadth-first over open grass)."""
    done, laid = 0, set()
    for hid in sorted(houses, key=lambda i: m.houses[i]["entry"][0]):      # west to east: the river side first
        h = m.houses[hid]
        ex, ey, ez = h["entry"]
        if ez != z:
            continue
        start = (ex, ey)
        prev, todo, goal = {start: None}, deque([start]), None
        while todo:
            x, y = todo.popleft()
            # MW3 (2026-12-21): a path may also end on a path laid before it (or a dirt track), so the Fisher huts' back row,
            # thirty tiles from any road, joins the riverside track through its neighbours' paths
            if (x, y) != start and ((x, y, z) in m.road_tiles or ((x, y) in laid or m.ground.get((x, y, z)) == DIRT)
                                    and not m.items.get((x, y, z)) and abs(x - ex) + abs(y - ey) > 1):
                goal = (x, y)
                break
            if abs(x - ex) + abs(y - ey) > reach:
                continue
            for a, b in D4:
                q = (x + a, y + b)
                if q in prev:
                    continue
                if (q[0], q[1], z) in m.road_tiles or _open_grass(m, q[0], q[1], z) or (
                        (q in laid or m.ground.get((q[0], q[1], z)) == DIRT) and not m.items.get((q[0], q[1], z))
                        and (q[0], q[1], z) not in m.house):
                    prev[q] = (x, y)
                    todo.append(q)
        if not goal:
            continue
        t = prev[goal]
        while t and t != start:
            m.ground[(t[0], t[1], z)] = DIRT
            m.items.pop((t[0], t[1], z), None)
            laid.add(t)
            t = prev[t]
        if _open_grass(m, ex, ey, z) or m.ground.get((ex, ey, z)) in S.GRASS_IDS:
            m.ground[(ex, ey, z)] = DIRT
        done += 1
    return done


def gardens(m, houses, z=7, rng=None):
    """A fenced kitchen garden two tiles behind each listed house (the side away from its door), when it fits."""
    rng = rng or random.Random(3301)
    done = 0
    for hid in houses:
        h = m.houses[hid]
        x0, y0, w, hh, hz = h["rect"]
        if hz != z:
            continue
        dx, dy = h["entry"][0] - h["door"][0], h["entry"][1] - h["door"][1]
        depth = 4
        if dy == 1:        # door south: garden north
            g = (x0, y0 - 2 - depth, w, depth)
        elif dy == -1:
            g = (x0, y0 + hh + 1, w, depth)
        elif dx == 1:
            g = (x0 - 2 - depth, y0, depth, hh)
        else:
            g = (x0 + w + 1, y0, depth, hh)
        gx, gy, gw, gh = g
        tiles = [(x, y) for x in range(gx - 1, gx + gw + 1) for y in range(gy - 1, gy + gh + 1)]
        if any(not _open_grass(m, x, y, z) or _near_wall(m, x, y, z, 0) for x, y in tiles):
            continue
        if any(_near_wall(m, x, y, z, 1) for x in range(gx, gx + gw) for y in range(gy, gy + gh)
               if x in (gx, gx + gw - 1) or y in (gy, gy + gh - 1)):
            continue
        ring = {(x, y) for x in range(gx, gx + gw) for y in (gy, gy + gh - 1)} | {(x, y) for y in range(gy, gy + gh) for x in (gx, gx + gw - 1)}
        gate = (gx + gw // 2, gy + gh - 1) if dy == 1 else (gx + gw // 2, gy) if dy == -1 else \
            (gx + gw - 1, gy + gh // 2) if dx == 1 else (gx, gy + gh // 2)
        for x in range(gx, gx + gw):
            for y in range(gy, gy + gh):
                m.items.pop((x, y, z), None)
                m.ground[(x, y, z)] = DIRT if (x, y) not in ring else m.ground[(x, y, z)]
        # MW3 (2026-12-21): corners as a wall's are (top-left the upright, top-right horizontal, bottom-left vertical,
        # bottom-right the corner piece); every corner was a horizontal piece before and the fences read as broken
        x1, y1 = gx + gw - 1, gy + gh - 1
        for x, y in ring:
            if (x, y) == gate:
                continue
            if (x, y) == (x1, y1):
                m.put(x, y, z, FENCE_C)
            elif (x, y) == (gx, gy):
                m.put(x, y, z, FENCE_V)              # the rail beside it reaches over this corner
            elif y in (gy, y1) and x != gx:
                m.put(x, y, z, FENCE_H)
            else:
                m.put(x, y, z, FENCE_V)
        # the beds planted in rows (one crop to a row, every tile of it), not a scatter on every other tile
        crops = rng.sample([[WHEAT], S.FLOWERS, [WHEAT], S.FLOWERS], 2)
        for y in range(gy + 1, gy + gh - 1):
            crop = crops[(y - gy) % 2]
            for x in range(gx + 1, gx + gw - 1):
                if rng.random() < 0.9:
                    m.put(x, y, z, rng.choice(crop))
        done += 1
    return done


def street_trees(m, box, z=7, every=7, rng=None):
    """Trees on the grass verge of roads near homes, one every few tiles, never in front of a door or on a path."""
    rng = rng or random.Random(3302)
    x1, y1, x2, y2 = box
    n = 0
    for (x, y, zz) in sorted(m.road_tiles):
        if zz != z or not (x1 <= x < x2 and y1 <= y < y2) or (x * 3 + y * 5) % every:
            continue
        for a, b in D4:
            q = (x + a, y + b)
            if _open_grass(m, q[0], q[1], z) and not m.items.get((q[0], q[1], z)) and not _near_wall(m, q[0], q[1], z, 2) \
                    and all(not ((q[0] + c, q[1] + d, z) in m.road_tiles and (c or d) and abs(c) + abs(d) == 1 and (q[0] + c, q[1] + d) != (x, y))
                            for c in (-1, 0, 1) for d in (-1, 0, 1)):
                m.put(q[0], q[1], z, rng.choice(S.TREES_BROAD))
                n += 1
                break
    return n


def wall_towers(m, tx, ty, z=7, every=10, style="pale"):
    """Squat towers on the diagonal stretches of the town wall: a 3 x 3 block of wall on a diagonal tile every few
    steps, laid again with Map.autowall together with the wall round it."""
    import hearthgate_plan as P
    from spire_foot import _rewall, _wall_pieces
    wall = {(x, y) for (x, y) in P.wall_tiles()}
    straight = {(x, y) for (x, y) in wall if x in (0, P.W - 1) or y in (0, P.H - 1)}
    diag = sorted(wall - straight)
    placed, chosen = 0, []
    for x, y in diag:
        if any(abs(x - a) + abs(y - b) < every for a, b in chosen):
            continue
        block = [(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        ok = True
        for bx, by in block:
            p = (tx + bx, ty + by, z)
            if p in m.road_tiles or p in m.house or (bx, by) not in wall and not (
                    p in m.ground and all(i in S.SCENERY or i in _wall_pieces() for i, _a in m.items.get(p, []))):
                ok = False
                break
        if not ok:
            continue
        chosen.append((x, y))
    if not chosen:
        return 0
    tiles = {(tx + x, ty + y) for x, y in wall                   # the wall as it stands: gates stay open
             if any(i in _wall_pieces() for i, _a in m.items.get((tx + x, ty + y, z), []))}
    for x, y in chosen:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                p = (tx + x + a, ty + y + b, z)
                m.items[p] = [t for t in m.items.get(p, []) if t[0] in _wall_pieces()]
                if not m.items[p]:
                    del m.items[p]
                tiles.add((tx + x + a, ty + y + b))
        placed += 1
    # keep the gates open: only tiles that were wall before, or tower blocks, are laid again
    _rewall(m, tiles, z, style)
    return placed


def build(m, town_xy, z=7):
    import hearthgate_plan as P
    tx, ty = town_xy
    outside = [hid for hid, h in m.houses.items() if h["entry"][2] == z
               and not P.inside_wall(h["entry"][0] - tx, h["entry"][1] - ty)
               and 1000 <= h["entry"][0] < 1400 and abs(h["entry"][0] - (tx + P.W // 2)) < 140
               and abs(h["entry"][1] - (ty + P.H // 2)) < 120]
    rng = random.Random(3300)
    rep = dict(paths=house_paths(m, outside), gardens=gardens(m, outside, rng=rng))
    rep["trees"] = street_trees(m, (tx - 80, ty - 40, tx + P.W + 80, ty + P.H + 40), rng=rng)
    rep["towers"] = wall_towers(m, tx, ty)
    import millcross                                   # second look: a front of its own by every cabin and hut door
    millcross.fronts(m, [hid for hid in outside if m.houses[hid].get("town") == 1], start=3)
    return rep
