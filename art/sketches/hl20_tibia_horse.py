#!/usr/bin/env python3
"""HL20: the horse is Tibia's (Jay, 2026-12-27, sixth set: "done fighting with the horse. ... scrap our horse, recolor
the tibia horse and maybe do a bit of work to it and then we will add our horse skin ideas (christmas lights, armor,
etc) to the tibian horse.").

The base is Tibia's plain riding horse, look 438 (read at run time from the client; nothing of it is in this file):
a bare-coated horse with a small saddle and a bridle and no armour. Tibia's wholly bare horses (434 to 436) have no
bridle at all; 438 is taken so the reins are Tibia's own and move as Tibia moves them. Every frame keeps its outline
and its motion: no pixel is added, removed or moved. Only colours change, tone for tone, so no shading is lost:
  * the coat's reddish browns -> our dun (each tone multiplied the same way, darkest to lightest kept in order);
  * mane and tail (the brown blobs) -> the Fell Pony's blue-black mane, tone for tone by brightness;
  * the legs darken toward the hoof (dark legs), the belly's underside and the muzzle are a step lighter;
  * the saddle cloth's blue -> our red; the near-black straps of bridle, reins and girth -> our dark red (the
    outline, which is pure black, stays); the saddle's leather and its gold edge stay.
Tibia builds this horse as two drawings: south is east flipped corner to corner and north is west flipped the same
way, pixel for pixel in all nine frames (checked below). So east and west are recoloured and the other two are flipped
from them, as Tibia does.

The frames hold Tibia's picture and stay under .local/ (Q199: carried to players inside the client, never in git).

  python art/sketches/hl20_tibia_horse.py     # -> .local/review/hl20/horse/{frames/<D>_<k>.png, walk.gif, strip.png}
"""
from __future__ import annotations

import contextlib
import copy
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
OUT = ROOT / ".local" / "review" / "hl20" / "horse"
BASE = 438
GREY = (128, 128, 128, 255)
DUN = (0.98, 1.16, 0.86)                   # the coat's tint: Tibia's (123, 76, 65) becomes (121, 88, 56)
MANE = [(22, 23, 31), (36, 37, 47), (58, 61, 77), (84, 90, 110), (104, 111, 134)]   # the Fell Pony's mane, dark to light
RED = [(74, 16, 18), (120, 24, 26), (168, 38, 36), (204, 62, 52)]                   # our tack red
LEG_ROWS, BELLY_ROWS = 13, 5


def kind(c):
    """what a colour of look 438 belongs to"""
    r, g, b = (int(v) for v in c)
    s = r + g + b
    if s == 0:
        return "line"
    if s < 70:
        return "strap"                                             # the near-black of reins, bridle and girth (the outline is pure black)
    if b > r:
        return "blue"
    if s > 520:
        return "hoof"
    if g / max(r, 1) < 0.665:
        return "coat"
    return "pale" if s > 330 else "leather"


def ramp(c, tones, lo, hi):
    s = sum(int(v) for v in c)
    t = (s - lo) / max(1, hi - lo)
    return tones[max(0, min(len(tones) - 1, int(t * len(tones))))]


def recolour(f):
    """one east or west frame: colours only"""
    a = np.array(f)
    out = a.copy()
    op = a[..., 3] > 0
    ys, xs = np.nonzero(op)
    bottom, left, right = ys.max(), xs.min(), xs.max()
    k = np.empty(a.shape[:2], object)
    for y, x in zip(ys, xs):
        k[y, x] = kind(a[y, x, :3])
    blue = np.zeros(a.shape[:2], bool)
    lea = np.zeros(a.shape[:2], bool)
    for y, x in zip(ys, xs):
        blue[y, x] = k[y, x] == "blue"
        lea[y, x] = k[y, x] == "leather"
    pb, pl = np.pad(blue, 6), np.pad(lea, 3)
    for y, x in zip(ys, xs):
        c, what = a[y, x, :3], k[y, x]
        if what == "coat":
            n = [min(255, int(round(int(v) * m))) for v, m in zip(c, DUN)]
            up = bottom - y
            if up < LEG_ROWS:                                      # dark legs, darkest at the hoof
                d = 0.42 + 0.58 * up / LEG_ROWS
                n = [int(v * d) for v in n]
            elif up < LEG_ROWS + BELLY_ROWS and left + (right - left) * 0.3 < x < left + (right - left) * 0.62:
                n = [min(255, int(v * 1.12)) for v in n]           # the belly's underside, a step lighter
            out[y, x, :3] = n
        elif what == "pale":
            if not pb[y:y + 13, x:x + 13].any():                   # the muzzle (the saddle's gold edge stays)
                out[y, x, :3] = [min(255, int(int(v) * 1.1)) for v in c]
        elif what == "blue":
            out[y, x, :3] = ramp(c, RED, 70, 190)
        elif what == "leather":
            if pb[y:y + 13, x:x + 13].any():
                continue                                           # the saddle's own leather
            if pl[y:y + 7, x:x + 7].sum() >= 14:                   # a mass of it is mane or tail; a lone line stays leather
                out[y, x, :3] = ramp(c, MANE, 80, 300)
        elif what == "strap":
            s = int(c[0]) + int(c[1]) + int(c[2])
            edge = not (op[y - 1, x] and op[y + 1, x] and op[y, x - 1] and op[y, x + 1]) if 0 < y < 63 and 0 < x < 63 else True
            body = any(k[yy, xx] in ("coat", "pale", "hoof", "leather") for yy in range(max(0, y - 1), min(64, y + 2)) for xx in range(max(0, x - 1), min(64, x + 2)))
            if s >= 12 and not (edge and body):                    # a dark pixel on the animal's own edge is its outline
                out[y, x, :3] = RED[1] if s >= 34 else RED[0]      # reins, bridle and girth in our red
    return out


def flip(a):
    return np.ascontiguousarray(a.transpose(1, 0, 2))


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        tib = C.tibia_look(BASE)
        rider = S.load_rider("tibia:131")
        grey = np.zeros_like(S.ground_tile("grass"))
        grey[...] = GREY
    n = len(tib.frames["E"])
    same = lambda a, b: bool((np.array(a) == np.array(b)).all())
    print("Tibia's look", BASE, ": south is east flipped corner to corner in", sum(same(flip(np.array(tib.frames['E'][k])), tib.frames['S'][k]) for k in range(n)), "of", n,
          "frames; north is west flipped in", sum(same(flip(np.array(tib.frames['W'][k])), tib.frames['N'][k]) for k in range(n)), "of", n)
    ours = {"E": [recolour(f) for f in tib.frames["E"]], "W": [recolour(f) for f in tib.frames["W"]]}
    ours["S"] = [flip(f) for f in ours["E"]]
    ours["N"] = [flip(f) for f in ours["W"]]
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    moved = 0
    for d in "NESW":
        for k, f in enumerate(ours[d]):
            Image.fromarray(f).save(OUT / "frames" / f"{d}_{k}.png")
            moved += int(((f[..., 3] > 0) != (np.array(tib.frames[d][k])[..., 3] > 0)).sum())
    print("pixels added, removed or moved against Tibia's frames, all 36 frames:", moved)
    tones = lambda fs: len({tuple(int(v) for v in px) for f in fs for px in np.array(f)[np.array(f)[..., 3] > 0][:, :3]})
    print("tones in all frames: Tibia's", tones([f for d in "NESW" for f in tib.frames[d]]), " ours", tones([f for d in "NESW" for f in ours[d]]))
    mine = copy.copy(tib)
    mine.frames = ours
    mine.label = "the Fell Pony on Tibia's horse"

    def cell(look, d, k):
        return S.compose(look, rider, d, k, grey, look.shift)

    c0 = cell(tib, "E", 0)
    w, h = c0.size
    film = []
    for k in range(1, n):
        fr = Image.new("RGBA", (8 * (w + 4) + 8, h + 2 * h + 60), GREY)
        dr = ImageDraw.Draw(fr)
        dr.text((6, 4), "Walking with a rider, all four directions. Left four: ours. Right four: Tibia's original. Game size, then twice the size.", fill=(255, 255, 255))
        small = Image.new("RGBA", (8 * (w + 4), h), GREY)
        for i, (look, d) in enumerate([(mine, d) for d in "SENW"] + [(tib, d) for d in "SENW"]):
            small.alpha_composite(cell(look, d, k).convert("RGBA"), (i * (w + 4), 0))
        fr.alpha_composite(small, (4, 22))
        big = small.resize((small.width * 2, small.height * 2), Image.NEAREST)
        fr = fr.resize((max(fr.width, big.width + 8), fr.height))
        canvas = Image.new("RGBA", (big.width + 8, 22 + h + 8 + big.height + 8), GREY)
        ImageDraw.Draw(canvas).text((6, 4), "Walking with a rider, all four directions. Left four: ours. Right four: Tibia's original. Game size, then twice the size.", fill=(255, 255, 255))
        canvas.alpha_composite(small, (4, 22))
        canvas.alpha_composite(big, (4, 22 + h + 8))
        film.append(canvas.convert("RGB").quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(OUT / "walk.gif", save_all=True, append_images=film[1:], duration=100, loop=0, disposal=1)
    Z = 3
    strip = Image.new("RGB", (9 * (64 * Z + 4) + 8, 4 * (64 * Z + 4) + 8), (128, 128, 128))
    for r, (fs) in enumerate((ours["E"], [np.array(f) for f in tib.frames["E"]], ours["W"], ours["S"])):
        for k, f in enumerate(fs):
            c = Image.new("RGBA", (64, 64), GREY)
            c.alpha_composite(Image.fromarray(f))
            strip.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (4 + k * (64 * Z + 4), 4 + r * (64 * Z + 4)))
    strip.save(OUT / "strip.png")
    print(OUT / "walk.gif")


if __name__ == "__main__":
    main()
