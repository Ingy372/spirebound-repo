"""Millcross as a village (roadmap MW7, map review F11): the mill gets its millpond and race, the village a green with
its well, benches and a market stall, the field a barn, every cottage a fenced garden behind it where there is room and
a front of its own (a bench, a woodpile, flower pots, a rain barrel), so no two look alike from the lane.

Nothing here moves a house, a door or the street: the cottages and their saved doors stay exactly as they are.
(Moving the cottages to face a winding lane, and the mill's wheel, need the layout itself and a sprite: open tasks.)
Its own random numbers.
"""
import random

import scenery as S
import spire_foot as SF
import outskirts as OS

WHEEL = (5423, 5424)                       # Tibia's water wheel, west and east halves
WATER = set(range(4597, 4626))


def _free(m, x, y, w, h, z, margin=1):
    for yy in range(y - margin, y + h + margin):
        for xx in range(x - margin, x + w + margin):
            p = (xx, yy, z)
            if p not in m.ground or m.ground[p] not in S.GRASS_IDS or p in m.road_tiles or p in m.house:
                return False
            if any(i not in S.SCENERY for i, _a in m.items.get(p, [])):
                return False
    return True


def _near(m, cx, cy, w, h, z, r=8):
    """The free w x h spot nearest (cx, cy) within r tiles, or None."""
    best = None
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            x, y = cx + dx - w // 2, cy + dy - h // 2
            if _free(m, x, y, w, h, z):
                d = dx * dx + dy * dy
                if best is None or d < best[0]:
                    best = (d, x, y)
    return best and best[1:]


def build(m, z=7):
    town = next(t for t in m.towns if t[1] == "Millcross")
    tx, ty, _ = town[2]
    mx, my = tx - 25, ty - 18
    rng = random.Random(7070)
    done = []
    cottages = [hid for hid, h in m.houses.items() if h.get("town") == 2]
    # the green: a well in the middle, benches round it, flowers, a shade tree, a market stall
    spot = _near(m, mx + 45, my + 8, 11, 9, z, r=10)
    if spot:
        gx, gy = spot
        for yy in range(gy, gy + 9):
            for xx in range(gx, gx + 11):
                m.items.pop((xx, yy, z), None)
        S.patch(m, gx + 5, gy + 4, 3, 3, z, "dirt", wobble=0.2)
        for xx, yy in ((gx + 5, gy + 4), (gx + 6, gy + 4), (gx + 5, gy + 5), (gx + 6, gy + 5)):
            m.ground[(xx, yy, z)] = 4526                  # plain grass under all four pieces (no edge pieces), or the well is dropped
        m.put(gx + 5, gy + 4, z, 1922)                     # the well (Map.finish adds its other pieces)
        for dx, dy in ((2, 4), (8, 4), (5, 1), (5, 7)):
            SF._place(m, gx + dx, gy + dy, z, SF.BENCH)
        for dx, dy in ((1, 1), (9, 1), (1, 7), (9, 7), (3, 2), (7, 6)):
            SF._place(m, gx + dx, gy + dy, z, rng.choice(S.FLOWERS))
        SF._place(m, gx + 10, gy + 4, z, 3619)
        S.counter(m, gx, gy + 3, 3, z, vertical=True)
        SF._place(m, gx + 1, gy + 3, z, rng.choice(SF.CRATES)); SF._place(m, gx + 1, gy + 5, z, SF.BARREL)
        m.sign(gx + 3, gy + 7, z, "Millcross green. Market on rest days; the well water is the sweetest this side of the river.")
        done.append("green")
    # the barn by the field
    spot = _near(m, mx - 2, my - 14, 9, 7, z, r=12)
    if spot:
        bx, by = spot
        m.building(bx, by, 9, 7, z, floor="wood", door_side="e", pz=False, style="timber")
        for yy in range(by + 1, by + 6):
            for xx in range(bx + 1, bx + 5):
                if rng.random() < 0.6 and not m.items.get((xx, yy, z)):
                    m.put(xx, yy, z, rng.choice(SF.STRAW))
        SF._place(m, bx + 6, by + 1, z, 5543); SF._place(m, bx + 7, by + 5, z, SF.BARREL)
        done.append("barn")
    # the millpond and its race beside the mill
    mill = None
    for b in m.buildings:
        x0, y0, w, h = b["rect"]
        if abs(x0 - (mx + 43)) <= 6 and abs(y0 - (my - 15)) <= 6:
            mill = b
    if mill:
        x0, y0, w, h = mill["rect"]
        spot = _near(m, x0 + w + 6, y0 + h // 2, 9, 7, z, r=6)
        if spot:
            px, py = spot
            S.patch(m, px + 4, py + 3, 4, 3, z, "water", wobble=0.25)
            for xx in range(x0 + w, px + 3):                      # the race: water from the pond to the mill wall
                for yy in (y0 + h // 2, y0 + h // 2 + 1):          # two wide, or the coast tidying dries it up
                    if (xx, yy, z) in m.ground and (xx, yy, z) not in m.road_tiles and not any(
                            i in SF._wall_pieces() for i, _a in m.items.get((xx, yy, z), [])):
                        m.ground[(xx, yy, z)] = m.pick("water")
                        m.items.pop((xx, yy, z), None)
            # MW7 (2026-12-21): the wheel in the race against the mill's east wall (Tibia's own water wheel, two pieces;
            # an ordinary thing keeps its Tibia look, Q85), so the mill on the water finally turns something
            wy = y0 + h // 2 + 1
            if all(m.ground.get((xx, wy, z)) in WATER and not m.items.get((xx, wy, z)) for xx in (x0 + w, x0 + w + 1)):
                m.put(x0 + w, wy, z, WHEEL[0]); m.put(x0 + w + 1, wy, z, WHEEL[1])
                done.append("wheel")
            m.sign(x0 + w, y0 + h + 1, z, "The mill of Millcross. The race turns the stones; the miller takes a tenth.") \
                if not m.items.get((x0 + w, y0 + h + 1, z)) and (x0 + w, y0 + h + 1, z) in m.ground else None
            done.append("millpond")
    # second look (2026-12-07): the empty lawn by the field becomes an orchard; a woodcutter's shed by the east road
    if orchard(m, mx + 14, my - 2, z, rng):
        done.append("orchard")
    if woodshed(m, mx + 70, my + 4, z, rng):
        done.append("woodshed")
    # gardens behind the cottages, and a front of its own for each
    done.append(f"gardens {OS.gardens(m, cottages, z, rng)}")
    fronts(m, cottages)
    done.append(f"fronts {len(cottages)}")
    return done


FRONTS = [[SF.BENCH], [2264, 2290], [316, 321], [SF.BARREL], [SF.BENCH, 316], [2264], [321, 321], [SF.BARREL, 316]]


def fronts(m, houses, start=0):
    """A front of its own for each house, either side of its door: a bench, a woodpile, flower pots, a rain barrel."""
    for k, hid in enumerate(sorted(houses)):
        h = m.houses[hid]
        ex, ey, ez = h["entry"]
        dx, dy = ex - h["door"][0], ey - h["door"][1]
        side = [(ex + dy * s_, ey + dx * s_) for s_ in (2, -2, 3, -3)]
        items = FRONTS[(k + start) % len(FRONTS)]
        for (sx, sy), iid in zip([p for p in side if (p[0], p[1], ez) in m.ground and not m.items.get((p[0], p[1], ez))
                                  and (p[0], p[1], ez) not in m.road_tiles and (p[0], p[1], ez) not in m.house], items):
            SF._place(m, sx, sy, ez, iid)


def orchard(m, cx, cy, z, rng, w=13, h=9):
    """A fenced orchard: fruit trees in rows with a gap for a gate, windfalls in the grass, a ladder against one tree."""
    spot = _near(m, cx, cy, w, h, z, r=12)
    if not spot:
        return False
    ox, oy = spot
    gate = ox + w // 2
    for xx in range(ox, ox + w):
        for yy in (oy, oy + h - 1):
            if not (yy == oy + h - 1 and xx in (gate, gate + 1)):
                m.put(xx, yy, z, 17233)
    for yy in range(oy + 1, oy + h - 1):
        for xx in (ox, ox + w - 1):
            m.put(xx, yy, z, 17232)
    for yy in range(oy + 2, oy + h - 2, 2):
        for xx in range(ox + 2, ox + w - 2, 3):
            m.put(xx, yy, z, rng.choice(S.TREES_BROAD[:3]))
    for _ in range(6):
        xx, yy = rng.randint(ox + 1, ox + w - 2), rng.randint(oy + 1, oy + h - 2)
        if not m.items.get((xx, yy, z)):
            m.put(xx, yy, z, rng.choice(S.FLOWERS))
    m.sign(gate - 1, oy + h, z, "The Millcross orchard. Windfalls are free; the rest go to the inn.")         if not m.items.get((gate - 1, oy + h, z)) and (gate - 1, oy + h, z) in m.ground else None
    return True


def woodshed(m, cx, cy, z, rng):
    """The woodcutter's shed: a small timber building, logs stacked along its wall, a chopping stump with an axe mark."""
    spot = _near(m, cx, cy, 10, 7, z, r=12)
    if not spot:
        return False
    bx, by = spot
    m.building(bx + 1, by + 1, 6, 5, z, floor="wood", door_side="s", pz=False, style="timber")
    for xx in range(bx + 2, bx + 6):
        if not m.items.get((xx, by + 2, z)):
            m.put(xx, by + 2, z, rng.choice([2264, 2290]))
    for yy in range(by + 1, by + 6):
        if not m.items.get((bx + 8, yy, z)):
            m.put(bx + 8, yy, z, rng.choice([2264, 2290]))
    m.put(bx + 8, by + 6, z, S.TREES_DEAD[0])
    return True
