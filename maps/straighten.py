"""No straight natural edge longer than a screen (the finished-place standard, rule 4; roadmap MW4 and MW8).

Runs last. For every straight edge the checker still finds (tools/finished_check.py straight_outlines), it breaks the
line at least every eight to twelve tiles:
  - inside a hunting ground, where the open side is a trail: a small alcove cut into the solid edge, only where the
    solid stays at least one tile thick behind it and on both sides (so no wall opens and no trail changes), with a fern
    or flowers in it;
  - anywhere else (open country, the world's edge, caves): a bush, tree or stalagmite set against the edge on the open
    side, only where the open side is at least three tiles wide there and the spot is clear of roads, doors, points,
    spawns, stairs and teleports.
Nothing is removed that was detail, nothing blocks a path. Its own random numbers.
"""
import random

import dungeon as DG
import scenery as S


def _busy(m, z):
    out = set()
    for (x, y, zz) in m.road_tiles:
        if zz == z:
            out |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    out |= DG.keep_clear(m, z, spawn_r=3)
    for (x, y, zz), lst in m.items.items():
        if zz == z and any(i in (1949, 2012, 5258, 1948) for i, _a in lst):
            out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    for (x, y, zz), g in m.ground.items():
        if zz == z and g in (413, 414, 369, 385, 469):
            out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    return out


def build(m, passes=5):
    import finished_check as FC
    import wilds
    block = wilds.blockers()
    natural = FC._natural_items()
    rng = random.Random(9091)
    rects = []
    for L in getattr(m, "wilds", []):
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        rects.append((min(xs), min(ys), max(xs), max(ys)))
    busy = {}
    fixed = 0

    def walk(p):
        return wilds.walkable(m, p, block)

    def nat(p):
        g = m.ground.get(p)
        return g is not None and (g in FC.NATURAL_GROUNDS or any(i in natural and i in block for i, _a in m.items.get(p, [])))

    for _ in range(passes):
        runs = FC.straight_outlines(m)
        if not runs:
            break
        for f in runs:
            z = f["z"]
            if z not in busy:
                busy[z] = _busy(m, z)
            x1, y1, x2, y2 = f["box"]
            # MW6 (2026-12-21): each edge its own random numbers, so a change in one place (a trail that now winds) no
            # longer reshuffles how every later edge on the floor, caves included, is broken up
            rng = random.Random(9091 + x1 * 7919 + y1 * 104729 + z * 31 + _)
            dx, dy = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[f["side"]]
            along = [(x, y1) for x in range(x1, x2 + 1)] if y1 == y2 else [(x1, y) for y in range(y1, y2 + 1)]
            step = rng.randint(8, 12)
            for k in range(rng.randint(3, 7), len(along) - 2, step):
                done = False
                for off in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5):   # near the planned spot, the first that is safe (MW6: wider)
                    i = k + off
                    if not 0 <= i < len(along):
                        continue
                    bx, by = along[i]
                    b, o = (bx, by, z), (bx + dx, by + dy, z)
                    inside = z == 7 and any(a <= bx <= c and bb <= by <= d for a, bb, c, d in rects)
                    ring = inside and any(a <= bx <= c and bb <= by <= d and min(bx - a, c - bx, by - bb, d - by) < 4
                                          for a, bb, c, d in rects)
                    thick = all(nat((bx - dx * j, by - dy * j, z)) and not walk((bx - dx * j, by - dy * j, z))
                                for j in ((1, 2, 3) if _ == 0 else (1, 2)))   # MW8: three tiles thick behind;
                    # later passes (2026-12-21) two, where the first pass found no room (the seal check guards the walls)
                    if inside and (not ring or thick):        # (an outer wall thinner than that never gets one)
                        behind = (bx - dx, by - dy, z)
                        sides = [(bx + dy, by + dx, z), (bx - dy, by - dx, z)]
                        if nat(behind) and all(nat(s) for s in sides) and (bx, by) not in busy[z] and walk(o):
                            m.items.pop(b, None)
                            g = m.ground.get(o)
                            if m.ground.get(b) in FC.NATURAL_GROUNDS or m.ground.get(b) in (4680, 4740, 4741):
                                m.ground[b] = g
                            if not walk(b):
                                continue
                            m.put(bx, by, z, rng.choice(S.FLOWERS + [3737]))
                            done = True
                    if not done and not inside:               # else (never inside a ground: its trails are tuned) something set against the edge, where the
                        far = [(bx + dx * j, by + dy * j, z) for j in ((1, 2, 3, 4) if inside else (1, 2, 3))]   # open side is wide
                        wide = [(o[0] + dy * w + dx * j, o[1] + dx * w + dy * j, z) for w in (-1, 1) for j in (0, 1, 2)]
                        if all(walk(p) and (z == 7 or not m.items.get(p)) for p in far) and all(walk(p) for p in wide)                                 and (o[0], o[1]) not in busy[z]:      # open both ways: never a pinch on a causeway
                            iid = rng.choice(DG.STALAGMITES) if z > 7 else rng.choice(S.BUSHES + S.TREES_BROAD)
                            m.put(o[0], o[1], z, iid)
                            done = True
                    if not done and not inside:                   # (caves too, 2026-12-21: on cave floor)
                        # MW6 (2026-12-21): where the open side is too narrow for a bush (a strip between the world's
                        # edge and the woods), a notch cut into the solid edge instead, two tiles of it kept behind
                        behind = [(bx - dx * j, by - dy * j, z) for j in (1, 2)]
                        sides = [(bx + dy, by + dx, z), (bx - dy, by - dx, z)]
                        if all(nat(q) and not walk(q) for q in behind) and all(nat(q) for q in sides) \
                                and (bx, by) not in busy[z] and walk(o) and (m.ground.get(o) in S.GRASS_IDS or z > 7):
                            m.items.pop(b, None)
                            m.ground[b] = m.ground[o]
                            if walk(b):
                                if z == 7:
                                    m.put(bx, by, z, rng.choice(S.FLOWERS + [3737]))
                                done = True
                    if done:
                        fixed += 1
                        break
    return fixed + _last_resort(m, nat, walk, natural)


def _last_resort(m, nat, walk, natural):
    """MW9 (2026-12-21): the edges the rules above leave (a forest strip between a ground and the road, a rock wall
    beside a one-tile strip, the Reedmarsh's bank, two cave walls lined with spawns) are broken every five to seven
    tiles with looser rules, each spot checked by eye in the renders:
      - a notch where the solid stays two tiles thick behind it and on both sides (the road's and spawns' keep-clear is
        not needed: nothing is put down, only taken away);
      - else, where the edge is a natural ground (the marsh bank), it pushes out a tile where the path stays two wide;
      - else a bush or stalagmite on the open side, where the two tiles beyond it stay walkable (no pinch), off roads,
        doors, spawns and points themselves.
    """
    import finished_check as FC
    fixed = 0
    touched = set()                                    # what this pass put down never counts as the wall behind a notch
    for f in FC.straight_outlines(m):
        z = f["z"]
        x1, y1, x2, y2 = f["box"]
        rng = random.Random(4242 + x1 * 7919 + y1 * 104729 + z * 31)
        dx, dy = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}[f["side"]]
        along = [(x, y1) for x in range(x1, x2 + 1)] if y1 == y2 else [(x1, y) for y in range(y1, y2 + 1)]
        keep = {p for p in DG.keep_clear(m, z, spawn_r=0)}
        k = rng.randint(2, 4)
        while k < len(along) - 1:
            for off in (0, 1, -1, 2, -2):
                i = k + off
                if not 0 <= i < len(along):
                    continue
                bx, by = along[i]
                b, o = (bx, by, z), (bx + dx, by + dy, z)
                if (bx, by) in keep or (o[0], o[1]) in keep or b in m.house or o in m.house:
                    continue
                behind = [(bx - dx * j, by - dy * j, z) for j in (1, 2)]
                sides = [(bx + dy, by + dx, z), (bx - dy, by - dx, z)]
                if not walk(b) and all(nat(q) and not walk(q) and q not in touched and not 4597 <= m.ground.get(q, 0) <= 4625
                                       for q in behind) and all(nat(q) for q in sides) and walk(o) and o in m.ground:
                    m.items.pop(b, None)
                    if m.ground.get(b) in FC.NATURAL_GROUNDS or m.ground.get(b) in (4680, 4740, 4741):
                        m.ground[b] = m.ground[o]
                    if walk(b):
                        if z == 7 and m.ground[b] in S.GRASS_IDS:
                            m.put(bx, by, z, rng.choice(S.FLOWERS))
                        fixed += 1
                        break
                    continue
                if m.ground.get(b) in FC.NATURAL_GROUNDS and walk(o) and not m.items.get(o) \
                        and all(walk((o[0] + dx * j, o[1] + dy * j, z)) for j in (1, 2)) \
                        and all(m.ground.get((o[0] + dy * w, o[1] + dx * w, z)) == m.ground.get(o) for w in (-1, 1)):
                    touched.add(o)
                    m.ground[o] = m.ground[b]          # a ground edge that is part of a wall (the marsh bank): it pushes out a
                    fixed += 1                         # tile, where the path beyond stays two tiles wide
                    break
                beyond = [(o[0] + dx * j, o[1] + dy * j, z) for j in (1, 2)]
                if walk(o) and not m.items.get(o) and o not in m.road_tiles and all(walk(q) for q in beyond):
                    touched.add(o)
                    m.put(o[0], o[1], z, rng.choice(DG.STALAGMITES) if z > 7 else rng.choice(S.BUSHES))
                    fixed += 1
                    break
            k += rng.randint(5, 7)
    # by hand: the Reedmarsh's north bank is one tile of swamp between a two-tile path and the water, so nothing can be
    # put on either side; at three spots the bank steps back into the water a tile and the path widens there
    for bx, w in ((1072, 2), (1079, 2), (1083, 2)):
        for x in range(bx, bx + w):
            b, inner, out = (x, 1368, 7), (x, 1369, 7), (x, 1367, 7)
            if m.ground.get(b) in (4680, 4740, 4741) and 4597 <= m.ground.get(inner, 0) <= 4625 and m.ground.get(out) == 103 \
                    and not m.items.get(b) and not m.items.get(inner):
                m.ground[inner] = m.ground[b]
                m.ground[b] = 103
                fixed += 1
    return fixed
