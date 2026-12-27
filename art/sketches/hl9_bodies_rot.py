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


def stages(name):
    src, head, trunk, patches, rays, legs = BODIES[name]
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
                if d <= 1:
                    a[y, x, :3] = BONE[3 if y < cy else 2] if (x + (y - cy) // 2) % 3 == 0 else RAW[0 if (x + y) % 2 else 1]
                elif d <= 1.7 and (x + y * 3) % 4:
                    a[y, x, :3] = RAW[2]
    two = a
    # ---- the last stage: bones in the body's own outline
    pd = np.pad(op, 1)
    inner = op & pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:]
    yy, xx = np.indices((64, 64))
    keep = inbox(head) & op                                                # the skull
    tm = inbox(trunk) & op
    for x in range(trunk[0], trunk[2] + 1):
        col = np.nonzero(tm[:, x])[0]
        if not len(col):
            continue
        keep[col.min():col.min() + 3, x] = True                           # the spine, along the back
        if (x - trunk[0]) % 4 in (1, 2):
            keep[col.min():max(col.min() + 3, col.max() - 2), x] = True   # a rib, two pixels wide: lit and shaded
        if (x - trunk[0]) % 4 == 0:
            keep[col.max() - 3:col.max() - 1, x] = True                   # its end curling in
    rest = op & ~inbox(head) & ~tm
    if rays:
        rm = inbox(rays) & op
        rest &= ~rm
        keep |= rm & ((xx + (44 - yy) // 3) % 4 == 0)                      # the sail's rays
    limb = rest & ~line                                                    # leg and tail bones: the limb's inside
    limb &= (xx + yy) % 7 != 0                                             # joints
    keep |= limb
    keep &= op
    legm = np.zeros((64, 64), bool)                                        # the leg bones, laid along the legs as they fell
    for pts in legs:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0)) * 2
            for k in range(n + 1):
                x, y = int(round(x0 + (x1 - x0) * k / n)), int(round(y0 + (y1 - y0) * k / n))
                if k not in (0, n):                                        # a gap at each joint
                    legm[y:y + 2, x] = True
        x, y = pts[-1]
        legm[y:y + 2, x:x + 2] = True
    keep[trunk[3] - 4:, trunk[0]:trunk[2] + 1] &= False                    # the ribs end above the legs
    keep |= legm
    b = np.zeros_like(f)
    b[keep] = (*BONE[2], 255)
    b[keep & op] = f[keep & op]
    b[..., 3][keep] = 255
    bone(b, keep & ~legm, np.where(line, l + 60, l))
    b[..., :3][legm] = BONE[3]
    b[..., :3][keep & tm & ((xx - trunk[0]) % 4 == 1)] = BONE[3]
    b[..., :3][keep & tm & ((xx - trunk[0]) % 4 == 2)] = BONE[1]
    kp = np.pad(keep, 1)
    shade = keep & ~(kp[2:, 1:-1] & kp[1:-1, 2:])                          # every bone's lower and right edge dark
    b[..., :3][shade] = DARK
    top = keep & ~kp[:-2, 1:-1] & ~shade & ~tm
    b[..., :3][top] = BONE[3]
    for y, x in zip(*np.nonzero(inbox(head) & line & inner)):               # the eye and mouth stay dark hollows
        b[y, x, :3] = DARK
    b[..., 3][inbox(head) & line & inner] = 255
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
