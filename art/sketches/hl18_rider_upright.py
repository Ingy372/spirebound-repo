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


BOOT = [(30, 32, 42), (56, 60, 74), (92, 98, 114)]
GOLD = [(120, 84, 14), (200, 150, 40), (240, 204, 90)]
HIDE = [(48, 28, 16), (92, 58, 30), (140, 92, 50)]
REIN = [(84, 14, 14), (176, 44, 40)]


def rider():
    """Second drawing (lead, 2026-12-26): Tibia's rider leans as ours does; what makes him a rider is two arms
    reaching forward to reins, a saddle and girth, a leg with a knee and a boot in a stirrup, and a head that sits
    over the horse's hindquarters. So: the approved standing head and both pauldrons are kept pixel for pixel and
    set over the pony's hindquarters; the cloak is gone from the front; the torso, two arms with gauntlets closed
    on the reins, the reins to the bridle, a saddle edge, thigh, knee, shin, boot and stirrup are drawn new.
    Coordinates are the mount stage's own (the rider's frame is laid straight onto it)."""
    st = np.array(Image.open(ROOT / "art" / "output" / "vanguard" / "frames" / "E_0.png").convert("RGBA"))
    a = np.zeros_like(st)
    keep = (st[..., 3] > 0) & (X <= 40) & (Y <= 52) & ~((X >= 39) & (Y >= 44))       # head, hair, two pauldrons
    ys, xs = np.nonzero(keep)
    head = np.zeros_like(st)
    head[ys - 6, xs - 20] = st[ys, xs]                                               # over the hindquarters

    def put(pts, ramp, top=2, mid=1, low=0):
        m = poly([(x, y + 8) for x, y in pts])
        a[m, :3] = ramp[mid]
        a[m, 3] = 255
        up = np.zeros_like(m)
        up[1:] = m[:-1]
        a[m & ~up, :3] = ramp[top]
        dn = np.zeros_like(m)
        dn[:-1] = m[1:]
        a[m & ~dn, :3] = ramp[low]
        pd = np.pad(m, 1)
        ring = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & ~m & (a[..., 3] > 0)
        a[ring, :3] = LINE                                                           # a dark line where parts meet

    def strap(p, q, col):
        n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])))
        for k in range(n + 1):
            x, y = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n + 8
            a[int(round(y)), int(round(x))] = (*col, 255)

    put([(18, 30), (32, 31), (33, 34), (20, 35)], HIDE)                              # the saddle's edge under him
    strap((27, 34), (27, 39), HIDE[0])                                               # the girth
    strap((28, 34), (28, 39), HIDE[1])
    put([(24, 18), (30, 19), (34, 21), (34, 24), (29, 23), (24, 22)], NAVY)          # the far arm reaching forward
    put([(33, 20.5), (37, 21), (37, 25), (33, 24.5)], STEEL, 3, 2, 1)                # its gauntlet, closed
    put([(19, 18), (26, 19), (31, 27), (30, 31), (22, 33), (20, 28)], NAVY)          # the torso
    for k in range(7):                                                               # the tabard's gold edge
        a[int(19 + k * 1.3) + 8, 21 + k, :3] = GOLD[1 + (k % 2)]
    put([(22, 30), (31, 31.5), (33, 34), (32, 36.5), (23, 35.5)], NAVY)              # the thigh, forward over the saddle
    put([(28, 35), (32.5, 35), (32, 40), (28, 40)], STEEL, 2, 1, 0)                  # the greave from the knee down
    a[35 + 8, 30:32, :3] = STEEL[3]                                                  # the knee cap's glint
    strap((30, 36), (30, 43), HIDE[0])                                               # the stirrup leather
    put([(28, 39.5), (32, 39.5), (35, 41.5), (35, 43.5), (28, 43.5)], BOOT, 2, 1, 0)   # the boot, toe forward
    for x in range(30, 37):                                                          # the stirrup iron under the toe
        a[44 + 8, x] = (*STEEL[3], 255)
    a[43 + 8, 36] = (*STEEL[3], 255)
    put([(21, 27), (27, 26.5), (31, 27.5), (31, 30.5), (26, 30.5), (21, 31)], NAVY)  # the near arm, below the chest
    put([(30, 26.5), (34.5, 27), (34.5, 31), (30, 31)], STEEL, 3, 2, 1)              # its gauntlet, closed
    hm = head[..., 3] > 0
    a[hm] = head[hm]                                                                 # the head and pauldrons over all
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    return a


HAND = (36, 34)        # THE HAND POINT, in the rider's own frame: between his two closed gauntlets (art/OUTFIT_RULES.md)
PONY_BRIDLE = (51, 27)


def with_reins(rider_frame, bridle, hand=HAND):
    """Reins belong to the MOUNT's tack: two straps from its bridle to the one fixed hand point, drawn over the
    mount and under the rider, whose hands close on that point. Here they are laid under the rider's pixels so a
    sample shows both; in the game they are part of the mount's riding frames."""
    a = np.zeros_like(rider_frame)
    for dy, col in ((0, REIN[1]), (1, REIN[0])):
        n = int(max(abs(bridle[0] - hand[0]), abs(bridle[1] - hand[1])))
        for k in range(n + 1):
            x = hand[0] + (bridle[0] - hand[0]) * k / n
            y = hand[1] + (bridle[1] - hand[1]) * k / n + dy
            if 0 <= int(round(x)) < 64 and 0 <= int(round(y)) < 64:
                a[int(round(y)), int(round(x))] = (*col, 255)
    m = rider_frame[..., 3] > 0
    a[m] = rider_frame[m]
    return a


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        tm, tr = C.tibia_look(392), S.load_rider("tibia:131")
        om, old = C.load_look("ours:fell_pony_c"), S.load_rider("ours:vanguard")
    OUT.mkdir(parents=True, exist_ok=True)
    f = rider()
    Image.fromarray(f).save(OUT / "E_0.png")                     # the rider alone: no reins in his frame
    f = with_reins(f, PONY_BRIDLE)
    new = S.Rider("the Vanguard, riding pose drawn again", {v: [f] for v in "NESW"}, old.shift)
    for label, m, r in (("Tibia", tm, tr), ("ours, old", om, old), ("ours, new", om, new)):
        print(label, S.seat_numbers(m, r, "E", m.shift))
    g = np.zeros((32, 32, 4), np.uint8)
    g[...] = (128, 128, 128, 255)
    cells = [("Tibia's rider on Tibia's horse", S.compose(tm, tr, "E", 0, g, tm.shift)),
             ("ours: the riding pose drawn again", S.compose(om, new, "E", 0, g, om.shift))]
    im = Image.new("RGBA", (2 * 420 + 20, 410), (50, 50, 54, 255))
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
