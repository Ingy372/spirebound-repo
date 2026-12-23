"""Garden planters in the better houses (roadmap HB6b; Jay, 2026-12-23, Q186: "not every house has to have a garden.
that will add another layer of 'luxury' to some homes").

!garden (server lib/spirebound/garden.lua, PLANTERS by tier) counts the planters by the house's tier; this puts the
same number where the owner can see them, on the house's own tiles. The two manors grow theirs in the roof garden (a
patch of earth with a herb bush on the grass beds, walk-over); every other house has potted plants against an inside
wall of its ground floor, never by a door and never where one would cut a room off from the door (checked by walking).
Plain houses, plain mansions, guest houses and inn rooms have none. Run by Map.finish (tools/mapgen.py) before the
ground edges, so the grass spills over a manor's earth patches. Its own random numbers: nothing else moves.
"""
import random

# house id: planters (garden.lua PLANTERS: manor 4, grand estate 4, town estate 3, garden estate 2, grand gold mansion 2)
PLANTERS = {
    99: 4, 41: 4, 39: 3, 42: 3, 38: 2, 40: 2, 43: 2, 6: 2,               # Floor 1
    229: 4, 220: 4, 222: 3, 225: 3, 221: 2, 223: 2, 224: 2, 227: 2,      # Floor 2
}
ROOF = {99: 4, 229: 4}                                                    # the manors: in the roof garden, level 4
POTS = [30621, 30622]                                                     # potted plants (fixed, they block)
HERBS = [9228, 25783]                                                     # blood herb, raven herb bush (fixed, walk-over)
EARTH = 280
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _reach(m, start, tiles, block):
    seen, todo = {start}, [start]
    while todo:
        x, y, z = todo.pop()
        for a, b in D4:
            q = (x + a, y + b, z)
            if q in tiles and q not in seen and _free(m, q, block):
                seen.add(q)
                todo.append(q)
    return seen


def _free(m, p, block):
    return m.ground.get(p) not in block and not any(i in block for i, _a in m.items.get(p, []))


def _wall(m, p, wall_ids):
    its = m.items.get(p, [])
    return bool(its) and all(i in wall_ids for i, _a in its)


def apply(m):
    """Place every house's planters. Returns {house id: planters placed}."""
    import wilds
    block = wilds.blockers()
    from mapgen import ID, WALL_IDS
    grass, wall_ids = set(ID["grass"]), set(WALL_IDS)
    by_house = {}
    for p, hid in m.house.items():
        if hid in PLANTERS:
            by_house.setdefault(hid, set()).add(p)
    done, spots = {}, {}
    for hid, n in sorted(PLANTERS.items()):
        if hid not in m.houses or hid not in by_house:
            continue
        rng = random.Random(hid * 7919)
        placed = 0
        if hid in ROOF:
            z = ROOF[hid]
            beds = sorted(p for p in by_house[hid] if p[2] == z and m.ground.get(p) in grass and not m.items.get(p))
            for p in rng.sample(beds, min(n, len(beds))):
                m.ground[p] = EARTH
                m.put(p[0], p[1], z, rng.choice(HERBS))
                placed += 1
            done[hid] = placed
            continue
        door = m.houses[hid]["door"]
        entry = m.houses[hid]["entry"]
        z = entry[2]
        tiles = {p for p in by_house[hid] if p[2] == z}
        inside = _reach(m, entry, tiles, block)
        near_door = {(door[0] + a, door[1] + b, z) for a in range(-2, 3) for b in range(-2, 3)}
        cands = []
        for p in sorted(inside):
            if p in near_door or p == entry or m.items.get(p):
                continue
            near = [(p[0] + a, p[1] + b, z) for a, b in D4]
            walls = [q for q in near if q not in tiles or _wall(m, q, wall_ids)]
            furniture = [q for q in near if q in tiles and not _wall(m, q, wall_ids) and m.items.get(q)]
            if walls and not furniture:                                 # against a wall, never in front of a bed or chest
                cands.append(p)
        rng.shuffle(cands)
        for p in cands + cands:                     # spread 3 apart; a small house a second pass at 2 apart
            if placed == n:
                break
            gap = 3 if placed < n and p not in spots.get(("tried", hid), set()) else 2
            spots.setdefault(("tried", hid), set()).add(p)
            if m.items.get(p) or any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < gap for q in spots.get(hid, [])):
                continue
            m.put(p[0], p[1], z, rng.choice(POTS))
            if len(_reach(m, entry, tiles, block)) != len(inside) - 1:     # it cut something off: take it back
                m.items[p] = [t for t in m.items[p] if t[0] not in POTS]
                continue
            inside.discard(p)
            spots.setdefault(hid, []).append(p)
            placed += 1
        done[hid] = placed
    m.house_planters = {h: v for h, v in spots.items() if not isinstance(h, tuple)}
    return done
