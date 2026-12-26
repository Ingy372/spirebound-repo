#!/usr/bin/env python3
"""PL4: the Ember Sprite's movement (its east frame approved by Jay, 2026-12-23: "fire lantern looks good").

  python art/sketches/pl4_ember_walk.py          # frames, strip and the page sheet

It has no legs: it hovers. Each walk frame is the same hand-laid drawing (pl4_east, pl4_views) with its points moved:
the flame's tongues lick in a wave that climbs them, the sparks rise and start again, the two hands bob against each
other, and the lantern rises and sinks over a shadow that stays on the ground. Frame 0 is the approved frame and is
never redrawn. Frames -> .local/review/pl4/walk/looks/art/output/ember_sprite/frames/. Nothing is installed.
"""
from __future__ import annotations

import functools
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import pixkit as K  # noqa: E402
import pl4_east as E  # noqa: E402
import pl4_finish as P  # noqa: E402
import pl4_views as V  # noqa: E402
import walksheet  # noqa: E402

NAME = "ember_sprite_east"
OUT = ROOT / ".local" / "review" / "pl4" / "walk"
FRAMES = OUT / "looks" / "art" / "output" / "ember_sprite" / "frames"
HOVER = (0, 0, 1, 2, 2, 2, 1, 0, 0)          # px off the ground by frame (0 = standing)
FLAME = 27.0                                 # the drawing's y above which a point belongs to the flame's free part
GROUND = 57                                  # the shadow's first row: it and everything under it stays still


def posed_about(k):
    """pl4_finish.about, with the points of flame, sparks and hands moved for walk frame k."""
    ph = 2 * math.pi * (k - 1) / 8

    def about(s, ox):
        def U(*pts):
            out = []
            for x, y in pts:
                sx, sy = ox + (x - ox) * s, 61 + (y - 61) * s
                if len(pts) > 1:                                         # a shape: only the flame's reach up to here
                    if y < FLAME:
                        a = min(1.0, (FLAME - y) / 12)
                        sx += 1.9 * a * math.sin(ph - (FLAME - y) * 0.2)
                        sy += 1.4 * a * math.sin(ph + x * 0.55)
                elif abs(x - 32) > 11 and y >= 34.5:                     # a hand (its glints move with it)
                    side = 1 if (y > 38 if x > 46 else x < 32) else -1
                    sy += round(1.2 * side * math.sin(ph))
                elif y < 34.5:                                           # a spark: up seven pixels in eight frames, then again from below
                    sy += 3 - (k + int(x * 3)) % 8
                    sx += round(math.sin(ph + x))
                out.append((sx, sy))
            return out if len(out) > 1 else out[0]
        return U
    return about


def side(k, west):
    """The east or west drawing as laid, before it is placed in the box."""
    K.FLIP = west
    try:
        p = E.ember_sprite_east()
        p = E.ember_sprite_east_fix(p) or p
        img = np.array(p.render("E"))
    finally:
        K.FLIP = False
    return P.tidy(img, keep_spurs=True)[0]


@functools.lru_cache(None)
def place(west):
    """How far the finished standing frame was moved sideways in its box (P.lean centres it). Every walk frame gets the
    same move, so the lantern does not jitter as the flame's width changes."""
    want = np.array(V.west(NAME) if west else V.east(NAME))
    got = side(0, west)
    for dx in range(-20, 21):
        if (np.roll(got, dx, 1) == want).all():
            return dx
    raise SystemExit("the standing frame no longer redraws as the approved frame: stop, nothing is written")


def frame(view, k):
    if view in "EW":
        place(view == "W")
    keep = E.about, V.about
    if k > 0:
        E.about = V.about = posed_about(k)
    try:
        img = np.roll(side(k, view == "W"), place(view == "W"), 1) if view in "EW" else V.drawn(NAME, view)
    finally:
        E.about, V.about = keep
    img = np.array(img)
    up = HOVER[k]
    if up:
        if img[:up, :, 3].any():
            raise SystemExit(f"{view}{k}: the flame leaves the box")
        top = img[:GROUND].copy()
        img[:GROUND] = 0
        img[:GROUND - up] = top[up:]
    return img


def main():
    FRAMES.mkdir(parents=True, exist_ok=True)
    (FRAMES.parent / "meta.json").write_text(json.dumps({"shift": [0, 0]}), encoding="utf-8")
    e0 = np.array(V.east(NAME))
    if not (frame("E", 0) == e0).all():
        raise SystemExit("the standing frame no longer redraws as the approved frame: stop, nothing is written")
    fr = {v: [e0 if (v, k) == ("E", 0) else frame(v, k) for k in range(9)] for v in "NESW"}
    # the shadow stands on the same spot in every view, as near the middle of its own square (x 47) as the sparks leave
    # room for, so it does not hop sideways when it turns; the drawings themselves are only moved, never changed
    mid, right = {}, {}
    for v, fs in fr.items():
        mid[v] = round(np.nonzero(fs[0][GROUND + 2:, :, 3].any(0))[0].mean())
        right[v] = max(np.nonzero(f[..., 3].any(0))[0].max() for f in fs)
    spot = min(47, min(63 - right[v] + mid[v] for v in fr))
    for v, fs in fr.items():
        for k, f in enumerate(fs):
            Image.fromarray(np.roll(f, spot - mid[v], 1)).save(FRAMES / f"{v}_{k}.png")
    print(f"the shadow's middle at x {spot} in every view (it stood at {mid})")
    walksheet.main([str(FRAMES), str(OUT / "page" / "ember_sprite"), "--title", "Ember Sprite"])


if __name__ == "__main__":
    main()
