"""The way down to a party cave must be seen (found with the night pictures for HL2, 2026-12-24): the hole lies at the
end of a one-wide passage cut into trees or rock (floor2_grounds._den_alcove), and a two-tile tree or rock foot standing
just south or east of it is drawn over it, so on Hornpath Ridge and Dustwind Steppe nobody could see there was one.

Run by tools/mapgen.py after Map.finish. Every big piece whose picture would lie on the hole or its passage comes off;
where it was what kept the tile shut, a solid one-tile stone or bush takes its place, so nobody walks anywhere new.
No dice are thrown: nothing else on the map moves."""
import scenery as S

DENS = ("f2_gully", "f2_ridge", "f2_steppe", "f2_canyon")
ROCK_FEET = set(range(4461, 4469))              # the two-by-two rock pieces of the edge builder
WEBS_BIG = {182, 186}
SMALL = {"f2_gully": 1822, "f2_ridge": 3681, "f2_steppe": 3681, "f2_canyon": 1772}     # a cairn, bushes, a boulder


def big():
    out = set(ROCK_FEET) | WEBS_BIG
    for k, v in vars(S).items():
        if k.startswith("TREES"):
            out |= {i for i in v if isinstance(i, int)}
    return out | {957, 3624, 3625, 3626, 3628, 3631, 3632, 3633, 3634, 9817}


def _way(m, x, y, z):
    """The passage to the way down, and the fire basin that lights it (maps/lighting.py, before the trees stand)."""
    return {(x, y - k) for k in range(4)} | {(a, b) for a in range(x - 4, x + 5) for b in range(y - 7, y + 5)
                                            if any(i == 2115 for i, _a in m.items.get((a, b, z), []))}


def _front(way):
    """The tiles whose two-tile pieces are drawn over the passage: those just east and south of it."""
    return sorted({(x + i, y + j) for x, y in way for i in (0, 1) for j in (0, 1)} - way)


def check(m):
    """Problems for the map build: a tall piece drawn over a way down or its passage."""
    tall, out = big(), []
    for gid in DENS:
        if f"den_{gid}" in m.points:
            x, y, z = m.points[f"den_{gid}"]
            way = _way(m, x, y, z)
            out += [f"cave mouths: {gid}'s way down is hidden behind the tall piece at {a},{b},{z}"
                    for a, b in _front(way) if any(i in tall for i, _a in m.items.get((a, b, z), []))]
    return out


def open_up(m):
    import wilds
    block, tall, n = wilds.blockers(), big(), 0
    for gid in DENS:
        if f"den_{gid}" not in m.points:
            continue
        x, y, z = m.points[f"den_{gid}"]
        way = _way(m, x, y, z)
        for (a, b) in _front(way):
            p = (a, b, z)
            its = m.items.get(p, [])
            rest = [t for t in its if t[0] not in tall]
            if len(rest) == len(its):
                continue
            shut = not wilds.walkable(m, p, block)
            m.items[p] = rest
            if shut and wilds.walkable(m, p, block):
                rest.append((SMALL[gid], b""))
            if not rest:
                del m.items[p]
            n += 1
    print(f"cave mouths: {n} tall pieces cleared from in front of Floor 2's four ways down")
