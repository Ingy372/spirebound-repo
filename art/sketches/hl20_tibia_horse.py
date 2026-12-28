#!/usr/bin/env python3
"""HL20: the horse is Tibia's (Jay, 2026-12-27, sixth set: "done fighting with the horse. ... scrap our horse, recolor
the tibia horse and maybe do a bit of work to it and then we will add our horse skin ideas (christmas lights, armor,
etc) to the tibian horse.").

The base is Tibia's plain riding horse, look 438 (read at run time from the client; nothing of it is in this file):
a bare-coated horse with a small saddle and a bridle and no armour. Tibia's wholly bare horses (434 to 436) have no
bridle at all; 438 is taken so the reins are Tibia's own and move as Tibia moves them. Every frame keeps its outline
and its motion: no pixel is added, removed or moved. Only colours change, and by PLACE (the lead, second round: a
swap by tone over the whole picture leaked red into mane, mouth, eye and legs). Look 436 is the same horse in the same
36 frames with no tack, so the tack is exactly where 438 differs from 436:
  * outside the tack: the coat takes only the dun ramp (each tone multiplied the same way, so no shading is lost),
    darker toward the hoof, a step lighter on the muzzle and under the belly; mane, forelock and tail take only the
    Fell Pony's blue-black ramp; the eye (dark with one light pixel), the hooves and the outline stay Tibia's;
  * inside the tack: the saddle cloth's blue -> our red; the thin leather straps (girth, breast strap, the bridle's
    cheek strap, the reins) -> our red; the saddle's leather, its gold edge and the straps' dark lines stay.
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
BASE, BARE = 438, 436                       # the tacked horse, and the same horse bare (it shows where the tack lies)
GREY = (128, 128, 128, 255)
DUN = (0.98, 1.16, 0.86)                   # the coat's tint: Tibia's (123, 76, 65) becomes (121, 88, 56)
MANE = [(22, 23, 31), (36, 37, 47), (58, 61, 77), (84, 90, 110), (104, 111, 134)]   # the Fell Pony's mane, dark to light
RED = [(74, 16, 18), (120, 24, 26), (168, 38, 36), (204, 62, 52)]                   # our tack red
LEG_ROWS, BELLY_ROWS = 13, 5


def ramp(c, tones, lo, hi):
    s = sum(int(v) for v in c)
    t = (s - lo) / max(1, hi - lo)
    return tones[max(0, min(len(tones) - 1, int(t * len(tones))))]


def tack_mask(f, bare):
    """where the saddle, girth, bridle and reins lie: every pixel in which Tibia's tacked horse (438) differs from the
    same frame of its bare horse (436). Place, not tone."""
    return (np.array(f) != np.array(bare)).any(-1) & (np.array(f)[..., 3] > 0)


def recolour(f, bare, rear_left):
    """one east or west frame: colours only, by place. Outside the tack: the coat takes only the dun ramp, mane and tail
    only the blue-black ramp, eye, hooves and outline stay Tibia's. Inside the tack: the cloth and the straps go red."""
    a = np.array(f)
    out = a.copy()
    op = a[..., 3] > 0
    tack = tack_mask(f, bare)
    ys, xs = np.nonzero(op)
    bottom, left, right = ys.max(), xs.min(), xs.max()
    brown = np.zeros(a.shape[:2], bool)                                # the tack's leather tones
    for y, x in zip(*np.nonzero(tack)):
        r, g, b = (int(v) for v in a[y, x, :3])
        brown[y, x] = r + g + b >= 70 and b <= r and r + g + b <= 330
    pb = np.pad(brown, 3)
    hair = np.zeros(a.shape[:2], bool)                                 # the grey-brown of mane, forelock and tail
    for y, x in zip(ys, xs):
        r, g, b = (int(v) for v in a[y, x, :3])
        hair[y, x] = not tack[y, x] and 70 <= r + g + b <= 330 and g / max(r, 1) >= 0.665
    ph = np.pad(hair, 3)
    for y, x in zip(ys, xs):
        r, g, b = (int(v) for v in a[y, x, :3])
        s = r + g + b
        if tack[y, x]:
            if b > r:                                              # the saddle cloth
                out[y, x, :3] = ramp((r, g, b), RED, 70, 190)
            elif brown[y, x] and pb[y:y + 7, x:x + 7].sum() < 16:  # a thin strap: girth, breast strap, bridle, reins
                if pb[y + 2:y + 5, x + 2:x + 5].sum() >= 3:
                    out[y, x, :3] = ramp((r, g, b), RED[1:], 80, 300)
                else:                                              # a lone pixel is no strap: a dun shadow, not a red fleck
                    out[y, x, :3] = [int(round(v * s / 265)) for v in (121, 88, 56)]
            continue                                               # the saddle's leather, its gold edge and the dark lines stay
        if s < 70 or s > 520:
            continue                                               # outline, the eye's dark and its light pixel, hooves
        by_tail = (x - left if rear_left else right - x) < 14
        if hair[y, x] and ph[y:y + 7, x:x + 7].sum() >= 12 and (bottom - y >= LEG_ROWS + 4 or by_tail):
            # mane, forelock and tail: a mass of that grey-brown, and never on the legs (their shadows are the same tone)
            out[y, x, :3] = ramp((r, g, b), MANE, 80, 300)
            continue
        if hair[y, x]:                                             # that grey-brown as a shadow on the coat or a leg: a dun shadow
            n = [int(round(v * s / 265)) for v in (121, 88, 56)]
        else:
            n = [min(255, int(round(v * m))) for v, m in zip((r, g, b), DUN)]
        up = bottom - y
        if s > 330:                                                # the muzzle's pale tones, a step lighter
            n = [min(255, int(v * 1.1)) for v in n]
        elif up < LEG_ROWS:                                        # dark legs, darkest at the hoof
            n = [int(v * (0.42 + 0.58 * up / LEG_ROWS)) for v in n]
        elif up < LEG_ROWS + BELLY_ROWS and left + (right - left) * 0.3 < x < left + (right - left) * 0.62:
            n = [min(255, int(v * 1.12)) for v in n]               # the belly's underside
        out[y, x, :3] = n
    return out


def is_red(c):
    return int(c[0]) >= 2 * int(c[1]) and int(c[0]) >= 60


def is_pink(c):
    r, g, b = (int(v) for v in c[:3])
    return r + g + b > 300 and r > 1.25 * g and b > 0.8 * g


def flip(a):
    return np.ascontiguousarray(a.transpose(1, 0, 2))


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        tib = C.tibia_look(BASE)
        bare = C.tibia_look(BARE)
        rider = S.load_rider("tibia:131")
        grey = np.zeros_like(S.ground_tile("grass"))
        grey[...] = GREY
    n = len(tib.frames["E"])
    same = lambda a, b: bool((np.array(a) == np.array(b)).all())
    print("Tibia's look", BASE, ": south is east flipped corner to corner in", sum(same(flip(np.array(tib.frames['E'][k])), tib.frames['S'][k]) for k in range(n)), "of", n,
          "frames; north is west flipped in", sum(same(flip(np.array(tib.frames['W'][k])), tib.frames['N'][k]) for k in range(n)), "of", n)
    ours = {d: [recolour(f, g, d == "E") for f, g in zip(tib.frames[d], bare.frames[d])] for d in "EW"}
    masks = {d: [tack_mask(f, g) for f, g in zip(tib.frames[d], bare.frames[d])] for d in "EW"}
    masks["S"] = [np.ascontiguousarray(m.T) for m in masks["E"]]
    masks["N"] = [np.ascontiguousarray(m.T) for m in masks["W"]]
    ours["S"] = [flip(f) for f in ours["E"]]
    ours["N"] = [flip(f) for f in ours["W"]]
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    moved = 0
    for d in "NESW":
        for k, f in enumerate(ours[d]):
            Image.fromarray(f).save(OUT / "frames" / f"{d}_{k}.png")
            moved += int(((f[..., 3] > 0) != (np.array(tib.frames[d][k])[..., 3] > 0)).sum())
    print("pixels added, removed or moved against Tibia's frames, all 36 frames:", moved)
    red_out, pink_out, red_in = [], [], []
    for d in "NESW":
        for f, m in zip(ours[d], masks[d]):
            op = f[..., 3] > 0
            red = np.zeros(op.shape, bool)
            pink = np.zeros(op.shape, bool)
            for y, x in zip(*np.nonzero(op)):
                red[y, x], pink[y, x] = is_red(f[y, x]), is_pink(f[y, x])
            red_out.append(int((red & ~m).sum()))
            red_in.append(int((red & m).sum()))
            pink_out.append(int((pink & ~m).sum()))
    print("red pixels outside the tack, per frame (36 frames):", red_out, " total", sum(red_out))
    print("pink pixels outside the tack, muzzle and hooves included, per frame:", pink_out, " total", sum(pink_out))
    print("red pixels on the tack, per frame:", red_in)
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
