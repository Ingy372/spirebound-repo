"""SP3's drawing kit (2026-12-25): shapes put down in letters with a lit side and one dark line, for the spell looks
that must each have a shape of their own. Frames are 64x64 (two tiles); the struck tile is the bottom-right quarter and
a figure on it stands with its middle near (42, 40). Scripts here write the letter files; the letters are the drawing."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HAND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HAND))
S = 6                                                       # shapes are cut at six times the size, then snapped to pixels


class C:
    def __init__(self, n=64):
        self.n = n
        self.g = np.full((n, n), ".", dtype="<U1")

    # ---- masks
    def _m(self, fn):
        im = Image.new("L", (self.n * S, self.n * S), 0)
        fn(ImageDraw.Draw(im))
        a = np.asarray(im, float).reshape(self.n, S, self.n, S).mean(axis=(1, 3))
        return a > 110

    def poly(self, pts):
        return self._m(lambda d: d.polygon([(x * S, y * S) for x, y in pts], fill=255))

    def oval(self, x, y, rx, ry=None):
        ry = ry or rx
        return self._m(lambda d: d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=255))

    def stroke(self, pts, w0, w1=None):
        """a stroke through pts whose width runs from w0 to w1"""
        w1 = w0 if w1 is None else w1

        def fn(d):
            seg = list(zip(pts, pts[1:]))
            L = [math.dist(a, b) for a, b in seg]
            tot, run = sum(L) or 1, 0
            for (a, b), l in zip(seg, L):
                n = max(2, int(l * 3))
                for i in range(n + 1):
                    t = (run + l * i / n) / tot
                    r = (w0 + (w1 - w0) * t) / 2
                    x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
                run += l
        return self._m(fn)

    def crescent(self, x, y, r, a0, a1, w, squash=1.0):
        """a blade-stroke arc from a0 to a1 degrees (0 east, 90 up), widest in its middle"""
        out, inn = [], []
        for i in range(25):
            t = i / 24
            a = math.radians(a0 + (a1 - a0) * t)
            k = w * math.sin(math.pi * min(1, max(0, t))) ** 0.8
            out.append((x + r * math.cos(a), y - r * squash * math.sin(a)))
            inn.append((x + (r - k) * math.cos(a), y - (r - k) * squash * math.sin(a)))
        return self.poly(out + inn[::-1])

    def star(self, x, y, R, r, n, rot=0, wob=()):
        p = []
        for i in range(2 * n):
            q = (R * (wob[(i // 2) % len(wob)] if wob else 1)) if i % 2 == 0 else r
            a = math.radians(rot + 180 * i / n)
            p.append((x + q * math.cos(a), y - q * math.sin(a)))
        return self.poly(p)

    # ---- paint
    @staticmethod
    def grow(m, eight=False):
        p = np.pad(m, 1)
        o = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if eight:
            o = o | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        return o

    def flat(self, m, ch):
        self.g[m] = ch
        return m

    def line(self, m, ch):
        """one dark pixel all round a shape"""
        self.g[self.grow(m) & ~m] = ch
        return m

    def lit(self, m, ramp, o=None, light=(-0.6, -1.0), bias=0.0):
        """fill a shape from its lit side to its dark side through ramp (first = lightest)"""
        ys, xs = np.nonzero(m)
        if not len(xs):
            return m
        if o:
            self.line(m, o)
        p = xs * light[0] + ys * light[1]
        lo, hi = p.min(), p.max()
        t = (hi - p) / max(1e-6, hi - lo) + bias
        k = np.clip((t * len(ramp)).astype(int), 0, len(ramp) - 1)
        for x, y, i in zip(xs, ys, k):
            self.g[y, x] = ramp[i]
        return m

    def core(self, m, ramp, o=None, at=None, power=1.0):
        """fill a shape from a bright point outward (light, fire, lightning)"""
        ys, xs = np.nonzero(m)
        if not len(xs):
            return m
        if o:
            self.line(m, o)
        cx, cy = at or (xs.mean(), ys.mean())
        d = np.hypot(xs - cx, ys - cy)
        t = (d / max(1e-6, d.max())) ** power
        k = np.clip((t * len(ramp)).astype(int), 0, len(ramp) - 1)
        for x, y, i in zip(xs, ys, k):
            self.g[y, x] = ramp[i]
        return m

    def bit(self, x, y, a, b=None, size=2):
        """a shed bit: two or three pixels square, its lower right darker"""
        x, y = int(round(x)), int(round(y))
        for j in range(size):
            for i in range(size):
                if 0 <= x + i < self.n and 0 <= y + j < self.n:
                    self.g[y + j, x + i] = b if b and (i + j >= size) else a


def ring(n, r, rot=0, squash=1.0, x=42, y=40):
    return [(x + r * math.cos(math.radians(rot + 360 * i / n)), y - r * squash * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]


def rot(pts, deg, x=0, y=0):
    a = math.radians(deg)
    return [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in pts]


def save(name, about, palette, frames, mark=None):
    out = [f"# {name}: {about}"] + ([f"# {mark}"] if mark else [])
    out.append("# palette " + " ".join(f"{k}={v}" for k, v in palette.items()))
    for i, f in enumerate(frames):
        out.append(f"# frame {i}")
        out += ["".join(r) for r in f.g]
    (HAND / f"{name}.txt").write_bytes(("\n".join(out) + "\n").encode())
