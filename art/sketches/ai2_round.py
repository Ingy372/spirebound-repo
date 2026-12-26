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
    def __init__(self, lean=0.0, about=(47.0, 40.0), size=1.0, move=(0.0, 0.0)):
        self.lean, self.about, self.size, self.move = np.radians(lean), about, size, move
        self._init()

    def turn(self, pts):
        c, s_ = np.cos(self.lean) * self.size, np.sin(self.lean) * self.size
        cx, cy = self.about
        mx, my = self.move
        return [(cx + mx + (x - cx) * c + (y - cy) * s_, cy + my - (x - cx) * s_ + (y - cy) * c) for x, y in pts]

    def _init(self):
        self.a = np.zeros((64, 64, 4), np.uint8)
        self.dark = np.zeros((64, 64, 3), np.uint8)       # the outline colour each pixel would give
        self.part = np.zeros((64, 64), int)
        self.n = 0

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

    def src(self):
        """for every picture pixel, where it sits in the upright drawing (so texture leans with the figure)"""
        c, s_ = np.cos(self.lean) / self.size, np.sin(self.lean) / self.size
        cx, cy = self.about
        dx, dy = X - cx - self.move[0], Y - cy - self.move[1]
        return cx + dx * c - dy * s_, cy + dx * s_ + dy * c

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
                    out[y, x, :3] = (a[y, x, :3] * 0.62).astype(np.uint8)      # the newer part's lit edge side: a seam
        a[:] = out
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


def watchman():
    """A ghost guard still on his last watch, his lantern long out. The design, pose and colours of the first
    drawing, part for part; only the rendering is new."""
    f = Fig(lean=36, about=(44.0, 42.0), size=0.88, move=(-1.0, -2.0))
    folds = lambda x, y: 0.07 * np.sin(x * 1.25 + y * 0.12) + 0.05 * np.sin(x * 0.5 - 1.0)   # the cloak's hanging folds
    cloak = lambda x, y: folds(x, y) - np.clip((y - 50) / 14.0, 0, 1) * 0.28         # it thins to nothing at the hem
    f.put([(57, 8), (59, 8), (59, 62), (57, 62)], SPEC, round_=1.6, base=0.4)       # the halberd's shaft, behind him
    f.put([(37, 39), (45, 34), (52, 35), (55, 41), (55, 52), (53, 59), (50, 55), (47, 62), (44, 56), (41, 61), (38, 54), (36, 47)],
          SPEC, round_=1.3, base=0.34, tex=cloak, hi=0.7)                   # the cloak, its hem in rags
    f.put([(46.5 + 6.5 * np.cos(t), 37.0 + 3.2 * np.sin(t)) for t in np.linspace(0, 6.283, 24)], SPEC, round_=1.0, base=0.5, hi=0.78)   # the shoulders, seen from above
    f.put([(40, 27), (46, 25), (51, 27), (52, 32), (48, 36), (42, 36), (39, 32)], DARK, round_=0.5, base=0.25, hi=0.6)   # the empty face
    f.put([(41, 23), (46, 18), (51, 21), (52, 26), (45, 24)], SPEC, round_=1.6, base=0.62)        # the kettle helm's dome
    f.put([(36, 28), (45, 23), (55, 25), (55, 28), (45, 27), (38, 31)], SPEC, round_=1.1, base=0.7)   # its brim
    f.px([(x, 26 + (45 - x) // 5) for x in range(38, 45)] + [(x, 26) for x in range(46, 54)], SPEC[5])   # the brim's lit lip
    f.put([(37, 40), (41, 39), (41, 49), (37, 50)], SPEC, round_=1.5, base=0.38, tex=folds)       # the arm that hangs
    f.put([(37, 49), (41, 49), (41, 52), (37, 52)], SPEC, round_=1.2, base=0.7)                   # its hand
    f.put([(33, 52), (43, 52), (43, 62), (33, 62)], IRON, round_=1.2, base=0.5)                   # the dead lantern
    f.px([(x, y) for x in range(35, 42) for y in range(54, 61)], DARK[0])                         # its dark panes
    f.px([(38, y) for y in range(54, 61)] + [(x, 57) for x in range(35, 42)], IRON[3])            # the pane bars
    f.px([(37, 52), (38, 51), (39, 52)], DARK[3])                                                 # its ring
    f.put([(56.5, 9), (58, 1), (59.5, 9)], SPEC, round_=0.8, base=0.8)                            # the halberd's spike
    f.put([(59, 8), (63, 11), (63, 20), (59, 23)], SPEC, round_=0.4, base=0.35,
          tex=lambda x, y: (x - 59) * 0.16)                                                                      # its blade, bright at the edge
    f.put([(57, 11), (51, 15), (57, 19)], SPEC, round_=0.9, base=0.5)                            # its hook
    f.put([(50, 38), (54, 37), (58, 41), (57, 44), (52, 43)], SPEC, round_=1.5, base=0.4, tex=folds)   # the arm that holds it
    f.put([(55, 41), (61, 41), (61, 45), (55, 45)], SPEC, round_=1.3, base=0.78)                  # the fist round the shaft
    f.px([(56, 43), (58, 43), (60, 43)], SPEC[2])                                                 # its knuckles
    a = f.finish()
    for ex in (46.5, 50.5):                                                           # two cold eyes, laid last so nothing dims them
        x, y = f.turn([(ex, 30.8)])[0]
        a[int(y), int(x)] = (*SPEC[5], 255)
        a[int(y) + 1, int(x)] = (*SPEC[3], 255)
    return a


FIGS = {"watchman": ("The Unrelieved Watchman", watchman)}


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
