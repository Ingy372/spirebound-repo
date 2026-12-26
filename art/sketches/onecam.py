#!/usr/bin/env python3
"""One camera for a standing figure's four views (Jay, 2026-12-25: "heavy lean back on the east and west frames ... the
camera angle"; the lead's measure: Tibia's figures slant to the upper left in all four views, because that is its camera).

A figure is posed ONCE in space: f = the way he faces, s = his own left, u = up from the ground. The camera looks from
the south, a little east and above, so u runs to the upper left on the picture in every view, an east view shows his
breast and a west view his back, and what he holds before him is in front facing south and hidden by him facing north.
Parts are laid back to front by their distance from that camera, painted with the pixkit manner (lit from the upper left).

  fig = Fig(view, scale, kx)            # kx 0.32 = the slant; kx 0 = the same figure standing upright
  fig.stack / ball / limb / hull / disc / flat     # solids; then fig.mark(...) for details, laid after all the parts
"""
from __future__ import annotations

import math

import numpy as np

from pixkit import Pix

KU, KY = 0.84, 0.56


def hullpts(pts):
    p = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(p) < 3:
        return p
    def half(q):
        o = []
        for a in q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (a[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (a[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(a)
        return o[:-1]
    return half(p) + half(p[::-1])


class Stack:
    """A solid of rings, each (u, centre f, radius f, radius s[, centre s]); surf() gives a point on it and which way it faces."""
    def __init__(self, rings, pw=2.0):
        self.r, self.pw = [tuple(q) + (0,) * (5 - len(q)) for q in rings], pw

    def at(self, u):
        us = [q[0] for q in self.r]
        return [float(np.interp(u, us, [q[k] for q in self.r])) for k in range(1, 5)]

    def surf(self, ang, u, out=0.0):
        cf, rf, rs, cs = self.at(u)
        a = math.radians(ang)
        c, s = math.cos(a), math.sin(a)
        e = 2 / self.pw
        c, s = math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s)
        return (cf + (rf + out) * c, cs + (rs + out) * s, u), (c / max(rf, .1), s / max(rs, .1), 0)


class Fig:
    def __init__(self, view, scale=1.0, kx=0.32, turn=0.0):
        self.v, self.k, self.kx, self.t = view, scale, kx, math.radians(turn)      # turn: degrees he is turned toward us
        self.parts, self.marks = [], []
        self.lift = 0.0                            # longer legs: everything above the shins raised by this much

    # ---- the camera
    def world(self, q):
        f, s, u = q
        c, d = math.cos(self.t), math.sin(self.t)
        if self.v == "E":
            return (f * c + s * d, f * d - s * c, u)
        if self.v == "W":
            return (-f * c + s * d, f * d + s * c, u)
        return (s, f, u) if self.v == "S" else (-s, -f, u)

    def pr(self, q):
        x, y, u = self.world(q)
        u += self.lift * min(1, max(0, (u - 4) / 14))
        return (self.k * (x - self.kx * u), self.k * (KY * y - KU * u))

    def depth(self, q):
        x, y, u = self.world(q)
        return self.kx * x + KU / KY * y + u

    def faces(self, n):
        return self.depth(n) > 0

    # ---- solids
    def add(self, name, kind, pts, w, rmp, at, bias=0.0, **kw):
        self.parts.append((self.depth(at) + bias, name, kind, pts, w, rmp, kw))

    def stack(self, name, st, rmp, bias=0.0, **kw):
        rings = [[self.pr(st.surf(a, q[0])[0]) for a in range(0, 360, 12)] for q in st.r]
        m = st.r[len(st.r) // 2]
        self.add(name, "hulls", [hullpts(a + b) for a, b in zip(rings, rings[1:])], 0, rmp, (m[1], m[4], sum(q[0] for q in st.r) / len(st.r)), bias, **kw)

    def ball(self, name, c, rad, rmp, bias=0.0, **kw):
        r = (rad, rad, rad) if isinstance(rad, (int, float)) else rad
        pts = [(c[0] + r[0] * math.cos(a) * math.cos(b), c[1] + r[1] * math.sin(a) * math.cos(b), c[2] + r[2] * math.sin(b))
               for a in np.linspace(0, 2 * math.pi, 20) for b in np.linspace(-math.pi / 2, math.pi / 2, 11)]
        self.add(name, "hulls", [hullpts([self.pr(q) for q in pts])], 0, rmp, c, bias, **kw)

    def hull(self, name, pts, rmp, bias=0.0, **kw):
        self.add(name, "hulls", [hullpts([self.pr(q) for q in pts])], 0, rmp, tuple(np.mean(pts, 0)), bias, **kw)

    def flat(self, name, pts, rmp, at, bias=0.0, **kw):
        self.add(name, "hulls", [[self.pr(q) for q in pts]], 0, rmp, at, bias, **kw)

    def limb(self, name, pts, w, rmp, bias=0.0, smooth=True, **kw):
        w = (w, w) if isinstance(w, (int, float)) else w
        self.add(name, "tube", [self.pr(q) for q in pts], (w[0] * self.k, w[1] * self.k), rmp, tuple(np.mean(pts, 0)), bias, smooth=smooth, **kw)

    def disc(self, c, n, r, t):
        """The ring of points of a disc facing n (f, s, u), its middle moved t along n."""
        n = np.array(n, float) / np.linalg.norm(n)
        a = np.cross(n, (0, 0, 1.0)); a /= np.linalg.norm(a)
        b = np.cross(a, n)
        return [tuple(np.array(c) + n * t + r * (math.cos(q) * a + math.sin(q) * b)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)]

    def screen(self, name, kind, pts, w, rmp, at, bias=0.0, **kw):
        """A thing drawn straight on the picture (an upright weapon), its points given from a projected place."""
        self.add(name, kind, pts, w, rmp, at, bias, **kw)

    # ---- details
    def mark(self, fn):
        self.marks.append(fn)

    def line(self, pts, rmp, tone, on, normals=None):
        """A drawn line through space on the named parts; where normals are given, only the stretch that faces us."""
        def go(p, P):
            run = []
            for i, q in enumerate(pts):
                if normals is None or self.faces(normals[i]):
                    run.append(P(q))
                else:
                    self._run(p, run, rmp, tone, on); run = []
            self._run(p, run, rmp, tone, on)
        self.mark(go)

    @staticmethod
    def _run(p, run, rmp, tone, on):
        from pixkit import path
        on = [n for n in on if n in p.names]
        if not run or not on:
            return
        q = path(run) if len(run) > 1 else [(round(run[0][0]), round(run[0][1]))]
        ok = p.of(*on)
        for x, y in q:
            if 0 <= x < 64 and 0 <= y < 64 and ok[y, x]:
                if rmp is None:
                    p.tone[y, x] += tone; p.fixed[y, x] = True
                else:
                    p.set([(x, y)], rmp, tone)

    def band(self, st, u, rmp, tone, on, a0=0, a1=360, wave=None):
        an = np.arange(a0, a1 + 1, 6)
        qs = [st.surf(a, u + (wave(a) if wave else 0)) for a in an]
        self.line([q for q, _ in qs], rmp, tone, on, [n for _, n in qs])

    def seam(self, st, ang, u0, u1, rmp, tone, on):
        qs = [st.surf(ang, u) for u in np.linspace(u0, u1, 12)]
        self.line([q for q, _ in qs], rmp, tone, on, [n for _, n in qs])

    def dots(self, st, places, rmp, tone, on):
        for a, u in places:
            q, n = st.surf(a, u)
            self.line([q], rmp, tone, on, [n])

    def patch(self, st, a0, a1, u0, u1, rmp, d, on):
        """Repaint a stretch of a solid's side (a tabard on a torso), keeping the form's light."""
        an = [a for a in np.arange(a0, a1 + 1, 6) if self.faces(st.surf(a, (u0 + u1) / 2)[1])]
        if len(an) < 2:
            return
        us = np.linspace(u0, u1, 6)
        strips = [[st.surf(a, us[i])[0] for a in an] + [st.surf(a, us[i + 1])[0] for a in reversed(an)] for i in range(5)]
        def go(p, P):
            m = np.zeros((64, 64), bool)
            for s in strips:
                m |= Pix.m_poly([P(q) for q in s], 0.35)
            p.paint(m, rmp, d, on=[n for n in on if n in p.names])
        self.mark(go)

    def pixels(self, at, normal, art, key, on):
        """A small emblem drawn pixel by pixel, its middle on a place in space; only where that place faces us."""
        if normal is not None and not self.faces(normal):
            return
        def go(p, P):
            x0, y0 = (round(v) for v in P(at))
            ok = p.of(*[n for n in on if n in p.names])
            w = max(map(len, art))
            for j, row in enumerate(art):
                for i, ch in enumerate(row):
                    x, y = x0 + i - w // 2, y0 + j - len(art) // 2
                    if ch in key and 0 <= x < 64 and 0 <= y < 64 and ok[y, x]:
                        p.set([(x, y)], *key[ch])
        self.mark(go)

    # ---- the picture
    def extent(self):
        xs, ys = [], []
        for _, _, kind, pts, w, _, _ in self.parts:
            for q in ([a for h in pts for a in h] if kind == "hulls" else pts):
                r = 0 if kind == "hulls" else (max(w) / 2 if isinstance(w, tuple) else w / 2)
                xs += [q[0] - r, q[0] + r]; ys += [q[1] - r, q[1] + r]
        return min(xs), min(ys), max(xs), max(ys)

    def draw(self, ox, oy):
        p = Pix()
        O = lambda q: (q[0] + ox, q[1] + oy)                                      # noqa: E731
        for _, name, kind, pts, w, rmp, kw in sorted(self.parts, key=lambda t: t[0]):
            kw = dict(kw)
            sm = kw.pop("smooth", True)
            if kind == "hulls":
                m = np.zeros((64, 64), bool)
                for h in pts:
                    m |= Pix.m_poly([O(q) for q in h])
            else:
                m = Pix.m_tube([O(q) for q in pts], w, smooth=sm)
            if m.any():
                p.part(name, m, rmp, **kw)
        for fn in self.marks:
            fn(p, lambda q: O(self.pr(q)))
        return p


def place(figs, right=61.4, bottom=61.6, left=1.6, top=1.6, want=None):
    """One spot on the ground for all the views, moved only where a view would run off the picture."""
    ex = {v: f.extent() for v, f in figs.items()}
    lo = {v: (left - e[0], right - e[2]) for v, e in ex.items()}
    ly = {v: (top - e[1], bottom - e[3]) for v, e in ex.items()}
    x = min(b for _, b in lo.values()) if want is None else want
    y = min(b for _, b in ly.values())
    return {v: (max(min(x, lo[v][1]), lo[v][0]), max(min(y, ly[v][1]), ly[v][0])) for v in figs}, \
           {v: (round(e[2] - e[0]), round(e[3] - e[1])) for v, e in ex.items()}


def slant(img):
    """Sideways pixels per pixel of height of the figure's middle line; minus = the top goes left."""
    a = np.asarray(img)[..., 3] > 0
    ys = [y for y in range(64) if a[y].any()]
    return float(np.polyfit(ys, [np.nonzero(a[y])[0].mean() for y in ys], 1)[0]) * -1
