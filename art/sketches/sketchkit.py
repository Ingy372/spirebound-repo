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


# ---------------------------------------------------------------------------------------------------------------------
# The finishing pass (2026-12-20, AR5): the picked sketch redrawn with half-tone steps (15 tones a ramp), material
# texture (wood grain, weave, soot), hand-placed folds and glints, a tinted outline and a slightly muted palette, so
# the icon sits beside ordinary items in a backpack. Still our own drawing only.
# ---------------------------------------------------------------------------------------------------------------------
def bres(p0, p1):
    """The pixels of a straight one-pixel line."""
    (x0, y0), (x1, y1) = (round(p0[0]), round(p0[1])), (round(p1[0]), round(p1[1]))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err, out = dx + dy, []
    while True:
        out.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _hash(a, b=0):
    n = (int(a) * 73856093) ^ (int(b) * 19349663) ^ 0x9E3779B9
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


class Fine(Sketch):
    def __init__(self, mute=0.14):
        super().__init__()
        self.opt, self.adjs, self.mute = {}, [], mute

    def o(self, **k):
        """Options for the part just drawn: tex=amount of grain, grain=(dx, dy) its direction, ol=False no outline."""
        self.opt[len(self.parts) - 1] = k
        return self

    def pix(self, pts, rmp, lo=2, hi=6, tone=None):
        """A part given as exact pixels (pixel-perfect limbs and lines), shaded like any other part."""
        m = np.zeros((N, N), bool)
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                m[int(y), int(x)] = True
        return self._add(m, rmp, lo, hi, tone)

    def tone(self, pts, d):
        """Lighten (d > 0) or darken single pixels of whatever is drawn so far: folds, grain, glints."""
        m = np.zeros((N, N), bool)
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                m[int(y), int(x)] = True
        self.adjs.append((m, d, len(self.parts)))
        return self

    def stroke(self, pts, d, w=0.9, thresh=0.3):
        p = [(x * SS, y * SS) for x, y in pts]

        def fn(dr):
            for i in range(len(p) - 1):
                dr.line([p[i], p[i + 1]], fill=255, width=max(1, round(w * SS)))
        self.adjs.append((self._mask(fn, thresh), d, len(self.parts)))
        return self

    def render(self, outline=True):
        owner = -np.ones((N, N), int)
        for i, (m, *_) in enumerate(self.parts):
            owner[m] = i
        T = np.zeros((N, N), np.float32)
        for i, (_, rmp, lo, hi, tone) in enumerate(self.parts):
            ys, xs = np.nonzero(owner == i)
            if not len(ys):
                continue
            o = self.opt.get(i, {})
            if tone is not None:
                t = np.full(len(ys), float(tone))
            else:
                proj = xs + ys
                span = max(1, proj.max() - proj.min())
                t = hi - (proj - proj.min()) / span * (hi - lo)
                for k, (y, x) in enumerate(zip(ys, xs)):
                    dr = (y + 1 >= N or owner[y + 1, x] != i) or (x + 1 >= N or owner[y, x + 1] != i)
                    ul = (y - 1 < 0 or owner[y - 1, x] != i) and (x - 1 < 0 or owner[y, x - 1] != i)
                    if dr and not ul:
                        t[k] -= 1.3
                    elif ul and not dr:
                        t[k] += 0.9
            amp = o.get("tex", 0.0)
            if amp:
                g = o.get("grain")
                for k, (y, x) in enumerate(zip(ys, xs)):
                    if g:                                  # streaks running along g
                        key = round(x * g[1] - y * g[0])
                        t[k] += amp * (_hash(key, (x * g[0] + y * g[1]) // 5) - 0.5) * 2
                    else:
                        t[k] += amp * (_hash(x, y) - 0.5) * 2
            T[ys, xs] = t
        for m, d, n in self.adjs:
            sel = m & (owner >= 0) & (owner < n)
            T[sel] += d
        img = np.zeros((N, N, 4), np.uint8)
        for y in range(N):
            for x in range(N):
                i = owner[y, x]
                if i < 0:
                    continue
                rmp = self.parts[i][1]
                t = min(7.0, max(0.0, round(float(T[y, x]) * 2) / 2))
                a, f = int(t), t - int(t)
                c = [rmp[a][k] + (rmp[min(7, a + 1)][k] - rmp[a][k]) * f for k in range(3)]
                lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
                img[y, x, :3] = [round(v + (lum - v) * self.mute) for v in c]
                img[y, x, 3] = 255
        if outline:
            for y in range(N):
                for x in range(N):
                    if owner[y, x] >= 0:
                        continue
                    best = None
                    for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if 0 <= yy < N and 0 <= xx < N and owner[yy, xx] >= 0 and self.opt.get(owner[yy, xx], {}).get("ol", True):
                            d0 = self.parts[owner[yy, xx]][1][0]
                            if best is None or sum(d0) < sum(best):
                                best = d0
                    if best is not None:
                        img[y, x, :3] = [round(OUTLINE[k] * 0.6 + best[k] * 0.22) for k in range(3)]
                        img[y, x, 3] = 255
        return Image.fromarray(img, "RGBA")


def path(pts):
    """The pixels of a one-pixel-wide path through pts, in order, no pixel twice."""
    out = []
    for a, b in zip(pts, pts[1:]):
        for p in bres(a, b):
            if not out or out[-1] != p:
                out.append(p)
    seen, res = set(), []
    for p in out:
        if p not in seen:
            seen.add(p)
            res.append(p)
    return res


def thick(pixels, w=2, taper=0):
    """Thicken a path: 2 adds the pixel below, 3 a plus shape. taper = how many pixels at each end stay one thinner."""
    out, n = [], len(pixels)
    for i, (x, y) in enumerate(pixels):
        ww = w - 1 if (i < taper or i >= n - taper) else w
        out.append((x, y))
        if ww >= 2:
            out.append((x, y + 1))
        if ww >= 3:
            out += [(x - 1, y), (x, y - 1), (x + 1, y)]
    return out
