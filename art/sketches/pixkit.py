#!/usr/bin/env python3
"""A kit for DRAWN creature sketches at game size (64x64): flat pixel art, not a lit model.

Built 2026-12-23 after the lead sent back the first Floor 2 creature sketches (art/sketches/beastkit.py, solids through
a camera): they "read as lit clay" and their south views read as "an animal tipped on its side". What this kit does
differently, taken from looking at how Tibia's Mammoth, Sheep, Dragon Hatchling and Wyvern are drawn:

- A figure is drawn ONCE, facing east, on the screen, part by part, as outlined shapes (spline blobs, tapered tubes)
  the way a pixel artist blocks one in. The south view is that drawing turned about the diagonal, as in Tibia.
- So the east drawing has to be one that turns well: seen from above and the near side, the back on top, the head
  hung LOW in front (it then leads in the south view), legs short and dark under the body, and everything that stands
  up (spikes, tines, sails, frills) leaning up and to the left along the diagonal, which the turn leaves alone.
  Things that spread sideways on the animal (horns, frills, splayed legs) spread up and down on the screen.
- Shading is in whole tone steps from an 8-step ramp: each part gets a light side (upper left), a core and a shadow
  side from its own outline, then DRAWN texture on top (fur locks along the hair, wool curls, scales, ribs), and a
  dark line wherever one part lies over another. No grain, no blur, no half tones.
- The outline is one dark pixel all round: near black on the shadow side, a dark tone of the local colour on the lit
  side (art/JAY_SAID.md, 2026-12-20).

Everything here is our own drawing. No Tibia pixel or colour is read.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

N = 64
SS = 4


def H(s):
    """An 8-step ramp from '#rrggbb #rrggbb ...' (dark to light)."""
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in s.split()]


def _hash(a, b=0, c=0):
    n = (int(a) * 73856093) ^ (int(b) * 19349663) ^ (int(c) * 83492791) ^ 0x9E3779B9
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def spline(pts, closed=False, n=10):
    """A smooth curve through pts (Catmull-Rom)."""
    p = [tuple(map(float, q)) for q in pts]
    if closed:
        q = [p[-1]] + p + [p[0], p[1]]
        rng = range(len(p))
    else:
        q = [p[0]] + p + [p[-1]]
        rng = range(len(p) - 1)
    out = []
    for i in rng:
        p0, p1, p2, p3 = q[i], q[i + 1], q[i + 2], q[i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    if not closed:
        out.append(p[-1])
    return out


def bres(p0, p1):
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


def path(pts):
    out = []
    for a, b in zip(pts, pts[1:]):
        for p in bres(a, b):
            if not out or out[-1] != p:
                out.append(p)
    return out


def _blur(a, r):
    a = a.astype(np.float32)
    for _ in range(2):
        p = np.pad(a, r)
        c = np.cumsum(np.cumsum(p, 0), 1)
        c = np.pad(c, ((1, 0), (1, 0)))
        k = 2 * r + 1
        a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
    return a


def _grow(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | m


FLIP = False        # True: every shape, point and hair angle is mirrored left to right as it is laid, while the light
                    # stays upper left. A west view drawn from an east view's own description (Tibia's west is the
                    # east animal seen from the other side under the same light, never the east picture flipped).


def _fx(pts):
    return [(N - x, y) for x, y in pts] if FLIP else pts


def _fpx(pts):
    return [(N - 1 - int(x), y) for x, y in pts] if FLIP else pts


class Pix:
    def __init__(self):
        self.owner = -np.ones((N, N), int)
        self.tone = np.zeros((N, N), np.float32)
        self.ramp = -np.ones((N, N), int)          # which ramp a pixel is painted with
        self.ramps = []
        self.names = {}
        self.fixed = np.zeros((N, N), bool)        # pixels texture must leave alone (eyes, glints, lines)
        self.raw = {}                              # exact colours laid last

    # ------------------------------------------------------------------ shapes -> masks
    @staticmethod
    def m_poly(pts, thresh=0.5):
        im = Image.new("L", (N * SS, N * SS), 0)
        ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in _fx(pts)], fill=255)
        return np.asarray(im, np.float32).reshape(N, SS, N, SS).mean((1, 3)) / 255 >= thresh

    @classmethod
    def m_blob(cls, pts, thresh=0.5):
        return cls.m_poly(spline(pts, closed=True), thresh)

    @staticmethod
    def m_tube(pts, w, thresh=0.45, smooth=True):
        w0, w1 = (w, w) if isinstance(w, (int, float)) else w
        pts = _fx(pts)
        p = spline(pts, n=6) if smooth and len(pts) > 2 else list(pts)
        if len(p) < 8:                                     # a straight piece: enough steps for the taper
            q = []
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                q += [(x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8) for k in range(8)]
            p = q + [p[-1]]
        im = Image.new("L", (N * SS, N * SS), 0)
        d = ImageDraw.Draw(im)
        n = len(p)
        for i in range(n):
            r = (w0 + (w1 - w0) * i / max(1, n - 1)) * SS / 2
            x, y = p[i][0] * SS, p[i][1] * SS
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
            if i:
                d.line([p[i - 1][0] * SS, p[i - 1][1] * SS, x, y], fill=255, width=max(1, round(2 * r)))
        return np.asarray(im, np.float32).reshape(N, SS, N, SS).mean((1, 3)) / 255 >= thresh

    @staticmethod
    def m_ell(cx, cy, rx, ry, thresh=0.5):
        cx = N - cx if FLIP else cx
        im = Image.new("L", (N * SS, N * SS), 0)
        ImageDraw.Draw(im).ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=255)
        return np.asarray(im, np.float32).reshape(N, SS, N, SS).mean((1, 3)) / 255 >= thresh

    @staticmethod
    def m_px(pts):
        m = np.zeros((N, N), bool)
        for x, y in _fpx(pts):
            if 0 <= x < N and 0 <= y < N:
                m[int(y), int(x)] = True
        return m

    # ------------------------------------------------------------------ parts
    def _rid(self, rmp):
        for i, r in enumerate(self.ramps):
            if r is rmp:
                return i
        self.ramps.append(rmp)
        return len(self.ramps) - 1

    def part(self, name, mask, rmp, lo=1.5, hi=6, r=3, top=0.0, sep="all", flat=None, under=False):
        """Lay a part. Its tones run from lo (lower right) to hi (upper left) by its own outline; `top` lifts the
        middle (a back seen from above). sep: a dark line on what it covers ('all', 'dr' lower right only, None).
        under=True lays it only where nothing is drawn yet (a far leg, a tail behind)."""
        if under:
            mask = mask & (self.owner < 0)
        if not mask.any():
            return self
        pid = len(self.names)
        self.names[name] = pid
        if flat is not None:
            t = np.full((N, N), float(flat), np.float32)
        else:
            f = _blur(mask, r)
            gy, gx = np.gradient(f)
            lit = gx + gy                                  # rises toward the lower right: the upper-left edge is lit
            lit = lit / max(1e-6, np.abs(lit[mask]).max())
            mid = (lo + hi) / 2
            t = mid + lit * (hi - lo) / 2 * 1.25 + top * (f - 0.6) * 4
            t = np.clip(t, lo, hi)
        if sep and not under:
            ring = _grow(mask) & ~mask & (self.owner >= 0)
            if sep == "dr":
                p = np.pad(mask, 1)
                ring &= p[1:-1, :-2] | p[:-2, 1:-1]        # only pixels right of or below the part
            self.tone[ring] = np.minimum(self.tone[ring], 0.4)
            self.fixed[ring] = True
        self.owner[mask] = pid
        self.tone[mask] = t[mask]
        self.ramp[mask] = self._rid(rmp)
        self.fixed[mask] = False
        return self

    def of(self, *names):
        m = np.zeros((N, N), bool)
        for n in names:
            m |= self.owner == self.names[n]
        return m

    def paint(self, mask, rmp, d=0.0, on=None, keep=True):
        """A marking: repaint what is drawn (within the parts `on`) with another ramp, keeping the form's tones."""
        m = mask & (self.owner >= 0)
        if on:
            m &= self.of(*on)
        self.ramp[m] = self._rid(rmp)
        self.tone[m] += d
        return self

    def shade(self, mask, d, on=None):
        m = mask & (self.owner >= 0) & ~self.fixed
        if on:
            m &= self.of(*on)
        self.tone[m] += d
        return self

    def set(self, pts, rmp, tone, fix=True):
        """Exact pixels: an eye, a glint, a hoof line."""
        rid = self._rid(rmp)
        for x, y in _fpx(pts):
            if 0 <= x < N and 0 <= y < N and self.owner[int(y), int(x)] >= 0:
                self.ramp[int(y), int(x)] = rid
                self.tone[int(y), int(x)] = tone
                self.fixed[int(y), int(x)] = fix
        return self

    def colour(self, pts, rgb):
        for x, y in _fpx(pts):
            self.raw[(int(x), int(y))] = rgb
        return self

    def stroke(self, pts, d, on=None, absolute=None):
        """A one-pixel drawn line over what is there: d tones lighter or darker (or an absolute tone)."""
        for x, y in path(_fx(pts) if not FLIP else [(N - 1 - x, y) for x, y in pts]):
            if not (0 <= x < N and 0 <= y < N) or self.owner[y, x] < 0:
                continue
            if on and self.owner[y, x] not in [self.names[n] for n in on]:
                continue
            self.tone[y, x] = absolute if absolute is not None else self.tone[y, x] + d
            self.fixed[y, x] = True
        return self

    # ------------------------------------------------------------------ drawn texture
    def fur(self, on, angle, gap=3, length=(3, 5), dark=0.55, amp=1.0, seed=1, deep=0.12):
        """Locks of hair: short one-pixel strokes along the hair, a tone darker or lighter, spaced so they read as
        clumps. angle: degrees (0 = right, 90 = down) or fn(x, y) -> degrees."""
        m = self.of(*on) & ~self.fixed
        delta = np.zeros((N, N), np.float32)
        for gy in range(0, N, gap):
            for gx in range(0, N, gap):
                x = gx + int(_hash(gx, gy, seed) * gap)
                y = gy + int(_hash(gy, gx, seed + 7) * gap)
                if not (0 <= x < N and 0 <= y < N) or not m[y, x]:
                    continue
                a0 = angle(N - 1 - x if FLIP else x, y) if callable(angle) else angle
                a = math.radians((180 - a0 if FLIP else a0) + (_hash(x, y, seed + 3) - 0.5) * 36)
                ln = length[0] + int(_hash(x, y, seed + 5) * (length[1] - length[0] + 1))
                h = _hash(x, y, seed + 11)
                d = -amp if h < dark else amp
                if h < deep:
                    d = -2 * amp
                for px, py in bres((x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)):
                    if 0 <= px < N and 0 <= py < N and m[py, px]:
                        delta[py, px] = d
        self.tone += delta
        return self

    def curls(self, on, gap=4, seed=1, amp=1.0):
        """Wool: small clumps, each a light arc over a dark arc, staggered row by row."""
        m = self.of(*on) & ~self.fixed
        row = 0
        for gy in range(0, N, gap):
            row += 1
            for gx in range(-gap, N, gap):
                x = gx + (gap // 2 if row % 2 else 0) + int(_hash(gx, gy, seed) * 2)
                y = gy + int(_hash(gy, gx, seed + 2) * 2)
                for dx, dy, d in ((0, 0, amp), (1, -1, amp), (2, 0, amp * 0.6), (1, 1, -amp), (2, 2, -amp), (3, 1, -amp)):
                    px, py = x + dx, y + dy
                    if 0 <= px < N and 0 <= py < N and m[py, px]:
                        self.tone[py, px] += d
        return self

    def clumps(self, on, gap=5, seed=1, amp=1.0):
        """Wool in clumps: each a light arc on its upper left and a dark arc on its lower right, staggered."""
        m = self.of(*on) & ~self.fixed
        delta = np.zeros((N, N), np.float32)
        row = 0
        r = gap / 2 - 0.4
        for gy in range(0, N + gap, gap):
            row += 1
            for gx in range(-gap, N + gap, gap):
                cx = gx + (gap / 2 if row % 2 else 0) + (_hash(gx, gy, seed) - 0.5) * 1.6
                cy = gy + (_hash(gy, gx, seed + 2) - 0.5) * 1.6
                for a0, a1, d in ((170, 290, amp), (-10, 110, -amp)):
                    for k in range(9):
                        a = math.radians(a0 + (a1 - a0) * k / 8)
                        px, py = int(round(cx + math.cos(a) * r)), int(round(cy + math.sin(a) * r))
                        if 0 <= px < N and 0 <= py < N and m[py, px]:
                            delta[py, px] = d
        self.tone += delta
        return self

    def scales(self, on, gap=3, seed=1, amp=1.0):
        """Scales: staggered rows of small dark hooks with a light pixel above."""
        m = self.of(*on) & ~self.fixed
        row = 0
        for gy in range(0, N, gap):
            row += 1
            for gx in range(-gap, N, gap):
                x = gx + (gap // 2 if row % 2 else 0)
                y = gy
                if _hash(x, y, seed) < 0.18:
                    continue
                for dx, dy, d in ((0, 0, amp), (1, 1, -amp), (0, 1, -amp * 0.0)):
                    px, py = x + dx, y + dy
                    if 0 <= px < N and 0 <= py < N and m[py, px] and d:
                        self.tone[py, px] += d
        return self

    # ------------------------------------------------------------------ the picture
    def render(self, view="E"):
        t = np.clip(np.round(self.tone), 0, 7).astype(int)
        img = np.zeros((N, N, 4), np.uint8)
        solid = self.owner >= 0
        for y, x in zip(*np.nonzero(solid)):
            img[y, x, :3] = self.ramps[self.ramp[y, x]][t[y, x]]
            img[y, x, 3] = 255
        for (x, y), rgb in self.raw.items():
            if 0 <= x < N and 0 <= y < N:
                img[y, x, :3] = rgb
                img[y, x, 3] = 255
                solid[y, x] = True
        for y in range(N):
            for x in range(N):
                if solid[y, x]:
                    continue
                lit, best = False, None
                for yy, xx in ((y - 1, x), (y, x - 1), (y + 1, x), (y, x + 1)):
                    if 0 <= yy < N and 0 <= xx < N and solid[yy, xx] and self.ramp[yy, xx] >= 0:
                        c = self.ramps[self.ramp[yy, xx]][0]
                        if best is None or sum(c) < sum(best):
                            best = c
                        if yy > y or xx > x:
                            lit = True                      # the figure lies below or right: this is its lit side
                    elif 0 <= yy < N and 0 <= xx < N and solid[yy, xx]:
                        best = best or (10, 8, 8)
                if best is None:
                    continue
                dn = (0 <= y - 1 and solid[y - 1, x]) or (0 <= x - 1 and solid[y, x - 1])
                k = 0.85 if (lit and not dn) else 0.4
                img[y, x, :3] = [round(v * k) for v in best]
                img[y, x, 3] = 255
        self.clipped = bool(solid[0].any() or solid[-1].any() or solid[:, 0].any() or solid[:, -1].any())
        if view == "S":
            img = img.transpose(1, 0, 2)
        return Image.fromarray(np.ascontiguousarray(img), "RGBA")

    @property
    def box(self):
        ys, xs = np.nonzero(self.owner >= 0)
        return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)
