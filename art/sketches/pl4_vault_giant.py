#!/usr/bin/env python3
"""PL4, the Vault Warden (standing, four views) stood on a big Tibia warrior, the way Duskfang was stood on the war
wolf (Jay, 2026-12-25, on the figures built from shapes: "the camera angle looks super funky on them all").

The base's frames are read from the local Tibia files when this runs; nothing made from them is committed (pictures
go under .local/). The base's: the stance, the camera, the limbs. Ours: black plate over everything that was skin,
gold where it wore paint and trim, crimson cloth, a gold band round the helm and a lit keyhole for a face, the hammer
turned into the gold key, the round vault door on his arm, the crimson cape on his back.

  python art/sketches/pl4_vault_giant.py      # -> .local/review/pl4/vault_giant/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import H, LINE, edge, font  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "vault_giant"
BASE = 277
PLATE = H("#15151b #1e1f28 #2a2c38 #383b4a #484c5e #5c6176 #747a92 #9299b0")
GOLDR = H("#5a3a0c #8a5c12 #b8841c #dcaa2c #f2cc4c #fbe58a #fff6c8")
CRIM = H("#3a0c10 #5a1218 #7c1a20 #9e242a #bc3438 #d65050")
STEELR = H("#3c4250 #586070 #788294 #9aa4b4 #bcc4d0 #dfe4ea")
GLOWC = ((255, 170, 40), (255, 240, 160))

# per view: weapon boxes (all of it goes gold), the keyhole, the door (centre, radius, face or back), the cape
PLAN = {
    "E": dict(gold=[(38, 0, 61, 13), (36, 12, 51, 64)], teeth=((40, 2, 58, 11), "below"), key=(22, 19), door=((15, 39), 8, True), cape=None),
    "S": dict(gold=[(42, 21, 63, 46), (4, 42, 34, 57)], teeth=((44, 23, 61, 45), "right"), key=(19, 24), door=((11, 40), 8, True), cape=None),
    "W": dict(gold=[(2, 43, 28, 64)], teeth=((3, 45, 28, 63), "below"), key=(13, 19), door=((28, 37), 8, True), cape=None),
    "N": dict(gold=[(0, 4, 12, 18)], key=None, door=None,
              cape=[(15, 13), (27, 18), (40, 27), (47, 40), (42, 52), (28, 50), (17, 40), (12, 27)]),
}


def base(view):
    import construct as C
    return np.array(C.tibia_look(BASE).frames[view][0]).copy()


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def tone(ramp, t, lo=0, hi=None):
    hi = len(ramp) - 1 if hi is None else hi
    return ramp[int(round(lo + max(0.0, min(1.0, t)) * (hi - lo)))]


def door(a, c, r, front):
    cx, cy = c
    for y in range(64):
        for x in range(64):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d > r + 1.0:
                continue
            lit = 0.5 - ((x - cx) + (y - cy)) / (2.8 * r)             # light from the upper left
            if d > r:
                a[y, x] = (*LINE, 255)
            elif d > r - 1.7:
                a[y, x] = (*tone(GOLDR, lit, 1, 5), 255)
            elif front:
                a[y, x] = (*tone(STEELR, lit, 1, 5), 255)
                if abs(x - cx) < 0.6 or abs(y - cy) < 0.6:
                    a[y, x] = (*STEELR[0], 255)
            else:
                a[y, x] = (*tone(PLATE, lit, 1, 4), 255)
    if front:
        for dx, dy in ((0, 0), (-1, 0), (0, -1), (-1, -1)):
            a[cy + dy, cx + dx] = (*GOLDR[5 if dx + dy < 0 else 3], 255)


def warden(view):
    w = base(view)
    a = w.copy()
    P = PLAN[view]
    op = w[..., 3] > 0
    kind = np.zeros((64, 64), "U1")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(op)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        gold = any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in P["gold"])
        if l < 30:
            k = "o"
        elif gold and (s < 0.2 or h < 14 or h > 340):
            k = "G"                                                   # the weapon: gold
        elif 185 <= h <= 235 and s > 0.25:
            k = "H"                                                   # the hair: the helm's dome
        elif 150 <= h < 185 and s > 0.25:
            k = "g"                                                   # war paint: gold studs
        elif 85 <= h < 150 and s > 0.3:
            k = "c"                                                   # cloth: crimson
        elif (h < 14 or h > 340) and s > 0.5:
            k = "c"                                                   # straps: crimson
        elif s < 0.16:
            k = "g" if l > 205 else "S"                               # the shoulder guards: plate, their lit edge gold
        elif 14 <= h <= 48 and s > 0.8 and v > 0.7:
            k = "g"                                                   # orange trim: gold
        else:
            k = "P"                                                   # skin, leather, bone: black plate
        kind[y, x] = k
    for k, ramp, lo, hi in (("P", PLATE, 0, 6), ("S", PLATE, 2, 7), ("H", PLATE, 1, 6), ("G", GOLDR, 0, 6), ("g", GOLDR, 2, 6), ("c", CRIM, 0, 5)):
        m = kind == k
        if not m.any():
            continue
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    # the gold band where the dome meets the face
    for y, x in zip(*np.nonzero(kind == "H")):
        if any(kind[y + dy, x + dx] == "P" for dx, dy in ((1, 0), (0, 1), (-1, 0), (1, 1)) if 0 <= y + dy < 64 and 0 <= x + dx < 64):
            a[y, x, :3] = GOLDR[4]
    if P["cape"]:
        m = np.array([[inside(P["cape"], x, y) for x in range(64)] for y in range(64)]) & np.isin(kind, ["P", "c", "g"])
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(CRIM, (lum[y, x] - p0) / max(1.0, p1 - p0), 0, 5)
    if P["key"]:
        kx, ky = P["key"]                                             # the keyhole: a lit round over a lit slot, in a dark plate
        for dy, row in enumerate([".ooo.", "oGHGo", "oGHGo", ".oGo.", ".oGo.", ".oGo.", "..o.."]):
            for dx, ch in enumerate(row):
                if ch != "." and a[ky + dy, kx - 2 + dx, 3]:
                    a[ky + dy, kx - 2 + dx, :3] = {"o": PLATE[0], "G": GLOWC[0], "H": GLOWC[1]}[ch]
    if P.get("teeth"):                                                # the key's bit: dark slots cut into the gold head
        (x0, y0, x1, y1), side = P["teeth"]
        for y in range(y0, y1):
            for x in range(x0, x1):
                if kind[y, x] != "G":
                    continue
                if side == "below" and y > (y0 + y1) // 2 and (x - x0) % 6 in (3, 4):
                    a[y, x, :3] = LINE
                if side == "right" and x > (x0 + x1) // 2 and (y - y0) % 6 in (3, 4):
                    a[y, x, :3] = LINE
    if P["door"]:
        door(a, *P["door"])
    return a


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    new = {v: warden(v) for v in "NESW"}
    for v, f in new.items():
        Image.fromarray(f).save(OUT / f"{v}_0.png")
    im = Image.new("RGBA", (4 * 262 + 30, 150 + 262 + 150), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Vault Warden, stood on a big Tibia warrior: north, east, south, west", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE: new", fill="white", font=font(12))
    d.text((420, 40), "game size: the Tibia figure he stands on", fill="white", font=font(12))
    for j, v in enumerate("NESW"):
        im.alpha_composite(cell(new[v], 1), (16 + j * 74, 58))
        im.alpha_composite(cell(base(v), 1), (420 + j * 74, 58))
        im.alpha_composite(cell(new[v], 4), (16 + j * 262, 150))
        im.alpha_composite(cell(base(v), 2), (16 + j * 262, 420))
    d.text((16, 132), "enlarged: new", fill="white", font=font(13))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
