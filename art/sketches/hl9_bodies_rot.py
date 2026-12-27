#!/usr/bin/env python3
"""HL9: the rotting stages of the Mesa Wyrmling's and Sunscale's bodies (both fresh bodies approved by Jay,
2026-12-27). Tibia's own stages were laid out first (draptor 12329 to 12332, dragonling 16144 to 16146, dragon 5973
to 4027). What they do: the body never moves; in the middle stage the head is down to the skull, the hide has gone
dull and opened in patches with the ribs showing, the blood has dried dark; in the last stage only bones lie there,
in the body's own outline: skull, a spine, ribs hanging from it, the leg and tail bones. Ours are made the same way
FROM the approved fresh picture, which is not touched (stage 1 is read, never written).

  python art/sketches/hl9_bodies_rot.py   # -> .local/review/hl9/<name>_rot/{stage2.png, stage3.png}, .local/review/hl9/rot_row.png
(the row holds Tibia's sprites and stays local)"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
REV = ROOT / ".local" / "review" / "hl9"
BONE = [(74, 64, 52), (122, 112, 94), (170, 160, 138), (208, 200, 178)]
DARK = (44, 38, 30)
RAW = [(46, 14, 12), (70, 24, 18), (104, 40, 30)]
# name: fresh picture, the head's box, the trunk's box (x0, y0, x1, y1), the middle stage's open patches (cx, cy, rx, ry),
# a box of thin rays (the sail) or None, the near legs' bones as lines
BODIES = {
    "wyrmling": (REV / "wyrmling_slump" / "stage1.png", (3, 49, 13, 63), (22, 44, 42, 60), [(27, 53, 4, 3), (36, 51, 3, 3)], None,
                 [[(24, 57), (19, 60), (16, 61)], [(34, 57), (40, 60), (45, 61)]]),
    "sunscale": (REV / "sunscale_belly" / "stage1.png", (2, 37, 17, 63), (19, 45, 55, 59), [(27, 51, 5, 4), (40, 50, 5, 3), (50, 52, 3, 3)], (26, 33, 48, 44),
                 [[(27, 55), (30, 59), (39, 61)], [(46, 55), (50, 59), (60, 61)]]),
}
TIBIA = ((12329, 12331, 12332), (16144, 16145, 16146), (5973, 4026, 4027))


def lum(a):
    f = a.astype(float)
    return (f[..., 0] * 3 + f[..., 1] * 4 + f[..., 2]) / 8


def inbox(box):
    m = np.zeros((64, 64), bool)
    m[box[1]:box[3] + 1, box[0]:box[2] + 1] = True
    return m


def bone(a, mask, l):
    """the masked pixels in bone tones by their own light, darkest kept as hollows"""
    if not mask.any():
        return
    lo, hi = np.percentile(l[mask], 10), np.percentile(l[mask], 95)
    for y, x in zip(*np.nonzero(mask)):
        t = (l[y, x] - lo) / max(1, hi - lo)
        a[y, x, :3] = BONE[0] if t < 0.12 else BONE[1] if t < 0.45 else BONE[2] if t < 0.8 else BONE[3]


SKEL = {
    # spine: points along the back, neck end first; ribs: (x along the spine, length); tailfrom: index of the first
    # tail point; blades: shoulder and pelvis; legs: bones joint to joint; rays: (x, height) of the sail's spines
    "wyrmling": dict(spine=[(14, 55), (18, 52), (22, 49), (27, 47), (33, 46), (38, 47), (42, 50), (47, 53), (52, 55), (57, 56)], tail=6,
                     ribs=[(24, 6), (26, 10), (30, 9), (33, 12), (37, 8), (39, 5)], blades=[(22, 52, 2.4), (40, 52, 2.6)],
                     legs=[[(22, 54), (19, 59), (15, 61)], [(40, 54), (37, 59), (45, 61)]], rays=[]),
    "sunscale": dict(spine=[(18, 50), (22, 47), (27, 45), (33, 45), (39, 45), (45, 45), (50, 47), (54, 50), (58, 51), (60, 48), (59, 45)], tail=7,
                     ribs=[(24, 7), (27, 12), (32, 11), (35, 14), (40, 10), (45, 11), (48, 6)], blades=[(22, 51, 2.8), (51, 51, 3.0)],
                     legs=[[(22, 54), (27, 59), (38, 61)], [(51, 54), (54, 59), (61, 61)]],
                     rays=[(28, 6), (31, 9), (34, 11), (37, 11), (40, 10), (43, 8), (46, 5)]),
}
GAP = (38, 30, 26)


def skeleton(f, op, l, line, head, sk):
    R = np.zeros((64, 64), np.uint8)                  # 0 nothing, 1 bone, 2 the dark between the ribs

    def disc(x, y, r, v=1):
        for yy in range(int(y - r) - 1, int(y + r) + 2):
            for xx in range(int(x - r) - 1, int(x + r) + 2):
                if 0 <= xx < 64 and 0 <= yy < 64 and (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2 <= r * r:
                    R[yy, xx] = v

    def bar(p, q, r, v=1):
        n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) * 2) + 1
        for i in range(n + 1):
            disc(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, r, v)

    spine = sk["spine"]

    def back(x):                                      # the spine's height at a column
        for (x0, y0), (x1, y1) in zip(spine, spine[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)
        return spine[-1][1]

    # the dark inside the rib cage: the body's bulk kept, as Tibia's bones keep it
    for (x, ln), (x2, ln2) in zip(sk["ribs"], sk["ribs"][1:]):
        for xx in range(x, x2 + 1):
            u = (xx - x) / max(1, x2 - x)
            for yy in range(int(back(xx)) + 1, int(back(xx) + (ln + (ln2 - ln) * u)) - 1):
                R[yy, xx + int((yy - back(xx)) // 4)] = 2
    # the ribs: curved, of uneven length, each bowing toward the tail and curling in at its end
    for n, (x, ln) in enumerate(sk["ribs"]):
        y0 = back(x)
        pts = [(x, y0 + 1), (x + 1.5, y0 + ln * 0.45), (x + 2.2, y0 + ln * 0.8), (x + 0.8, y0 + ln)]
        for p, q in zip(pts, pts[1:]):
            bar(p, q, (0.8, 1.25, 1.0)[n % 3])
    # the sail's spines, each rising from its own vertebra and leaning back
    for x, h in sk["rays"]:
        bar((x, back(x) - 1), (x + h * 0.35, back(x) - h), 0.7)
    # the spine: one vertebra after another, a dark joint between; smaller down the tail
    pts = []
    for (x0, y0), (x1, y1) in zip(spine, spine[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    tail_at = pts.index(min(pts, key=lambda q: (q[0] - spine[sk["tail"]][0]) ** 2 + (q[1] - spine[sk["tail"]][1]) ** 2))
    for i, (x, y) in enumerate(pts):
        if i % 3 == 2:
            continue                                  # the joint
        r = 1.5 if i < tail_at else max(0.7, 1.4 - (i - tail_at) * 0.05)
        disc(x, y, r)
    # shoulder blade and pelvis, each with its hollow; thick leg bones with a knuckle at every joint
    for x, y, r in sk["blades"]:
        disc(x, y, r)
    for leg in sk["legs"]:
        for p, q in zip(leg, leg[1:]):
            bar(p, q, 1.3)
        for x, y in leg:
            disc(x, y, 2.0)
        x, y = leg[-1]
        for dx, dy in ((2, 0), (3, 1), (2, 2)):       # toe bones
            if y + dy < 64 and x + dx < 64:
                R[int(y + dy), int(x + dx)] = 1
    b = np.zeros_like(f)
    bone_m = R == 1
    yy, xx = np.indices((64, 64))
    pd = np.pad(bone_m, 1)
    b[R == 2] = (*GAP, 255)
    b[bone_m] = (*BONE[2], 255)
    b[bone_m & ~pd[:-2, 1:-1] | bone_m & ~pd[1:-1, :-2]] = (*BONE[3], 255)          # lit from the upper left
    b[bone_m & (~pd[2:, 1:-1] | ~pd[1:-1, 2:])] = (*BONE[1], 255)                   # shaded below and to the right
    for x, y, r in sk["blades"]:
        b[int(y), int(x)] = (*GAP, 255)
    # the skull: the head's own shape in bone, its eye hole and the line of the jaw kept dark, teeth along the jaw
    hm = np.zeros((64, 64), bool)
    hm[head[1]:head[3] + 1, head[0]:head[2] + 1] = True
    hm &= op
    red = hm & (f[..., 0].astype(int) > 100) & (f[..., 1].astype(int) < 70)
    mouth = red.copy()
    sk_l = np.where(line, 0, l)
    b[hm] = f[hm]
    cells = sorted(zip(*np.nonzero(hm & ~line)), key=lambda q: sk_l[q[0], q[1]] - (q[0] + q[1]) * 0.8)   # by its own light, and lit from the upper left
    for n, (y, x) in enumerate(cells):
        u = n / max(1, len(cells) - 1)
        b[y, x, :3] = BONE[1] if u < 0.18 else BONE[2] if u < 0.6 else BONE[3]
    pdo = np.pad(op, 1)
    inside = pdo[:-2, 1:-1] & pdo[2:, 1:-1] & pdo[1:-1, :-2] & pdo[1:-1, 2:]
    b[..., :3][hm & line] = DARK
    b[..., :3][hm & line & inside] = BONE[1]                        # seams between the plates of the skull, not black bars
    b[..., :3][mouth] = DARK                                         # the open jaw
    ey, ex = np.nonzero(hm & line & (yy < head[1] + (head[3] - head[1]) * 0.6) & (xx > head[0] + 2) & (xx < head[2] - 2))
    inner = [(y, x) for y, x in zip(ey, ex) if op[y - 1, x] and op[y + 1, x] and op[y, x - 1] and op[y, x + 1]]
    if inner:                                         # the eye: a clear dark hole
        y, x = inner[len(inner) // 2]
        b[y - 1:y + 2, x - 1:x + 2, :3] = DARK
        b[y - 1, x - 1, :3] = b[y + 1, x + 1, :3] = BONE[1]
    # a dark line round every bone, last
    opb = b[..., 3] > 0
    pd = np.pad(opb, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    b[near & ~opb] = (*DARK, 255)
    return b


def stages(name):
    src, head, trunk, patches, rays, legs = BODIES[name]   # rays and legs: superseded by SKEL
    f = np.array(Image.open(src).convert("RGBA"))
    op = f[..., 3] > 0
    l = lum(f)
    line = op & (l < 45)
    red = op & (f[..., 0].astype(int) > 100) & (f[..., 1].astype(int) < 70) & (f[..., 0].astype(int) > 2 * f[..., 2].astype(int))
    # ---- the middle stage
    a = f.copy()
    body = op & ~line
    g = l[..., None] * np.array([1.0, 0.92, 0.78])
    a[..., :3][body] = (f[..., :3][body] * 0.55 + g[body] * 0.45 * 0.9).clip(0, 255).astype(np.uint8)   # the hide gone dull
    a[..., :3][red] = RAW[0]                                                                          # the blood dried
    a[..., :3][red & (np.indices((64, 64)).sum(0) % 2 == 0)] = RAW[1]
    hm = inbox(head) & body & ~red
    bone(a, hm, l)                                                                                    # the head down to the skull
    for cx, cy, rx, ry in patches:                                                                    # the hide open over the ribs
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                if not (0 <= x < 64 and 0 <= y < 64) or not body[y, x]:
                    continue
                d = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
                ang = np.arctan2(y - cy, x - cx)
                d /= (1 + 0.42 * np.sin(ang * 3 + cx) + 0.2 * np.sin(ang * 5 + cy)) ** 2     # a torn, uneven edge, no two alike
                if d <= 1:
                    a[y, x, :3] = BONE[3 if y < cy else 2] if (x + (y - cy) // 2) % 3 == 0 else RAW[0 if (x + y) % 2 else 1]
                elif d <= 1.7 and (x + y * 3) % 4:
                    a[y, x, :3] = RAW[2]
    two = a
    # ---- the last stage: bones, drawn (the lead, 2026-12-27: not a comb; Tibia's bones keep the body's bulk)
    b = skeleton(f, op, l, line, head, SKEL[name])
    return f, two, b


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    import maprender as M
    R = M.Renderer()
    rows = []
    for name in BODIES:
        f, two, three = stages(name)
        out = REV / f"{name}_rot"
        out.mkdir(parents=True, exist_ok=True)
        Image.fromarray(two).save(out / "stage2.png")
        Image.fromarray(three).save(out / "stage3.png")
        rows.append((f"NEW: {name}", [Image.fromarray(v) for v in (f, two, three)]))
    for ids in TIBIA:
        cells = []
        for iid in ids:
            s = R.sprite(iid, 0, 0, 0).convert("RGBA")
            c = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            c.alpha_composite(s, (64 - s.width, 64 - s.height))
            cells.append(c)
        rows.append((f"Tibia's items {ids[0]}, {ids[1]}, {ids[2]}", cells))
    Z = 4
    W = 64 * Z + 8
    im = Image.new("RGBA", (150 + 3 * 72 + 3 * W + 20, 30 + len(rows) * (64 * Z + 8)), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "Fresh, half rotted, bones. Game size first, then enlarged. Ours on top, Tibia's below.", fill=(255, 255, 255))
    for r, (label, cells) in enumerate(rows):
        y = 26 + r * (64 * Z + 8)
        d.text((8, y + 4), label, fill=(255, 255, 255))
        for i, c in enumerate(cells):
            im.alpha_composite(c, (150 + i * 72, y + 30))
            im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.NEAREST), (150 + 3 * 72 + i * W, y))
    im.convert("RGB").save(REV / "rot_row.png")
    print(REV / "rot_row.png")


if __name__ == "__main__":
    main()
