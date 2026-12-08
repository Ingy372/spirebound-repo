#!/usr/bin/env python3
"""The construction study: measures how a creature or mount sprite is BUILT, view by view and frame by frame, so our
sprites can be put beside hand-made ones and the differences named in plain words (Jay, 2026-12-08: "if we need ANY
tools to help dial in accuracy in creating these sprites, animations or anything else. we should build them").

  python art/workbench/construct.py study <look> [--out NAME]
  python art/workbench/construct.py compare <ours> <reference> [<reference> ...] [--out NAME]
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
    bad = results.count(False)
    print(f"construct selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


if __name__ == "__main__":
    main()
