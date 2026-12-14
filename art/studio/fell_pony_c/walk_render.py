#!/usr/bin/env python3
"""The Fell Pony's renders for every frame: standing and the eight walk frames, east and west, through the camera
Jay picked (lift C, turn T) with the ladder body (art/workbench/ladder/fell_pony_stocky.json).

    python art/studio/fell_pony_c/walk_render.py      Blender renders, then bakes renders/<view>_<frame>.png here

Frame 0 is the standing pose (the turn's half-stride stance); frames 1 to 8 are the model's own walk, whose stride,
lift and bob were set from Tibia's horse (angles and timing only). Every frame of a view is baked at the standing
frame's place on the canvas, so the bob and the reach of the stride are kept. Raw renders stay under .local.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import camera as cam          # noqa: E402
import partmatch as pm        # noqa: E402

MODEL, FRAMES = "fell_pony", 8
SN_TURN = 30
# The walk frames in which Tibia's horse shows a third leg and ours had the far foreleg exactly behind the near one
# (`construct.py legs`): the far forefoot set a little forward or back (tiles) in that view so it shows too.
FAR_FEET = {1: {"E": [0.14, 0.0]}, 8: {"E": [0.14, 0.0]}, 7: {"W": [0.08, 0.0]}}
RAW = ROOT / ".local" / "review" / "tools" / "camera" / "ladder" / MODEL / "walk_raw"
BODY = ROOT / "art" / "workbench" / "ladder" / "fell_pony_stocky.json"


def main():
    c = json.loads((ROOT / "art" / "workbench" / "cameras" / "horse.json").read_text(encoding="utf-8"))
    turn = c["turn"]
    base = {"like": "C", "kind": "tilt", "elevation": 55, "turn": turn["degrees"], "dirs": ["E", "W"]}
    # East standing (F0) is the approved frame's body, rung C, untouched. The east walk (CE) and every west frame (CW,
    # rungs W0 to W8) stand lower on shorter legs with almost no bob; west also carries its head and neck lower.
    east, west = dict(base, dirs=["E"]), dict(base, dirs=["W"], like="CW")
    rungs = [dict(east, like="CE0", rung="F0", stagger=turn["stagger"]), dict(west, rung="W0", stagger=turn["stagger"])]
    for i in range(FRAMES):
        ff = {"far_feet": FAR_FEET[i + 1]} if i + 1 in FAR_FEET else {}
        rungs += [dict(east, like="CE", rung=f"F{i + 1}", t=i / FRAMES, **ff), dict(west, rung=f"W{i + 1}", t=i / FRAMES, **ff)]
    # south and north from their own renders through the same lift as east and west (55 degrees down), the pony turned
    # 30 degrees so a flank shows and the legs come down under the body. The diagonal turn of east left the legs
    # straight out sideways ("a pony lying on its side"), and so does the slanted rule (tried: Tibia's own south
    # horse hides it with short tucked legs).
    for letter, d, turn_sn in (("G", "S", SN_TURN), ("H", "N", -SN_TURN)):
        sn = {"like": "SN" if d == "S" else "NN", "kind": "tilt", "elevation": 55, "turn_sn": turn_sn, "dirs": [d]}
        rungs += [dict(sn, rung=f"{letter}0")] + [dict(sn, rung=f"{letter}{i + 1}", t=i / FRAMES) for i in range(FRAMES)]
    if "--bake-only" not in sys.argv:
        cam.run_ladder_renders(MODEL, RAW, rungs, BODY)
    meta = json.loads((RAW / "meta.json").read_text(encoding="utf-8"))
    out = HERE / "renders"
    out.mkdir(exist_ok=True)
    for d in "EWSN":
        R = {"E": "F", "W": "W", "S": "G", "N": "H"}[d]
        raws = [(np.array(Image.open(RAW / f"{R}{i}_{d}_id.png")), np.array(Image.open(RAW / f"{R}{i}_{d}_normal.png")),
                 meta["rungs"][f"{R}{i}"]["linear"]) for i in range(FRAMES + 1)]
        pm.bake_arrays(*raws[0], meta["supersample"])
        home = pm.bake_arrays.placed                      # the standing frame against the bottom-right, as always
        best = None
        for dy, dx in sorted(((dy, dx) for dy in range(-3, 4) for dx in range(-4, 5)), key=lambda v: abs(v[0]) + abs(v[1])):
            place = (home[0] + dy, home[1] + dx)          # the nearest place where no walk frame leaves the canvas
            off = 0
            for r in raws:
                pm.bake_arrays(*r, meta["supersample"], place)
                off += pm.bake_arrays.clipped
            if best is None or off < best[0]:
                best = (off, place)
            if not off or d == "E":                       # east never moves: its standing frame is the approved one
                break
        off, place = best                                 # (when nothing fits whole: the place that loses least)
        for i, r in enumerate(raws):
            part, light, top = pm.bake_arrays(*r, meta["supersample"], place)
            Image.fromarray(pm.encode(part, light, top)).save(out / f"{d}_{i}.png")
        print(f"{d}: {FRAMES + 1} frames baked, moved {place[0] - home[0]} rows and {place[1] - home[1]} columns from the "
              f"standing frame's own place; {off} px off the canvas")
    (out / "legend.json").write_bytes((json.dumps({"model": MODEL, "parts": meta["parts"], "frames": FRAMES,
                                                   "how": "as art/workbench/partmatch.py bake; frame 0 stands"}, indent=1) + "\n").encode())


if __name__ == "__main__":
    main()
