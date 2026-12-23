#!/usr/bin/env python3
"""Learns how Canary's hand-made map dresses natural cave walls, and writes tools/cave_dressing.json.

Jay, 2026-12-23, on the caves: "the tile needs to look different so it stands out from the others ... we dont want every
dungeon looking the same". maps/cave_grounds.py gives each cave a floor of its own and dresses its dirt walls with the
overlay pieces the hand-made map lays on them: moss, slime, small branches (roots) and fallen debris. Each overlay fits
only some wall pieces (a mossy wall drawn for a north-facing wall looks wrong on a west-facing one), so this counts, for
every overlay, which dirt-wall pieces it sits on in Canary's map, and keeps the pieces it is really drawn for.

Reads .local/scratch/ref/canary.pkl (grounds and items of Canary's map, unpacked on Jay's PC; never committed).
Run: python tools/learn_cave_dressing.py
"""
import collections
import json
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "maps"))
import dungeon as DG  # noqa: E402

WALLS = set(DG.CAVE_STRAIGHT.values()) | set(DG.CAVE_INNER.values()) | set(DG.CAVE_OUTER.values())
FAMILIES = {                                   # overlay pieces by kind (names from Canary's item list)
    "moss": [5556, 5557, 5558, 5559, 2726, 2730],     # mossy wall
    "slime": [5562, 5563],                            # slimy wall
    "roots": [5560, 5561],                            # small branches
    "debris": list(range(6476, 6484)),                # debris fallen against the wall
}
SHARE = 0.10                                   # a wall piece that carries under a tenth of an overlay's uses is a stray


def learn(items):
    out = {}
    for fam, ids in FAMILIES.items():
        table = collections.defaultdict(list)
        for oid in ids:
            on = collections.Counter(w for v in items.values() if oid in v for w in v if w in WALLS)
            total = sum(on.values())
            for w, n in on.items():
                if total and n >= SHARE * total and n >= 5:
                    table[str(w)].append(oid)
        out[fam] = {w: sorted(v) for w, v in sorted(table.items())}
    return out


def main():
    src = ROOT / ".local/scratch/ref/canary.pkl"
    _ground, items = pickle.load(open(src, "rb"))
    sets = learn(items)
    sets = {"_about": "overlay pieces Canary's map lays on each dirt-wall piece (tools/learn_cave_dressing.py)", **sets}
    path = ROOT / "tools" / "cave_dressing.json"
    path.write_text(json.dumps(sets, indent=1) + "\n", encoding="utf-8", newline="\n")
    for fam, t in sets.items():
        if fam != "_about":
            print(fam, t)


if __name__ == "__main__":
    main()
