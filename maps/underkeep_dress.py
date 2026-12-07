"""The Underkeep's deeper wings (2 to 6) as dungeons instead of empty boxes (map review F1's evidence; MW1 follow-up).

Each wing was one walled rectangle with its monster packs on a grid and, in wings 2, 5 and 6, a boss in the far corner.
Here each wing is split by inner walls into six rooms joined by wide doorways, every room furnished for what the wing
is (cisterns for the Drain Matron's wing, treasure vaults where the Trap Mimics hide, barracks and cells for the Keep
Wardens, the Vault Warden's strongroom, the Underkeeper's ossuary and throne), and the boss gets a chamber of its own.

Function first: no spawn, teleport, sign or named point moves; walls keep three tiles from every spawn and two from
every point; after the walls go up the whole wing is walked from its entry and any spawn left unreachable gets another
doorway; furniture goes through maps/furnish.py's placer, which keeps every reachable tile reachable.
"""
import random

import dungeon as DG
import furnish as FU
import spire_foot as SF

WINGS = {   # wing: (theme, the room purposes, boss chamber look)
    2: ("cistern", ["cistern", "cistern", "store", "cells", "cistern", "boss"], "drain"),
    3: ("vault", ["vault", "store", "vault", "armoury", "vault", "vault"], None),
    4: ("barracks", ["barracks", "guard", "cells", "barracks", "armoury", "guard"], None),
    5: ("prison", ["cells", "guard", "cells", "cells", "guard", "boss"], "strongroom"),
    6: ("ossuary", ["ossuary", "ossuary", "guard", "ossuary", "ossuary", "boss"], "throne"),
}
FU.PLANS.update({
    "cistern": ([SF.BARREL], [SF.BARREL], SF.CRATES, "none"),
    "store": (SF.CRATES + [SF.BARREL], [SF.BARREL], SF.CRATES, "none"),
    "cells": ([SF.NEST[0]], [SF.NEST[1]], [SF.CHEST], "none"),
    "vault": ([SF.CHEST], [SF.CHEST], [SF.CHEST, SF.BARREL], "none"),
    "armoury": ([SF.WEAPON_RACK, SF.ARMOUR_RACK], SF.SPEAR_RACKS, [SF.ARMOUR_RACK], "none"),
    "barracks": ([SF.BED], [SF.CHEST], [SF.CHEST], "table"),
    "guard": ([SF.WEAPON_RACK], [SF.ARMOUR_RACK], [SF.BARREL], "table"),
    "ossuary": ([SF.STONE_BLOCK], [SF.STONE_BLOCK], [SF.STONE_BLOCK], "none"),
    "boss": (SF.SPEAR_RACKS + [SF.BANNER], [SF.STONE_BLOCK], [3114, SF.CHEST], "none"),   # trophies, not a wall of fires
})
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SIZES = {2: (60, 40), 3: (60, 50), 4: (50, 40), 5: (40, 40), 6: (45, 40)}


def _lines(lo, hi, n, bad):
    """n wall positions spread between lo and hi, each at least 3 tiles from every coordinate in bad."""
    out = []
    for k in range(1, n + 1):
        want = lo + (hi - lo) * k // (n + 1)
        for d in range(0, 8):
            for c in (want + d, want - d):
                if lo + 4 <= c <= hi - 4 and all(abs(c - b) >= 3 for b in bad) and all(abs(c - o) >= 6 for o in out):
                    out.append(c)
                    break
            else:
                continue
            break
    return sorted(out)


def dress_wing(m, wid, wx, wy, wz, ww, wh, rng):
    theme, purposes, boss_look = WINGS[wid]
    x1, y1 = wx + ww - 1, wy + wh - 1
    spawns = [(p[0], p[1]) for _n, p, *_r in m.monsters if p[2] == wz and wx < p[0] < x1 and wy < p[1] < y1]
    points = [(p[0], p[1]) for p in m.points.values() if p[2] == wz and wx <= p[0] <= x1 and wy <= p[1] <= y1]
    tele = [(x, y) for (x, y, z), lst in m.items.items() if z == wz and wx <= x <= x1 and wy <= y <= y1
            and any(i in (1949, 2012) for i, _a in lst)]
    fixed = points + tele
    # take out the old random dressing (keep walls, teleports, signs, the sealing boulders)
    SF._strip(m, wx + 1, wy + 1, x1 - 1, y1 - 1, wz)
    vx = _lines(wx, x1, 2, [p[0] for p in spawns + fixed])
    vy = _lines(wy, y1, 1, [p[1] for p in spawns + fixed])
    inner = set()
    for x in vx:
        inner |= {(x, y) for y in range(wy + 1, y1)}
    for y in vy:
        inner |= {(x, y) for x in range(wx + 1, x1)}
    near = {(p[0] + a, p[1] + b) for p in spawns for a in range(-2, 3) for b in range(-2, 3)}
    near |= {(p[0] + a, p[1] + b) for p in fixed for a in range(-1, 2) for b in range(-1, 2)}
    inner -= near
    # doorways: three wide in the middle of every stretch of inner wall between two crossings
    cuts = set(vx)
    xs = [wx] + vx + [x1]
    ys = [wy] + vy + [y1]
    for x in vx:
        for a, b in zip(ys, ys[1:]):
            mid = (a + b) // 2
            inner -= {(x, mid - 1), (x, mid), (x, mid + 1)}
    for y in vy:
        for a, b in zip(xs, xs[1:]):
            mid = (a + b) // 2
            inner -= {(mid - 1, y), (mid, y), (mid + 1, y)}
    outer = {(x, y) for x in range(wx, x1 + 1) for y in (wy, y1)} | {(x, y) for y in range(wy, y1 + 1) for x in (wx, x1)}
    keep_outer = {t for t in outer if any(i in SF._wall_pieces() for i, _a in m.items.get((t[0], t[1], wz), []))}
    SF._rewall(m, keep_outer | inner, wz, "pale")
    # every spawn reachable from the entry, or knock another doorway through
    import wilds
    block = wilds.blockers()
    entry = m.points.get(f"uk_wing{wid}_entry")
    for _ in range(6):
        reach = wilds.flood(m, [(entry[0] + 1, entry[1] + 1, wz)], block,
                            limit=(wx, wy, x1 + 1, y1 + 1)) if entry else set()
        lost = [s for s in spawns if (s[0], s[1], wz) not in reach]
        if not lost:
            break
        s = lost[0]
        best = min(((x, y) for x, y in inner if any((x + a, y + b, wz) in reach for a, b in D4)),
                   key=lambda t: abs(t[0] - s[0]) + abs(t[1] - s[1]), default=None)
        if best is None:
            break
        inner -= {(best[0] + a, best[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
        SF._rewall(m, keep_outer | inner, wz, "pale")
    # the rooms, each furnished for what it is
    rooms = []
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            rooms.append((xa + 1, ya + 1, xb - 1, yb - 1))
    rooms.sort(key=lambda r: (r[1], r[0]))
    protect = FU._protect(m, wz, (wx, wy, ww, wh)) | near
    boss = next(((p[0], p[1]) for n_, p, *_r in m.monsters if p[2] == wz and wx < p[0] < x1 and wy < p[1] < y1
                 and _r and _r[1] == 1), None)
    for k, (ra, rb, rc, rd) in enumerate(rooms):
        purpose = purposes[k % len(purposes)]
        if boss and ra <= boss[0] <= rc and rb <= boss[1] <= rd:
            purpose = "boss"
        room = {(x, y) for x in range(ra, rc + 1) for y in range(rb, rd + 1)
                if (x, y, wz) in m.ground and not any(i in SF._wall_pieces() for i, _a in m.items.get((x, y, wz), []))}
        if purpose == "cistern":                       # a pool in the middle, the drains' water standing in it
            cx, cy = (ra + rc) // 2, (rb + rd) // 2
            for x in range(cx - 2, cx + 3):
                for y in range(cy - 1, cy + 2):
                    if (x, y) in room and (x, y) not in protect:
                        m.ground[(x, y, wz)] = m.pick("water")
        if purpose == "ossuary":                       # bones heaped along the walls, a stone bier in the middle
            for x, y in room:
                if (x in (ra, rc) or y in (rb, rd)) and (x, y) not in protect and rng.random() < 0.45:
                    SF._place(m, x, y, wz, rng.choice(DG.BONES))
        if purpose == "ossuary":
            cx, cy = (ra + rc) // 2, (rb + rd) // 2
            for qx, qy, i in ((cx, cy, SF.STONE_BLOCK), (cx + 1, cy, SF.STONE_BLOCK), (cx - 3, cy - 3, SF.PILLAR_STONE),
                              (cx + 4, cy - 3, SF.PILLAR_STONE), (cx - 3, cy + 3, SF.PILLAR_STONE), (cx + 4, cy + 3, SF.PILLAR_STONE)):
                if (qx, qy) in room and (qx, qy) not in protect:
                    SF._place(m, qx, qy, wz, i)
        if purpose == "boss":
            bx, by = boss if boss else ((ra + rc) // 2, (rb + rd) // 2)
            look = boss_look or "throne"
            SF._paint(m, bx - 3, by - 3, bx + 3, by + 3, wz, SF.DIAMOND_TILE if look == "throne" else SF.BORDER_TILE)
            for qx, qy in ((bx - 4, by - 4), (bx + 4, by - 4), (bx - 4, by + 4), (bx + 4, by + 4)):
                if (qx, qy) in room and (qx, qy) not in protect:
                    SF._place(m, qx, qy, wz, SF.BASIN)
            if look == "throne" and (bx, by - 3) in room:
                SF._place(m, bx, by - 3, wz, SF.THRONE)
            if look == "strongroom":
                for qx in range(bx - 3, bx + 4, 2):
                    if (qx, by - 4) in room and (qx, by - 4) not in protect:
                        SF._place(m, qx, by - 4, wz, SF.CHEST)
            if look == "drain":
                for x in range(bx - 1, bx + 2):
                    if (x, by + 3) in room and (x, by + 3) not in protect:
                        m.ground[(x, by + 3, wz)] = m.pick("water")
        if purpose in ("guard", "barracks"):              # no two guard rooms laid out alike
            FU.PLANS[purpose] = (FU.PLANS[purpose][0], FU.PLANS[purpose][1], FU.PLANS[purpose][2],
                                 rng.choice(["table", "desks", "map", "council", "none"]))
        FU._furnish_room(m, room, wz, purpose, rng, block, protect)
        if purpose in ("vault", "store"):              # the hoard in rows (the Trap Mimics hide among the chests)
            ids = [SF.CHEST, SF.CHEST, SF.BARREL] if purpose == "vault" else SF.CRATES + [SF.BARREL]
            for y in range(rb + 3, rd - 1, 4):
                for x in range(ra + 3, rc - 1, 3):
                    if (x, y) in room and (x, y) not in protect and not m.items.get((x, y, wz)):
                        SF._put(m, x, y, wz, rng.choice(ids))
                        if purpose == "vault" and rng.random() < 0.5 and (x + 1, y) in room and (x + 1, y) not in protect                                 and not m.items.get((x + 1, y, wz)):
                            SF._place(m, x + 1, y, wz, rng.choice([3114, 3115] + DG.DEBRIS))
        for _ in range(len(room) // 25):
            x, y = rng.choice(sorted(room))
            if (x, y) not in protect:
                SF._place(m, x, y, wz, rng.choice(DG.COBWEBS + DG.DEBRIS))
    return len(rooms)


def build(m):
    rng = random.Random(8188)
    done = {}
    state = m.rng.getstate()
    for wid in WINGS:
        e = m.points.get(f"uk_wing{wid}_entry")
        if not e:
            continue
        wx, wy, wz = e[0] - 3, e[1] - 3, e[2]
        ww, wh = SIZES[wid]                               # as laid out in maps/layout_floor1.py (wings list)
        done[wid] = dress_wing(m, wid, wx, wy, wz, ww, wh, rng)
    m.rng.setstate(state)
    return done
