#!/usr/bin/env python3
"""A kit for ROUGH sketches of four-legged and winged creatures at game size (64x64), seen through Tibia's camera.

Built 2026-12-22 for Floor 2's creatures after two rounds of flat side views ("post legs", and souths that were the east
picture turned a quarter turn). A creature is described ONCE as simple solids in body space and the kit looks at it the
way the camera tool says Tibia does (art/workbench/camera.py: from the near side, about 60 degrees down, turned a little
toward the chest), so the back shows, the body covers the leg tops and a far leg hides by itself. South is then the
east picture turned about the diagonal, which is Tibia's own rule for a creature drawn through that camera.

Body space, in pixels: X forward (the head end), Y toward the camera (the near side), Z up; the ground is Z = 0.
Solids: `ell` (an ellipsoid, may be pitched), `limb` (a tube through points, tapering), `sheet` (a thin membrane: a
sail, frill, wing, shield or banner), `dot` (one pixel: an eye, a glint). Each has one 8-tone ramp, is lit from the
upper left, and is cut to clean tone steps; where one part passes in front of another the far one darkens, and the
whole gets the dark outline. `tex` adds hair strands or ribs, `paint` recolours part of a solid (a belly, a saddle).

Sketches show shape, colours and idea only; nothing here is a finished sprite. No Tibia pixel or colour is read.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketchkit as K  # noqa: E402

R = K.R
OUTLINE = K.OUTLINE
W = 224                      # working canvas; the figure is cropped to 64 afterwards
O = W // 2


def _unit(v):
    v = np.asarray(v, float)
    return v / max(1e-9, np.linalg.norm(v))


def _hash(a):
    n = ((np.asarray(np.floor(a), np.int64) & 0xFFFFF) * 73856093) ^ 0x9E3779B9
    with np.errstate(over="ignore"):
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def strands(amp=1.0, along=(-0.3, 0, -1), width=1.5, length=5.0):
    """Hair: tone streaks that run along a body-space direction (strands, never grain)."""
    a = _unit(along)
    b1 = _unit(np.cross(a, (0, 1, 0)))
    b2 = np.cross(a, b1)

    def f(P):
        key = np.floor(P @ b1 / width) * 131 + np.floor(P @ b2 / width) * 17
        seg = np.floor((P @ a + _hash(key) * length) / length)
        return amp * (_hash(key * 7 + seg * 1013) - 0.5) * 2
    return f


def ribs(hub, n=(0, 1, 0), step=18.0, amp=1.6, start=0.0):
    """Dark ribs fanning out from a hub across a membrane whose face looks along n (a sail's spines, a frill's rays)."""
    hub, n = np.asarray(hub, float), _unit(n)
    e1 = _unit(np.cross(n, (0.3, 0.2, 1)))
    e2 = np.cross(n, e1)

    def f(P):
        d = P - hub
        ang = np.degrees(np.arctan2(d @ e2, d @ e1)) + start
        return np.where(np.abs((ang % step) - step / 2) > step / 2 - step * 0.17, -amp, 0.0)
    return f


def bands(axis=(1, 0, 0), step=4.0, amp=1.2, duty=0.3):
    """Rings across a limb or horn (the ridges of a ram's horn, the bands of a tail)."""
    a = _unit(axis)
    return lambda P: np.where(((P @ a) % step) < step * duty, -amp, 0.0)


def bez(pts, n=14):
    """A smooth curve through 3 or 4 control points in body space."""
    p = [np.asarray(q, float) for q in pts]
    out = []
    for i in range(n + 1):
        t = i / n
        q = list(p)
        while len(q) > 1:
            q = [q[j] * (1 - t) + q[j + 1] * t for j in range(len(q) - 1)]
        out.append(q[0])
    return out


class Beast:
    def __init__(self, elevation=58, azimuth=11, shear=-0.2, anchor=(61, 61), scale=1.0):
        a, e = math.radians(azimuth), math.radians(elevation)
        self.c = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])   # toward the camera
        self.r = np.array([math.cos(a), -math.sin(a), 0.0])
        self.u = np.cross(self.r, self.c)
        self.k = shear
        self.s = scale
        self.L = _unit(-0.55 * self.r + 0.75 * self.u + 0.45 * self.c)       # light from the upper left, a little front
        self.anchor = anchor
        self.prims, self.dots, self.groups = [], [], {}
        ys, xs = np.mgrid[0:W, 0:W]
        uy = (O - ys) / scale
        ux = (xs - O) / scale + self.k * uy
        self.P0 = ux[..., None] * self.r + uy[..., None] * self.u
        self.z = np.full((W, W), -1e9)
        self.nrm = np.zeros((W, W, 3))
        self.own = -np.ones((W, W), int)
        self._cache = None

    def scr(self, p):
        p = np.asarray(p, float)
        ux, uy = p @ self.r, p @ self.u
        return O + self.s * (ux - self.k * uy), O - self.s * uy

    def _prim(self, rmp, lo, hi, grp, tex, paint, flat):
        g = self.groups.setdefault(grp if grp is not None else f"_{len(self.prims)}", len(self.groups))
        self.prims.append(dict(ramp=rmp, lo=lo, hi=hi, grp=g, tex=tex, paint=paint or [], flat=flat))
        return len(self.prims) - 1

    def _put(self, i, sl, t, n, hit):
        better = hit & (t > self.z[sl])
        self.z[sl] = np.where(better, t, self.z[sl])
        self.nrm[sl] = np.where(better[..., None], n, self.nrm[sl])
        self.own[sl] = np.where(better, i, self.own[sl])

    def _sphere(self, i, C, rad):
        sx, sy = self.scr(C)
        m = rad * 1.25 * self.s + 2
        x0, x1, y0, y1 = int(max(0, sx - m)), int(min(W, sx + m + 1)), int(max(0, sy - m)), int(min(W, sy + m + 1))
        if x0 >= x1 or y0 >= y1:
            return
        sl = (slice(y0, y1), slice(x0, x1))
        d = np.asarray(C, float) - self.P0[sl]
        tc = d @ self.c
        q = rad * rad - ((d * d).sum(-1) - tc * tc)
        hit = q >= 0
        t = tc + np.sqrt(np.where(hit, q, 0))
        n = (self.P0[sl] + t[..., None] * self.c - C) / rad
        self._put(i, sl, t, n, hit)

    # ---- solids
    def ell(self, c, radii, rmp, pitch=0.0, yaw=0.0, lo=1, hi=6, grp=None, tex=None, paint=None):
        """An ellipsoid; pitch lifts its front (degrees), yaw swings its front toward the camera."""
        i = self._prim(rmp, lo, hi, grp, tex, paint, None)
        p, y = math.radians(pitch), math.radians(yaw)
        Ry = np.array([[math.cos(p), 0, -math.sin(p)], [0, 1, 0], [math.sin(p), 0, math.cos(p)]])
        Rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        rot = Rz @ Ry
        Minv = np.diag(1.0 / np.asarray(radii, float)) @ rot.T
        sl = (slice(0, W), slice(0, W))
        pp = (self.P0 - np.asarray(c, float)) @ Minv.T
        dd = Minv @ self.c
        a2, b, cc = dd @ dd, pp @ dd, (pp * pp).sum(-1) - 1
        disc = b * b - a2 * cc
        hit = disc >= 0
        t = (-b + np.sqrt(np.where(hit, disc, 0))) / a2
        n = (pp + t[..., None] * dd) @ Minv
        n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
        self._put(i, sl, t, n, hit)
        return self

    def limb(self, pts, rad, rmp, lo=1, hi=6, grp=None, tex=None, paint=None):
        """A tube through the points; rad is one radius or (start, end) to taper."""
        i = self._prim(rmp, lo, hi, grp, tex, paint, None)
        r0, r1 = (rad, rad) if isinstance(rad, (int, float)) else rad
        p = [np.asarray(q, float) for q in pts]
        seg = [np.linalg.norm(p[j + 1] - p[j]) for j in range(len(p) - 1)]
        total, done = max(1e-6, sum(seg)), 0.0
        for j, s in enumerate(seg):
            n = max(1, int(s / 0.4))
            for q in range(n + (j == len(seg) - 1)):
                f = (done + s * q / n) / total
                self._sphere(i, p[j] + (p[j + 1] - p[j]) * q / n, max(0.35, r0 + (r1 - r0) * f))
            done += s
        return self

    def ball(self, c, rad, rmp, **k):
        return self.limb([c, c], rad, rmp, **k)

    def sheet(self, pts, rmp, lo=2, hi=6, grp=None, tex=None, paint=None, tone=None):
        """A thin membrane: a fan of triangles from the first point. Lit by which way its face looks."""
        i = self._prim(rmp, lo, hi, grp, tex, paint, tone)
        p = [np.asarray(q, float) for q in pts]
        sl = (slice(0, W), slice(0, W))
        for j in range(1, len(p) - 1):
            A, B, C = p[0], p[j], p[j + 1]
            n = np.cross(B - A, C - A)
            if np.linalg.norm(n) < 1e-6:
                continue
            n = _unit(n)
            den = n @ self.c
            if abs(den) < 0.04:
                continue
            t = ((A - self.P0) @ n) / den
            H = self.P0 + t[..., None] * self.c
            v0, v1, v2 = C - A, B - A, H - A
            d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
            d02, d12 = v2 @ v0, v2 @ v1
            inv = 1.0 / (d00 * d11 - d01 * d01)
            uu, vv = (d11 * d02 - d01 * d12) * inv, (d00 * d12 - d01 * d02) * inv
            hit = (uu >= -0.02) & (vv >= -0.02) & (uu + vv <= 1.02)
            self._put(i, sl, t, np.broadcast_to(n if den > 0 else -n, self.P0.shape), hit)
        return self

    def fan(self, hub, e1, e2, radius, a0, a1, rmp, n=9, scallop=0.0, **k):
        """A fan-shaped membrane in the plane of e1 and e2 around a hub: radius at angles a0..a1 (degrees from e1 toward
        e2), its rim scalloped between n spines when scallop > 0. `radius` may be a function of the angle."""
        hub, e1, e2 = np.asarray(hub, float), _unit(e1), _unit(e2)
        pts = [hub]
        steps = n * 4
        for s in range(steps + 1):
            ang = a0 + (a1 - a0) * s / steps
            rr = radius(ang) if callable(radius) else radius
            rr *= 1 - scallop * abs(math.sin(math.pi * s / 4))
            pts.append(hub + rr * (math.cos(math.radians(ang)) * e1 + math.sin(math.radians(ang)) * e2))
        return self.sheet(pts, rmp, **k)

    def dot(self, p, colour, bias=2.5):
        self.dots.append((np.asarray(p, float), colour, bias))
        return self

    # ---- drawing
    def _east(self):
        if self._cache is not None:
            return self._cache
        solid = self.own >= 0
        P = self.P0 + self.z[..., None] * self.c
        T = np.zeros((W, W))
        rgbr = [None] * len(self.prims)
        ramp_of = -np.ones((W, W), int)
        ramps = []
        for i, pr in enumerate(self.prims):
            m = self.own == i
            if not m.any():
                continue
            if pr["flat"] is not None:
                t = np.full(m.sum(), float(pr["flat"]))
            else:
                dif = np.clip(self.nrm[m] @ self.L, 0, 1)
                t = pr["lo"] + (pr["hi"] - pr["lo"]) * (0.18 + 0.82 * dif)
            if pr["tex"]:
                t = t + pr["tex"](P[m])
            T[m] = t
            ramps.append(pr["ramp"])
            ramp_of[m] = len(ramps) - 1
            for sel, rmp in pr["paint"]:
                mm = np.zeros((W, W), bool)
                mm[m] = sel(P[m])
                ramps.append(rmp)
                ramp_of[mm] = len(ramps) - 1
        grp = np.where(solid, np.array([p["grp"] for p in self.prims] + [-1])[self.own], -1)
        halo = np.zeros((W, W), bool)                            # a part passing in front draws a dark line on what is behind
        for dy, dx in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            g2 = np.roll(grp, (-dy, -dx), (0, 1))
            z2 = np.roll(self.z, (-dy, -dx), (0, 1))
            halo |= solid & (g2 != grp) & (g2 >= 0) & (z2 > self.z + 1.2)
        T[halo] -= 2.2
        below = np.roll(solid, -1, 0) & np.roll(solid, -1, 1)
        T[solid & ~below] -= 1.0                                  # the lower right rim
        T = np.clip(np.round(T), 0, 7).astype(int)
        img = np.zeros((W, W, 4), np.uint8)
        for j, rmp in enumerate(ramps):
            m = ramp_of == j
            img[m, :3] = np.array(rmp)[T[m]]
            img[m, 3] = 255
        for p, col, bias in self.dots:
            sx, sy = (int(round(v)) for v in self.scr(p))
            if 0 <= sx < W and 0 <= sy < W and solid[sy, sx] and self.z[sy, sx] <= p @ self.c + bias:
                img[sy, sx, :3] = col
        pad = np.pad(solid, 1)
        edge = (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]) & ~solid
        img[edge, :3] = OUTLINE
        img[edge, 3] = 255
        ys, xs = np.nonzero(img[..., 3])
        x1, y1 = xs.max(), ys.max()
        w, h = x1 - xs.min() + 1, y1 - ys.min() + 1
        self.size = (int(w), int(h))
        ax = self.anchor[0] if w <= self.anchor[0] + 1 else 63          # too big: let it reach the canvas edge
        ay = self.anchor[1] if h <= self.anchor[1] + 1 else 63
        out = np.zeros((64, 64, 4), np.uint8)
        sx0, sy0 = x1 - ax, y1 - ay
        cx0, cy0 = max(0, sx0), max(0, sy0)
        out[cy0 - sy0:64, cx0 - sx0:64] = img[cy0:sy0 + 64, cx0:sx0 + 64]
        self.clipped = w > 64 or h > 64
        self._cache = out
        return out

    def render(self, view="E"):
        a = self._east()
        return Image.fromarray(a if view == "E" else np.ascontiguousarray(a.transpose(1, 0, 2)), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)
