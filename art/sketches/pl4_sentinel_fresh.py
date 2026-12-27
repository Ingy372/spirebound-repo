#!/usr/bin/env python3
"""PL4: the Deep Sentinel drawn again from scratch, ONE picture facing east (Jay, 2026-12-26: "done fighting this
battle, remove this monster or try to draw it again from scratch."). Nothing of the old pillar figure is used.

A new idea on a Tibia build, as mounts and the Ironpurse are made: the heavy build and pose of Tibia's Stone Golem
(look 67: a hulking figure leaning the way every Tibia figure leans, one arm raised) is the body. What is ours:
  * polished white marble where the golem is rough grey rock: its light and shade smoothed and laid in six marble
    tones, with a few dark veins;
  * a guardian's gold: a helm band and crest on the head, a cuff on the raised arm, a belt, a band at the shin;
  * ONE cold blue eye slit at the front of the head (he faces east: seen from his side) and a blue rune on the chest.
Built on a Tibia frame, so every picture stays under .local/ (Q199).

  python art/sketches/pl4_sentinel_fresh.py      # -> .local/review/pl4/fresh/{E_0.png,sample.png}
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
OUT = ROOT / ".local" / "review" / "pl4" / "fresh"
MARBLE = [(70, 60, 56), (112, 98, 90), (156, 142, 128), (198, 186, 170), (230, 222, 206), (252, 249, 240)]
GOLD = [(104, 70, 12), (168, 122, 28), (220, 176, 60), (248, 224, 130)]
BLUE = [(30, 90, 170), (90, 190, 240), (220, 248, 255)]
LINE = (30, 24, 24)


def poly(pts):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    return np.array(m) > 0


def sentinel():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        t = C.tibia_look(67).frames["E"][0]
    op = t[..., 3] > 0
    lum = (t[..., 0].astype(float) * 3 + t[..., 1] * 4 + t[..., 2]) / 8
    # polished, not craggy: each pixel's light is the mean of the stone round it
    pad_l, pad_o = np.pad(np.where(op, lum, 0), 1), np.pad(op, 1).astype(float)
    s = sum(pad_l[1 + dy:65 + dy, 1 + dx:65 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    n = sum(pad_o[1 + dy:65 + dy, 1 + dx:65 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    soft = np.where(op, s / np.maximum(n, 1), 0)
    soft = 0.6 * soft + 0.4 * lum
    lo, hi = np.percentile(soft[op], 4), np.percentile(soft[op], 97)
    cuts = np.percentile(soft[op], [14, 36, 62, 86])              # the tones by rank, so the whole form is modelled
    idx = 1 + np.searchsorted(cuts, soft)
    out = np.zeros_like(t)
    cols = np.array(MARBLE, np.uint8)
    out[op, :3] = cols[idx[op]]
    out[op, 3] = 255
    pd = np.pad(op, 1)
    edge = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    out[edge, :3] = LINE                                              # one crisp outline
    dk = np.pad(op & (lum < 45), 1).astype(int)
    near = sum(dk[1 + dy:65 + dy, 1 + dx:65 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - dk[1:65, 1:65]
    deep = op & ~edge & (lum < 45) & (near >= 4)                      # the clefts between limbs (lines of dark), no lone speckle
    out[deep, :3] = MARBLE[1]
    Y, X = np.mgrid[0:64, 0:64]
    inner = op & ~edge

    def band(pts, shade=True):
        m = poly(pts) & inner
        g = np.clip(np.rint((soft - lo) / (hi - lo) * 3), 0, 3).astype(int) if shade else np.full((64, 64), 2)
        out[m, :3] = np.array(GOLD, np.uint8)[g[m]]
        return m

    band([(9, 10), (22, 8), (23, 11), (9, 13)])                      # the helm's brow band
    band([(13, 3), (16, 3), (19, 8), (12, 8)])                       # its crest
    band([(36, 11), (40, 10), (41, 20), (37, 21)])                   # a cuff on the raised arm
    band([(14, 30), (40, 37), (39, 41), (13, 34)])                   # the belt, across the lean
    band([(44, 49), (60, 50), (60, 53), (44, 52)])                   # a band at the shin
    for x, y, i in ((18, 15, 0), (19, 15, 1), (20, 15, 2), (21, 15, 1), (19, 16, 0), (20, 16, 1), (21, 16, 0)):   # ONE eye slit, at the front
        if inner[y, x]:
            out[y, x, :3] = BLUE[i]
    for x, y, i in ((25, 24, 1), (26, 25, 2), (27, 24, 1), (26, 23, 1), (26, 26, 0), (26, 27, 0), (25, 26, 0), (27, 26, 0)):   # the rune
        if inner[y, x]:
            out[y, x, :3] = BLUE[i]
    for pts in (((28, 30), (30, 33), (29, 36), (32, 39)), ((47, 33), (50, 36), (49, 40)), ((20, 20), (23, 23), (22, 27))):   # veins
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            k = max(abs(x1 - x0), abs(y1 - y0))
            for j in range(k + 1):
                x, y = round(x0 + (x1 - x0) * j / k), round(y0 + (y1 - y0) * j / k)
                if inner[y, x] and tuple(out[y, x, :3]) in [tuple(c) for c in MARBLE[2:]]:
                    out[y, x, :3] = MARBLE[1]
    return out, t


SHIELD = [(14, 26, 78), (26, 50, 124), (44, 86, 170), (86, 136, 210)]
FACE = [(16, 18, 28), (30, 34, 50), (52, 58, 78)]
PLATE = MARBLE[1:]


def guardian():
    """Second idea, after a fresh pair of eyes could not read the first ("arms, legs and torso merge into one pale
    mass ... reads as lying down"): the Stone Golem's build has no clear parts once its rock is polished away. This
    one stands on Tibia's Undead Gladiator (look 306), an armoured undead whose parts read at a glance: a helm, a
    face, a shoulder, a blade, a great shield held in front, a cloak. Ours: the armour is white marble plate, the
    skull is a closed dark faceplate with ONE cold blue eye slit, the red shield and cloak are deep blue with the
    gold fittings kept, the blade pale steel."""
    import colorsys
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        t = C.tibia_look(306).frames["E"][0]
    lum = (t[..., 0].astype(float) * 3 + t[..., 1] * 4 + t[..., 2]) / 8
    out = np.zeros_like(t)
    groups = {}
    for y in range(64):
        for x in range(64):
            p = t[y, x]
            if p[3] == 0:
                continue
            h, sa, v = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255)
            h *= 360
            if v < 0.2:
                out[y, x] = (*LINE, 255)
                continue
            face = 26 <= x <= 36 and 29 <= y <= 36
            if face:
                ramp = FACE
            elif h < 15 or h > 335:
                ramp = SHIELD
            elif sa < 0.18 or 150 < h < 300:
                out[y, x] = (int(p[0] * 0.92), int(p[1] * 0.98), min(255, int(p[2] * 1.06)), 255)      # the blade: pale steel
                continue
            elif y >= 45 and x <= 53:
                ramp = GOLD                                           # the shield's fittings stay gold
            else:
                ramp = PLATE
            groups.setdefault(id(ramp), []).append((y, x, ramp))
    for cells in groups.values():
        ls = np.array([lum[y, x] for y, x, _ in cells])
        order = ls.argsort().argsort() / max(1, len(ls) - 1)          # by rank: every tone of the ramp is used
        for (y, x, ramp), r in zip(cells, order):
            out[y, x] = (*ramp[min(len(ramp) - 1, int(r * len(ramp)))], 255)
    for x, y, i in ((33, 32, 0), (34, 32, 1), (35, 32, 2), (36, 32, 1), (34, 33, 0), (35, 33, 1)):       # ONE eye slit, at the front
        if out[y, x, 3]:
            out[y, x] = (*BLUE[i], 255)
    return out, t


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, t = guardian()
    Image.fromarray(f).save(OUT / "E_0.png")
    im = Image.new("RGBA", (12 + 2 * 400, 500), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Deep Sentinel, drawn again from scratch, facing east. Game size first, then enlarged.", fill=(255, 255, 255))
    for i, (label, c) in enumerate((("NEW: the Deep Sentinel", Image.fromarray(f)), ("Tibia's Undead Gladiator, whose build it stands on", Image.fromarray(t)))):
        im.alpha_composite(c, (12 + i * 400, 24))
        d.text((84 + i * 400, 50), label, fill=(255, 255, 255))
        im.alpha_composite(c.resize((384, 384), Image.NEAREST), (12 + i * 400, 100))
    im.convert("RGB").save(OUT / "sample.png")
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    c.resize((384, 384), Image.NEAREST).convert("RGB").save(OUT / "ours_only.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
