#!/usr/bin/env python3
"""HL9: Sunscale's body, third time, built the way Tibia builds a big dead beast (Jay, 2026-12-26: "lmfaoo. not
quite. again look at a tibian dead body, a hydra, hell hound, or dragon. make the corpse look similar. it will need
multi frames for it rotting away as well.").

Tibia's dead dragon, hydra and hellhound were laid side by side in every stage first (local picture only). How they
are built:
  * seen from straight above, sprawled flat on the ground: nothing stands up, no legs in the air;
  * one long line carries the whole animal: tail, spine, neck, head; the limbs are splayed out from it and the
    wings lie open as fans of long finger bones with skin between them;
  * fresh: the living colours, with dark red blood running along the body from the wound;
  * rotting: the same shape gone brown and grey, the skin of the wings in tatters, ribs showing through the side;
  * bones: only the skeleton left, pale, in the same place: skull, spine, ribs, limb and wing bones.
Ours is our own Sunscale laid out the same way by hand (its own pose and colours; nothing taken from Tibia's
pictures): tail at the upper right, head on the ground at the lower left, one wing open above, one below. THREE
stages from one skeleton, so the bones lie exactly where the body lay.

  python art/sketches/hl9_sunscale_stages.py      # -> .local/review/hl9/sunscale_stages/{stage1..3.png, sheet.png}
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".local" / "review" / "hl9" / "sunscale_stages"
Y, X = np.mgrid[0:64, 0:64]
XC, YC = X + 0.5, Y + 0.5
GOLD = [(74, 40, 8), (118, 74, 16), (156, 110, 26), (190, 146, 40), (212, 176, 66), (232, 206, 116)]
CREAM = [(120, 96, 52), (168, 148, 100), (204, 188, 140), (228, 216, 172)]
WING = [(76, 34, 6), (124, 62, 12), (164, 92, 20), (192, 120, 34), (214, 148, 60)]
ROT = [(34, 28, 22), (62, 50, 38), (90, 74, 56), (118, 100, 78), (146, 128, 100)]
ROTW = [(40, 30, 22), (70, 52, 36), (96, 76, 54)]
BONE = [(96, 86, 70), (150, 140, 118), (196, 188, 164), (228, 222, 202)]
BLOOD = [(70, 6, 6), (120, 12, 10), (164, 26, 18)]
LINE = (24, 14, 8)

# the one long line of the animal: (point, half width), tail tip to snout
SPINE = [((61, 15), 0.8), ((58, 9), 1.2), ((52, 7), 1.7), ((46, 11), 2.6), ((42, 19), 4.0), ((38, 27), 5.4),
         ((32, 34), 5.6), ((25, 38), 4.4), ((19, 41), 3.0), ((14, 46), 2.4), ((10, 51), 2.9), ((6, 55), 2.2), ((3, 58), 1.1)]
HEAD = 10                                  # SPINE[HEAD:] is the head
LEGS = [[((42, 21), 2.4), ((50, 22), 1.8), ((55, 28), 1.3), ((60, 28), 0.8)],        # hind, outer
        [((39, 28), 2.4), ((46, 33), 1.8), ((52, 34), 1.3), ((56, 38), 0.8)],        # hind, near
        [((28, 33), 2.2), ((22, 30), 1.6), ((17, 32), 1.2), ((13, 30), 0.8)],        # fore, outer
        [((29, 39), 2.2), ((30, 46), 1.6), ((26, 51), 1.2), ((24, 55), 0.8)]]        # fore, near
WINGS = [((33, 30), [(27, 21)], [(6, 24), (8, 13), (16, 5), (27, 3), (37, 7)]),      # root, arm to the wrist, finger tips
         ((35, 37), [(41, 46)], [(31, 60), (40, 62), (50, 60), (58, 54), (61, 45)])]


def caps(pts):
    d = np.full((64, 64), 9.0)
    for ((x0, y0), r0), ((x1, y1), r1) in zip(pts, pts[1:]):
        L = max(1e-6, (x1 - x0) ** 2 + (y1 - y0) ** 2)
        t = np.clip(((XC - x0) * (x1 - x0) + (YC - y0) * (y1 - y0)) / L, 0, 1)
        d = np.minimum(d, np.hypot(XC - (x0 + (x1 - x0) * t), YC - (y0 + (y1 - y0) * t)) / (r0 + (r1 - r0) * t))
    return d


def poly(pts):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    return np.array(m) > 0


def line(a, p, q, col, w=0.55):
    d = caps([(p, w), (q, w)])
    a[d <= 1.0] = (*col, 255)


def shade(a, d, ramp, lo=0, hi=None, grain=0.0):
    """a rounded limb: light on its upper left side, dark toward the lower right, in the ramp's steps"""
    hi = len(ramp) - 1 if hi is None else hi
    m = d <= 1.0
    gy, gx = np.gradient(d)
    lit = 0.55 + 0.9 * (gx + gy) * 2.2 * (d > 0.25) + grain * np.sin(X * 1.7 + Y * 0.9)
    idx = np.clip(np.rint(lo + np.clip(lit, 0, 1) * (hi - lo)), 0, len(ramp) - 1).astype(int)
    a[m, :3] = np.array(ramp, np.uint8)[idx[m]]
    a[m, 3] = 255
    ring = (d > 1.0) & (d <= 1.0 + 0.9 / 3.0) & (a[..., 3] > 0)
    a[ring, :3] = LINE


def wing(a, w, stage):
    root, arm, tips = w
    elbow = arm[-1]
    if stage < 3:
        ramp = WING if stage == 1 else ROTW
        for i, (t0, t1) in enumerate(zip(tips, tips[1:])):                       # the skin between the fingers
            m = poly([elbow, t0, t1])
            if stage == 2:                                                        # in tatters: holes, a ragged edge
                m &= ((X * 5 + Y * 3 + i * 7) % 11 > 3) & (np.hypot(XC - elbow[0], YC - elbow[1]) < 15 + (X * 3 + Y) % 5)
            tone = 1 + (i % 2) + (1 if stage == 1 else 0)
            a[m, :3] = ramp[min(tone, len(ramp) - 1)]
            a[m, 3] = 255
    bone = BONE if stage == 3 else (GOLD if stage == 1 else ROT)
    pts = [root] + arm
    for p, q in zip(pts, pts[1:]):
        line(a, p, q, bone[2], 1.0 if stage < 3 else 0.7)
    for t in tips:
        line(a, elbow, t, bone[3 if stage != 2 else 2], 0.55)
        if stage == 3:
            mx, my = (elbow[0] + t[0]) / 2, (elbow[1] + t[1]) / 2
            a[int(my), int(mx)] = (*BONE[0], 255)                                 # a joint


def corpse(stage):
    a = np.zeros((64, 64, 4), np.uint8)
    body = GOLD if stage == 1 else ROT
    if stage < 3:                                                                 # the pool under it
        pool = (caps([((36, 33), 8.5), ((22, 42), 6.5), ((8, 55), 4.5)]) <= 1.0) & ((X + Y) % 7 != 0)
        a[pool] = (*(BLOOD[0] if stage == 1 else (40, 22, 16)), 255)
    for w in WINGS:
        wing(a, w, stage)
    if stage < 3:
        for lg in LEGS:
            shade(a, caps(lg), body, 1, 4)
            (cx, cy), _ = lg[-1]
            for dx, dy in ((2, -1), (2, 1), (1, 2)):                              # claws
                a[min(63, int(cy + dy)), min(63, int(cx + dx))] = (*BONE[3 if stage == 1 else 1], 255)
        shade(a, caps(SPINE[:HEAD + 1]), body, 1, 5, grain=0.08)
        if stage == 1:
            belly = caps([((42, 24), 1.4), ((38, 30), 2.2), ((32, 36), 2.2), ((24, 40), 1.2)]) <= 1.0
            a[belly, :3] = np.array(CREAM, np.uint8)[np.clip(1 + ((X + Y) % 3), 0, 3)][belly]   # the pale belly, turned up
            for (p, q) in (((37, 28), (31, 35)), ((31, 35), (22, 41)), ((38, 31), (36, 38)), ((24, 40), (15, 47))):
                line(a, p, q, BLOOD[1], 0.5)                                      # blood from the wound, along the body
            a[(caps([((36, 30), 1.6), ((34, 32), 1.4)]) <= 1.0)] = (*BLOOD[2], 255)
        else:
            for k in range(6):                                                    # ribs through the side
                bx, by = 42 - k * 2.6, 20 + k * 3.2
                line(a, (bx - 2.5, by - 1.0), (bx + 2.4, by + 2.4), BONE[2], 0.5)
            hole = (caps(SPINE[4:8]) <= 0.55) & ((X + 2 * Y) % 5 < 2)
            a[hole, :3] = ROT[0]
        head = caps(SPINE[HEAD:] )
        shade(a, head, body, 2, 5)
        line(a, (10, 56), (5, 61), body[2], 0.9)                                  # the lower jaw, fallen open
        line(a, (9, 55), (4, 59), LINE, 0.4)
        for (p, q) in (((13, 49), (17, 45)), ((15, 52), (20, 50))):               # horns swept back
            line(a, p, q, BONE[3 if stage == 1 else 1], 0.55)
        a[53, 8] = a[52, 9] = (*LINE, 255)                                        # a shut eye
        for k in range(5):                                                        # the back's ridge of plates
            x, y = 43 - k * 4.2, 17 + k * 4.6
            a[int(y) - 1, int(x) - 3] = (*(GOLD[5] if stage == 1 else ROT[4]), 255)
    else:
        for (p0, _), (p1, _) in zip(SPINE[:HEAD + 1], SPINE[1:HEAD + 1]):          # the spine, bone by bone
            n = int(np.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 2.0) + 1
            for i in range(n):
                x, y = p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n
                a[int(y):int(y) + 2, int(x):int(x) + 2] = (*BONE[2 + (i % 2)], 255)
        for k in range(7):                                                        # ribs, both sides
            bx, by = 43 - k * 2.7, 17 + k * 3.3
            line(a, (bx, by), (bx + 3.6, by + 3.4), BONE[2], 0.5)
            line(a, (bx, by), (bx - 3.4, by - 3.2), BONE[2], 0.5)
        for lg in LEGS:
            for (p, _), (q, _) in zip(lg, lg[1:]):
                line(a, p, q, BONE[2], 0.6)
                a[int(q[1]), int(q[0])] = (*BONE[3], 255)
        shade(a, caps([((10, 51), 2.5), ((6, 55), 1.9), ((3, 58), 0.9)]), BONE, 1, 3)   # the skull
        a[51:53, 9:11] = (*LINE, 255)                                              # its eye socket
        line(a, (10, 57), (5, 61), BONE[2], 0.5)                                   # the jaw bone
        for (p, q) in (((13, 49), (17, 45)), ((15, 52), (20, 50))):
            line(a, p, q, BONE[3], 0.55)
    op = a[..., 3] > 0
    pd = np.pad(op, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*LINE, 255)
    a[0], a[63], a[:, 0], a[:, 63] = 0, 0, 0, 0
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fr = [corpse(s) for s in (1, 2, 3)]
    for i, f in enumerate(fr):
        Image.fromarray(f).save(OUT / f"stage{i + 1}.png")
    im = Image.new("RGBA", (3 * 270 + 30, 420), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "Sunscale's body in three stages: fresh, rotting, bones. Game size first, then enlarged.", fill="white")
    for i, (f, n) in enumerate(zip(fr, ("fresh", "rotting", "bones"))):
        c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
        c.alpha_composite(Image.fromarray(f))
        im.alpha_composite(c, (16 + i * 80, 34))
        im.alpha_composite(c.resize((256, 256), Image.NEAREST), (16 + i * 270, 120))
        d.text((16 + i * 270, 384), n, fill="white")
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
