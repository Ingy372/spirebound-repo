#!/usr/bin/env python3
"""HL18: the Vanguard's riding pose drawn again, facing east, ONE picture (Jay, 2026-12-26, third time: "this damn
horse is killing me. no that is still wrong ... it does not look like the tibia person riding the tibia horse"; on
the calf: "if i guessed its the angle it was drawn at?").

It was the drawing, not the seat. Tibia makes a rider from the STANDING figure: the same head, shoulders and arms,
leaning as every figure in the game leans, head on top; only the legs change, drawn up short over the saddle with
the near leg hanging down the horse's side. Our old riding pose was a different drawing: folded forward, the cape
and shoulder arched above the head, longer than Tibia's rider. So this one is built the way Tibia builds it: our
approved standing Vanguard above the belt, pixel for pixel, and new short riding legs below it; then set on the
pony so that the stage's seat numbers (head above the back, feet below it, how far along the horse) match Tibia's
rider 131 on horse 392. Tibia's figures are read from the local client files; the sheet stays under .local/.

  python art/sketches/hl18_rider_upright.py      # -> .local/review/hl18/upright/sample.png
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
OUT = ROOT / ".local" / "review" / "hl18" / "upright"
LINE = (24, 18, 18)
AX = (0.66, 0.75)                 # the figure's lean: from the head down to the feet
HEAD = (33.0, 34.0)
BELT = 15.5                       # how far down the lean the belt is: above it the standing figure is kept
MOVE = (-16, -2)                  # where he sits in the riding frame (set by the seat numbers below)
NAVY = [(14, 24, 70), (24, 44, 116), (40, 68, 160)]
STEEL = [(70, 76, 90), (128, 136, 150), (190, 198, 208), (236, 240, 244)]
Y, X = np.mgrid[0:64, 0:64]


def poly(pts):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    return np.array(m) > 0


def rider():
    st = np.array(Image.open(ROOT / "art" / "output" / "vanguard" / "frames" / "E_0.png").convert("RGBA"))
    t = (X - HEAD[0]) * AX[0] + (Y - HEAD[1]) * AX[1]
    a = np.zeros_like(st)
    keep = (st[..., 3] > 0) & (t <= BELT)
    a[keep] = st[keep]
    hx, hy = HEAD[0] + AX[0] * BELT, HEAD[1] + AX[1] * BELT              # the middle of the belt
    legs = np.zeros_like(st)

    def put(pts, ramp, lit=(1, 2)):
        m = poly(pts)
        legs[m, :3] = ramp[lit[0]]
        legs[m, 3] = 255
        up = np.zeros_like(m)
        up[1:] = m[:-1]
        legs[m & ~up, :3] = ramp[lit[1]]                                 # a lit top edge
        dn = np.zeros_like(m)
        dn[:-1] = m[1:]
        legs[m & ~dn, :3] = ramp[0]                                      # a dark under edge

    # the far leg: only its knee shows behind
    put([(hx - 7, hy + 0), (hx - 3, hy + 0), (hx - 3, hy + 5), (hx - 7, hy + 5)], NAVY, (0, 1))
    # the near leg: the thigh lies forward over the saddle, a short shin hangs down the pony's side, a dark steel boot
    put([(hx - 4, hy - 2), (hx + 6, hy - 1), (hx + 8, hy + 4), (hx - 2, hy + 4)], NAVY)
    put([(hx + 3, hy + 3), (hx + 8, hy + 3), (hx + 8, hy + 7), (hx + 3, hy + 7)], STEEL, (1, 2))
    put([(hx + 3, hy + 6), (hx + 11, hy + 6), (hx + 11, hy + 9), (hx + 3, hy + 9)], STEEL, (0, 1))
    m = (legs[..., 3] > 0) & (a[..., 3] == 0)
    a[m] = legs[m]
    op = a[..., 3] > 0                                                   # the outline closed round the new parts
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    seam = (legs[..., 3] > 0) & keep_edge(keep)
    a[seam, :3] = LINE
    out = np.zeros_like(a)
    ys, xs = np.nonzero(a[..., 3])
    out[ys + MOVE[1], xs + MOVE[0]] = a[ys, xs]
    return out


def keep_edge(keep):
    pd = np.pad(keep, 1)
    return ~keep & (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:])


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        tm, tr = C.tibia_look(392), S.load_rider("tibia:131")
        om, old = C.load_look("ours:fell_pony_c"), S.load_rider("ours:vanguard")
    OUT.mkdir(parents=True, exist_ok=True)
    f = rider()
    Image.fromarray(f).save(OUT / "E_0.png")
    new = S.Rider("the Vanguard, riding pose drawn again", {v: [f] for v in "NESW"}, old.shift)
    for label, m, r in (("Tibia", tm, tr), ("ours, old", om, old), ("ours, new", om, new)):
        print(label, S.seat_numbers(m, r, "E", m.shift))
    g = np.zeros((32, 32, 4), np.uint8)
    g[...] = (128, 128, 128, 255)
    cells = [("Tibia's rider on Tibia's horse", S.compose(tm, tr, "E", 0, g, tm.shift)),
             ("ours: the new riding pose", S.compose(om, new, "E", 0, g, om.shift)),
             ("ours: the old one", S.compose(om, old, "E", 0, g, om.shift))]
    im = Image.new("RGBA", (3 * 420 + 20, 560), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Vanguard riding, facing east. Game size first, then enlarged.", fill="white")
    for i, (label, c) in enumerate(cells):
        c = c.crop((0, 8, 96, 72))
        im.alpha_composite(c, (20 + i * 420, 34))
        im.alpha_composite(c.resize((96 * 4, 64 * 4), Image.NEAREST), (20 + i * 420, 120))
        d.text((20 + i * 420, 384), label, fill="white")
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
