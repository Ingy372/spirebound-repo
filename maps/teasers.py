"""Hearthgate's waiting quarter and the Stair Camp (roadmap FU2/FU3, design
docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md): four establishments waiting for later floors on one
lane just outside the south gate, where every new character walks in from the Arrival Yard, and the Stair Camp's tent on
the north road toward the Pass. The NPC scripts are written by the FU2 session; this lays the tiles, the NPCs and the
named points (keeper_stable, keeper_kennel, keeper_harbour, keeper_forge, stair_quartermaster, stair_camp_board).

The places are found by searching for open grass near those spots (never on a road, a house or a building), so the
rest of the map is untouched. Buildings go through Map.building (walls, doors, roofs); multi-piece things are completed
by Map.finish; nothing stands in a doorway. Its own random numbers.
"""
import random
from collections import deque

import scenery as S
import spire_foot as SF

FENCE_H, FENCE_V = 17233, 17232
UNLIT_FURNACE, BOARD = 7814, 2012


def _ok(m, x0, y0, w, h, z=7):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            p = (x, y, z)
            if p not in m.ground or m.ground[p] not in S.GRASS_IDS or p in m.road_tiles or p in m.house:
                return False
            if any(i not in S.SCENERY for i, _a in m.items.get(p, [])):
                return False
    return True


def _find(m, w, h, near, xs, ys, margin=4):
    grounds = []
    for L in getattr(m, "wilds", []):
        gx = [p[0] for p in L["rect"]]; gy = [p[1] for p in L["rect"]]
        grounds.append((min(gx) - margin, min(gy) - margin, max(gx) + margin, max(gy) + margin))
    best = None
    for y in range(*ys, 2):
        for x in range(*xs, 2):
            if any(a <= x + w and x <= c and b <= y + h and y <= d for a, b, c, d in grounds):
                continue                                   # never in or against a hunting ground
            if _ok(m, x, y, w, h):
                d = abs(x + w // 2 - near[0]) + abs(y + h // 2 - near[1])
                if best is None or d < best[0]:
                    best = (d, x, y)
    return best and best[1:]


def _path_to_road(m, start, z=7, reach=30):
    prev, todo = {start: None}, deque([start])
    while todo:
        x, y = todo.popleft()
        if (x, y, z) in m.road_tiles and (x, y) != start:
            t = prev[(x, y)]
            while t and t != start:
                m.ground[(t[0], t[1], z)] = 103
                m.items.pop((t[0], t[1], z), None)
                t = prev[t]
            return True
        if abs(x - start[0]) + abs(y - start[1]) > reach:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q not in prev and ((q[0], q[1], z) in m.road_tiles or _ok(m, q[0], q[1], 1, 1)):
                prev[q] = (x, y)
                todo.append(q)
    return False


def build(m, z=7):
    rng = random.Random(2207)
    out = {}
    spot = _find(m, 41, 13, (1225, 1345), (1150, 1300), (1336, 1380))
    if spot:
        x0, y0 = spot
        for x in range(x0, x0 + 41):                       # the lane, along the north side, out to the road
            for y in (y0 + 1, y0 + 2):
                m.ground[(x, y, z)] = 103
                m.items.pop((x, y, z), None)
        _path_to_road(m, (x0 + 40, y0 + 1))
        _path_to_road(m, (x0, y0 + 1))
        by = y0 + 4                                        # the buildings, doors on the lane
        # 1. the empty stable: four stalls behind fences, hay, a trough, an empty saddle rack, a hitching post outside
        m.building(x0, by, 10, 8, z, floor="wood", door_side="n", style="timber", pz=False)
        for sx in (x0 + 3, x0 + 5, x0 + 7):
            for yy in range(by + 4, by + 7):
                SF._place(m, sx, yy, z, FENCE_V)
        for sx in (x0 + 2, x0 + 4, x0 + 6, x0 + 8):
            SF._place(m, sx, by + 6, z, rng.choice(SF.STRAW))
        SF._place(m, x0 + 1, by + 1, z, SF.ARMOUR_RACK)
        SF._place(m, x0 + 8, by + 1, z, SF.BARREL)
        SF._place(m, x0 + 2, by - 1, z, SF.PILLAR_STONE)    # the hitching post
        m.sign(x0 + 6, by - 1, z, "Odell's Stable. Stalls kept ready.")
        m.npcs.append(("Stablemaster Odell", (x0 + 5, by + 2, z)))
        m.points["keeper_stable"] = (x0 + 5, by + 2, z)
        # 2. the boarded-up kennel, its fenced run beside it: empty bowls, a dog's bed, a chain on a post
        kx = x0 + 11
        m.building(kx, by, 7, 6, z, floor="wood", door_side="n", style="brick", pz=False, windows=False)
        for x in range(kx + 7, kx + 12):
            for y in (by, by + 5):
                SF._place(m, x, y, z, FENCE_H)
        for y in range(by + 1, by + 5):
            SF._place(m, kx + 11, y, z, FENCE_V)
        SF._place(m, kx + 9, by + 2, z, SF.NEST[0])
        SF._place(m, kx + 8, by + 4, z, 316); SF._place(m, kx + 10, by + 4, z, 321)
        SF._place(m, kx + 10, by + 1, z, SF.PILLAR_STONE)
        m.sign(kx + 4, by - 1, z, "The Kennel. Closed until there is someone to keep.")
        m.npcs.append(("Kennelwarden Isla", (kx + 2, by - 1, z)))
        m.points["keeper_kennel"] = (kx + 2, by - 1, z)
        # 3. the cold forge: an open smithy (its front stands open on the lane), the great furnace cold, anvils, racks
        fx = x0 + 24
        m.building(fx, by, 9, 7, z, floor="stonefloor", door_side="n", style="stone", pz=False,
                   extra_gaps={(fx + 3, by), (fx + 5, by)})
        SF._place(m, fx + 4, by + 5, z, UNLIT_FURNACE)
        SF._place(m, fx + 2, by + 3, z, SF.STONE_BLOCK); SF._place(m, fx + 6, by + 3, z, SF.STONE_BLOCK)
        SF._place(m, fx + 1, by + 1, z, SF.WEAPON_RACK); SF._place(m, fx + 7, by + 1, z, SF.WEAPON_RACK)
        SF._place(m, fx + 7, by + 5, z, SF.BARREL)
        for _ in range(4):
            SF._place(m, fx + rng.randint(1, 7), by + rng.randint(4, 5), z, rng.choice([6475, 6482]))
        m.sign(fx + 6, by - 1, z, "The Great Forge. Cold.")
        m.npcs.append(("Forgemistress Brannagh", (fx + 3, by + 3, z)))
        m.points["keeper_forge"] = (fx + 3, by + 3, z)
        # 4. the harbour office with no boats: a tiny office and a pier stub of planks with mooring posts and rope
        hx = x0 + 34
        m.building(hx, by, 7, 6, z, floor="wood", door_side="n", style="white", pz=False)
        S.counter(m, hx + 1, by + 3, 4, z)
        SF._place(m, hx + 5, by + 1, z, SF.BOOKCASE_N)
        SF._place(m, hx + 1, by + 1, z, SF.TABLE)
        for y in range(by + 6, by + 9):                     # the pier stub, running out toward the river that isn't here
            for x in (hx + 2, hx + 3):
                if (x, y, z) in m.ground and not m.items.get((x, y, z)):
                    m.ground[(x, y, z)] = 408
        m.sign(hx + 5, by - 1, z, "Harbour Office. No sailings.")
        m.npcs.append(("Harbour-master Corlo", (hx + 2, by + 2, z)))
        m.points["keeper_harbour"] = (hx + 2, by + 2, z)
        out["quarter"] = (x0, y0)
    # 5. the Stair Camp on the north road: an awning of banners, supplies, a weapon rack, a map table, the notice board
    spot = _find(m, 9, 6, (1236, 1228), (1200, 1270), (1180, 1236), margin=1)
    if spot:
        tx, ty = spot
        S.patch(m, tx + 4, ty + 3, 4, 2, z, "dirt", wobble=0.3)
        for x, y, i in ((tx + 1, ty + 1, SF.BANNER), (tx + 7, ty + 1, SF.BANNER), (tx + 2, ty + 1, SF.CRATES[0]),
                        (tx + 3, ty + 1, SF.BARREL), (tx + 6, ty + 1, SF.CRATES[1]), (tx + 1, ty + 3, SF.WEAPON_RACK),
                        (tx + 4, ty + 2, SF.BIG_TABLE), (tx + 7, ty + 3, SF.BARREL)):
            m.items.pop((x, y, z), None)
            SF._place(m, x, y, z, i)
        m.items.pop((tx + 6, ty + 4, z), None)
        m.sign(tx + 6, ty + 4, z, "The Stair Camp's board.")
        m.points["stair_camp_board"] = (tx + 6, ty + 4, z)
        m.npcs.append(("Quartermaster Reyne", (tx + 4, ty + 4, z)))
        m.points["stair_quartermaster"] = (tx + 4, ty + 4, z)
        out["camp"] = (tx, ty)
    return out
