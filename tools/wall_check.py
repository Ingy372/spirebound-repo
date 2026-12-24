"""The wall check (Jay, 2026-12-22, after walking the map: "there are still a few areas that i was able to see that had a
tile that didnt match, or edges that that dont belong").

Every rectangle of wall the build lays goes through Map.walls, which records it with the gaps meant to be open
(doorways, archways: Map.wall_runs). On the finished map this lists:
  FLOOR   a floor tile showing outside the walls: a tile of the top row or left column (which stand on the outside
          ground, CLAUDE.md wall rules) that carries the building's floor while the ground beside it outside does not
          (the top-right corner square of floor Jay saw by the room of golden statues);
  GAP     a tile of a wall run with no wall, door or window on it that was not left open on purpose (the dirt floor
          showing through a one-tile gap);
  MEET    two wall families meeting with no join: an outside tile boxed in a corner between the walls of two
          families (the grass square between the plaster wall's end and the grey stone wall), or two families' wall
          pieces side by side on one line;
  SHAPE   a wall piece whose shape does not fit its neighbours by the rules Map.autowall and Map.walls follow (an end
          or a beam against open ground);
  JOIN    a wall run (a room's partition, an upper storey's rooms, on every level) ending against another wall without
          the joining piece: the open corners, stopped-short walls and wall ends hanging in a doorway Jay saw in the
          inn's rented rooms (Map.join_piece, which Map.wall_joins applies in every build).

    python tools/wall_check.py            the whole map as tools/mapgen.py builds it (every floor)
    python tools/wall_check.py --plant    self-test: one fault of each kind planted, each must be caught
The map build (tools/mapgen.py) runs it and fails on any finding.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "maps")]

from mapgen import FAMILIES, ROOF_IDS, WALL_EDGE  # noqa: E402

UPSTAIRS_FLOORS = {405, 406, 407, 408, 409, 424, 425, 426}

FLOORS_X = 2400          # Floors 1 and 2 (x below 2400); Floors 3 to 10 are placeholder layouts until Jay opens them

KINDS = ("v", "h", "pole", "corner", "wh", "wv", "door_h", "door_v")
HLIKE, VLIKE = {"h", "wh", "door_h"}, {"v", "wv", "door_v"}


def piece_table(extra=None):
    """item id -> (family, kind) for every family piece; extra (family, kind) pairs for other doors of a family."""
    out = {}
    for fam, f in FAMILIES.items():
        for k in KINDS:
            if f.get(k):
                out.setdefault(f[k], (fam, k))
    for iid, fk in (extra or {}).items():
        out.setdefault(iid, fk)
    return out


# the families' other doors (shut, locked) and anything else that stands in a wall run as part of it
EXTRA = {
    1640: ("timber", "door_h"), 1638: ("timber", "door_v"),        # timber doors, shut
}


def _piece(m, p, table):
    for iid, _a in m.items.get(p, []):
        if iid in table:
            return table[iid]
    return None


def _any_wall(m, p, table):
    return _piece(m, p, table) is not None


def check(m, extra=None):
    table = piece_table(dict(EXTRA, **(extra or {})))
    found = []
    seen = set()
    runs = getattr(m, "wall_runs", [])
    walls = {}                                       # every family wall piece on the map
    for p in m.items:
        if p[0] >= FLOORS_X:
            continue
        k = _piece(m, p, table)
        if k:
            walls[p] = k
    rects = {}                                       # every tile inside or on the walls of a building, by level
    inside = set()
    for x0, y0, w, h, z, _s, _g in runs:
        for x in range(x0, x0 + w):
            for y in range(y0, y0 + h):
                rects.setdefault((x, y, z), 0)
                rects[(x, y, z)] += 1
                if x0 < x < x0 + w - 1 and y0 < y < y0 + h - 1:
                    inside.add((x, y, z))

    def outdoors(p):
        return p in m.ground and p not in rects and p not in walls

    built = {(tuple(b["rect"]), b["z"]) for b in getattr(m, "buildings", [])}
    for x0, y0, w, h, z, style, gaps in runs:
        if x0 >= FLOORS_X:
            continue
        house = ((x0, y0, w, h), z) in built         # GAP: buildings only (walled grounds and ruins are broken on purpose)
        x1, y1 = x0 + w - 1, y0 + h - 1
        if house and w <= 16 and h <= 16:            # a one-tile doorway of a small building left as a bare hole
            for gx, gy in gaps:
                p = (gx, gy, z)
                if any((gx + a, gy + b) in gaps for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    continue
                if p in m.ground and not m.items.get(p) and ("GAP", p) not in seen:
                    seen.add(("GAP", p))
                    found.append(dict(rule="GAP", at=p, style=style, rect=(x0, y0, w, h), how="doorway with no door"))
        floor = m.ground.get((x0 + w // 2, y0 + h // 2, z))
        # GAP: a tile of the run with no wall, door or window, open to the outside, not left open on purpose
        sides = [((x, y0), (0, -1)) for x in range(x0 + 1, x1)] + [((x, y1), (0, 1)) for x in range(x0 + 1, x1)]
        sides += [((x0, y), (-1, 0)) for y in range(y0 + 1, y1)] + [((x1, y), (1, 0)) for y in range(y0 + 1, y1)]
        for (x, y), (dx, dy) in sides:
            p = (x, y, z)
            if not house or (x, y) in gaps or p not in m.ground or p in walls or p in inside or m.items.get(p):
                continue
            if rects.get(p, 0) > 1:                  # shared with another building's rectangle: rooms opened together
                continue
            if outdoors((x + dx, y + dy, z)) and (x - dx, y - dy, z) in inside:
                if ("GAP", p) not in seen:
                    seen.add(("GAP", p))
                    found.append(dict(rule="GAP", at=p, style=style, rect=(x0, y0, w, h)))
        # FLOOR: the top row and left column stand on the outside ground; the building's floor there with other
        # ground outside shows as a square of floor past the walls (worst at the top-right corner)
        near_gap = {(gx + a, gy + b) for gx, gy in gaps for a in (-1, 0, 1) for b in (-1, 0, 1)}
        for (x, y), (ox, oy) in WALL_EDGE(x0, y0, x1, y1):
            p, o = (x, y, z), (ox, oy, z)
            if (x, y) in near_gap or p not in m.ground or floor is None or not outdoors(o) or p in m.house:
                continue
            if m.ground[p] == floor and m.ground[o] != floor and ("FLOOR", p) not in seen:
                seen.add(("FLOOR", p))
                found.append(dict(rule="FLOOR", at=p, style=style, rect=(x0, y0, w, h)))
    # GAP: an upstairs room open to a roof: a lower wing's roof laid over the taller wing's wall (Fleecegate and a house
    # on Floor 1 lost a wall so, 2026-12-23). Read off the map itself, so plans drawn by hand count too.
    for (x, y, z), g in m.ground.items():
        if z >= 7 or x >= FLOORS_X or g not in UPSTAIRS_FLOORS:
            continue
        for p in ((x, y - 1, z), (x - 1, y, z)):
            if m.ground.get(p) in ROOF_IDS and p not in walls and ("GAP", p) not in seen:
                seen.add(("GAP", p))
                found.append(dict(rule="GAP", at=p, style="roof", rect=(x, y, 1, 1), how="a roof where the wall belongs"))
    # SHAPE: a piece whose shape does not fit its neighbours (a post inside a run, a horizontal piece in a
    # vertical run or the other way round, an L corner with nothing to join)
    for (x, y, z), (fam, kind) in walls.items():
        n, e, s, wst = ((x, y - 1, z) in walls, (x + 1, y, z) in walls, (x, y + 1, z) in walls, (x - 1, y, z) in walls)
        bad = None
        if kind == "pole" and ((n and s and not (e or wst)) or (e and wst and not (n or s))):
            bad = "a post in the middle of a run"
        elif kind in HLIKE and (n or s) and not (e or wst):
            bad = "a horizontal piece in a vertical run"
        elif kind in VLIKE and (e or wst) and not (n or s):
            bad = "a vertical piece in a horizontal run"
        elif kind == "corner" and not (n or wst):
            bad = "an L corner with nothing to join"
        if bad:
            found.append(dict(rule="SHAPE", at=(x, y, z), style=fam, have=kind, want=bad))
    # JOIN: where one run ends against another, the piece there joins them (every level, partitions included)
    import mapgen
    for (x, y, z), (fam, kind) in walls.items():
        want = mapgen.Map.join_piece(kind, walls.get((x, y - 1, z)), walls.get((x - 1, y, z)))
        if want and FAMILIES[fam].get(want):
            found.append(dict(rule="JOIN", at=(x, y, z), style=fam, have=kind,
                              want=f"a run ends against it: wants the {'L corner' if want == 'corner' else want + ' piece'}"))
    # MEET: two families meeting with no join: one straight run that changes family part way, or a tile of outside
    # ground boxed in on three sides by the walls of two families (the grass square Jay saw between the plaster wall's
    # end and the grey stone wall)
    RUN = {"h": HLIKE, "v": VLIKE}
    for (x, y, z), (fam, kind) in walls.items():
        for dx, dy, line in ((1, 0, RUN["h"]), (0, 1, RUN["v"])):
            q = (x + dx, y + dy, z)
            if q in walls and walls[q][0] != fam and kind in line and walls[q][1] in line:
                found.append(dict(rule="MEET", at=(x, y, z), style=fam, other=walls[q][0], how="one run changes family"))
    import mapgen
    fam_at = {p: k[0] for p, k in walls.items()}
    cand = {(x + a, y + b, z) for (x, y, z) in walls for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    for p in sorted(cand):
        if outdoors(p) and not m.items.get(p):
            fam = mapgen.Map.pocket_family(m, p, fam_at, outdoors)
            if fam:
                ring = {fam_at[q] for q in ((p[0] - 1, p[1], p[2]), (p[0] + 1, p[1], p[2]), (p[0], p[1] - 1, p[2]),
                                            (p[0], p[1] + 1, p[2])) if q in fam_at}
                found.append(dict(rule="MEET", at=p, style="/".join(sorted(ring)),
                                  how="a square of ground boxed in between two kinds of wall"))
    return found


def describe(f):
    x, y, z = f["at"]
    if f["rule"] in ("SHAPE", "JOIN"):
        return f"{f['rule']:<6} {x},{y},{z} {f['style']} {f['have']}: {f['want']}"
    if f["rule"] == "MEET":
        return f"MEET   {x},{y},{z} {f['style']}" + (f" and {f['other']}" if f.get("other") else "") + f" ({f['how']})"
    return f"{f['rule']:<6} {x},{y},{z} {f['style']} wall of the building at {f['rect']}" + (f" ({f['how']})" if f.get("how") else "")


def counts(found):
    out = {"FLOOR": 0, "GAP": 0, "MEET": 0, "SHAPE": 0, "JOIN": 0}
    for f in found:
        out[f["rule"]] += 1
    return out


def _plant(m):
    """One fault of each kind beside two test buildings in the far corner of Floor 1's level 3, built by
    Map.building after the map is finished (so the build's own repairs do not touch them)."""
    x0, y0, z = 1380, 1380, 3
    for y in range(y0 - 3, y0 + 12):
        for x in range(x0 - 3, x0 + 18):
            m.ground[(x, y, z)] = 4526                  # grass
            m.items.pop((x, y, z), None)
    m.building(x0, y0, 8, 6, z, floor="wood", door_side="s", style="timber", doors=True)
    m.building(x0 + 9, y0, 5, 6, z, floor="wood", door_side="s", style="stone", doors=True)
    m.ground[(x0 + 7, y0, z)] = m.ground[(x0 + 3, y0 + 3, z)]          # FLOOR: the top-right corner on the floor
    m.items.pop((x0 + 2, y0 + 5, z), None)                             # GAP: a piece taken out of the bottom row
    m.put(x0 + 8, y0, z, FAMILIES["stone"]["h"])                        # MEET: a piece closing the alley between them
    m.items[(x0 + 10, y0 + 5, z)] = [(FAMILIES["stone"]["pole"], b"")]  # SHAPE: a post in the middle of a run
    m.autowall([(x0 + 1 + i, y0 + 3) for i in range(6)], z, "timber")   # JOIN: a room's partition laid after the
                                                                        # build's own repairs, its east end meeting
                                                                        # the outer wall with no joining piece


def main(argv):
    import finished_check as FC
    m = FC.build_world()
    if "--plant" in argv:
        _plant(m)
        got = counts([f for f in check(m) if f["at"][2] == 3 and f["at"][0] >= 1376 and f["at"][1] >= 1376])
        before = counts([f for f in check(m) if f["at"][2] != 3])
        if any(before.values()):
            print("(the map itself has wall faults too: " + ", ".join(f"{k} {v}" for k, v in before.items()) + ")")
        missing = [k for k, v in got.items() if not v]
        if missing:
            sys.exit("FAIL: the planted faults were not all caught: " + ", ".join(missing))
        print("plant test: every planted fault caught:", ", ".join(f"{k} {v}" for k, v in got.items()))
        return
    found = check(m)
    c = counts(found)
    print("wall check: " + ", ".join(f"{v} {k.lower()}" for k, v in c.items()))
    for f in found:
        print("  " + describe(f))
    if "--strict" in argv and found:
        sys.exit("FAIL: wall faults on the map")


if __name__ == "__main__":
    main(sys.argv[1:])
