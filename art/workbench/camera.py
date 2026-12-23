#!/usr/bin/env python3
"""The camera tool: what Tibia's camera does for a kind of creature, in numbers, and what a body of our proportions
looks like through it (Jay, 2026-12-08, after four notes on the Fell Pony's camera: "the camera angle is wrong",
"still off", "it looks higher from tibias horse image", "still looks off compared to the other horse").
Design: docs/superpowers/specs/2026-12-08-sprite-studio-and-camera-tool-design.md, part 1.

  python art/workbench/camera.py fit tibia:435 --body quadruped [--name horse] [--frame 0] [--effort 1]
  python art/workbench/camera.py block <body> --camera horse [--pose stand|walk:<n>] [--beside tibia:435]
  python art/workbench/camera.py check ours:<name> --camera horse [--body <body>]
  python art/workbench/camera.py ladder [<model>] [--ref tibia:435,tibia:392] | ladder [<model>] --pick <rung>
  python art/workbench/camera.py ladder [<model>] --turns-of C [--turns -30,..,30] [--stances "20:0.5,-0.5"] | --pick-turn <letter>
  python art/workbench/camera.py selftest

How Tibia builds a side view, as this tool models it
- Tibia's south view is its east view turned about the diagonal, and north is west turned the same way, pixel for
  pixel (construct.py checks this). A turned picture keeps the camera's tilt but swaps which way is "up" on the screen,
  which no single real camera can do. So a camera here is fitted to the two side views (east and west, which in Tibia
  are drawn separately, not mirrored), and south and north are made from them by the same turn.
- Each side view's camera is an ordinary parallel (orthographic) camera: how far it looks down (elevation), how far it
  sits round toward the front of the creature (azimuth: positive sees the chest, negative the rump), plus a shear
  (how far height leans sideways on the screen, a drawing cheat true cameras do not have) and a scale (pixels per body
  length). `fit` also tries ONE physical camera for both side views (the west view seen from the same spot with the
  creature turned round) and reports how much worse that fits: Tibia's artists may well cheat per view.

The block figure: a torso ellipsoid, neck and head, four straight legs, a tail. Its proportions are fitted together
with the camera, by silhouette (overlap of the outlines). The torso's width is held at 0.8 of its depth (a real
horse's barrel), because from one outline alone a deep narrow body seen from high up and a wide shallow one seen from
level look alike; the near and far feet then settle the tilt.

Cameras are saved as numbers only (art/workbench/cameras/<name>.json); bodies as numbers only
(art/workbench/bodies/<name>.json). Pictures that hold Tibia's pixels go under .local/review/tools/camera/ only.
The numbers are information for the artist, never a pass mark.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import construct as cs  # noqa: E402

ROOT = HERE.parents[1]
LOCAL = cs.LOCAL
OUT_BASE = LOCAL / "review" / "tools" / "camera"
CAMERAS = HERE / "cameras"
BODIES = HERE / "bodies"
SIZE = 64
WIDTH_OF_DEPTH = 0.8

# ---------------------------------------------------------------- the block figure
# body parameters (torso length = 1): name, low, high
BODY_PARAMS = [("depth", 0.30, 0.75), ("height", 0.45, 1.20), ("neck_angle", 15, 85), ("neck_len", 0.20, 0.75),
               ("neck_girth", 0.07, 0.22), ("head_len", 0.18, 0.50), ("head_angle", -100, 10), ("head_girth", 0.05, 0.17),
               ("leg_girth", 0.035, 0.11), ("tail_angle", -95, -10), ("tail_len", 0.10, 0.65), ("tail_girth", 0.03, 0.12)]
POSE_PARAMS = [("swing_nf", -40, 40), ("swing_ff", -40, 40), ("swing_nh", -40, 40), ("swing_fh", -40, 40)]
CAM_PARAMS = [("azimuth", -45, 45), ("elevation", 0, 60), ("shear", -0.6, 0.6), ("scale", 14, 48),
              ("cx", 8, 56), ("ground", 36, 63)]
LEGS = (("nf", 0.33, 1), ("ff", 0.33, -1), ("nh", -0.33, 1), ("fh", -0.33, -1))    # near/far fore/hind: x, side
LEGS_2 = (("nh", -0.10, 1), ("fh", -0.10, -1))           # a two-legged winged creature stands on its hind legs

# The winged kind (HL9, 2026-12-22, for the Dragon Hatchling and Wyvern class: the four-legged block has no wings, so
# its outline never fitted them): the same torso, neck, head, tail and legs (four, or two hind legs), a pitch that
# rears the whole upper body about the hips, two wing planes from the shoulders (folded down along the flank, or
# raised and spread), and an optional sail along the back and frill round the poll. Plane parts are sheets of points.
WING_PARAMS = [("pitch", 0, 70), ("wing_span", 0.15, 1.10), ("wing_raise", -30, 85), ("wing_sweep", -20, 70),
               ("wing_chord", 0.10, 0.60), ("tail_bend", -150, 150)]     # tail_bend: the tail's second half curls
SAIL_PARAMS = [("sail", 0.0, 0.60), ("frill", 0.0, 0.35)]
WING_POSE = ("pitch", "wing_span", "wing_raise", "wing_sweep", "tail_bend", "neck_angle", "head_angle", "tail_angle")
PART_IDS = {"torso": 1, "neck": 2, "head": 3, "tail": 4, "leg_nf": 5, "leg_ff": 6, "leg_nh": 7, "leg_fh": 8,
            "wing_n": 9, "wing_f": 10, "sail": 11, "frill": 12}
_rng_s = np.random.default_rng(11)
_SHEET = _rng_s.uniform(0, 1, (900, 2))


def body_params(kind, extras=False):
    """The parameters fitted for a kind of body: 'quadruped' (the horse block) or 'winged'."""
    if kind == "winged":                      # drakes carry far longer tails than horses
        base = [(n, lo, 1.20 if n == "tail_len" else hi) for n, lo, hi in BODY_PARAMS]
        return base + WING_PARAMS + (SAIL_PARAMS if extras else [])
    return BODY_PARAMS


def _sheet(origin, a, b, taper=0.0, n=1.0):
    """Points on a flat plane part: origin + u*a + v*b*(1 - taper*u), u and v in [0, 1]."""
    k = max(120, int(len(_SHEET) * n))
    u, v = _SHEET[:k, 0:1], _SHEET[:k, 1:2]
    return np.asarray(origin, float) + u * np.asarray(a, float) + v * (1 - taper * u) * np.asarray(b, float)

_rng = np.random.default_rng(7)
_BALL = _rng.uniform(-1, 1, (4000, 3))
_BALL = _BALL[(_BALL ** 2).sum(1) <= 1][:1400]
_CYL = np.c_[_rng.uniform(0, 1, 900), _rng.uniform(-1, 1, (900, 2))]
_CYL = _CYL[(_CYL[:, 1:] ** 2).sum(1) <= 1][:600]


def _frame(axis):
    """Two unit vectors at right angles to axis (for drawing a limb round it)."""
    axis = axis / (np.linalg.norm(axis) + 1e-9)
    t = np.array([0.0, 0.0, 1.0]) if abs(axis[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(axis, t)
    u /= np.linalg.norm(u)
    return u, np.cross(axis, u)


def _limb(a, b, r, n=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = b - a
    u, v = _frame(ax)
    k = max(60, int(len(_CYL) * n))
    c = _CYL[:k]
    return a + np.outer(c[:, 0], ax) + r * (np.outer(c[:, 1], u) + np.outer(c[:, 2], v))


def _ellipsoid(centre, axes, rot=None, n=1.0):
    k = max(80, int(len(_BALL) * n))
    p = _BALL[:k] * np.asarray(axes, float)
    if rot is not None:
        p = p @ rot.T
    return p + np.asarray(centre, float)


def _rot_y(deg):                       # pitch about the lateral axis (positive lifts the front)
    t = math.radians(deg)
    return np.array([[math.cos(t), 0, -math.sin(t)], [0, 1, 0], [math.sin(t), 0, math.cos(t)]])


def figure(b, pose):
    """The block figure in body space: X forward, Y toward the near side, Z up; torso length 1, feet on Z = 0.
    Returns {part: points} with parts: torso, neck, head, tail, leg_nf, leg_ff, leg_nh, leg_fh; plus joints."""
    D, H = b["depth"], b["height"]
    Wd = WIDTH_OF_DEPTH * D
    parts, joints = {}, {}
    winged = b.get("kind") == "winged"
    parts["torso"] = _ellipsoid((0, 0, H), (0.5, Wd / 2, D / 2))
    nb = np.array([0.36, 0, H + 0.18 * D])                      # neck base: front top of the torso
    na = math.radians(b["neck_angle"])
    ne = nb + b["neck_len"] * np.array([math.cos(na), 0, math.sin(na)])
    parts["neck"] = _limb(nb, ne, b["neck_girth"], 0.6)
    ha = math.radians(b["head_angle"])
    he = ne + b["head_len"] * np.array([math.cos(ha), 0, math.sin(ha)])
    parts["head"] = _limb(ne, he, b["head_girth"], 0.5)
    tb = np.array([-0.49, 0, H + 0.25 * D])
    ta = math.radians(b["tail_angle"])
    te = tb + b["tail_len"] * np.array([-abs(math.cos(ta)), 0, math.sin(ta)])
    if winged and abs(b.get("tail_bend", 0.0)) > 1:          # a drake's tail curls: two halves, the second bent
        tm = tb + 0.5 * (te - tb)
        d = (te - tb) * 0.5
        bend = math.radians(b["tail_bend"])
        d2 = np.array([d[0] * math.cos(bend) - d[2] * math.sin(bend), 0, d[0] * math.sin(bend) + d[2] * math.cos(bend)])
        te = tm + d2
        parts["tail"] = np.r_[_limb(tb, tm, b["tail_girth"], 0.3), _limb(tm, te, b["tail_girth"] * 0.7, 0.3)]
    else:
        parts["tail"] = _limb(tb, te, b["tail_girth"], 0.4)
    joints.update(neck_base=nb, poll=ne, muzzle=he, tail_root=tb)
    if winged:
        for key, side in (("wing_n", 1), ("wing_f", -1)):
            root = np.array([0.18, side * Wd / 2 * 0.9, H + 0.30 * D])
            ra, sw = math.radians(b["wing_raise"]), math.radians(b["wing_sweep"])
            span = b["wing_span"] * np.array([-math.sin(sw), side * math.cos(ra) * math.cos(sw), math.sin(ra) * math.cos(sw)])
            chord = np.array([-b["wing_chord"], 0, -0.25 * b["wing_chord"]])
            parts[key] = _sheet(root, span, chord, taper=0.6, n=0.6)
            joints[key + "_tip"] = root + span
        if b.get("sail", 0) > 0.02:
            xs = _SHEET[:500, 0] * 0.75 - 0.42
            zs = H + D / 2 * 0.9 + _SHEET[:500, 1] * b["sail"] * np.sin(np.pi * (xs + 0.42) / 0.75)
            parts["sail"] = np.c_[xs, np.zeros_like(xs), zs]
        if b.get("frill", 0) > 0.02:
            ang = _SHEET[:400, 0] * 2 * np.pi
            rad = np.sqrt(_SHEET[:400, 1]) * b["frill"]
            parts["frill"] = ne + np.c_[np.zeros_like(ang), rad * np.cos(ang), rad * np.sin(ang)]
        pitch = b.get("pitch", 0.0)
        if pitch:                                     # rear the upper body about the hips
            piv = np.array([-0.33, 0, H])
            R = _rot_y(pitch)
            for k in list(parts):
                parts[k] = (parts[k] - piv) @ R.T + piv
            for k in list(joints):
                joints[k] = (joints[k] - piv) @ R.T + piv
    legs = LEGS_2 if b.get("legs", 4) == 2 else LEGS
    for key, x, side in legs:
        top = np.array([x, side * 0.32 * Wd, H - 0.25 * D])
        if winged and b.get("pitch", 0.0):
            top = (top - np.array([-0.33, 0, H])) @ _rot_y(b["pitch"]).T + np.array([-0.33, 0, H])
        sw = math.radians(pose.get("swing_" + key, 0.0))
        length = top[2] / max(math.cos(sw), 0.3)
        foot = top + length * np.array([math.sin(sw), 0, -math.cos(sw)])
        parts["leg_" + key] = _limb(top, foot, b["leg_girth"], 0.5)
        joints["hip_" + key], joints["foot_" + key] = top, foot
    return parts, joints


def camera_axes(cam):
    a, e = math.radians(cam["azimuth"]), math.radians(cam["elevation"])
    c = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])   # toward the camera
    r = np.array([math.cos(a), -math.sin(a), 0.0])
    u = np.cross(r, c)
    return r, u


def project(points, cam, facing="E"):
    """Body-space points to screen pixels (x right, y down) for a creature facing east or west. Facing west the figure
    is turned round (forward = -X) and seen by that view's own camera."""
    p = np.asarray(points, float)
    if facing == "W":
        p = p * np.array([-1, 1, 1])                   # mirrored: the side toward the camera stays the near side
    if cam.get("kind") == "oblique":             # Tibia's map rule: seen from straight above, height up and left
        k, s = cam["shear"], cam["scale"]
        return cam["cx"] + s * (p[:, 0] - k * p[:, 2]), cam["ground"] + s * (p[:, 1] - k * p[:, 2])
    r, u = camera_axes(cam)
    ux, uy = p @ r, p @ u
    s = cam["scale"]
    sx = cam["cx"] + s * (ux - cam["shear"] * uy)
    sy = cam["ground"] - s * uy
    return sx, sy


def render(b, pose, cam, facing="E", size=SIZE, clean=False):
    """Silhouette mask and a part map (0 none, 1 torso, 2 neck, 3 head, 4 tail, 5-8 legs) by depth order."""
    parts, joints = figure(b, pose)
    order = ["wing_f", "leg_ff", "leg_fh", "tail", "sail", "torso", "neck", "frill", "head", "leg_nh", "leg_nf", "wing_n"]
    ids = PART_IDS
    pmap = np.zeros((size, size), np.uint8)
    for name in order:
        if name not in parts:
            continue
        sx, sy = project(parts[name], cam, facing)
        ix, iy = np.floor(sx).astype(int), np.floor(sy).astype(int)
        ok = (ix >= 0) & (ix < size) & (iy >= 0) & (iy < size)
        m = np.zeros((size, size), bool)
        m[iy[ok], ix[ok]] = True
        m = cs.erode(cs.dilate(m, 1), 1) | m
        if clean:                                  # solid parts with no pinholes (pinholes read as drawn lines)
            from scipy import ndimage
            m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2) | m)
        pmap[m] = ids[name]
    return pmap > 0, pmap, joints


def view_of(img, facing):
    if facing == "S":
        return img.transpose(1, 0, 2)
    if facing == "N":
        return img.transpose(1, 0, 2)
    return img


# ---------------------------------------------------------------- fitting
def _unpack(x, names):
    return {n: float(v) for n, v in zip(names, x)}


def _iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def fit_view(target, facing, effort=1.0, fixed_body=None, fixed_cam=None, seed=1):
    """Fit one target mask (see fit_frames)."""
    r = fit_frames([target], facing, effort, fixed_body, fixed_cam, seed)
    r["pose"] = r["poses"][0]
    return r


def fit_frames(targets, facing, effort=1.0, fixed_body=None, fixed_cam=None, seed=1, feet_up=None, prior=None,
               kind="quadruped", legs=4, extras=False, refit=()):
    """Fit one body (unless fixed) and one camera (keys in fixed_cam held) to several frames of the same view at
    once, each frame with its own leg pose: the camera then has to explain every frame, so it cannot bend to stand in
    for one frame's leg positions. feet_up: the measured rise of the far feet over the near feet (px); when given,
    the camera must also reproduce it (each px of difference costs as much as 4 % of outline overlap)."""
    from scipy.optimize import differential_evolution
    names, bounds = [], []
    bp = body_params(kind, extras)
    for n, lo, hi in (bp if fixed_body is None else [x for x in bp if x[0] in refit]) + CAM_PARAMS:
        if fixed_cam and n in fixed_cam:
            continue
        names.append(n)
        bounds.append((lo, hi))
    for i in range(len(targets)):
        for n, lo, hi in POSE_PARAMS:
            names.append(f"{n}@{i}")
            bounds.append((lo, hi))

    def split(x):
        d = _unpack(x, names)
        b = dict(fixed_body) if fixed_body else {k: d[k] for k, _l, _h in bp}
        if fixed_body is not None:
            b.update({k: d[k] for k in refit if k in d})
        if fixed_body is None and kind != "quadruped":
            b.update(kind=kind, legs=legs)
        poses = [{k: d[f"{k}@{i}"] for k, _l, _h in POSE_PARAMS} for i in range(len(targets))]
        cam = {k: (fixed_cam[k] if fixed_cam and k in fixed_cam else d[k]) for k, _l, _h in CAM_PARAMS}
        return b, poses, cam

    def loss(x):
        b, poses, cam = split(x)
        v = 1.0 - float(np.mean([_iou(render(b, ps, cam, facing)[0], t) for ps, t in zip(poses, targets)]))
        if feet_up is not None:
            up = np.mean([u for _l, u in far_feet(b, poses[0], cam, facing)])
            v += 0.04 * abs(up - feet_up)
        if prior is not None and fixed_body is None:
            lo, hi = prior                       # leg length (ground to elbow) against chest depth
            r = (b["height"] - 0.25 * b["depth"]) / b["depth"]
            v += 0.5 * (max(0.0, lo - r) + max(0.0, r - hi))
        return v
    res = differential_evolution(loss, bounds, seed=seed, maxiter=int(160 * effort), popsize=12, tol=1e-6,
                                 mutation=(0.5, 1.0), recombination=0.8, polish=False, updating="deferred",
                                 workers=1)
    b, poses, cam = split(res.x)
    ious, wrong = [], []
    for ps, t in zip(poses, targets):
        m = render(b, ps, cam, facing)[0]
        ious.append(_iou(m, t))
        wrong.append(int((m ^ t).sum()))
    return {"body": b, "poses": poses, "pose": poses[0], "camera": cam, "iou": round(float(np.mean(ious)), 3),
            "ious": [round(v, 3) for v in ious], "wrong_px": int(np.mean(wrong)),
            "target_px": int(np.mean([t.sum() for t in targets]))}


REAL_HORSE = (0.9, 1.4)     # leg (ground to elbow) against chest depth on real horses and ponies


def drawn_block(b, pose, cam, facing):
    """The block figure as an artist would line it: flat tones, a dark line round every part where it meets
    another part or the background (so a leg reads apart from the body and from the other legs)."""
    m, pmap, _j = render(b, pose, cam, facing, clean=True)
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    for k, col in TONES.items():
        img[pmap == k] = col + (255,)
    edge = np.zeros_like(m)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(pmap, dy, 0), dx, 1)
        edge |= (pmap > 0) & (nb != pmap)
    img[edge] = (30, 30, 30, 255)
    return img


def leg_cues(img, facing=None):
    """How much leg comes free of the body, with drawn dark lines as gaps (as an artist reads them): the body's
    bottom is the lowest row in which the middle of the figure (30-70 % of its width) is still mostly filled; the free
    leg is everything below it, as a share of the figure's height. A side view with a belly line shows its legs in full
    under it; a figure seen from above covers the leg tops with the barrel and shows less. Also returns the most
    separate pieces seen in one row of that band (noisy: feathering and tone splits count too, so it is not fitted)."""
    fig = img[..., 3] > 0
    if not fig.any():
        return 0, 0.0
    L = cs.luminance(img[..., :3])
    cut = min(cs.OUTLINE_LUM, float(np.percentile(L[fig], 12)))
    a = fig & (L > cut)
    ys, xs = np.nonzero(fig)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    H, W = y1 - y0 + 1, x1 - x0 + 1
    xm0, xm1 = x0 + int(0.3 * W), x0 + int(0.7 * W)
    rows = [y for y in range(y0, y1 + 1) if a[y, xm0:xm1].mean() >= 0.75]
    bottom = max(rows) if rows else y0
    pieces = max([len(cs._runs(a[y])) for y in range(bottom + 2, y1 - 1)] or [0])
    return pieces, (y1 - bottom) / H


def free_leg(frames, facing):
    """The median share of the height shown as free leg over a list of frames."""
    return float(np.median([leg_cues(f, facing)[1] for f in frames]))


def cue_mismatch(ours, ref):
    """Cost of a free-leg mismatch: a tenth of the height counts as much as 25 % of outline overlap."""
    return abs(ours - ref) * 2.5


def tilt_profile(look, facing, frames, tilts, effort, body=None, prior=REAL_HORSE, seed=11, log=print,
                 kind="quadruped", legs=4, extras=False, refit=()):
    """For each tilt, the best block figure (body held to a real horse's build unless given) and how well its outline
    and its free leg length (traced the same way on the block figure lined like a drawing) match the look."""
    targets = [look.frames[facing][i][..., 3] > 0 for i in frames]
    ref = free_leg(look.frames[facing], facing)
    rows = []
    for el in tilts:
        f = fit_frames(targets, facing, effort, fixed_body=body, fixed_cam={"elevation": el}, seed=seed, prior=prior,
                       kind=kind, legs=legs, extras=extras, refit=refit)
        ours = free_leg([drawn_block(f["body"], ps, f["camera"], facing) for ps in f["poses"]], facing)
        score = (1 - f["iou"]) + cue_mismatch(ours, ref)
        rows.append({"elevation": el, "overlap": f["iou"], "free_leg": round(ours, 3), "score": round(score, 3), "fit": f})
        log(f"  facing {facing} at {el} deg down: outline {f['iou']:.0%}, free leg {ours:.2f} of the height "
            f"(Tibia {ref:.2f}), score {score:.3f}", flush=True)
    best = min(rows, key=lambda r: r["score"])
    near = [r["elevation"] for r in rows if r["score"] <= best["score"] + 0.03]
    return {"rows": rows, "best": best, "range": [min(near), max(near)], "ref_free_leg": round(ref, 3)}


def far_feet(b, pose, cam, facing):
    """Where the far feet land on the screen against the near feet (same pair), in pixels: (left, up)."""
    _parts, j = figure(b, pose)
    out = []
    for near, far in (("nf", "ff"), ("nh", "fh")):
        if "foot_" + near not in j:
            continue
        p0 = j["foot_" + near].copy()
        p1 = p0.copy()
        p1[1] = -p0[1]                                   # the same foot position on the far side
        (x0,), (y0,) = project([p0], cam, facing)
        (x1,), (y1,) = project([p1], cam, facing)
        left = (x0 - x1) if facing == "E" else (x0 - x1)
        out.append((round(float(left), 1), round(float(y0 - y1), 1)))
    return out


def cmd_fit(a):
    look = cs.load_look(a.look)
    frs = [int(v) for v in a.frames.split(",")]
    fr = frs[0]
    diag = {"S": all(np.array_equal(look.frames["S"][i], look.frames["E"][i].transpose(1, 0, 2)) for i in frs),
            "N": all(np.array_equal(look.frames["N"][i], look.frames["W"][i].transpose(1, 0, 2)) for i in frs)}
    tilts = [int(v) for v in a.tilts.split(",")]
    print(f"fitting {look.label} frames {frs}; south = east turned: {diag['S']}, north = west turned: {diag['N']} "
          f"(when both hold, south and north add nothing the side views do not already show)")
    kind = "winged" if a.body == "winged" else "quadruped"
    prior = REAL_HORSE if kind == "quadruped" else None      # a horse's leg-to-chest rule does not hold for drakes
    kw = dict(kind=kind, legs=a.legs, extras=a.sail)
    prof_e = tilt_profile(look, "E", frs, tilts, a.effort, prior=prior, **kw)
    body = prof_e["best"]["fit"]["body"]
    # Tibia often draws a winged creature's west in another pose than its east (construct.py poses): the west keeps
    # the east's proportions but re-poses wings, pitch, neck, head and tail
    refit = WING_POSE if kind == "winged" else ()
    prof_w = tilt_profile(look, "W", frs, tilts, a.effort * (1.0 if refit else 0.7), body=body, seed=12, prior=prior,
                          refit=refit, **kw)
    name = a.name or look.label
    views = {}
    for d, prof in (("E", prof_e), ("W", prof_w)):
        f = prof["best"]["fit"]
        c = f["camera"]
        views[d] = {"azimuth": round(c["azimuth"], 1), "elevation": round(c["elevation"], 1),
                    "elevation_range": prof["range"], "shear": round(c["shear"], 3), "scale": round(c["scale"], 2),
                    "cx": round(c["cx"], 1), "ground": round(c["ground"], 1), "overlap": f["iou"],
                    "overlap_per_frame": f["ious"], "wrong_px": f["wrong_px"], "outline_px": f["target_px"],
                    "far_feet": far_feet(f["body"], f["pose"], c, d),
                    "body_pose": ({k: round(f["body"][k], 1) for k in WING_POSE if k in f["body"]}
                                  if kind == "winged" else {}),
                    "free_leg_tibia": prof["ref_free_leg"], "free_leg_fit": prof["best"]["free_leg"],
                    "profile": [{k: r[k] for k in ("elevation", "overlap", "free_leg", "score")}
                                for r in prof["rows"]]}
    settled = all(v["elevation_range"][1] - v["elevation_range"][0] <= 20 for v in views.values())
    out = {"name": name, "from": a.look, "frame": fr, "frames": frs, "body_kind": a.body,
           "note": ("numbers only; south = east turned about the diagonal, north = west turned (Tibia's rule). Tilt "
                    "chosen by the legs: how many legs come free of the body mass and how much of their length shows, "
                    "traced the same way on Tibia's pixels and on the block figure lined like a drawing, with the body "
                    "held to a real horse's build (leg %.1f-%.1f times the chest depth); the outline alone fits any "
                    "tilt" % REAL_HORSE),
           "tilt_settled": settled,
           "views": views, "S": {"from": "E", "turn": "diagonal", "exact_in_tibia": diag["S"]},
           "N": {"from": "W", "turn": "diagonal", "exact_in_tibia": diag["N"]},
           "body": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in body.items()},
           "width_of_depth": WIDTH_OF_DEPTH, "body_prior": prior,
           "pose": {d: {k: round(v, 1) for k, v in prof["best"]["fit"]["pose"].items()}
                    for d, prof in (("E", prof_e), ("W", prof_w))},
           "history": "2026-12-08 first fit (tilt from the far feet: about 5 deg, 'nearly level') was wrong: the far "
                      "legs are mostly hidden, so that cue measured almost nothing (Jay, 2026-12-09: 'the tibian horse "
                      "looks like its drawn more from a top view almost. 1 of its legs isnt visable')"}
    CAMERAS.mkdir(parents=True, exist_ok=True)
    (CAMERAS / f"{name}.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8")
    pic = cs.guard_out(OUT_BASE / f"fit_{name}.png")
    pic.parent.mkdir(parents=True, exist_ok=True)
    fit_picture(look, fr, {"E": prof_e["best"]["fit"], "W": prof_w["best"]["fit"]}, pic)
    for line in camera_lines(out):
        print(line)
    print(f"wrote {CAMERAS / (name + '.json')} (numbers only) and {pic}")
    return out


def toward(az, facing):
    """Which end of the creature a camera's turn shows. Facing west the figure is mirrored, so the same physical
    camera keeps the same azimuth and a positive turn shows the rump."""
    front = az >= 0 if facing == "E" else az < 0
    return "front" if front else "rump"


def camera_lines(c):
    lines = [f"camera '{c['name']}' from {c['from']} frames {c.get('frames', [c['frame']])}:"]
    for d in "EW":
        v = c["views"][d]
        rng = v.get("elevation_range")
        tilt = (f"looks down {v['elevation']:g} deg (best tilts {rng[0]}-{rng[1]} deg)" if rng
                else f"looks down {v['elevation']:g} deg")
        lines.append(f"  facing {d}: {tilt}, sits {abs(v['azimuth']):g} deg round toward the {toward(v['azimuth'], d)}, "
                     f"height leans {abs(v['shear']):.2f} px per px {'left' if v['shear'] > 0 else 'right'}, "
                     f"{v['scale']:g} px per body length; outline overlap {v['overlap']:.0%}")
        if "free_leg_tibia" in v:
            lines.append(f"    free leg (below the body mass): {v['free_leg_fit']:.2f} of the height on the block figure, "
                         f"{v['free_leg_tibia']:.2f} on Tibia's")
            lines.append("    profile: " + ", ".join(f"{r['elevation']} deg {r['score']:.2f}" for r in v["profile"])
                         + " (lower is better)")
    lines.append("  facing S and N: east and west turned about the diagonal (same fit, same error)")
    if "tilt_settled" in c:
        lines.append("  tilt: " + ("settled within 20 deg on both sides" if c["tilt_settled"] else
                                   "NOT settled: the best tilts span more than 20 deg on a side; treat as a range"))
    return lines


def _outline(mask):
    return mask & ~cs.erode(mask, 1)


def fit_picture(look, fr, fits, path, zoom=5):
    cells = []
    for d in "ESWN":
        src = "E" if d in "ES" else "W"
        f = fits[src]
        m, _p, _j = render(f["body"], f["pose"], f["camera"], src)
        if d in "SN":
            m = m.T
        base = np.array(cs._on_grey(look.frames[d][fr], 1)).copy()
        o = _outline(m)
        base[o] = (255, 40, 200)
        cells.append(Image.fromarray(base).resize((SIZE * zoom, SIZE * zoom), Image.NEAREST))
    sheet = Image.new("RGB", (4 * (SIZE * zoom + 6) + 6, SIZE * zoom + 30), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for i, (d, c) in enumerate(zip("ESWN", cells)):
        sheet.paste(c, (6 + i * (SIZE * zoom + 6), 24))
        dr.text((6 + i * (SIZE * zoom + 6), 6), f"{look.label} facing {d}; pink = fitted block figure", fill=(230, 230, 230),
                font=cs._font(11))
    sheet.save(path)


# ---------------------------------------------------------------- our creature through a camera
TONES = {1: (150, 150, 150), 2: (165, 165, 165), 3: (185, 185, 185), 4: (110, 110, 110), 5: (200, 200, 200),
         6: (95, 95, 95), 7: (200, 200, 200), 8: (95, 95, 95), 9: (215, 205, 180), 10: (120, 112, 96),
         11: (175, 160, 130), 12: (190, 170, 140)}


def load_camera(name):
    p = CAMERAS / f"{name}.json"
    if not p.exists():
        raise SystemExit(f"no camera {p}; fit one first (camera.py fit tibia:<id> --name {name})")
    return json.loads(p.read_text(encoding="utf-8"))


def load_body(name):
    p = BODIES / f"{name}.json"
    if not p.exists():
        raise SystemExit(f"no body {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def walk_pose(n, frames=8, swing=22):
    """A plain four-beat walk: each leg swings on a sine, hind legs half a step behind the fore of the same side."""
    ph = 2 * math.pi * (n - 1) / frames
    return {"swing_nf": swing * math.sin(ph), "swing_ff": swing * math.sin(ph + math.pi),
            "swing_nh": swing * math.sin(ph + math.pi / 2), "swing_fh": swing * math.sin(ph + 3 * math.pi / 2)}


def block_frames(body, cam, pose):
    """{direction: RGBA underlay} through the camera: flat tones (near limbs light, far limbs dark), joints marked,
    the near and far ground lines drawn."""
    out = {}
    common = min(_fit_canvas(body, pose, cam["views"][d], d)[1] for d in "EW")    # one size for both side views
    for src in "EW":
        v0 = dict(cam["views"][src], scale=cam["views"][src]["scale"] * common)
        v, shrink = _fit_canvas(body, pose, v0, src)
        shrink *= common
        if shrink < 0.999:
            print(f"  facing {src}: the body is drawn at {shrink:.0%} of the camera's scale to fit the canvas")
        m, pmap, joints = render(body["body"], pose, v, src)
        img = np.zeros((SIZE, SIZE, 4), np.uint8)
        for k, col in TONES.items():
            img[pmap == k] = col + (255,)
        o = _outline(m)
        img[o] = (40, 40, 40, 255)
        for jn, p in joints.items():
            (x,), (y,) = project([p], v, src)
            xi, yi = int(math.floor(x)), int(math.floor(y))
            if 0 <= xi < SIZE and 0 <= yi < SIZE and m[yi, xi]:
                img[yi, xi] = (230, 40, 40, 255) if ("foot" in jn or "hip" in jn) else (40, 120, 230, 255)
        near = [project([joints[f"foot_{k}"]], v, src) for k in ("nf", "nh") if f"foot_{k}" in joints]
        far = [project([joints[f"foot_{k}"]], v, src) for k in ("ff", "fh") if f"foot_{k}" in joints]
        for pts, col in ((near, (255, 150, 0, 255)), (far, (0, 200, 255, 255))):
            y = int(math.floor(max(p[1][0] for p in pts)))
            if 0 <= y + 1 < SIZE:
                row = img[y + 1]
                empty = row[..., 3] == 0
                row[empty & (np.arange(SIZE) % 2 == 0)] = col
        out[src] = img
    return _finish_block(out)


def _fit_canvas(body, pose, v, src):
    """A body bigger than the fitted look's is drawn smaller and moved so it stays inside the canvas (the camera's
    angles never change). Returns the camera to draw with and the shrink applied."""
    v = dict(v)
    shrink = 1.0
    for _ in range(6):
        sx, sy = [], []
        parts, _j = figure(body["body"], pose)
        for pts in parts.values():
            x, y = project(pts, v, src)
            sx.append(x)
            sy.append(y)
        sx, sy = np.concatenate(sx), np.concatenate(sy)
        w, h = sx.max() - sx.min(), sy.max() - sy.min()
        k = min(1.0, (SIZE - 4) / max(w, 1), (SIZE - 4) / max(h, 1))
        if k < 0.999:
            v["scale"] *= k
            shrink *= k
            continue
        v["cx"] += (2 - sx.min()) if sx.min() < 2 else min(0.0, SIZE - 3 - sx.max())
        v["ground"] += (2 - sy.min()) if sy.min() < 2 else min(0.0, SIZE - 3 - sy.max())
        break
    return v, shrink


def _finish_block(out):
    out["S"] = out["E"].transpose(1, 0, 2).copy()
    out["N"] = out["W"].transpose(1, 0, 2).copy()
    return out


def cmd_block(a):
    cam = load_camera(a.camera)
    body = load_body(a.body)
    pose = walk_pose(int(a.pose.split(":")[1])) if a.pose.startswith("walk") else {}
    fr = block_frames(body, cam, pose)
    name = f"{a.body}_through_{a.camera}_{a.pose.replace(':', '')}"
    out = cs.guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / name)
    out.mkdir(parents=True, exist_ok=True)
    for d in "ESWN":
        Image.fromarray(fr[d]).save(out / f"block_{d}.png")
    ref = cs.load_look(a.beside) if a.beside else None
    sheet = block_sheet(fr, ref, cam, a.body)
    sheet.save(out / "block_sheet.png")
    print(f"wrote {out / 'block_sheet.png'} and block_<D>.png (underlays: light = near limbs, dark = far limbs, red dots = "
          f"hips and feet, blue = neck, poll, muzzle, tail root; dotted orange = near feet's ground line, cyan = far feet's)")
    return out


def block_sheet(fr, ref, cam, body_name, zoom=5):
    rows = [(f"{body_name} through camera '{cam['name']}'", [fr[d] for d in "ESWN"])]
    if ref is not None:
        rows.append((f"{ref.label} (frame {cam.get('frame', 0)})", [ref.frames[d][cam.get("frame", 0)] for d in "ESWN"]))
    cw = SIZE * zoom
    sheet = Image.new("RGB", (4 * (cw + 6) + 6, len(rows) * (cw + 40) + 8), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for r, (label, imgs) in enumerate(rows):
        y = 6 + r * (cw + 40)
        dr.text((6, y), label, fill=(255, 255, 255), font=cs._font(12))
        for i, (d, im) in enumerate(zip("ESWN", imgs)):
            dr.text((6 + i * (cw + 6), y + 16), f"facing {d}", fill=(200, 200, 200), font=cs._font(11))
            sheet.paste(cs._on_grey(im, zoom), (6 + i * (cw + 6), y + 32))
    return sheet


# ---------------------------------------------------------------- check: our drawing against its underlay
def _back_slope(mask, facing):
    """Slope of the back line over the barrel (degrees, positive = the front higher on screen)."""
    ys, xs = np.nonzero(mask)
    x0, x1 = xs.min(), xs.max()
    w = x1 - x0 + 1
    cols = range(x0 + int(0.2 * w), x0 + int(0.6 * w)) if facing == "E" else range(x0 + int(0.4 * w), x0 + int(0.8 * w))
    pts = [(x, np.nonzero(mask[:, x])[0].min()) for x in cols if mask[:, x].any()]
    if len(pts) < 3:
        return 0.0
    k = np.polyfit([p[0] for p in pts], [p[1] for p in pts], 1)[0]
    deg = -math.degrees(math.atan(k))
    return round(deg if facing == "E" else -deg, 1)


def _rear_front(mask, facing):
    """Height of the rear third of the figure (above the leg zone) against the front third's: a rump drawn too big
    for its distance shows as a higher ratio than the reference's."""
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w = x1 - x0 + 1
    legs = y1 - int(0.3 * (y1 - y0 + 1))

    def height(c0, c1):
        hs = []
        for x in range(c0, c1):
            col = np.nonzero(mask[:legs, x])[0]
            if len(col):
                hs.append(legs - col.min())
        return float(np.median(hs)) if hs else 0.0
    rear = (x0 + int(0.12 * w), x0 + int(0.40 * w)) if facing == "E" else (x1 - int(0.40 * w), x1 - int(0.12 * w))
    front = (x0 + int(0.40 * w), x0 + int(0.62 * w)) if facing == "E" else (x1 - int(0.62 * w), x1 - int(0.40 * w))
    f = height(*front)
    return round(height(*rear) / f, 2) if f else 0.0


def _measures(mask, facing):
    pairs, _sp = cs.near_far_offsets(np.dstack([mask.astype(np.uint8) * 255] * 4))
    return {"slope": _back_slope(mask, facing), "rear_front": _rear_front(mask, facing),
            "far_up": round(float(np.mean([u for _l, u in pairs])), 1) if pairs else None, "pairs": len(pairs),
            "h_to_l": round((np.ptp(np.nonzero(mask.any(1))[0]) + 1) / (np.ptp(np.nonzero(mask.any(0))[0]) + 1), 2)}


def check_view(ours_frames, ref_frames, body, cam_v, facing, effort=0.7):
    """Our drawing against the camera and against the Tibia look the camera came from. The outline alone cannot tell
    the tilt (see `fit`), so only what can be measured is compared: the back line's slope, the rump's height against
    the chest's, the far feet, height to length; and how much of ours a block figure seen through the camera covers."""
    held = {k: cam_v[k] for k in ("azimuth", "elevation", "shear")}
    om = ours_frames[0][..., 3] > 0
    under = fit_view(om, facing, effort, fixed_body=body, fixed_cam=held, seed=4)
    m = render(body, under["pose"], under["camera"], facing)[0]
    mid = int(np.nonzero(m.any(1))[0].mean())
    outside = om & ~m
    ours = [_measures(f[..., 3] > 0, facing) for f in ours_frames]
    ref = [_measures(f[..., 3] > 0, facing) for f in ref_frames]

    def mean(ms, k):
        v = [x[k] for x in ms if x[k] is not None]
        return round(float(np.mean(v)), 2) if v else None
    return {"through_camera": under, "outside_top": int(outside[:mid].sum()), "outside_low": int(outside[mid:].sum()),
            "ours": {k: mean(ours, k) for k in ("slope", "rear_front", "far_up", "h_to_l")},
            "ref": {k: mean(ref, k) for k in ("slope", "rear_front", "far_up", "h_to_l")},
            "pairs": (sum(x["pairs"] for x in ours), sum(x["pairs"] for x in ref)),
            "underlay": _measures(m, facing),
            "tone": (cs.angle_view(ours_frames[0], facing), cs.angle_view(ref_frames[0], facing)),
            "legs": ([leg_cues(f, facing) for f in ours_frames], [leg_cues(f, facing) for f in ref_frames])}


def check_lines(label, cam, res, ref_label):
    lines = []
    for d in "EW":
        r = res[d]
        o, t, u = r["ours"], r["ref"], r["underlay"]
        lines.append(f"facing {d}: a block figure of our body seen through camera '{cam['name']}' covers "
                     f"{r['through_camera']['iou']:.0%} of ours ({r['outside_top']} px of ours stick out of it in the "
                     f"upper half, {r['outside_low']} in the lower)")
        if abs(o["slope"] - t["slope"]) >= 5:
            lines.append(f"facing {d}: the back line slopes {o['slope']:+.0f} deg in ours, {t['slope']:+.0f} in {ref_label} "
                         f"and {u['slope']:+.0f} on the underlay (plus = front higher; averaged over every frame): ours "
                         f"{'tips the front up' if o['slope'] > t['slope'] else 'runs flatter'}")
        if abs(o["rear_front"] - t["rear_front"]) >= 0.12:
            lines.append(f"facing {d}: the rump stands {o['rear_front']:.2f} as tall as the chest in ours, "
                         f"{t['rear_front']:.2f} in {ref_label}: ours' hindquarters look "
                         f"{'too large' if o['rear_front'] > t['rear_front'] else 'too small'} for their distance")
        if o["far_up"] is None and t["far_up"] is None:
            lines.append(f"facing {d}: no far foot could be paired with a near foot in ours or in {ref_label} (a far "
                         f"leg that stands apart from the near ones is not paired by this measure)")
        elif o["far_up"] is None:
            lines.append(f"facing {d}: no far foot shows beside a near foot in any frame of ours; {ref_label}'s stand "
                         f"{t['far_up'] if t['far_up'] is not None else '?'} px above the near feet "
                         f"({r['pairs'][1]} pairs), and the camera puts them {u['far_up']} px up: ours reads as a flat "
                         f"side view (far feet on the near feet's line or hidden)")
        elif t["far_up"] is not None and abs(o["far_up"] - t["far_up"]) >= 1:
            lines.append(f"facing {d}: far feet stand {o['far_up']:g} px above the near feet in ours, {t['far_up']:g} in "
                         f"{ref_label}")
        lo_, lr_ = r["legs"]
        ol = float(np.median([c[1] for c in lo_]))
        rl = float(np.median([c[1] for c in lr_]))
        if ol - rl >= 0.04:
            lines.append(f"facing {d}: ours shows {ol:.0%} of its height as free leg below the body (all four legs in "
                         f"full under a belly line: a side view); {ref_label} shows {rl:.0%}: its barrel covers the leg "
                         f"tops and hides the far legs (seen from above)")
        ao, ar = r["tone"]
        if ao and ar and (abs(ao["top_share"] - ar["top_share"]) >= 0.1 or abs(ao["top_light"] - ar["top_light"]) >= 0.06):
            lines.append(f"facing {d}: ours lights the top {ao['top_share']:.0%} of the body as a separate band (its upper "
                         f"half {ao['top_light']:+.0%} lighter than the lower); {ref_label} {ar['top_share']:.0%} and "
                         f"{ar['top_light']:+.0%}: Tibia shows the back from above as one dark mass with bright accents, "
                         f"not a lit band over a flank")
        if abs(o["h_to_l"] - t["h_to_l"]) >= 0.1:
            lines.append(f"facing {d}: ours is {o['h_to_l']:.2f} as tall as long, {ref_label} {t['h_to_l']:.2f}")
    return lines


class _Ref:
    def __init__(self, label, frames):
        self.label, self.frames = label, frames


def ladder_ref(cam):
    """The look a camera picked from the ladder is checked against: the picked render itself, east and west (the grey
    render when the ladder's raw renders are still on this PC, else the camera's saved silhouette filled grey).
    Such a camera's "from" is "ladder:<model>", which is not a look on disk: `check` used to stop there."""
    model = cam["from"].split(":", 1)[1]
    raw = OUT_BASE / "ladder" / model / "raw"
    frames = {}
    for d in "EW":
        rung = cam.get("picks", {}).get(d) or cam["views"][d].get("rung")
        img = None
        if rung and (raw / "meta.json").exists() and (raw / f"{rung}_{d}_id.png").exists():
            img = ladder_view(raw, json.loads((raw / "meta.json").read_text(encoding="utf-8")), rung, d)[0]
        if img is None:
            m = np.asarray(Image.open(CAMERAS / f"{cam['name']}_mask_{d}.png").convert("L")) > 127
            img = np.zeros((SIZE, SIZE, 4), np.uint8)
            img[m] = (150, 150, 150, 255)
        frames[d] = [np.asarray(img)]
    return _Ref(f"the picked render of {model}", frames)


def cmd_check(a):
    cam = load_camera(a.camera)
    cam.setdefault("name", a.camera)
    body = load_body(a.body or a.ours.split(":")[-1].split("@")[0])["body"]
    look = cs.load_look(a.ours)
    ref = ladder_ref(cam) if str(cam["from"]).startswith("ladder:") else cs.load_look(cam["from"])
    res = {d: check_view(look.frames[d], ref.frames[d], body, cam["views"][d], d, a.effort) for d in "EW"}
    lines = [f"Camera check: {look.label} (standing frame) against camera '{cam['name']}' with body "
             f"'{a.body or look.label}'. Information for the artist, never a pass mark."]
    lines += ["  " + t for t in check_lines(look.label, cam, res, ref.label)]
    lines.append("  south and north follow from east and west by the diagonal turn; check those with construct.py compare")
    out = cs.guard_out(OUT_BASE / f"check_{look.label}_{cam['name']}")
    out.mkdir(parents=True, exist_ok=True)
    cells = []
    for d in "EW":
        r = res[d]["through_camera"]
        m = render(body, r["pose"], r["camera"], d)[0]
        base = np.array(cs._on_grey(look.frames[d][0], 1)).copy()
        base[_outline(m)] = (255, 40, 200)
        cells.append(Image.fromarray(base).resize((SIZE * 5, SIZE * 5), Image.NEAREST))
    sheet = Image.new("RGB", (2 * (SIZE * 5 + 6) + 6, SIZE * 5 + 12), (40, 40, 40))
    for i, c in enumerate(cells):
        sheet.paste(c, (6 + i * (SIZE * 5 + 6), 6))
    sheet.save(out / "check.png")
    text = "\n".join(lines)
    (out / "check.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"wrote {out / 'check.png'} (pink = the underlay through the camera) and check.txt")
    return res


# ================================================================ the camera ladder (Jay, 2026-12-09: "we need to take a different
# approach with creating mounts ... it looks like its drawn from a slight more of a top down view, but the side view is
# still too dominate"): grey renders of a real 3D model through a ladder of cameras, so the camera is picked by eye
# from renders before anything is drawn.
LADDER = [{"rung": "A", "kind": "tilt", "elevation": 35}, {"rung": "B", "kind": "tilt", "elevation": 45},
          {"rung": "C", "kind": "tilt", "elevation": 55}, {"rung": "D", "kind": "tilt", "elevation": 65},
          {"rung": "E", "kind": "tilt", "elevation": 75}, {"rung": "F", "kind": "oblique", "shear": 0.5},
          {"rung": "G", "kind": "oblique", "shear": 0.71}, {"rung": "H", "kind": "oblique", "shear": 1.0}]
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
LIGHT = np.array([-0.25, 0.25, 0.93]) / np.linalg.norm([-0.25, 0.25, 0.93])     # from above, a little north-west
LEG_WORDS = ("leg", "paw", "sock", "bar")
HEAD_WORDS = ("head", "snout", "nose", "ear", "eye", "jaw", "muzzle", "rim", "glint", "line")


def _group(part):
    if any(w in part for w in LEG_WORDS):
        return "leg_far" if "far" in part else "leg_near"
    if any(w in part for w in HEAD_WORDS):
        return "head"
    if "mane" in part or "forelock" in part:
        return "mane"
    if "tail" in part or "strand" in part:
        return "tail"
    return "body"


def _srgb_to_lin(a):
    a = a.astype(np.float64) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def ladder_view(raw, meta, rung, d):
    """One rung and direction at game size: (grey RGBA with a 1 px outline and lines between body, legs and head,
    group map, top-surface mask), placed against the bottom-right of the 64 canvas like the pipeline's creatures."""
    ss = meta["supersample"]
    idp = np.array(Image.open(raw / f"{rung}_{d}_id.png"))
    nrm = np.array(Image.open(raw / f"{rung}_{d}_normal.png"))
    ids = np.rint(_srgb_to_lin(idp[..., 0]) * 255 / 8).astype(int)
    alpha = idp[..., 3] > 127
    n = idp.shape[0] // ss
    cover = alpha[:n * ss, :n * ss].reshape(n, ss, n, ss).mean(axis=(1, 3)) >= 0.5
    blk = np.where(alpha, ids, -1)[:n * ss, :n * ss].reshape(n, ss, n, ss).transpose(0, 2, 1, 3).reshape(n, n, -1)
    part = np.full((n, n), -1)
    for y, x in zip(*np.nonzero(cover)):
        v = blk[y, x][blk[y, x] >= 0]
        part[y, x] = np.bincount(v).argmax() if len(v) else 0
    nv = _srgb_to_lin(nrm[..., :3]) * 2 - 1
    nv = nv[:n * ss, :n * ss].reshape(n, ss, n, ss, 3).mean(axis=(1, 3))
    M = np.array(meta["rungs"][rung]["linear"], float)
    n0 = nv @ M                                      # undo the rung's slant: original normal ~ M^T n
    n0 /= np.linalg.norm(n0, axis=-1, keepdims=True) + 1e-9
    parts = meta["parts"]
    groups = np.full((n, n), "", dtype=object)
    for y, x in zip(*np.nonzero(cover)):
        groups[y, x] = _group(parts[part[y, x]] if 0 <= part[y, x] < len(parts) else "body")
    ys, xs = np.nonzero(cover)
    oy, ox = (SIZE - 2) - ys.max(), (SIZE - 2) - xs.max()
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    grp = np.full((SIZE, SIZE), "", dtype=object)
    top = np.zeros((SIZE, SIZE), bool)
    lit = np.clip(n0 @ LIGHT, 0, 1)
    for y, x in zip(ys, xs):
        Y, X = y + oy, x + ox
        if 0 <= Y < SIZE and 0 <= X < SIZE:
            g = groups[y, x]
            base = 0.30 + 0.58 * lit[y, x] - (0.08 if g == "leg_far" else 0.0)
            v = int(np.clip(base, 0, 1) * 255)
            img[Y, X] = (v, v, v, 255)
            grp[Y, X] = g
            top[Y, X] = n0[y, x, 2] > 0.55
    fig = img[..., 3] > 0
    edge = fig & ~cs.erode(fig, 1)
    for dy, dx in ((0, 1), (1, 0)):
        nb = np.roll(np.roll(grp, -dy, 0), -dx, 1)
        diff = fig & np.roll(np.roll(fig, -dy, 0), -dx, 1) & (nb != grp) & \
            ~(np.isin(grp, ["leg_near", "leg_far"]) & np.isin(nb, ["leg_near", "leg_far"]) & False)
        edge |= diff
    img[edge] = (35, 35, 35, 255)
    return img, grp, top


def ladder_measures(img, grp, top, facing):
    fig = img[..., 3] > 0
    total = max(int(fig.sum()), 1)
    out = {"top_share": round(float(top.sum() / total), 3), "free_leg": round(leg_cues(img, facing)[1], 3)}
    ys = np.nonzero(fig.any(1))[0]
    H = ys.max() - ys.min() + 1
    legs, lens = 0, []
    for g in ("leg_near", "leg_far"):
        for n_, cy, cx in cs.components(grp == g):
            h = cy.max() - cy.min() + 1
            if h >= max(4, 0.08 * H):
                legs += 1
                lens.append(h / H)
    out["legs_seen"] = legs
    out["pixels"] = total
    ys_, xs_ = np.nonzero(fig)
    out["w"], out["h"] = int(xs_.max() - xs_.min() + 1), int(ys_.max() - ys_.min() + 1)
    out["leg_seen_len"] = round(float(np.median(lens)), 3) if lens else 0.0
    return out


def run_ladder_renders(model, raw, rungs=None, body=None):
    import subprocess
    raw.mkdir(parents=True, exist_ok=True)
    (raw / "rungs.json").write_text(json.dumps(rungs or LADDER), encoding="utf-8")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "ladder_render.py"), "--", model,
                        str(raw), str(raw / "rungs.json"), str(body) if body else ""], capture_output=True, text=True)
    if r.returncode or not (raw / "meta.json").exists():
        raise SystemExit("the Blender render failed:\n" + (r.stdout[-2000:] + r.stderr[-2000:]))
    return json.loads((raw / "meta.json").read_text(encoding="utf-8"))


def best_overlap(a, b, reach=6):
    """Outline overlap of two masks, the best over small shifts (placements differ by a pixel or two)."""
    best = 0.0
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            sh = np.roll(np.roll(b, dy, 0), dx, 1)
            u = (a | sh).sum()
            if u:
                best = max(best, float((a & sh).sum() / u))
    return best


def rung_label(r):
    return (f"{r['rung']}: tilted camera, {r['elevation']} deg down" if r["kind"] == "tilt"
            else f"{r['rung']}: Tibia's oblique, height leans {r['shear']:g}")


def ladder_sheet(model, views, measures, refs, path, rungs=None, zoom=4):
    font = cs._font(12)
    cell = SIZE * zoom
    rungs = rungs or LADDER
    ncol = max(len(rungs), 4)
    W_ = 10 + ncol * (cell + 10)
    head_h = 44 + cell + 34
    rows_h = 2 * (cell + 40) + 40
    sheet = Image.new("RGB", (max(W_, 4 * (cell + 10) + 10 + 520), head_h + rows_h + 40), BG_SHEET)
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 6), f"Camera ladder for {model}: Tibia's horses at the top, our model through each camera below "
                     f"(same scale, standing, ground at the bottom-right of the 64 canvas). Pick a letter.",
            fill=(20, 20, 20), font=font)
    x = 10
    for label, look, m in refs:
        for d in "ES":
            dr.text((x, 26), f"{label} facing {d}", fill=(20, 20, 20), font=font)
            sheet.paste(cs._on_grey(look.frames[d][0], zoom), (x, 44))
            dr.text((x, 44 + cell + 2), f"free leg {m[d]['free_leg']:.2f}", fill=(20, 20, 20), font=font)
            x += cell + 10
    dr.text((x + 6, 44), "Tibia: top vs side cannot be read from a hand-drawn coat\n(no surface directions); compare "
                         "the shapes by eye.\nFree leg = share of the height shown as leg\nbelow the body mass "
                         "(drawn lines as gaps).", fill=(20, 20, 20), font=font)
    y0 = head_h
    for i, r in enumerate(rungs):
        x = 10 + i * (cell + 10)
        dr.text((x, y0), rung_label(r), fill=(20, 20, 20), font=font)
        for j, d in enumerate("ES"):
            sheet.paste(cs._on_grey(views[(r["rung"], d)][0], zoom), (x, y0 + 18 + j * (cell + 40)))
            m = measures[(r["rung"], d)]
            dr.text((x, y0 + 18 + j * (cell + 40) + cell + 2),
                    f"{d}: top {m['top_share']:.0%}  free leg {m['free_leg']:.2f}  legs seen {m['legs_seen']}" + chr(10)
                    + "   outline vs " + ", ".join(f"{k} {v:.0%}" for k, v in m.get("match", {}).items())
                    + (f"  S = E turned {m['diag']:.0%}" if "diag" in m else ""),
                    fill=(20, 20, 20), font=font)
    sheet.save(path)


BG_SHEET = (196, 194, 188)


def cmd_ladder(a):
    raw = cs.guard_out(OUT_BASE / "ladder" / a.model / "raw")
    if a.pick:
        return ladder_pick(a, raw)
    if a.pick_turn:
        return turn_pick(a, raw)
    if a.turns_of:
        return cmd_turns(a, raw)
    rungs = [r for r in LADDER if not a.rungs or r["rung"] in a.rungs.upper().split(",")]
    meta = run_ladder_renders(a.model, raw, rungs, a.body_settings)
    views, measures = {}, {}
    for r in rungs:
        for d in "NESW":
            v = ladder_view(raw, meta, r["rung"], d)
            views[(r["rung"], d)] = v
            measures[(r["rung"], d)] = ladder_measures(*v, d if d in "EW" else "E")
    refs = []
    for spec in a.ref.split(","):
        look = cs.load_look(spec)
        refs.append((look.label, look, {d: {"free_leg": round(free_leg(look.frames[d], d if d in "EW" else "E"), 3)}
                                        for d in "ES"}))
    for r in rungs:
        e = views[(r["rung"], "E")][0][..., 3] > 0
        s_ = views[(r["rung"], "S")][0][..., 3] > 0
        measures[(r["rung"], "S")]["diag"] = round(best_overlap(s_, e.T), 3)
        for d in "ES":
            m = views[(r["rung"], d)][0][..., 3] > 0
            measures[(r["rung"], d)]["match"] = {lab.replace("tibia_", ""): round(best_overlap(m, look.frames[d][0][..., 3] > 0), 3)
                                                for lab, look, _m in refs}
    out = cs.guard_out(OUT_BASE / "ladder" / a.model)
    sheet = out / "ladder_sheet.png"
    ladder_sheet(a.model, views, measures, refs, sheet, rungs)
    report = {"model": a.model, "rungs": rungs, "body_settings": meta.get("body"),
              "measures": {f"{k[0]}_{k[1]}": v for k, v in measures.items()},
              "tibia": {lab: m for lab, _l, m in refs}}
    (out / "ladder.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    for r in rungs:
        me, ms = measures[(r["rung"], "E")], measures[(r["rung"], "S")]
        print(f"{rung_label(r)}: E top {me['top_share']:.0%}, free leg {me['free_leg']:.2f}, legs seen "
              f"{me['legs_seen']}, outline {me['match']} | S top {ms['top_share']:.0%}, free leg {ms['free_leg']:.2f}, "
              f"legs seen {ms['legs_seen']}, outline {ms['match']}, S = E turned {ms['diag']:.0%}")
    for lab, _l, m in refs:
        print(f"{lab}: free leg E {m['E']['free_leg']:.2f}, S {m['S']['free_leg']:.2f}")
    print(f"wrote {sheet} (holds Tibia's pixels: local only)")
    return report


# ---------------------------------------------------------------- the turn ladder (Jay, 2026-12-11, on the picked tilt:
# "i think the lift on the camera is right but it needs to shift a little now. you can see 3 legs in the tibian horse
# and only 2 on ours"): the picked rung's tilt kept exactly, the creature turned about the upright axis in steps, and
# at chosen turns a stance with the far feet set forward or back so a far leg is not hidden behind a near one.
TURN_LETTERS = "JKLMNPQRTUVXYZ"                       # not A to H (the camera ladder's rungs)


def turn_rungs(base, turns, stances=()):
    """The turn ladder's rungs: the base rung at each turn (degrees, positive = the head toward the viewer), then
    each stance (turn, fore stagger, hind stagger in strides). Rendered facing east only."""
    out = []
    todo = [(float(t), None) for t in turns] + [(float(t), [float(f), float(h)]) for t, f, h in stances]
    if len(todo) > len(TURN_LETTERS):
        raise SystemExit(f"at most {len(TURN_LETTERS)} steps on one turn sheet")
    for letter, (t, stag) in zip(TURN_LETTERS, todo):
        r = dict(base, rung=letter, like=base["rung"], turn=t, dirs=["E"])
        if stag:
            r["stagger"] = stag
        out.append(r)
    return out


def parse_stances(text):
    """'20:0.5,-0.5 10:-0.5,0.5' -> [(20, 0.5, -0.5), (10, -0.5, 0.5)] (turn: far fore, far hind, in strides)."""
    out = []
    for it in (text or "").replace(";", " ").split():
        t, _, fh = it.partition(":")
        f, _, h = fh.partition(",")
        out.append((float(t), float(f), float(h or f)))
    return out


def turn_label(r):
    t = r.get("turn", 0.0)
    way = "square on" if not t else ("head toward us" if t > 0 else "head away from us")
    lab = f"{r['rung']}: turned {t:+g} deg ({way})"
    if r.get("stagger"):
        f, h = r["stagger"]
        lab += f"\nfar fore foot {f:+g} stride, far hind foot {h:+g}"
    return lab


def legs_showing(grp):
    """How many legs show at game size, and how many of them are far legs."""
    feet = feet_of(grp, "E")
    return len(feet), sum(1 for f in feet if f["side"] == "far")


def turn_sheet(model, base, rungs, views, path, ref="tibia:435", zoom=4):
    font = cs._font(12)
    cell = SIZE * zoom
    ncol = 4
    nrow = (len(rungs) + ncol - 1) // ncol
    cw, ch = cell + SIZE + 22, cell + 60
    sheet = Image.new("RGB", (max(10 + ncol * cw, 900), 34 + cell + 30 + nrow * ch + 10), BG_SHEET)
    dr = ImageDraw.Draw(sheet)
    dr.text((10, 6), f"Turn ladder for {model}: the picked tilt ({rung_label(base)}) kept, the pony turned about the "
                     f"upright axis. Large and at game size. Pick a letter.", fill=(20, 20, 20), font=font)
    look = cs.load_look(ref)
    sheet.paste(cs._on_grey(look.frames["E"][0], zoom), (10, 28))
    sheet.paste(cs._on_grey(look.frames["E"][0], 1), (10 + cell + 10, 28 + cell - SIZE))
    dr.text((10 + cell + SIZE + 24, 32), f"{look.label} facing east (standing): three legs show.\nBelow, the number "
            f"after each letter is how many legs show at game size\n(near legs + far legs).", fill=(20, 20, 20), font=font)
    y0 = 34 + cell + 30
    for i, r in enumerate(rungs):
        x, y = 10 + (i % ncol) * cw, y0 + (i // ncol) * ch
        img, grp, _top = views[r["rung"]]
        n, far = legs_showing(grp)
        lab = turn_label(r)
        dr.text((x, y), lab + ("" if chr(10) in lab else chr(10)) + f"\nlegs showing: {n} ({n - far} near + {far} far)",
                fill=(20, 20, 20), font=font)
        sheet.paste(cs._on_grey(img, zoom), (x, y + 46))
        sheet.paste(cs._on_grey(img, 1), (x + cell + 6, y + 46 + cell - SIZE))
    sheet.save(path)


def cmd_turns(a, raw):
    """Render the turn ladder of one rung and write its sheet (turn_sheet.png) and turn.json."""
    base = next((r for r in LADDER if r["rung"] == a.turns_of.upper()), None)
    if base is None:
        raise SystemExit(f"no rung {a.turns_of} on the camera ladder")
    rungs = turn_rungs(base, [float(t) for t in a.turns.split(",")], parse_stances(a.stances))
    traw = cs.guard_out(raw.parent / "raw_turn")
    meta = run_ladder_renders(a.model, traw, rungs, a.body_settings)
    views = {r["rung"]: ladder_view(traw, meta, r["rung"], "E") for r in rungs}
    out = cs.guard_out(OUT_BASE / "ladder" / a.model)
    turn_sheet(a.model, base, rungs, views, out / "turn_sheet.png", a.ref.split(",")[0])
    rep = {"model": a.model, "base": base, "body_settings": str(a.body_settings or ""), "rungs": []}
    for r in rungs:
        img, grp, top = views[r["rung"]]
        n, far = legs_showing(grp)
        m = ladder_measures(img, grp, top, "E")
        rep["rungs"].append(dict(r, legs=n, far_legs=far, top_share=m["top_share"], w=m["w"], h=m["h"]))
        print(f"{turn_label(r)}: legs showing {n} ({far} far), top {m['top_share']:.0%}, {m['w']} x {m['h']} px")
    (out / "turn.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(f"wrote {out / 'turn_sheet.png'} (holds Tibia's pixels: local only)")
    return rep


def turn_pick(a, raw):
    """Save a picked turn in the camera file next to the tilt, render that rung again with it (so its masks, feet and
    every tool that reads the rung's renders, partmatch bake included, get the turned creature), and rewrite the
    east and west masks."""
    out = OUT_BASE / "ladder" / a.model
    tj = out / "turn.json"
    if not tj.exists():
        raise SystemExit(f"run the turn ladder first: camera.py ladder {a.model} --turns-of <rung>")
    rep = json.loads(tj.read_text(encoding="utf-8"))
    r = next((x for x in rep["rungs"] if x["rung"] == a.pick_turn.upper()), None)
    if r is None:
        raise SystemExit(f"no step {a.pick_turn} on the turn sheet ({', '.join(x['rung'] for x in rep['rungs'])})")
    base = dict(rep["base"], turn=r["turn"], dirs=["E", "W"])
    if r.get("stagger"):
        base["stagger"] = r["stagger"]
    old_meta = json.loads((raw / "meta.json").read_text(encoding="utf-8")) if (raw / "meta.json").exists() else None
    meta = run_ladder_renders(a.model, raw, [base], a.body_settings or rep.get("body_settings") or None)
    if old_meta:                                    # the other rungs' renders are still there: keep them listed
        meta["rungs"] = dict(old_meta.get("rungs", {}), **meta["rungs"])
        (raw / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    save_turn(a.name, base, {d: ladder_view(raw, meta, base["rung"], d) for d in "EW"}, a.note, meta.get("body"))
    print(f"camera '{a.name}': rung {base['rung']} turned {r['turn']:+g} deg"
          + (f", far feet {r['stagger']}" if r.get("stagger") else "") + "; east and west masks rewritten")


def save_turn(name, rung, views, note=None, body_settings=None):
    """The camera file's east and west views get the turn (and the far-foot stagger); their masks and feet follow."""
    p = CAMERAS / f"{name}.json"
    cam = json.loads(p.read_text(encoding="utf-8"))
    import datetime
    for d, (img, grp, _t) in views.items():
        Image.fromarray(((img[..., 3] > 0) * 255).astype(np.uint8)).save(CAMERAS / f"{name}_mask_{d}.png")
        cam.setdefault("feet", {})[d] = feet_of(grp, d)
        v = cam["views"][d]
        v["turn"] = float(rung.get("turn", 0.0))
        v["stagger"] = rung.get("stagger")
    if body_settings:                                  # the body the masks were rendered with, kept beside them
        cam["body_settings"] = body_settings
    cam["turn"] = {"degrees": float(rung.get("turn", 0.0)), "stagger": rung.get("stagger"), "rung": rung["rung"],
                   "note": note or "", "picked": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                   "how": "positive = the head toward the viewer in the east and west views; south and north are not turned"}
    p.write_text(json.dumps(cam, indent=1) + chr(10), encoding="utf-8")
    return cam


def parse_picks(pick):
    """'C' (one rung: east and west from it, south and north as east and west turned about the diagonal) or
    'E=C S=G' (a rung per facing: west follows east's, north follows south's, unless given)."""
    items = pick if isinstance(pick, list) else str(pick).split()
    if len(items) == 1 and "=" not in items[0]:
        return {"E": items[0].upper(), "W": items[0].upper(), "S": None, "N": None}
    got = {}
    for it in items:
        d, _, rg = it.partition("=")
        got[d.strip().upper()] = rg.strip().upper()
    if "E" not in got or "S" not in got:
        raise SystemExit("give a rung for east and for south, e.g. --pick E=C S=G")
    return {"E": got["E"], "W": got.get("W", got["E"]), "S": got["S"], "N": got.get("N", got["S"])}


def feet_of(grp, facing):
    """Where each visible hoof lands: the lowest pixel row of every leg piece (near and far), as (x, y) on the canvas."""
    out = []
    for g in ("leg_near", "leg_far"):
        for n_, cy, cx in cs.components(grp == g):
            if n_ < 6:
                continue
            low = cy.max()
            xs_ = cx[cy >= low - 1]
            out.append({"side": g.replace("leg_", ""), "x": int(round(xs_.mean())), "y": int(low)})
    return sorted(out, key=lambda f: (f["side"], f["x"]))


def ladder_pick(a, raw):
    """Save the picked rung(s) as the kind's camera and the standing renders as silhouette masks."""
    meta_p = raw / "meta.json"
    if not meta_p.exists():
        raise SystemExit(f"run the ladder first: camera.py ladder {a.model}")
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    picks = parse_picks(a.pick)
    for d, rg in picks.items():
        if rg and rg not in meta["rungs"]:
            raise SystemExit(f"rung {rg} was not rendered (rendered: {', '.join(meta['rungs'])}); run the ladder with it")
    name = a.name
    p = CAMERAS / f"{name}.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    masks, feet, rendered = {}, {}, {}
    for d in "NESW":
        rg = picks[d]
        if rg is None:
            continue
        img, grp, _t = ladder_view(raw, meta, rg, d)
        masks[d] = img[..., 3] > 0
        feet[d] = feet_of(grp, d)
        rendered[d] = img
    if picks["S"] is None:                          # one rung: south and north by the diagonal turn
        masks["S"], masks["N"] = masks["E"].T.copy(), masks["W"].T.copy()
    CAMERAS.mkdir(parents=True, exist_ok=True)
    for d, m in masks.items():
        Image.fromarray((m * 255).astype(np.uint8)).save(CAMERAS / f"{name}_mask_{d}.png")
    views = {}
    for d in "NESW":
        rg = picks[d] or picks["E" if d in "ES" else "W"]
        r = next(x for x in LADDER if x["rung"] == rg)
        v = dict(old.get("views", {}).get(d if d in "EW" else ("E" if d == "S" else "W"), {}))
        if r["kind"] == "tilt":
            v.update({"kind": "tilt", "azimuth": 0.0, "elevation": float(r["elevation"]), "shear": 0.0})
        else:
            v.update({"kind": "oblique", "azimuth": 0.0, "elevation": 90.0, "shear": float(r["shear"])})
        for k_, dv in (("scale", 40.0), ("cx", 40.0), ("ground", 60.0)):
            v.setdefault(k_, dv)
        v["rung"] = rg
        v["rung_label"] = rung_label(r)
        views[d] = v
    import datetime
    prev = {k: old[k] for k in ("from", "picked_rung", "picks", "tilt_verdict", "views", "note") if k in old}
    new = {"name": name, "from": f"ladder:{a.model}", "picks": picks, "frame": 0,
           "note": a.note or "", "picked": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
           "how": ("picked by eye from the camera ladder's grey renders; numbers only. Masks: "
                   f"{name}_mask_<D>.png, the standing render of {a.model}"
                   + (" with the ladder body settings" if meta.get("body") else "")
                   + ("; south and north from their own rung (not east and west turned)" if picks["S"] else
                      "; south and north as east and west turned about the diagonal")),
           "body_settings": meta.get("body") or None, "feet": feet, "tilt_settled": True, "views": views,
           "body": old.get("body"), "previous": prev}
    p.write_text(json.dumps(new, indent=1) + chr(10), encoding="utf-8")
    print(f"camera '{name}': " + ", ".join(f"{d} {picks[d] or 'turned'}" for d in "ESWN")
          + f"; masks {CAMERAS / (name + '_mask_E.png')} (and S, W, N)")
    if getattr(a, "sheet", True) and rendered:
        picked_sheet(a.model, rendered, masks, feet, picks, OUT_BASE / "ladder" / a.model / "picked_sheet.png",
                     a.ref.split(",")[0] if getattr(a, "ref", None) else "tibia:435")
    return new


def picked_sheet(model, rendered, masks, feet, picks, path, ref="tibia:435", zoom=4):
    """Tibia's look in four directions on top; our four grey renders beneath, the masks as outlines, feet marked."""
    path = cs.guard_out(path)
    font = cs._font(12)
    look = cs.load_look(ref)
    cell = SIZE * zoom
    sheet = Image.new("RGB", (4 * (cell + 12) + 12, 2 * (cell + 30) + 210), BG_SHEET)
    dr = ImageDraw.Draw(sheet)
    dr.text((12, 6), f"The mount camera picked by Jay: {model} through " + ", ".join(
        f"{d} rung {picks[d] or 'turned'}" for d in "ESWN") + f"; {look.label} on top (frame 0, a stride)",
            fill=(20, 20, 20), font=font)
    for i, d in enumerate("ESWN"):
        x = 12 + i * (cell + 12)
        dr.text((x, 22), f"{look.label} facing {d}", fill=(20, 20, 20), font=font)
        sheet.paste(cs._on_grey(look.frames[d][0], zoom), (x, 38))
        y = 38 + cell + 20
        dr.text((x, y - 16), f"ours facing {d} (rung {picks[d] or 'E/W turned'}), mask in cyan, hooves red",
                fill=(20, 20, 20), font=font)
        base = cs._on_grey(rendered[d] if d in rendered else (rendered["E" if d == "S" else "W"].transpose(1, 0, 2)), zoom)
        bd = ImageDraw.Draw(base)
        m = masks[d]
        edge = cs.dilate(m, 1) & ~m
        for yy, xx in zip(*np.nonzero(edge)):
            bd.rectangle([xx * zoom, yy * zoom, xx * zoom + zoom - 1, yy * zoom + zoom - 1], outline=(0, 190, 255))
        for f in feet.get(d, []):
            cx_, cy_ = f["x"] * zoom + zoom // 2, f["y"] * zoom + zoom // 2
            col = (230, 30, 30) if f["side"] == "near" else (150, 20, 20)
            bd.ellipse([cx_ - 5, cy_ - 5, cx_ + 5, cy_ + 5], outline=col, width=2)
        sheet.paste(base, (x, y))
        lines = [f"{d} hooves (x, y):"] + [f"  {f['side']} {f['x']},{f['y']}" for f in feet.get(d, [])]
        dr.text((x, y + cell + 6), chr(10).join(lines), fill=(20, 20, 20), font=font)
    sheet.save(path)
    print(f"wrote {path} (holds Tibia's pixels: local only)")


# ---------------------------------------------------------------- self-test (made-up figures only)
def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))
    b = {"depth": 0.5, "height": 0.85, "neck_angle": 55, "neck_len": 0.45, "neck_girth": 0.13, "head_len": 0.32,
         "head_angle": -50, "head_girth": 0.10, "leg_girth": 0.06, "tail_angle": -60, "tail_len": 0.35, "tail_girth": 0.06}
    pose = {"swing_nf": 12, "swing_ff": -8, "swing_nh": -10, "swing_fh": 6}
    cam = {"azimuth": 15, "elevation": 25, "shear": 0.1, "scale": 30, "cx": 30, "ground": 56}
    m, pmap, j = render(b, pose, cam, "E")
    check(m.sum() > 300 and set(np.unique(pmap)) >= {1, 2, 3, 5, 7}, "a block figure renders with its parts", int(m.sum()))
    level = dict(cam, elevation=0, azimuth=0, shear=0)
    ff0 = far_feet(b, pose, level, "E")
    ff1 = far_feet(b, pose, dict(level, elevation=30), "E")
    check(all(abs(u) < 0.01 for _l, u in ff0) and all(u > 1 for _l, u in ff1),
          "a level camera puts the far feet on the near feet's line; looking down lifts them", (ff0, ff1))
    ff2 = far_feet(b, pose, dict(level, azimuth=20), "E")
    check(all(l < -0.5 for l, _u in ff2), "a camera round toward the front moves the far feet right (behind the chest)", ff2)
    fit = fit_view(m, "E", effort=0.6, fixed_body=b)
    check(fit["iou"] >= 0.85, "a known figure is fitted back by its outline", fit["iou"])
    check(abs(fit["camera"]["elevation"] - 25) <= 10 and abs(fit["camera"]["azimuth"] - 15) <= 12,
          "the camera's tilt and turn come back near the truth", {k: round(v, 1) for k, v in fit["camera"].items()})
    camj = {"name": "toy", "frame": 0, "views": {"E": cam, "W": dict(cam, azimuth=-15)}}
    fr = block_frames({"body": b}, camj, {})
    check(np.array_equal(fr["S"], fr["E"].transpose(1, 0, 2)) and np.array_equal(fr["N"], fr["W"].transpose(1, 0, 2)),
          "south and north underlays are east and west turned about the diagonal")
    check((fr["E"][..., 3] > 0).sum() > 200, "the underlay is drawn on the 64 canvas")
    # check's measures: a back line tipped 10 px over 30, a rump twice the chest's height
    mk = np.zeros((64, 64), bool)
    for x in range(10, 50):
        mk[30 - (x - 10) // 3:50, x] = True
    check(_back_slope(mk, "E") > 10, "a back line rising to the front is measured as front higher", _back_slope(mk, "E"))
    mk2 = np.zeros((64, 64), bool)
    mk2[20:50, 10:25] = True
    mk2[35:50, 25:50] = True
    check(_rear_front(mk2, "E") > 1.5, "a rump taller than the chest is measured", _rear_front(mk2, "E"))
    # free leg: a side view with a belly line shows its legs in full; a barrel that runs on into the leg tops shows less
    def legs_toy(belly_line):
        im = np.zeros((64, 64, 4), np.uint8)
        im[20:38, 10:54] = (150, 110, 60, 255)               # barrel
        for x in (14, 22, 42, 48):
            im[38:58, x:x + 4] = (150, 110, 60, 255)         # legs
        if not belly_line:
            im[38:46, 12:52] = (150, 110, 60, 255)           # the barrel covers the leg tops
        m = im[..., 3] > 0
        im[m & ~cs.erode(m, 1)] = (20, 14, 10, 255)
        if belly_line:
            im[37, 10:54] = (20, 14, 10, 255)
        return im
    side, top = leg_cues(legs_toy(True))[1], leg_cues(legs_toy(False))[1]
    check(side > top + 0.15, "a belly line over four full legs shows more free leg than a barrel over the leg tops",
          (round(side, 2), round(top, 2)))
    # the camera ladder, on made-up render passes (no Blender needed): a box body lit from above, two legs
    def lin2srgb(v):
        v = np.clip(v, 0, 1)
        return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)
    global CAMERAS
    keep = CAMERAS
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw"
        raw.mkdir()
        parts = ["none", "body", "leg_near"]
        for d in "NESW":
            idp = np.zeros((512, 512, 4), np.uint8)
            nrm = np.zeros((512, 512, 4), np.uint8)
            def put(y0, y1, x0, x1, pid, n):
                idp[y0:y1, x0:x1, 0] = np.uint8(np.round(lin2srgb(pid * 8 / 255) * 255))
                idp[y0:y1, x0:x1, 3] = 255
                nrm[y0:y1, x0:x1, :3] = np.uint8(np.round(lin2srgb((np.array(n) + 1) / 2) * 255))
                nrm[y0:y1, x0:x1, 3] = 255
            put(200, 240, 160, 360, 1, (0, 0, 1))            # the back, facing up
            put(240, 300, 160, 360, 1, (0, -1, 0))           # the flank
            put(300, 400, 180, 210, 2, (0, -1, 0))           # legs
            put(300, 400, 310, 340, 2, (0, -1, 0))
            Image.fromarray(idp).save(raw / f"A_{d}_id.png")
            Image.fromarray(nrm).save(raw / f"A_{d}_normal.png")
        meta = {"parts": parts, "supersample": 4, "rungs": {"A": {"rung": "A", "kind": "tilt", "elevation": 35,
                                                                  "linear": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}}}
        (raw / "meta.json").write_text(json.dumps(meta))
        img, grp, top = ladder_view(raw, meta, "A", "E")
        m = ladder_measures(img, grp, top, "E")
        check(0.15 < m["top_share"] < 0.45 and m["legs_seen"] == 2,
              "a rung's top surface and legs are measured from its passes", m)
        check(img[..., 3].any() and (np.nonzero(img[..., 3])[0].max() == SIZE - 2),
              "a rung stands on the canvas's bottom edge like the pipeline's creatures")
        CAMERAS = Path(tmp) / "cameras"

        class A_:
            pick, model, name, note, sheet = "A", "toy", "toycam", "test", False
        ladder_pick(A_, raw)
        mE = np.array(Image.open(CAMERAS / "toycam_mask_E.png")) > 0
        mS = np.array(Image.open(CAMERAS / "toycam_mask_S.png")) > 0
        cj = json.loads((CAMERAS / "toycam.json").read_text())
        check(np.array_equal(mS, mE.T) and cj["picks"]["E"] == "A" and cj["views"]["E"]["elevation"] == 35,
              "picking a rung saves the camera and its masks, south = east turned", cj["picks"])
        check(parse_picks(["E=C", "S=G"]) == {"E": "C", "W": "C", "S": "G", "N": "G"},
              "a rung per facing: west follows east, north follows south")
        # the turn ladder (no Blender): its rungs, labels, leg count and the saved turn
        tr = turn_rungs({"rung": "C", "kind": "tilt", "elevation": 55}, [-10, 0, 10], parse_stances("10:0.5,-0.5"))
        check([r["rung"] for r in tr] == list("JKLM") and tr[0]["turn"] == -10 and tr[3]["stagger"] == [0.5, -0.5]
              and all(r["elevation"] == 55 and r["like"] == "C" and r["dirs"] == ["E"] for r in tr),
              "the turn ladder keeps the rung's tilt and letters its steps")
        check("head toward us" in turn_label(tr[2]) and "head away" in turn_label(tr[0]) and "far fore foot +0.5" in turn_label(tr[3]),
              "a turn step says which way the head goes and where the far feet stand")
        g2 = grp.copy()
        g2[40:60, 30:34] = "leg_far"
        check(legs_showing(grp) == (2, 0) and legs_showing(g2) == (3, 1), "legs showing at game size are counted, far ones apart")
        cj2 = save_turn("toycam", dict(tr[3], rung="A"), {"E": (img, g2, top)}, "test")
        mE2 = np.array(Image.open(CAMERAS / "toycam_mask_E.png")) > 0
        check(cj2["turn"]["degrees"] == 10 and cj2["views"]["E"]["turn"] == 10 and cj2["views"]["E"]["elevation"] == 35
              and cj2["views"]["E"]["stagger"] == [0.5, -0.5] and len(cj2["feet"]["E"]) == 3 and mE2.any(),
              "a picked turn is saved next to the tilt, with its mask and feet")
        cj3 = save_turn("toycam", dict(tr[3], rung="A"), {"E": (img, g2, top), "W": (img, g2, top)}, "test", {"drop": 0.0})
        lr = ladder_ref(dict(cj3, name="toycam", **{"from": "ladder:no_such_model"}))
        check(cj3["body_settings"] == {"drop": 0.0} and (lr.frames["E"][0][..., 3] > 0).sum() == mE2.sum()
              and "picked render" in lr.label,
              "a ladder-built camera is checked against its picked render (its saved outline when the renders are gone)")
    CAMERAS = keep
    # the winged kind: wings raised add outline above the back, folded ones stay on the flank; two legs; a sail
    wb = dict(b, kind="winged", legs=4, pitch=0, wing_span=0.7, wing_raise=60, wing_sweep=20, wing_chord=0.35)
    up = render(wb, {}, cam, "E")[0]
    down = render(dict(wb, wing_raise=-25, wing_span=0.4), {}, cam, "E")[0]
    plain = render(b, {}, cam, "E")[0]
    top = lambda m: int(np.nonzero(m.any(1))[0].min())  # noqa: E731
    check(top(up) < top(plain) - 4 and abs(top(down) - top(plain)) <= 3,
          "raised wings rise above the back; folded wings stay on the flank", (top(up), top(down), top(plain)))
    _p2, j2 = figure(dict(wb, legs=2), {})
    check(sum(k.startswith("foot_") for k in j2) == 2 and sum(k.startswith("foot_") for k in figure(wb, {})[1]) == 4,
          "a winged body stands on four legs or on two")
    reared = render(dict(wb, pitch=45, wing_raise=-25, wing_span=0.4), {}, cam, "E")[0]
    check(top(reared) < top(down) - 3, "pitch rears the upper body about the hips", (top(reared), top(down)))
    sail = render(dict(wb, wing_raise=-25, wing_span=0.4, sail=0.5), {}, cam, "E")[0]
    check(top(sail) < top(down) - 3, "a sail raises the outline along the back", (top(sail), top(down)))
    fw = fit_view(up, "E", effort=0.6, fixed_body=wb)
    check(fw["iou"] >= 0.8, "a known winged figure is fitted back by its outline", fw["iou"])
    fq = fit_frames([up], "E", effort=0.5, seed=3)
    fk = fit_frames([up], "E", effort=0.5, seed=3, kind="winged")
    check(fk["iou"] > fq["iou"], "a winged outline is fitted better by the winged kind than the four-legged block",
          (fk["iou"], fq["iou"]))
    frw = block_frames({"body": dict(wb, legs=2)}, camj, {})
    check(np.array_equal(frw["S"], frw["E"].transpose(1, 0, 2)) and (frw["E"][..., 3] > 0).sum() > 200,
          "a two-legged winged underlay is drawn, south = east turned")
    try:
        cs.guard_out(ROOT / "art" / "x.png")
        check(False, "pictures outside .local are refused")
    except SystemExit:
        check(True, "pictures outside .local are refused")
    bad = results.count(False)
    print(f"camera selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fit")
    f.add_argument("look")
    f.add_argument("--body", default="quadruped", choices=["quadruped", "winged"])
    f.add_argument("--legs", type=int, default=4, choices=[2, 4], help="winged kind: four legs, or two hind legs")
    f.add_argument("--sail", action="store_true", help="winged kind: also fit a sail along the back and a frill")
    f.add_argument("--name")
    f.add_argument("--frames", default="0,3,7", help="frames fitted together (one camera and body, a pose each)")
    f.add_argument("--tilts", default="0,10,20,30,40,50,60", help="tilts tried (degrees looking down)")
    f.add_argument("--effort", type=float, default=1.0)
    f.set_defaults(fn=cmd_fit)
    b = sub.add_parser("block")
    b.add_argument("body")
    b.add_argument("--camera", required=True)
    b.add_argument("--pose", default="stand")
    b.add_argument("--beside")
    b.add_argument("--out-dir")
    b.set_defaults(fn=cmd_block)
    c = sub.add_parser("check")
    c.add_argument("ours")
    c.add_argument("--camera", required=True)
    c.add_argument("--body")
    c.add_argument("--effort", type=float, default=0.7)
    c.set_defaults(fn=cmd_check)
    ld = sub.add_parser("ladder")
    ld.add_argument("model", nargs="?", default="fell_pony", help="one of our 3D models in art/models/")
    ld.add_argument("--ref", default="tibia:435,tibia:392")
    ld.add_argument("--pick", nargs="+", help="a rung letter, or a rung per facing (E=C S=G): save the camera and its masks")
    ld.add_argument("--rungs", help="render only these rungs (e.g. C,G)")
    ld.add_argument("--body-settings", help="ladder-only body settings for the model (art/workbench/ladder/<name>.json)")
    ld.add_argument("--turns-of", help="the turn ladder: this rung's tilt kept, the creature turned in steps (turn_sheet.png)")
    ld.add_argument("--turns", default="-30,-20,-10,0,10,20,30", help="the turns tried, degrees (+ = head toward the viewer)")
    ld.add_argument("--stances", help="extra steps with the far feet moved: 'turn:fore,hind' in strides, e.g. '20:0.5,-0.5 20:-0.5,0.5'")
    ld.add_argument("--pick-turn", help="a letter from the turn sheet: save the turn in the camera and re-render its rung and masks")
    ld.add_argument("--name", default="horse", help="the camera's name (cameras/<name>.json)")
    ld.add_argument("--note", help="why this rung (kept in the camera file)")
    ld.set_defaults(fn=cmd_ladder)
    t = sub.add_parser("selftest")
    t.set_defaults(fn=lambda a: sys.exit(selftest()))
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
