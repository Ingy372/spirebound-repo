"""Landmarks that were only outlines (roadmap MW2, map review F3): the Old Watchtower.

The Old Watchtower was a walled square inside another. Now it is a fort: a keep you climb (the watch hall one level
up, the roof walk with its beacons on top), towers on three corners and either side of the gate, the north-east corner
fallen in (the rope spot to the cliff caves still hides in its rubble), breaches in the curtain wall heaped with stone,
and in the courtyard the buildings a garrison needs: a smithy, a stable, a well.

Function first: no monster group, named point, teleport or zone moves; the courtyard stays a ring you can walk round;
the breaches are blocked by their rubble, so the gate is still the only way in on foot. Upstairs in the keep is part of
the dead zone like the room under it. Runs after the floor is laid, with its own random numbers.
"""
import random

import dungeon as DG
import scenery as S
import spire_foot as SF

GREY, BORDER, PLANKS, STONE = SF.GREY_TILE, SF.BORDER_TILE, 408, 416


def _clear_nature(m, x0, y0, x1, y1, z):
    from scenery import SCENERY
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            its = m.items.get((x, y, z))
            if its and all(i in SCENERY or i in DG.DEBRIS or i in DG.RUBBLE or i in DG.PILLARS for i, _a in its):
                m.items.pop((x, y, z), None)


def upper(m, x0, y0, w, h, z, floor=GREY, windows=True, parapet=False):
    """One level of a tower or keep over the wall rectangle x0, y0, w, h (floor inside, walls on the rectangle, no
    protection zone). parapet=True: an open top (the walls are a parapet, nothing above)."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if m.ground.get((x, y, z)) in (413, 414, 369):     # a stairwell opened from below stays open
                continue
            m.ground[(x, y, z)] = floor if (x0 < x < x0 + w - 1 and y0 < y < y0 + h - 1) else m.ground.get((x, y, z), floor)
            m.items.pop((x, y, z), None)
    ring = [(x, y) for x in range(x0, x0 + w) for y in (y0, y0 + h - 1)] + [(x, y) for y in range(y0 + 1, y0 + h - 1) for x in (x0, x0 + w - 1)]
    for x, y in ring:
        m.ground.setdefault((x, y, z), floor)
    if parapet:
        m.autowall(ring, z, "stone")
    else:
        m.walls(x0, y0, w, h, z, style="stone", windows=windows)


def old_watchtower(m, z=7):
    ax, ay = m.points["apex_watchtower"][0] - 22, m.points["apex_watchtower"][1] - 40
    state = m.rng.getstate()
    m.rng.seed(6061)
    rng = random.Random(6062)
    spawns = {(p[0], p[1]) for _n, p, *_r in m.monsters if p[2] == z and ax - 3 <= p[0] <= ax + 46 and ay - 3 <= p[1] <= ay + 46}
    avoid = DG.keep_clear(m, z)

    # ---- the curtain wall with its towers, the fallen corner and the breaches (all walls laid again together)
    outer = {(x, y) for x in range(ax, ax + 44) for y in (ay, ay + 43)} | {(x, y) for y in range(ay, ay + 44) for x in (ax, ax + 43)}
    gate = {(ax + 22, ay + 43), (ax + 23, ay + 43)}
    towers = [(ax - 2, ay - 2, 6, 6), (ax - 2, ay + 40, 6, 6), (ax + 40, ay + 40, 6, 6),     # NW, SW, SE corners
              (ax + 16, ay + 41, 5, 5), (ax + 25, ay + 41, 5, 5)]                          # either side of the gate
    tower_in = set()
    for tx, ty, tw, th in towers:
        _clear_nature(m, tx - 1, ty - 1, tx + tw, ty + th, z)
        for y in range(ty, ty + th):
            for x in range(tx, tx + tw):
                m.ground[(x, y, z)] = STONE
                m.items.pop((x, y, z), None)
                if tx < x < tx + tw - 1 and ty < y < ty + th - 1:
                    tower_in.add((x, y))
        outer |= {(x, y) for x in range(tx, tx + tw) for y in (ty, ty + th - 1)} | {(x, y) for y in range(ty, ty + th) for x in (tx, tx + tw - 1)}
    # the fallen north-east corner: the wall is gone for a stretch, the rubble left lying where it fell (it blocks)
    fallen = {(x, ay) for x in range(ax + 36, ax + 44)} | {(ax + 43, y) for y in range(ay, ay + 6)}
    rope = {(ax + 40, ay + 3), (ax + 39, ay + 4)}
    breaches = {(ax, y) for y in range(ay + 14, ay + 17)} | {(ax + 43, y) for y in range(ay + 27, ay + 30)} | \
               {(x, ay) for x in range(ax + 28, ax + 31)}
    walls = (outer | SF._maze_walls(m, ax - 2, ay - 2, 48, 48, z)) - tower_in - gate - fallen - breaches
    SF._rewall(m, walls | fallen | breaches, z)             # clears the old pieces everywhere first...
    for x, y in fallen | breaches:
        m.items[(x, y, z)] = [t for t in m.items.get((x, y, z), []) if t[0] not in SF._wall_pieces()]
    SF._rewall(m, walls, z)                                 # ...then lays the wall that still stands
    for x, y in sorted(fallen | breaches):
        m.items[(x, y, z)] = [t for t in m.items.get((x, y, z), []) if t[0] not in SF._wall_pieces()]
        m.items.pop((x, y, z), None) if not m.items.get((x, y, z)) else None
        m.put(x, y, z, rng.choice(DG.RUBBLE + [1822, 1822]))
    for x, y in ((ax + 37, ay + 1), (ax + 42, ay + 1), (ax + 42, ay + 5), (ax + 34, ay + 1)):     # spilled inwards
        if (x, y) not in rope and (x, y) not in avoid and SF._free(m, x, y, z):
            m.put(x, y, z, rng.choice([1822, 2264, 2290]))
    # the towers stand a level higher than the wall, open on top behind a parapet
    for tx, ty, tw, th in towers:
        upper(m, tx, ty, tw, th, z - 1, parapet=True)
        SF._place(m, tx + tw // 2, ty + th // 2, z - 1, SF.BASIN)

    # ---- the keep: paved, with the watch hall above and the roof walk on top
    kx, ky = ax + 12, ay + 12
    SF._paint(m, kx + 1, ky + 1, kx + 18, ky + 18, z, STONE, only={351, 352, 353, 354, 355, 103})
    upper(m, kx, ky, 20, 20, z - 1, floor=PLANKS)
    upper(m, kx, ky, 20, 20, z - 2, floor=GREY, parapet=True)
    m.stairs(kx + 18, ky + 2, z, floor="wood", name="watchtower_keep")             # up to the watch hall
    m.stairs(kx + 2, ky + 17, z - 1, floor="stonefloor", name="watchtower_roof")   # up to the roof walk
    # the watch hall: the garrison's bunks, a long table, racks, a fire
    hall = DG.keep_clear(m, z - 1) | {(kx + 18 + a, ky + 1 + b) for a in (-1, 0, 1) for b in (-1, 0, 1, 2)} | \
        {(kx + 2 + a, ky + 16 + b) for a in (-1, 0, 1) for b in (-1, 0, 1, 2)}
    for x in range(kx + 2, kx + 15, 2):
        SF._place(m, x, ky + 1, z - 1, SF.BED, hall)
    for x, y, i in ((kx + 9, ky + 9, SF.BIG_TABLE), (kx + 8, ky + 9, SF.BENCH), (kx + 11, ky + 9, SF.BENCH),
                    (kx + 9, ky + 11, SF.BIG_TABLE), (kx + 8, ky + 11, SF.BENCH), (kx + 11, ky + 11, SF.BENCH)):
        SF._place(m, x, y, z - 1, i, hall)
    for y in range(ky + 5, ky + 15, 2):
        SF._place(m, kx + 18, y, z - 1, SF.WEAPON_RACK if y % 4 == 1 else SF.ARMOUR_RACK, hall)
    SF._place(m, kx + 1, ky + 8, z - 1, SF.FIRE_BOX, hall)
    for y in range(ky + 4, ky + 16, 3):
        SF._place(m, kx + 1, y, z - 1, SF.CHEST, hall)
    SF._hang(m, kx + 1, ky + 1, kx + 18, ky + 18, z - 1, 4, [(DG.LAMP_H, DG.LAMP_V), (SF.TAPESTRY["green"][0], SF.TAPESTRY["green"][1])])
    for _ in range(10):
        SF._place(m, rng.randint(kx + 2, kx + 17), rng.randint(ky + 3, ky + 17), z - 1, rng.choice(DG.COBWEBS + DG.BONES), hall)
    # the roof walk: beacons in the corners, flagstones in panels, the lookout
    for y in range(ky + 1, ky + 19):
        for x in range(kx + 1, kx + 19):
            if m.ground.get((x, y, z - 2)) == GREY and (x - kx) % 6 == 0 or (y - ky) % 6 == 0 and m.ground.get((x, y, z - 2)) == GREY:
                m.ground[(x, y, z - 2)] = BORDER
    roof = DG.keep_clear(m, z - 2)
    for x, y in ((kx + 1, ky + 1), (kx + 18, ky + 1), (kx + 1, ky + 18), (kx + 18, ky + 18)):
        SF._place(m, x, y, z - 2, SF.BASIN, roof)
    for x in (kx + 6, kx + 13):
        SF._place(m, x, ky + 1, z - 2, SF.BANNER, roof)
    # the beacon in the middle of the roof (a fire ring of bordered stone), and a stretch of the parapet fallen in on
    # the north-east, its stones lying where they fell
    for y in range(ky + 8, ky + 12):
        for x in range(kx + 8, kx + 12):
            m.ground[(x, y, z - 2)] = SF.BORDER_TILE if x in (kx + 8, kx + 11) or y in (ky + 8, ky + 11) else STONE
    SF._place(m, kx + 9, ky + 9, z - 2, 1997); SF._place(m, kx + 10, ky + 10, z - 2, 1998)
    for x, y in ((kx + 9, ky + 8), (kx + 10, ky + 11)):
        SF._place(m, x, y, z - 2, SF.BASIN)
    fallen_roof = [(kx + 19, y) for y in range(ky + 3, ky + 7)]
    for x, y in fallen_roof:
        m.items[(x, y, z - 2)] = [t for t in m.items.get((x, y, z - 2), []) if t[0] not in SF._wall_pieces()]
        if not m.items[(x, y, z - 2)]:
            del m.items[(x, y, z - 2)]
    ring = [(x, y) for x in range(kx, kx + 20) for y in (ky, ky + 19)] + [(x, y) for y in range(ky + 1, ky + 19) for x in (kx, kx + 19)]
    SF._rewall(m, [t for t in ring if t not in fallen_roof], z - 2)
    for x, y in ((kx + 18, ky + 4), (kx + 18, ky + 6), (kx + 17, ky + 5)):
        SF._place(m, x, y, z - 2, 1822)
    m.sign(kx + 9, ky + 1, z - 2, "The lookout of the Old Watchtower. East, over the trees, the Spire's foot; south, the "
           "smoke of Hearthgate. Whoever held this tower saw every climber coming.")
    for _ in range(12):
        SF._place(m, rng.randint(kx + 2, kx + 17), rng.randint(ky + 2, ky + 17), z - 2, rng.choice(DG.DEBRIS + [1822]), roof)

    # ---- the courtyard: a smithy, a stable, a well (never on a monster group's ground)
    def clear_of_spawns(x0, y0, w, h):
        return not any(x0 - 3 <= sx <= x0 + w + 2 and y0 - 3 <= sy <= y0 + h + 2 for sx, sy in spawns)

    builds = []
    for (x0, y0, w, h, style, kind) in ((ax + 15, ay + 2, 10, 7, "stone", "smithy"), (ax + 2, ay + 27, 7, 7, "timber", "stable")):
        if not clear_of_spawns(x0, y0, w, h) or any((x, y) in avoid for x in range(x0, x0 + w) for y in range(y0, y0 + h)):
            continue
        _clear_nature(m, x0 - 1, y0 - 1, x0 + w, y0 + h, z)
        door = (x0 + w // 2, y0 + h - 1) if kind == "smithy" else (x0 + w - 1, y0 + h // 2)
        S.ruin(m, x0, y0, w, h, z, style=style, door=[door])
        inside = {(x, y) for x in range(x0 + 1, x0 + w - 1) for y in range(y0 + 1, y0 + h - 1)}
        for x, y in inside:                         # the ruin's own random rubble goes: these rooms are furnished
            m.items[(x, y, z)] = [t for t in m.items.get((x, y, z), []) if t[0] not in (1822, 1783, 2264, 2290, 3737)]
            if not m.items[(x, y, z)]:
                del m.items[(x, y, z)]
        if kind == "smithy":
            SF._place(m, x0 + 1, y0 + 1, z, 7813)          # the forge, still warm
            SF._place(m, x0 + 3, y0 + 1, z, SF.BARREL)
            for x in range(x0 + 5, x0 + w - 1, 2):
                SF._place(m, x, y0 + 1, z, SF.WEAPON_RACK)
            SF._place(m, x0 + 2, y0 + 4, z, SF.TABLE)
            SF._place(m, x0 + w - 2, y0 + 4, z, SF.ARMOUR_RACK)
        else:
            SF._paint(m, x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, z, 103)
            for x, y in inside:
                if rng.random() < 0.45 and SF._free(m, x, y, z):
                    m.put(x, y, z, rng.choice(SF.STRAW))
            SF._place(m, x0 + 1, y0 + 1, z, SF.NEST[0])
            SF._place(m, x0 + 1, y0 + h - 2, z, SF.BARREL)
        builds.append(kind)
    for wx, wy in ((ax + 39, ay + 33), (ax + 39, ay + 14), (ax + 30, ay + 38), (ax + 5, ay + 15), (ax + 13, ay + 38)):
        if clear_of_spawns(wx - 1, wy - 1, 3, 3) and all(SF._free(m, wx + a, wy + b, z) and (wx + a, wy + b) not in avoid
                                                         for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2)):
            S.patch(m, wx, wy, 2, 2, z, "dirt")
            for a_, b_ in ((0, 0), (1, 0), (0, 1), (1, 1)):
                m.ground[(wx + a_, wy + b_, z)] = 4526        # plain grass under all four pieces (no edge pieces)
            m.put(wx, wy, z, 1922)                          # the well (Map.finish adds its other pieces)
            SF._place(m, wx + 2, wy, z, SF.BARREL)
            builds.append("well")
            break
    m.zone("deadzone", kx, ky, 20, 20, z - 1)                # upstairs in the keep is part of the packed inner room
    m.zone("deadzone", kx, ky, 20, 20, z - 2)
    m.rng.setstate(state)
    return builds


def manor_boss_room(m):
    """Spire Manor's own boss room (z 11): the fighting pit gets a worn ring where the guest of honour paces, white
    pillars and banners round its rim, the manor's blue tapestries and lamps on the walls, and what the last party
    dropped. Points, the exit and the pit's open middle stay as they are."""
    nw, se = m.points.get("manor_boss_nw"), m.points.get("manor_boss_se")
    if not nw:
        return False
    rng = random.Random(1111)
    z = nw[2]
    x0, y0, x1, y1 = nw[0], nw[1], se[0], se[1]
    avoid = DG.keep_clear(m, z)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            d = ((x - cx) / 6.5) ** 2 + ((y - cy) / 5.5) ** 2
            if 0.7 < d < 1.0 and m.ground.get((x, y, z)) in (351, 352, 353, 354, 355):
                m.ground[(x, y, z)] = rng.choice([352, 353, 354])
            elif d <= 0.25 and m.ground.get((x, y, z)) in (351, 352, 353, 354, 355):
                m.ground[(x, y, z)] = SF.BORDER_TILE
    for qx, qy, i in ((x0 + 1, y0 + 1, SF.PILLAR_WHITE), (x1 - 1, y0 + 1, SF.PILLAR_WHITE), (x0 + 1, y1 - 1, SF.PILLAR_WHITE),
                      (x1 - 1, y1 - 1, SF.PILLAR_WHITE), (x0 + 5, y0 + 1, SF.BANNER), (x1 - 5, y0 + 1, SF.BANNER),
                      (x0 + 1, y0 + 7, SF.BASIN), (x1 - 1, y0 + 7, SF.BASIN)):
        SF._place(m, qx, qy, z, i, avoid)
    SF._hang(m, x0, y0, x1, y1, z, 3, [(SF.TAPESTRY["blue"][0], SF.TAPESTRY["blue"][1]), (DG.LAMP_H, DG.LAMP_V)])
    for _ in range(10):
        SF._place(m, rng.randint(x0 + 2, x1 - 2), rng.randint(y0 + 2, y1 - 3), z, rng.choice(DG.BONES + DG.DEBRIS), avoid)
    return True


def courtyard(m, z=7):
    """Second look (2026-12-07): the Watchtower's courtyard was lawn between the wall and the keep. Three traces of the
    siege, each on open grass, never on the road, a door, a spawn or a point: the defenders' graves by the west wall, a
    wrecked siege cart and its spilled crates by the east breach, and a burnt-out camp of bedrolls in the south-west."""
    import random
    import scenery as S
    import spire_foot as SF
    rng = random.Random(4545)
    ax, ay, _ = m.points["apex_watchtower"]
    avoid = DG.keep_clear(m, z)

    import wilds
    block = wilds.blockers()

    def free(x, y):                                     # open ground; small walkable bits on it are cleared away
        p = (x, y, z)
        return p in m.ground and p not in m.road_tiles and (x, y) not in avoid and wilds.walkable(m, p, block)             and m.ground[p] not in (103, 351, 352, 353, 354, 355) and all(i not in (2012, 1949) for i, _a in m.items.get(p, []))

    real_put = m.put

    def put(x, y, zz, iid):
        m.clear_items(x, y, zz)
        real_put(x, y, zz, iid)

    inside = (ax - 21, ay - 38, ax + 20, ay - 4)            # the courtyard (the point is the south gate)

    def spot(cx, cy, w, h, r=14):
        for d in range(r + 1):
            for dx in range(-d, d + 1):
                for dy in range(-d, d + 1):
                    x0, y0 = cx + dx, cy + dy
                    if not (inside[0] <= x0 and x0 + w <= inside[2] and inside[1] <= y0 and y0 + h <= inside[3]):
                        continue
                    if all(free(x, y) for x in range(x0 - 1, x0 + w + 1) for y in range(y0 - 1, y0 + h + 1)):
                        return x0, y0
        return None
    done = []
    g = spot(ax - 18, ay - 30, 2, 7)                       # the graves: a row of stones on bare earth, flowers on two
    if g:
        for k in range(0, 7, 2):
            m.ground[(g[0], g[1] + k, z)] = 103
            put(g[0], g[1] + k, z, SF.STONE_BLOCK)
            if rng.random() < 0.5:
                put(g[0] + 1, g[1] + k, z, rng.choice(S.FLOWERS))
        m.sign(g[0] + 1, g[1] + 7, z, "Here lie the last watch of the tower. They held the gate for nine days.")             if free(g[0] + 1, g[1] + 7) else None
        done.append("graves")
    c = next((q for q in (spot(ax + 14, ay - 18, 5, 4), spot(ax + 12, ay - 30, 5, 4), spot(ax + 12, ay - 8, 5, 4),
                          spot(ax - 14, ay - 20, 5, 4)) if q), None)   # the siege cart, by the breach if there is room
    if c:
        put(c[0] + 2, c[1] + 1, z, 5543)
        for k in range(4):
            x, y = c[0] + rng.randint(0, 4), c[1] + rng.randint(0, 3)
            if free(x, y):
                put(x, y, z, rng.choice(SF.CRATES + [2264, 2290]))
        done.append("cart")
    f = spot(ax - 16, ay - 10, 5, 4)                        # the burnt-out camp
    if f:
        S.patch(m, f[0] + 2, f[1] + 2, 2, 2, z, "dirt", wobble=0.5)
        put(f[0] + 2, f[1] + 2, z, rng.choice(DG.DEBRIS))
        for x, y in ((f[0], f[1] + 1), (f[0] + 4, f[1] + 1), (f[0] + 1, f[1] + 3)):
            if free(x, y):
                put(x, y, z, rng.choice(SF.STRAW))
        done.append("camp")
    return done


def build(m):
    return dict(watchtower=old_watchtower(m), manor_boss=manor_boss_room(m), courtyard=courtyard(m))
