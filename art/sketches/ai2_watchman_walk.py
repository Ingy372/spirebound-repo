#!/usr/bin/env python3
"""AI2: the Unrelieved Watchman walking EAST (Jay approved all four standing views, 2026-12-27, fifth set). East
first; the other directions after his yes.

He is a watch-ghost on Tibia's ghost's lean, and a ghost has no stride: Tibia's ghost (look 48) drifts. Measured from
its eight east steps: the whole figure slides up and back along its own lean, 0 2 5 7 10 8 5 3 px to the west and
0 1 2 3 4 3 2 1 px up, and its cloth changes as it goes (432 to 496 pixels). Ours follows the same slide. Helm, face
and halberd are the approved picture's, pixel for pixel. What moves against them (the lead, second round: "the
ghost's life is in its cloth"):
  * the robe's lower third: its rows trail up to 3 px behind the slide, the lowest furthest, and the hem opens up
    to 2 px wider and closes again twice in the eight steps (whole pixels: a row is slid or a pixel of it doubled);
  * the sleeve to the halberd hangs a pixel lower on every other pair of steps;
  * the lantern swings on its cord, 2 px behind the slide going out and 2 px the other way coming back. It is
    lifted off the standing picture first (the figure is built once more without it), so nothing is left behind;
  * its flame flickers between its tones.

  python art/sketches/ai2_watchman_walk.py     # -> .local/review/season2/watchman/walk_e/{frames/E_k.png, walk.gif, strip.png}
(the frames are built on a Tibia frame and the film shows Tibia's ghost: all of it stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai2_watchman_lean import GLOW  # noqa: E402

STAND = ROOT / ".local" / "review" / "season2" / "watchman" / "views" / "frames" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "watchman" / "walk_e"
GREY = (128, 128, 128, 255)
WEST = (0, 2, 5, 7, 10, 8, 5, 3)          # Tibia's ghost, step by step
UP = (0, 1, 2, 3, 4, 3, 2, 1)
TRAIL = (0, 1, 2, 3, 3, 2, 1, 0)          # how far the hem's lowest row lags behind the slide
OPEN = (0, 1, 2, 1, 0, 1, 2, 1)           # how much wider the hem's lowest row stands
SLEEVE = (0, 1, 1, 0, 0, 1, 1, 0)         # the sleeve hanging a pixel lower
SWING = (0, 1, 2, 1, 0, -1, -2, -1)       # the lantern on its cord
ROBE_ROW, ROBE_X, HEAD_ROW = 53, 43, 27   # the robe's lower third is from this row down, right of this column


def without_lantern():
    """the standing figure built once more with no lantern or cord, and the lantern as a layer of its own"""
    import ai2_watchman_lean as L
    keep = L.put
    L.put = lambda a, x, y, c: None if (36 <= x <= 42 and 48 <= y <= 56) else keep(a, x, y, c)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            bare = np.array(L.figure()[0])
    finally:
        L.put = keep
    return bare


def step(k, stand, bare):
    i = k - 1
    a = bare.copy()
    b = a.copy()
    for y in range(ROBE_ROW, 64):                                  # the robe's lower third trails and opens
        t = (y - ROBE_ROW) / (63 - ROBE_ROW)
        d, o = int(TRAIL[i] * t + 0.5), int(OPEN[i] * t + 0.5)
        xs = [x for x in range(ROBE_X, 64) if b[y, x, 3]]
        if not xs or not (d or o):
            continue
        x0, x1 = xs[0], xs[-1]
        mid = (x0 + x1) // 2
        row = [b[y, x].copy() for x in range(x0, mid + 1)] + [b[y, mid].copy()] * o + [b[y, x].copy() for x in range(mid + 1, x1 + 1)]
        a[y, ROBE_X:] = 0
        for n, px in enumerate(row):
            if x0 + d + n < 64:
                a[y, x0 + d + n] = px
    if SLEEVE[i]:                                                  # the sleeve hangs a pixel lower
        b = a.copy()
        a[44:47, 48:53] = b[43:46, 48:53]
    lay = (stand != bare).any(-1) & (stand[..., 3] > 0)            # the lantern, on its cord
    lay[:46] = False
    lay[:, 45:] = False
    for y, x in zip(*np.nonzero(lay)):
        dx = 0 if y <= 49 else int(round(SWING[i] / 2)) if y == 50 else SWING[i]
        a[y, x + dx] = stand[y, x]
    glow = [tuple(g) for g in GLOW]
    if i % 2:                                                      # the flame flickers
        for y in range(49, 58):
            for x in range(33, 45):
                c = tuple(int(v) for v in a[y, x, :3])
                if a[y, x, 3] and c in glow[1:]:
                    a[y, x, :3] = glow[1] if c == glow[2] else glow[2]
    out = np.zeros_like(a)
    out[:64 - UP[i], :64 - WEST[i]] = a[UP[i]:, WEST[i]:]
    return out


def on_grey(f, z):
    c = Image.new("RGBA", (64, 64), GREY)
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = [np.array(C._canvas([f], 64)[0]) for f in C.tibia_look(48).frames["E"]]
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    stand = np.array(Image.open(STAND).convert("RGBA"))
    Image.fromarray(stand).save(OUT / "frames" / "E_0.png")
    bare = without_lantern()
    lantern = (stand != bare).any(-1)
    ys, xs = np.nonzero(lantern)
    print("the figure without its lantern differs from the approved picture only at the lantern: columns", xs.min(), "to", xs.max(), "rows", ys.min(), "to", ys.max())
    fr = [step(k, stand, bare) for k in range(1, 9)]
    for k, f in enumerate(fr, 1):
        Image.fromarray(f).save(OUT / "frames" / f"E_{k}.png")
    box = lambda f: (int(np.nonzero(f[..., 3].any(0))[0].min()), int(np.nonzero(f[..., 3].any(1))[0].min()))
    print("left edge and top row per step: ours", [box(f) for f in fr], " Tibia's ghost", [box(f) for f in tib[1:9]])
    print("pixels per step: ours", [int((f[..., 3] > 0).sum()) for f in fr], " standing", int((stand[..., 3] > 0).sum()),
          " Tibia's ghost", [int((f[..., 3] > 0).sum()) for f in tib[1:9]])
    kept = []
    for i, f in enumerate(fr):                                     # helm, face and halberd: the approved picture, only moved
        ref = np.zeros_like(stand)
        ref[:64 - UP[i], :64 - WEST[i]] = stand[UP[i]:, WEST[i]:]
        top = (slice(0, 43 - UP[i]), slice(None))
        shaft = (slice(0, 52 - UP[i]), slice(54 - WEST[i], 64))
        kept.append(int((f[top] != ref[top]).any(-1).sum()) + int((f[shaft] != ref[shaft]).any(-1).sum()))
    print("helm, face and halberd pixels that differ from the approved picture, per step:", kept)
    print("step 1 is the standing picture:", bool((fr[0] == stand).all()))
    share = lambda a, b: round(100 * ((a != b).any(-1) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum())
    low = lambda f, dy: f[ROBE_ROW - dy:]
    print("robe's lower third, pixels that differ from the step before (slide taken out): ",
          [int((np.roll(np.roll(fr[i], UP[i], 0), WEST[i], 1)[ROBE_ROW:] != np.roll(np.roll(fr[i - 1], UP[i - 1], 0), WEST[i - 1], 1)[ROBE_ROW:]).any(-1).sum()) for i in range(8)])
    Z = 3
    strip = Image.new("RGB", (8 * (64 * Z + 6) + 10, 2 * (64 * Z + 8) + 30), (128, 128, 128))
    ImageDraw.Draw(strip).text((8, 4), "Walking east, the eight steps, three times game size. Ours on top, Tibia's ghost below.", fill=(255, 255, 255))
    for r, fs in enumerate((fr, tib[1:9])):
        for i, f in enumerate(fs):
            strip.paste(on_grey(f, Z), (8 + i * (64 * Z + 6), 24 + r * (64 * Z + 8)))
    strip.save(OUT / "strip.png")
    film = []
    for i in range(8):
        c = Image.new("RGB", (2 * 74 + 2 * (64 * Z + 10) + 10, 64 * Z + 40), (128, 128, 128))
        ImageDraw.Draw(c).text((8, 4), "Game size, then three times. Ours, then Tibia's ghost.", fill=(255, 255, 255))
        c.paste(on_grey(fr[i], 1), (8, 24 + 64 * (Z - 1)))
        c.paste(on_grey(tib[1 + i], 1), (80, 24 + 64 * (Z - 1)))
        c.paste(on_grey(fr[i], Z), (156, 24))
        c.paste(on_grey(tib[1 + i], Z), (156 + 64 * Z + 10, 24))
        film.append(c)
    film[0].save(OUT / "walk.gif", save_all=True, append_images=film[1:], duration=110, loop=0)
    print(OUT / "walk.gif")


if __name__ == "__main__":
    main()
