#!/usr/bin/env python3
"""The once-a-season monsters rendered again so they belong in the game (Jay, 2026-12-26, on five of them: "looks like
its from a different game", "looks drawn kinda", "doesnt match the rest of the game"; on the Watchman: "i like it a
lot, but make sure it looks like it belongs in the game").

The first drawings were flat fills cut by hard light bands inside one thick even black line. Here every part is
shaded round, as a form: light from the upper left falling off over many small tone steps, a soft shadow where one
part lies under another, a little texture that follows the material, and an outline that takes the dark of the part
it runs round (lighter on the lit side) and not one black. Designs, poses and colours are kept.

  python art/sketches/ai2_round.py [watchman]      # -> .local/review/season2/<name>/{E_0.png, sheet.png}

Drawn by hand with no Tibia figure under them. `belong()` lays a figure between two of Tibia's creatures at game size
for the "which one does not belong" test; that picture holds Tibia sprites and stays under .local/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
OUT = ROOT / ".local" / "review" / "season2"
Y, X = np.mgrid[0:64, 0:64]
SPEC = [(22, 52, 62), (44, 96, 108), (84, 148, 156), (136, 196, 198), (192, 232, 228), (236, 252, 248)]
DARK = [(10, 12, 18), (22, 26, 36), (40, 46, 58), (62, 70, 84)]
IRON = [(16, 18, 26), (36, 42, 54), (64, 72, 88), (100, 110, 126), (140, 150, 164)]


def fine(ramp, n=10):
    """a ramp stretched to n small tone steps"""
    r = np.array(ramp, float)
    t = np.linspace(0, len(ramp) - 1, n)
    i = np.minimum(t.astype(int), len(ramp) - 2)
    return [tuple(int(round(v)) for v in r[k] + (r[k + 1] - r[k]) * (u - k)) for k, u in zip(i, t)]


def poly(points):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(points, fill=1)
    return np.array(m) > 0


def blur(f, times=3):
    f = f.astype(float)
    for _ in range(times):
        p = np.pad(f, 1, mode="edge")
        f = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8.0
    return f


class Fig:
    """lean: Tibia's figures are seen from above and in front, so a standing figure leans along the diagonal, head
    to the upper left and feet to the lower right; ours stood bolt upright, which alone made them look like another
    game beside Tibia's. Every polygon and pixel is turned by `lean` degrees about `about` as it is laid."""
    def __init__(self, lean=0.0, about=(47.0, 40.0), size=1.0, move=(0.0, 0.0), flip=False):
        self.lean, self.about, self.size, self.move, self.flip = np.radians(lean), about, size, move, flip
        self._init()

    def turn(self, pts):
        c, s_ = np.cos(self.lean) * self.size, np.sin(self.lean) * self.size
        cx, cy = self.about
        mx, my = self.move
        if self.flip:                                      # the upright drawing mirrored first, then leaned the same way
            pts = [(2 * cx - x, y) for x, y in pts]
        return [(cx + mx + (x - cx) * c + (y - cy) * s_, cy + my - (x - cx) * s_ + (y - cy) * c) for x, y in pts]

    def _init(self):
        self.a = np.zeros((64, 64, 4), np.uint8)
        self.dark = np.zeros((64, 64, 3), np.uint8)       # the outline colour each pixel would give
        self.part = np.zeros((64, 64), int)
        self.n = 0
        self.seam = 0.62

    def put(self, mask, ramp, round_=1.0, base=0.5, tex=None, lo=0.0, hi=1.0, shadow=True):
        """one form: lit from the upper left over the ramp's small steps; `round_` is how strongly it bulges"""
        if isinstance(mask, list):
            mask = poly(self.turn(mask))
        ramp = fine(ramp)
        self.n += 1
        if shadow:                                             # a soft shadow on what lies under its lower right
            under = np.zeros_like(mask)
            under[1:, 1:] = mask[:-1, :-1]
            sh = under & ~mask & (self.a[..., 3] > 0)
            self.a[sh, :3] = (self.a[sh, :3] * 0.72).astype(np.uint8)
        s = blur(mask, 4)
        gy, gx = np.gradient(s)
        lit = base + round_ * 2.6 * (0.55 * gx + 0.83 * gy)
        if tex is not None:
            lit = lit + (tex(*self.src()) if callable(tex) else tex)
        lit = np.clip(lit, lo, hi)
        idx = np.clip(np.rint(lit * (len(ramp) - 1)).astype(int), 0, len(ramp) - 1)
        cols = np.array(ramp, np.uint8)
        self.a[mask, :3] = cols[idx[mask]]
        self.a[mask, 3] = 255
        self.dark[mask] = (np.array(ramp[0]) * 0.42).astype(np.uint8)
        self.part[mask] = self.n
        return mask

    def flat(self, pts, col, dark=None):
        """one flat shape in one colour (a black face, a lit pane): clean at game size"""
        m = poly(self.turn(pts))
        self.n += 1
        self.a[m, :3] = col
        self.a[m, 3] = 255
        self.dark[m] = dark if dark is not None else (np.array(col) * 0.42).astype(np.uint8)
        self.part[m] = self.n
        return m

    def src(self):
        """for every picture pixel, where it sits in the upright drawing (so texture leans with the figure)"""
        c, s_ = np.cos(self.lean) / self.size, np.sin(self.lean) / self.size
        cx, cy = self.about
        dx, dy = X - cx - self.move[0], Y - cy - self.move[1]
        ux = cx + dx * c - dy * s_
        return (2 * cx - ux if self.flip else ux), cy + dx * s_ + dy * c

    def px(self, pts, col):
        """small flat marks (eyes, pane bars), each upright pixel laid as a leaning square"""
        for x, y in pts:
            m = poly(self.turn([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]))
            if not m.any():
                cxy = self.turn([(x + .5, y + .5)])[0]
                m = (X == int(cxy[0])) & (Y == int(cxy[1]))
            self.a[m, :3] = col
            self.a[m, 3] = 255

    def finish(self):
        """seams between parts in the lower part's own dark; then the outline in the local dark, lighter where the
        light strikes (upper left), so it is not one even black line"""
        a, part = self.a, self.part
        out = a.copy()
        for y in range(1, 63):
            for x in range(1, 63):
                p = part[y, x]
                if p and part[y - 1, x] and part[y - 1, x] != p and part[y - 1, x] > p:
                    pass
                if p and ((part[y, x - 1] and part[y, x - 1] < p) or (part[y - 1, x] and part[y - 1, x] < p)):
                    out[y, x, :3] = (a[y, x, :3] * self.seam).astype(np.uint8)      # the newer part's lit edge side: a seam
        a[:] = out
        for _ in range(3):                                            # no see-through holes where leaning shapes meet
            op = a[..., 3] > 0
            pd = np.pad(op, 1)
            n4 = pd[:-2, 1:-1].astype(int) + pd[2:, 1:-1] + pd[1:-1, :-2] + pd[1:-1, 2:]
            for y, x in zip(*np.nonzero(~op & (n4 >= 3))):
                for yy, xx in ((y, x - 1), (y - 1, x), (y, x + 1), (y + 1, x)):
                    if 0 <= yy < 64 and 0 <= xx < 64 and op[yy, xx]:
                        a[y, x] = a[yy, xx]
                        self.dark[y, x] = self.dark[yy, xx]
                        break
        op = a[..., 3] > 0
        for y in range(64):
            for x in range(64):
                if op[y, x]:
                    continue
                near = [(yy, xx) for yy, xx in ((y + 1, x), (y, x + 1), (y - 1, x), (y, x - 1)) if 0 <= yy < 64 and 0 <= xx < 64 and op[yy, xx]]
                if not near:
                    continue
                yy, xx = near[0]
                d = self.dark[yy, xx].astype(float)
                if (yy, xx) in ((y + 1, x), (y, x + 1)):               # the figure is below or right of this line: the lit side
                    d = d * 1.35 + 6
                a[y, x] = (*np.clip(d, 0, 255).astype(np.uint8), 255)
        return a


def watchman(view="E", step=0):
    """view: E as approved. W is the same drawing mirrored before it leans. S is E with the face square to us;
    N is W from behind, the face closed by the helm's neck guard. step 1..8: he has no feet, so he drifts: the
    whole figure rises and sinks a pixel and the rags of the hem swing."""
    import math
    ph = step / 8.0 * 2 * math.pi
    bob = (0, 0, 1, 1, 1, 1, 0, 0)[step - 1] if step else 0
    sw = math.sin(ph) * 1.6 if step else 0.0
    return _watchman(view, bob, sw)


def _watchman(view, bob, sw):
    """A ghost guard still on his last watch. Jay likes the design "a lot": a clear hat brim over a black face with
    two eyes, a ragged cloak with no feet, a lantern, a halberd. Clean shapes first, then the round shading; he leans
    a little, as the game's figures do, and stays inside the frame."""
    flip = view in "WN"
    f = Fig(lean=17, about=(46.0, 40.0), size=0.9, move=((0.0 if flip else -4.0), (-4.0 if flip else -1.0) + bob), flip=flip)
    folds = lambda x, y: 0.06 * np.sin(x * 1.1) + 0.04 * np.sin(x * 0.5 - 1.0)       # the cloak's hanging folds
    cloak = lambda x, y: folds(x, y) - np.clip((y - 50) / 14.0, 0, 1) * 0.25         # thinner toward the hem
    f.put([(56.5, 8), (59.5, 8), (59.5, 63), (56.5, 63)], SPEC, round_=1.6, base=0.42)            # the halberd's shaft
    f.put([(36, 40), (44, 35), (52, 35), (56, 41), (56, 52), (55 + sw, 61), (52, 53), (49.5 + sw, 63), (47, 53), (43.5 + sw, 62), (41, 53), (38 + sw, 59), (35, 47)],
          SPEC, round_=1.3, base=0.36, tex=cloak, hi=0.72)                           # the cloak, its hem in rags
    f.put([(46.5 + 7 * np.cos(t), 37.5 + 3.4 * np.sin(t)) for t in np.linspace(0, 6.283, 24)], SPEC,
          round_=1.0, base=0.52, hi=0.8)                                             # the shoulders, seen from above
    if view == "N":
        f.put([(40, 27), (52, 27), (53, 33), (49, 37), (43, 37), (39, 33)], SPEC, round_=1.2, base=0.34)   # the neck guard, from behind
    else:
        f.flat([(40, 27), (52, 27), (53, 33), (49, 37), (43, 37), (39, 33)], DARK[0])    # the black face
    f.put([(41, 24), (46, 17), (51, 20), (53, 26), (45, 25)], SPEC, round_=1.6, base=0.6)         # the kettle helm's dome
    f.put([(34, 29), (45, 23), (57, 25), (57, 29), (45, 28), (36, 32)], SPEC, round_=0.9, base=0.74)   # its wide brim
    f.put([(36, 40), (41, 39), (41, 49), (36, 50)], SPEC, round_=1.5, base=0.4, tex=folds)        # the arm that hangs
    f.put([(36, 49), (41, 49), (41, 52), (36, 52)], SPEC, round_=1.2, base=0.72)                  # its hand
    f.put([(56.6, 9), (58, 1), (59.4, 9)], SPEC, round_=0.8, base=0.85)                           # the halberd's spike
    f.put([(59.5, 9), (63, 8), (66.5, 12), (67, 17), (63.5, 21.5), (59.5, 20)], SPEC, round_=0.5, base=0.5,
          tex=lambda x, y: (x - 61) * 0.09)                                                        # one plain axe blade
    f.put([(50, 38), (54, 37), (58, 41), (57, 44), (52, 43)], SPEC, round_=1.5, base=0.42, tex=folds)   # the arm that holds it
    f.put([(55, 41), (61, 41), (61, 45), (55, 45)], SPEC, round_=1.3, base=0.8)                   # the fist round the shaft
    a = f.finish()
    # the lantern hangs plumb from the hand, drawn pixel by pixel so it can be named at game size: a cap, an iron
    # frame, two panes of cold light and a little glow round it
    hx, hy = (int(round(v)) for v in f.turn([(38.5, 52.5)])[0])
    hx = max(5, min(59, hx))
    K, D, M, L, W = (10, 12, 18), IRON[1], IRON[3], SPEC[4], SPEC[5]
    rows = ["..KKKK..",
            ".KMMMMK.",
            "KMMMMMMK",
            "KDDDDDDK",
            "KWWLKLLK",
            "KWLLKLLK",
            "KWLLKLLK",
            "KLLLKLLK",
            "KDDDDDDK",
            ".KKKKKK."]
    hy = min(hy, 63 - len(rows))
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != ".":
                a[hy + r, hx - 4 + c] = (*{"K": K, "D": D, "M": M, "L": L, "W": W}[ch], 255)
    for ex in {"E": (45.6, 50.2), "W": (45.6, 50.2), "S": (43.2, 48.6), "N": ()}[view]:   # two cold eyes, laid last
        x, y = f.turn([(ex, 31.2)])[0]
        a[int(y):int(y) + 2, int(x):int(x) + 2] = (*SPEC[5], 255)
    return a


ICE = [(18, 34, 70), (34, 66, 116), (58, 104, 160), (96, 150, 200), (146, 196, 230), (196, 228, 246), (236, 248, 255)]


def glass_fox():
    """A fox grown out of shard crystal with a light inside it (Jay: "doesnt match the rest of the game. i love the
    idea though"). The first one (our own hand drawing, ai2_redraws.py) was flat facets inside one black line with a
    square lamp in its side. Its outline is kept, pixel for pixel; inside it the fox is shaded as the game shades:
    round, lit from the upper left over many small steps, the back seen from above and brighter than the flank, the
    belly and the far legs in shadow, broad cut faces only a tone apart, a warm light that glows out through the
    chest and fades with distance, and an outline of deep blue glass, lighter on the lit side."""
    src = OUT / "glass_fox" / "E_0_first.png"
    if not src.exists():
        src = OUT / "glass_fox" / "E_0.png"
    w = np.array(Image.open(src).convert("RGBA"))
    op = w[..., 3] > 0
    lum = np.where(op, 0.299 * w[..., 0] + 0.587 * w[..., 1] + 0.114 * w[..., 2], 0.0)
    warm0 = op & (w[..., 0].astype(int) > w[..., 2].astype(int) + 40)               # the old lamp and eye
    line = op & (lum < 45) & ~warm0
    body = op & ~line
    s4 = blur(body, 5)
    gy, gx = np.gradient(s4)
    v = 0.6 + 2.0 * (0.5 * gx + 0.86 * gy)                                           # round, lit from the upper left
    ys, xs = np.nonzero(body)
    top = np.full(64, 64)
    for x in range(64):
        col = np.nonzero(body[:, x])[0]
        if len(col):
            top[x] = col.min()
    depth = Y - top[None, :]
    v += np.clip(0.2 - depth * 0.03, -0.1, 0.2)                                   # the back from above; the belly darker
    old = np.where(warm0, 0.0, (lum - lum[body & ~warm0].mean()) / 255.0)
    v += 0.6 * old                                                                  # the first drawing's own planes, faintly
    v += np.where(((X * 0.8 + Y * 0.5) % 8.0) < 4.0, 0.035, -0.035)                  # broad cut faces, a tone apart
    v += (np.abs(((X * 0.8 + Y * 0.5) % 8.0) - 4.0) < 0.5) * 0.12                    # a bright edge where two faces meet
    lamp = np.argwhere(warm0 & (X < 52))                                             # the light sits where the old lamp was
    cy, cx = lamp.mean(0)
    cy, cx = cy + 2.0, cx + 2.0                                                      # deep in the chest, not on the back
    d = np.hypot(X - cx, (Y - cy) * 1.2)
    glow = np.clip(1.0 - d / 7.5, 0, 1) ** 1.3
    ramp = np.array(fine(ICE, 14), float)
    col = ramp[np.rint(np.clip(v, 0, 1) * 13).astype(int)]
    warm = np.array((255, 206, 120), float)
    col = col * (1 - 0.8 * glow[..., None]) + warm * (0.8 * glow[..., None])
    col = np.where((d < 1.7)[..., None], np.array((255, 250, 226), float), col)
    a = np.zeros_like(w)
    a[body, :3] = np.clip(col[body], 0, 255).astype(np.uint8)
    a[body, 3] = 255
    pd = np.pad(body, 1)
    lit = line & (pd[2:, 1:-1] | pd[1:-1, 2:])                                       # outline above or left of the body: the lit side
    a[line] = (*ICE[0], 255)
    a[lit] = (*ICE[1], 255)
    for y, x in zip(*np.nonzero(warm0 & (X >= 52))):                                   # its eye, lit from inside
        a[y, x] = (255, 232, 150, 255)
    return a


SPINE = [(30, 20, 14), (58, 40, 26), (96, 68, 42), (140, 104, 66), (196, 164, 116), (240, 222, 184)]
FACE = [(84, 56, 38), (132, 94, 64), (180, 138, 98), (222, 186, 144), (246, 224, 190)]
STEEL = [(44, 50, 62), (84, 92, 108), (130, 140, 156), (178, 188, 200), (222, 228, 236), (252, 254, 255)]
FUR = [(22, 22, 28), (44, 44, 52), (72, 72, 82), (104, 104, 114), (140, 140, 148), (178, 178, 184)]
PALE = [(110, 110, 118), (164, 164, 170), (208, 208, 212), (238, 238, 240), (254, 254, 254)]
BLACK = [(8, 8, 12), (22, 22, 28), (40, 40, 48), (60, 60, 70)]
HIDE = [(48, 28, 16), (84, 52, 28), (124, 82, 46), (164, 116, 70), (200, 156, 104)]
WOOL = [(70, 18, 20), (118, 30, 30), (164, 50, 44), (204, 88, 70)]
BRASS = [(78, 50, 14), (132, 90, 26), (190, 140, 44), (236, 196, 90)]
STONE = [(40, 38, 38), (68, 64, 60), (100, 94, 86), (132, 124, 112), (164, 156, 142), (196, 188, 172), (224, 218, 204)]
MOSS = [(30, 50, 22), (52, 84, 34), (84, 122, 48), (124, 160, 70)]
ell = lambda cx, cy, rx, ry, n=28: [(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(0, 6.283, n)]
grain = lambda k, amp=0.06: (lambda x, y: amp * np.sin(x * k + y * 0.7) * np.cos(y * k * 0.8 - x * 0.3))


def thimble():
    """Thimble, the Hedge Queen (Jay: "make thimbles hat on its head. also more detail. it looks drawn kinda"): a
    great hedgehog, the thimble worn on top of her head as a crown, real spines laid in rows that overlap like
    thatch, each with a pale tip, and a proper face: snout, wet nose, eye with a glint, ear, whiskers."""
    f = Fig()
    f.seam = 0.3                                                                     # a dark line under every quill
    f.put(ell(34, 48, 16, 10), SPINE, round_=1.3, base=0.1, tex=grain(1.9))          # the body under the spines
    for fx in (26, 42):                                                              # feet
        f.put(ell(fx, 58, 3.5, 2.2), FACE, round_=1.0, base=0.45)
    rows = [(37, 15.5, 10.5), (40, 12.0, 7.5), (44, 7.5, 4.0)]
    for r, (cy, rx, ry) in enumerate(rows):                                          # spines: rows from the rim to the crown
        n = max(3, int(rx * 0.62))
        for k in range(n + 1):
            t = np.pi * (1.02 - 0.80 * k / n)                                        # from the rump round to behind the head
            bx, by = 33 + rx * np.cos(t) * 1.12, cy + 6 - ry * np.sin(t)
            dx, dy = -0.72 + 0.25 * np.cos(t), -0.70                                 # they lie back, up and to the left
            L = 8.0 - r * 0.8
            f.put([(bx - 1.9, by + 1.2), (bx + 1.9, by + 0.6), (bx + dx * L, by + dy * L)], SPINE,
                  round_=0.6, base=0.5 + 0.1 * r + 0.1 * (k % 2), shadow=True)
            tx, ty = int(round(bx + dx * L)), int(round(by + dy * L))
            if 0 <= tx < 64 and 0 <= ty < 64:
                f.px([(tx, ty)], SPINE[5])                                           # the pale tip
    f.put(ell(50, 49, 6.5, 5.5), FACE, round_=1.4, base=0.5)                         # the head
    f.put([(54, 46.5), (62, 51), (62, 53), (54, 54)], FACE, round_=1.2, base=0.6)    # the snout
    f.put(ell(46.5, 44.5, 2.2, 2.4), FACE, round_=1.0, base=0.36)                    # an ear
    f.flat([(61, 50.5), (63.4, 50.5), (63.4, 53), (61, 53)], BLACK[0])               # a wet nose
    f.flat([(52, 47), (54, 47), (54, 49), (52, 49)], BLACK[0])                       # the eye
    f.put([(46.5, 38), (53.5, 38), (54.5, 44.5), (45.5, 44.5)], STEEL, round_=1.5, base=0.55)   # the thimble, on top of her head
    f.put(ell(50, 38, 3.5, 1.3), STEEL, round_=0.8, base=0.8)                        # its domed top
    f.put([(44.8, 43.6), (55.2, 43.6), (55.2, 45.4), (44.8, 45.4)], STEEL, round_=1.0, base=0.7)   # its rolled rim
    a = f.finish()
    for x, y in ((48, 40), (50, 40), (52, 40), (47, 42), (49, 42), (51, 42), (53, 42)):
        a[y, x, :3] = STEEL[1]                                                       # the thimble's dimples
    a[47, 52, :3] = (255, 255, 255)                                                  # the glint in her eye
    a[52, 62, :3] = (70, 70, 80)
    # (Jay, 2026-12-26: "remove the pixels under the mouth/nose": the whiskers are gone)
    return a


def mattock():
    """Mattock, the Old Digger (Jay: "needs to be detailed more. having a hard time telling which way its head is
    facing and what the pack is"): an old badger. His head is to the right and cannot be missed: a white face with
    two black stripes running back through the eyes, a black nose at the tip. On his back a small digger's pack:
    a leather satchel with a buckle, a rolled red blanket strapped on top, a lit lantern swinging behind it."""
    f = Fig()
    f.put([(18, 50), (11, 47), (10, 50), (17, 54)], FUR, round_=1.0, base=0.45)      # a short tail
    for fx in (23, 29, 41, 47):                                                      # four short legs
        far = fx in (29, 47)
        f.put([(fx - 2.5, 53), (fx + 2.5, 53), (fx + 3, 60), (fx - 2, 60)], FUR, round_=1.4, base=0.12 if far else 0.3)
    f.put(ell(33, 48, 17, 8.5), FUR, round_=1.4, base=0.52, tex=grain(2.3, 0.07))    # the body, grey and grizzled
    f.put([(19, 52.5), (47, 52.5), (45, 56), (22, 56)], FUR, round_=1.0, base=0.14)     # the dark belly
    f.put([(25, 35), (39, 35), (40, 44.5), (24, 44.5)], HIDE, round_=1.3, base=0.5, tex=grain(1.3, 0.04))   # the satchel
    f.put([(24, 35), (40, 35), (40, 39), (24, 39)], HIDE, round_=1.0, base=0.66)     # its flap
    f.put([(22.5, 30), (41.5, 30), (41.5, 35.4), (22.5, 35.4)], WOOL, round_=1.9, base=0.5)     # the rolled blanket on top
    f.put(ell(41.5, 32.7, 1.6, 2.7), WOOL, round_=0.4, base=0.75)                    # the roll's end
    for sx in (27, 36):                                                              # two straps over the roll
        f.flat([(sx, 29.6), (sx + 1.6, 29.6), (sx + 1.6, 44.5), (sx, 44.5)], HIDE[0])
    f.flat([(31, 38), (34, 38), (34, 41), (31, 41)], BRASS[3], dark=BRASS[0])        # the buckle
    f.put([(18.5, 37), (23.5, 37), (23.5, 44), (18.5, 44)], BRASS, round_=0.9, base=0.5)        # the lantern behind the pack
    f.flat([(19.6, 38.6), (22.4, 38.6), (22.4, 42.6), (19.6, 42.6)], (255, 226, 130), dark=BRASS[0])
    f.flat([(20.4, 34.5), (21.6, 34.5), (21.6, 37), (20.4, 37)], BRASS[1])           # its hook
    f.put(ell(49, 47, 7, 6.5), PALE, round_=1.3, base=0.62)                          # the head: white
    f.put([(52, 43.5), (62, 49), (62, 52), (52, 53)], PALE, round_=1.2, base=0.7)    # the long snout
    f.flat([(42.5, 43), (47, 42), (57, 46.6), (60, 49.2), (56, 48.8), (47, 45.8), (43, 46.5)], BLACK[0])   # the stripe through the eye
    f.put(ell(44.5, 41.5, 2.3, 2.2), BLACK, round_=1.0, base=0.5)                    # the ear, white rimmed
    f.flat([(61, 48.5), (63.6, 48.5), (63.6, 51.5), (61, 51.5)], BLACK[0])           # the nose
    f.put([(15.5, 47.5), (17.5, 46), (40.5, 27), (39, 25.5)], HIDE, round_=0.8, base=0.75)      # his mattock, strapped across the pack
    f.put([(36, 24), (39, 22), (45, 27), (46, 31), (43, 29), (39, 26)], STEEL, round_=0.8, base=0.6)   # its pick
    f.put([(36, 24), (39, 26), (36, 29), (33, 30), (34, 27)], STEEL, round_=0.8, base=0.5)       # its flat blade
    body_id = None
    a = f.finish()
    fur = (np.all(a[..., :3] == np.array(fine(FUR)[5], np.uint8), -1) | (f.part == 6)) & (f.part == 6)
    hsh = (X * 7 + Y * 13 + (X * Y) % 5) % 9
    for y, x in zip(*np.nonzero(f.part == 6)):                                       # grizzled fur: short strokes lying back
        if hsh[y, x] == 0 and x > 1 and f.part[y, x - 1] == 6:
            a[y, x, :3] = FUR[5]
            a[y, x - 1, :3] = FUR[4]
        elif hsh[y, x] == 4:
            a[y, x, :3] = FUR[1]
    a[45, 51, :3] = (255, 255, 255)                                                  # the eye's glint inside the stripe
    a[40, 44, :3] = PALE[3]
    a[40, 45, :3] = PALE[3]
    for fx in (23, 29, 41, 47):                                                      # pale digging claws
        for c in (0, 2):
            a[60, fx - 1 + c] = (*PALE[3], 255)
    for x, y in ((40, 41.0), (33, 36), (26, 41)):                                    # stitches on the satchel
        a[int(y), x, :3] = HIDE[4]
    a[40, 21, :3] = (255, 252, 226)                                                  # the flame
    return a


def cairn(view="E", step=0):
    """view as for the Watchman (W mirrored before it leans, S the face square to us, N from behind, no face).
    step 1..8: the two foot stones and leg stones step in turn, the stack above them rocks a pixel."""
    import math
    ph = step / 8.0 * 2 * math.pi
    return _cairn(view, (math.sin(ph) * 2.5, max(0.0, math.cos(ph)) * 2.0, -math.sin(ph) * 2.5, max(0.0, -math.cos(ph)) * 2.0,
                         (0, -1, 0, 0, 0, -1, 0, 0)[step - 1]) if step else (0, 0, 0, 0, 0))


def _cairn(view, mv):
    """The Walking Cairn (Jay: "looks ok but looks like its from a different game"): a cairn that got up and
    walked. Separate weathered stones stacked with weight, each its own lump with its own tilt, dark gaps between
    them, chips out of their edges and moss on the tops; two ember eyes. It leans as the game's figures do."""
    flip = view in "WN"
    nx, nl, fx, fl, bob = mv
    f = Fig(lean=15, about=(44.0, 40.0), size=0.94, move=((-5.0 if flip else -1.0), 0.0), flip=flip)
    f.seam = 0.22
    st = lambda k: grain(1.6 + 0.37 * k, 0.07)
    stones = [  # (polygon, base light) from the ground up, the far side first
        ([(48, 54), (57, 53), (59, 60), (56, 63), (48, 62)], 0.38),                  # the far foot
        ([(32, 55), (42, 53), (45, 59), (43, 63), (33, 63), (30, 59)], 0.5),         # the near foot
        ([(47, 46), (56, 45), (58, 52), (55, 55), (47, 54)], 0.4),                   # the far leg
        ([(33, 46), (43, 45), (46, 51), (44, 55), (34, 55), (31, 50)], 0.52),        # the near leg
        ([(31, 39), (44, 37), (58, 39), (60, 44), (57, 47), (44, 48), (33, 47), (29, 43)], 0.5),   # the hip slab
        ([(56, 27), (62, 28), (64, 34), (62, 39), (57, 38)], 0.36),                  # the far arm
        ([(59, 38), (64, 39), (65, 46), (61, 48), (58, 44)], 0.4),                   # the far fist
        ([(33, 20), (45, 17), (56, 20), (59, 28), (57, 37), (45, 39), (34, 38), (30, 29)], 0.55),  # the chest boulder
        ([(26, 20), (34, 19), (36, 26), (33, 31), (26, 30), (23, 25)], 0.6),         # the near shoulder
        ([(23, 30), (31, 30), (33, 38), (30, 43), (23, 42), (20, 36)], 0.54),        # the near forearm
        ([(21, 42), (30, 42), (32, 49), (28, 53), (21, 51), (19, 46)], 0.6),         # the near fist
        ([(39, 8), (48, 7), (53, 11), (52, 17), (46, 19), (39, 18), (36, 13)], 0.6), # the head stone
        ([(42, 2), (47, 1.5), (49.5, 5), (47, 7.5), (42, 7.5), (40, 5)], 0.66),      # the little top stone
    ]
    for k, (pts, base) in enumerate(stones):
        dx, dy = ((fx, -fl), (nx, -nl), (fx * 0.5, -fl * 0.5), (nx * 0.5, -nl * 0.5))[k] if k < 4 else (0, bob)
        pts = [(x + dx, min(63.0, y + dy)) for x, y in pts]
        f.put(pts, STONE, round_=1.5, base=base, tex=st(k), hi=0.92)
    a = f.finish()
    rng = np.random.RandomState(7)
    part = f.part
    gap = np.zeros((64, 64), bool)                                                   # a dark gap wherever two stones meet
    gap[:, :-1] |= (part[:, :-1] != part[:, 1:]) & (part[:, :-1] > 0) & (part[:, 1:] > 0)
    gap[:-1, :] |= (part[:-1, :] != part[1:, :]) & (part[:-1, :] > 0) & (part[1:, :] > 0)
    a[gap, :3] = (26, 24, 26)
    for k in range(1, len(stones) + 1):                                              # moss on the tops, chips on the edges
        ys, xs = np.nonzero(part == k)
        if not len(ys):
            continue
        for x in np.unique(xs):
            col = ys[xs == x]
            if k in (5, 8, 9, 12, 13) and (x // 3 + k) % 3 != 0:
                for dy in range(1, 1 + rng.randint(1, 3)):
                    y = col.min() + dy
                    if part[y, x] == k:
                        a[y, x, :3] = MOSS[min(3, 3 - dy + rng.randint(0, 2))]
        for _ in range(3):                                                           # a chip or a crack
            i = rng.randint(len(ys))
            y, x = ys[i], xs[i]
            a[y, x, :3] = STONE[1]
            if x + 1 < 64 and part[y, x + 1] == k:
                a[y, x + 1, :3] = STONE[5]
    bx, by = (int(round(v)) for v in f.turn([(45.5 if view in "EW" else 41.5, 10.5 + bob)])[0])
    if flip:
        bx -= 7
    if view == "N":
        return a
    a[by, bx - 1:bx + 9, :3] = (26, 24, 26)                                          # a dark brow crack: the face looks east
    a[by + 1:by + 4, bx:bx + 8, :3] = STONE[1]                                       # the shadowed hollow under it
    for ex in (bx + 1, bx + 5):                                                      # two ember eyes
        a[by + 1:by + 3, ex:ex + 2] = (255, 190, 60, 255)
        a[by + 1, ex] = (255, 246, 200, 255)
    return a


FIGS = {"watchman": ("The Unrelieved Watchman", watchman), "glass_fox": ("The Glass Fox", glass_fox),
        "thimble": ("Thimble, the Hedge Queen", thimble), "mattock": ("Mattock, the Old Digger", mattock),
        "walking_cairn": ("The Walking Cairn", cairn)}


def belong(name, looks=(48, 73), names=("A", "B", "C")):
    """our figure between two of Tibia's creatures at game size and 3x, no labels but letters, for the test"""
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = [np.array(C.tibia_look(i).frames["E"][0]) for i in looks]
    ours = np.array(Image.open(OUT / name / "E_0.png").convert("RGBA"))
    row = [tib[0], ours, tib[1]]
    im = Image.new("RGBA", (3 * 210 + 20, 300), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    for i, fr in enumerate(row):
        h, w = fr.shape[:2]
        c = Image.fromarray(fr)
        im.alpha_composite(c, (20 + i * 210 + 64 - w, 10 + 64 - h))
        im.alpha_composite(c.resize((w * 3, h * 3), Image.NEAREST), (20 + i * 210 + 192 - w * 3, 90 + 192 - h * 3))
        d.text((20 + i * 210, 286), names[i], fill="white")
    im.convert("RGB").save(OUT / name / "belong.png")
    return OUT / name / "belong.png"


def main(which):
    from pl4_cousins_finish import font
    from pl4_drowned_east import cell
    for name in which or FIGS:
        title, fn = FIGS[name]
        f = fn()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        old = OUT / name / "E_0_first.png"
        if not old.exists() and (OUT / name / "E_0.png").exists():
            (OUT / name / "E_0.png").replace(old)                     # the first drawing kept beside it
        Image.fromarray(f).save(OUT / name / "E_0.png")
        im = Image.new("RGBA", (860, 470), (50, 50, 54, 255))
        d = ImageDraw.Draw(im)
        d.text((16, 8), title + ", facing east: rendered again", fill="white", font=font(19))
        d.text((16, 40), "GAME SIZE: new, first drawing", fill="white", font=font(12))
        im.alpha_composite(cell(f, 1), (16, 58))
        if old.exists():
            o = np.array(Image.open(old).convert("RGBA"))
            im.alpha_composite(cell(o, 1), (86, 58))
            im.alpha_composite(cell(o, 3), (16, 250))
            d.text((16, 232), "first drawing", fill="white", font=font(12))
        im.alpha_composite(cell(f, 2), (16, 130).__class__((170, 58)))
        d.text((320, 40), "new, enlarged", fill="white", font=font(12))
        im.alpha_composite(cell(f, 6), (320, 58))
        im.convert("RGB").save(OUT / name / "sheet.png")
        print(OUT / name / "sheet.png")


if __name__ == "__main__":
    main(sys.argv[1:])
