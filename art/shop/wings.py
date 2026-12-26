#!/usr/bin/env python3
"""The Spire Shop's three launch wings (roadmap SH5), one east frame each, for Jay's look.

  python art/shop/wings.py           builds art/shop/out/wings_<name>/E_0.png (the wings alone), worn.png and sheet.png

Drawn from nothing: each wing is a fan of feathers (or panes, or flames) laid from the longest at the back to the
shortest in front, each with a lit upper edge and a dark under edge, then one dark outline round the whole wing.
Facing east the wearer's back is to the left of the picture, so the near wing fans down and left and the far wing
shows up and left behind the head, shorter and a tone darker. The sheet shows them worn by our own Vanguard.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import shopkit as K  # noqa: E402

WEARER = ROOT / "art" / "output" / "vanguard" / "frames" / "E_0.png"
NEAR_ROOT, FAR_ROOT = (33, 44), (31, 38)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def feather(d, root, ang, length, width, fill, lit, dark):
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    mid = (root[0] + dx * length * 0.62, root[1] + dy * length * 0.62)
    tip = (root[0] + dx * length, root[1] + dy * length)
    up = (mid[0] - px * width, mid[1] - py * width)
    lo = (mid[0] + px * width, mid[1] + py * width)
    d.polygon([root, up, tip, lo], fill=fill)
    d.line([root, lo, tip], fill=dark)
    d.line([root, up, tip], fill=lit)


def fan(im, root, angles, lengths, width, tones, far=False):
    """tones: list of (fill, lit, dark), cycled feather by feather; the far wing uses each tone's dark as its fill."""
    d = ImageDraw.Draw(im)
    order = sorted(range(len(angles)), key=lambda i: -lengths[i])
    for n, i in enumerate(order):
        fill, lit, dark = tones[i % len(tones)]
        if far:
            fill, lit = dark, fill
        feather(d, root, angles[i], lengths[i], width, fill, lit, dark)


def outline(a, colour):
    solid = a[..., 3] > 0
    edge = np.zeros_like(solid)
    edge[1:, :] |= solid[:-1, :]; edge[:-1, :] |= solid[1:, :]; edge[:, 1:] |= solid[:, :-1]; edge[:, :-1] |= solid[:, 1:]
    a[edge & ~solid] = colour
    return a


def spread(a0, a1, n):
    return [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]


def build(tones, n, width, out, long=24.0, veins=None, sparks=None):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    # the far wing: up and left behind the head, shorter
    ang = spread(196, 262, n)
    fan(im, FAR_ROOT, ang, [long * 0.74 * (1.0 - 0.45 * (i / (n - 1)) ** 1.5) for i in range(n)], width * 0.9, tones, far=True)
    # the near wing: from straight back round to down
    ang = spread(172, 104, n)
    fan(im, NEAR_ROOT, ang, [long * (1.0 - 0.50 * (i / (n - 1)) ** 1.4) for i in range(n)], width, tones)
    a = np.array(im)
    if veins:
        v = Image.fromarray(a)
        d = ImageDraw.Draw(v)
        for root, angs, ln in ((NEAR_ROOT, spread(172, 104, n), long), (FAR_ROOT, spread(196, 262, n), long * 0.74)):
            for i, g in enumerate(angs):
                L = ln * (1.0 - 0.5 * (i / (n - 1)) ** 1.4) * 0.8
                d.line([root, (root[0] + math.cos(math.radians(g)) * L, root[1] + math.sin(math.radians(g)) * L)], fill=veins)
        b = np.array(v)
        keep = a[..., 3] > 0
        a[keep] = b[keep]
    a = outline(a, out)
    for (x, y), c in (sparks or {}).items():
        a[y, x] = c
    return a


def raven():
    t = [(rgb("23263c"), rgb("6e7abc"), rgb("0e0f1a")), (rgb("2e3250"), rgb("7682c4"), rgb("14162a")), (rgb("1a1c2e"), rgb("5a64a0"), rgb("0a0a14"))]
    return build(t, 7, 2.6, rgb("08080e"))


def ember():
    t = [(rgb("f0641a"), rgb("ffd45a"), rgb("a8280c")), (rgb("ff8a22"), rgb("fff0a0"), rgb("c43c0e")), (rgb("d84812"), rgb("ffb43c"), rgb("8a1c08"))]
    sp = {(6, 36): rgb("ffd45a"), (9, 58): rgb("ff8a22"), (13, 22): rgb("ffb43c"), (4, 50): rgb("f0641a"), (18, 60): rgb("ffd45a")}
    return build(t, 6, 3.0, rgb("4a0e06"), sparks=sp)


def glass():
    t = [(rgb("a8e0f0"), rgb("ffffff"), rgb("6aa4c8")), (rgb("c4eef8"), rgb("ffffff"), rgb("7eb6d6"))]
    return build(t, 4, 4.2, rgb("2c4a70"), long=25.0, veins=rgb("eefcff"))


SETS = {"raven": ("Raven wings", raven), "ember": ("Ember wings", ember), "glass": ("Glass wings", glass)}

if __name__ == "__main__":
    who = Image.open(WEARER).convert("RGBA")
    for key, (title, fn) in SETS.items():
        a = fn()
        d = ROOT / "art" / "shop" / "out" / f"wings_{key}"
        d.mkdir(parents=True, exist_ok=True)
        Image.fromarray(a).save(d / "E_0.png")
        worn = Image.fromarray(a)
        worn.alpha_composite(who)
        worn.save(d / "worn.png")
        K.sheet(np.array(worn), f"{title} (worn by the Vanguard, facing east)", d / "sheet.png")
        print("wrote", d)
