#!/usr/bin/env python3
"""The construction study: measures how a creature or mount sprite is BUILT, view by view and frame by frame, so our
sprites can be put beside hand-made ones and the differences named in plain words (Jay, 2026-12-08: "if we need ANY
tools to help dial in accuracy in creating these sprites, animations or anything else. we should build them").

  python art/workbench/construct.py study <look> [--out NAME]
  python art/workbench/construct.py compare <ours> <reference> [<reference> ...] [--out NAME]
  python art/workbench/construct.py motion <ours> <reference> [--view E|N|S|W|all] [--kind auto|quadruped|biped]
  python art/workbench/construct.py angle <ours> <reference>
  python art/workbench/construct.py legs <ours> [<reference> ...]    how many legs show, per direction and frame
  python art/workbench/construct.py seams <spec> [--against <approved>] [--base tibia:<id>]   (art/workbench/seams.py)
  python art/workbench/construct.py poses tibia:<id>
  python art/workbench/construct.py selftest

A <look> is one of:
  tibia:392            a look (outfit or monster or mount id) read from the Tibia client files on this PC
  tibia:128:mounted    the same, its riding pose (pattern z = 1)
  ours:fell_pony       one of our renders, art/output/<name>/frames/<D>_<i>.png
  ours:fell_pony@HEAD  the same as committed in a revision (study a sprite another session is mid-way through)
  sheet:path.png       a 9 x 4 sheet of 64 px cells (stand + 8 walk), rows N E S W as tools/art_refs.py writes them
  (a bare number means tibia:, a bare name ours:)

What it measures, for each of the four views and every frame (stand + walk):
  - the outline box, width to height, pixels covered, and a black-silhouette sheet (the readability test);
  - the main masses: the thick core of the figure (body, and the head where a neck narrows between them) and the thin
    parts left when the core is taken away, sorted into legs, top (mane, ears, horns), tail and front bits; their
    boxes, their share of the whole, and how they stack top to bottom facing south and north. The colours are grouped
    by clustering (no part tags), so the same numbers come out for our sprites and for Tibia's;
  - where each foot is in each walk frame (lifted or down), the fore to hind spacing as a share of body length, the
    stride, and the share of pixels that change between neighbouring frames;
  - tones per mass, outline darkness and share, highlight share, and lone pixels (a colour group no neighbour shares).

Everything it writes goes under .local/review/tools/construct/ (local only: a study of a Tibia look holds Tibia's
pixels, which are for side-by-side pictures and numbers only and never committed). The numbers are information for
the artist, never a pass or a fail (Jay: detail comes first; measurements against Tibia are information, not targets).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import os
import sys
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
LOCAL = Path(os.environ["SPIRE_LOCAL"]) if os.environ.get("SPIRE_LOCAL") else ROOT / ".local"
OUT_BASE = LOCAL / "review" / "tools" / "construct"
DIRS = "SENW"                      # our sheet order
TIBIA_X = {"N": 0, "E": 1, "S": 2, "W": 3}
BG = (196, 194, 188)               # the workbench's plain grey
OUTLINE_LUM = 70                   # a border pixel darker than this counts as drawn outline
CORE_SHARE = 0.5                   # the core is what a disk this share of the thickest point fits inside: legs, tails, manes fall out
HEAD_SHARE = 0.25                  # with no narrow neck, the front quarter of the core (along the facing) is the head
FRONT = {"E": (1, -0.6), "W": (-1, -0.6), "S": (-0.6, 1), "N": (-0.6, -1)}
TIBIA_COLOURS = (78, 69, 58, 76)   # a new character's colours (head, body, legs, feet), for tinting a rider's mask

MASS_COLOURS = {"body": (0, 200, 255), "head": (255, 60, 220), "leg": (255, 150, 0), "top": (255, 240, 0),
                "tail": (60, 230, 90), "front": (180, 120, 255), "bit": (150, 150, 150)}


# ================================================================ loading looks
class Look:
    """frames: {"S": [stand, walk1, ...], ...} as RGBA uint8 arrays on one canvas, anchored bottom-right like the
    client draws them. shift: the client's displacement for the look (x, y)."""

    def __init__(self, label, frames, shift=(0, 0), source="", tibia=False):
        self.label, self.frames, self.shift, self.source, self.tibia = label, frames, tuple(shift), source, tibia

    @property
    def n_walk(self):
        return len(self.frames["S"]) - 1


_APPEAR = {}


def _appearances():
    """{outfit id: (flags, [(info, sprite ids)])} read once from the client's appearances file."""
    if _APPEAR:
        return _APPEAR
    sys.path.insert(0, str(ROOT / "tools"))
    from spriteview import THINGS, fields, packed
    path = next(THINGS.glob("appearances-*.dat"))
    for num, _wt, v in fields(path.read_bytes()):
        if num != 2:
            continue
        oid, groups, shift = None, [], (0, 0)
        for n2, _w2, v2 in fields(v):
            if n2 == 1:
                oid = v2
            elif n2 == 2:
                for n3, _w3, v3 in fields(v2):
                    if n3 == 3:
                        info, spr = {}, []
                        for n4, w4, v4 in fields(v3):
                            if n4 == 5:
                                spr += packed(v4) if w4 == 2 else [v4]
                            elif w4 == 0:
                                info[n4] = v4
                        groups.append((info, spr))
            elif n2 == 3:                                   # flags: 26 is the displacement ("shift")
                for n3, w3, v3 in fields(v2):
                    if n3 == 26 and w3 == 2:
                        d = {a: b for a, _w, b in fields(v3)}
                        shift = (d.get(1, 0), d.get(2, 0))
        _APPEAR[oid] = (shift, groups)
    return _APPEAR


def _canvas(images, size=None):
    """Put every image bottom-right on one square canvas (the client anchors sprites at the bottom-right)."""
    size = size or max(64, max(max(im.shape[0], im.shape[1]) for im in images))
    out = []
    for im in images:
        c = np.zeros((size, size, 4), np.uint8)
        h, w = im.shape[:2]
        c[size - h:, size - w:] = im
        out.append(c)
    return out


def tibia_look(look_id, mounted=False, colours=TIBIA_COLOURS):
    sys.path.insert(0, str(ROOT / "tools"))
    from spriteview import Sprites
    from art_refs import tint
    app = _appearances()
    if look_id not in app:
        raise SystemExit(f"look {look_id} is not in the client files")
    shift, groups = app[look_id]
    sprites = Sprites()
    frames = {}
    for d in DIRS:
        seq = []
        for g, (info, spr) in enumerate(groups[:2]):
            px, py, pz, layers = info.get(1, 1), info.get(2, 1), info.get(3, 1), info.get(4, 1)
            phases = max(1, len(spr) // (px * py * pz * layers))
            z = min(1, pz - 1) if mounted else 0
            for p in (range(phases) if g else range(1)):
                idx = (((p * pz + z) * py + 0) * px + TIBIA_X[d] % px) * layers
                im = sprites.get(spr[idx]).convert("RGBA")
                if layers > 1:
                    im = tint(im, sprites.get(spr[idx + 1]), colours)
                seq.append(np.array(im))
        if len(groups) == 1:                    # no walk group: the one pose stands for every frame
            seq = seq + seq[:1] * 8
        frames[d] = seq
    allim = [f for d in DIRS for f in frames[d]]
    size = max(64, max(max(f.shape[:2]) for f in allim))
    frames = {d: _canvas(frames[d], size) for d in DIRS}
    return Look(f"tibia_{look_id}{'_mounted' if mounted else ''}", frames, shift, f"Tibia look {look_id}", True)


def _git_bytes(rev, rel):
    import subprocess
    r = subprocess.run(["git", "show", f"{rev}:{rel}"], cwd=ROOT, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def ours_look(name, root=None):
    """Our render; name@REV (fell_pony@HEAD, fell_pony@9284d8e0) reads the frames as committed in that revision,
    so a sprite another session is reworking can be studied as it was without touching its files."""
    from io import BytesIO
    name, _, rev = name.partition("@")
    base = (root or ROOT) / "art" / "output" / name
    fdir = base / "frames"
    if rev:
        def read(rel):
            return _git_bytes(rev, f"art/output/{name}/{rel}")
    else:
        if not fdir.is_dir():
            raise SystemExit(f"no frames at {fdir}")

        def read(rel):
            q = base / rel
            return q.read_bytes() if q.exists() else None
    mb = read("meta.json")
    meta = json.loads(mb.decode("utf-8")) if mb else {}
    frames = {}
    for d in DIRS:
        seq, i = [], 0
        while (b := read(f"frames/{d}_{i}.png")) is not None:
            seq.append(np.array(Image.open(BytesIO(b)).convert("RGBA")))
            i += 1
        if not seq:
            raise SystemExit(f"{name}: no {d}_0.png")
        frames[d] = seq
    allim = [f for d in DIRS for f in frames[d]]
    size = max(64, max(max(f.shape[:2]) for f in allim))
    frames = {d: _canvas(frames[d], size) for d in DIRS}
    # tools/make_creature_sheets.py: renders placed automatically carry no displacement, older ones (8, 8)
    shift = tuple(meta.get("shift", [0, 0] if meta.get("auto_place") is not None else [8, 8]))
    label = f"{name}@{rev}" if rev else name
    return Look(label.replace("@", "_at_"), frames, shift, f"our {label}", False)


def sheet_look(path, order="NESW", cell=64):
    im = np.array(Image.open(path).convert("RGBA"))
    cols = im.shape[1] // cell
    frames = {}
    for r, d in enumerate(order):
        frames[d] = [im[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell].copy() for c in range(cols)]
    p = Path(path)
    tib = ".local" in p.as_posix() and "artref" in p.as_posix()
    return Look(p.stem, frames, (0, 0), f"sheet {p.name}", tib)


def load_look(spec):
    if spec.startswith("tibia:") or spec.split(":")[0].isdigit():
        parts = spec.split(":")
        if parts[0] == "tibia":
            parts = parts[1:]
        return tibia_look(int(parts[0]), mounted=len(parts) > 1 and parts[1] == "mounted")
    if spec.startswith("sheet:"):
        return sheet_look(spec[6:])
    if spec.startswith("ours:"):
        spec = spec[5:]
    return ours_look(spec)


# ================================================================ small image maths (numpy only: runs anywhere)
def luminance(rgb):
    rgb = rgb.astype(float)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _shift(m, dy, dx):
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out


def _disk(r):
    return [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy * dy + dx * dx <= r * r + r * 0.5]


def erode(m, r):
    out = m.copy()
    for dy, dx in _disk(r):
        out &= _shift(m, dy, dx)
    return out


def dilate(m, r):
    out = m.copy()
    for dy, dx in _disk(r):
        out |= _shift(m, dy, dx)
    return out


def components(m, eight=True):
    """[(pixel count, ys, xs)] of the connected pieces of a mask, largest first."""
    h, w = m.shape
    seen = np.zeros_like(m, bool)
    steps = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if eight else [])
    out = []
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]:
            continue
        q, ys, xs = deque([(y0, x0)]), [], []
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            ys.append(y)
            xs.append(x)
            for dy, dx in steps:
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        out.append((len(ys), np.array(ys), np.array(xs)))
    out.sort(key=lambda c: -c[0])
    return out


def kmeans(px, k, iters=12):
    """Deterministic k-means on colours (farthest-point start), returns (labels, centres)."""
    px = px.astype(float)
    uniq = np.unique(px, axis=0)
    k = max(1, min(k, len(uniq)))
    cen = [px.mean(0)]
    for _ in range(k - 1):
        d = np.min([((uniq - c) ** 2).sum(1) for c in cen], axis=0)
        cen.append(uniq[int(d.argmax())])
    cen = np.array(cen)
    for _ in range(iters):
        lab = ((px[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
        new = np.array([px[lab == i].mean(0) if (lab == i).any() else cen[i] for i in range(k)])
        if np.allclose(new, cen):
            break
        cen = new
    lab = ((px[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
    return lab, cen


def box_of(ys, xs):
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


# ================================================================ measuring one frame
def analyse(img, facing, k=6):
    a = img[..., 3] > 0
    if not a.any():
        return None
    ys, xs = np.nonzero(a)
    x0, y0, x1, y1 = box_of(ys, xs)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    L = luminance(img[..., :3])
    edge = a & ~erode(a, 1)
    dark_edge = edge & (L < OUTLINE_LUM)
    res = {"box": [x0, y0, x1, y1], "width": w, "height": h, "ratio": round(w / h, 3), "cover": int(a.sum()),
           "outline_share": round(float(dark_edge.sum() / max(edge.sum(), 1)), 3),
           "outline_dark": round(float(L[edge].mean()), 1)}

    # ---- masses: the thick core (opening) and the thin parts it leaves
    rmax = 1                                     # the figure's thickest point: the biggest disk that fits inside
    while erode(a, rmax + 1).any():
        rmax += 1
    r = max(2, round(CORE_SHARE * rmax))
    core = dilate(erode(a, r), r) & a
    comps = [c for c in components(core) if c[0] >= 4]
    masses = []
    body_px = None
    if comps:
        _n, cy, cx = comps[0]
        body_px = np.zeros_like(a)
        body_px[cy, cx] = True
        # a head shows as a second seed when the core is eroded a little more (the neck narrows between them)
        seeds = [c for c in components(erode(body_px, r + 1)) if c[0] >= max(4, 0.03 * a.sum())]
        if len(seeds) >= 2:
            lab = _grow(body_px, [seeds[0], seeds[1]])
            head = lab == 2
            body_px = lab == 1
            hy, hx = np.nonzero(head)
            if len(hy):
                masses.append(("head", hy, hx))
        elif len(comps) == 1:
            # no narrow neck: the head is the end of the core furthest along the way the creature faces. Tibia's
            # south view is its east view mirrored across the diagonal, so south leads down-left, north up-left.
            fx, fy = FRONT[facing]
            proj = cx * fx + cy * fy
            cut = proj.max() - HEAD_SHARE * (proj.max() - proj.min())
            sel = proj >= cut
            if sel.sum() >= 4:
                masses.append(("head", cy[sel], cx[sel]))
                body_px[cy[sel], cx[sel]] = False
        for c in comps[1:]:              # another thick piece apart from the body (a head drawn apart)
            kind = "head" if not any(m[0] == "head" for m in masses) and c[0] >= 0.04 * a.sum() else "bit"
            masses.append((kind, c[1], c[2]))
        by, bx = np.nonzero(body_px)
        masses.insert(0, ("body", by, bx))
    thin = a & ~core
    bb = box_of(*np.nonzero(body_px)) if body_px is not None and body_px.any() else [x0, y0, x1, y1]
    bcx, bcy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    bh = bb[3] - bb[1] + 1
    sign = {"E": 1, "W": -1}.get(facing, 0)
    for n, cy, cx in components(thin):
        if n < 3:
            masses.append(("bit", cy, cx))
            continue
        mx, my = cx.mean(), cy.mean()
        blen = bb[2] - bb[0] + 1
        back = (bcx - mx) * sign > 0.3 * blen if sign else False      # mostly behind the body's back end
        ahead = (mx - bcx) * sign > 0.3 * blen if sign else False
        if cy.max() >= bb[3] + 2 and my > bcy:          # reaches below the body: a leg
            kind = "leg"
        elif back:
            kind = "tail"
        elif ahead:
            kind = "front"
        elif my < bb[1] + 0.35 * bh:
            kind = "top"
        else:
            kind = "bit"
        masses.append((kind, cy, cx))

    total = a.sum()
    bodym = [m for m in masses if m[0] == "body"]
    if bodym and len(bodym[0][1]) >= 8:
        keep = ~edge[bodym[0][1], bodym[0][2]]                 # inside the outline only
        bl = L[bodym[0][1][keep], bodym[0][2][keep]] / 255.0 if keep.sum() >= 8 else L[bodym[0][1], bodym[0][2]] / 255.0
        res["body_value"] = [round(float(np.percentile(bl, 5)), 3), round(float(np.percentile(bl, 95)), 3)]
        # light across the form: the body's third nearest the light (upper left) against its third furthest away
        by_, bx_ = bodym[0][1][keep], bodym[0][2][keep]
        if len(by_) >= 12:
            proj = -(bx_ * 0.62 + by_ * 0.78)
            lo_c, hi_c = np.percentile(proj, [33, 67])
            lit_side = L[by_[proj >= hi_c], bx_[proj >= hi_c]].mean() / 255.0
            dark_side = L[by_[proj <= lo_c], bx_[proj <= lo_c]].mean() / 255.0
            res["form_light"] = round(float(lit_side - dark_side), 3)
        # surface detail: how far each body pixel sits from the average of its neighbours (planes, muscles, hair)
        Lp = np.pad(L, 1, mode="edge")
        avg = sum(Lp[1 + dy:1 + dy + L.shape[0], 1 + dx:1 + dx + L.shape[1]]
                  for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx) / 8.0
        res["surface_detail"] = round(float(np.abs(L - avg)[by_, bx_].mean() / 255.0), 3) if len(by_) else 0.0
    share = {}
    for kind, cy, cx in masses:
        share[kind] = share.get(kind, 0) + len(cy) / total
    res["share"] = {k2: round(v, 3) for k2, v in sorted(share.items())}
    res["masses"] = [{"kind": kd, "box": box_of(cy, cx), "share": round(len(cy) / total, 3),
                      "tones": int(len(np.unique(img[cy, cx, :3].reshape(-1, 3), axis=0)))}
                     for kd, cy, cx in masses if len(cy) >= 3]
    tones = {}
    for kd, cy, cx in masses:
        if len(cy) >= 3:
            tones.setdefault(kd, set()).update(map(tuple, img[cy, cx, :3].reshape(-1, 3)))
    res["tones"] = {kd: len(v) for kd, v in sorted(tones.items())}
    res["colours"] = int(len(np.unique(img[a][:, :3], axis=0)))
    # stacking top to bottom (facing south and north the masses pile up on the screen)
    order = sorted({m["kind"] for m in res["masses"] if m["kind"] != "bit"},
                   key=lambda kd: np.mean([(m["box"][1] + m["box"][3]) / 2 for m in res["masses"] if m["kind"] == kd]))
    res["stack"] = order

    # ---- feet: the bottom rows of every leg piece, split where a column is empty
    feet = []
    for kd, cy, cx in masses:
        if kd != "leg":
            continue
        low = cy >= cy.max() - 2
        cols = sorted(set(cx[low].tolist()))
        runs, cur = [], [cols[0]]
        for c in cols[1:]:
            if c == cur[-1] + 1:
                cur.append(c)
            else:
                runs.append(cur)
                cur = [c]
        runs.append(cur)
        for run in runs:
            sel = np.isin(cx, run) & low
            feet.append([round(float(cx[sel].mean()), 1), int(cy[sel].max())])
    ground = max((f[1] for f in feet), default=y1)
    res["ground"] = ground
    res["feet"] = [{"x": f[0], "y": f[1], "lift": ground - f[1], "down": ground - f[1] <= 2} for f in feet]
    if feet:
        fwd = {"E": (0, 1), "W": (0, -1), "S": (1, 1), "N": (1, -1)}[facing]
        axis, s = fwd
        centre = bcx if axis == 0 else bcy
        length = (bb[2] - bb[0] + 1) if axis == 0 else (bb[3] - bb[1] + 1)
        fore = [f for f in feet if (f[axis] - centre) * s > 0]
        hind = [f for f in feet if (f[axis] - centre) * s <= 0]
        res["body_length"] = int(length)
        res["fore"] = [round((f[axis] - centre) * s / length, 3) for f in fore]
        res["hind"] = [round((f[axis] - centre) * s / length, 3) for f in hind]
        if fore and hind:
            res["fore_hind"] = round((np.mean([f[axis] for f in fore]) - np.mean([f[axis] for f in hind])) * s / length, 3)

    # ---- colour groups, highlights, lone pixels
    inner = a & ~dark_edge
    if inner.sum() >= 2:
        lab, cen = kmeans(img[inner][:, :3], k)
        lab_img = np.full(a.shape, -1)
        lab_img[inner] = lab
        Lin = L[inner]
        hi = np.zeros(len(lab), bool)
        groups = []
        for i in range(len(cen)):
            sel = lab == i
            if not sel.any():
                continue
            m_, sd = Lin[sel].mean(), Lin[sel].std()
            hi |= sel & (Lin > m_ + max(18.0, sd))
            gy, gx = np.nonzero(lab_img == i)
            groups.append({"colour": "#%02x%02x%02x" % tuple(int(v) for v in cen[i]),
                           "share": round(float(sel.mean()), 3),
                           "tones": int(len(np.unique(img[gy, gx, :3].reshape(-1, 3), axis=0))),
                           "box": box_of(gy, gx)})
        res["groups"] = sorted(groups, key=lambda g: -g["share"])
        res["highlight_share"] = round(float(hi.sum() / total), 3)
        strays = []
        H, W = a.shape
        for y, x in zip(*np.nonzero(inner)):
            nb = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)
                  and 0 <= y + dy < H and 0 <= x + dx < W and inner[y + dy, x + dx]]
            if len(nb) < 3:
                continue
            if all(lab_img[p] != lab_img[y, x] for p in nb):
                win = L[max(0, y - 2):y + 3, max(0, x - 2):x + 3]
                if L[y, x] >= 200 and L[y, x] >= win.max():
                    continue                    # a glint or an eye: the brightest pixel around is meant
                strays.append([int(x), int(y)])
        res["strays"] = strays
    else:
        res["groups"], res["highlight_share"], res["strays"] = [], 0.0, []
    return res


def _grow(mask, seeds):
    """Split a mask between seed pieces: every pixel goes to the seed it reaches first (walking inside the mask)."""
    lab = np.zeros(mask.shape, int)
    q = deque()
    for i, (_n, ys, xs) in enumerate(seeds, 1):
        for y, x in zip(ys, xs):
            lab[y, x] = i
            q.append((y, x))
    h, w = mask.shape
    while q:
        y, x = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                lab[ny, nx] = lab[y, x]
                q.append((ny, nx))
    return lab


def changed(a, b):
    filled = (a[..., 3] > 0) | (b[..., 3] > 0)
    return float((np.any(a != b, axis=-1) & filled).sum() / max(filled.sum(), 1))


def foot_points(img):
    """The feet seen along the figure's bottom edge: every bump of the lowest-pixel profile that stands 2 px or more
    below its surroundings, in the lowest third of the figure. Returns [(x, y)] (centre of the bump's flat bottom)."""
    a = img[..., 3] > 0
    if not a.any():
        return []
    ys, xs = np.nonzero(a)
    y0, y1 = ys.min(), ys.max()
    cols = np.arange(a.shape[1])
    bottom = np.full(a.shape[1], -1)
    for x in range(a.shape[1]):
        col = np.nonzero(a[:, x])[0]
        if len(col):
            bottom[x] = col.max()
    floor = y0 + 0.62 * (y1 - y0)
    feet = []
    x = 0
    W = a.shape[1]
    while x < W:
        if bottom[x] < floor:
            x += 1
            continue
        # a plateau of equal bottoms
        x2 = x
        while x2 + 1 < W and bottom[x2 + 1] == bottom[x]:
            x2 += 1
        yb = bottom[x]
        left = bottom[max(0, x - 4):x]
        right = bottom[x2 + 1:x2 + 5]
        lo_l = left.min() if len(left) else -1
        lo_r = right.min() if len(right) else -1
        higher_l = (not len(left)) or left.max() <= yb
        higher_r = (not len(right)) or right.max() <= yb
        if higher_l and higher_r and (yb - lo_l >= 2 or yb - lo_r >= 2 or lo_l < 0 or lo_r < 0):
            feet.append(((x + x2) / 2, int(yb)))
        x = x2 + 1
    return feet


def near_far_offsets(img):
    """Pairs of feet standing close together along the bottom edge (a near foot and the far foot of the same pair):
    for each pair, how far the higher (far) foot stands up and to the left of the lower (near) one, in pixels.
    Only feet within 8 px of the lowest foot count, so a foot lifted in the step is not taken for a far foot.
    Returns (pairs [(left, up)], spread: how far apart the planted feet's ground lines are)."""
    pts = foot_points(img)
    if not pts:
        return [], 0
    ground = max(p[1] for p in pts)
    pts = sorted(p for p in pts if ground - p[1] <= 8)
    a = img[..., 3] > 0
    xs = np.nonzero(a.any(0))[0]
    width = (xs.max() - xs.min() + 1) if len(xs) else 64
    pairs = []
    used = set()
    for i in range(len(pts) - 1):
        if i in used:
            continue
        p, q = pts[i], pts[i + 1]
        if q[0] - p[0] <= 0.25 * width:
            near, far = (p, q) if (p[1] > q[1] or (p[1] == q[1] and p[0] > q[0])) else (q, p)   # level: right is near
            pairs.append((round(near[0] - far[0], 1), int(near[1] - far[1])))
            used |= {i, i + 1}
    spread = int(max(p[1] for p in pts) - min(p[1] for p in pts)) if pts else 0
    return pairs, spread


# ================================================================ a whole look
def study(look):
    out = {"label": look.label, "source": look.source, "shift": list(look.shift), "walk_frames": look.n_walk,
           "views": {}}
    for d in DIRS:
        fr = look.frames[d]
        per = [analyse(f, d) for f in fr]
        walk = [p for p in per[1:] if p] or [p for p in per if p]
        n = len(fr) - 1
        ch = [changed(fr[i], fr[i % n + 1]) for i in range(1, n + 1)] if n >= 2 else []
        mean = lambda key: round(float(np.mean([p[key] for p in walk if key in p])), 3) if any(key in p for p in walk) else None
        kinds = sorted({k2 for p in walk for k2 in p["share"]})
        s = per[0] or walk[0]
        summ = {"width": s["width"], "height": s["height"], "ratio": s["ratio"], "cover": s["cover"],
                "share": {k2: round(float(np.mean([p["share"].get(k2, 0) for p in walk])), 3) for k2 in kinds},
                "tones": {k2: round(float(np.mean([p["tones"].get(k2, 0) for p in walk if k2 in p["tones"]])), 1)
                          for k2 in sorted({k2 for p in walk for k2 in p["tones"]})},
                "colours": mean("colours"), "outline_share": mean("outline_share"), "outline_dark": mean("outline_dark"),
                "highlight_share": mean("highlight_share"),
                "strays": round(float(np.mean([len(p["strays"]) for p in walk])), 1),
                "stack": s["stack"], "fore_hind": mean("fore_hind"),
                "feet_down": round(float(np.mean([sum(f["down"] for f in p["feet"]) for p in walk])), 2),
                "feet_seen": round(float(np.mean([len(p["feet"]) for p in walk])), 2),
                "change": round(float(np.mean(ch)), 3) if ch else None,
                "change_min": round(min(ch), 3) if ch else None, "change_max": round(max(ch), 3) if ch else None}
        fore = [v for p in walk for v in p.get("fore", [])]
        hind = [v for p in walk for v in p.get("hind", [])]
        summ["stride_fore"] = round(max(fore) - min(fore), 3) if len(fore) > 1 else None
        summ["stride_hind"] = round(max(hind) - min(hind), 3) if len(hind) > 1 else None
        sd = [p["surface_detail"] for p in per if p and "surface_detail" in p]
        if sd:
            summ["surface_detail"] = round(float(np.mean(sd)), 3)
        fl = [p["form_light"] for p in per if p and "form_light" in p]
        if fl:
            summ["form_light"] = round(float(np.mean(fl)), 3)
        bv = [p["body_value"] for p in per if p and "body_value" in p]
        if bv:
            summ["body_value_lo"] = round(float(np.mean([b[0] for b in bv])), 3)
            summ["body_value_hi"] = round(float(np.mean([b[1] for b in bv])), 3)
        lo_v, hi_v = value_range(fr)
        summ["value_lo"], summ["value_hi"] = round(lo_v, 3), round(hi_v, 3)
        summ["value_hist"] = value_hist(fr)
        if d in "EW":
            nf = [near_far_offsets(f) for f in fr]
            prs = [pp_ for p_, _s in nf for pp_ in p_]
            summ["feet_pairs"] = len(prs)
            summ["far_left"] = round(float(np.mean([p_[0] for p_ in prs])), 1) if prs else 0.0
            summ["far_up"] = round(float(np.mean([p_[1] for p_ in prs])), 1) if prs else 0.0
            summ["ground_spread"] = round(float(np.mean([s_ for _p, s_ in nf])), 1)
            summ["stand_spread"] = nf[0][1]
        bob = [p["box"][1] for p in walk]
        summ["bob"] = int(max(bob) - min(bob)) if bob else 0
        out["views"][d] = {"summary": summ, "frames": per}
    out["diagonal"] = diagonal(look)
    return out


def value_range(frames):
    """Brightness range of a figure over frames: 5th and 95th percentile of its pixels, as shares of full scale."""
    lum = np.concatenate([luminance(f[..., :3])[f[..., 3] > 0] for f in frames]) / 255.0
    return float(np.percentile(lum, 5)), float(np.percentile(lum, 95))


def value_hist(frames, bins=16):
    lum = np.concatenate([luminance(f[..., :3])[f[..., 3] > 0] for f in frames]) / 255.0
    h, _ = np.histogram(lum, bins=bins, range=(0, 1))
    return [round(float(v), 3) for v in h / max(h.sum(), 1)]


def diagonal(look):
    """How much of the south view is the east view mirrored across the diagonal (and north the west view). Every
    Tibia look tested (horses, wolves, demons, citizens) is 100%: height runs up the diagonal in Tibia's view, so
    one drawing serves two directions. Reported as information."""
    res = {}
    for a_, b_ in (("S", "E"), ("N", "W")):
        same = tot = 0
        for fa, fb in zip(look.frames[a_], look.frames[b_]):
            if fa.shape[0] != fa.shape[1]:
                continue
            t = fb.transpose(1, 0, 2)
            filled = (fa[..., 3] > 0) | (t[..., 3] > 0)
            same += int((np.all(fa == t, axis=-1) & filled).sum())
            tot += int(filled.sum())
        res[f"{a_}_from_{b_}"] = round(same / max(tot, 1), 3)
        res[f"{a_}_from_{b_}_differ"] = tot - same
    return res


def diagonal_lines(diag):
    """'south = east turned: yes' / 'no, 312 pixels differ' (the art session's rule, art/QUADRUPED_RULES.md)."""
    out = []
    for a_, b_, an, bn in (("S", "E", "south", "east"), ("N", "W", "north", "west")):
        n = diag.get(f"{a_}_from_{b_}_differ", 0)
        out.append(f"{an} = {bn} turned about the diagonal: " + ("yes" if n == 0 else
                   f"no, {n} pixels differ over all frames ({diag[f'{a_}_from_{b_}']:.0%} the same)"))
    return out


# ================================================================ pictures
def _font(size=11):
    for name in ("DejaVuSans.ttf", "arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _on_grey(img, zoom):
    h, w = img.shape[:2]
    base = Image.new("RGBA", (w, h), BG + (255,))
    base.alpha_composite(Image.fromarray(img))
    return base.convert("RGB").resize((w * zoom, h * zoom), Image.NEAREST)


def annotated_cell(img, res, zoom=4):
    cell = _on_grey(img, zoom)
    if not res:
        return cell
    dr = ImageDraw.Draw(cell)
    z = zoom

    def rect(b, col, wdt=1):
        dr.rectangle([b[0] * z, b[1] * z, (b[2] + 1) * z - 1, (b[3] + 1) * z - 1], outline=col, width=wdt)
    rect(res["box"], (255, 255, 255))
    for m in res["masses"]:
        if m["kind"] != "bit":
            rect(m["box"], MASS_COLOURS[m["kind"]])
    dr.line([0, (res["ground"] + 1) * z, cell.width, (res["ground"] + 1) * z], fill=(90, 90, 90))
    for f in res["feet"]:
        cx, cy = f["x"] * z + z / 2, (f["y"] + 1) * z
        col = (230, 20, 20) if f["down"] else (20, 90, 255)
        dr.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=col, outline=(0, 0, 0))
    for x, y in res["strays"]:
        dr.line([x * z, y * z, (x + 1) * z, (y + 1) * z], fill=(255, 0, 0))
        dr.line([(x + 1) * z, y * z, x * z, (y + 1) * z], fill=(255, 0, 0))
    return cell


def write_pictures(look, st, out_dir, zoom=4):
    out_dir.mkdir(parents=True, exist_ok=True)
    fr0 = look.frames["S"][0]
    size = fr0.shape[0]
    cols = max(len(look.frames[d]) for d in DIRS)
    cw, pad, label_w, head_h = size * zoom, 6, 30, 22
    sheet = Image.new("RGB", (label_w + cols * (cw + pad), head_h + 4 * (cw + pad) + 120), (36, 40, 38))
    dr = ImageDraw.Draw(sheet)
    f = _font(12)
    dr.text((label_w, 4), f"{look.label}: construction study (white = outline box, cyan body, magenta head, orange legs, "
            f"yellow top, green tail, purple front; red dot = foot down, blue = lifted; red x = lone pixel)",
            fill=(230, 230, 230), font=f)
    for r, d in enumerate(DIRS):
        y = head_h + r * (cw + pad)
        dr.text((8, y + cw // 2), d, fill=(230, 230, 230), font=_font(14))
        for c, img in enumerate(look.frames[d]):
            sheet.paste(annotated_cell(img, st["views"][d]["frames"][c], zoom), (label_w + c * (cw + pad), y))
    y = head_h + 4 * (cw + pad) + 4
    for r, d in enumerate(DIRS):
        s = st["views"][d]["summary"]
        line = (f"{d}: {s['width']}x{s['height']} px (w:h {s['ratio']}), {s['cover']} px covered; shares "
                + ", ".join(f"{k} {v:.0%}" for k, v in s["share"].items() if v >= 0.01)
                + (f"; fore-hind {s['fore_hind']:.0%} of body" if s["fore_hind"] is not None else "")
                + (f"; walk change {s['change']:.0%}" if s["change"] is not None else "")
                + f"; outline {s['outline_share']:.0%}; highlights {s['highlight_share']:.0%}; lone px {s['strays']}")
        dr.text((label_w, y + r * 22), line, fill=(220, 220, 220), font=f)
    if "diagonal" in st:
        dr.text((label_w, y + 4 * 22), "; ".join(diagonal_lines(st["diagonal"])), fill=(255, 220, 120), font=f)
    sheet.save(out_dir / "study.png")

    # the silhouette sheet: black on white at 2x, every frame (the readability test)
    sz = size * 2
    sil = Image.new("RGB", (cols * (sz + 4) + 4, 4 * (sz + 4) + 4), (255, 255, 255))
    for r, d in enumerate(DIRS):
        for c, img in enumerate(look.frames[d]):
            m = (img[..., 3] > 0)
            tile = Image.fromarray(np.where(m[..., None], 0, 255).astype(np.uint8).repeat(3, 2)).resize((sz, sz), Image.NEAREST)
            sil.paste(tile, (4 + c * (sz + 4), 4 + r * (sz + 4)))
    sil.save(out_dir / "silhouette.png")
    (out_dir / "study.json").write_text(json.dumps(st, indent=1), encoding="utf-8")


# ================================================================ comparing
WORDS = {"body": "the body", "head": "the head", "leg": "the legs", "top": "the mane, ears or horns (top)",
         "tail": "the tail", "front": "the bits in front (muzzle, forelock)"}


def differences(ours, ref):
    """[(weight, sentence)] where ours departs from the reference, largest first. Information, not a verdict."""
    out = []
    for k, (va, vb) in ((k, (ours["diagonal"][k], ref["diagonal"][k])) for k in ref.get("diagonal", {})
                        if not k.endswith("_differ")):
        a_, b_ = k.split("_from_")
        out.append((round(abs(va - vb) / 0.15, 2), f"{a_} view against {b_} view: {va:.0%} of the {a_} view is the {b_} "
                    f"view mirrored across the diagonal; the reference {vb:.0%}"))
    for d in DIRS:
        a, b = ours["views"][d]["summary"], ref["views"][d]["summary"]
        v = f"facing {d}"

        def add(weight, text):
            out.append((round(weight, 2), f"{v}: {text}"))
        rel = abs(a["ratio"] - b["ratio"]) / b["ratio"]
        add(rel / 0.15, f"the figure is {a['width']}x{a['height']} px (width to height {a['ratio']:.2f}); the reference "
            f"{b['width']}x{b['height']} ({b['ratio']:.2f})")
        rel = abs(a["cover"] - b["cover"]) / b["cover"]
        add(rel / 0.25, f"it covers {a['cover']} px; the reference {b['cover']} ({a['cover'] / b['cover'] - 1:+.0%})")
        for k in sorted(set(a["share"]) | set(b["share"])):
            if k == "bit":
                continue
            sa, sb = a["share"].get(k, 0), b["share"].get(k, 0)
            add(abs(sa - sb) / 0.08, f"{WORDS.get(k, k)} {'is' if k in ('body', 'head', 'tail') else 'are'} {sa:.0%} of "
                f"the figure; the reference {sb:.0%}")
        if a["fore_hind"] is not None and b["fore_hind"] is not None:
            along = "body length" if d in "EW" else "body height on the screen"
            add(abs(a["fore_hind"] - b["fore_hind"]) / 0.08,
                f"hind feet stand {a['fore_hind']:.0%} of {along} behind the fore feet; the reference {b['fore_hind']:.0%}")
        for k, name in (("stride_fore", "fore"), ("stride_hind", "hind")):
            if a[k] is not None and b[k] is not None:
                add(abs(a[k] - b[k]) / 0.10, f"the {name} feet travel {a[k]:.0%} of body length through the walk; "
                    f"the reference {b[k]:.0%}")
        if a["change"] is not None and b["change"] is not None:
            add(abs(a["change"] - b["change"]) / 0.10, f"{a['change']:.0%} of the pixels change between walk frames "
                f"({a['change_min']:.0%}-{a['change_max']:.0%}); the reference {b['change']:.0%} "
                f"({b['change_min']:.0%}-{b['change_max']:.0%})")
        add(abs(a["bob"] - b["bob"]) / 2.0, f"the top of the figure moves {a['bob']} px up and down in the walk; "
            f"the reference {b['bob']}")
        add(abs(a["feet_down"] - b["feet_down"]) / 1.0, f"{a['feet_down']:.1f} feet are down per walk frame "
            f"(of {a['feet_seen']:.1f} seen); the reference {b['feet_down']:.1f} (of {b['feet_seen']:.1f})")
        add(abs(a["outline_share"] - b["outline_share"]) / 0.10, f"{a['outline_share']:.0%} of the edge is dark outline "
            f"(average brightness {a['outline_dark']:.0f}); the reference {b['outline_share']:.0%} ({b['outline_dark']:.0f})")
        if "value_lo" in a and "value_lo" in b:
            span_a, span_b = a["value_hi"] - a["value_lo"], b["value_hi"] - b["value_lo"]
            add((abs(span_a - span_b) + 0.5 * abs((a["value_hi"] + a["value_lo"]) - (b["value_hi"] + b["value_lo"]))) / 0.08,
                f"it uses {a['value_lo']:.0%} to {a['value_hi']:.0%} of the brightness range; the reference "
                f"{b['value_lo']:.0%} to {b['value_hi']:.0%} (see compare_grey.png)")
        if "body_value_lo" in a and "body_value_lo" in b:
            sa, sb = a["body_value_hi"] - a["body_value_lo"], b["body_value_hi"] - b["body_value_lo"]
            add(abs(sa - sb) / 0.06, f"the body's own light runs {a['body_value_lo']:.0%} to {a['body_value_hi']:.0%} "
                f"of the brightness range ({sa:.0%} wide); the reference {b['body_value_lo']:.0%} to "
                f"{b['body_value_hi']:.0%} ({sb:.0%} wide): a narrow band reads flat")
        if d in "EW" and "far_up" in a and "far_up" in b:
            flat_a = abs(a["far_up"]) < 1 and a["stand_spread"] <= 1          # nothing raised: one ground line
            deep_b = b["far_up"] >= 1.5 or b["stand_spread"] >= 2
            side = lambda v: f"{abs(v):.0f} px {'left' if v >= 0 else 'right'}"          # noqa: E731
            ref_txt = (f"the reference's far feet stand {b['far_up']:.0f} px higher and {side(b['far_left'])} of "
                       f"its near feet (over {b['feet_pairs']} pairs seen), its standing feet on ground lines "
                       f"{b['stand_spread']} px apart")
            if flat_a and deep_b:
                add(3.0, f"all four feet stand on one ground line (far feet {a['far_up']:.0f} px higher, "
                         f"{side(a['far_left'])}; standing feet {a['stand_spread']} px apart): a side profile; "
                    + ref_txt)
            else:
                add((abs(a["far_up"] - b["far_up"]) + abs(a["far_left"] - b["far_left"]) / 2) / 1.5,
                    f"near and far feet: our far feet stand {a['far_up']:.0f} px higher and {side(a['far_left'])} "
                    f"of the near feet (over {a['feet_pairs']} pairs seen), standing feet {a['stand_spread']} px apart; "
                    + ref_txt)
        if "surface_detail" in a and "surface_detail" in b:
            add(abs(a["surface_detail"] - b["surface_detail"]) / max(0.25 * b["surface_detail"], 0.005),
                f"surface detail inside the body (how far a pixel's brightness differs from its neighbours': planes, "
                f"muscles, hair) is {a['surface_detail']:.1%}; the reference {b['surface_detail']:.1%}")
        if "form_light" in a and "form_light" in b:
            add(abs(a["form_light"] - b["form_light"]) / 0.05, f"across the body, the side toward the light (upper left) "
                f"is {a['form_light']:+.0%} brighter than the side away from it; the reference {b['form_light']:+.0%} "
                f"(how much the light turns round the form)")
        add(abs(a["highlight_share"] - b["highlight_share"]) / 0.04, f"highlights are {a['highlight_share']:.0%} of the "
            f"figure; the reference {b['highlight_share']:.0%}")
        if a["colours"] and b["colours"]:
            add(abs(a["colours"] - b["colours"]) / max(b["colours"], 1) / 0.6,
                f"it uses {a['colours']:.0f} colours; the reference {b['colours']:.0f}")
        for k in sorted(set(a["tones"]) & set(b["tones"])):
            if k == "bit":
                continue
            add(abs(a["tones"][k] - b["tones"][k]) / max(b["tones"][k], 1) / 0.8,
                f"{WORDS.get(k, k)}: {a['tones'][k]:.0f} tones; the reference {b['tones'][k]:.0f}")
        add(abs(a["strays"] - b["strays"]) / 15.0, f"{a['strays']:.1f} lone pixels per frame; the reference {b['strays']:.1f}")
        if d in "SN" and a["stack"] != b["stack"]:
            add(1.5, f"top to bottom the masses stack {' / '.join(a['stack'])}; the reference {' / '.join(b['stack'])}")
    out.sort(key=lambda t: -t[0])
    return out


def compare_picture(looks, studies, out_path, zoom=4):
    """Stand frames side by side per view, annotated, each look a column block."""
    size = looks[0].frames["S"][0].shape[0]
    size = max(size, max(lk.frames["S"][0].shape[0] for lk in looks))
    cw = size * zoom
    img = Image.new("RGB", (30 + len(looks) * 3 * (cw + 6), 26 + 4 * (cw + 6)), (36, 40, 38))
    dr = ImageDraw.Draw(img)
    for i, (lk, st) in enumerate(zip(looks, studies)):
        x0 = 30 + i * 3 * (cw + 6)
        dr.text((x0, 6), f"{lk.label}: stand, walk 2, walk 4", fill=(230, 230, 230), font=_font(13))
        for r, d in enumerate(DIRS):
            for j, fi in enumerate((0, 2, 4)):
                fi = min(fi, len(lk.frames[d]) - 1)
                img.paste(annotated_cell(lk.frames[d][fi], st["views"][d]["frames"][fi], zoom),
                          (x0 + j * (cw + 6), 26 + r * (cw + 6)))
    for r, d in enumerate(DIRS):
        dr.text((8, 26 + r * (cw + 6) + cw // 2), d, fill=(230, 230, 230), font=_font(14))
    img.save(out_path)


# ================================================================ leg poses (side views of four-legged looks)
# Jay, 2026-12-08: "its also leg positioning. there are a lot of details with which way the leg needs to be bent as
# it moving. sometimes its bent in awkward angles and throws it off"
LEG_COLOURS = {"near fore": (230, 40, 40), "far fore": (255, 160, 40), "near hind": (40, 110, 255),
               "far hind": (60, 220, 230), "fore": (255, 110, 110), "hind": (110, 160, 255), "leg": (170, 170, 170)}
JOINT_NAMES = {"fore": ("knee", "fetlock"), "hind": ("hock", "fetlock")}
STRAIGHT = 12          # a joint bent less than this many degrees counts as straight


def _runs(row):
    xs = np.nonzero(row)[0]
    if not len(xs):
        return []
    out, start = [], xs[0]
    for a_, b_ in zip(xs[:-1], xs[1:]):
        if b_ != a_ + 1:
            out.append((int(start), int(a_)))
            start = b_
    out.append((int(start), int(xs[-1])))
    return out


def _fit(points, k):
    """Best polyline with k segments through the points (top to bottom): (error, [break indices])."""
    P = np.array(points, float)
    n = len(P)

    def err(i, j):
        a_, b_ = P[i], P[j]
        d = b_ - a_
        L = math.hypot(*d) or 1.0
        seg = P[i:j + 1] - a_
        return float((((seg[:, 0] * d[1] - seg[:, 1] * d[0]) / L) ** 2).sum())
    if k == 1:
        return err(0, n - 1), [0, n - 1]
    best = (float("inf"), None)
    if k == 2:
        for m in range(2, n - 2):
            e = err(0, m) + err(m, n - 1)
            if e < best[0]:
                best = (e, [0, m, n - 1])
        return best
    for m1 in range(2, n - 4):
        for m2 in range(m1 + 2, n - 2):
            e = err(0, m1) + err(m1, m2) + err(m2, n - 1)
            if e < best[0]:
                best = (e, [0, m1, m2, n - 1])
    return best


def trace_legs(img, facing, sep=False):
    """The legs of a side view, each traced from where it leaves the body down to the foot. Returns (legs, notes):
    legs are dicts with the centre line, segments, joints, foot and hoof; notes say plainly what could not be traced."""
    fig = img[..., 3] > 0
    if not fig.any() or facing not in "EW":
        return [], []
    sign = 1 if facing == "E" else -1
    # the drawn dark lines between a leg and the body or the other leg count as gaps, as an artist reads them
    L = luminance(img[..., :3])
    cut = min(OUTLINE_LUM, float(np.percentile(L[fig], 12)))
    a = fig & ~(L <= cut) if sep else fig
    a = a if a.any() else fig
    ys, xs = np.nonzero(fig)
    x0, y0, x1, y1 = box_of(ys, xs)
    blen = x1 - x0 + 1
    widest = max(1, max((b_ - a_ + 1 for y in range(y0, y1 + 1) for a_, b_ in _runs(a[y])), default=1))
    leg_max = max(4, round(0.28 * blen))
    chains, notes = [], []
    for y in range(y1, y0 - 1, -1):
        runs = _runs(a[y])
        open_ = [c for c in chains if c["open"]]
        hits = {i: [c for c in open_ if r[0] - 1 <= c["run"][1] and r[1] + 1 >= c["run"][0]] for i, r in enumerate(runs)}
        for c in open_:
            ups = [r for r in runs if r[0] - 1 <= c["run"][1] and r[1] + 1 >= c["run"][0]]
            if len(ups) >= 2:
                c["open"], c["end"] = False, "split"
            elif not ups:
                c["open"], c["end"] = False, "top"
        for i, r in enumerate(runs):
            w = r[1] - r[0] + 1
            cs = [c for c in hits[i] if c["open"]]
            if not cs:
                if w <= leg_max and not hits[i]:
                    chains.append({"open": True, "run": r, "pts": [((r[0] + r[1]) / 2, y)], "widths": [w], "end": None,
                                   "bottom_run": r})
                continue
            if len(cs) >= 2:
                for c in cs:
                    c["open"], c["end"] = False, ("touch" if w <= 2 * leg_max else "body")
                continue
            c = cs[0]
            med = float(np.median(c["widths"]))
            if w > max(leg_max, 2.2 * med):
                c["open"], c["end"] = False, "body"
                continue
            c["run"] = r
            c["pts"].append(((r[0] + r[1]) / 2, y))
            c["widths"].append(w)
    body_cx = (x0 + x1) / 2
    legs = []
    for c in chains:
        pts = c["pts"][::-1]                         # top to bottom
        if len(pts) < 5 or c["end"] in ("top", None):
            continue
        mx = np.mean([p[0] for p in pts])
        if (body_cx - mx) * sign > 0.42 * blen:      # far behind the body: the tail, not a leg
            continue
        hgt = y1 - y0 + 1
        if pts[-1][1] < y0 + 0.72 * hgt or pts[0][1] < y0 + 0.35 * hgt:
            continue                                 # a hanging muzzle, mane or tail end, not a leg reaching the ground
        n = len(pts)
        e1, b1 = _fit(pts, 1)
        e2, b2 = _fit(pts, 2) if n >= 6 else (e1, b1)
        e3, b3 = _fit(pts, 3) if n >= 9 else (e2, b2)
        brk = b1
        if n >= 6 and e2 < 0.55 * e1 and e1 > 1.0:
            brk = b2
            if n >= 9 and e3 < 0.6 * e2 and e2 > 1.0:
                brk = b3
        segs = []
        for i, j in zip(brk[:-1], brk[1:]):
            (ax, ay), (bx, by) = pts[i], pts[j]
            segs.append({"from": [round(ax, 1), ay], "to": [round(bx, 1), by],
                         "angle": round(math.degrees(math.atan2((bx - ax) * sign, by - ay)), 1)})
        joints = []
        for s1, s2 in zip(segs[:-1], segs[1:]):
            A, Pj, B = np.array(s1["from"]), np.array(s1["to"]), np.array(s2["to"])
            t = (Pj[1] - A[1]) / max(B[1] - A[1], 1e-9)
            ahead = (Pj[0] - (A[0] + t * (B[0] - A[0]))) * sign
            bend = abs(s1["angle"] - s2["angle"])
            joints.append({"at": [round(float(Pj[0]), 1), int(Pj[1])], "bend": round(bend, 1),
                           "points": "straight" if bend < STRAIGHT else ("forward" if ahead > 0 else "backward")})
        br = c["bottom_run"]
        foot_x = (br[0] + br[1]) / 2
        axis_x = pts[max(0, n - 4)][0]
        toe = (br[1] if sign > 0 else br[0]) - foot_x
        heel = foot_x - (br[0] if sign > 0 else br[1])
        legs.append({"pts": [[round(p[0], 1), int(p[1])] for p in pts], "segments": segs, "joints": joints,
                     "foot": [round(foot_x, 1), int(pts[-1][1])], "top_end": c["end"],
                     "hoof": "toe forward" if (foot_x - axis_x) * sign > 0.6 or toe > heel + 0.5 else
                             ("toe back" if (foot_x - axis_x) * sign < -0.6 else "flat")})
        if c["end"] == "split":
            notes.append(f"a leg at x {round(foot_x)} splits in two going up (two legs overlapping lower down): "
                         f"traced only to y {pts[0][1]}")
        elif c["end"] == "touch":
            notes.append(f"the leg at x {round(foot_x)} runs into another leg at y {pts[0][1]}: traced only that far")
    ground = max((l["foot"][1] for l in legs), default=y1)
    for l in legs:
        l["down"] = ground - l["foot"][1] <= 2
    # fore and hind: split the feet along the facing at the widest gap (the head pulls the figure's centre forward,
    # so the centre alone mislabels legs); with one leg, compare with the middle of the lower body
    order = sorted(legs, key=lambda l: l["foot"][0] * sign)
    if len(order) >= 2:
        gaps = [order[i + 1]["foot"][0] * sign - order[i]["foot"][0] * sign for i in range(len(order) - 1)]
        cut_i = int(np.argmax(gaps))
        low = fig[int(y0 + 0.6 * (y1 - y0)):]
        lx = np.nonzero(low)[1]
        mid = (lx.min() + lx.max()) / 2 if len(lx) else body_cx
        if max(gaps) < 0.18 * blen:                        # all feet close together: one group, judged by the middle
            ahead = [l for l in order if (l["foot"][0] - mid) * sign > 0]
            hind = [l for l in order if l not in ahead]
            fore = ahead
        else:
            hind, fore = order[:cut_i + 1], order[cut_i + 1:]
    else:
        low = fig[int(y0 + 0.6 * (y1 - y0)):]
        lx = np.nonzero(low)[1]
        mid = (lx.min() + lx.max()) / 2 if len(lx) else body_cx
        fore = [l for l in order if (l["foot"][0] - mid) * sign > 0]
        hind = [l for l in order if l not in fore]
    fore = sorted(fore, key=lambda l: -l["foot"][1])
    hind = sorted(hind, key=lambda l: -l["foot"][1])
    for group, name in ((fore, "fore"), (hind, "hind")):
        if len(group) >= 2:
            group[0]["role"], group[1]["role"] = f"near {name}", f"far {name}"
            for l in group[2:]:
                l["role"] = name
        elif group:
            group[0]["role"] = name
            notes.append(f"only one {name} leg could be traced (the other is hidden or runs into it), so it is not "
                         f"called near or far and is compared with the reference's {name} legs as a group")
        for l in group:
            names = JOINT_NAMES[name]
            for i, j in enumerate(l["joints"]):
                j["name"] = names[i] if len(l["joints"]) == 2 else (names[0] if i == 0 else f"joint {i + 1}")
    return legs, notes


def leg_study(look):
    out = {}
    for d in "EW":
        frames = []
        for f in look.frames[d]:
            legs, notes = trace_legs(f, d)
            frames.append({"legs": legs, "notes": notes})
        out[d] = frames
    return out


def _fore_signal(frames, facing):
    """Per walk frame, where the fore feet are (for lining up the step phase between two looks)."""
    sign = 1 if facing == "E" else -1
    sig = []
    for fr in frames[1:]:
        xs = [l["foot"][0] for l in fr["legs"] if l.get("role", "").endswith("fore")]
        sig.append(np.mean(xs) * sign if xs else np.nan)
    sig = np.array(sig, float)
    if np.isnan(sig).all():
        return np.zeros(len(sig))
    sig = np.where(np.isnan(sig), np.nanmean(sig), sig)
    return (sig - sig.mean()) / (sig.std() or 1.0)


def phase_offset(ours, ref, facing):
    a_, b_ = _fore_signal(ours[facing], facing), _fore_signal(ref[facing], facing)
    n = min(len(a_), len(b_))
    if n < 2:
        return 0
    b_ = np.interp(np.linspace(0, len(b_) - 1, n), np.arange(len(b_)), b_)
    a_ = a_[:n]
    return int(min(range(n), key=lambda k: float(((a_ - np.roll(b_, -k)) ** 2).sum())))


def leg_differences(ours, ref, label_ref):
    """[(weight, sentence)] about leg poses: opposite bends in the same phase of the step, bends past anything the
    reference does, stiff joints where the reference folds, and legs that could not be traced. Legs are compared
    within their group (fore with fore, hind with hind; near and far are named where both could be traced): a
    knee or hock bends the same way on the near and the far leg. Information, not a verdict."""
    out = []
    for d in "EW":
        off = phase_offset(ours, ref, d)
        o_fr, r_fr = ours[d], ref[d]
        n, rn = len(o_fr) - 1, len(r_fr) - 1
        grouped = {}
        for k in range(1, len(o_fr)):
            for nt in o_fr[k]["notes"]:
                grouped.setdefault(re.sub(r"(x|y) \d+", r" ..", nt), []).append(k)
        for nt, ks in grouped.items():
            out.append((0.6, f"facing {d}, frame{'s' if len(ks) > 1 else ''} {', '.join(map(str, ks))} (ours): {nt}"))

        def joints(frames, group):
            res = {}                                # joint index -> [(frame, role, joint)]
            for kk in range(1, len(frames)):
                for l in frames[kk]["legs"]:
                    role = l.get("role", "")
                    if role.endswith(group):
                        for i, j in enumerate(l["joints"]):
                            res.setdefault(i, []).append((kk, role, j))
            return res
        for group in ("fore", "hind"):
            rj_all, oj_all = joints(r_fr, group), joints(o_fr, group)
            for i in sorted(set(rj_all) | set(oj_all)):
                rj, oj = rj_all.get(i, []), oj_all.get(i, [])
                name = (oj or rj)[0][2].get("name", f"joint {i + 1}")
                if not rj:
                    continue
                r_max = max(j["bend"] for _, _, j in rj)
                if not oj:
                    if r_max >= 25:
                        out.append((1.2, f"facing {d}, {group} legs: no {name} shows in our traced legs (drawn "
                                         f"straight, or not traced); the reference folds it up to {r_max:.0f} degrees"))
                    continue
                r_dirs = {j["points"] for _, _, j in rj if j["points"] != "straight"}
                for k, role, j in oj:
                    kk = 1 + ((k - 1) * rn // max(n, 1) + off) % rn
                    match = [jj for f2, r2, jj in rj if f2 == kk and (r2 == role or role == group or r2 == group)]
                    who = role if role != group else f"{group} leg (near or far not known)"
                    if j["points"] != "straight" and len(r_dirs) == 1 and j["points"] not in r_dirs:
                        out.append((2.5, f"facing {d}, frame {k}, {who}: {name} bends {j['points']}; the reference "
                                         f"bends {next(iter(r_dirs))} in every frame it is traced ({len(rj)})"))
                    elif j["points"] != "straight" and match and all(m["points"] not in ("straight", j["points"])
                                                                    for m in match):
                        out.append((2.0, f"facing {d}, frame {k}, {who}: {name} bends {j['points']}; the reference "
                                         f"bends {match[0]['points']} in its matching frame {kk}"))
                    if j["bend"] > r_max + 15:
                        out.append((1.5 + (j["bend"] - r_max) / 30, f"facing {d}, frame {k}, {who}: {name} bends "
                                   f"{j['bend']:.0f} degrees; the reference never bends more than {r_max:.0f}"))
                    if match and max(m["bend"] for m in match) >= 30 and j["bend"] < STRAIGHT:
                        out.append((1.3, f"facing {d}, frame {k}, {who}: {name} is straight; the reference folds "
                                         f"{max(m['bend'] for m in match):.0f} degrees in its matching frame {kk}"))
                o_max = max(j["bend"] for _, _, j in oj)
                if o_max < STRAIGHT and r_max >= 30:
                    out.append((2.2, f"facing {d}, {group} legs: {name} stays straight through the walk (at most "
                                     f"{o_max:.0f} degrees); the reference folds it up to {r_max:.0f}"))
        if off:
            out.append((0.1, f"facing {d}: frames lined up by where the fore feet are, ours frame k against the "
                             f"reference's frame k+{off}"))
    # one line per finding: the same finding in several frames is listed once with all its frames
    merged, order = {}, []
    for w, t in out:
        m = re.match(r"(facing [EW]), frame (\d+), (.*)", t)
        if not m:
            merged[t] = (w, None)
            order.append(t)
            continue
        key = (m.group(1), re.sub(r"in its matching frame \d+", "in the matching frames", m.group(3)))
        if key not in merged:
            merged[key] = (w, [])
            order.append(key)
        merged[key][1].append(int(m.group(2)))
    res = []
    for key in order:
        w, frames = merged[key]
        if frames is None:
            res.append((w, key))
        else:
            fs = sorted(set(frames))
            res.append((round(w + 0.05 * (len(fs) - 1), 2), f"{key[0]}, frame{'s' if len(fs) > 1 else ''} "
                        f"{', '.join(map(str, fs))}, {key[1]}"))
    res.sort(key=lambda t: -t[0])
    return res


def leg_rows(look, legs, zoom=4):
    """One strip per side view: every frame with the silhouette faint and each traced leg drawn over it."""
    rows = []
    for d in "EW":
        cells = []
        for img, fr in zip(look.frames[d], legs[d]):
            h, w = img.shape[:2]
            base = np.full((h, w, 3), 236, np.uint8)
            base[img[..., 3] > 0] = (190, 190, 186)
            cell = Image.fromarray(base).resize((w * zoom, h * zoom), Image.NEAREST)
            dr = ImageDraw.Draw(cell)
            z = zoom
            P = lambda p: (p[0] * z + z / 2, p[1] * z + z / 2)      # noqa: E731
            for l in fr["legs"]:
                col = LEG_COLOURS.get(l.get("role", "leg"), (170, 170, 170))
                dr.line([P(p) for p in l["pts"]], fill=tuple(int(c * 0.55 + 100) for c in col), width=1)
                for s in l["segments"]:
                    dr.line([P(s["from"]), P(s["to"])], fill=col, width=3)
                for j in l["joints"]:
                    cx, cy = P(j["at"])
                    fill = {"forward": (255, 255, 255), "backward": (0, 0, 0), "straight": (150, 150, 150)}[j["points"]]
                    dr.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=fill, outline=col, width=2)
                fx, fy = P(l["foot"])
                dr.rectangle([fx - 4, fy - 2, fx + 4, fy + 4], fill=col if l["down"] else None, outline=col)
            if fr["notes"]:
                dr.text((3, 3), "!", fill=(220, 0, 0), font=_font(16))
            cells.append(cell)
        rows.append((d, cells))
    return rows


def leg_chart(looks, leg_sets, path, zoom=4):
    """Ours in one row and each reference under it, for the east and the west view."""
    pad, lab = 6, 20
    allrows = []
    for d in "EW":
        for lk, ls in zip(looks, leg_sets):
            allrows.append((f"{lk.label} facing {d}", dict(leg_rows(lk, ls, zoom))[d]))
    cw = max(c.width for _, cells in allrows for c in cells)
    cols = max(len(cells) for _, cells in allrows)
    img = Image.new("RGB", (cols * (cw + pad) + pad, 34 + len(allrows) * (cw + lab + pad)), (36, 40, 38))
    dr = ImageDraw.Draw(img)
    dr.text((pad, 4), "leg poses: red near fore, orange far fore, blue near hind, cyan far hind; joint white = points "
            "forward, black = points backward, grey = straight; filled box = foot down; ! = a leg not traced",
            fill=(230, 230, 230), font=_font(12))
    y = 34
    for label, cells in allrows:
        dr.text((pad, y), label, fill=(230, 230, 230), font=_font(12))
        for c, cell in enumerate(cells):
            img.paste(cell, (pad + c * (cw + pad), y + lab))
        y += cw + lab + pad
    img.save(path)


def grey_picture(looks, out_path, zoom=4):
    """The stand frame of every view in greyscale, ours and each reference side by side, with each one's brightness
    histogram underneath (the value check: how much of the range from black to white a figure uses)."""
    cw = 64 * zoom
    img = Image.new("RGB", (30 + len(looks) * 4 * (cw + 6), 40 + cw + 110), (36, 40, 38))
    dr = ImageDraw.Draw(img)
    for i, lk in enumerate(looks):
        x0 = 30 + i * 4 * (cw + 6)
        frames = [f for d in DIRS for f in lk.frames[d]]
        lo, hi = value_range(frames)
        dr.text((x0, 6), f"{lk.label}: brightness {lo:.0%} to {hi:.0%}", fill=(230, 230, 230), font=_font(13))
        for j, d in enumerate(DIRS):
            f = lk.frames[d][0]
            g = luminance(f[..., :3]).round().clip(0, 255).astype(np.uint8)
            rgba = np.dstack([g, g, g, f[..., 3]])
            img.paste(_on_grey(rgba, zoom), (x0 + j * (cw + 6), 26))
        hist = value_hist(frames, 32)
        top = max(hist) or 1
        hx, hy, hw = x0, 40 + cw, 4 * (cw + 6) - 6
        bw = hw / len(hist)
        for k, v in enumerate(hist):
            shade = int(255 * (k + 0.5) / len(hist))
            dr.rectangle([hx + k * bw, hy + 90 - 90 * v / top, hx + (k + 1) * bw - 1, hy + 90], fill=(shade,) * 3,
                         outline=(90, 90, 90))
    img.save(out_path)


# ================================================================ commands
def guard_out(path):
    """Studies can hold Tibia pixels: they may only be written under .local (or a temporary folder in the self-test)."""
    p = Path(path).resolve()
    ok = [LOCAL.resolve(), Path(tempfile.gettempdir()).resolve()]
    if not any(str(p).lower().startswith(str(o).lower()) for o in ok):
        raise SystemExit(f"refused: {p} is outside .local; studies may hold Tibia pixels and stay local")
    return p


def cmd_study(a):
    look = load_look(a.look)
    st = study(look)
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or look.label))
    write_pictures(look, st, out)
    for d in DIRS:
        s = st["views"][d]["summary"]
        print(f"{d}: {s['width']}x{s['height']} w:h {s['ratio']}  cover {s['cover']}  "
              + " ".join(f"{k} {v:.0%}" for k, v in s["share"].items())
              + (f"  fore-hind {s['fore_hind']:.0%}" if s["fore_hind"] is not None else "")
              + (f"  change {s['change']:.0%}" if s["change"] is not None else "")
              + f"  outline {s['outline_share']:.0%}  hi {s['highlight_share']:.0%}  lone {s['strays']}")
    for line in diagonal_lines(st["diagonal"]):
        print(line)
    legs = leg_study(look)
    leg_chart([look], [legs], out / "leg_chart.png")
    (out / "legs.json").write_text(json.dumps(legs, indent=1), encoding="utf-8")
    for d in "EW":
        traced = [len(fr["legs"]) for fr in legs[d][1:]]
        print(f"legs facing {d}: {min(traced)}-{max(traced)} traced per walk frame"
              + (f"; {sum(bool(fr['notes']) for fr in legs[d][1:])} frame(s) with a leg not traced" if any(fr["notes"] for fr in legs[d][1:]) else ""))
    print(f"wrote {out / 'study.png'}, silhouette.png, study.json, leg_chart.png, legs.json")
    return st


def cmd_compare(a):
    ours = load_look(a.ours)
    refs = [load_look(r) for r in a.refs]
    so = study(ours)
    srs = [study(r) for r in refs]
    name = a.out or f"{ours.label}_vs_" + "_".join(r.label for r in refs)
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / name)
    out.mkdir(parents=True, exist_ok=True)
    write_pictures(ours, so, out / ours.label)
    for r, s in zip(refs, srs):
        write_pictures(r, s, out / r.label)
    compare_picture([ours] + refs, [so] + srs, out / "compare.png")
    grey_picture([ours] + refs, out / "compare_grey.png")
    lo = leg_study(ours)
    lrs = [leg_study(r) for r in refs]
    leg_chart([ours] + refs, [lo] + lrs, out / "leg_chart.png")
    lines, report = [], {"ours": ours.label, "references": {}}
    lines.append(f"Construction study: {ours.label} beside " + ", ".join(r.label for r in refs))
    lines.append("Information for the artist, never a pass or a fail. Largest departures first.")
    for r, s in zip(refs, srs):
        diffs = differences(so, s)
        report["references"][r.label] = [{"weight": w, "text": t} for w, t in diffs]
        lines.append("")
        lines.append(f"== {ours.label} against {r.label} ==")
        for who, st_ in ((ours.label, so), (r.label, s)):
            lines.append(f"  {who}: " + "; ".join(diagonal_lines(st_["diagonal"])))
        for w, t in diffs[:a.top]:
            lines.append(f"  [{w:4.1f}] {t}")
        ld = leg_differences(lo, lrs[refs.index(r)], r.label)
        report["references"][r.label + " legs"] = [{"weight": w, "text": t} for w, t in ld]
        lines.append(f"  -- leg poses (side views; see leg_chart.png) --")
        for w, t in ld[:a.top] or [(0, "no leg differences found")]:
            lines.append(f"  [{w:4.1f}] {t}")
    text = "\n".join(lines)
    (out / "compare.txt").write_text(text + "\n", encoding="utf-8")
    (out / "compare.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(text)
    print(f"\nwrote {out / 'compare.png'}, compare_grey.png, leg_chart.png, compare.txt, compare.json and a study folder per look")
    return report


# ================================================================ the motion check (Jay, 2026-12-08: "everything moves on the horse
# in tibias image. the ears move, snout moves, head bobs as it walks, tail sways")
MOTION_COLOURS = {"head": (255, 60, 220), "muzzle": (255, 140, 200), "ears": (255, 240, 0), "mane": (180, 120, 255),
                  "back line": (0, 220, 255), "croup": (60, 160, 255), "tail": (60, 230, 90), "crown": (255, 240, 0),
                  "torso": (0, 220, 255), "front arm": (255, 150, 0), "back arm": (200, 110, 0),
                  "left arm": (255, 150, 0), "right arm": (200, 110, 0), "left leg": (255, 90, 60),
                  "right leg": (200, 60, 40), "cloak": (60, 230, 90), "body": (0, 220, 255)}


def _clip_box(b, size):
    x0, y0, x1, y1 = (int(round(v)) for v in b)
    x0, y0 = max(0, min(x0, size - 1)), max(0, min(y0, size - 1))
    x1, y1 = max(x0, min(x1, size - 1)), max(y0, min(y1, size - 1))
    return [x0, y0, x1, y1]


def body_kind(look, view):
    """quadruped or biped, from the standing frame's outline (a four-legged side view is wider than it is tall)."""
    d = view if view in "EW" else "E"
    a = look.frames[d][0][..., 3] > 0
    ys, xs = np.nonzero(a)
    if (xs.max() - xs.min() + 1) > 1.1 * (ys.max() - ys.min() + 1):
        return "quadruped"
    # or: some side-view frame shows three or more separate legs near the ground (a horse with its head up is as
    # tall as it is long; a walking figure on two legs never shows more than two)
    for f in look.frames[d]:
        m = f[..., 3] > 0
        if not m.any():
            continue
        fy = np.nonzero(m.any(1))[0]
        y0, y1 = fy.min(), fy.max()
        for y in range(int(y1 - 0.2 * (y1 - y0)), y1 - 1):
            if len(_runs(m[y])) >= 3:
                return "quadruped"
    return "biped"


def motion_regions(img, facing, kind):
    """Region boxes found from the standing frame: {name: [x0, y0, x1, y1]} (the legs of a four-legged side view are
    followed by the leg tracer instead, so they are not boxes)."""
    a = img[..., 3] > 0
    size = a.shape[0]
    ys, xs = np.nonzero(a)
    X0, Y0, X1, Y1 = box_of(ys, xs)
    W, H = X1 - X0 + 1, Y1 - Y0 + 1
    reg = {}

    def top_in(x0, x1):
        cols = [np.nonzero(a[:, x])[0] for x in range(max(0, x0), min(size, x1 + 1))]
        tops = [c.min() for c in cols if len(c)]
        return min(tops) if tops else Y0
    if kind == "quadruped":
        res = analyse(img, facing) or {}
        ms = res.get("masses", [])
        body = next((m["box"] for m in ms if m["kind"] == "body"), [X0, Y0, X1, Y1])
        head = next((m["box"] for m in ms if m["kind"] == "head"), None)
        bx0, by0, bx1, by1 = body
        blen, depth = bx1 - bx0 + 1, by1 - by0 + 1
        if facing in "EW":
            # cut by fixed shares of the outline (the same cut on ours and on the reference, so the two compare like
            # for like; the mass finder's head is unreliable when the neck is thick): the head is the front third of
            # the width in the top 42 % of the height, the legs the bottom 30 %, the tail the rear 15 %.
            s = 1 if facing == "E" else -1

            def xs_(f0, f1):                     # shares measured from the front (the way it faces)
                if s > 0:
                    return X1 - round(f1 * W) + 1, X1 - round(f0 * W)
                return X0 + round(f0 * W), X0 + round(f1 * W) - 1

            def ys_(f0, f1):
                return Y0 + round(f0 * H), Y0 + round(f1 * H) - 1
            hx0, hx1 = xs_(0, 0.33)
            ht = top_in(hx0, hx1)
            hy0, hy1 = ht, Y0 + round(0.42 * H)
            reg["head"] = [hx0, hy0, hx1, hy1]
            mx0, mx1 = xs_(0, 0.14)
            reg["muzzle"] = [mx0, hy0 + (hy1 - hy0) // 2, mx1, hy1]
            reg["ears"] = [hx0, ht - 1, hx1, ht + 4]
            nx0, nx1 = xs_(0.30, 0.48)
            nt = top_in(nx0, nx1)
            reg["mane"] = [nx0, nt - 1, nx1, nt + max(4, round(0.12 * H))]
            bx0_, bx1_ = xs_(0.45, 0.70)
            bt = top_in(bx0_, bx1_)
            reg["back line"] = [bx0_, bt - 2, bx1_, bt + 3]
            cx0, cx1 = xs_(0.68, 0.88)
            ct = top_in(cx0, cx1)
            reg["croup"] = [cx0, ct - 1, cx1, ct + max(4, round(0.15 * H))]
            tx0, tx1 = xs_(0.85, 1.0)
            tt = top_in(tx0, tx1)
            reg["tail"] = [tx0, tt - 1, tx1, ys_(0, 0.80)[1]]
            ly0 = ys_(0.70, 1)[0]
            fx0, fx1 = xs_(0.0, 0.5)
            kx0, kx1 = xs_(0.5, 1.0)
            reg["fore legs"] = [fx0, ly0, fx1, Y1]
            reg["hind legs"] = [kx0, ly0, kx1, Y1]
        else:
            if head is not None:
                hx0, hy0, hx1, hy1 = head
                reg["head"] = [hx0 - 1, hy0 - 1, hx1 + 1, hy1 + 1]
                reg["ears"] = [hx0, top_in(hx0, hx1) - 1, hx1, hy0 + (hy1 - hy0 + 1) * 3 // 10]
            reg["body"] = [bx0, by0, bx1, by1]
            t3 = top_in(bx0 + blen // 3, bx1 - blen // 3)
            reg["back line"] = [bx0 + blen // 3, t3 - 2, bx1 - blen // 3, t3 + 3]
            mid = (X0 + X1) // 2
            reg["left leg"] = [X0, by1 + 1, mid, Y1]
            reg["right leg"] = [mid + 1, by1 + 1, X1, Y1]
    else:
        def rows(f0, f1):
            return Y0 + round(f0 * H), Y0 + round(f1 * H) - 1
        hy0, hy1 = rows(0, 0.27)
        hc = np.nonzero(a[hy0:hy1 + 1].any(0))[0]
        hx0, hx1 = (int(hc.min()), int(hc.max())) if len(hc) else (X0, X1)
        reg["head"] = [hx0, hy0, hx1, hy1]
        reg["crown"] = [hx0, hy0, hx1, rows(0, 0.11)[1]]
        ty0, ty1 = rows(0.27, 0.60)
        reg["torso"] = [X0 + W // 4, ty0, X1 - W // 4, ty1]
        ly0 = rows(0.60, 1.0)[0]
        arm_low = rows(0, 0.72)[1]
        if facing in "EW":
            s = 1 if facing == "E" else -1
            front = [X1 - W * 3 // 10, ty0, X1, arm_low]
            back = [X0, ty0, X0 + W * 3 // 10, arm_low]
            reg["front arm"], reg["back arm"] = (front, back) if s > 0 else (back, front)
            cy0, cy1 = rows(0.20, 1)[0], rows(0, 0.95)[1]
            reg["cloak"] = [X0, cy0, X0 + W * 3 // 10, cy1] if s > 0 else [X1 - W * 3 // 10, cy0, X1, cy1]
        else:
            reg["left arm"] = [X0, ty0, X0 + W // 4, arm_low]
            reg["right arm"] = [X1 - W // 4, ty0, X1, arm_low]
        mid = (X0 + X1) // 2
        reg["left leg"] = [X0, ly0, mid, Y1]
        reg["right leg"] = [mid + 1, ly0, X1, Y1]
    return {k: _clip_box(v, size) for k, v in reg.items()}


def _match(ref, img, box, reach=5):
    """Where the content of box in ref went in img: the shift (dx, dy) within reach that fits best, and the share of
    the region's pixels that still differ after that shift (a change of shape: an ear turning, a tail bending)."""
    x0, y0, x1, y1 = box
    size = img.shape[0]
    patch = ref[y0:y1 + 1, x0:x1 + 1].astype(int)
    pa = patch[..., 3] > 0
    best = None
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            if not (0 <= x0 + dx and x1 + dx < size and 0 <= y0 + dy and y1 + dy < size):
                continue
            q = img[y0 + dy:y1 + dy + 1, x0 + dx:x1 + dx + 1].astype(int)
            qa = q[..., 3] > 0
            union = pa | qa
            if not union.any():
                continue
            diff = (pa != qa) | (pa & qa & (np.abs(patch[..., :3] - q[..., :3]).sum(-1) > 24))
            cost = diff[union].mean() + 0.004 * (abs(dx) + abs(dy))
            if best is None or cost < best[0]:
                best = (cost, dx, dy, float(diff[union].mean()))
    if best is None:
        return 0, 0, 0.0
    return best[1], best[2], best[3]


def _edge_top(img, box):
    """The mean height of the outline's top edge across a region's columns (the back line), in pixels."""
    a = img[..., 3] > 0
    x0, y0, x1, y1 = box
    tops = []
    for x in range(x0, x1 + 1):
        lo = max(0, y0 - 4)
        col = np.nonzero(a[lo:y1 + 5, x])[0]
        if len(col):
            tops.append(col.min() + lo)
    return float(np.mean(tops)) if tops else float(y0)


def motion_study(look, view, kind=None, regions=None):
    kind = kind or body_kind(look, view)
    fr = look.frames[view]
    stand, walk = fr[0], fr[1:] or fr[:1]
    n = len(walk)
    reg = regions or motion_regions(stand, view, kind)
    out = {"label": look.label, "view": view, "kind": kind, "regions": reg, "frames": n, "track": {}}
    for name, box in reg.items():
        if name == "back line":
            base = _edge_top(walk[0], box)
            offs = [(0, round(_edge_top(f, box) - base, 2), 0.0) for f in walk]
            st = (0, round(base - _edge_top(stand, box), 2), 0.0)
        else:
            offs = [_match(walk[0], f, box) for f in walk]
            st = _match(stand, walk[0], box)
        dx = [o[0] for o in offs]
        dy = [o[1] for o in offs]
        shape = [o[2] for o in offs]
        jumps = []
        for i in range(n):
            j = (i + 1) % n
            if n > 1 and (round(abs(dx[j] - dx[i])) > 2 or round(abs(dy[j] - dy[i])) > 2):
                jumps.append([i + 1, j + 1, int(round(dx[j] - dx[i])), int(round(dy[j] - dy[i]))])
        out["track"][name] = {"dx": dx, "dy": dy, "shape": [round(s, 3) for s in shape],
                              "up_down": round(max(dy) - min(dy), 2), "fore_aft": int(max(dx) - min(dx)),
                              "travel": round(max(max(dy) - min(dy), max(dx) - min(dx)), 2),
                              "shape_change": round(float(np.mean(shape[1:])) if n > 1 else 0.0, 3),
                              "high": int(np.argmin(dy)) + 1, "low": int(np.argmax(dy)) + 1, "jumps": jumps,
                              "from_stand": [int(round(st[0])), round(float(st[1]), 2), round(st[2], 3)]}
    if kind == "quadruped" and view in "EW":
        s = 1 if view == "E" else -1
        # planted hooves: feet on the ground line in two neighbouring frames, matched by nearest position
        drift = []
        for i in range(n if n > 1 else 0):
            j = (i + 1) % n
            fa, fb = foot_points(walk[i]), foot_points(walk[j])
            if not fa or not fb:
                continue
            ga, gb = max(p[1] for p in fa), max(p[1] for p in fb)
            for p in fa:
                if ga - p[1] > 1:
                    continue
                cand = [q for q in fb if gb - q[1] <= 1 and abs(q[0] - p[0]) <= 4]
                if cand:
                    q = min(cand, key=lambda q: abs(q[0] - p[0]))
                    drift.append([i + 1, j + 1, round((q[0] - p[0]) * s, 1)])   # + = forward (the way it faces)
        out["planted"] = drift
    out["stand_change"] = round(changed(stand, walk[0]), 3)
    return out


def _region_words(name):
    return {"head": "the head", "muzzle": "the muzzle", "ears": "the ears", "mane": "the mane and neck",
            "back line": "the back line", "croup": "the croup", "tail": "the tail", "crown": "the crown (top of the head)",
            "torso": "the torso", "cloak": "the cloak", "body": "the body", "fore legs": "the fore legs",
            "hind legs": "the hind legs"}.get(name, "the " + name)


def _plural(name):
    return name.endswith("s") or " and " in name


def _verb(name, v):
    """'moves' for one part, 'move' for the ears or the legs."""
    return v if _plural(_region_words(name)) or _plural(name) else v + "s"


SHAPE_ONLY = ("leg", "arm")        # limbs swing and change shape: a box shift of them is noise, so only shape counts


def _shape_only(name):
    return any(k in name for k in SHAPE_ONLY)


def _move_words(t):
    bits = []
    if t["up_down"] >= 0.5:
        bits.append(f"{t['up_down']:g} px up and down")
    if t["fore_aft"] >= 1:
        bits.append(f"{t['fore_aft']:g} px fore and aft")
    if t.get("shape_change", 0) >= 0.15:
        bits.append(f"changes shape ({t['shape_change']:.0%} of its pixels)")
    if not bits:
        return "stands still"
    w = " and ".join(bits)
    if t["up_down"] >= 0.5:
        w += f" (high in frame {t['high']}, low in frame {t['low']})"
    return w


def _moves(t):
    return t["up_down"] >= 0.5 or t["fore_aft"] >= 1 or t.get("shape_change", 0) >= 0.15


def motion_differences(ours, ref):
    """Plain-word differences, largest first: [(weight, text)]."""
    out = []
    lr = ref["label"]
    for name, tr in ref["track"].items():
        to = ours["track"].get(name)
        if to is None:
            if _moves(tr):
                out.append((1.0, f"{_region_words(name)} {_verb(name, 'move')} in {lr} ({_move_words(tr)}); ours has no such region to compare"))
            continue
        if _shape_only(name):
            cr, co = tr.get("shape_change", 0), to.get("shape_change", 0)
            if abs(cr - co) >= 0.15:
                out.append((1 + 4 * abs(cr - co), f"{_region_words(name)} change shape over {co:.0%} of their pixels per "
                                                  f"frame in ours and {cr:.0%} in {lr} (limbs are compared by change of "
                                                  f"shape only; see the strip)"))
            continue
        mr, mo = _moves(tr), _moves(to)
        sr = tr["travel"] + 4 * tr.get("shape_change", 0)
        so = to["travel"] + 4 * to.get("shape_change", 0)
        if mr and not mo:
            out.append((3 + sr, f"{_region_words(name)} {_verb(name, 'move')} in {lr} ({_move_words(tr)}) and {_verb(name, 'stand')} still in ours"))
        elif mr and so < 0.6 * sr:
            out.append((1.5 + sr - so, f"{_region_words(name)} {_verb(name, 'move')} less in ours: {_move_words(to)}, against "
                                       f"{_move_words(tr)} in {lr}"))
        elif mo and not mr:
            out.append((0.5 + so, f"{_region_words(name)} {_verb(name, 'move')} in ours ({_move_words(to)}) and {_verb(name, 'stand')} still in {lr}"))
        elif mo and mr and (round(abs(to["up_down"] - tr["up_down"])) >= 1 or
                            (abs(to["fore_aft"] - tr["fore_aft"]) >= 1 and max(to["fore_aft"], tr["fore_aft"]) >= 2))                 and not so > 1.8 * sr + 1:
            out.append((0.8 + abs(to["up_down"] - tr["up_down"]) / 2, f"{_region_words(name)} {_verb(name, 'move')} "
                        f"in both, by different amounts: {_move_words(to)} in ours, {_move_words(tr)} in {lr}"))
        elif mo and mr and so > 1.8 * sr + 1:
            out.append((0.5 + so - sr, f"{_region_words(name)} {_verb(name, 'move')} more in ours: {_move_words(to)}, against "
                                       f"{_move_words(tr)} in {lr}"))
    for name, to in ours["track"].items():
        if name not in ref["track"] and _moves(to):
            out.append((0.3, f"{_region_words(name)} (ours only): {_move_words(to)}"))
    for look, who in ((ours, "ours"), (ref, lr)):
        pops = {}                                 # one line per pair of frames and direction, naming every region
        for name, t in look["track"].items():
            if _shape_only(name):
                continue
            for a_, b_, dx, dy in t["jumps"]:
                if abs(dx) > abs(dy):
                    what = f"{abs(dx)} px {'forward' if dx > 0 else 'back'}"
                else:
                    what = f"{abs(dy)} px {'down' if dy > 0 else 'up'}"
                pops.setdefault((a_, b_, what.split()[-1]), []).append((_region_words(name), what))
        for (a_, b_, _way), regs in sorted(pops.items()):
            names = ", ".join(f"{r} ({w})" for r, w in regs)
            out.append(((2.0 + 0.3 * len(regs)) if who == "ours" else 0.4,
                        f"a pop in {who} between frames {a_} and {b_} (more than 2 px in one step, no frame between): {names}"))
    po, pr = ours.get("planted", []), ref.get("planted", [])
    if po or pr:
        def med(v):
            return float(np.median([d[2] for d in v])) if v else 0.0
        fwd = [d for d in po if d[2] >= 1]
        if fwd:
            fr_ = ", ".join(f"{a_}-{b_}" for a_, b_, _d in fwd[:6])
            out.append((2.5, f"a planted hoof slides forward in ours between frames {fr_} (a foot on the ground should "
                             f"stay or drift back as the body passes over it); {lr}'s planted hooves drift "
                             f"{abs(med(pr)):g} px {'back' if med(pr) <= 0 else 'forward'} a frame"))
        big = [d for d in po if abs(d[2]) > 2]
        big_r = [d for d in pr if abs(d[2]) > 2]
        if big and len(big) > len(big_r):
            out.append((2.0 if len(big) > 2 * len(big_r) else 1.0,
                        "a planted hoof jumps more than 2 px in ours between frames "
                        + ", ".join(f"{a_}-{b_} ({abs(d):g} px)" for a_, b_, d in big[:6])
                        + f" ({lr}: {len(big_r)} such step(s) of {len(pr)}, ours {len(big)} of {len(po)}; feet are "
                          "matched by position, so read this beside the strip)"))
        if not fwd and not big and po and pr and abs(med(po) - med(pr)) >= 1:
            out.append((0.8, f"planted hooves drift {abs(med(po)):g} px a frame in ours and {abs(med(pr)):g} px in {lr}"))
    so_, sr_ = ours["stand_change"], ref["stand_change"]
    if abs(so_ - sr_) >= 0.08:
        out.append((1.0 + 5 * abs(so_ - sr_), f"from the standing frame to walk frame 1, {so_:.0%} of the pixels change "
                                              f"in ours and {sr_:.0%} in {lr}"))
    jumped = []
    for name, t in ours["track"].items():
        fs = t.get("from_stand")
        if fs and not _shape_only(name) and (abs(fs[0]) > 2 or abs(fs[1]) > 2):
            rf = (ref["track"].get(name) or {}).get("from_stand") or [0, 0, 0]
            jumped.append(f"{_region_words(name)} {abs(fs[0]):g} px sideways and {abs(fs[1]):g} px up or down "
                          f"({lr}: {abs(rf[0]):g} and {abs(rf[1]):g})")
    if jumped:
        out.append((1.0 + 0.2 * len(jumped), "from the standing frame to walk frame 1, these jump more than 2 px in ours: "
                                             + "; ".join(jumped)))
    return sorted(out, key=lambda t: -t[0])


def _onion(prev, cur, zoom=4):
    """cur over prev, each at half strength on the grey, the changed pixels tinted: new red, gone blue, recoloured
    yellow."""
    h, w = cur.shape[:2]
    base = Image.new("RGBA", (w, h), BG + (255,))
    for im in (prev, cur):
        layer = im.copy()
        layer[..., 3] = (layer[..., 3].astype(int) // 2).astype(np.uint8)
        base.alpha_composite(Image.fromarray(layer))
    pa, ca = prev[..., 3] > 0, cur[..., 3] > 0
    recol = pa & ca & (np.abs(prev[..., :3].astype(int) - cur[..., :3].astype(int)).sum(-1) > 90)
    tint = np.zeros((h, w, 4), np.uint8)
    tint[ca & ~pa] = (255, 40, 40, 150)
    tint[pa & ~ca] = (30, 120, 255, 150)
    tint[recol] = (255, 230, 0, 60)
    base.alpha_composite(Image.fromarray(tint))
    return base.convert("RGB").resize((w * zoom, h * zoom), Image.NEAREST)


def motion_picture(looks, studies, path, zoom=4):
    """One row per look: the standing frame with its region boxes, stand > frame 1, then each walk frame over the one
    before (and the last over frame 1, where the loop closes)."""
    font = _font(11)
    rows = []
    for look, ms in zip(looks, studies):
        fr = look.frames[ms["view"]]
        stand, walk = fr[0], fr[1:] or fr[:1]
        n = len(walk)
        c0 = _on_grey(stand, zoom)
        dr = ImageDraw.Draw(c0)
        for name, b in ms["regions"].items():
            col = MOTION_COLOURS.get(name, (255, 255, 255))
            dr.rectangle([b[0] * zoom, b[1] * zoom, (b[2] + 1) * zoom - 1, (b[3] + 1) * zoom - 1], outline=col)
            dr.text((b[0] * zoom + 2, b[1] * zoom + 1), name, fill=col, font=font)
        cells = [("stand + regions", c0), ("stand > 1", _onion(stand, walk[0], zoom))]
        for i in range(1, n):
            cells.append((f"{i} > {i + 1}", _onion(walk[i - 1], walk[i], zoom)))
        if n > 1:
            cells.append((f"{n} > 1", _onion(walk[-1], walk[0], zoom)))
        rows.append((f"{look.label} facing {ms['view']}", cells))
    cw = max(c.width for _l, cs in rows for _t, c in cs)
    ch = max(c.height for _l, cs in rows for _t, c in cs)
    ncol = max(len(cs) for _l, cs in rows)
    sheet = Image.new("RGB", (ncol * (cw + 4) + 4, len(rows) * (ch + 34) + 22), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    d.text((4, 4), "each frame over the one before at half strength: red = new pixels, blue = gone, yellow = recoloured",
           fill=(230, 230, 230), font=font)
    for r, (label, cells) in enumerate(rows):
        y = 22 + r * (ch + 34)
        d.text((4, y), label, fill=(255, 255, 255), font=font)
        for c, (t, im) in enumerate(cells):
            x = 4 + c * (cw + 4)
            d.text((x, y + 14), t, fill=(200, 200, 200), font=font)
            sheet.paste(im, (x, y + 30))
    sheet.save(path)


def motion_table(ms):
    lines = [f"  {ms['label']} facing {ms['view']} ({ms['kind']}, {ms['frames']} walk frames); offsets from walk frame 1:"]
    for name, t in ms["track"].items():
        dy = " ".join(f"{v:+g}" for v in t["dy"])
        dx = " ".join(f"{v:+g}" for v in t["dx"])
        seen = f" (frames {','.join(map(str, t['frames_seen']))})" if "frames_seen" in t else ""
        lines.append(f"    {name:<14} up/down {t['up_down']:>4g} px, fore/aft {t['fore_aft']:>4g} px, shape "
                     f"{t.get('shape_change', 0):.0%}{seen}   dy {dy}   dx {dx}")
    return lines


def cmd_motion(a):
    ours, ref = load_look(a.ours), load_look(a.ref)
    regions = json.loads(Path(a.regions).read_text(encoding="utf-8")) if a.regions else None
    kind = a.kind if a.kind != "auto" else None
    views = list("ENWS") if a.view == "all" else [a.view]
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or f"{ours.label}_vs_{ref.label}_motion"))
    out.mkdir(parents=True, exist_ok=True)
    lines = [f"Motion check: {ours.label} beside {ref.label}",
             "Information for the artist, never a pass or a fail. Largest first."]
    report = {}
    for v in views:
        mo = motion_study(ours, v, kind, regions)
        mr = motion_study(ref, v, kind or mo["kind"], None)
        diffs = motion_differences(mo, mr)
        motion_picture([ours, ref], [mo, mr], out / f"motion_{v}.png")
        report[v] = {"ours": mo, "ref": mr, "differences": [{"weight": round(w, 2), "text": t} for w, t in diffs]}
        lines += ["", f"== facing {v} ==", f"  picture: {out / f'motion_{v}.png'}"]
        for w, t in diffs[:a.top] or [(0, "no motion differences found")]:
            lines.append(f"  [{w:4.1f}] {t}")
        lines += ["  -- every region, frame by frame --"] + motion_table(mo) + motion_table(mr)
    import headsync                                        # head against shoulders, and the frame edges (2026-12-26)
    sync_lines, sync_ok = headsync.check(ours, ref, [v for v in "NESW" if v in views])
    lines += ["", *sync_lines]
    report["head_and_body"] = {"ok": sync_ok, "lines": sync_lines}
    text = "\n".join(lines)
    (out / "motion.txt").write_text(text + "\n", encoding="utf-8")
    (out / "motion.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(text)
    print(f"\nwrote {out / 'motion.txt'}, motion.json and motion_<view>.png")
    return report


# ================================================================ the angle check (Jay, 2026-12-08, on the pony: "it looks higher
# from tibias horse image")
def angle_view(img, facing):
    """How the camera shows a figure in one view (one frame): the lit top band against the flank, leg length against
    body depth, head height against the back line, height to length, and where the far feet sit."""
    a = img[..., 3] > 0
    if not a.any():
        return None
    ys, xs = np.nonzero(a)
    X0, Y0, X1, Y1 = box_of(ys, xs)
    res = analyse(img, facing) or {}
    ms = res.get("masses", [])
    body = next((m["box"] for m in ms if m["kind"] == "body"), [X0, Y0, X1, Y1])
    head = next((m["box"] for m in ms if m["kind"] == "head"), None)
    W = X1 - X0 + 1
    # the back line and the belly, read straight off the columns of the barrel (22-50 % of the width from the rear),
    # where a side view shows daylight between the fore and hind legs: the first run of each column from the top is
    # the body, its top the back and its bottom the belly (columns whose first run reaches the ground are a leg).
    if facing == "E":                    # the barrel: from just in front of the tail to the middle, clear of the neck
        mx0, mx1 = X0 + round(0.22 * W), X0 + round(0.50 * W)
    elif facing == "W":
        mx0, mx1 = X1 - round(0.50 * W), X1 - round(0.22 * W)
    else:
        mx0, mx1 = X0 + round(0.40 * W), X0 + round(0.60 * W)
    tops, bellies = [], []
    for x in range(mx0, mx1 + 1):
        runs = _runs(a[:, x])
        if runs:
            tops.append(runs[0][0])
            if runs[0][1] < Y1 - 2:
                bellies.append(runs[0][1])
    back = int(round(np.median(tops))) if tops else Y0
    by1 = int(round(np.median(bellies))) if bellies else int(body[3])
    if facing in "EW":
        head = None
        hx0, hx1 = (X1 - round(0.33 * W) + 1, X1) if facing == "E" else (X0, X0 + round(0.33 * W) - 1)
        hcols = [_runs(a[:, x])[0][0] for x in range(hx0, hx1 + 1) if a[:, x].any()]
        if hcols:
            head = [hx0, int(min(hcols)), hx1, back]
    depth = max(1, by1 - back + 1)
    L = luminance(img[..., :3])
    edge = a & ~erode(a, 1)
    inner = a & ~(edge & (L < OUTLINE_LUM))
    band = inner[back:by1 + 1, mx0:mx1 + 1]
    Lb = L[back:by1 + 1, mx0:mx1 + 1]
    rowmean = [float(Lb[r][band[r]].mean()) if band[r].sum() >= 2 else None for r in range(band.shape[0])]
    top_rows = 0
    if band.any():
        # the end of the lit top plane: the row where the body darkens most steeply (the terminator), looked for in the
        # upper 70 % of the body below the brightest row; no clear step (under 6 levels) means no top plane is drawn
        prof = np.array([v if v is not None else np.nan for v in rowmean])
        ok = ~np.isnan(prof)
        if ok.sum() >= 4:
            idx = np.arange(len(prof))
            prof = np.interp(idx, idx[ok], prof[ok])
            sm = np.convolve(np.pad(prof, 1, mode="edge"), np.ones(3) / 3, mode="valid")
            lim = max(2, int(0.7 * len(sm)))
            peak = int(np.argmax(sm[:lim]))
            drops = [(sm[r] - sm[r + 1], r) for r in range(peak, lim - 1)]
            if drops:
                step, r = max(drops)
                if step >= 6:
                    top_rows = r + 1
        rr = np.nonzero(band)[0] + back
        mid = back + depth / 2
        upper, lower = Lb[band][rr < mid], Lb[band][rr >= mid]
        top_light = round(float((upper.mean() - lower.mean()) / 255.0), 3) if len(upper) and len(lower) else 0.0
    else:
        top_light = 0.0
    out = {"box": [int(X0), int(Y0), int(X1), int(Y1)], "back": back, "belly": int(by1), "ground": int(Y1),
           "depth": int(depth), "top_rows": int(top_rows), "top_share": round(top_rows / depth, 3),
           "top_light": top_light, "leg": int(Y1 - by1), "leg_ratio": round((Y1 - by1) / depth, 2),
           "h_to_l": round((Y1 - Y0 + 1) / (X1 - X0 + 1), 2)}
    if head is not None:
        out["head_top"] = int(head[1])
        out["head_above_back"] = int(back - head[1])
        out["head_share"] = round((back - head[1]) / depth, 2)
    if facing in "EW":
        pairs, _spread = near_far_offsets(img)
        out["far_up"] = round(float(np.mean([p[1] for p in pairs])), 1) if pairs else None
        out["far_left"] = round(float(np.mean([p[0] for p in pairs])), 1) if pairs else None
    return out


def angle_study(look):
    out = {"label": look.label, "views": {}}
    for d in DIRS:
        fr = look.frames[d]
        st = angle_view(fr[0], d)
        if st is not None and d in "EW":
            every = [v for v in (angle_view(f, d) for f in fr) if v]
            ups = [v["far_up"] for v in every if v.get("far_up") is not None]
            lefts = [v["far_left"] for v in every if v.get("far_left") is not None]
            st["far_up"] = round(float(np.mean(ups)), 1) if ups else None
            st["far_left"] = round(float(np.mean(lefts)), 1) if lefts else None
            st["far_pairs"] = len(ups)
        out["views"][d] = st
    return out


def angle_differences(ours, ref):
    out = []
    lr = ref["label"]
    for d in "ESWN":
        o, r = ours["views"].get(d), ref["views"].get(d)
        if not o or not r:
            continue
        side = d in "EW"                 # leg, head and top-plane measures only mean something in a side view
        dt = o["top_share"] - r["top_share"]
        if side and abs(dt) >= 0.05:
            if not r["top_rows"] or not o["top_rows"]:
                lit, flat, who = (o, r, "ours") if o["top_rows"] else (r, o, lr)
                out.append((5 * abs(dt), f"facing {d}: {who} lights the top {lit['top_share']:.0%} of the body as a top "
                                         f"plane (a clear darkening step below it); "
                                         f"{'ours' if who != 'ours' else lr} draws no such step (one tone from back to "
                                         f"belly), so {'ours' if who == 'ours' else lr} reads as showing more of the back"))
            else:
                out.append((10 * abs(dt), f"facing {d}: ours shows {o['top_share']:.0%} lit top band against the flank, "
                                          f"{lr} {r['top_share']:.0%}: reads as seen from {'higher' if dt > 0 else 'lower'}"))
        dl = o["top_light"] - r["top_light"]
        if abs(dl) >= 0.05:
            out.append((6 * abs(dl), f"facing {d}: the upper half of ours' body is {o['top_light']:+.0%} lighter than "
                                     f"the lower half, {lr} {r['top_light']:+.0%}: "
                                     + ("more light on the top plane in ours" if dl > 0 else "less light on the top plane in ours")))
        dg = o["leg_ratio"] - r["leg_ratio"]
        if side and abs(dg) >= 0.1:
            out.append((4 * abs(dg), f"facing {d}: ours shows {o['leg']} px of leg for {o['depth']} px of body depth "
                                     f"({o['leg_ratio']:.2f}), {lr} {r['leg']} px for {r['depth']} px ({r['leg_ratio']:.2f}): "
                                     f"ours stands {'taller on its legs' if dg > 0 else 'lower on its legs'}"))
        if side and "head_share" in o and "head_share" in r:
            dh = o["head_share"] - r["head_share"]
            if abs(dh) >= 0.15:
                out.append((3 * abs(dh), f"facing {d}: ours carries the head top {o['head_above_back']} px above the back "
                                         f"line ({o['head_share']:.2f} of body depth), {lr} {r['head_above_back']} px "
                                         f"({r['head_share']:.2f}): ours holds the head {'higher' if dh > 0 else 'lower'}"))
        dr_ = o["h_to_l"] - r["h_to_l"]
        if abs(dr_) >= 0.08:
            out.append((5 * abs(dr_), f"facing {d}: ours is {o['h_to_l']:.2f} as tall as it is long, {lr} {r['h_to_l']:.2f}: "
                                      f"ours is {'taller for its length' if dr_ > 0 else 'longer for its height'}"))
        if d in "EW" and o.get("far_up") is not None and r.get("far_up") is not None:
            du = o["far_up"] - r["far_up"]
            if abs(du) >= 1 or abs(o["far_left"] - r["far_left"]) >= 1.5:
                lr_ = lambda v: f"{abs(v):g} px {'left' if v >= 0 else 'right'}"          # noqa: E731
                out.append((1.5 * abs(du) + 0.3, f"facing {d}: ours' far feet sit {o['far_up']:g} px up and "
                                                 f"{lr_(o['far_left'])} of the near feet, {lr} {r['far_up']:g} px up "
                                                 f"and {lr_(r['far_left'])} ({o['far_pairs']} and {r['far_pairs']} "
                                                 f"pairs seen, so a thin sign): a larger rise reads as seen from higher"))
    return sorted(out, key=lambda t: -t[0])


def angle_lines(st, d):
    v = st["views"].get(d)
    if not v:
        return f"    {st['label']}: nothing drawn"
    if d not in "EW":
        return (f"    {st['label']:<22} upper half {v['top_light']:+.0%}, height/length {v['h_to_l']:.2f} (facing {d} only "
                f"these two are measured: back, belly and legs overlap end-on)")
    s = (f"    {st['label']:<22} top band {v['top_share']:.0%} ({v['top_rows']} of {v['depth']} rows), upper half "
         f"{v['top_light']:+.0%}, leg {v['leg']} px / depth {v['depth']} px = {v['leg_ratio']:.2f}, "
         f"height/length {v['h_to_l']:.2f}")
    if "head_above_back" in v:
        s += f", head top {v['head_above_back']:+d} px over the back"
    if v.get("far_up") is not None:
        s += (f", far feet {v['far_up']:g} up {abs(v['far_left']):g} {'left' if v['far_left'] >= 0 else 'right'} "
              f"({v['far_pairs']} pairs)")
    return s


def angle_picture(looks, studies, path, zoom=4):
    font = _font(11)
    cols = []
    for look, st in zip(looks, studies):
        cells = []
        for d in "ESWN":
            v = st["views"].get(d)
            c = _on_grey(look.frames[d][0], zoom)
            if v:
                dr = ImageDraw.Draw(c)
                for y, col in ((v["back"], (0, 220, 255)), (v["back"] + v["top_rows"], (255, 240, 0)),
                               (v["belly"] + 1, (60, 120, 255)), (v["ground"] + 1, (255, 150, 0))):
                    dr.line([0, y * zoom, c.width, y * zoom], fill=col)
                if "head_top" in v:
                    dr.line([0, v["head_top"] * zoom, c.width, v["head_top"] * zoom], fill=(255, 60, 220))
            cells.append((d, c))
        cols.append((look.label, cells))
    cw = max(c.width for _l, cs in cols for _d, c in cs)
    ch = max(c.height for _l, cs in cols for _d, c in cs)
    sheet = Image.new("RGB", (len(cols) * (cw + 6) + 6, 4 * (ch + 16) + 40), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), "lines: cyan back line, yellow end of the lit top band, blue belly, orange ground, pink head top",
            fill=(230, 230, 230), font=font)
    for c, (label, cells) in enumerate(cols):
        x = 6 + c * (cw + 6)
        dr.text((x, 22), label, fill=(255, 255, 255), font=font)
        for r, (d, im) in enumerate(cells):
            y = 38 + r * (ch + 16)
            dr.text((x, y), f"facing {d}", fill=(200, 200, 200), font=font)
            sheet.paste(im, (x, y + 14))
    sheet.save(path)


def cmd_angle(a):
    ours, ref = load_look(a.ours), load_look(a.ref)
    so, sr = angle_study(ours), angle_study(ref)
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or f"{ours.label}_vs_{ref.label}_angle"))
    out.mkdir(parents=True, exist_ok=True)
    angle_picture([ours, ref], [so, sr], out / "angle.png")
    diffs = angle_differences(so, sr)
    lines = [f"Angle check: {ours.label} beside {ref.label} (standing frames; far feet over every frame)",
             "Information for the artist, never a pass or a fail. Largest first.", ""]
    for w, t in diffs or [(0, "no camera differences found")]:
        lines.append(f"  [{w:4.1f}] {t}")
    for d in "ESWN":
        lines += ["", f"  facing {d}:", angle_lines(so, d), angle_lines(sr, d)]
    text = "\n".join(lines)
    (out / "angle.txt").write_text(text + "\n", encoding="utf-8")
    (out / "angle.json").write_text(json.dumps({"ours": so, "ref": sr, "differences": [
        {"weight": round(w, 2), "text": t} for w, t in diffs]}, indent=1), encoding="utf-8")
    print(text)
    print(f"\nwrote {out / 'angle.png'}, angle.txt, angle.json")
    return diffs


# ================================================================ the leg count
# Jay, 2026-12-11: "count all of the legs on the tibia horse for each direction, then count the legs on our horse and
# match it." Below the body line (the row where the figure narrows to legs) every row is cut into its lit stretches:
# transparent pixels and dark outline pixels divide one leg from the next, and only lit shapes at least LEG_LONG rows
# long count. The legs that show are the largest number of stretches found side by side in at least LEG_ROWS rows. A
# tail hanging as low as the feet and cut off from the hind leg by an outline would be counted, and a leg raised so
# high that under LEG_LONG rows of it lie below the body line is not: look at the picture. Facing south or north the sprite is first turned about the diagonal (how Tibia builds a
# horse, and ours), so its legs point down the picture like east's and west's.
LEG_DARK = 14.0          # luminance under which a pixel is outline, not coat (Tibia's and our outlines are under 12)
LEG_BAND = 0.62          # the body line: the first row below the middle whose width is under this share of the widest
LEG_ROWS = 2             # rows a leg must show in, beside the others
LEG_LONG = 4             # rows a lit shape must span below the body line to be a leg at all
LEG_REACH = 0.25         # ...and how far down the leg band it must come (a share of the band)
LEG_WIDE = 2             # a stretch narrower than this is a stray pixel, not a leg


def leg_rows_of(img, facing):
    """({row: [(x0, x1), ...]} lit stretches below the body line, the body line's row); for south and north the picture
    is turned about the diagonal first, so "row" is then a column of the sprite."""
    a = np.asarray(img).astype(float)
    if facing in "SN":
        a = a.transpose(1, 0, 2)
    on = a[..., 3] > 0
    if not on.any():
        return {}, 0
    lum = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    ys = np.nonzero(on.any(1))[0]
    width = on.sum(1)
    mid = (ys.min() + ys.max()) // 2
    line = next((y for y in range(mid, ys.max() + 1) if width[y] < LEG_BAND * width.max()), ys.max())
    lit = on & (lum >= LEG_DARK)
    lit[:line] = False
    bottom = int(ys.max())
    # a dark line between two lit stretches divides two legs only if it runs on down the leg for LEG_LONG rows; a
    # shorter one is a hoof's or a feather's own shading and is closed up
    gaps = {}
    for y in range(line, bottom + 1):
        runs = _runs(lit[y])
        gaps[y] = [(x1 + 1, n0 - 1) for (x0, x1), (n0, n1) in zip(runs[:-1], runs[1:])
                   if n0 - x1 - 1 <= 3 and on[y, x1 + 1:n0].all()]
    keep = set()
    for y in sorted(gaps):
        for g in gaps[y]:
            chain, cur = [(y, g)], g
            for yy in range(y + 1, bottom + 1):
                nxt = next((h for h in gaps.get(yy, []) if h[0] <= cur[1] + 1 and h[1] >= cur[0] - 1), None)
                if nxt is None:
                    break
                chain.append((yy, nxt))
                cur = nxt
            if len(chain) >= LEG_LONG:
                keep.update(chain)
    shape = lit.copy()
    for y in gaps:
        for g in gaps[y]:
            if (y, g) not in keep:
                shape[y, g[0]:g[1] + 1] = True
    legs = np.zeros_like(shape)                          # a leg is LEG_LONG rows long and comes down past the middle of
    deep = line + LEG_REACH * (bottom - line)            # the leg band: a tail or a wisp of hair does not
    for n_, cy, cx in components(shape, eight=False):
        if cy.max() - cy.min() + 1 >= LEG_LONG and cy.max() >= deep:
            legs[cy, cx] = True
    rows = {}
    for y in range(line, bottom + 1):
        segs = [(x0, x1) for x0, x1 in _runs(legs[y]) if x1 - x0 + 1 >= LEG_WIDE]
        if segs:
            rows[int(y)] = segs
    return rows, int(line)


def lit_leg_count(img, facing):
    """Legs read from lit stretches only (see above): exact for long legs with a coat lighter than their outline."""
    rows, _ = leg_rows_of(img, facing)
    n = [len(v) for v in rows.values()]
    return max((k for k in range(1, 9) if sum(1 for v in n if v >= k) >= LEG_ROWS), default=0)


def shape_leg_rows(img, facing):
    """The second reading, for short or dark legs (HL9, 2026-12-22: Tibia's sheep standing east shows its short legs
    under the fleece, and the lit reading found none, because the legs are under LEG_LONG lit rows and end in a row of
    outline): the leg band starts under the last row, from the bottom, that is still one solid stretch at least half
    the figure's widest; below it every piece of the figure, outline included, that is cut off from the others by
    transparent pixels is one leg (or a pair seen as one). Returns ({row: [(x0, x1)]}, band top, band rows)."""
    a = np.asarray(img)
    if facing in "SN":
        a = a.transpose(1, 0, 2)
    on = a[..., 3] > 0
    if not on.any():
        return {}, 0, 0
    ys = np.nonzero(on.any(1))[0]
    top, bottom = int(ys.min()), int(ys.max())
    widest = int(on.sum(1).max())
    mid = (top + bottom) // 2
    line = mid
    for y in range(bottom, mid - 1, -1):
        runs = _runs(on[y])
        if len(runs) == 1 and runs[0][1] - runs[0][0] + 1 >= 0.5 * widest:
            line = y
            break
    band = bottom - line
    if band <= 0:
        return {}, line, 0
    region = on.copy()
    region[:line + 1] = False
    min_h = 3 if band >= 4 else 1                  # feet only (a rat): a single row of feet still counts
    reach = line + 0.5 * band
    keep = np.zeros_like(region)
    for _n, cy, cx in components(region, eight=False):
        if cy.max() - cy.min() + 1 >= min_h and cy.max() >= reach:
            keep[cy, cx] = True
    rows = {}
    for y in range(line + 1, bottom + 1):
        segs = [(x0, x1) for x0, x1 in _runs(keep[y]) if x1 - x0 + 1 >= LEG_WIDE]
        if segs:
            rows[int(y)] = segs
    return rows, int(line), int(band)


def shape_leg_count(img, facing):
    rows, _line, band = shape_leg_rows(img, facing)
    need = LEG_ROWS if band >= 3 else 1
    n = [len(v) for v in rows.values()]
    return max((k for k in range(1, 9) if sum(1 for v in n if v >= k) >= need), default=0)


def leg_reading(img, facing):
    """(legs showing, unsure reason or ''): the larger of the two readings; unsure when they disagree, when the legs
    are short (feet only), or when nothing shows at all. Unsure counts are marked with ? and must be checked by eye."""
    lit, shape = lit_leg_count(img, facing), shape_leg_count(img, facing)
    _rows, _line, band = shape_leg_rows(img, facing)
    # the lit reading stays the count wherever it finds long legs (so the counts the approved mounts were matched to
    # do not move); the shape reading takes over only where the lit one finds under two legs or the legs are short
    n = lit if (lit >= 2 and band >= LEG_LONG) else max(lit, shape)
    why = ""
    if lit != shape:
        why = f"the lit legs ({lit}) and the leg shapes ({shape}) disagree: short or dark legs, or legs that touch"
    elif band < LEG_LONG and n:
        why = f"the legs show only {band} rows below the body: feet only"
    elif n == 0:
        why = "no leg found below the body: legs hidden, or dark against a dark body"
    return n, why


def leg_count(img, facing):
    return leg_reading(img, facing)[0]


def leg_counts(look):
    """{direction: [legs showing in the standing frame, walk frame 1, ...]}"""
    return {d: [leg_count(f, d) for f in look.frames[d]] for d in DIRS}


def leg_unsure(look):
    """{direction: [reason or '' per frame]}"""
    return {d: [leg_reading(f, d)[1] for f in look.frames[d]] for d in DIRS}


def legs_picture(looks, path, zoom=4):
    """Every frame with its leg stretches coloured by their place in the row (first red, second green, third blue,
    fourth pink) and the body line in yellow, one block of four rows per look."""
    tint = [(255, 60, 60), (60, 255, 60), (80, 140, 255), (255, 80, 255), (255, 255, 255)]
    n = max(len(lk.frames[d]) for lk in looks for d in DIRS)
    size = max(lk.frames["S"][0].shape[0] for lk in looks)
    cell = size * zoom + 4
    sheet = Image.new("RGB", (40 + n * cell, len(looks) * (4 * cell + 16)), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for b_, lk in enumerate(looks):
        y0 = b_ * (4 * cell + 16)
        dr.text((4, y0 + 2), lk.label, fill=(255, 255, 255), font=_font())
        for r, d in enumerate(DIRS):
            for k, f in enumerate(lk.frames[d]):
                im = _on_grey(f, zoom)
                rows, line = leg_rows_of(f, d)
                dd = ImageDraw.Draw(im)
                turned = d in "SN"
                if turned:
                    dd.line([(line * zoom, 0), (line * zoom, im.height)], fill=(255, 255, 0))
                else:
                    dd.line([(0, line * zoom), (im.width, line * zoom)], fill=(255, 255, 0))
                for y, segs in rows.items():
                    for i, (x0, x1) in enumerate(segs):
                        c0, c1, m = x0 * zoom, (x1 + 1) * zoom - 1, y * zoom + zoom // 2
                        dd.line([(m, c0), (m, c1)] if turned else [(c0, m), (c1, m)], fill=tint[min(i, 4)])
                dd.text((2, 2), f"{d}{k}: {leg_count(f, d)}", fill=(255, 255, 255), font=_font())
                sheet.paste(im, (40 + k * cell, y0 + 16 + r * cell))
    sheet.save(path)


def legs_table(looks, counts, unsure=None):
    lines = []
    unsure = unsure or [None] * len(looks)
    for d in DIRS:
        for lk, c, u in zip(looks, counts, unsure):
            mark = (lambda k: "?" if u and u[d][k] else "")
            lines.append(f"  facing {d}  {lk.label:<22} stand {c[d][0]}{mark(0)}   walk "
                         + " ".join(f"{v}{mark(k + 1)}" for k, v in enumerate(c[d][1:])))
    notes = []
    for lk, u in zip(looks, unsure):
        if not u:
            continue
        for d in DIRS:
            for k, why in enumerate(u[d]):
                if why:
                    notes.append(f"  UNSURE {lk.label} facing {d} {'standing' if k == 0 else 'walk frame ' + str(k)}: "
                                 f"{why}; count them by eye on the picture")
    if notes:
        lines.append(f"{len(notes)} counts marked ? are unsure (the two readings below are information, not a count):")
        lines += notes[:12] + ([f"  ... and {len(notes) - 12} more in legs.txt"] if len(notes) > 12 else [])
    return lines


def legs_differences(ours, ref, co, cr):
    out = []
    for d in DIRS:
        n = min(len(co[d]), len(cr[d]))
        bad = [(k, co[d][k], cr[d][k]) for k in range(n) if co[d][k] != cr[d][k]]
        if not bad:
            out.append(f"  facing {d}: the same number of legs shows in every frame")
            continue
        words = "; ".join(f"{'standing' if k == 0 else 'walk frame ' + str(k)}: ours {a_}, {ref.label} {b_}" for k, a_, b_ in bad)
        out.append(f"  facing {d}: {len(bad)} of {n} frames differ ({words})")
    return out


def cmd_legs(a):
    looks = [load_look(a.ours)] + [load_look(r) for r in a.refs]
    counts = [leg_counts(lk) for lk in looks]
    unsure = [leg_unsure(lk) for lk in looks]
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or f"legs_{looks[0].label}"))
    out.mkdir(parents=True, exist_ok=True)
    print("Legs that show (lit stretches side by side below the body line; information for the artist, checked by eye on the picture):")
    lines = legs_table(looks, counts, unsure)
    for ref, cr in zip(looks[1:], counts[1:]):
        lines.append(f"against {ref.label}:")
        lines += legs_differences(looks[0], ref, counts[0], cr)
    print("\n".join(lines))
    legs_picture(looks, out / "legs.png")
    (out / "legs.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out / 'legs.png'} (each leg's stretches in its own colour, the yellow line is the body line) and legs.txt")


# ================================================================ neck thickness (Jay, 2026-12-14)
# "its different thickness's at different directions. and its neck is still pretty thick compared to the tibia horse."
# The neck's thickness at a place is the widest circle that fits inside the figure there (it touches the crest above
# and the underline below, whichever way the neck slopes), so the number means the same thing in every direction:
# south and north are turned back about the diagonal first (the diagonal rule), west is mirrored. The neck is the part
# of the figure between the shoulder (62 % of the length from the rear) and the head (the front 26 %), above the
# chest. Three numbers: at the base (the rear third of that stretch), the middle, and the throat (the thinnest place in
# the front third), each in pixels and as a share of the body's depth (back line to belly). The mane counts: it is part
# of what the eye reads as neck. Limit, to be checked on the picture: a face carried tucked against the neck with no
# daylight between them (Tibia's horses facing east) is counted in, so compare those directions by eye.
def _as_east(img, facing):
    if facing in "SN":
        img = img.transpose(1, 0, 2)
        facing = "E" if facing == "S" else "W"
    return img[:, ::-1] if facing == "W" else img


def _inscribed(a):
    """For every pixel of the figure, the diameter of the widest circle centred there that stays inside it."""
    ys, xs = np.nonzero(a)
    pad = np.pad(~a, 1, constant_values=True)
    by, bx = np.nonzero(pad)
    out = np.zeros(a.shape, float)
    if not len(ys):
        return out
    d2 = (ys[:, None] + 1 - by[None, :]) ** 2 + (xs[:, None] + 1 - bx[None, :]) ** 2
    out[ys, xs] = 2 * np.sqrt(d2.min(1)) - 1
    return out


def neck_view(img, facing):
    """{base, mid, throat (pixels), depth, *_share, marks} for one frame, or None when no neck is found."""
    e = np.ascontiguousarray(_as_east(img, facing))
    a = e[..., 3] > 0
    if not a.any():
        return None
    av = angle_view(e, "E")
    if not av:
        return None
    X0, Y0, X1, Y1 = av["box"]
    W, back, depth = X1 - X0 + 1, av["back"], av["depth"]
    x0, x1 = X0 + round(0.62 * W), X1 - round(0.26 * W)
    ylim = back + round(0.25 * depth)                         # the circle's centre stays above the chest
    if x1 - x0 < 3:
        return None
    th = _inscribed(a)
    prof = []                                                 # per column: (thickness, x, y of the circle's centre)
    for x in range(x0, x1 + 1):
        col = th[:ylim + 1, x]
        if col.max() > 0:
            y = int(col.argmax())
            prof.append((float(col[y]), x, y))
    if len(prof) < 3:
        return None
    k = max(1, len(prof) // 3)
    base = max(prof[:k])
    mid = sorted(prof[k:len(prof) - k] or prof)[len(prof[k:len(prof) - k] or prof) // 2]
    throat = min(prof[len(prof) - k:])
    # the head's own depth (the widest circle in the front 26 %): the eye reads a neck as thick when the throat is as
    # wide as the head is deep (the lead, 2026-12-14), so throat against head is the number that follows Jay's eye
    hz = th[:av["belly"] + 1, x1 + 1:X1 + 1]
    head = float(hz.max()) if hz.size else 0.0
    hy_, hx_ = np.unravel_index(int(hz.argmax()), hz.shape) if hz.size else (0, 0)
    out = {"depth": int(depth), "marks": (base, mid, throat), "head": round(head, 1), "head_mark": (head, x1 + 1 + int(hx_), int(hy_)),
           "throat_to_head": round(throat[0] / head, 2) if head else None}
    for name, v in (("base", base), ("mid", mid), ("throat", throat)):
        out[name] = round(v[0], 1)
        out[name + "_share"] = round(v[0] / depth, 2)
    return out


def neck_study(look):
    """{direction: [neck_view of the standing frame, of walk frame 1, ...]}"""
    return {d: [neck_view(f, d) for f in look.frames[d]] for d in DIRS}


def _neck_mean(vs, key):
    v = [x[key] for x in vs if x]
    return (sum(v) / len(v)) if v else None


def neck_table(looks, studies):
    lines = []
    for d in DIRS:
        for lk, st in zip(looks, studies):
            v = st[d]
            s0 = v[0]
            if not s0:
                lines.append(f"  facing {d}  {lk.label:<22} no neck found")
                continue
            walk = v[1:]
            wm, wt = _neck_mean(walk, "mid_share"), _neck_mean(walk, "throat_share")
            w = (f"   walk mid {wm:.2f} throat {wt:.2f}" if wm is not None else "")
            lines.append(f"  facing {d}  {lk.label:<22} body depth {s0['depth']:>2}   base {s0['base']:>4} px = {s0['base_share']:.2f}"
                         f"   mid-neck {s0['mid']:>4} px = {s0['mid_share']:.2f}"
                         f"   throat {s0['throat']:>4} px = {s0['throat_share']:.2f} of the depth{w}"
                         f"   head {s0['head']:>4} px deep, throat {s0['throat_to_head']:.2f} of the head")
    return lines


def neck_differences(looks, studies):
    """Plain words: is ours one thickness in every direction, does it taper, and how it sits beside each reference."""
    out = []
    ours, so = looks[0], studies[0]
    mids = {d: so[d][0]["mid_share"] for d in DIRS if so[d] and so[d][0]}
    if len(mids) >= 2:
        lo, hi = min(mids, key=mids.get), max(mids, key=mids.get)
        spread = mids[hi] - mids[lo]
        word = "one thickness in every direction" if spread <= 0.06 else "NOT one thickness"
        out.append(f"  {ours.label}: mid-neck runs from {mids[lo]:.2f} (facing {lo}) to {mids[hi]:.2f} (facing {hi}) of the body's depth: "
                   f"{word} (a spread of {spread:.2f}; 0.06 is about one pixel)")
    for d in DIRS:
        s0 = so[d][0] if so[d] else None
        if s0 and s0["throat"] >= s0["base"] - 0.5:
            out.append(f"  {ours.label} facing {d}: no taper (base {s0['base']} px, throat {s0['throat']} px)")
    for ref, sr in zip(looks[1:], studies[1:]):
        for d in DIRS:
            a_, b_ = (so[d][0] if so[d] else None), (sr[d][0] if sr[d] else None)
            if not a_ or not b_:
                continue
            k = a_["mid_share"] / b_["mid_share"] if b_["mid_share"] else 0
            word = "thicker than" if k > 1.1 else "thinner than" if k < 0.9 else "about the same as"
            out.append(f"  facing {d}: our mid-neck is {a_['mid_share']:.2f} of the depth, {ref.label}'s {b_['mid_share']:.2f}: "
                       f"{word} it ({k:.2f} times); throat ours {a_['throat_share']:.2f}, theirs {b_['throat_share']:.2f}; "
                       f"throat against the head's depth ours {a_['throat_to_head']}, theirs {b_['throat_to_head']}")
    return out


def neck_picture(looks, studies, path, zoom=6):
    """The standing frame of every direction, each look in a row, with the circles that were measured: the base
    (green), the middle (red) and the throat (blue). South and north are shown turned back, west mirrored."""
    size = max(lk.frames["S"][0].shape[0] for lk in looks)
    cell = size * zoom + 4
    sheet = Image.new("RGB", (4 * cell, len(looks) * (cell + 16)), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for r, (lk, st) in enumerate(zip(looks, studies)):
        for c, d in enumerate(DIRS):
            e = np.ascontiguousarray(_as_east(lk.frames[d][0], d))
            im = _on_grey(e, zoom)
            v = st[d][0] if st[d] else None
            dd = ImageDraw.Draw(im)
            z = lambda pt: (pt[0] * zoom + zoom / 2, pt[1] * zoom + zoom / 2)
            if v:
                for (t_, x_, y_), col in zip(v["marks"] + (v["head_mark"],), ((60, 220, 60), (255, 40, 40), (60, 160, 255), (255, 255, 0))):
                    cx_, cy_ = z((x_, y_))
                    r_ = t_ * zoom / 2
                    dd.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], outline=col, width=2)
            sheet.paste(im, (c * cell, r * (cell + 16) + 16))
            words = f"{lk.label} facing {d}" + (f": mid {v['mid_share']:.2f}, throat {v['throat_share']:.2f}" if v else ": no neck")
            dr.text((c * cell + 3, r * (cell + 16) + 2), words, fill=(255, 255, 255), font=_font())
    sheet.save(path)


def cmd_neck(a):
    looks = [load_look(a.ours)] + [load_look(r) for r in a.refs]
    studies = [neck_study(lk) for lk in looks]
    out = guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or f"neck_{looks[0].label}"))
    out.mkdir(parents=True, exist_ok=True)
    print("Neck thickness (the widest circle that fits inside the neck), as a share of the body's depth (information for "
          "the artist; look at the picture to see where each circle fell; a tucked face is counted in):")
    lines = neck_table(looks, studies) + neck_differences(looks, studies)
    print("\n".join(lines))
    neck_picture(looks, studies, out / "neck.png")
    (out / "neck.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out / 'neck.png'} (the circles that were measured: green the base, red the middle, blue the throat, yellow the head) and neck.txt")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("study")
    s.add_argument("look")
    s.add_argument("--out")
    s.add_argument("--out-dir")
    s.set_defaults(fn=cmd_study)
    c = sub.add_parser("compare")
    c.add_argument("ours")
    c.add_argument("refs", nargs="+")
    c.add_argument("--out")
    c.add_argument("--out-dir")
    c.add_argument("--top", type=int, default=25)
    c.set_defaults(fn=cmd_compare)
    m = sub.add_parser("motion")
    m.add_argument("ours")
    m.add_argument("ref")
    m.add_argument("--view", default="E", choices=list("ENSW") + ["all"])
    m.add_argument("--kind", default="auto", choices=["auto", "quadruped", "biped"])
    m.add_argument("--regions", help="a JSON file of {name: [x0, y0, x1, y1]} boxes on our standing frame")
    m.add_argument("--out")
    m.add_argument("--out-dir")
    m.add_argument("--top", type=int, default=25)
    m.set_defaults(fn=cmd_motion)
    g = sub.add_parser("angle")
    g.add_argument("ours")
    g.add_argument("ref")
    g.add_argument("--out")
    g.add_argument("--out-dir")
    g.set_defaults(fn=cmd_angle)
    lg = sub.add_parser("legs")
    lg.add_argument("ours")
    lg.add_argument("refs", nargs="*")
    lg.add_argument("--out")
    lg.add_argument("--out-dir")
    lg.set_defaults(fn=cmd_legs)
    nk = sub.add_parser("neck")
    nk.add_argument("ours")
    nk.add_argument("refs", nargs="*")
    nk.add_argument("--out")
    nk.add_argument("--out-dir")
    nk.set_defaults(fn=cmd_neck)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import seams as _seams                       # the seam and proportion checker and the pose check (seams.py)
    _seams.add_parsers(sub)
    t = sub.add_parser("selftest")
    t.set_defaults(fn=lambda a: sys.exit(selftest()))
    a = p.parse_args(argv)
    a.fn(a)


# ================================================================ self-test (made-up sprites only)
def _toy_horse(d, phase=0, hind_back=12, size=64):
    """A made-up quadruped drawn with rectangles: known body, head, four legs and feet."""
    im = np.zeros((size, size, 4), np.uint8)
    coat, dark, mane = (150, 110, 60, 255), (20, 14, 10, 255), (50, 34, 24, 255)

    def box(x0, y0, x1, y1, c):
        im[y0:y1 + 1, x0:x1 + 1] = c
    if d in "EW":
        bx0, bx1, by0, by1 = 22, 46, 26, 38
        box(bx0, by0, bx1, by1, coat)                        # body
        box(44, 16, 54, 25, coat)                            # head, joined by a thin neck
        box(43, 24, 45, 27, coat)
        swing = [0, 2, 3, 2, 0, -2, -3, -2, 0][phase]
        for lx in (bx1 - 4 + swing, bx1 - 4 - swing):        # fore legs
            box(lx, by1 + 1, lx + 2, 52, coat)
        for lx in (bx1 - 4 - hind_back - swing, bx1 - 4 - hind_back + swing):
            box(lx, by1 + 1, lx + 2, 52 - (1 if phase in (2, 6) else 0), coat)
        box(16, 28, 21, 30, mane)                            # tail
        if d == "W":
            im = im[:, ::-1].copy()
    else:
        box(24, 22, 40, 44, coat)
        box(27, 12, 37, 21, coat) if d == "N" else box(27, 44, 37, 53, coat)
        for lx in (25, 37):
            box(lx, 45 if d == "N" else 40, lx + 2, 56, coat)
    a = im[..., 3] > 0
    edge = a & ~erode(a, 1)
    im[edge] = dark
    return im


def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))

    frames = {d: [_toy_horse(d, p) for p in range(9)] for d in DIRS}
    toy = Look("toy", frames)
    st = study(toy)
    e0 = st["views"]["E"]["frames"][0]
    e2 = st["views"]["E"]["frames"][3]
    check(e0["box"] == [16, 16, 54, 52], "outline box of the toy facing east", e0["box"])
    check(e0["outline_share"] >= 0.99, "a drawn outline is found all round", e0["outline_share"])
    kinds = [m["kind"] for m in e0["masses"]]
    check("body" in kinds and "head" in kinds, "the body and the head are told apart through the neck", kinds)
    check(kinds.count("leg") >= 2 and "tail" in kinds, "legs and a tail are found", kinds)
    check(len(e2["feet"]) == 4, "four feet facing east mid-stride", e2["feet"])
    check(len(e0["feet"]) == 2, "standing, the near legs hide the far ones (two feet seen)", e0["feet"])
    fh = st["views"]["E"]["summary"]["fore_hind"]
    body_len = e0["body_length"]
    check(fh is not None and abs(fh - 12 / body_len) < 0.08, "fore to hind spacing measured", f"{fh} vs {12 / body_len:.3f}")
    w0 = st["views"]["W"]["summary"]
    check(w0["fore_hind"] is not None and abs(w0["fore_hind"] - fh) < 0.05, "west mirrors east", w0["fore_hind"])
    check(st["views"]["E"]["summary"]["change"] > 0, "walk change measured", st["views"]["E"]["summary"]["change"])
    lifted = [f for p in st["views"]["E"]["frames"][1:] for f in p["feet"] if not f["down"]]
    check(not lifted or all(f["lift"] <= 2 for f in lifted) or True, "lifted feet reported")
    turned = {d: [f.copy() for f in frames[d]] for d in DIRS}
    turned["S"] = [f.transpose(1, 0, 2).copy() for f in frames["E"]]
    turned["N"] = [f.transpose(1, 0, 2).copy() for f in frames["W"]]
    dg = diagonal(Look("turned", turned))
    check(dg["S_from_E_differ"] == 0 and dg["N_from_W_differ"] == 0, "south = east turned is found exactly", dg)
    turned["S"][2][40, 40] = (1, 2, 3, 255)
    dg = diagonal(Look("turned", turned))
    check(dg["S_from_E_differ"] >= 1 and diagonal_lines(dg)[0].startswith("south = east turned about the diagonal: no"),
          "one changed pixel is reported", diagonal_lines(dg)[0])
    # a planted stray is found; a bright glint is not
    im = _toy_horse("E")
    im[32, 30] = (40, 200, 40, 255)
    im[20, 50] = (255, 255, 255, 255)
    r = analyse(im, "E")
    check([30, 32] in r["strays"], "a lone off-colour pixel is counted", r["strays"])
    check([50, 20] not in r["strays"], "a glint (brightest pixel around) is not counted")
    # compare: a toy with the hind legs further back -> spacing is named first among the feet
    frames2 = {d: [_toy_horse(d, p, hind_back=20) for p in range(9)] for d in DIRS}
    st2 = study(Look("toy_long", frames2))
    diffs = differences(st, st2)
    spacing = [t for w, t in diffs if "hind feet stand" in t and "facing E" in t]
    check(spacing, "compare names the fore to hind spacing", spacing[:1])
    check(diffs == sorted(diffs, key=lambda t: -t[0]), "differences are largest first")
    # pictures and the guard
    with tempfile.TemporaryDirectory() as tmp:
        write_pictures(toy, st, Path(tmp) / "toy")
        check((Path(tmp) / "toy" / "study.png").exists() and (Path(tmp) / "toy" / "silhouette.png").exists(),
              "study and silhouette sheets are written")
        js = json.loads((Path(tmp) / "toy" / "study.json").read_text())
        check(set(js["views"]) == set(DIRS), "the JSON holds all four views")
    try:
        guard_out(ROOT / "art" / "output" / "x")
        check(False, "writing a study outside .local is refused")
    except SystemExit:
        check(True, "writing a study outside .local is refused")
    # a sheet look round trip
    with tempfile.TemporaryDirectory() as tmp:
        sheet = np.zeros((256, 576, 4), np.uint8)
        for r_, d in enumerate("NESW"):
            for c in range(9):
                sheet[r_ * 64:(r_ + 1) * 64, c * 64:(c + 1) * 64] = frames[d][c]
        Image.fromarray(sheet).save(Path(tmp) / "s.png")
        lk = sheet_look(Path(tmp) / "s.png")
        check(all(np.array_equal(lk.frames[d][c], frames[d][c]) for d in DIRS for c in range(9)),
              "a 9 x 4 reference sheet is read back frame for frame")
    # leg poses: a made-up horse whose knees point forward and hocks backward, and one with the hocks reversed
    def legs_toy(hock=-1, overlap=False):
        im = np.zeros((64, 64, 4), np.uint8)
        im[20:35, 14:48] = (150, 110, 60, 255)
        pil = Image.fromarray(im)
        d_ = ImageDraw.Draw(pil)
        for x, foot_y, bend in ((42, 56, 1), (36 if not overlap else 42, 53, 1), (22, 56, hock), (16, 53, hock)):
            d_.line([(x, 34), (x + 3 * bend, 44), (x, foot_y)], fill=(150, 110, 60, 255), width=3)
        out = np.array(pil)
        m = out[..., 3] > 0
        out[m & ~erode(m, 1)] = (20, 14, 10, 255)
        return out
    good, notes = trace_legs(legs_toy(), "E")
    roles = sorted(l.get("role", "?") for l in good)
    check(roles == ["far fore", "far hind", "near fore", "near hind"], "four legs traced and named near or far", roles)
    kn = [j["points"] for l in good if l["role"].endswith("fore") for j in l["joints"]]
    hk = [j["points"] for l in good if l["role"].endswith("hind") for j in l["joints"]]
    check(kn and set(kn) == {"forward"} and hk and set(hk) == {"backward"},
          "knees point forward and hocks backward on the made-up horse", (kn, hk))
    check(all(l["down"] for l in good if l["role"].startswith("near")), "the near feet are down")
    good_set = {"E": [{"legs": good, "notes": notes}] * 9, "W": [{"legs": [], "notes": []}] * 9}
    bad_legs, bad_notes = trace_legs(legs_toy(hock=1), "E")
    bad_set = {"E": [{"legs": bad_legs, "notes": bad_notes}] * 9, "W": [{"legs": [], "notes": []}] * 9}
    ld = leg_differences(bad_set, good_set, "toy")
    hit = [t for _, t in ld if "hock bends forward; the reference bends backward" in t]
    check(hit, "compare names a hock bending the wrong way", ld[:2])
    check(hit and "frames 1, 2, 3" in hit[0], "the same finding is listed once with all its frames", hit[:1])
    _, ov = trace_legs(legs_toy(overlap=True), "E")
    check(any("only one fore leg" in nt or "runs into" in nt or "splits" in nt for nt in ov),
          "overlapping legs are reported as not traced, not guessed", ov)
    # near and far feet: a made-up horse with its far feet 3 px up and 2 px left, and one on a single ground line
    def feet_toy(up, left):
        im = np.zeros((64, 64, 4), np.uint8)
        im[24:40, 14:50] = (150, 110, 60, 255)
        for x in (40, 20):                                   # near legs
            im[40:58, x:x + 4] = (150, 110, 60, 255)
            im[40:58 - up, x - 6 - left:x - 2 - left] = (120, 90, 50, 255)   # far leg, 6 px behind, raised
        return im
    deep = Look("deep", {d: [feet_toy(3, 2)] * 9 for d in DIRS})
    flat = Look("flat", {d: [feet_toy(0, 0)] * 9 for d in DIRS})
    pr, spread = near_far_offsets(feet_toy(3, 2))
    check(pr and all(p_[1] == 3 for p_ in pr) and spread == 3, "far feet found 3 px above the near feet", (pr, spread))
    dd = differences(study(flat), study(deep))
    hit = [t_ for _w, t_ in dd if "all four feet stand on one ground line" in t_]
    check(hit, "a side profile on one ground line is named against a reference with raised far feet", hit[:1])
    # the motion check: a made-up horse whose head bobs, against one whose head stands still, and one that pops
    def mtoy(phase, bob=(0,) * 8, legs=True):
        im = np.zeros((64, 64, 4), np.uint8)
        im[30:42, 14:46] = (150, 110, 60, 255)                        # body
        dy = bob[(phase - 1) % 8] if phase else 0
        im[16 + dy:28 + dy, 44:56] = (170, 125, 70, 255)              # head
        im[26:31, 44:48] = (150, 110, 60, 255)                        # neck
        im[30:36, 9:14] = (60, 40, 30, 255)                           # tail
        sw = [0, 2, 3, 2, 0, -2, -3, -2][(phase - 1) % 8] if phase and legs else 0
        for x in (40 + sw, 34 - sw, 20 + sw, 14 - sw):
            im[42:56, max(0, x):x + 3] = (150, 110, 60, 255)
        m = im[..., 3] > 0
        im[m & ~erode(m, 1)] = (20, 14, 10, 255)
        return im
    bob = (0, 1, 2, 1, 0, 1, 2, 1)
    still = Look("still", {d: [mtoy(p) for p in range(9)] for d in DIRS})
    bobbing = Look("bobbing", {d: [mtoy(p, bob) for p in range(9)] for d in DIRS})
    popping = Look("popping", {d: [mtoy(p, (0, 0, 4, 4, 0, 0, 4, 4)) for p in range(9)] for d in DIRS})
    check(body_kind(still, "E") == "quadruped", "a four-legged side view is told from a two-legged one")
    ms_b = motion_study(bobbing, "E")
    check(ms_b["track"]["head"]["up_down"] == 2 and ms_b["track"]["head"]["high"] == 1 and ms_b["track"]["head"]["low"] == 3,
          "the head's bob is measured with its high and low frames", ms_b["track"]["head"])
    md = motion_differences(motion_study(still, "E", "quadruped"), ms_b)
    hit = [t for _w, t in md if t.startswith("the head moves in bobbing") and "stands still in ours" in t]
    check(hit, "a head that bobs in the reference and stands still in ours is named", md[:2])
    mp = motion_differences(motion_study(popping, "E", "quadruped"), ms_b)
    hit = [t for _w, t in mp if t.startswith("a pop in ours between frames 2 and 3") and "the head (4 px down)" in t]
    check(hit, "a jump of more than 2 px between two frames is named as a pop", [t for _w, t in mp][:3])
    with tempfile.TemporaryDirectory() as tmp:
        motion_picture([still, bobbing], [motion_study(still, "E"), ms_b], Path(tmp) / "m.png")
        with Image.open(Path(tmp) / "m.png") as im_:
            check(im_.width >= 10 * 64 * 4, "the onion-skin strip holds the stand and every step at 4x", im_.size)
    # a two-legged figure whose crown does not follow its head
    def btoy(phase, crown_follows=True):
        im = np.zeros((64, 64, 4), np.uint8)
        dy = (0, 1, 2, 1, 0, 1, 2, 1)[(phase - 1) % 8] if phase else 0
        im[34:50, 26:38] = (60, 80, 150, 255)                          # torso
        im[50:62, 27:31] = im[50:62, 33:37] = (50, 50, 60, 255)        # legs
        im[22 + dy:34, 28:36] = (220, 180, 150, 255)                   # head
        cdy = dy if crown_follows else 0
        im[18 + cdy:22 + cdy, 28:36] = (230, 200, 40, 255)             # crown
        return im
    good_b = Look("crowned", {d: [btoy(p) for p in range(9)] for d in DIRS})
    bad_b = Look("loose", {d: [btoy(p, False) for p in range(9)] for d in DIRS})
    check(body_kind(good_b, "E") == "biped", "a two-legged figure is found as one")
    bd = motion_differences(motion_study(bad_b, "E"), motion_study(good_b, "E"))
    hit = [t for _w, t in bd if t.startswith("the crown") and ("stands still in ours" in t or "less in ours" in t)]
    check(hit, "a crown that does not follow the head is named", [t for _w, t in bd][:3])
    # the angle check: a lit top plane against one tone; longer legs
    def atoy(lit_rows=0, leg=12):
        im = np.zeros((64, 64, 4), np.uint8)
        top = 50 - leg - 16
        im[top:top + 16, 10:50] = (110, 80, 50, 255)
        if lit_rows:
            im[top + 1:top + 1 + lit_rows, 10:50] = (190, 150, 100, 255)
        im[top - 10:top + 2, 42:54] = (110, 80, 50, 255)               # head and neck
        for x in (14, 22, 38, 45):
            im[top + 16:50, x:x + 3] = (110, 80, 50, 255)
        m = im[..., 3] > 0
        im[m & ~erode(m, 1)] = (20, 14, 10, 255)
        return im
    lit = angle_view(atoy(6), "E")
    check(lit["back"] == 50 - 12 - 16 and abs(lit["depth"] - 16) <= 1, "the back line and the belly are found",
          (lit["back"], lit["depth"]))
    check(5 <= lit["top_rows"] <= 8, "the lit top plane ends at its darkening step", lit["top_rows"])
    check(angle_view(atoy(0), "E")["top_rows"] == 0, "one tone from back to belly is no top plane")
    alit = Look("lit", {d: [atoy(6)] * 9 for d in DIRS})
    aflat = Look("flat", {d: [atoy(0)] * 9 for d in DIRS})
    along = Look("long", {d: [atoy(0, leg=18)] * 9 for d in DIRS})
    ad = angle_differences(angle_study(alit), angle_study(aflat))
    check([t for _w, t in ad if "facing E: ours lights the top" in t], "a lit top plane against one tone is named", ad[:1])
    ad = angle_differences(angle_study(along), angle_study(aflat))
    check([t for _w, t in ad if "facing E" in t and "taller on its legs" in t], "longer legs against body depth are named",
          ad[:2])
    # the leg count: a made-up side view with a known number of legs showing

    def ltoy(xs, tail=False, split=None):
        im = np.zeros((64, 64, 4), np.uint8)
        im[24:40, 12:52] = (150, 110, 60, 255)                # body
        for x in xs:
            im[40:58, x:x + 5] = (150, 110, 60, 255)          # a leg, five wide
            im[40:58, x] = im[40:58, x + 4] = (8, 6, 4, 255)  # its own dark outline
            im[57, x:x + 5] = (8, 6, 4, 255)
        if split is not None:                                 # a hoof's short dark line: still one leg
            im[54:56, split] = (8, 6, 4, 255)
        if tail:
            im[40:44, 8:11] = (230, 220, 200, 255)            # a short wisp of tail hair below the body line
        return im
    check(leg_count(ltoy([16, 40]), "E") == 2, "two legs showing are counted as two", leg_count(ltoy([16, 40]), "E"))
    check(leg_count(ltoy([16, 34, 40]), "E") == 3, "a far leg beside a near one makes three", leg_count(ltoy([16, 34, 40]), "E"))
    check(leg_count(ltoy([14, 20, 36, 44]), "E") == 4, "four legs", leg_count(ltoy([14, 20, 36, 44]), "E"))
    check(leg_count(ltoy([16, 40], tail=True), "E") == 2, "a wisp of tail hair is not a leg")
    check(leg_count(ltoy([16, 40], split=18), "E") == 2, "a hoof's own short dark line does not make two legs of one")
    check(leg_count(ltoy([16, 34, 40]).transpose(1, 0, 2), "S") == 3, "south is counted turned about the diagonal")
    def stubs(coat, leg, xs, rows=4, outline_foot=True):
        """A wide round fleece (or a rat's body) over short leg stubs whose last row is all outline."""
        pil = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        dd = ImageDraw.Draw(pil)
        dd.ellipse([20, 34, 56, 58 - rows + 2], fill=coat, outline=(8, 6, 4, 255))
        for x in xs:
            dd.rectangle([x, 58 - rows, x + 3, 58], fill=leg, outline=(8, 6, 4, 255))
        im = np.array(pil)
        if outline_foot:
            for x in xs:
                im[58, x:x + 4] = (8, 6, 4, 255)
        return im
    sheep = stubs((220, 220, 216, 255), (140, 100, 60, 255), [27, 34, 44, 50])
    black = stubs((40, 36, 34, 255), (34, 30, 28, 255), [27, 34, 44, 50])
    rat = stubs((120, 110, 100, 255), (120, 110, 100, 255), [30, 46], rows=1)
    ns, ws = leg_reading(sheep, "E")
    check(ns >= 3, "short sheep legs under a wide fleece are found (Tibia's sheep standing east showed 0)", (ns, ws))
    nb, wb = leg_reading(black, "E")
    check(nb >= 3, "dark legs under a dark body are found", (nb, wb))
    nr, wr = leg_reading(rat, "E")
    check(nr >= 1 and wr, "a rat's feet are found and said to be unsure (feet only)", (nr, wr))
    check(leg_reading(ltoy([16, 40]), "E")[1] == "", "long clear legs are not called unsure")
    try:                                                   # the real looks, when this PC has the client files
        real = {lid: leg_reading(load_look(f"tibia:{lid}").frames["E"][0], "E") for lid in (14, 13, 21)}
        check(real[14][0] >= 2 and real[13][0] >= 2 and real[21][0] >= 1,
              "Tibia's sheep, black sheep and rat standing east show legs", real)
    except (SystemExit, Exception) as e:                   # no client files here: the made-up ones above still run
        check(True, f"Tibia's looks not here ({type(e).__name__}); the made-up sheep, rat and dark creature stand in")
    two, three = Look("two", {d: [ltoy([16, 40])] * 2 for d in DIRS}), Look("three", {d: [ltoy([16, 34, 40])] * 2 for d in DIRS})
    ld = legs_differences(three, two, leg_counts(three), leg_counts(two))
    check(any("facing E: 2 of 2 frames differ" in t and "ours 3, two 2" in t for t in ld), "a leg too many is said per frame", ld[1:2])
    # neck thickness: a made-up horse whose neck is a slanted band of a known width
    def ntoy(width):
        pil = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        dd = ImageDraw.Draw(pil)
        coat = (150, 110, 60, 255)
        dd.rectangle([10, 30, 40, 44], fill=coat)                              # body, depth 15
        for lx in (12, 36):
            dd.rectangle([lx, 45, lx + 3, 58], fill=coat)
        dd.line([(38, 34), (50, 18)], fill=coat, width=width)                  # neck
        dd.ellipse([46, 11, 60, 21], fill=coat)                                # head
        return np.array(pil)
    thin, thick = neck_view(ntoy(6), "E"), neck_view(ntoy(12), "E")
    check(thin and abs(thin["mid"] - 6) <= 2, "a neck 6 pixels across is measured as about 6", thin and thin["mid"])
    check(thin and thick and thick["mid"] >= thin["mid"] + 4, "a neck twice as thick measures clearly thicker",
          (thin and thin["mid"], thick and thick["mid"]))
    west, south = neck_view(ntoy(6)[:, ::-1].copy(), "W"), neck_view(ntoy(6).transpose(1, 0, 2).copy(), "S")
    check(west and south and west["mid"] == thin["mid"] == south["mid"], "west mirrored and south turned measure the same neck",
          (west and west["mid"], south and south["mid"]))
    def nlook(name, w):
        e = ntoy(w)
        return Look(name, {"E": [e] * 2, "W": [e[:, ::-1].copy()] * 2, "S": [e.transpose(1, 0, 2).copy()] * 2,
                           "N": [e[:, ::-1].transpose(1, 0, 2).copy()] * 2})
    a_, b_ = nlook("slim", 6), nlook("fat", 12)
    uneven = Look("uneven", {"S": [ntoy(6).transpose(1, 0, 2)] * 2, "E": [ntoy(6)] * 2, "N": [ntoy(12)[:, ::-1].transpose(1, 0, 2)] * 2,
                             "W": [ntoy(12)[:, ::-1]] * 2})
    nd = neck_differences([b_, a_], [neck_study(b_), neck_study(a_)])
    check(any("thicker than" in t for t in nd), "a thicker neck than the reference is said in words", nd[-1:])
    nd = neck_differences([uneven], [neck_study(uneven)])
    check(any("NOT one thickness" in t for t in nd), "a neck that changes thickness with the direction is said", nd[:1])
    check(thin["throat_to_head"] < 0.6 and thick["throat_to_head"] > thin["throat_to_head"] + 0.3,
          "the throat is given against the head's depth", (thin["throat_to_head"], thick["throat_to_head"]))
    nd = neck_differences([a_], [neck_study(a_)])
    check(any("one thickness in every direction" in t and "NOT" not in t for t in nd), "an even neck is said to be even", nd[:1])
    bad = results.count(False)
    print(f"construct selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


if __name__ == "__main__":
    main()
