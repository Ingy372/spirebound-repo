#!/usr/bin/env python3
"""Laying-in for hand-drawn effects (2026-12-23): hard-edged shapes put down in letters, as the start of a drawing.

A two-tile effect is 64x64 letters a frame; typing every one cold is slow and the big planes (a crystal's faces, a
rock's lit and dark side) are straight-edged anyway. A laying-in script places those planes by hand-chosen points,
writes <name>.txt under .local/review/fx_hand/base/, and the artist copies that to art/effects/hand/<name>.txt and
goes on by hand, letter by letter. The .txt in art/effects/hand/ is the drawing; a laying-in script never writes there.

    from lay import Lay, write
    c = Lay(64); m = c.poly([(10, 60), (20, 12), (30, 60)], "m"); c.edge(m, "o"); c.dot(5, 5, "w")
    write("ice_spires", ["# what it is"], {"o": "1c3a6e", "m": "6cb4e0"}, [c, ...])
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent.parent
BASE = ROOT / ".local" / "review" / "fx_hand" / "base"


class Lay:
    def __init__(self, n=32):
        self.n = n
        self.g = np.full((n, n), ".", dtype="<U1")

    def mask(self, pts):
        im = Image.new("1", (self.n, self.n), 0)
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1, outline=1)
        return np.array(im, bool)

    def paint(self, m, ch, shift=(0, 0)):
        dx, dy = shift
        if dx or dy:
            s = np.zeros_like(m)
            ys, xs = np.nonzero(m)
            ok = (xs + dx >= 0) & (xs + dx < self.n) & (ys + dy >= 0) & (ys + dy < self.n)
            s[ys[ok] + dy, xs[ok] + dx] = True
            m = s
        self.g[m] = ch
        return m

    def poly(self, pts, ch):
        return self.paint(self.mask(pts), ch)

    @staticmethod
    def rim(m):
        """The pixels of a shape that touch what is outside it (4 neighbours; the picture's border counts as outside)."""
        p = np.pad(m, 1)
        inside = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        return m & ~inside

    def edge(self, m, ch):
        self.g[self.rim(m)] = ch

    def line(self, a, b, ch, within=None, width=1):
        if width > 1:                                       # a round brush pressed along the stroke: one even thickness
            m = np.zeros((self.n, self.n), bool)
            ys, xs = np.mgrid[0:self.n, 0:self.n]
            steps = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
            r = (width - 1) / 2 + 0.25
            for i in range(steps + 1):
                x, y = a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps
                m |= (xs - round(x)) ** 2 + (ys - round(y)) ** 2 <= r * r
        else:
            im = Image.new("1", (self.n, self.n), 0)
            ImageDraw.Draw(im).line([tuple(map(round, a)), tuple(map(round, b))], fill=1)
            m = np.array(im, bool)
        if within is not None:
            m &= within
        self.g[m] = ch

    def path(self, pts, ch, width=1):
        """A run of straight strokes through pts (a bolt, a stem)."""
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, ch, width=width)

    def dot(self, x, y, ch):
        if 0 <= x < self.n and 0 <= y < self.n:
            self.g[int(y), int(x)] = ch

    def rows(self):
        return ["".join(r) for r in self.g]


def write(name, header, palette, frames):
    BASE.mkdir(parents=True, exist_ok=True)
    out = list(header) + ["# palette " + " ".join(f"{k}={v}" for k, v in palette.items())]
    for i, f in enumerate(frames):
        out.append(f"# frame {i}")
        out += f.rows()
    (BASE / f"{name}.txt").write_bytes(("\n".join(out) + "\n").encode())
    print(BASE / f"{name}.txt")
