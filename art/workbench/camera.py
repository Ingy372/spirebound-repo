#!/usr/bin/env python3
"""The camera tool: what Tibia's camera does for a kind of creature, in numbers, and what a body of our proportions
looks like through it (Jay, 2026-12-08, after four notes on the Fell Pony's camera: "the camera angle is wrong",
"still off", "it looks higher from tibias horse image", "still looks off compared to the other horse").
Design: docs/superpowers/specs/2026-12-08-sprite-studio-and-camera-tool-design.md, part 1.

  python art/workbench/camera.py fit tibia:435 --body quadruped [--name horse] [--frame 0] [--effort 1]
  python art/workbench/camera.py block <body> --camera horse [--pose stand|walk:<n>] [--beside tibia:435]
  python art/workbench/camera.py check ours:<name> --camera horse [--body <body>]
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
    parts["tail"] = _limb(tb, te, b["tail_girth"], 0.4)
    joints.update(neck_base=nb, poll=ne, muzzle=he, tail_root=tb)
    for key, x, side in LEGS:
        top = np.array([x, side * 0.32 * Wd, H - 0.25 * D])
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
    r, u = camera_axes(cam)
    ux, uy = p @ r, p @ u
    s = cam["scale"]
    sx = cam["cx"] + s * (ux - cam["shear"] * uy)
    sy = cam["ground"] - s * uy
    return sx, sy


def render(b, pose, cam, facing="E", size=SIZE):
    """Silhouette mask and a part map (0 none, 1 torso, 2 neck, 3 head, 4 tail, 5-8 legs) by depth order."""
    parts, joints = figure(b, pose)
    order = ["leg_ff", "leg_fh", "tail", "torso", "neck", "head", "leg_nh", "leg_nf"]
    ids = {"torso": 1, "neck": 2, "head": 3, "tail": 4, "leg_nf": 5, "leg_ff": 6, "leg_nh": 7, "leg_fh": 8}
    pmap = np.zeros((size, size), np.uint8)
    for name in order:
        sx, sy = project(parts[name], cam, facing)
        ix, iy = np.floor(sx).astype(int), np.floor(sy).astype(int)
        ok = (ix >= 0) & (ix < size) & (iy >= 0) & (iy < size)
        m = np.zeros((size, size), bool)
        m[iy[ok], ix[ok]] = True
        m = cs.erode(cs.dilate(m, 1), 1) | m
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


def fit_frames(targets, facing, effort=1.0, fixed_body=None, fixed_cam=None, seed=1, feet_up=None):
    """Fit one body (unless fixed) and one camera (keys in fixed_cam held) to several frames of the same view at
    once, each frame with its own leg pose: the camera then has to explain every frame, so it cannot bend to stand in
    for one frame's leg positions. feet_up: the measured rise of the far feet over the near feet (px); when given,
    the camera must also reproduce it (each px of difference costs as much as 4 % of outline overlap)."""
    from scipy.optimize import differential_evolution
    names, bounds = [], []
    for n, lo, hi in (BODY_PARAMS if fixed_body is None else []) + CAM_PARAMS:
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
        b = dict(fixed_body) if fixed_body else {k: d[k] for k, _l, _h in BODY_PARAMS}
        poses = [{k: d[f"{k}@{i}"] for k, _l, _h in POSE_PARAMS} for i in range(len(targets))]
        cam = {k: (fixed_cam[k] if fixed_cam and k in fixed_cam else d[k]) for k, _l, _h in CAM_PARAMS}
        return b, poses, cam

    def loss(x):
        b, poses, cam = split(x)
        v = 1.0 - float(np.mean([_iou(render(b, ps, cam, facing)[0], t) for ps, t in zip(poses, targets)]))
        if feet_up is not None:
            up = np.mean([u for _l, u in far_feet(b, poses[0], cam, facing)])
            v += 0.04 * abs(up - feet_up)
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


def far_feet(b, pose, cam, facing):
    """Where the far feet land on the screen against the near feet (same pair), in pixels: (left, up)."""
    _parts, j = figure(b, pose)
    out = []
    for near, far in (("nf", "ff"), ("nh", "fh")):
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
    masks = {d: [look.frames[d][i][..., 3] > 0 for i in frs] for d in "ESWN"}
    diag = {"S": all(np.array_equal(s_, e_.T) for s_, e_ in zip(masks["S"], masks["E"])),
            "N": all(np.array_equal(n_, w_.T) for n_, w_ in zip(masks["N"], masks["W"]))}
    summ = cs.study(look)["views"]
    feet = {d: summ[d]["summary"]["far_up"] for d in "EW"}
    pairs = {d: summ[d]["summary"]["feet_pairs"] for d in "EW"}
    print(f"fitting {look.label} frames {frs} (south = east turned: {diag['S']}, north = west turned: {diag['N']}); "
          f"far feet measured {feet['E']} px up facing E ({pairs['E']} pairs), {feet['W']} px facing W ({pairs['W']} pairs)")
    fe = fit_frames(masks["E"], "E", a.effort, seed=1, feet_up=feet["E"])
    print(f"  east: overlap {fe['iou']:.0%}", flush=True)
    fw = fit_frames(masks["W"], "W", a.effort, fixed_body=fe["body"], seed=2, feet_up=feet["W"])
    print(f"  west (same body, own camera): overlap {fw['iou']:.0%}", flush=True)
    ce = fe["camera"]
    one = {"azimuth": ce["azimuth"], "elevation": ce["elevation"], "shear": ce["shear"], "scale": ce["scale"]}
    f1 = fit_frames(masks["W"], "W", a.effort * 0.6, fixed_body=fe["body"], fixed_cam=one, seed=3)
    print(f"  west through east's camera turned round (one physical camera): overlap {f1['iou']:.0%}", flush=True)
    sweep = []
    for el in (5, 20, 35, 50):                          # what the outline alone says about the tilt
        fs = fit_frames(masks["E"], "E", a.effort * 0.5, fixed_body=fe["body"], fixed_cam={"elevation": el}, seed=4)
        sweep.append({"elevation": el, "overlap": fs["iou"],
                      "far_feet_up": round(float(np.mean([u for _l, u in far_feet(fe["body"], fs["poses"][0],
                                                                                   fs["camera"], "E")])), 1)})
        print(f"  east held at {el} deg down: overlap {fs['iou']:.0%}", flush=True)
    name = a.name or look.label
    views = {}
    for d, f in (("E", fe), ("W", fw)):
        c = f["camera"]
        views[d] = {"azimuth": round(c["azimuth"], 1), "elevation": round(c["elevation"], 1),
                    "shear": round(c["shear"], 3), "scale": round(c["scale"], 2), "cx": round(c["cx"], 1),
                    "ground": round(c["ground"], 1), "overlap": f["iou"], "overlap_per_frame": f["ious"],
                    "wrong_px": f["wrong_px"], "outline_px": f["target_px"],
                    "far_feet": far_feet(f["body"], f["pose"], c, d), "far_feet_measured_up": feet[d]}
    spread = max(v["overlap"] for v in sweep) - min(v["overlap"] for v in sweep)
    out = {"name": name, "from": a.look, "frame": fr, "frames": frs, "body_kind": a.body,
           "note": "numbers only; south = east turned about the diagonal, north = west turned (Tibia's rule)",
           "views": views, "S": {"from": "E", "turn": "diagonal", "exact_in_tibia": diag["S"]},
           "N": {"from": "W", "turn": "diagonal", "exact_in_tibia": diag["N"]},
           "one_camera": {"west_overlap": f1["iou"], "west_own_camera_overlap": fw["iou"],
                          "verdict": ("one physical camera fits both side views about as well as a camera each"
                                      if fw["iou"] - f1["iou"] < 0.04 else
                                      "one physical camera does NOT fit both side views: each side has its own camera")},
           "outline_sweep": sweep,
           "outline_pins_tilt": spread >= 0.04,
           "body": {k: round(v, 3) for k, v in fe["body"].items()}, "width_of_depth": WIDTH_OF_DEPTH,
           "pose": {d: {k: round(v, 1) for k, v in f["pose"].items()} for d, f in (("E", fe), ("W", fw))}}
    CAMERAS.mkdir(parents=True, exist_ok=True)
    (CAMERAS / f"{name}.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8")
    pic = cs.guard_out(OUT_BASE / f"fit_{name}.png")
    pic.parent.mkdir(parents=True, exist_ok=True)
    fit_picture(look, fr, {"E": fe, "W": fw}, pic)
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
    lines = [f"camera '{c['name']}' from {c['from']} frame {c['frame']}:"]
    for d in "EW":
        v = c["views"][d]
        ff = "; ".join(f"{u:g} px up, {abs(l):g} px {'left' if l >= 0 else 'right'}" for l, u in v["far_feet"])
        lines.append(f"  facing {d}: looks down {v['elevation']:g} deg, sits {abs(v['azimuth']):g} deg round toward the "
                     f"{toward(v['azimuth'], d)}, height leans {abs(v['shear']):.2f} px per px "
                     f"{'left' if v['shear'] > 0 else 'right'}, {v['scale']:g} px per body length; block figure covers "
                     f"{v['overlap']:.0%} of Tibia's outline ({v['wrong_px']} of {v['outline_px']} px off); "
                     f"far feet against near: {ff}")
    lines.append(f"  facing S and N: east and west turned about the diagonal (same fit, same error)")
    sw = c.get("outline_sweep")
    if sw:
        lines.append("  the outline alone: " + ", ".join(f"{v['elevation']} deg down {v['overlap']:.0%}" for v in sw)
                     + (": the outline does not settle the tilt; the far feet (measured) do" if not c["outline_pins_tilt"]
                        else ""))
    oc = c["one_camera"]
    lines.append(f"  one physical camera for both sides: west overlap {oc['west_overlap']:.0%} against "
                 f"{oc['west_own_camera_overlap']:.0%} with its own camera: {oc['verdict']}")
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
         6: (95, 95, 95), 7: (200, 200, 200), 8: (95, 95, 95)}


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
    for src in "EW":
        v = dict(cam["views"][src])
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
        near = [project([joints[f"foot_{k}"]], v, src) for k in ("nf", "nh")]
        far = [project([joints[f"foot_{k}"]], v, src) for k in ("ff", "fh")]
        for pts, col in ((near, (255, 150, 0, 255)), (far, (0, 200, 255, 255))):
            y = int(math.floor(max(p[1][0] for p in pts)))
            if 0 <= y + 1 < SIZE:
                row = img[y + 1]
                empty = row[..., 3] == 0
                row[empty & (np.arange(SIZE) % 2 == 0)] = col
        out[src] = img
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
            "tone": (cs.angle_view(ours_frames[0], facing), cs.angle_view(ref_frames[0], facing))}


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
        if o["far_up"] is None:
            lines.append(f"facing {d}: no far foot shows beside a near foot in any frame of ours; {ref_label}'s stand "
                         f"{t['far_up'] if t['far_up'] is not None else '?'} px above the near feet "
                         f"({r['pairs'][1]} pairs), and the camera puts them {u['far_up']} px up: ours reads as a flat "
                         f"side view (far feet on the near feet's line or hidden)")
        elif t["far_up"] is not None and abs(o["far_up"] - t["far_up"]) >= 1:
            lines.append(f"facing {d}: far feet stand {o['far_up']:g} px above the near feet in ours, {t['far_up']:g} in "
                         f"{ref_label}")
        ao, ar = r["tone"]
        if ao and ar and (abs(ao["top_share"] - ar["top_share"]) >= 0.1 or abs(ao["top_light"] - ar["top_light"]) >= 0.06):
            lines.append(f"facing {d}: the tones say 'seen from higher' in ours: it lights the top {ao['top_share']:.0%} of "
                         f"the body as a top plane and its upper half is {ao['top_light']:+.0%} lighter than the lower; "
                         f"{ref_label} {ar['top_share']:.0%} and {ar['top_light']:+.0%} (Tibia's camera is nearly level; "
                         f"the shading, not the outline, is what reads high)")
        if abs(o["h_to_l"] - t["h_to_l"]) >= 0.1:
            lines.append(f"facing {d}: ours is {o['h_to_l']:.2f} as tall as long, {ref_label} {t['h_to_l']:.2f}")
    return lines


def cmd_check(a):
    cam = load_camera(a.camera)
    body = load_body(a.body or a.ours.split(":")[-1].split("@")[0])["body"]
    look = cs.load_look(a.ours)
    ref = cs.load_look(cam["from"])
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
    f.add_argument("--body", default="quadruped", choices=["quadruped"])
    f.add_argument("--name")
    f.add_argument("--frames", default="0,3,7", help="frames fitted together (one camera and body, a pose each)")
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
    t = sub.add_parser("selftest")
    t.set_defaults(fn=lambda a: sys.exit(selftest()))
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
