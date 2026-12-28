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
  * the tack mask is that difference cut to its joined pieces of 12 pixels or more that are not at the rear end
    (third round: the bare difference also held specks on a hind leg, where the two horses merely differ);
  * outside the tack: the coat takes only the dun ramp (each tone multiplied the same way, so no shading is lost),
    darker toward the hoof, a step lighter under the belly; mane, forelock and tail take only the Fell Pony's
    blue-black ramp; muzzle and hooves only warm cream to tan; the eye is dark with one light pixel; the outline
    stays Tibia's;
  * inside the tack: the saddle cloth's blue -> our red, its dark edging lines -> a red border, its thin gold line
    kept; the thin leather straps (girth, breast strap, the bridle's cheek strap, the reins) -> our red; the
    saddle's leather stays; the loose strap bits at the withers, where saddle meets mane, are dark.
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
CREAM = [(150, 116, 82), (174, 140, 102), (198, 166, 126), (222, 194, 154)]            # muzzle and hooves, tan to cream
RED = [(74, 16, 18), (120, 24, 26), (168, 38, 36), (204, 62, 52)]                   # our tack red
LEG_ROWS, BELLY_ROWS = 13, 5


def ramp(c, tones, lo, hi):
    s = sum(int(v) for v in c)
    t = (s - lo) / max(1, hi - lo)
    return tones[max(0, min(len(tones) - 1, int(t * len(tones))))]


def components(m):
    seen = np.zeros_like(m)
    out = []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]:
            continue
        st, comp = [(y, x)], []
        seen[y, x] = True
        while st:
            cy, cx = st.pop()
            comp.append((cy, cx))
            for ny in (cy - 1, cy, cy + 1):
                for nx in (cx - 1, cx, cx + 1):
                    if 0 <= ny < 64 and 0 <= nx < 64 and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        st.append((ny, nx))
        out.append(comp)
    return out


def tack_mask(f, bare, rear_left):
    """where the tack really lies. Tibia's tacked horse (438) differs from the same frame of its bare horse (436) at
    the tack, and here and there on a leg where the two horses merely differ. So the difference is cut to its joined
    pieces of 12 pixels or more that are not at the animal's rear end: the saddle with its cloth and girth, the reins
    and breast strap, the bridle and noseband. Returns the mask and how many stray pixels were cut away."""
    a = np.array(f)
    diff = (a != np.array(bare)).any(-1) & (a[..., 3] > 0)
    xs = np.nonzero((a[..., 3] > 0).any(0))[0]
    left, right = xs.min(), xs.max()
    rear = lambda x: (x - left if rear_left else right - x) < 0.12 * (right - left)
    keep = np.zeros_like(diff)
    for comp in components(diff):
        if len(comp) >= 12 and not all(rear(x) for _, x in comp):
            for y, x in comp:
                keep[y, x] = True
    return keep, int(diff.sum() - keep.sum())


def recolour(f, bare, rear_left):
    """one east or west frame: colours only, by place. Outside the tack: the coat takes only the dun ramp, mane and tail
    only the blue-black ramp, muzzle and hooves only cream to tan, the eye is dark with one light pixel, the outline
    stays Tibia's. Inside the tack: the cloth and its edging and the straps go red, leather and gold stay."""
    a = np.array(f)
    out = a.copy()
    op = a[..., 3] > 0
    tack, _ = tack_mask(f, bare, rear_left)
    ys, xs = np.nonzero(op)
    top, bottom, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    S = a[..., :3].astype(int).sum(-1)
    blue = tack & (a[..., 2].astype(int) > a[..., 0].astype(int))
    brown = tack & (S >= 70) & (S <= 330) & ~blue                      # the tack's leather tones
    pb, pbl = np.pad(brown, 3), np.pad(blue, 6)
    leather = np.zeros_like(brown)                                     # the saddle itself: a mass of leather
    for y, x in zip(*np.nonzero(brown)):
        leather[y, x] = pb[y:y + 7, x:x + 7].sum() >= 16
    comps = components(leather)                                        # only its largest mass is the saddle; a knot of bridle straps is not
    leather = np.zeros_like(brown)
    if comps:
        for y, x in max(comps, key=len):
            leather[y, x] = True
    pl = np.pad(leather, 3)
    saddle_top = int(np.nonzero(leather.any(1))[0].min()) if leather.any() else 0
    hair = op & ~tack & (S >= 70) & (S <= 330) & (a[..., 1].astype(int) * 1000 >= a[..., 0].astype(int) * 665)
    ph = np.pad(hair, 3)
    shadow = lambda s: [int(round(v * s / 265)) for v in (121, 88, 56)]
    for y, x in zip(ys, xs):
        r, g, b = (int(v) for v in a[y, x, :3])
        s = r + g + b
        if tack[y, x]:
            by_cloth = pbl[y:y + 13, x:x + 13].any()
            if blue[y, x]:                                         # the saddle cloth
                out[y, x, :3] = ramp((r, g, b), RED, 70, 190)
            elif brown[y, x] and not leather[y, x]:                # a thin strap: girth, breast strap, bridle, reins
                gold = r >= 100 and g * 100 >= r * 66                 # the straps' own browns are darker than this
                if gold:
                    pass                                           # the saddle's and the cloth's thin gold line stays
                elif pb[y + 2:y + 5, x + 2:x + 5].sum() < 3:
                    out[y, x, :3] = shadow(s)                      # a lone pixel is no strap: a dun shadow, not a red fleck
                elif pl[y:y + 7, x:x + 7].any() and y < saddle_top + 3 and not by_cloth:
                    out[y, x, :3] = (38, 30, 26)                   # loose bits at the withers, where saddle meets mane: dark
                else:
                    out[y, x, :3] = ramp((r, g, b), RED[1:], 80, 300)
            elif 12 <= s < 70 and by_cloth:                        # the cloth's edging: a red border in place of dark lines
                inside = 0 < y < 63 and 0 < x < 63 and op[y - 1, x] and op[y + 1, x] and op[y, x - 1] and op[y, x + 1]
                if inside:
                    out[y, x, :3] = RED[1] if s >= 34 else RED[0]
            continue                                               # the saddle's leather, its gold line and other dark lines stay
        if s < 70 or s > 520:
            continue                                               # outline, the eye, the hooves' lightest tone
        if s > 330:                                                # muzzle and hooves: warm cream to tan, no pink, no green
            out[y, x, :3] = ramp((r, g, b), CREAM, 330, 520)
            continue
        by_tail = (x - left if rear_left else right - x) < 14
        if hair[y, x] and ph[y:y + 7, x:x + 7].sum() >= 12 and (bottom - y >= LEG_ROWS + 4 or by_tail):
            # mane, forelock and tail: a mass of that grey-brown, and never on the legs (their shadows are the same tone)
            out[y, x, :3] = ramp((r, g, b), MANE, 80, 300)
            continue
        if hair[y, x]:                                             # that grey-brown as a shadow on the coat or a leg
            n = shadow(s)
        else:
            n = [min(255, int(round(v * m))) for v, m in zip((r, g, b), DUN)]
        up = bottom - y
        if up < LEG_ROWS:                                          # dark legs, darkest at the hoof
            n = [int(v * (0.42 + 0.58 * up / LEG_ROWS)) for v in n]
        elif up < LEG_ROWS + BELLY_ROWS and left + (right - left) * 0.3 < x < left + (right - left) * 0.62:
            n = [min(255, int(v * 1.12)) for v in n]               # the belly's underside
        out[y, x, :3] = n
    # the eye: dark with one light pixel. A light pixel standing nearly alone in the upper half is the eye's
    rgb = a[..., :3].astype(int)
    light = op & (rgb.min(-1) >= 150) & (rgb.max(-1) - rgb.min(-1) <= 40)     # a neutral white or light grey: only the eye has it
    eye = list(zip(*np.nonzero(light)))
    eye.sort(key=lambda p: -int(out[p[0], p[1], :3].astype(int).sum()))
    for y, x in eye[1:]:
        out[y, x, :3] = (40, 34, 36)
    return out, len(eye)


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
    done = {d: [recolour(f, g, d == "E") for f, g in zip(tib.frames[d], bare.frames[d])] for d in "EW"}
    ours = {d: [o for o, _ in done[d]] for d in "EW"}
    cut = {d: [tack_mask(f, g, d == "E") for f, g in zip(tib.frames[d], bare.frames[d])] for d in "EW"}
    masks = {d: [m for m, _ in cut[d]] for d in "EW"}
    print("stray pixels cut out of the tack mask (legs where Tibia's two horses merely differ), east then west frames:", [n for _, n in cut["E"]], [n for _, n in cut["W"]])
    print("joined pieces of tack per frame, east then west:", [len(components(m)) for m in masks["E"]], [len(components(m)) for m in masks["W"]])
    print("light eye pixels found per frame before all but one were darkened, east then west:", [n for _, n in done["E"]], [n for _, n in done["W"]])
    rear_red = []
    for d in "EW":
        for f in ours[d]:
            xs = np.nonzero((f[..., 3] > 0).any(0))[0]
            lo, hi = xs.min(), xs.max()
            cols = range(lo, lo + int(0.12 * (hi - lo))) if d == "E" else range(hi - int(0.12 * (hi - lo)) + 1, hi + 1)
            rear_red.append(sum(1 for x in cols for y in range(64) if f[y, x, 3] and is_red(f[y, x])))
    print("red pixels at the rear end (rump, tail, hind leg), per east and west frame:", rear_red)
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
