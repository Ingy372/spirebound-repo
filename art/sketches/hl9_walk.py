#!/usr/bin/env python3
"""HL9: the walks of the four-view animals Jay approved (the Crowned Aurochs and the Sunscale, 2026-12-23).

  python art/sketches/hl9_walk.py [crowned_aurochs|sunscale] [--check]

Each walk frame is the same hand-laid drawing as the approved standing frame with its legs and tail posed
(hl9_pix.POSE): a four-beat walk, each leg a quarter of the stride after the last (near hind, near fore, far hind, far
fore), three beats on the ground moving back and one lifted and carried forward. Frame 0 is the approved frame and is
never redrawn. West is the same poses laid mirrored under the same light; south and north are east and west turned
about the diagonal. Frames -> .local/review/hl9/walk/looks/art/output/<key>/frames/<dir>_<0..8>.png (a scratch look the
checks read); strips and the checks' text beside them. Nothing is installed.
"""
from __future__ import annotations

import contextlib
import functools
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import hl9_pix as X  # noqa: E402
import hl9_views as V  # noqa: E402
import pixkit as K  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "walk"
LOOKS = OUT / "looks"
# stride (px the foot travels either side of where it stands), lift (px), which legs the drawing has, tail sway (px)
GAIT = {"crowned_aurochs": dict(stride=5.0, lift=3.0, legs=("hind_near", "fore_near", "hind_far", "fore_far"), tail=1.6),
        "sunscale": dict(stride=5.0, lift=3.0, legs=("hind_near", "fore_near", "hind_far", "fore_far"), tail=2.0),
        "fell_wether": dict(stride=3.0, lift=2.0, legs=("hind_near", "fore_near", "hind_far", "fore_far"), tail=0),
        "mesa_wyrmling": dict(stride=3.0, lift=2.0, legs=("hind_near", "fore_near", "hind_far", "fore_far"), tail=0)}
BELL = (0, 1, 1, 0, 0, -1, -1, 0)               # the Wether's bell, px along its strap's swing
FRILL = (0, 4, 6, 3, 0, 4, 6, 3)                # the Wyrmling's frill flares as the body drops (degrees at each end)
CLUB = ((0, 0), (1, 1), (2, 1), (1, 0), (0, 0), (-1, -1), (-2, -1), (-1, 0))   # its tail and club
PHASE = {"hind_near": 0.0, "fore_near": 0.25, "hind_far": 0.5, "fore_far": 0.75}
# Sunscale's wings and tail by walk frame 1 to 8 (Jay, 2026-12-24, on Old Siltjaw: what grows on a creature moves with it).
# The wings lift as the body drops and settle a frame after it rises; the tail's tip stays clear of the near wing.
WING_FAR = (0, 4, 7, 4, 0, -3, -5, -3)          # degrees back
WING_NEAR = (0, 1, 2, 3, 2, 1, 0, -1)           # px the arm's tip rises (the membrane turns with it)
TAIL = ((0, 0), (1, 1), (2, 1), (1, 0), (0, 0), (-2, -1), (-3, -1), (-2, 0))
BOB = (0, 0, 1, 1, 0, 0, 1, 1, 0)       # by frame: standing, then walk frames 1 to 8
STANCE = 0.625                         # five of the eight frames each foot is on the ground


def pose(key, k):
    g = GAIT[key]
    out = {}
    for leg in g["legs"]:
        t = ((k - 1) / 8 + PHASE[leg]) % 1
        if t < STANCE:                 # on the ground, carried back under the body
            out[leg] = (round(g["stride"] * (1 - 2 * t / STANCE)), 0)
        else:                          # lifted and brought forward
            u = (t - STANCE) / (1 - STANCE)
            out[leg] = (round(g["stride"] * (2 * u - 1)), max(1, round(g["lift"] * math.sin(math.pi * u))))
    out["tail"] = (round(g["tail"] * math.sin(2 * math.pi * (k - 1) / 8)), 0)
    if key == "sunscale":
        out["tail"] = TAIL[k - 1]
        out["wing_far"] = (WING_FAR[k - 1], 0)
        out["arm"] = (0, WING_NEAR[k - 1])
        out["wing_near"] = (2.3 * WING_NEAR[k - 1], 0)
    if key == "fell_wether":
        out["bell"] = (BELL[k - 1], 0)
    if key == "mesa_wyrmling":
        out["frill"] = (FRILL[k - 1], 0)
        out["tail"] = CLUB[k - 1]
    b = BOB[k]                         # the body rises a pixel twice a stride, as Tibia's walks do; the feet stay down
    for leg in g["legs"]:
        out[leg] = (out[leg][0], out[leg][1] - b)
    return out


HEAD = {"crowned_aurochs": ("head", "beard", "horn_near", "horn_far", "tine"),
        "sunscale": ("head", "brow", "brow_spike", "nose_horn", "cheek_a", "horn_far", "horn_near", "disc"),
        "fell_wether": ("head", "horn_near", "horn_far", "strap", "bell"), "mesa_wyrmling": ("head", "frill")}
NOD = (0, 1, 0, 0, 1, 1, 0, 0, 1)      # the head dips a pixel while the body is down, so it travels two pixels in all


def nod(p, key, dy):
    """Move the head's parts down dy pixels as one piece, on top of what is there. A pixel the head leaves is filled
    from the body above it, or left empty where the head stood against the background."""
    if not dy:
        return
    ids = [i for n, i in p.names.items() if n.startswith(HEAD[key])]
    m = np.isin(p.owner, ids)
    lay = {a: getattr(p, a).copy() for a in ("owner", "tone", "ramp", "fixed")}
    to = np.roll(m, dy, 0)
    left = m & ~to
    for a, arr in lay.items():
        src = getattr(p, a)
        arr[to] = np.roll(src, dy, 0)[to]
        up = np.roll(src, dy, 0)                # the pixel above a vacated one
        ok = left & ~np.roll(m, dy, 0)
        arr[ok] = up[ok]
    void = left & (np.roll(p.owner, dy, 0) < 0)
    lay["owner"][void] = -1
    for a, arr in lay.items():
        setattr(p, a, arr)
    p.raw = {((x, y + dy) if m[y, x] else (x, y)): c for (x, y), c in p.raw.items()}


def frame(key, k, west=False):
    X.POSE = pose(key, k) if k > 0 else {}
    K.FLIP = west
    try:
        p = V.PICK[key][1]()
        nod(p, key, NOD[k] if k > 0 else 0)
        img = np.array(p.render("E"))
    finally:
        K.FLIP = False
        X.POSE = {}
    img, _ = V.tidy(img, keep_spurs=key in V.F.KEEP_SPURS)
    return move(img, -BOB[k]) if k > 0 else img


def move(img, dy, dx=0):
    """Shift a frame on its canvas; stops when a lit pixel would leave it (np.roll would bring it in at the other edge)."""
    ys, xs = np.nonzero(img[..., 3])
    if ys.min() + dy < 0 or ys.max() + dy > 63 or xs.min() + dx < 0 or xs.max() + dx > 63:
        raise SystemExit(f"a frame leaves its box: x {xs.min() + dx}-{xs.max() + dx}, y {ys.min() + dy}-{ys.max() + dy}")
    return np.roll(img, (dy, dx), (0, 1))


def offset(drawn, placed):
    """How far the standing drawing was moved on its canvas when it was finished (one clear pixel on every side)."""
    for dy in range(-4, 5):
        for dx in range(-4, 28):
            if (np.roll(drawn, (dy, dx), (0, 1)) == placed).all():
                return dy, dx
    raise SystemExit("the standing frame no longer redraws as the approved frame: stop, nothing is written")


def build(key):
    e0 = V.east(key)
    w0, _ = V.west(key)
    X.POSE = {"probe": (0, 0)}         # the drawing with the posing code in use must still give the approved frame
    eo = offset(frame(key, -1), e0)
    wo = offset(frame(key, -1, west=True), w0)
    fr = {"E": [e0], "W": [w0]}
    for k in range(1, 9):
        fr["E"].append(move(frame(key, k), *eo))
        fr["W"].append(move(frame(key, k, west=True), *wo))
    fr["S"] = [f.transpose(1, 0, 2).copy() for f in fr["E"]]
    fr["N"] = [f.transpose(1, 0, 2).copy() for f in fr["W"]]
    d = LOOKS / "art" / "output" / key / "frames"
    d.mkdir(parents=True, exist_ok=True)
    (d.parent / "meta.json").write_text('{"shift": [0, 0]}', encoding="utf-8")
    for v, fs in fr.items():
        for k, f in enumerate(fs):
            Image.fromarray(f).save(d / f"{v}_{k}.png")
    Z = 3
    sh = Image.new("RGBA", (9 * (64 * Z + 4) + 30, 4 * (64 * Z + 4) + 20), (150, 150, 150, 255))
    dr = ImageDraw.Draw(sh)
    dr.text((30, 2), f"{V.PICK[key][0]}: standing, then walk frames 1 to 8 (east frame 0 is the approved frame)", fill=(0, 0, 0))
    for j, v in enumerate("SENW"):
        dr.text((6, 20 + j * (64 * Z + 4) + 90), v, fill=(0, 0, 0))
        for k in range(9):
            sh.alpha_composite(Image.fromarray(fr[v][k]).resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (30 + k * (64 * Z + 4), 18 + j * (64 * Z + 4)))
    sh.convert("RGB").save(OUT / f"{key}_walk.png")
    print(OUT / f"{key}_walk.png")
    diff = [int((fr["E"][k] != fr["E"][0]).any(-1).sum()) for k in range(1, 9)]
    print(f"{key}: pixels that differ from the standing frame, east walk frames 1 to 8: {diff}")


def check(key):
    import construct as C
    C.ours_look = functools.partial(C.ours_look, root=LOOKS)
    lid = V.PICK[key][2]
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for name in ("motion", "legs"):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                C.main([name, f"ours:{key}", f"tibia:{lid}"])
        except SystemExit as e:
            buf.write(f"\n(exit {e.code})\n")
        except Exception as e:
            buf.write(f"\nCOULD NOT RUN: {type(e).__name__}: {e}\n")
        (OUT / "checks" / f"{key}_{name}.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"--- {name}: {OUT / 'checks' / (key + '_' + name + '.txt')}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in [a for a in sys.argv[1:] if not a.startswith("--")] or ["crowned_aurochs"]:
        build(k)
        if "--check" in sys.argv:
            check(k)
