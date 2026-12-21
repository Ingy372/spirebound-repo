#!/usr/bin/env python3
"""A small kit for ROUGH item sketches at game size (32x32), for the sketch-first step of the art workflow.

A sketch is a list of parts drawn back to front. Each part is a shape (polygon, thick curve, ellipse or single
pixels) with one 8-tone colour ramp. The kit shades each part from the top-left (the item light of ITEM_RULES I3),
darkens the lower-right edge of every part so parts stay apart (I9), and draws the dark outline.
Sketches show shape, colours and idea only: the picked direction is finished with the item pipeline or the studio.
Everything here is our own drawing; no Tibia pixel or colour is read.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
from outfit_palette import ramp  # noqa: E402

N = 32
SS = 8
OUTLINE = (22, 16, 20)


def R(dark, light, mid=None):
    return ramp(dark, light, mid)


def bez(p0, c, p1, n=24):
    """Points along a quadratic curve from p0 to p1 pulled towards c."""
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]


def circle(cx, cy, r, n=20, a0=0, a1=360):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


class Sketch:
    def __init__(self):
        self.parts = []          # (mask 32x32 bool, ramp, lo, hi, flat tone or None)

    def _mask(self, draw_fn, thresh):
        im = Image.new("L", (N * SS, N * SS), 0)
        draw_fn(ImageDraw.Draw(im))
        a = np.asarray(im, dtype=np.float32).reshape(N, SS, N, SS).mean(axis=(1, 3)) / 255.0
        return a >= thresh

    def _add(self, mask, rmp, lo, hi, tone):
        self.parts.append((mask, rmp, lo, hi, tone))
        return self

    def poly(self, pts, rmp, lo=2, hi=6, tone=None, thresh=0.5):
        p = [(x * SS, y * SS) for x, y in pts]
        return self._add(self._mask(lambda d: d.polygon(p, fill=255), thresh), rmp, lo, hi, tone)

    def line(self, pts, w, rmp, lo=2, hi=6, tone=None, thresh=0.4):
        """A thick curve through pts, w pixels wide (w may change: pass (w0, w1) to taper)."""
        w0, w1 = (w, w) if isinstance(w, (int, float)) else w
        p = [(x * SS, y * SS) for x, y in pts]

        def fn(d):
            n = len(p)
            for i in range(n - 1):
                ww = (w0 + (w1 - w0) * i / max(1, n - 2)) * SS
                d.line([p[i], p[i + 1]], fill=255, width=max(1, round(ww)))
                r = ww / 2
                for q in (p[i], p[i + 1]):
                    d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
        return self._add(self._mask(fn, thresh), rmp, lo, hi, tone)

    def ell(self, cx, cy, rx, ry, rmp, lo=2, hi=6, tone=None, thresh=0.5):
        return self._add(self._mask(lambda d: d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=255),
                                    thresh), rmp, lo, hi, tone)

    def px(self, pts, rmp, tone=6):
        m = np.zeros((N, N), bool)
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                m[y, x] = True
        return self._add(m, rmp, tone, tone, tone)

    def cut(self, pts):
        """Remove a polygon from everything drawn so far (a hole or a notch)."""
        p = [(x * SS, y * SS) for x, y in pts]
        hole = self._mask(lambda d: d.polygon(p, fill=255), 0.5)
        self.parts = [(m & ~hole, r, lo, hi, t) for m, r, lo, hi, t in self.parts]
        return self

    def render(self, outline=True):
        owner = -np.ones((N, N), int)
        for i, (m, *_) in enumerate(self.parts):
            owner[m] = i
        img = np.zeros((N, N, 4), np.uint8)
        for i, (_, rmp, lo, hi, tone) in enumerate(self.parts):
            vis = owner == i
            if not vis.any():
                continue
            ys, xs = np.nonzero(vis)
            if tone is not None:
                t = np.full(len(ys), tone)
            else:
                proj = xs + ys                       # small = top-left = lit
                span = max(1, proj.max() - proj.min())
                t = hi - (proj - proj.min()) / span * (hi - lo)
                for k, (y, x) in enumerate(zip(ys, xs)):
                    dr = (y + 1 >= N or owner[y + 1, x] != i) or (x + 1 >= N or owner[y, x + 1] != i)
                    ul = (y - 1 < 0 or owner[y - 1, x] != i) and (x - 1 < 0 or owner[y, x - 1] != i)
                    if dr and not ul:
                        t[k] -= 1.6
                    elif ul and not dr:
                        t[k] += 1.0
            t = np.clip(np.round(t), 0, 7).astype(int)
            for k, (y, x) in enumerate(zip(ys, xs)):
                img[y, x, :3] = rmp[t[k]]
                img[y, x, 3] = 255
        if outline:
            solid = owner >= 0
            pad = np.pad(solid, 1)
            near = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
            edge = near & ~solid
            img[edge, :3] = OUTLINE
            img[edge, 3] = 255
        return Image.fromarray(img, "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)
