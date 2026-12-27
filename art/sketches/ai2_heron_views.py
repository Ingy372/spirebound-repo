#!/usr/bin/env python3
"""AI2, the Heron King's other three standing views, from the east picture Jay approved (2026-12-27: "approve").
East is the approved file itself, untouched. West is that picture turned round. South and north are drawn new in
its colours: he is an upright bird, so south shows his front (pale breast between the folded wings, the beak coming
down toward us, an eye each side, the crown with its jewels) and north his back (the black plume down the neck, the
pale mantle, the slate wings meeting over the back, the dark tail hanging below).

  python art/sketches/ai2_heron_views.py   # -> .local/review/season2/heron_king/views/{frames/*_0.png, sample.png}
(the sample holds Tibia's flamingo and stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
EAST = ROOT / ".local" / "review" / "season2" / "heron_king" / "stand" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "heron_king" / "views"
CX = 38
PAL = {"#": (10, 12, 20), "a": (220, 224, 232), "b": (191, 196, 207), "h": (160, 168, 182), "e": (120, 130, 148),
       "c": (77, 89, 110), "f": (54, 64, 82), "s": (30, 36, 50), "k": (18, 22, 31), "g": (110, 74, 18),
       "i": (206, 160, 60), "o": (156, 108, 28), "z": (240, 204, 100), "x": (20, 11, 1),
       "v": (222, 170, 60), "t": (176, 128, 36), "w": (120, 84, 22)}
HEAD_S = ["#######", "#kkkkkkk#", "#kaaaaak#", "#xaazaax#", "#abizoba#", "#bizob#", "#aizoh#", "#aizoh#", "#abzoh#",
          "#abzoh#", "#abioh#", "#aagbh#", "#aabbh#"]
HEAD_N = ["#######", "#kkkkkkk#", "#akkkkka#", "#abkkkba#", "#abkkkbh#", "#bkkkh#", "#akkkh#", "#akkkh#", "#abkkh#",
          "#abkkh#", "#aakbh#", "#aakbh#", "#aabkh#"]
HW = {0: 4, 1: 6, 2: 8, 13: 8, 14: 8, 15: 7, 16: 6, 17: 5, 18: 3}
Y0 = 31          # the body's top row
NECK_S = ["#aabbh#", "#aabhh#", "#aabbh#"]
NECK_N = ["#aakbh#", "#aabkh#", "#aabbh#"]
LEAN = [-2] * 9 + [-2, -2, -1, -1, -1, 0, 0, 0]      # the head carried a little to one side, the neck curving back over the breast


def rows(a, top, lines):
    for n, line in enumerate(lines):
        assert len(line) % 2, line
        sh = LEAN[n] if n < len(LEAN) else 0
        for i, ch in enumerate(line):
            if ch != " ":
                a[top + n, CX + sh - len(line) // 2 + i] = (*PAL[ch], 255)


def legs(a, back):
    for x, long in ((33, not back), (41, back)):                       # one foot a step ahead of the other
        end = 60 if long else 59
        for y in range(46, end + 1):
            for i, ch in enumerate("vtw"):
                a[y, x + i] = (*PAL["w" if y == 54 and i < 2 else ch], 255)
        a[54, x - 1] = (*PAL["t"], 255)                                # the knee
        for dx, dy, ch in ((-2, 1, "t"), (-1, 1, "v"), (0, 1, "t"), (1, 1, "v"), (2, 1, "t"), (3, 1, "w"), (4, 1, "w"),
                           (-2, 2, "w"), (1, 2, "t"), (4, 2, "w")):
            a[end + dy, x + dx] = (*PAL[ch], 255)


def body(a, back):
    for n in range(19):
        y = Y0 + n
        hw = HW.get(n, 9)
        cw = 3 if n < 12 else 2 if n < 16 else 1
        for dx in range(-hw, hw + 1):
            x, ad = CX + dx, abs(dx)
            if ad == hw or n == 18:
                ch = "#"
            elif back:
                if n <= 4:                                             # the pale mantle over the shoulders
                    ch = "a" if ad <= 2 else "b" if ad <= 4 else "h" if ad <= 6 else "e"
                    if n == 4 and ad % 2:
                        ch = "e"
                else:                                                  # the folded wings: rows of feathers, meeting on the back
                    dark, mid = ("k", "f") if n >= 13 else ("s", "c")
                    ch = dark if dx == 0 or (y + ad) % 3 == 0 else mid
                    if ch == mid and dx < 0 and (y + ad) % 3 == 1 and n < 12:
                        ch = "e"                                        # the lit edge of each feather, on the side the light comes from
                    if ad == hw - 1:
                        ch = "f" if dx < 0 else "s"
            else:
                if ad <= cw:                                           # the breast: pale, lit from the left, a few streaks
                    ch = "a" if dx <= 1 else "b" if dx == 2 else "h"
                    if (x * 3 + y * 5) % 7 == 0:
                        ch = "b" if ch == "a" else "e"
                elif ad == cw + 1:
                    ch = "e"
                else:                                                  # a folded wing at each side
                    dark, mid = ("k", "s") if n >= 13 else ("s", "c" if dx < 0 else "f")
                    ch = dark if (y + ad) % 3 == 0 else mid
                    if ad == cw + 2 and dx < 0 and n < 13:
                        ch = "e"
                    if ad == hw - 1 and dx > 0:
                        ch = "s"
            a[y, x] = (*PAL[ch], 255)
    for n, hw in enumerate((3, 3, 2, 2, 1) if back else (2, 1)):       # the tail: hanging below the wings from behind, its tip between the legs in front
        for dx in range(-hw, hw + 1):
            a[Y0 + 19 + n, CX + dx] = (*PAL["#" if abs(dx) == hw else "k" if (dx + n) % 2 else "s"], 255)
    for dx in (-1, 0, 1) if back else (0,):
        a[Y0 + 19 + (5 if back else 2), CX + dx] = (*PAL["#"], 255)


def crown(a, east, jewels):
    for y in range(7, 15):
        for x in range(38, 49):
            if east[y, x, 3]:
                p = east[y, x].copy()
                if not jewels and int(p[0]) > 150 and int(p[1]) < 80:
                    p[:3] = PAL["o"]
                a[y, x - 7] = p


def view(east, back):
    a = np.zeros_like(east)
    legs(a, back)
    body(a, back)
    rows(a, 15, (HEAD_N + NECK_N) if back else (HEAD_S + NECK_S))
    crown(a, east, not back)
    return a


def main():
    east = np.array(Image.open(EAST).convert("RGBA"))
    fr = {"E": east, "S": view(east, False), "W": np.ascontiguousarray(east[:, ::-1]), "N": view(east, True)}
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    for d, f in fr.items():
        Image.fromarray(f).save(OUT / "frames" / f"{d}_0.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        fl = {d: np.array(C._canvas([C.tibia_look(212).frames[d][0]], 64)[0]) for d in "ESWN"}
    Z = 5
    im = Image.new("RGBA", (16 + 4 * (64 * Z + 8), 30 + 70 + 2 * (64 * Z + 22)), (128, 128, 128, 255))
    dr = ImageDraw.Draw(im)
    dr.text((12, 6), "The Heron King standing: east (approved), south, west, north. Game size first, then enlarged; Tibia's flamingo below.", fill=(255, 255, 255))
    for i, d in enumerate("ESWN"):
        x = 12 + i * (64 * Z + 8)
        im.alpha_composite(Image.fromarray(fr[d]), (x, 26))
        dr.text((x + 70, 50), {"E": "east (approved, untouched)", "S": "south: NEW", "W": "west: east turned round", "N": "north: NEW"}[d], fill=(255, 255, 255))
        im.alpha_composite(Image.fromarray(fr[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96))
        im.alpha_composite(Image.fromarray(fl[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96 + 64 * Z + 20))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
