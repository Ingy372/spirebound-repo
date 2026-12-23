#!/usr/bin/env python3
"""A kit for ROUGH creature sketches at game size (64x64), for the sketch-first step (CLAUDE.md "Sketch first").

A sketch is one of our own approved figures used as a mannequin (its standing south and east frames, recoloured),
plus parts placed in FIGURE SPACE: (side, fwd, h) = pixels to the figure's right, pixels ahead of it, pixels above the
ground. The kit projects each part into the south and the east view the way the game's figures lie on the canvas
(height runs up and to the left), so an idea is described once and both views agree. Parts behind the figure in a view
are drawn under the mannequin, the rest over it. Depth is drawn at under half size (a figure is thin front to back),
so what changes the east outline is what sticks out ahead, behind or above; what changes the south outline is what
sticks out to the sides or above. A figure with no mannequin is built from parts alone.

Flames are the exception (art/JAY_SAID.md, 2026-12-22): they stand straight up and down on the screen.
Sketches show shape, colours and idea only; nothing here is a finished sprite. No Tibia pixel or colour is read.
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketchkit as K  # noqa: E402

K.N = 64
ROOT = K.ROOT
R = K.R
OUTLINE = K.OUTLINE

# how each mannequin lies on its canvas: where its feet stand, and how far one pixel of height moves it left and up
BODIES = {
    "man": dict(G=(55, 60), hx=0.68, hy=0.78),          # the townsfolk and watch bodies (art/models/humanoid.py)
    "big": dict(G=(50, 55), hx=0.38, hy=0.89),          # the tall armoured bodies (the Oathkeeper)
}
# heights of a "man": foot 0, knee 8, hand 14, hip 15, belt 17, shoulder 25, chin 27, head 32, crown 37


class Fig:
    def __init__(self, mannequin=None, body="man", scale=1.0):
        self.man = mannequin
        self.b = BODIES[body]
        self.s = scale
        self.parts = []                 # (depth_S, depth_E, kind, args)
        self.tints = []
        self.erase = {"S": [], "E": [], "W": []}
        self.raw = {"S": [], "E": [], "W": []}   # screen-space extras: (front, fn(sketch))

    # ---- projection
    def p(self, view, pt):
        side, fwd, h = (v * self.s for v in pt)
        gx, gy = self.b["G"]
        if view == "S":
            return gx - side - self.b["hx"] * h, gy + 0.45 * fwd - self.b["hy"] * h
        if view == "W":                 # facing west: ahead is to the left, the figure's right side is the far side
            return gx - fwd - self.b["hx"] * h, gy - 0.45 * side - self.b["hy"] * h
        return gx + fwd - self.b["hx"] * h, gy + 0.45 * side - self.b["hy"] * h

    @staticmethod
    def _depth(pts):
        return sum(q[1] for q in pts) / len(pts), sum(q[0] for q in pts) / len(pts)

    def _add(self, kind, pts, front, *a):
        ds, de = self._depth(pts)
        self.parts.append((ds, de, front, kind, pts, a))
        return self

    # ---- parts in figure space
    def rod(self, a, b, w, rmp, front=None, lo=2, hi=6, tone=None):
        return self._add("rod", [a, b], front, w, rmp, lo, hi, tone)

    def curve(self, pts, w, rmp, front=None, lo=2, hi=6, tone=None):
        return self._add("rod", list(pts), front, w, rmp, lo, hi, tone)

    def ball(self, c, r, rmp, front=None, lo=2, hi=6, tone=None, ry=None):
        return self._add("ball", [c], front, r, ry or r, rmp, lo, hi, tone)

    def plate(self, pts, rmp, front=None, lo=2, hi=6, tone=None):
        return self._add("plate", list(pts), front, rmp, lo, hi, tone)

    def dots(self, pts, rmp, tone=6, front=True):
        return self._add("dots", list(pts), front, rmp, tone)

    def flame(self, c, size=1.0, front=None, cold=False):
        return self._add("flame", [c], front, size, cold)

    # ---- the mannequin
    def tint(self, pick, rmp, lo=1, hi=6, rows=None, keep=None):
        """Recolour the mannequin's pixels that `pick(h, s, v)` chooses (h in degrees) with a ramp, keeping their light.
        rows=(y0, y1) limits it to those rows of the canvas (legs only); keep = a ramp whose pixels are left alone."""
        self.tints.append((pick, rmp, lo, hi, rows, keep))
        return self

    def cut(self, view, poly):
        self.erase[view].append(poly)
        return self

    def screen(self, view, fn, front=True):
        self.raw[view].append((front, fn))
        return self

    # ---- drawing
    def _mannequin(self, view):
        if not self.man:
            return None
        a = np.array(Image.open(ROOT / "art" / "output" / self.man / "frames" / f"{view}_0.png").convert("RGBA"))
        rgb = a[..., :3].astype(float) / 255
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        hsv = np.zeros_like(rgb)
        for y, x in zip(*np.nonzero(a[..., 3])):
            hsv[y, x] = colorsys.rgb_to_hsv(*rgb[y, x])
        for pick, rmp, lo, hi, rows, keep in self.tints:
            m = np.zeros(a.shape[:2], bool)
            kept = {tuple(c) for c in keep} if keep else ()
            for y, x in zip(*np.nonzero(a[..., 3])):
                if rows and not (rows[0] <= y < rows[1]):
                    continue
                if kept and tuple(int(c) for c in a[y, x, :3]) in kept:
                    continue
                h, s, v = hsv[y, x]
                m[y, x] = lum[y, x] > 0.13 and bool(pick(h * 360, s, v))
            if m.any():
                l0, l1 = lum[m].min(), lum[m].max()
                t = np.clip(np.round(lo + (lum - l0) / max(1e-6, l1 - l0) * (hi - lo)), 0, 7).astype(int)
                for y, x in zip(*np.nonzero(m)):
                    a[y, x, :3] = rmp[t[y, x]]
        if self.erase[view]:
            from PIL import ImageDraw
            mk = Image.new("L", (64, 64), 0)
            for poly in self.erase[view]:
                ImageDraw.Draw(mk).polygon(poly, fill=255)
            a[np.asarray(mk) > 0] = 0
        return Image.fromarray(a)

    def _layer(self, view, want_front):
        sk = K.Sketch()
        fl = []
        dep = (lambda q: q[0]) if view == "S" else (lambda q: q[1]) if view == "E" else (lambda q: -q[1])
        order = sorted(self.parts, key=dep)
        for ds, de, front, kind, pts, a in order:
            d = ds if view == "S" else de if view == "E" else -de
            is_front = front if front is not None else d >= 0
            if (is_front if is_front == 2 else bool(is_front)) != want_front:
                continue
            sp = [self.p(view, q) for q in pts]
            if kind == "rod":
                w, rmp, lo, hi, tone = a
                sk.line(sp, w, rmp, lo=lo, hi=hi, tone=tone)
            elif kind == "ball":
                r, ry, rmp, lo, hi, tone = a
                sk.ell(sp[0][0], sp[0][1], r * self.s, ry * self.s, rmp, lo=lo, hi=hi, tone=tone)
            elif kind == "plate":
                rmp, lo, hi, tone = a
                sk.poly(sp, rmp, lo=lo, hi=hi, tone=tone)
            elif kind == "dots":
                rmp, tone = a
                sk.px([(round(x), round(y)) for x, y in sp], rmp, tone=tone)
            elif kind == "flame":
                fl.append((sp[0], a[0] * self.s, a[1]))
        for front, fn in self.raw[view]:
            if front == want_front:
                fn(sk)
        im = sk.render() if sk.parts else Image.new("RGBA", (64, 64))
        for (x, y), size, cold in fl:
            im.alpha_composite(flame_image(x, y, size, cold))
        return im

    def render(self, view):
        if getattr(self, "round", False):                  # a round thing looks the same from the south and the east
            view = "S"
        out = Image.new("RGBA", (64, 64))
        out.alpha_composite(self._layer(view, False))
        m = self._mannequin(view)
        if m:
            out.alpha_composite(m)
        out.alpha_composite(self._layer(view, True))
        out.alpha_composite(self._layer(view, 2))           # front=2: over the flames too (the bars of a cage)
        return out


HOT = R((120, 14, 0), (255, 250, 210), (255, 140, 24))
COLD = R((10, 40, 110), (235, 252, 255), (70, 170, 240))


def flame_image(x, y, size=1.0, cold=False):
    """An upright flame whose foot is at (x, y): a teardrop in clean bands, rim to white-hot core, no outline."""
    sk = K.Sketch()
    rmp = HOT if cold is False else COLD if cold is True else cold       # `cold` may also be a ramp of its own
    for k, (w, h, tone) in enumerate(((3.6, 12, 2), (2.7, 9, 4), (1.8, 6.2, 6), (0.9, 3.4, 7))):
        w, h = w * size, h * size
        sk.poly([(x, y - h), (x + w * 0.55, y - h * 0.45), (x + w, y - h * 0.2), (x + w * 0.7, y + 0.6),
                 (x - w * 0.7, y + 0.6), (x - w, y - h * 0.2), (x - w * 0.55, y - h * 0.45)], rmp, tone=tone, thresh=0.4)
    return sk.render(outline=False)


# ---- hue pickers for tint()
def hue(a, b, smin=0.18):
    return lambda h, s, v: s >= smin and (a <= h <= b if a <= b else (h >= a or h <= b))


def grey(smax=0.18, vmin=0.0):
    return lambda h, s, v: s < smax and v >= vmin


def anything(h, s, v):
    return True


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)
