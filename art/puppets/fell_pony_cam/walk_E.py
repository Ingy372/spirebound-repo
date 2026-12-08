#!/usr/bin/env python3
"""SUPERSEDED (2026-12-08): walk_hand_E.py now writes walk_E/E_1..E_8.png; do not run this, it would overwrite them.

The Fell Pony's east walk, posed from the settled standing frame (commit dc7c8fce) without redrawing a pixel.

    python art/puppets/fell_pony_cam/walk_E.py          writes walk_E/E_1.png .. E_8.png and walk_E/report.txt

The lead, 2026-12-08: pose the east walk from the standing frame on the puppet rig, legs swung about their real joints,
angles and timing seeded from Tibia's Horse 435 (angles and timing only, never pixels), a small body bob and a 1 px tail
sway where Tibia's horse has one; every leg bends the way a horse's does in every frame (knee forward only, hock back
only), no leg detaches or leaves a notch at the shoulder, hooves stay planted while down, thickness never changes.

How:
- The body is frozen_E.png (Jay's accepted pixels) plus the ears; each leg is its three parts from hand_E.py
  (upper, lower, hoof) turned with the puppet rig's turn() (Scale2x x3 then point sampling: only the part's own
  colours, nothing blended) about the joints listed in the Fable session's hand-over.
- The top rows of each leg (where it joins the body: the near fore's rows 42-46, the others' rows to 48) stay with
  the body and are drawn over the turned upper, so the shoulder and thigh never open a notch.
- Timing (Horse 435 has 8 walk frames): a four-beat walk, near hind, near fore, far hind, far fore a quarter cycle
  apart; each hoof is down five frames and in the air three. While down it moves back exactly 1 px a frame on its
  ground row (the client slides the sprite forward, so in game it stays put); in the air it lifts (fore 3 px, hind
  2 px), and the fetlock folds back.
- The joints are found by solving each leg's two segments for that hoof (lengths from the standing frame), always on
  the horse's side: the knee in front of the line from elbow to fetlock, the hock behind the line from stifle to
  fetlock. The report prints every frame's knee and hock bend and flags any that would turn the wrong way.
- Body bob from Horse 435's back line (two dips per loop, 1 px, down only); the body sinks over the leg tops rather than
  folding the planted legs. The tail's lower half sways 1 px, a quarter cycle late.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from puppet import turn  # noqa: E402

N = 8                                                   # Horse 435's walk frames
STANCE = 5                                              # frames a hoof is down
# joints read off the standing grids (hand-over): top pivot, knee/hock, fetlock, hoof centre; static rows; ground row
LEGS = {
    "far_hind": dict(T=(36.0, 49.5), J=(33.0, 52.0), F=(33.5, 57.0), H=(34.0, 60.0), keep=48, phase=0.50,
                     fore=False, lift=2.5, fold=30.0),
    "far_fore": dict(T=(43.0, 48.5), J=(43.0, 52.0), F=(43.0, 57.0), H=(43.0, 60.0), keep=48, phase=0.75,
                     fore=True, lift=2.5, fold=30.0),
    "near_hind": dict(T=(29.0, 49.0), J=(22.5, 53.5), F=(24.0, 58.0), H=(25.0, 61.0), keep=48, phase=0.00,
                      fore=False, lift=2.5, fold=30.0),
    "near_fore": dict(T=(47.0, 47.0), J=(52.5, 53.0), F=(52.0, 58.0), H=(52.5, 61.0), keep=46, phase=0.25,
                      fore=True, lift=4.0, fold=55.0),
}
PAINT = ["far_hind", "far_fore", "BODY", "near_hind", "near_fore"]
BOB = [0, 0, 1, 0, 0, 0, 1, 0]                          # body y per walk frame: two 1 px dips per loop as Horse 435 (back line 19 21 22 21 20 21 22 21); only down, since the far fore stands straight and cannot stretch
TAIL = [0, 1, 1, 0, 0, -1, -1, 0]                       # the tail's lower half, x, a quarter cycle behind the bob


def ang(v):
    return math.degrees(math.atan2(-v[1], v[0]))       # counter-clockwise on screen, y down


def rot(v, deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return (v[0] * c + v[1] * s, -v[0] * s + v[1] * c)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def load_parts():
    meta = json.loads((HERE / "parts.json").read_text())
    parts = {}
    for nm, p in meta["parts"].items():
        parts[nm] = (np.asarray(Image.open(HERE / p["file"]).convert("RGBA")).copy(), tuple(p["at"]))
    return parts


def paste(canvas, img, top_left):
    x0, y0 = top_left
    h, w = img.shape[:2]
    for yy in range(h):
        cy = y0 + yy
        if not 0 <= cy < 64:
            continue
        for xx in range(w):
            cx = x0 + xx
            if 0 <= cx < 64 and img[yy, xx, 3] > 0:
                canvas[cy, cx] = img[yy, xx]


def solve(T, Fp, L1, L2, side):
    """Two-segment leg from T to the fetlock target Fp; side +1 puts the middle joint right of T->Fp, -1 left."""
    d = math.dist(T, Fp)
    reach = d > L1 + L2 - 1e-6
    d = min(max(d, abs(L1 - L2) + 1e-3), L1 + L2 - 1e-3)
    phi = math.atan2(Fp[1] - T[1], Fp[0] - T[0])
    a = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    best = None
    for sgn in (1, -1):
        J = (T[0] + L1 * math.cos(phi + sgn * a), T[1] + L1 * math.sin(phi + sgn * a))
        # which side of T->Fp is J on (screen coords): cross product
        cr = (Fp[0] - T[0]) * (J[1] - T[1]) - (Fp[1] - T[1]) * (J[0] - T[0])
        s = 1 if cr < 0 else -1                         # cross < 0: J to the right when the leg points down
        if best is None or s == side:
            best = J
            if s == side:
                break
    # the fetlock actually reached (when the target is out of reach the leg is straight and the hoof lifts)
    u = ((Fp[0] - T[0]) / max(math.dist(T, Fp), 1e-6), (Fp[1] - T[1]) / max(math.dist(T, Fp), 1e-6))
    v = sub(best, T)
    F = add(best, (u[0] * 0 + 0, 0)) if False else None
    dirJF = (Fp[0] - best[0], Fp[1] - best[1])
    n = math.hypot(*dirJF)
    F = (best[0] + dirJF[0] / n * L2, best[1] + dirJF[1] / n * L2)
    return best, F, reach


def side_of(T, J, F):
    cr = (F[0] - T[0]) * (J[1] - T[1]) - (F[1] - T[1]) * (J[0] - T[0])
    return 1 if cr < 0 else -1


def leg_pose(L, i):
    """The hoof's place and tilt for walk frame i (1..N)."""
    u = ((i - 1) / N - L["phase"]) % 1.0
    idx = int(round(u * N)) % N
    H0 = L["H"]
    if idx < STANCE:                                   # down: back 1 px a frame on its ground row
        return (H0[0] + 2 - idx, H0[1]), 0.0, True
    s = (idx - STANCE + 1) / (N - STANCE + 1)          # in the air: forward from -2 to +2, lifted, fetlock folded
    x = H0[0] - 2 + 4 * s
    y = H0[1] - L["lift"] * math.sin(math.pi * s)
    return (x, y), -L["fold"] * math.sin(math.pi * s), False


def frame(i, parts, frozen, report):
    bob = BOB[i - 1]
    can = np.zeros((64, 64, 4), np.uint8)
    body = frozen.copy()
    for ear in ("far_ear", "near_ear"):
        img, at = parts[ear]
        paste(body, img, at)
    # tail sway: the lower half of the tail shears 1 px (rows from its middle down)
    tail = np.asarray(Image.open(HERE / "parts" / "tail.png").convert("RGBA"))
    tat = json.loads((HERE / "parts.json").read_text())["parts"]["tail"]["at"]
    tm = np.zeros((64, 64), bool)
    tm[tat[1]:tat[1] + tail.shape[0], tat[0]:tat[0] + tail.shape[1]] = tail[..., 3] > 0
    tm &= body[..., 3] > 0
    ys = np.nonzero(tm.any(1))[0]
    if len(ys) and TAIL[i - 1]:
        mid = (ys.min() + ys.max()) // 2
        moved = body.copy()
        sel = tm.copy()
        sel[:mid] = False
        moved[sel] = 0
        dx = TAIL[i - 1]
        yy, xx = np.nonzero(sel)
        for y, x in zip(yy, xx):
            if 0 <= x + dx < 64 and not (moved[y, x + dx, 3] > 0 and not tm[y, x + dx]):
                moved[y, x + dx] = body[y, x]
        body = moved
    body = np.roll(body, bob, axis=0)
    legs_img = {}
    for nm, L in LEGS.items():
        up, at_u = parts[f"{nm}_upper"]
        lo, at_l = parts[f"{nm}_lower"]
        ho, at_h = parts[f"{nm}_hoof"]
        T0, J0, F0, H0 = L["T"], L["J"], L["F"], L["H"]
        T = T0            # the legs ignore the 1 px dip: the body sinks over the leg tops (the far legs hang behind it,
                          # the near legs' top rows sink with it over the turned upper), so no planted leg has to fold
        L1, L2 = math.dist(T0, J0), math.dist(J0, F0)
        side = side_of(T0, J0, F0) if math.dist(T0, F0) < L1 + L2 - 0.3 else (1 if L["fore"] else -1)
        Hp, tilt, down = leg_pose(L, i)
        if L["fore"]:                                   # the elbow rides a little with the leg (the shoulder blade turns)
            T = (T[0] + max(-1.0, min(1.0, (Hp[0] - H0[0]) * 0.5)), T[1])
        Fp = sub(Hp, rot(sub(H0, F0), tilt))
        J, F, reach = solve(T, Fp, L1, L2, side)
        Hn = add(F, rot(sub(H0, F0), tilt))
        a_up = ang(sub(J, T)) - ang(sub(J0, T0))
        a_lo = ang(sub(F, J)) - ang(sub(F0, J0))
        bend = a_lo - a_up                               # the lower segment's turn against the standing frame
        # wrong way = the knee or hock has gone past straight to the other side of the line from top joint to fetlock
        inner = 180 - abs((ang(sub(F, J)) - ang(sub(J, T)) + 180) % 360 - 180)
        ok = side_of(T, J, F) == side or inner > 176
        report.append(f"frame {i} {nm:9s} {'down' if down else 'air '} hoof ({Hn[0]:.1f},{Hn[1]:.1f}) "
                      f"target ({Hp[0]:.1f},{Hp[1]:.1f}) upper {a_up:+.0f} lower {a_lo:+.0f} "
                      f"{'knee' if L['fore'] else 'hock'} angle {inner:.0f} (bend {bend:+.0f}){'' if ok else '  WRONG WAY'}"
                      f"{'  (stretched: hoof short ' + format(math.dist(Hn, Hp), '.1f') + ' px)' if reach else ''}")
        layer = np.zeros((64, 64, 4), np.uint8)
        # under the turned upper: its own unturned rows at the top joint, so the joint never opens onto background
        under = up.copy()
        rows = np.arange(up.shape[0])[:, None] + at_u[1]
        under[(rows > T0[1] + 1).repeat(up.shape[1], 1)] = 0
        paste(layer, under, (at_u[0], at_u[1] + bob))
        for img, at, piv_w, new_w, deg in ((up, at_u, T0, T, a_up), (lo, at_l, J0, J, a_lo), (ho, at_h, F0, F, tilt)):
            piv = (piv_w[0] - at[0], piv_w[1] - at[1])
            t_img, (px, py) = turn(img, deg, piv)
            paste(layer, t_img, (int(math.floor(new_w[0] - px + 0.5)), int(math.floor(new_w[1] - py + 0.5))))
        # the rows where the leg joins the body stay with the body, drawn over the turned upper
        keep = up.copy()
        rows = np.arange(up.shape[0])[:, None] + at_u[1]
        keep[(rows > L["keep"]).repeat(up.shape[1], 1)] = 0
        paste(layer, keep, (at_u[0], at_u[1] + bob))
        # crumbs left by turning a small part steeply (lone pixels off the leg) are dropped, never filled
        lab, n = ndimage.label(layer[..., 3] > 0, structure=np.ones((3, 3)))
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        crumbs = 0
        for k, sz in enumerate(sizes, 1):
            if sz < 4:
                layer[lab == k] = 0
                crumbs += int(sz)
        if crumbs:
            report.append(f"frame {i} {nm}: dropped {crumbs} loose pixel(s) left by the turn")
        legs_img[nm] = layer
    for nm in PAINT:
        src = body if nm == "BODY" else legs_img[nm]
        m = src[..., 3] > 0
        can[m] = src[m]
    holes = ndimage.binary_fill_holes(can[..., 3] > 0) & ~(can[..., 3] > 0)
    report.append(f"frame {i}: background holes inside the figure: {int(holes.sum())}")
    return can


def main():
    parts = load_parts()
    frozen = np.asarray(Image.open(HERE / "frozen_E.png").convert("RGBA")).copy()
    out = HERE / "walk_E"
    out.mkdir(exist_ok=True)
    report = []
    for i in range(1, N + 1):
        Image.fromarray(frame(i, parts, frozen, report)).save(out / f"E_{i}.png")
    (out / "report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
