"""The half-object check (Jay, 2026-12-22, on the Hunters' Hall and the inn's rented rooms: "there are two broken
counter tops visible in this image"; "same thing for the second image. broken counter tops").

Furniture made of several pieces must stand whole. On the finished map this lists:
  PART     a piece of a multi-piece object (a bench, a bed, a 2x2 rock, a stall: tools/object_parts.json) without the
           other pieces it is always seen with;
  TABLE    a piece of the pale built-up table (Tibia's "table", 2322 to 2331) whose shape does not fit its neighbours:
           alone (where a desk was meant: a real one-tile table goes there), or a run without its end pieces;
  COUNTER  a counter section (2317, 2318, 2320, 2321) standing alone, with no counter beside it.
The build repairs what it can by rule (Map.complete_objects, Map.table_runs); builders lay tables with
scenery.table() (a whole run) or scenery.desk() (a one-tile table), never a loose piece.

    python tools/half_check.py            the whole map as tools/mapgen.py builds it (Floors 1 and 2)
    python tools/half_check.py --plant    self-test: one fault of each kind planted, each must be caught
The map build (tools/mapgen.py) runs it and fails on any finding.
"""
import json
import os
import sys
from pathlib import Path

sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "maps")]

from mapgen import Map  # noqa: E402

FLOORS_X = 2400          # Floors 1 and 2, as tools/wall_check.py


def _parts():
    path = Path(__file__).resolve().parent / "object_parts.json"
    return {int(k): v for k, v in json.loads(path.read_text())["parts"].items()}


def check(m):
    parts = _parts()
    table = set(Map.TABLE_PIECES.values())
    want = {v: k for k, v in Map.TABLE_PIECES.items()}
    tfam = table | Map.TABLE_JOINERS
    ids = {}
    for p, its in m.items.items():
        if p[0] < FLOORS_X and its:
            ids[p] = {i for i, _a in its}

    def has(p, fam):
        return bool(ids.get(p, set()) & fam)
    found = []
    for (x, y, z), here in sorted(ids.items()):
        for iid in sorted(here):
            if iid in parts:
                miss = [(dx, dy, piece) for dx, dy, piece in parts[iid] if piece not in ids.get((x + dx, y + dy, z), ())]
                if miss:
                    found.append(dict(rule="PART", at=(x, y, z), item=iid, how=f"missing piece {miss[0][2]} at "
                                                                                 f"{x + miss[0][0]},{y + miss[0][1]}"))
            if iid in table:
                nb = "".join(d for d, q in (("N", (x, y - 1, z)), ("E", (x + 1, y, z)), ("S", (x, y + 1, z)),
                                            ("W", (x - 1, y, z))) if has(q, tfam))
                if len(nb) <= 2 and nb != want[iid]:
                    found.append(dict(rule="TABLE", at=(x, y, z), item=iid,
                                      how="a table piece on its own" if not nb else
                                      f"a table piece shaped for {want[iid]} with table at {nb}"))
            if iid in Map.COUNTERS:
                if not any(has(q, Map.COUNTERS) for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z))):
                    found.append(dict(rule="COUNTER", at=(x, y, z), item=iid, how="a counter section on its own"))
    return found


def counts(found):
    out = {"PART": 0, "TABLE": 0, "COUNTER": 0}
    for f in found:
        out[f["rule"]] += 1
    return out


def describe(f):
    x, y, z = f["at"]
    return f"{f['rule']:<7} {x},{y},{z} item {f['item']}: {f['how']}"


def _plant(m):
    """One fault of each kind on the planted corner of Floor 1's level 3 (as tools/wall_check.py), after the map is
    finished, so the build's own repairs do not touch them."""
    x0, y0, z = 1380, 1400, 3
    for y in range(y0, y0 + 6):
        for x in range(x0, x0 + 12):
            m.ground[(x, y, z)] = 4526
            m.items.pop((x, y, z), None)
    m.put(x0 + 1, y0 + 1, z, 2322)                    # TABLE: the lone counter top Jay saw by a chair
    m.put(x0 + 4, y0 + 1, z, 2326)                    # TABLE: a run with no east end
    m.put(x0 + 5, y0 + 1, z, 2323)
    m.put(x0 + 8, y0 + 1, z, 2317)                    # COUNTER: a counter section alone
    m.put(x0 + 1, y0 + 4, z, 2370)                    # PART: half a bench
    return x0, y0, z


def main(argv):
    import finished_check as FC
    m = FC.build_world()
    m.finish()
    if "--plant" in argv:
        x0, y0, z = _plant(m)
        got = counts([f for f in check(m) if f["at"][2] == z and x0 <= f["at"][0] < x0 + 12 and y0 <= f["at"][1] < y0 + 6])
        missing = [k for k, v in got.items() if not v]
        if missing:
            sys.exit("FAIL: the planted faults were not all caught: " + ", ".join(missing))
        print("plant test: every planted fault caught:", ", ".join(f"{k} {v}" for k, v in got.items()))
        return
    found = check(m)
    print("half-object check: " + ", ".join(f"{v} {k.lower()}" for k, v in counts(found).items()))
    for f in found:
        print("  " + describe(f))
    if "--strict" in argv and found:
        sys.exit("FAIL: half objects on the map")


if __name__ == "__main__":
    main(sys.argv[1:])
