#!/usr/bin/env python3
"""HL9, the Hornguard, second round of sketches (Jay, 2026-12-23: "For the hornguard I don't like any. The design is
cool but it's all broken for the facing west. For color and concept I like C.").

All three keep C's colour and concept (bronze helm with wide bone horns, ox-red tabard, an iron shield with the herd's
skull and a pair of horns over its rim, a flanged mace) and stand on our watchguard's figure. They are drawn as pixel art on a
person's own parts (the first try on the watchguard mannequin read as a red slab). They differ only in how
the SIDE view carries shield and mace, and each is shown south, east and west:
  A  the shield on the far arm, seen nearly edge-on ahead of the body; the mace raised in the weapon hand
  B  the shield slung on the back, its horns standing over the shoulders; the mace held across the body in both hands
  C  the shield stood on its point on the ground ahead of him, one hand on its rim; the mace over the other shoulder

  python art/sketches/hl9_hornguard.py      # sheet -> .local/review/hl9/fable/hornguard_round2.png (local: Tibia beside)
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

from figkit import big, ROOT  # noqa: E402
from pixkit import Pix, H  # noqa: E402
from hl9_fable import BRONZE, OXRED, BONE, IRON, WOOD  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "fable"
VIEWS = "SEW"
DARK = H("#0a0a0c #121214 #1a1a1e #222228 #2c2c34 #383842 #464652 #565664")

# A person as Tibia and our watchguard lay one on the canvas (measured 2026-12-23): the head up and to the left of the
# feet at about 45 degrees. Points are given as (up the body, across it); across runs toward the way he faces in the
# side views (east: right and up; west: left and down) and toward his left hand in the south view.
FEET = (51.0, 56.0)
UP = (-0.694, -0.72)
OUTW = (0.72, -0.694)


class Man:
    def __init__(self, view):
        self.v, self.m, self.p = view, (-1 if view == "W" else 1), Pix()

    def P(self, u, c):
        c *= self.m
        return (FEET[0] + UP[0] * u + OUTW[0] * c, FEET[1] + UP[1] * u + OUTW[1] * c)

    def A(self, *pts):
        return [self.P(u, c) for u, c in pts]

    def part(self, name, mask, rmp, **k):
        self.p.part(name, mask, rmp, **k)

    def legs(self):
        if self.v == "S":
            for n, c in (("leg_l", 2.9), ("leg_r", -2.9)):
                self.part(n, Pix.m_tube(self.A((13, c * 0.8), (7, c), (2.6, c)), (4.2, 3.4)), IRON, lo=1, hi=5, r=1)
                x, y = self.P(1.6, c)
                self.part("boot" + n[-2:], Pix.m_ell(x + 0.8, y + 1.2, 2.3, 2.0), DARK, lo=2, hi=6, r=1)
            return
        self.part("leg_far", Pix.m_tube(self.A((13, 2.4), (8, 3.0), (4.4, 3.2)), (4.0, 3.2)), IRON, lo=0.5, hi=3.8, r=1)
        self.part("boot_far", Pix.m_tube(self.A((3.8, 2.8), (3.2, 6.4)), (3.6, 3.0)), DARK, lo=2, hi=5, r=1)
        self.part("leg_near", Pix.m_tube(self.A((13, -2.2), (7, -2.6), (2.6, -2.6)), (4.4, 3.4)), IRON, lo=1, hi=5.4, r=1)
        self.part("boot_near", Pix.m_tube(self.A((1.8, -3.0), (0.8, 0.8)), (3.8, 3.2)), DARK, lo=2, hi=6, r=1)

    def body(self):
        self.part("torso", Pix.m_tube(self.A((13, 0), (20, 0.2), (26.6, 0)), (8.4, 9.6)), OXRED, lo=1, hi=5.6, r=2)
        self.part("shoulders", Pix.m_tube(self.A((27, -4.6), (27.4, 4.6)), (4.8, 4.4)), BRONZE, lo=2, hi=6.6, r=2)
        p = self.p
        for u, c0, c1 in ((15.4, -4, 4),):                                          # the belt
            for q in _line(self.A((u, c0), (u, c1))):
                p.set([q], BRONZE, 4) if p.owner[q[1], q[0]] == p.names.get("torso", -9) else None
        cx = 0 if self.v == "S" else 1.6                                            # the tabard's bone stripe
        for q in _line(self.A((16.4, cx), (25, cx))):
            if p.owner[q[1], q[0]] == p.names.get("torso", -9):
                p.set([q], BONE, 5)

    def arm(self, name, pts, w=(3.6, 3.0), under=False):
        self.part(name, Pix.m_tube(self.A(*pts), w), BRONZE, lo=1.6, hi=6, r=1, under=under)
        x, y = self.P(*pts[-1])
        self.part(name + "_hand", Pix.m_ell(x, y, 1.6, 1.6), DARK, lo=2, hi=6, r=1, under=under)

    def helm(self):
        x, y = self.P(33.2, 0.3)
        # the two wide horns first (C's), standing out to the sides of the helm and curling up
        if self.v == "S":
            roots = ((x - 3.6, y - 2.6, -1), (x + 3.6, y - 2.6, 1))
        else:
            roots = ((x - 3.2, y - 1.0, -1), (x + 2.2, y - 3.8, 1))
        for i, (rx, ry, s) in enumerate(roots):
            self.part(f"horn{i}", Pix.m_tube([(rx, ry), (rx + s * 4.6, ry - 1.6), (rx + s * 6.6, ry - 5.6), (rx + s * 5.6, ry - 10)], (2.8, 0.8)),
                      BONE, lo=3, hi=7, r=1)
        self.part("helm", Pix.m_ell(x, y, 5.4, 5.4), BRONZE, lo=1.6, hi=6.8, r=2)
        p = self.p
        if self.v == "S":                                                           # the T of the visor
            for q in _line(self.A((34.4, -2.6), (34.4, 2.6))) + _line(self.A((34.4, 0), (30.2, 0))):
                p.set([q], DARK, 0)
        else:                                                                       # the eye slit on the side he faces
            for q in _line(self.A((34.2, 1.6), (34.2, 4.6))) + _line(self.A((33.6, 3.4), (30.8, 3.4))):
                p.set([q], DARK, 0)
            for q in _line(self.A((36.6, -3.6), (31, -4.2))):                       # a ridge down the back of the helm
                if p.owner[q[1], q[0]] == p.names["helm"]:
                    p.set([q], BRONZE, 2)

    def shield(self, u0, u1, c0, c1, under=False, horns=True, face=True):
        """C's horn wall: iron, a bronze rim, the herd's skull, two horns over the rim. From u0 (its point) to u1."""
        cm = (c0 + c1) / 2
        outl = self.A((u1, c0), (u1, c1), (u0 + 5, c1), (u0, cm), (u0 + 5, c0))
        if horns:
            for i, (c, s) in enumerate(((c0 + 0.6, -1), (c1 - 0.6, 1))):
                x, y = self.P(u1 - 0.6, c)
                self.part(f"shorn{i}", Pix.m_tube([(x, y), (x + s * 2.6 * self.m - 1.6, y - 3.2), (x + s * 2.0 * self.m - 3.6, y - 7.4)], (2.4, 0.8)),
                          BONE, lo=3, hi=7, r=1, under=under)
        self.part("shield", Pix.m_poly(outl), IRON, lo=1.6, hi=5, r=1, under=under)
        p = self.p
        sid = p.names["shield"]
        for a, b in zip(outl, outl[1:] + outl[:1]):
            for q in _line([a, b]):
                if 0 <= q[0] < 64 and 0 <= q[1] < 64 and p.owner[q[1], q[0]] == sid:
                    p.set([q], BRONZE, 5)
        if face and abs(c1 - c0) >= 6:
            x, y = (round(v) for v in self.P((u0 + u1) / 2 + 2, cm))
            sk = [(x, y), (x + 1, y), (x, y - 1), (x + 1, y - 1), (x - 1, y), (x, y + 1)]
            p.set([q for q in sk if p.owner[q[1], q[0]] == sid], BONE, 6)
            p.set([q for q in [(x, y)] if p.owner[q[1], q[0]] == sid], DARK, 0)

    def mace(self, a, b, under=False):
        self.part("shaft", Pix.m_tube(self.A(a, b), (1.7, 1.7)), WOOD, lo=3, hi=6, r=1, under=under)
        x, y = self.P(*b)
        self.part("mace", Pix.m_ell(x, y, 3.2, 3.2), IRON, lo=2, hi=7, r=1, under=under)
        mid = self.p.names["mace"]
        for dx, dy in ((0, -3), (3, 0), (-3, 0), (0, 3), (-2, -2), (2, -2)):          # the flanges' bone studs
            q = (round(x + dx), round(y + dy))
            if 0 <= q[0] < 64 and 0 <= q[1] < 64 and self.p.owner[q[1], q[0]] == mid:
                self.p.set([q], BONE, 7)

    def image(self):
        img = np.array(self.p.render("E"))
        return Image.fromarray(img)


def _line(pts):
    from pixkit import path
    return [(int(x), int(y)) for x, y in path([(round(x), round(y)) for x, y in pts])]


def far_arm(view):
    """A: the shield on the far arm, seen nearly edge-on ahead of the body; the mace raised in the weapon hand."""
    m = Man(view)
    if view == "S":                 # facing us: the shield on his left arm covers half of him, no more
        m.legs(); m.body()
        m.arm("arm_r", [(26, -5.6), (21, -7.4), (17, -8.4)])
        m.mace((17, -8.4), (30, -10.6))
        m.shield(9, 25, 0.6, 9.6)
        m.helm()
    elif view == "E":               # his left arm is the far one: a narrow board beyond the body line
        m.shield(9, 26, 4.4, 9.4, face=False)
        m.legs(); m.body()
        m.arm("arm_n", [(26, -5.6), (22, -8.6), (24, -11.6)])
        m.mace((24, -11.6), (33, -13.4))
        m.helm()
    else:                           # facing west his left arm is the near one: the same narrow board, this side of him
        m.mace((22, -5), (34, -8.6))
        m.legs(); m.body()
        m.shield(9, 26, 4.4, 9.4, face=False)
        m.arm("arm_n", [(26, 3.6), (21, 5.4), (18.6, 6.4)])
        m.helm()
    return m.image()


def slung(view):
    """B: the shield slung on the back, its horns over the shoulders; the mace across the body in both hands."""
    m = Man(view)
    if view == "S":
        m.shield(10, 29, -7.4, 7.4, face=False)
        m.legs(); m.body()
        m.mace((15, -6), (27.6, 7.6))
        m.arm("arm_r", [(26, -5.6), (20, -6.8), (17, -4.6)])
        m.arm("arm_l", [(26, 5.6), (23, 7.2), (23.6, 5.2)])
        m.helm()
    else:
        m.shield(10, 30, -9.4, -4.6, face=False)
        m.legs(); m.body()
        m.mace((15, -3), (27.6, 7.6))
        m.arm("arm_n", [(26, -5.2), (20.6, -5.6), (17.6, -2)])
        m.helm()
    return m.image()


def planted(view):
    """C: the shield stood on its point on the ground beside him, a hand on its rim; the mace on the other shoulder."""
    m = Man(view)
    if view == "S":
        m.legs(); m.body()
        m.shield(3, 24, -12.8, -5.4)
        m.arm("arm_r", [(26, -5.6), (23.6, -8.6), (22, -10.6)])
        m.arm("arm_l", [(26, 5.6), (21, 7), (19, 5.4)])
        m.mace((19, 5.4), (31.6, 8.6))
        m.helm()
    elif view == "E":               # ahead of him: beyond the body line, its face to us
        m.shield(0, 22, 6.6, 14.4)
        m.legs(); m.body()
        m.arm("arm_n", [(26, -5.6), (21, -7), (19, -5.6)])
        m.mace((19, -5.6), (31.6, -8.6))
        m.helm()
    else:
        m.mace((19, -5.6), (31.6, -8.6))
        m.legs(); m.body()
        m.arm("arm_n", [(26, 4.6), (23.6, 7.6), (22, 9.6)])
        m.shield(2, 23, 5.6, 12.6)
        m.helm()
    return m.image()


IDEAS = [("A", "Shield on the far arm: seen nearly edge-on ahead of the body, so head, tabard and legs stay clear; the "
               "mace raised in the weapon hand", far_arm),
         ("B", "Shield slung on the back: its horns stand over the shoulders, the body is all in view; the mace held "
               "across the body in both hands", slung),
         ("C", "Shield stood on its point on the ground ahead of him, a hand on its rim; the mace resting on the "
               "other shoulder", planted)]
SHIFT = {}


def frame(letter, fn, view):
    im = fn(view)
    dx = SHIFT.get((letter, view), 0)
    if dx:
        out = Image.new("RGBA", im.size)
        out.alpha_composite(im, (dx, 0))
        im = out
    return im


def font(n):
    try:
        return ImageFont.truetype("arial.ttf", n)
    except OSError:
        return ImageFont.load_default()


def sheet():
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    Z, CW = 3, 3 * 64 * 3 + 30
    f_t, f_b, f_s = font(22), font(15), font(13)
    im = Image.new("RGBA", (3 * CW + 40, 640), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 12), "Hornguard, round 2: C's colour and concept, three ways to carry shield and mace (south, east, west)",
           fill=(0, 0, 0), font=f_t)
    x = 20
    refs = [("ours: watchguard", [Image.open(ROOT / "art" / "output" / "watchguard" / "frames" / f"{v}_0.png").convert("RGBA") for v in VIEWS])]
    try:
        import construct as C
        lk = C.tibia_look(131)
        refs.append(("Tibia 131 (the look it wears today)", [Image.fromarray(lk.frames[v][0]).crop((0, 0, 64, 64)) for v in VIEWS]))
    except Exception as e:
        print("no Tibia reference:", e)
    for label, frames in refs:
        for k, fr in enumerate(frames):
            im.alpha_composite(big(fr, 2), (x + k * 128, 44))
        d.text((x, 176), label, fill=(30, 30, 30), font=f_s)
        x += 3 * 128 + 30
    d.line([(20, 196), (im.width - 20, 196)], fill=(110, 110, 110))
    for c, (letter, text, fn) in enumerate(IDEAS):
        x0 = 20 + c * CW
        d.text((x0, 204), letter, fill=(0, 0, 0), font=f_t)
        for k, v in enumerate(VIEWS):
            fr = frame(letter, fn, v)
            a = fr.getbbox()
            if a and (a[0] <= 0 or a[1] <= 0 or a[2] >= 64 or a[3] >= 64):
                print(f"  {letter} {v}: touches the canvas edge {a}")
            im.alpha_composite(big(fr, Z), (x0 + k * 64 * Z, 226))
            im.alpha_composite(fr, (x0 + 90 + k * 80, 430))
            d.text((x0 + k * 64 * Z, 228), {"S": "south", "E": "east", "W": "west"}[v], fill=(70, 70, 70), font=f_s)
        d.text((x0, 452), "game size:", fill=(60, 60, 60), font=f_s)
        words, line, y = text.split(), "", 510
        for w in words:
            if d.textlength(line + " " + w, font=f_b) > CW - 30:
                d.text((x0, y), line, fill=(0, 0, 0), font=f_b)
                line, y = w, y + 19
            else:
                line = (line + " " + w).strip()
        d.text((x0, y), line, fill=(0, 0, 0), font=f_b)
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(OUT / "hornguard_round2.png")
    print("wrote", OUT / "hornguard_round2.png")


if __name__ == "__main__":
    sheet()
