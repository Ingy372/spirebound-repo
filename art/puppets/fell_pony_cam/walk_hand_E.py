#!/usr/bin/env python3
"""The Fell Pony's east walk with every leg drawn fresh in every frame (the Fable session, 2026-12-08).

    python art/puppets/fell_pony_cam/walk_hand_E.py     writes walk_E/E_1.png .. E_8.png and walk_E/report.txt

This replaces walk_E.py's frames (that script turned the standing frame's small leg parts, which left ragged, lumpy
lifted legs and a 4 px shuffle; it is kept as the record of the timing and must not be run again). Nothing here
touches standing_E.png.

How a frame is made:
- The body is frozen_E.png (Jay's accepted body, neck, head, mane, forelock, tail) with the two ears from hand_E.py,
  moved down 1 px in the two dip frames; the tail's lower half sways 1 px. No body pixel is recoloured.
- Each leg is DRAWN from its joints for that frame (POSES below, written by hand): the upper leg as one tapering
  shape from the body to the knee or hock, the cannon at the standing frame's width, both inside one unbroken dark
  outline, shaded with the standing frame's tones (one light band down the leg, dark coat on the edges, the stocking
  below the joint after one dark row), then the feather-and-hoof drawn as a small hand-made piece: flat when the
  hoof is on or near the ground, hanging with the toe down when the leg is lifted.
- Far legs are a step darker, stand one pixel higher, and are painted first; then the body; then the near legs.
  A near leg shows in front of the tail and below the belly line, never over the torso; the rows where each near
  leg grows out of the body (the shoulder fill, the top of the thigh) are the standing frame's own pixels.
- PATCH holds the last corrections made by eye, pixel by pixel, per frame.

The gait: a four-beat walk, near hind, near fore, far hind, far fore a quarter cycle apart. Each hoof is down five
frames and travels back 2 px a frame (8 px of stride), then is in the air three frames: lifted behind with the
joint folding, carried forward at the top of its fold (fore: forearm forward, cannon hanging back, hoof tucked;
hind: hock folded up and back, hoof hanging under it), then reaching forward to land. The knee only ever bends forward and
the hock only back; the report checks it in every frame.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
N = 8
PAL = {
    "K": (34, 20, 10),
    "A": (204, 156, 88), "B": (171, 120, 58), "C": (144, 97, 44), "D": (88, 58, 25), "E": (44, 26, 10),
    "c": (122, 82, 36), "d": (88, 58, 25), "e": (58, 36, 14),
    "G": (118, 100, 80), "H": (78, 64, 52), "I": (46, 37, 30),
    "h": (62, 50, 40), "i": (38, 30, 24),
    "P": (200, 182, 146), "Q": (155, 140, 113), "q": (110, 98, 80),
    "N": (30, 25, 22), "n": (78, 68, 58), "m": (128, 114, 96),
}
FAR_MAP = {"P": "Q", "Q": "q", "q": "h", "m": "n", "n": "n", "N": "N", "K": "K"}
BOB = [0, 0, 1, 0, 0, 0, 1, 0]                 # body y per frame (two 1 px dips a loop)
TAIL = [0, 1, 1, 0, 0, -1, -1, 0]              # the tail's lower half, x

# the feather-and-hoof pieces; the fetlock sits on the top row at column 4
FLAT = ["KQPPPPQqK",
        "KPPPPQQqK",
        "KPPnmmnNK",
        ".KnnnnNNK",
        "..KKKKKK"]
TOE = ["KQPPPPQqK",                            # flat, the toe a pixel up: reaching for the ground
       "KPPPPQQqK",
       "KPPnmmnNK",
       ".KnnnNNK",
       "..KKKK"]
HANG = [".KQPPPQqK",                           # lifted: the hoof hangs under the fetlock, toe down and a little back
        "KPPPPQQqK",
        "KPPnmnNK",
        "KnnnnNK",
        ".KKKKK"]
TUCK = ["..KQPPQqK",                           # folded right up: the hoof trails back under the leg
        ".KPPPPQqK",
        "KPPPnmNK",
        "KnnnnNK",
        ".KKKKK"]
STAMPS = {"flat": FLAT, "toe": TOE, "hang": HANG, "tuck": TUCK}

# joints per step of a leg's own cycle (0-4 on the ground, 5-7 in the air): top, knee or hock, fetlock, hoof piece
FORE = [
    ((49.0, 47.5), (54.0, 53.0), (56.0, 58.0), "flat"),
    ((48.5, 47.5), (53.0, 53.3), (54.0, 58.0), "flat"),
    ((48.0, 47.5), (52.0, 53.5), (52.0, 58.0), "flat"),
    ((47.5, 47.5), (50.0, 53.5), (50.0, 58.0), "flat"),
    ((47.0, 47.5), (48.0, 53.5), (48.0, 58.0), "flat"),
    ((47.5, 47.5), (51.0, 53.0), (47.0, 56.0), "hang"),
    ((48.5, 47.5), (54.0, 51.0), (51.0, 53.0), "tuck"),
    ((49.5, 47.5), (55.0, 52.0), (58.0, 56.0), "toe"),
]
HIND = [
    ((25.5, 48.5), (26.5, 53.5), (28.5, 58.0), "flat"),
    ((25.0, 48.5), (25.0, 53.5), (26.5, 58.0), "flat"),
    ((24.5, 48.5), (23.5, 53.5), (24.5, 58.0), "flat"),
    ((24.5, 48.5), (22.0, 53.3), (22.5, 58.0), "flat"),
    ((24.0, 48.5), (20.5, 53.0), (20.5, 58.0), "flat"),
    ((24.0, 48.5), (21.5, 52.5), (19.5, 56.0), "hang"),
    ((24.5, 48.5), (22.5, 51.5), (23.5, 55.0), "hang"),
    ((25.5, 48.5), (27.5, 53.0), (30.5, 56.0), "toe"),
]
LEGS = {   # table, offset, phase, far?, widths (top, joint, cannon half-widths), rows a near leg may show from
    "far_hind": dict(tab=HIND, off=(8.5, -1.0), phase=0.50, far=True, r=(5.5, 3.1, 2.6), fore=False),
    "far_fore": dict(tab=FORE, off=(-9.0, -1.0), phase=0.75, far=True, r=(4.0, 3.1, 2.6), fore=True),
    "near_hind": dict(tab=HIND, off=(0.0, 0.0), phase=0.00, far=False, r=(5.5, 3.1, 2.1), fore=False, show=49,
                      keep=(46, 48)),
    "near_fore": dict(tab=FORE, off=(0.0, 0.0), phase=0.25, far=False, r=(4.0, 3.1, 2.6), fore=True, show=47,
                      keep=(42, 46)),
}
PAINT = ["far_hind", "far_fore", "BODY", "near_hind", "near_fore"]

# corrections by eye: frame -> list of (row, first column, letters); "." clears a pixel, "_" leaves it alone
PATCH: dict[int, list] = {}


def coat(v, far):
    if far:
        return "d" if v < -0.62 else "c" if v < 0.42 else "d"
    return ("D" if v < -0.78 else "C" if v < -0.45 else "B" if v < -0.2 else "A" if v < 0.1 else
            "B" if v < 0.36 else "C" if v < 0.72 else "D")


def sock(v, far):
    if far:
        return "h" if v < -0.6 else "H" if v < -0.05 else "h" if v < 0.55 else "i"
    return "H" if v < -0.62 else "G" if v < 0.18 else "H" if v < 0.6 else "I"


def seg(p, P0, P1, r0, r1, band=0.3):
    """Distance of pixel p from the segment over the leg's half-width there, where along it, which side."""
    dx, dy = P1[0] - P0[0], P1[1] - P0[1]
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0.0, min(1.0, ((p[0] - P0[0]) * dx + (p[1] - P0[1]) * dy) / L2))
    cx, cy = P0[0] + t * dx, P0[1] + t * dy
    r = r0 + (r1 - r0) * t
    dist = math.hypot(p[0] - cx, p[1] - cy)
    L = math.sqrt(L2)
    u = -(dx * (p[1] - cy) - dy * (p[0] - cx)) / (L * r)         # + = the front (east) side of a leg pointing down
    v = u + (band + (0.3 - band) * t) * dy / L                                         # the light band sits toward the back of an upright leg
    return dist / r, t * L, v


def draw_leg(L, k, bob):
    """One leg as a 64x64 letter grid ('' = empty) for step k of its cycle."""
    T, J, F, stamp = L["tab"][k]
    ox, oy = L["off"]
    T, J, F = (T[0] + ox, T[1] + oy + bob), (J[0] + ox, J[1] + oy), (F[0] + ox, F[1] + oy)
    rT, rJ, rC = L["r"]
    far = L["far"]
    g = [["" for _ in range(64)] for _ in range(64)]
    bump = (J[0] + (0.7 if L["fore"] else -0.8), J[1])           # the knee stands forward, the point of the hock back
    for y in range(64):
        for x in range(64):
            du, tu, vu = seg((x, y), T, J, rT, rJ, 0.3 if L["fore"] else 0.55)
            dl, tl, vl = seg((x, y), J, F, rC, rC)
            db = math.hypot(x - bump[0], y - bump[1]) / (rJ + 0.05)
            if dl <= 1.0 and tl > 0.0 and dl <= du + 0.15:
                g[y][x] = ("d" if far else ("C" if abs(vl) < 0.45 else "D")) if tl < 0.9 else sock(vl, far)
            elif du <= 1.0:
                g[y][x] = coat(vu, far)
            elif db <= 1.0:
                g[y][x] = coat((x - bump[0]) / rJ + 0.2, far)
            elif dl <= 1.0:
                g[y][x] = sock(vl, far)
    fill = np.array([[bool(c) for c in row] for row in g])
    edge = np.zeros_like(fill)
    edge[1:] |= fill[:-1]; edge[:-1] |= fill[1:]; edge[:, 1:] |= fill[:, :-1]; edge[:, :-1] |= fill[:, 1:]
    for y, x in zip(*np.nonzero(edge & ~fill)):
        g[y][x] = "K"
    rows = STAMPS[stamp]
    x0, y0 = int(round(F[0] - 4)), int(round(F[1]))
    for j, line in enumerate(rows):
        for i, ch in enumerate(line):
            if ch != "." and 0 <= y0 + j < 64 and 0 <= x0 + i < 64:
                g[y0 + j][x0 + i] = FAR_MAP.get(ch, ch) if far else ch
    return g, (T, J, F, stamp)


def body_layer(i):
    frozen = np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA")).copy()
    meta = json.loads((HERE / "parts.json").read_text())["parts"]
    body = frozen.copy()
    for ear in ("far_ear", "near_ear"):
        img = np.asarray(Image.open(HERE / meta[ear]["file"]).convert("RGBA"))
        ax, ay = meta[ear]["at"]
        m = img[..., 3] > 0
        body[ay:ay + img.shape[0], ax:ax + img.shape[1]][m] = img[m]
    tail = np.asarray(Image.open(HERE / meta["tail"]["file"]).convert("RGBA"))
    ax, ay = meta["tail"]["at"]
    tm = np.zeros((64, 64), bool)
    tm[ay:ay + tail.shape[0], ax:ax + tail.shape[1]] = tail[..., 3] > 0
    tm &= body[..., 3] > 0
    dx = TAIL[i - 1]
    ys = np.nonzero(tm.any(1))[0]
    if dx and len(ys):
        mid = (ys.min() + ys.max()) // 2
        sel = tm.copy(); sel[:mid] = False
        moved = body.copy(); moved[sel] = 0
        if dx < 0:                                       # swaying away from the leg: the tail's leg-side edge stays, so no gap opens
            for y, x in zip(*np.nonzero(sel)):
                if x + 1 < 64 and not sel[y, x + 1]:
                    moved[y, x] = body[y, x]
        for y, x in zip(*np.nonzero(sel)):
            if 0 <= x + dx < 64 and not (moved[y, x + dx, 3] > 0 and not tm[y, x + dx]):
                moved[y, x + dx] = body[y, x]
        body = moved
    return np.roll(body, BOB[i - 1], axis=0)


def step_of(L, i):
    return int(round(((i - 1) / N - L["phase"]) % 1.0 * N)) % N


def frame(i, report):
    bob = BOB[i - 1]
    body = body_layer(i)
    stand = np.asarray(Image.open(HERE / "standing_E.png").convert("RGBA"))
    frozen = np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA"))
    can = np.zeros((64, 64, 4), np.uint8)
    for nm in PAINT:
        if nm == "BODY":
            m = body[..., 3] > 0
            can[m] = body[m]
            continue
        L = LEGS[nm]
        k = step_of(L, i)
        g, (T, J, F, stamp) = draw_leg(L, k, bob)
        for y in range(64):
            for x in range(64):
                if not g[y][x]:
                    continue
                if not L["far"] and y < L["show"] + bob and body[y, x, 3]:
                    continue                                  # a near leg never covers the torso
                can[y, x] = (*PAL[g[y][x]], 255)
        if not L["far"]:                                       # where the leg grows out of the body: the standing rows
            r0, r1 = L["keep"]
            for y in range(r0, r1 + 1):
                for x in range(64):
                    if stand[y, x, 3] and not frozen[y, x, 3] and (x < 34) == (nm == "near_hind"):
                        can[y + bob, x] = stand[y, x]
        # the joint must be on the horse's side of the line from the top joint to the fetlock
        if not L["fore"]:
            T = (T[0] + 3.5, T[1] + 0.5)                       # the stifle, at the front of the thigh
        cr = (F[0] - T[0]) * (J[1] - T[1]) - (F[1] - T[1]) * (J[0] - T[0])
        side = "front" if cr < -0.01 else "behind" if cr > 0.01 else "on the line"
        want = "front" if L["fore"] else "behind"
        ok = side == want or abs(cr) < 6.0
        ground = (62 if not L["far"] else 61)
        lift = ground - (int(round(F[1])) + len(STAMPS[stamp]) - 1)
        report.append(f"frame {i} {nm:9s} step {k} {'down' if k < 5 else 'air '} fetlock ({F[0]:.1f},{F[1]:.1f}) "
                      f"hoof {'on the ground' if lift == 0 else f'{lift} px up'}; "
                      f"{'knee' if L['fore'] else 'hock'} {side}{'' if ok else '  WRONG WAY'}")
    solid = can[..., 3] > 0                                    # one- and two-pixel pockets of background closed with outline
    lab, n = ndimage.label(ndimage.binary_fill_holes(solid) & ~solid)
    for q in range(1, n + 1):
        if (lab == q).sum() <= 2:
            can[lab == q] = (*PAL["K"], 255)
    for y, x0, letters in PATCH.get(i, []):
        for j, ch in enumerate(letters):
            if ch == "_":
                continue
            can[y, x0 + j] = (0, 0, 0, 0) if ch == "." else (*PAL[ch], 255)
    return can, body


def main():
    out = HERE / "walk_E"
    out.mkdir(exist_ok=True)
    report = []
    for i in range(1, N + 1):
        can, body = frame(i, report)
        Image.fromarray(can).save(out / f"E_{i}.png")
    (out / "report.txt").write_bytes(("\n".join(report) + "\n").encode())
    print("\n".join(report))


if __name__ == "__main__":
    main()
