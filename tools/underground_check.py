"""The way-up check (night run of 2026-12-23: a tester walking Floor 1 was stuck underground at 1227,1211,8).

Every tile a player can stand on below ground (level 8 and deeper) on Floors 1 and 2 must have a walking route back to
the surface (level 7 or above). A route walks from tile to tile (the eight neighbours, as the game moves) and takes any
way between levels it meets:
  * stairs, ramps and other pieces that carry a player up on stepping onto them (items.xml "floorchange" north, south,
    east or west: arrive one level up, one tile that way);
  * holes, trapdoors and stairs down (floorchange "down": arrive one level down, beside the stairs below if any);
  * a ladder (used: one level up, south of it or the first free tile round it, as the game's moveUpstairs);
  * a rope spot (a player carries a rope: the same, used from beside it);
  * a teleport (magic forcefield with a destination);
  * a scripted room's own way out (SCRIPTED below: the Proving's swirl and its win, the arena's and the siege's send-home
    on leaving, dying and logging in), for the patch that holds the room's named point, while its script says so.
On the finished map this lists:
  TRAPPED  a patch of tiles below ground with no route up: the tile nearest its middle, its size, and the ways in
           (a hole above, stairs down) that drop a player there, so the fix goes where the player falls in;
  LANDING  a way between levels that drops a player onto a tile they cannot stand on (a wall, deep water, nothing), or
           a decoration the game treats as a hole (an insectoid hive is one) with nothing under it;
  ROPE     mud (17238), which the game counts as a rope spot (data/global.lua ropeSpots), where a rope would lift a
           player onto the level above (onto a house's roof): Map.mud_ropes turns that tile to earth.
The fix is by rule, in the builders (a cave gets its stairs from the cave builder, a decoration that is a hole to the game
is not used as decoration), never a piece placed by hand.

    python tools/underground_check.py            the whole map as tools/mapgen.py builds it (Floors 1 and 2)
    python tools/underground_check.py --plant    self-test: a sealed pocket under a hole and a stair onto a wall, caught
The map build (tools/mapgen.py) runs it and fails on any finding.
"""
import os
import re
import struct
import sys
from functools import lru_cache
from pathlib import Path

sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "maps")]

FLOORS_X = 2400          # Floors 1 and 2, as tools/wall_check.py
SURFACE = 7
STEP = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
D8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
# the game's own lists (data/global.lua ropeSpots, the ladder ids the engine gives the ladder action)
ROPE_SPOTS = {386, 421, 7762, 12202, 12936, 14238, 23363, 21965, 21966, 21967, 21968}
MUD = 17238              # on the game's rope-spot list too: our maps lay it as ground, never as a way up
# rooms whose way out is a script: (what, the script, a word it must still hold, the map points the room holds)
SCRIPTED = [
    ("the Proving", "proving.lua", "proving_skip", ("proving_arrival", "proving_pit_1_player", "proving_pit_2_player",
                                                    "proving_pit_3_player")),
    ("Elka's room", "tour.lua", "welcome_exit", ("welcome_arrival",)),
    ("the PvP arena", "arena.lua", "onLogin", ("arena_center", "arena_a", "arena_b")),
    ("the guild siege", "siege.lua", "onLogin", ("siege_throne",)),
]
SCRIPTS = Path(__file__).resolve().parent.parent / "server" / "data-spirebound" / "scripts" / "spirebound"
LADDERS = {1948, 1968, 5542, 7771, 9116, 20474, 20475, 28656, 31262}
TELEPORT = 1949
# a moveUpstairs: south of the spot first, then round it (data/libs/functions/position.lua)
UPSTAIRS_ORDER = ((0, 1), (0, -1), (1, 0), (-1, 0), (-1, 1), (1, 1), (-1, -1), (1, -1))


@lru_cache(None)
def floorchange():
    """item id -> floorchange value, from the server's items.xml (the built server's copy, as the map build has)."""
    root = Path(__file__).resolve().parent.parent
    for p in (root / ".build" / "server" / "data" / "items" / "items.xml",):
        if p.exists():
            xml = p.read_text(encoding="utf-8", errors="replace")
            break
    else:
        return {5258: "north", 413: "down", 414: "down", 369: "down", 385: "down", 469: "down"}   # mapgen's own pieces
    out = {}
    for mm in re.finditer(r'<item\s+([^>]*?)(/?)>(.*?)(?=<item\s|\Z)', xml, re.S):
        head, body = mm.group(1), ("" if mm.group(2) else mm.group(3))
        c = re.search(r'key="floorchange"\s+value="(\w+)"', body)
        if not c:
            continue
        one = re.search(r'\bid="(\d+)"', head)
        span = re.search(r'fromid="(\d+)"\s+toid="(\d+)"', head)
        ids = [int(one.group(1))] if one else (range(int(span.group(1)), int(span.group(2)) + 1) if span else [])
        for i in ids:
            out[i] = c.group(1)
    return out


def _things(m, p):
    g = m.ground.get(p)
    return ([g] if g is not None else []) + [i for i, _a in m.items.get(p, [])]


def check(m, block=None):
    import wilds
    block = wilds.blockers() if block is None else block
    fc = floorchange()

    def stand(p):
        return p in m.ground and wilds.walkable(m, p, block) and not any(fc.get(i) for i in _things(m, p))

    def change(p):
        """Where stepping onto p carries a player (or None if it does not)."""
        for i in _things(m, p):
            how = fc.get(i)
            if how in STEP:
                dx, dy = STEP[how]
                return (p[0] + dx, p[1] + dy, p[2] - 1)
            if how == "down":
                below = (p[0], p[1], p[2] + 1)
                for j in _things(m, below):          # stairs below: the game puts the player off their foot
                    if fc.get(j) in STEP:
                        dx, dy = STEP[fc[j]]
                        return (below[0] - dx, below[1] - dy, below[2])
                return below
        return None

    def upstairs(p, standable=None):
        standable = standable or stand
        x, y, z = p[0], p[1], p[2] - 1
        for dx, dy in UPSTAIRS_ORDER:
            q = (x + dx, y + dy, z)
            if standable(q):
                return q
        return None

    under = [p for p in m.ground if p[2] > SURFACE and p[0] < FLOORS_X]
    tiles = {p for p in under if stand(p)}
    links = {}                                    # standing tile -> tiles a way between levels takes it to
    found = []
    for p, g in m.ground.items():                 # mud a rope lifts a player off (onto a roof, a hill, an upstairs)
        if g == MUD and p[0] < FLOORS_X:
            up = upstairs(p, lambda q: q in m.ground and wilds.walkable(m, q, block))
            if up is not None:
                found.append(dict(rule="ROPE", at=p, item=MUD, how=f"mud is a rope spot to the game: a rope lifts a player to {up}"))
    # every way between levels that starts below ground, or drops a player below it from the surface
    starts = set(under) | {(x, y, z + 0) for (x, y, z) in m.ground if z == SURFACE and x < FLOORS_X}
    for p in starts:
        its = _things(m, p)
        dest = change(p)
        if dest is not None and (p[2] > SURFACE or dest[2] > SURFACE):
            for d in D8:                          # stepped onto from any tile beside it
                q = (p[0] + d[0], p[1] + d[1], p[2])
                if q in tiles or (p[2] <= SURFACE and q in m.ground):
                    links.setdefault(q, set())
            via = next(i for i in its if fc.get(i))
            if not stand(dest) and not (dest[2] <= SURFACE and dest in m.ground):
                found.append(dict(rule="LANDING", at=p, item=via, how=f"leads to {dest}, where nobody can stand"))
            else:
                for d in D8:
                    q = (p[0] + d[0], p[1] + d[1], p[2])
                    if q in tiles:
                        links.setdefault(q, set()).add(dest)
                m.__dict__.setdefault("_ug_drops", {}).setdefault(dest, []).append((p, via))
        if p[2] <= SURFACE:
            continue
        if any(i in LADDERS for i in its) or any(i in ROPE_SPOTS for i in its):
            via = next(i for i in its if i in LADDERS or i in ROPE_SPOTS)
            up = upstairs(p)
            if up is None:
                found.append(dict(rule="LANDING", at=p, item=via, how="climbs to a level with no free tile round it"))
            else:
                for d in ((0, 0),) + D8:
                    q = (p[0] + d[0], p[1] + d[1], p[2])
                    if q in tiles:
                        links.setdefault(q, set()).add(up)
        for i, attrs in m.items.get(p, []):
            if i == TELEPORT and attrs and attrs[:1] == bytes([8]):
                dest = struct.unpack("<HHB", attrs[1:6])
                for d in D8:
                    q = (p[0] + d[0], p[1] + d[1], p[2])
                    if q in tiles:
                        links.setdefault(q, set()).add(tuple(dest))
    # patches of tiles a player walks between, then which patches reach the surface
    patch, order = {}, []
    for t in sorted(tiles):
        if t in patch:
            continue
        n = len(order)
        order.append([t])
        patch[t] = n
        todo = [t]
        while todo:
            x, y, z = todo.pop()
            for dx, dy in D8:
                q = (x + dx, y + dy, z)
                if q in tiles and q not in patch:
                    patch[q] = n
                    order[n].append(q)
                    todo.append(q)
    out = {n: set() for n in range(len(order))}
    up = set()
    for a, bs in links.items():
        if a not in patch:
            continue
        for b in bs:
            if b[2] <= SURFACE:
                up.add(patch[a])
            elif b in patch:
                out[patch[a]].add(patch[b])
    good = set(up)
    for what, script, word, names in SCRIPTED:
        held = [patch[tuple(m.points[n])] for n in names if tuple(m.points.get(n, ())) in patch]
        path = SCRIPTS / script
        if held and not (path.exists() and word in path.read_text(encoding="utf-8", errors="replace")):
            found.append(dict(rule="TRAPPED", at=tuple(m.points[names[0]]), item=0,
                              how=f"{what}: its way out ({script}, {word}) is gone"))
            continue
        good.update(held)
    changed = True
    while changed:
        changed = False
        for n in range(len(order)):
            if n not in good and out[n] & good:
                good.add(n)
                changed = True
    drops = m.__dict__.pop("_ug_drops", {})
    for n, ts in enumerate(order):
        if n in good:
            continue
        cx = sum(t[0] for t in ts) / len(ts)
        cy = sum(t[1] for t in ts) / len(ts)
        mid = min(ts, key=lambda t: ((t[0] - cx) ** 2 + (t[1] - cy) ** 2, t))
        ins = sorted({src for t in ts for src, _v in drops.get(t, [])})
        how = f"{len(ts)} tiles with no way up"
        if ins:
            how += "; dropped in from " + ", ".join(map(str, ins[:4])) + (" ..." if len(ins) > 4 else "")
        found.append(dict(rule="TRAPPED", at=mid, item=0, how=how, tiles=ts, ins=ins))
    return found


def counts(found):
    out = {"TRAPPED": 0, "LANDING": 0, "ROPE": 0}
    for f in found:
        out[f["rule"]] += 1
    return out


def describe(f):
    x, y, z = f["at"]
    return f"{f['rule']:<8} {x},{y},{z}" + (f" item {f['item']}" if f["item"] else "") + f": {f['how']}"


def _plant(m):
    """A sealed pocket under a hole, and a stair up onto a wall, in the empty corner of Floor 1's level 9 (no cave
    there), after the map is finished, so nothing else the build does touches them."""
    x0, y0, z = 1380, 1380, 9
    for y in range(y0, y0 + 6):
        for x in range(x0, x0 + 12):
            m.ground.pop((x, y, z), None)
            m.items.pop((x, y, z), None)
            m.ground.pop((x, y, z - 1), None)
            m.items.pop((x, y, z - 1), None)
    for y in range(y0 + 1, y0 + 4):                   # TRAPPED: a 3x3 room with a hole above it and no way out
        for x in range(x0 + 1, x0 + 4):
            m.ground[(x, y, z)] = 351
    m.ground[(x0 + 2, y0 + 2, z - 1)] = 351           # the level above: a scrap of floor with the hole in it
    m.ground[(x0 + 3, y0 + 2, z - 1)] = 385
    for y in range(y0 + 1, y0 + 4):                   # LANDING: stairs up in a second room, nothing above them
        for x in range(x0 + 7, x0 + 10):
            m.ground[(x, y, z)] = 351
    m.put(x0 + 8, y0 + 2, z, 5258)
    m.ground[(x0 + 11, y0 + 4, z)] = MUD              # ROPE: mud under a scrap of floor on the level above
    m.ground[(x0 + 11, y0 + 5, z - 1)] = 351
    return x0, y0, z


def main(argv):
    import finished_check as FC
    m = FC.build_world()
    m.finish()
    if "--plant" in argv:
        x0, y0, z = _plant(m)
        got = counts([f for f in check(m) if f["at"][2] in (z, z - 1) and x0 <= f["at"][0] < x0 + 12
                      and y0 <= f["at"][1] < y0 + 6])
        missing = [k for k, v in got.items() if not v]
        if missing:
            sys.exit("FAIL: the planted faults were not all caught: " + ", ".join(missing))
        print("plant test: every planted fault caught:", ", ".join(f"{k} {v}" for k, v in got.items()))
        return
    found = check(m)
    print("way-up check: " + ", ".join(f"{v} {k.lower()}" for k, v in counts(found).items()))
    for f in found:
        print("  " + describe(f))
    if "--strict" in argv and found:
        sys.exit("FAIL: places below ground with no way up")


if __name__ == "__main__":
    main(sys.argv[1:])
