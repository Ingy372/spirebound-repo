#!/usr/bin/env python3
"""PL4 / HL9, the Keep Warden, the Drowned Warden and the Hornguard, each stood on a different big Tibia figure, the
way Jay approved for the Vault Warden ("approve pl4-vault-warden-on-tibia-warrior", 2026-12-25): the camera, stance
and grip are the Tibia figure's; the materials, colours and marks are ours.

The base frames are read from the local Tibia files when this runs; nothing made from them is committed (pictures go
under .local/). Standing, four views each.

  python art/sketches/pl4_guards.py [keep drowned hornguard]      # -> .local/review/pl4/guards/<name>/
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
from pl4_cousins_finish import H, LINE, font  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "guards"
STEEL = H("#2c3440 #465264 #64728a #8494ac #a6b4c8 #c8d2e0 #e8eef6")
ROYAL = H("#0e1a4a #162a72 #203c9c #3054c0 #4c74dc #7c9cf0")
GOLD = H("#5a3a0c #8a5c12 #b8841c #dcaa2c #f2cc4c #fbe58a")
SEA = H("#0c2428 #14383c #1e5054 #2c6c6c #428a86 #62aaa0 #8ccabc")
KELP = H("#0e1c10 #183018 #244824 #346232 #4a7e42")
RUST = H("#3a1a0c #5c2a12 #80401a #a45a26 #c47a3a #de9c58")
BONE = H("#6a5c48 #8c7c62 #b0a080 #d0c4a4 #ece4cc #fbf6e8")
BRONZE = H("#3a2408 #5c3c10 #82581c #a8782c #c89a44 #e2bc68 #f4dc98")
OXRED = H("#2e0a0a #4c1010 #6e1a16 #902620 #b03a2e #cc5a48")
DARK = H("#141418 #202028 #2e2e3a #40404e #565666")
GLOW = (255, 190, 70)


def cls_keep(h, s, v, l):
    if s < 0.13:
        return "steel"                      # the stone maul and the plates: bright steel
    if 180 <= h <= 260:
        return "plate"                      # his hide: steel plate
    if h < 55 and v < 0.5:
        return "cloth"                      # leather: the keep's blue
    if (h < 55 or h > 330) and v >= 0.5:
        return "gold" if s > 0.3 else "steel"
    return "plate"


def cls_drowned(h, s, v, l):
    if 150 <= h <= 250 and s < 0.47 and v > 0.58:
        return "rust"                       # the ice club: his rusted anchor shank
    if 170 <= h <= 250:
        return "sea"                        # his hide: sea-green plate
    if 30 <= h <= 65 and s < 0.38 and v > 0.7:
        return "bone"                       # horns: barnacled bone
    if h < 65 and s >= 0.3:
        return "kelp"                       # the fur: a cloak of kelp
    return "sea" if v > 0.35 else "dark"


def cls_hornguard(h, s, v, l):
    if 25 <= h <= 70 and s < 0.3 and v > 0.78:
        return "bone"                       # the tusks: his horns
    if 36 <= h <= 75 and s >= 0.3:
        return "ox"                         # the fur mantle: the ox-red cloak
    if (h < 20 or h > 330) and s > 0.45:
        return "ox"
    if v < 0.3:
        return "dark"
    return "bronze"                         # hide and leather: bronze plate


GUARDS = {
    "keep": dict(title="The Keep Warden", look=1120, cls=cls_keep,
                 ramps=dict(steel=(STEEL, 1, 6), plate=(STEEL, 0, 5), cloth=(ROYAL, 0, 5), gold=(GOLD, 1, 5))),
    "drowned": dict(title="The Drowned Warden", look=257, cls=cls_drowned,
                    ramps=dict(rust=(RUST, 0, 5), sea=(SEA, 0, 6), bone=(BONE, 1, 5), kelp=(KELP, 0, 4), dark=(DARK, 0, 3))),
    "hornguard": dict(title="The Hornguard", look=858, cls=cls_hornguard,
                      ramps=dict(bone=(BONE, 1, 5), ox=(OXRED, 0, 5), dark=(DARK, 0, 4), bronze=(BRONZE, 0, 6))),
}


def base(look, view, step=0):
    import construct as C
    return np.array(C.tibia_look(look).frames[view][step]).copy()


def tone(ramp, t, lo, hi):
    return ramp[int(round(lo + max(0.0, min(1.0, t)) * (hi - lo)))]


SPAN = {}


def guard(name, view, step=0):
    G = GUARDS[name]
    w = base(G["look"], view, step)
    a = w.copy()
    kind = np.full((64, 64), "", "U8")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        if l < 30:
            kind[y, x] = "line"
        elif r > 200 and 90 < g < 190 and b < 90 and name != "hornguard":
            kind[y, x] = "eye"
        else:
            kind[y, x] = G["cls"](h * 360, s, v, l)
    for k, (ramp, lo, hi) in G["ramps"].items():
        m = kind == k
        if not m.any():
            continue
        if step == 0 or (name, view, k) not in SPAN:               # the standing frame sets each colour's range, so
            SPAN[name, view, k] = (np.percentile(lum[m], 4), np.percentile(lum[m], 96))   # tones never flicker through the walk
        p0, p1 = SPAN[name, view, k]
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "line", :3] = LINE
    a[kind == "eye", :3] = GLOW
    return a


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def sheet(name):
    G = GUARDS[name]
    d0 = OUT / name
    d0.mkdir(parents=True, exist_ok=True)
    new = {v: guard(name, v) for v in "NESW"}
    for v, f in new.items():
        Image.fromarray(f).save(d0 / f"{v}_0.png")
    im = Image.new("RGBA", (4 * 262 + 30, 150 + 262 + 150), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), f"{G['title']}, stood on a big Tibia figure: north, east, south, west", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE: new", fill="white", font=font(12))
    d.text((420, 40), "game size: the Tibia figure he stands on", fill="white", font=font(12))
    for j, v in enumerate("NESW"):
        im.alpha_composite(cell(new[v], 1), (16 + j * 74, 58))
        im.alpha_composite(cell(base(G["look"], v), 1), (420 + j * 74, 58))
        im.alpha_composite(cell(new[v], 4), (16 + j * 262, 150))
        im.alpha_composite(cell(base(G["look"], v), 2), (16 + j * 262, 420))
    d.text((16, 132), "enlarged: new", fill="white", font=font(13))
    im.convert("RGB").save(d0 / "sheet.png")
    print(d0 / "sheet.png")


def no_specks(f, most=8):
    """Clear any group of up to `most` pixels that touches nothing else (the lead, 2026-12-26: the dark dash under the
    Keep Warden's fifth step east is a stray mark, not his look)."""
    f = f.copy()
    seen = np.zeros((64, 64), bool)
    for y0, x0 in zip(*np.nonzero(f[..., 3] > 0)):
        if seen[y0, x0]:
            continue
        grp, todo = [], [(y0, x0)]
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            grp.append((y, x))
            for j in (-1, 0, 1):
                for i in (-1, 0, 1):
                    yy, xx = y + j, x + i
                    if 0 <= yy < 64 and 0 <= xx < 64 and f[yy, xx, 3] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        todo.append((yy, xx))
        if len(grp) <= most:
            for y, x in grp:
                f[y, x] = 0
    return f


def walk(name):
    """The eight walking steps in each direction, as frames, a steps sheet and two lossless films."""
    sys.path.insert(0, str(HERE.parent / "workbench"))
    import clearfilm
    d0 = OUT / name
    (d0 / "frames").mkdir(parents=True, exist_ok=True)
    fr = {}
    for v in "NESW":
        for i in range(9):
            fr[v, i] = guard(name, v, i)
            if i:                                                    # a stray mark of a few pixels off the body is no part of him
                fr[v, i] = no_specks(fr[v, i])
            Image.fromarray(fr[v, i]).save(d0 / "frames" / f"{v}_{i}.png")
    im = Image.new("RGBA", (8 * 68 + 30, 4 * 68 + 40), (50, 50, 54, 255))
    ImageDraw.Draw(im).text((16, 8), "the walk at game size: 8 steps, north, east, south, west", fill="white", font=font(13))
    for r_, v in enumerate("NESW"):
        for i in range(1, 9):
            im.alpha_composite(cell(fr[v, i], 1), (16 + (i - 1) * 68, 30 + r_ * 68))
    im.convert("RGB").save(d0 / "steps.png")
    for z in (1, 4):
        pics = []
        for i in list(range(1, 9)) * 3:
            c = Image.new("RGBA", (4 * 64 * z, 64 * z), (128, 128, 128, 255))
            for j, v in enumerate("NESW"):
                c.alpha_composite(cell(fr[v, i], z), (j * 64 * z, 0))
            pics.append(np.array(c.convert("RGB")))
        clearfilm.save(pics, str(d0 / f"walk_{z}x.webp"), 110)
    same = all((fr[v, 0] == guard(name, v, 0)).all() for v in "NESW")
    print(name, "standing frames unchanged by the walk code:", same, "|", d0 / "steps.png")


if __name__ == "__main__":
    if sys.argv[1:2] == ["walk"]:
        for n in sys.argv[2:]:
            walk(n)
    else:
        for n in sys.argv[1:] or GUARDS:
            sheet(n)
