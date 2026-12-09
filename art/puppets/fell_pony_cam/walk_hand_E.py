#!/usr/bin/env python3
"""The Fell Pony's east walk: every leg drawn fresh in every frame, and the whole pony moving (the Fable session,
2026-12-08).

    python art/puppets/fell_pony_cam/walk_hand_E.py     writes walk_E/E_1.png .. E_8.png and walk_E/report.txt

This replaces walk_E.py's frames (kept as the record of the timing; it must not be run again). Nothing here touches
standing_E.png, which hand_E.py writes.

Jay, 2026-12-08: "examining the walk, everything moves on the horse in tibias image. the ears move, snout moves, head
bobs as it walks, tail sways." The accepted body is the approved DESIGN; in the walk its pieces move whole:
- the whole body dips 1 px as each fore hoof lands (frames 3 and 7), as Tibia's horse does (its back is lowest in
  its frames 3 and 7);
- head and neck (the neck above the shoulder, the head, forelock and ears) go 1 px further down around each dip, so
  the head travels 0,1,2,1 px twice a loop; the muzzle leads it by a frame (a 1 px nod while the head is going down);
  the mane follows the neck a frame late; each ear tip flicks back 1 px while the head is high, one ear per beat;
- the croup and the tail's root rise 1 px while a hind leg is planted and pushing (frames 4, 5 and 8, 1);
- the tail sways as a whole, its tip a frame behind its middle.
No body pixel is recoloured: every pixel of the body layer is one of the accepted pixels moved with its piece, or the
accepted pixel that was already at that spot showing through where two pieces part by a pixel (the report counts both).

How a leg is made: DRAWN from its joints for that frame (the tables below, written by hand): the upper leg as one
tapering shape from the body to the knee or hock, the cannon at the standing frame's width, both inside one unbroken
dark outline, shaded with the standing frame's tones, then the feather-and-hoof as a small hand-made piece: the standing
frame's own foot while it is flat on the ground (so nothing pops between standing and walking), toe up as the heel
lands, heel up as the toe pushes off, hanging toe-down when lifted. Far legs are a step darker, stand one pixel higher
and 6 px from the near ones (as in the standing frame), and are painted first; then the body; then the near legs. A
near leg shows in front of the tail and below the belly line, never over the torso; the rows where each near leg grows
out of the body are the standing frame's own pixels.

The gait: a four-beat walk, near hind, near fore, far hind, far fore a quarter cycle apart. Each hoof is down five
frames and travels back 2 px a frame (8 px of stride), then is in the air three frames. The knee only ever bends
forward and the hock only back; the report checks it in every frame.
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
BOB = [0, 0, 1, 0, 0, 0, 1, 0]                 # the whole body, y, per frame: down as each fore hoof lands
HEAD = [0, 1, 1, 1, 0, 1, 1, 1]                # head and neck, further down than the body
NOD = [1, 1, 0, 0, 1, 1, 0, 0]                 # the muzzle, further down than the head (it leads by a frame)
CROUP = [-1, 0, 0, -1, -1, 0, 0, -1]           # croup and tail root: up while a hind leg pushes
TAIL = [0, 1, 1, 0, 0, -1, -1, 0]              # the tail's middle, x; its tip is a frame behind
EAR_BACK = {"near_ear": (4, 5), "far_ear": (8, 1)}      # the frames in which each ear's tip is 1 px back
RAISE = json.loads((HERE / "parts.json").read_text()).get("raise", 0)

# the feather-and-hoof pieces. Near legs: the fetlock sits on the top row at column 4
FLAT = ["KQPPPPQqK",                           # the standing frame's near fore foot
        "KPPPPQQqK",
        "KPPnmmnNK",
        ".KnnnnNNK",
        "..KKKKKK"]
HFLAT = ["KQPPPPQqK",                          # the standing frame's near hind foot (the toe a pixel longer)
         "KPPPPQQqK",
         "KPPnmmnnNK",
         "..KnnnnNNK",
         "...KKKKKK"]
LAND = ["KQPPPPQqK",                           # the heel down, the toe still a pixel up
        "KPPPPQQqK",
        "KPPnmmnNK",
        ".KnnnNNK",
        "..KKKK"]
PUSH = ["KQPPPPQqK",                           # the toe down, the heel a pixel up
        "KPPPPQQqK",
        "KPPnmmnNK",
        "..KnnnNNK",
        "...KKKKK"]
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
# far legs: the standing frame's far foot and its lifted forms, a step darker and a pixel narrower
F_FLAT = ["KQQQQqqK",
          "KQQQqqqK",
          ".KnnnnNK",
          ".KNnnNNK",
          "..KKKKK"]
F_LAND = ["KQQQQqqK",
          "KQQQqqqK",
          ".KnnnnNK",
          ".KNnnNK",
          "..KKKK"]
F_PUSH = ["KQQQQqqK",
          "KQQQqqqK",
          ".KnnnnNK",
          "..KnnNNK",
          "...KKKK"]
F_HANG = [".KQQQqqK",
          "KQQQQqqK",
          "KQnnnNK",
          "KNnnNK",
          ".KKKK"]
F_TUCK = ["..KQQqqK",
          ".KQQQqqK",
          "KQQnnNK",
          "KNnnNK",
          ".KKKK"]
STAMPS = {"flat": FLAT, "land": LAND, "push": PUSH, "toe": LAND, "hang": HANG, "tuck": TUCK}
F_STAMPS = {"flat": F_FLAT, "land": F_LAND, "push": F_PUSH, "toe": F_LAND, "hang": F_HANG, "tuck": F_TUCK}

# joints per step of a leg's own cycle (0-4 on the ground, 5-7 in the air): top, knee or hock, fetlock, hoof piece
FORE = [
    ((49.0, 45.5), (54.0, 51.5), (56.0, 58.0), "land"),
    ((48.5, 45.5), (53.0, 52.0), (54.0, 58.0), "flat"),
    ((48.0, 45.5), (52.0, 52.0), (52.0, 58.0), "flat"),
    ((47.5, 45.5), (50.0, 52.0), (50.0, 58.0), "flat"),
    ((47.0, 45.5), (48.0, 52.0), (48.0, 58.0), "push"),
    ((47.5, 45.5), (51.0, 51.5), (46.5, 55.5), "hang"),
    ((48.5, 45.5), (55.0, 48.5), (51.0, 53.0), "tuck"),
    ((49.5, 45.5), (55.5, 50.5), (58.0, 55.5), "toe"),
]
HIND = [
    ((25.5, 46.5), (26.5, 52.5), (28.5, 58.0), "land"),
    ((25.0, 46.5), (25.0, 52.5), (26.5, 58.0), "flat"),
    ((24.5, 46.5), (23.5, 52.5), (24.5, 58.0), "flat"),
    ((24.5, 46.5), (22.0, 52.3), (22.5, 58.0), "flat"),
    ((24.0, 46.5), (20.5, 52.0), (20.5, 58.0), "push"),
    ((24.0, 46.5), (21.0, 51.5), (19.0, 56.0), "hang"),
    ((24.5, 46.5), (22.5, 50.0), (23.0, 54.5), "hang"),
    ((25.5, 46.5), (27.0, 51.5), (30.5, 56.0), "toe"),
]
LEGS = {   # table, offset, phase, far?, widths (top, joint, cannon half-widths), rows a near leg may show from
    "far_hind": dict(tab=HIND, off=(6.5, -1.0), phase=0.50, far=True, r=(5.5, 3.1, 2.6), fore=False, anchor=4.0),
    "far_fore": dict(tab=FORE, off=(-6.0, -1.0), phase=0.75, far=True, r=(4.0, 3.1, 2.6), fore=True, anchor=4.0),
    "near_hind": dict(tab=HIND, off=(0.0, 0.0), phase=0.00, far=False, r=(5.5, 3.1, 2.1), fore=False, show=47,
                      keep=(44, 46), anchor=4.5),
    "near_fore": dict(tab=FORE, off=(0.0, 0.0), phase=0.25, far=False, r=(4.0, 3.1, 2.6), fore=True, show=45,
                      keep=(40, 44), anchor=4.0),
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
    rows = F_STAMPS[stamp] if far else (HFLAT if stamp == "flat" and not L["fore"] else STAMPS[stamp])
    x0, y0 = int(math.floor(F[0] - L["anchor"] + 0.5)), int(round(F[1]))
    for j, line in enumerate(rows):
        for i, ch in enumerate(line):
            if ch != "." and 0 <= y0 + j < 64 and 0 <= x0 + i < 64:
                g[y0 + j][x0 + i] = ch
    return g, (T, J, F, stamp)


_PIECES = None


def pieces():
    """The accepted body split into its pieces, as drawn (RAISE rows above frozen_E.png): the frozen pixels, a map
    of which piece owns each, and the two ears as (name, pixels, x, y)."""
    global _PIECES
    if _PIECES is None:
        J = json.loads((HERE / "parts.json").read_text())
        meta = J["parts"]
        fz = np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA"))
        own = np.full((64, 64), "", object)
        for nm in [n for n in J["order"] if n in ("tail", "barrel", "neck", "mane", "head", "forelock")]:
            p = np.asarray(Image.open(HERE / meta[nm]["file"]).convert("RGBA"))
            ax, ay = meta[nm]["at"]
            for y in range(p.shape[0]):
                for x in range(p.shape[1]):
                    if p[y, x, 3] and fz[ay + y, ax + x, 3] and (p[y, x] == fz[ay + y, ax + x]).all():
                        own[ay + y, ax + x] = nm
        idx = ndimage.distance_transform_edt(own == "", return_distances=False, return_indices=True)
        for y, x in zip(*np.nonzero((own == "") & (fz[..., 3] > 0))):     # pixels touched up after the parts were cut
            own[y, x] = own[idx[0][y, x], idx[1][y, x]]
        own[fz[..., 3] == 0] = ""
        ears = []
        for nm in ("far_ear", "near_ear"):
            img = np.asarray(Image.open(HERE / meta[nm]["file"]).convert("RGBA"))
            ears.append((nm, img, *meta[nm]["at"]))
        _PIECES = (np.roll(fz, -RAISE, axis=0), np.roll(own, -RAISE, axis=0), ears)
    return _PIECES


def body_layer(i, stats=None):
    """The body of walk frame i: every accepted pixel moved with its piece."""
    fz, own, ears = pieces()
    k = i - 1
    bob = BOB[k]
    head = bob + HEAD[k]
    mane = BOB[k - 1] + HEAD[k - 1]                       # the mane is where the neck was a frame ago
    muzzle = head + NOD[k]
    croup = bob + CROUP[k]
    tys = np.nonzero((own == "tail").any(1))[0]
    t0, t1 = tys.min(), tys.max()
    third = (t1 - t0 + 1) // 3
    body = np.zeros((64, 64, 4), np.uint8)
    moved = {}

    def put(y, x, px, nm):
        if 0 <= y < 64 and 0 <= x < 64:
            body[y, x] = px
            moved[nm] = moved.get(nm, 0) + 1

    def ear(nm):
        _, img, ax, ay = next(e for e in ears if e[0] == nm)
        for y in range(img.shape[0]):
            for x in range(img.shape[1]):
                if img[y, x, 3]:
                    put(ay + y + head, ax + x - (1 if i in EAR_BACK[nm] and y < 3 else 0), img[y, x], nm)

    def part(nm):
        for y, x in zip(*np.nonzero(own == nm)):
            dy, dx = bob, 0
            yy = y + RAISE                                  # the row in frozen_E.png, where the regions were read off
            if nm == "tail":
                dy = croup
                dx = 0 if y < t0 + third else TAIL[k] if y < t0 + 2 * third else TAIL[k - 1]
                if dx < 0 and (x + 1 >= 64 or own[y, x + 1] != "tail"):
                    put(y + dy, x, fz[y, x], nm)            # swaying away from the leg: the leg-side edge stays too
            elif nm == "barrel" and x <= 23:
                dy = croup
            elif nm == "neck" and x >= 44 and yy <= 33:
                dy = head
            elif nm == "mane" and x >= 43:
                dy = mane if x >= 48 or mane < 2 else 1     # the strands over the withers follow by half
            elif nm in ("head", "forelock"):
                dy = muzzle if (nm == "head" and x >= 56 and yy >= 29) else head
            put(y + dy, x + dx, fz[y, x], nm)

    ear("far_ear")
    for nm in ("tail", "barrel", "neck", "mane", "head"):
        part(nm)
    ear("near_ear")
    part("forelock")
    base = np.roll(fz, bob, axis=0)                         # where two pieces part by a pixel, the accepted pixel
    solid = body[..., 3] > 0                                # that was already there shows through
    holes = ndimage.binary_fill_holes(solid) & ~solid
    slits = ~solid & (np.roll(solid, 1, 0) & np.roll(solid, -1, 0) | np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
    fill = (holes | slits) & (base[..., 3] > 0)
    body[fill] = base[fill]
    if stats is not None:
        stats.append((i, dict(moved), int(fill.sum()), bob, head, mane, muzzle, croup))
    return body


def step_of(L, i):
    return int(round(((i - 1) / N - L["phase"]) % 1.0 * N)) % N


def frame(i, report):
    bob = BOB[i - 1]
    body = body_layer(i)
    stand = np.asarray(Image.open(HERE / "standing_E.png").convert("RGBA"))
    frozen = pieces()[0]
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
        lift = ground - (int(round(F[1])) + 4)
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
