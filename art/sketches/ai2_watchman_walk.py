#!/usr/bin/env python3
"""AI2: the Unrelieved Watchman walking EAST (Jay approved all four standing views, 2026-12-27, fifth set). East
first; the other directions after his yes.

He is a watch-ghost on Tibia's ghost's lean, and a ghost has no stride: Tibia's ghost (look 48) drifts. Measured from
its eight east steps: the whole figure slides up and back along its own lean, 0 2 5 7 10 8 5 3 px to the west and
0 1 2 3 4 3 2 1 px up, and its robe trails longer the further it has slid. Ours does the same with the approved
picture, pixel for pixel, and three things move against it:
  * the robe's torn hem trails up to 2 px behind while he slides (whole rows, nothing resampled);
  * the lantern's flame flickers between its three tones;
  * the halberd's head tips a pixel back at the far end of the slide and comes upright again.
Nothing is left behind: every step is drawn from the standing picture, never over the last step.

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
TRAIL = (0, 1, 1, 2, 2, 1, 1, 0)          # the hem's lag
TIP = (0, 0, 0, 1, 1, 1, 0, 0)            # the halberd's head tipping back
HEM_ROW, HEAD_ROW = 57, 27                # the hem is below this row; the halberd's head is above that one


def step(k, stand):
    i = k - 1
    a = stand.copy()
    if TRAIL[i]:                                                   # the hem trails: its rows slide east, the lowest furthest
        b = a.copy()
        for y in range(HEM_ROW, 64):
            d = TRAIL[i] if y >= HEM_ROW + 3 else 1
            a[y, d:] = b[y, :-d]
            a[y, :d] = 0
    if TIP[i]:                                                     # the halberd's head tips back a pixel
        b = a.copy()
        a[:HEAD_ROW, :-1] = b[:HEAD_ROW, 1:]
        a[:HEAD_ROW, -1] = 0
    glow = [tuple(g) for g in GLOW]
    for y in range(49, 58):                                        # the flame: its tones turn one place each step
        for x in range(36, 42):
            c = tuple(int(v) for v in a[y, x, :3])
            if a[y, x, 3] and c in glow[1:]:
                a[y, x, :3] = glow[1 + (glow.index(c) - 1 + i) % 2] if i % 2 else c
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
    fr = [step(k, stand) for k in range(1, 9)]
    for k, f in enumerate(fr, 1):
        Image.fromarray(f).save(OUT / "frames" / f"E_{k}.png")
    box = lambda f: (int(np.nonzero(f[..., 3].any(0))[0].min()), int(np.nonzero(f[..., 3].any(1))[0].min()))
    print("left edge and top row per step: ours", [box(f) for f in fr], " Tibia's ghost", [box(f) for f in tib[1:9]])
    print("pixels per step: ours", [int((f[..., 3] > 0).sum()) for f in fr], " standing", int((stand[..., 3] > 0).sum()))
    kept = []
    for i, f in enumerate(fr):                                     # between the halberd's head and the hem the approved picture is only moved
        ref = np.zeros_like(stand)
        ref[:64 - UP[i], :64 - WEST[i]] = stand[UP[i]:, WEST[i]:]
        mid = slice(HEAD_ROW - UP[i] + 1, HEM_ROW - UP[i] - 1)
        d = (f[mid] != ref[mid]).any(-1)
        kept.append(int(d.sum()))
    print("pixels differing from the approved picture between the halberd's head and the hem (the flame's):", kept)
    print("step 1 is the standing picture:", bool((fr[0] == stand).all()))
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
