#!/usr/bin/env python3
"""The 2D puppet rig: draw each body part once as finished pixel art, then pose it for every frame.

After five rounds the Fell Pony rendered from a 3D model still read lumpy beside Tibia's horse (Jay: "rough in
comparison"; legs "bent in awkward angles"). Hand-made sprites are clean pixel shapes drawn once and moved, so for
creatures and mounts we can stop rendering the animal and draw it: parts drawn at final size, posed by a rig.

  python art/workbench/puppet.py new   <name>                       a starting rig.json for the parts in parts/
  python art/workbench/puppet.py seed  <name> --from tibia:435      walk angles and body bob from a reference's legs
  python art/workbench/puppet.py build <name> [--out DIR]           frames, passes, meta, sheet and walk loops
  python art/workbench/puppet.py view  <name> [--ref tibia:435] [--bones]
  python art/workbench/puppet.py selftest

A puppet is a folder, art/puppets/<name>/:
  parts/<part>.png          one part at final size, drawn in the EAST view (as seen in game, lean included),
                            with its own closed dark outline
  parts/<part>@<deg>.png    optional hand-drawn replacement, used when the part's angle on screen is within
                            `replace_tolerance` degrees (default 10) of <deg>; it is turned by the difference only
  parts_w/<part>.png        optional WEST part set (drawn facing west). Without it the east frame is mirrored, which
                            is only a stand-in: Tibia's west is its own drawing (a left-right flip of its east matches
                            48-60% on the horses, because the lean changes side), so `build` warns
  rig.json                  the rig (below)

rig.json:
  {"name": ..., "canvas": 64, "root": "barrel", "root_at": [x, y],      where the root's pivot sits in the canvas
   "walk_frames": 8, "replace_tolerance": 10, "outline": [r, g, b] (optional: the colour that closes outlines),
   "parts": {"barrel": {"image": "barrel.png", "pivot": [x, y], "z": 0},
             "near_fore_upper": {"image": ..., "pivot": [x, y], "parent": "barrel", "at": [x, y], "z": 5,
                                 "rest": 0, "darken": 1.0}, ...},
   "frames": {"stand": {"root": [dx, dy], "angles": {part: deg}}, "walk": [ {...} x walk_frames ]}}
  pivot: the pixel of the part's own image it turns about. at: where that pivot sits in the PARENT's image.
  z: draw order, higher on top (far legs under the barrel, near legs over it). rest: the angle the part is drawn at
  (0 = hanging straight down for a leg). darken: multiply the colours (far legs a tone darker from the near image).
  Angles are relative to the parent, in degrees; positive turns the part counter-clockwise on screen: in the east view
  a hanging leg swings forward and a neck lifts.

Leg part names the seeder knows: <near|far>_<fore|hind>_<upper|lower|hoof>. Other parts (barrel, neck, head, mane,
forelock, tail, saddle, blanket, bridle ...) are posed by hand in rig.json.

Turning keeps the pixel art clean: the part is enlarged 8 times with Scale2x (EPX, three passes: diagonal edges stay
crisp), turned by point sampling the enlarged copy (RotSprite's method), so every pixel is one of the part's own colours
and nothing is blended; then any edge pixel of the turned part that is not the part's outline colour is set to it, so
the outline stays closed. Where turning still looks bad (a folded leg), draw a replacement for that angle.

`build` writes the same files the Blender pipeline writes, in art/output/<name>/ (or --out): frames/<D>_<i>.png for
N E S W and frames 0 (stand) to 8, passes/<D>_<i>_id|normal|depth.png (the part map, so check_creature.py and the
workbench read parts), meta.json (parts, "palette": the puppet's name, supersample 1, diagonal_views), the sheet and
walk loops. South is east turned about the diagonal and north is west turned (art/QUADRUPED_RULES.md). The colours
of each part are written to art/puppets/<name>/ramps.json; `puppet.py palette <name>` adds them to
art/pipeline/palette.json as the puppet's own ramp set (needed by check_creature.py; it only adds its own entry).
`view` and `seed` read Tibia's sprites only for pictures and numbers (angles and timing, never pixels); their pictures
go under .local/review/tools/puppet/.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import construct as C  # noqa: E402

ROOT = C.ROOT
PUPPETS = ROOT / "art" / "puppets"
OUTPUT = ROOT / "art" / "output"
VIEW_OUT = C.LOCAL / "review" / "tools" / "puppet"
DIRS = "NESW"
SHEET_ROWS = "SENW"
BG = (196, 194, 188)
GIF_MS = 110
LEG = re.compile(r"(near|far)_(fore|hind)_(upper|lower|hoof)$")


# ================================================================ pixel-art-safe turning
def _keys(img):
    a = img.astype(np.uint32)
    return (a[..., 0] << 24) | (a[..., 1] << 16) | (a[..., 2] << 8) | a[..., 3]


def scale2x(img):
    """EPX / Scale2x: doubles a sprite, rounding diagonal steps without inventing colours."""
    k = _keys(img)
    P = np.pad(k, 1, mode="edge")
    A, B, Cc, D = P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1]      # up, right, left, down
    E = k
    e0 = np.where((Cc == A) & (Cc != D) & (A != B), A, E)
    e1 = np.where((A == B) & (A != Cc) & (B != D), B, E)
    e2 = np.where((D == Cc) & (D != B) & (Cc != A), Cc, E)
    e3 = np.where((B == D) & (B != A) & (D != Cc), D, E)
    h, w = k.shape
    out = np.zeros((h * 2, w * 2), np.uint32)
    out[0::2, 0::2], out[0::2, 1::2], out[1::2, 0::2], out[1::2, 1::2] = e0, e1, e2, e3
    res = np.zeros((h * 2, w * 2, 4), np.uint8)
    res[..., 0], res[..., 1], res[..., 2], res[..., 3] = out >> 24, (out >> 16) & 255, (out >> 8) & 255, out & 255
    return res


def turn(img, angle, pivot, outline=None):
    """Turn a part by `angle` degrees (counter-clockwise on screen) about `pivot` (x, y in the image).
    Returns (turned image, (x, y) of the pivot in it). Only the part's own colours appear."""
    a = img
    if abs(angle) < 0.01:
        return img.copy(), (float(pivot[0]), float(pivot[1]))
    big = scale2x(scale2x(scale2x(a)))                     # 8x
    S = 8
    h, w = a.shape[:2]
    th = math.radians(angle)
    c, s = math.cos(th), math.sin(th)
    px, py = pivot[0] + 0.5, pivot[1] + 0.5               # pixel centre
    corners = [(-px, -py), (w - px, -py), (-px, h - py), (w - px, h - py)]
    rot = [(x * c + y * s, -x * s + y * c) for x, y in corners]
    x0 = math.floor(min(r[0] for r in rot)) - 1
    y0 = math.floor(min(r[1] for r in rot)) - 1
    x1 = math.ceil(max(r[0] for r in rot)) + 1
    y1 = math.ceil(max(r[1] for r in rot)) + 1
    W, H = x1 - x0, y1 - y0
    vv, uu = np.mgrid[0:H, 0:W]
    X = uu + x0 + 0.5                                     # output pixel centres, relative to the pivot
    Y = vv + y0 + 0.5
    sx = X * c - Y * s + px                               # inverse turn back into the source
    sy = X * s + Y * c + py
    bx, by = np.floor(sx * S).astype(int), np.floor(sy * S).astype(int)
    ok = (bx >= 0) & (by >= 0) & (bx < w * S) & (by < h * S)
    out = np.zeros((H, W, 4), np.uint8)
    out[ok] = big[by[ok], bx[ok]]
    out[out[..., 3] == 0] = 0
    if outline is not None:
        close_outline(out, outline)
    return out, (-x0 - 0.5, -y0 - 0.5)


def edge_colour(img):
    """The colour a part's outline is drawn in: the commonest colour on its edge, if most of the edge is one dark one."""
    m = img[..., 3] > 0
    if not m.any():
        return None
    edge = m & ~C.erode(m, 1)
    cols = [tuple(int(v) for v in p) for p in img[edge][:, :3]]
    if not cols:
        return None
    best = max(set(cols), key=cols.count)
    if cols.count(best) / len(cols) >= 0.6 and C.luminance(np.array(best)) < 110:
        return best
    return None


def close_outline(img, colour):
    m = img[..., 3] > 0
    edge = m & ~C.erode(m, 1)
    img[edge, :3] = colour
    img[edge, 3] = 255


# ================================================================ the rig
class Puppet:
    def __init__(self, name, root=None):
        self.name = name
        self.dir = (root or PUPPETS) / name
        rp = self.dir / "rig.json"
        if not rp.exists():
            raise SystemExit(f"no rig at {rp} (puppet.py new {name} writes a starting one)")
        self.rig = json.loads(rp.read_text(encoding="utf-8"))
        self.canvas = int(self.rig.get("canvas", 64))
        self.tol = float(self.rig.get("replace_tolerance", 10))
        self.parts = self.rig["parts"]
        self._shade_preview = False
        self.root = self.rig.get("root") or next(p for p, d in self.parts.items() if not d.get("parent"))
        self.sets = {"E": self._load_set(self.dir / "parts", False)}
        self.stale = self._stale_check()
        self.has_west = (self.dir / "parts_w").is_dir()
        if self.has_west:
            self.sets["W"] = self._load_set(self.dir / "parts_w", True)

    def _stale_check(self):
        """Parts redrawn since the rig was made: a part image whose size differs from the size the rig recorded, or
        a parts.json layout whose positions no longer match the rig (re-run `puppet.py new`, then set groups again)."""
        notes = []
        for part, d in self.parts.items():
            P = self.sets["E"].get(part)
            if P is not None and d.get("size") and list(d["size"]) != [int(P["img"].shape[1]), int(P["img"].shape[0])]:
                notes.append(f"{part} is {P['img'].shape[1]}x{P['img'].shape[0]} px now; the rig was made for "
                             f"{d['size'][0]}x{d['size'][1]}")
        lay = self.dir / "parts.json"
        if self.rig.get("layout") == "parts.json" and lay.exists():
            fresh = rig_from_layout(self.dir, json.loads(lay.read_text(encoding="utf-8")))
            for part, d in fresh["parts"].items():
                old = self.parts.get(part)
                if old is None:
                    notes.append(f"{part} is in parts.json but not in the rig")
                    continue
                if old.get("pivot") != d.get("pivot") or old.get("at", None) != d.get("at", None):
                    notes.append(f"{part}: pivot or position in parts.json differs from the rig")
            for part in self.parts:
                if part not in fresh["parts"]:
                    notes.append(f"{part} is in the rig but no longer in parts.json")
        return notes

    def _load_set(self, folder, flip):
        """{part: {"img", "pivot", "outline", "alts": {deg: (img, pivot)}}}; west sets are flipped to face east."""
        out = {}
        for part, d in self.parts.items():
            p = folder / d.get("image", f"{part}.png")
            if not p.exists():
                if flip:
                    continue
                raise SystemExit(f"{self.name}: missing part image {p}")
            img = np.array(Image.open(p).convert("RGBA"))
            if d.get("darken", 1.0) != 1.0:
                img = img.copy()
                img[..., :3] = np.clip(np.rint(img[..., :3] * float(d["darken"])), 0, 255).astype(np.uint8)
            piv = list(d["pivot"])
            alts = {}
            for q in folder.glob(f"{Path(d.get('image', part + '.png')).stem}@*.png"):
                m = re.search(r"@(-?\d+(?:\.\d+)?)\.png$", q.name)
                if m:
                    deg = float(m.group(1))
                    ai = np.array(Image.open(q).convert("RGBA"))
                    if d.get("darken", 1.0) != 1.0:
                        ai[..., :3] = np.clip(np.rint(ai[..., :3] * float(d["darken"])), 0, 255).astype(np.uint8)
                    ap = list((d.get("pivots") or {}).get(m.group(1), piv))
                    alts[deg] = (ai, ap)
            if flip:
                w = img.shape[1]
                img = img[:, ::-1].copy()
                piv = [w - 1 - piv[0], piv[1]]
                alts = {-k: (v[0][:, ::-1].copy(), [v[0].shape[1] - 1 - v[1][0], v[1][1]]) for k, v in alts.items()}
            hp = (shade_settings(self.rig).get("height") or {}).get(part)
            height_img = None
            if hp and (self.dir / hp).exists():
                g = np.array(Image.open(self.dir / hp).convert("L"))
                height_img = np.zeros((*g.shape, 4), np.uint8)
                height_img[..., 0] = g
                height_img[..., 3] = np.where(img[..., 3] > 0, 255, 0) if g.shape == img.shape[:2] else 255
                if flip:
                    height_img = height_img[:, ::-1].copy()
            own = self.own_outline(part)
            out[part] = {"img": img, "pivot": piv, "alts": alts, "height": height_img,
                         "outline": (edge_colour(img) or (tuple(self.rig["outline"]) if self.rig.get("outline") else None))
                         if own else None}
        return out

    # ---------------------------------------------------------- outlines: per part, or drawn on the assembled figure
    @property
    def assembled(self):
        """Outline drawn after assembly when the rig names skin groups (parts then come without outlines)."""
        return bool(self.rig.get("groups"))

    def group_of(self, part):
        for g, spec in (self.rig.get("groups") or {}).items():
            if part in (spec.get("parts", []) if isinstance(spec, dict) else spec):
                return g
        return part                                   # a part in no group is a group of its own

    def own_outline(self, part):
        """A part that brings its own drawn outline (hair, ears): its pixels are kept as drawn and its outline is
        closed again after turning. Without skin groups every part is drawn this way."""
        if not self.assembled:
            return True
        return self.parts[part].get("outline") == "own"

    def group_colour(self, g):
        spec = (self.rig.get("groups") or {}).get(g)
        if isinstance(spec, dict) and spec.get("outline"):
            return tuple(spec["outline"])
        return tuple(self.rig.get("outline", (30, 20, 17)))

    def outline_figure(self, img, idmap):
        """Draw the outline on the assembled figure: on its silhouette, and wherever a part in front meets a part of
        a different skin group behind it; parts of one group join with no line. Lines take the front group's outline
        colour. "outline_side": "inside" (default: the line replaces the front part's edge pixel, the silhouette stays
        as drawn) or "outside" (the line goes on the pixel next to it, so the figure grows by one pixel)."""
        names = list(self.parts)
        n = len(names)
        z = np.array([-1e9] + [float(self.parts[p].get("z", 0)) + names.index(p) * 1e-3 for p in names])
        groups = [""] + [self.group_of(p) for p in names]
        gid = {g: i for i, g in enumerate(dict.fromkeys(groups))}
        gnum = np.array([gid[g] for g in groups])
        own = np.array([False] + [self.own_outline(p) for p in names])
        colour = {i: self.group_colour(groups[i]) for i in range(1, n + 1)}
        zm, gm = z[idmap], gnum[idmap]
        H, W = idmap.shape
        out, ids = img.copy(), idmap.copy()
        inside = self.rig.get("outline_side", "inside") != "outside"
        pad_id = np.pad(idmap, 1)
        pad_z = np.pad(zm, 1, constant_values=-1e9)
        pad_g = np.pad(gm, 1, constant_values=-1)
        shifts = ((0, 1), (2, 1), (1, 0), (1, 2))
        if inside:
            line = np.zeros((H, W), bool)
            for sy, sx in shifts:
                nz, ng = pad_z[sy:sy + H, sx:sx + W], pad_g[sy:sy + H, sx:sx + W]
                nid = pad_id[sy:sy + H, sx:sx + W]
                line |= (idmap > 0) & ((nid == 0) | ((nz < zm) & (ng != gm)))
            line &= ~own[idmap]
            for y, x in zip(*np.nonzero(line)):
                out[y, x, :3] = colour[int(idmap[y, x])]
                out[y, x, 3] = 255
        else:
            best_z = np.full((H, W), -1e9)
            best_id = np.zeros((H, W), int)
            for sy, sx in shifts:
                nz, ng = pad_z[sy:sy + H, sx:sx + W], pad_g[sy:sy + H, sx:sx + W]
                nid = pad_id[sy:sy + H, sx:sx + W]
                cand = (nid > 0) & ~own[nid] & (nz > zm) & (ng != gm) & (nz > best_z)
                best_z = np.where(cand, nz, best_z)
                best_id = np.where(cand, nid, best_id)
            for y, x in zip(*np.nonzero(best_id)):
                out[y, x, :3] = colour[int(best_id[y, x])]
                out[y, x, 3] = 255
                if idmap[y, x] == 0:
                    ids[y, x] = best_id[y, x]
        return out, ids

    def frame_spec(self, i):
        fr = self.rig.get("frames", {})
        if i == 0:
            return fr.get("stand", {})
        walk = fr.get("walk", [])
        return walk[(i - 1) % len(walk)] if walk else fr.get("stand", {})

    @property
    def n_walk(self):
        return int(self.rig.get("walk_frames", len(self.rig.get("frames", {}).get("walk", [])) or 8))

    def world(self, i):
        """Each part's world angle and the canvas position of its pivot in frame i (east view)."""
        spec = self.frame_spec(i)
        ang = spec.get("angles", {})
        root_off = spec.get("root", [0, 0])
        out = {}

        def place(part):
            if part in out:
                return out[part]
            d = self.parts[part]
            local = float(ang.get(part, 0.0))
            par = d.get("parent")
            if not par:
                rx, ry = self.rig.get("root_at", [self.canvas // 2, self.canvas // 2])
                out[part] = (local, (rx + root_off[0], ry + root_off[1]))
                return out[part]
            pw, ppos = place(par)
            pp = self.parts[par]["pivot"]
            at = d.get("at", pp)
            dx, dy = at[0] - pp[0], at[1] - pp[1]
            th = math.radians(pw)
            x = ppos[0] + dx * math.cos(th) + dy * math.sin(th)
            y = ppos[1] - dx * math.sin(th) + dy * math.cos(th)
            out[part] = (pw + local, (x, y))
            return out[part]
        for p in self.parts:
            place(p)
        return out

    def pose(self, i, view="E", ids=False):
        """The frame as an RGBA array (east view; west from its own set), and the part-number map if ids=True."""
        parts_set = self.sets.get(view, self.sets["E"])
        wd = self.world(i)
        img = np.zeros((self.canvas, self.canvas, 4), np.uint8)
        idmap = np.zeros((self.canvas, self.canvas), np.int32)
        sh = shade_settings(self.rig) if (self.rig.get("shading") or self._shade_preview) else None
        heights = np.zeros((self.canvas, self.canvas))
        gmasks, painted = {}, []
        names = list(self.parts)
        order = sorted(names, key=lambda p: (self.parts[p].get("z", 0), names.index(p)))
        for part in order:
            if part not in parts_set:
                continue
            P = parts_set[part]
            a, pos = wd[part]
            on_screen = a + float(self.parts[part].get("rest", 0))
            src, piv, turn_by = P["img"], P["pivot"], a
            if P["alts"]:
                deg = min(P["alts"], key=lambda k: abs(k - on_screen))
                if abs(deg - on_screen) <= self.tol:
                    src, piv = P["alts"][deg]
                    turn_by = on_screen - deg
            t, tp = turn(src, turn_by, piv, P["outline"])
            ox = int(math.floor(pos[0] - tp[0] + 0.5))      # always round half up: Python's round() rounds half
            oy = int(math.floor(pos[1] - tp[1] + 0.5))      # to even, which would jitter a part as the body moves
            h, w = t.shape[:2]
            ys, xs = np.nonzero(t[..., 3] > 0)
            Y, X = ys + oy, xs + ox
            ok = (Y >= 0) & (X >= 0) & (Y < self.canvas) & (X < self.canvas)
            img[Y[ok], X[ok]] = t[ys[ok], xs[ok]]
            idmap[Y[ok], X[ok]] = names.index(part) + 1
            if sh is not None:
                g = self.group_of(part)
                gmasks.setdefault(g, np.zeros((self.canvas, self.canvas), bool))[Y[ok], X[ok]] = True
                if P.get("height") is not None and src is P["img"]:
                    extra, _ = turn(P["height"], turn_by, piv)
                    if extra.shape == t.shape:
                        hf = part_height(self, part, t, extra, sh)
                        painted.append((names.index(part) + 1, Y[ok], X[ok], hf[ys[ok], xs[ok]]))
        if sh is not None:
            # one height field per skin group, from the whole group's outline (parts that join without a line are
            # one surface, so no seam of light where the neck meets the barrel); hand-painted heights win
            for g, gmask in gmasks.items():
                members = [p for p in names if self.group_of(p) == g]
                r = (sh["roundness"].get(g) if g in sh["roundness"] else
                     float(np.mean([roundness_of(p, sh) for p in members])))
                hf = inflate(gmask, float(r))
                sel = np.isin(idmap, [names.index(p) + 1 for p in members])
                heights[sel] = hf[sel]
            for pid, Ys, Xs, hv in painted:
                keep = idmap[Ys, Xs] == pid
                heights[Ys[keep], Xs[keep]] = hv[keep]
            img = shade_frame(self, img, idmap, heights, sh)
        if self.assembled:
            img, idmap = self.outline_figure(img, idmap)
        return (img, idmap) if ids else img

    def bones(self, i):
        """Lines from each part's pivot to its children's pivots (for the viewer)."""
        wd = self.world(i)
        return [(wd[d["parent"]][1], wd[p][1]) for p, d in self.parts.items() if d.get("parent")], \
               [wd[p][1] for p in self.parts]


# ================================================================ volume shading (Jay: "tibias horse looks drawn but it somehow has depth")
SHADE_DEFAULTS = {"strength": 0.7, "light": [-0.62, -0.78, 0.75], "roundness": {"default": 0.6}, "cast": 0.22,
                  "cast_offset": 2, "bounce": 0.10, "depth": 0.12, "highlight": 0.08, "widen": {}, "height": {}}
ROUND_HINTS = {"barrel": 0.95, "haunch": 0.95, "muzzle": 0.9, "head": 0.8, "neck": 0.75, "mane": 0.2, "tail": 0.25,
               "forelock": 0.2, "hoof": 0.4, "ear": 0.4}


def shade_settings(rig):
    s = {**SHADE_DEFAULTS, **(rig.get("shading") or {})}
    s["roundness"] = {**SHADE_DEFAULTS["roundness"], **(s.get("roundness") or {})}
    return s


def roundness_of(part, sh):
    r = sh["roundness"]
    if part in r:
        return float(r[part])
    for key, v in ROUND_HINTS.items():             # sensible starting values by name; the rig overrides them
        if key in part:
            return v
    return float(r.get("default", 0.6))


def inflate(mask, roundness):
    """A height field from a part's outline: distance to the edge, shaped toward a dome by `roundness` (0 flat
    ridge, 1 round). Returns heights in pixels (the dome's height is its radius times the roundness)."""
    d = np.zeros(mask.shape, float)
    if not mask.any():
        return d
    # true (Euclidean) distance to the outside, so the light has no diamond-shaped bands
    pad = np.pad(mask, 1)
    outside = np.argwhere(~pad)
    border = outside[[pad[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].any() for y, x in outside]] - 1
    inside = np.argwhere(mask)
    dist = np.sqrt(((inside[:, None, :] - border[None, :, :]) ** 2).sum(-1)).min(1) if len(border) else         np.ones(len(inside))
    d[mask] = dist
    k = float(d.max())
    # a light blur inside the outline smooths the steps between pixel distances
    acc, wsum = np.zeros_like(d), np.zeros_like(d)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            acc += np.roll(np.roll(d * mask, dy, 0), dx, 1)
            wsum += np.roll(np.roll(mask.astype(float), dy, 0), dx, 1)
    d = np.where(mask, acc / np.maximum(wsum, 1e-9), 0)
    t = np.clip(d / k, 0, 1)                         # small at the edge, 1 at the core
    dome = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    return k * (roundness * dome + (1 - roundness) * 0.35 * t)


def shade_frame(pp, img, idmap, heights, sh):
    """Light the assembled figure: per part normals from its own height field, light from the upper left, a core
    shadow before the lower edge with a thin bounce light, shadows cast by front parts on the parts behind, far
    parts darker by depth, a highlight on top planes. The light is turned into each colour's brightness and the
    nearest colour of the part's own group palette is used, so hand-drawn strokes and markings stay (only their
    surrounding light changes) and no colour is invented."""
    names = list(pp.parts)
    H, W = idmap.shape
    fig = idmap > 0
    if not fig.any():
        return img
    L = np.array(sh["light"], float)
    L /= np.linalg.norm(L)
    # normals, each part from its own heights only (no slope across a seam between parts)
    nx = np.zeros((H, W))
    ny = np.zeros((H, W))
    gnum0 = {g: i for i, g in enumerate(dict.fromkeys(pp.group_of(p) for p in names))}
    gsurf = np.array([-1] + [gnum0[pp.group_of(p)] for p in names])[idmap]
    for y, x in zip(*np.nonzero(fig)):
        pid = gsurf[y, x]
        h0 = heights[y, x]

        def hv(yy, xx):
            if 0 <= yy < H and 0 <= xx < W and idmap[yy, xx] and gsurf[yy, xx] == pid:
                return heights[yy, xx]
            return None
        l_, r_, u_, d_ = hv(y, x - 1), hv(y, x + 1), hv(y - 1, x), hv(y + 1, x)
        gx = ((r_ if r_ is not None else h0) - (l_ if l_ is not None else h0)) / (2 if (l_ is not None and r_ is not None) else 1)
        gy = ((d_ if d_ is not None else h0) - (u_ if u_ is not None else h0)) / (2 if (u_ is not None and d_ is not None) else 1)
        if l_ is None and r_ is not None:
            gx = max(gx, 0.6)                       # the part's own left edge falls away to the left
        if r_ is None and l_ is not None:
            gx = min(gx, -0.6)
        if u_ is None and d_ is not None:
            gy = max(gy, 0.6)
        if d_ is None and u_ is not None:
            gy = min(gy, -0.6)
        nx[y, x], ny[y, x] = -gx, -gy
    nz = np.ones((H, W))
    norm = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    lam = (nx * L[0] + ny * L[1] + nz * L[2]) / norm          # -1..1
    flat = L[2]                                               # a plane facing the viewer: the part's middle tone
    v = 0.5 + 0.5 * np.where(lam >= flat, (lam - flat) / max(1 - flat, 1e-6), (lam - flat) / (1 + flat))
    zarr = np.array([-1e9] + [float(pp.parts[p].get("z", 0)) for p in names])
    gnum = {g: i for i, g in enumerate(dict.fromkeys(pp.group_of(p) for p in names))}
    garr = np.array([-1] + [gnum[pp.group_of(p)] for p in names])
    zm, gm = zarr[idmap], garr[idmap]
    # thin bounce light on the shadowed lower edge, core shadow just inside it
    edge = fig & ~C.erode(fig, 1)
    near_edge = fig & ~C.erode(fig, 2) & ~edge
    away = lam < 0.1
    v[near_edge & away] -= sh["bounce"] * 0.6                 # core shadow sits before the edge...
    v[edge & away] += sh["bounce"]                            # ...and the reflected light on the rim itself
    # shadows cast by front parts on parts behind (a near leg on the barrel, the jaw on the neck)
    off = int(sh["cast_offset"])
    for y, x in zip(*np.nonzero(fig)):
        yy, xx = y + int(np.sign(L[1])) * off, x + int(np.sign(L[0])) * off     # a step toward the light
        if 0 <= yy < H and 0 <= xx < W and idmap[yy, xx] and zm[yy, xx] > zm[y, x] and gm[yy, xx] != gm[y, x]:
            v[y, x] -= sh["cast"]
    # far parts darker by depth; a highlight on the top planes
    v[fig & (zm < 0)] -= sh["depth"]
    v[fig & (v > 0.85)] += sh["highlight"]
    v = np.clip(v, 0, 1)
    # into each part's own palette: the light moves each pixel's brightness, the nearest own colour is used
    out = img.copy()
    palettes = {}
    for g in gnum:
        cols = set()
        for p in names:
            if pp.group_of(p) == g and p in pp.sets["E"]:
                im = pp.sets["E"][p]["img"]
                cols |= {tuple(int(c) for c in q) for q in im[im[..., 3] > 0][:, :3]}
        cols |= {tuple(c) for c in (sh.get("widen") or {}).get(g, [])}
        outl = tuple(pp.group_colour(g))
        cols.discard(outl)
        if cols:
            arr = np.array(sorted(cols), float)
            palettes[gnum[g]] = (arr, C.luminance(arr))
    lum_img = C.luminance(img[..., :3])
    # the light the drawing already has, smoothed: what the volume shading replaces (strokes are what is left over)
    smooth = np.zeros((H, W))
    for y, x in zip(*np.nonzero(fig)):
        win = gm[max(0, y - 2):y + 3, max(0, x - 2):x + 3] == gm[y, x]
        smooth[y, x] = lum_img[max(0, y - 2):y + 3, max(0, x - 2):x + 3][win].mean()
    st = float(sh["strength"])
    # each part keeps its own average brightness (from its drawing, the same in every frame); only the light across
    # it changes: the drawing's smooth light is taken out and the volume's light put in, over the part's own range
    base, span = {}, {}
    for g, gi in gnum.items():
        lm = np.concatenate([C.luminance(pp.sets["E"][p]["img"][..., :3])[pp.sets["E"][p]["img"][..., 3] > 0]
                             for p in names if pp.group_of(p) == g and p in pp.sets["E"]] or [np.zeros(0)])
        if len(lm):
            base[gi] = float(lm.mean())
            span[gi] = float(max(np.percentile(lm, 95) - np.percentile(lm, 5), 40.0)) * 1.4
    for y, x in zip(*np.nonzero(fig)):
        g = gm[y, x]
        k = int(g)
        if g not in palettes or k not in base:
            continue
        arr, lums = palettes[g]
        target = lum_img[y, x] + st * ((base[k] + (v[y, x] - 0.5) * span[k]) - smooth[y, x])
        c = img[y, x, :3].astype(float)
        want = c * (target / max(lum_img[y, x], 1.0))             # same hue, new brightness
        want = np.clip(want, 0, 255)
        dist = ((arr - want) ** 2).sum(1) + 4.0 * (lums - target) ** 2
        out[y, x, :3] = arr[int(dist.argmin())].astype(np.uint8)
    return out


def part_height(pp, part, turned_img, turned_extra, sh):
    """The part's height field in its turned position: a hand-painted height (grey PNG) if the rig names one,
    otherwise its outline inflated by its roundness."""
    m = turned_img[..., 3] > 0
    if turned_extra is not None:
        hmap = turned_extra[..., 0].astype(float) / 255.0
        k = 0
        mm = m.copy()
        while mm.any():
            k += 1
            mm = C.erode(mm, 1)
        return hmap * max(k, 1) * 1.2
    return inflate(m, roundness_of(part, sh))


# ================================================================ building the frames
def mirror_frame(img, idm):
    """A stand-in west frame: the east figure flipped left to right, kept against the canvas's right edge."""
    a = img[:, ::-1].copy()
    m = idm[:, ::-1].copy()
    xs = np.nonzero(a[..., 3].any(0))[0]
    if len(xs):
        shift = int(np.nonzero(img[..., 3].any(0))[0].max() - xs.max())      # right edge where the east one is
        a = np.roll(a, shift, 1)
        m = np.roll(m, shift, 1)
    return a, m


def lin_to_srgb(x):
    x = np.asarray(x, float)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 0), 1 / 2.4) - 0.055)


def build(pp, out_dir=None):
    out = Path(out_dir) if out_dir else OUTPUT / pp.name
    (out / "frames").mkdir(parents=True, exist_ok=True)
    (out / "passes").mkdir(parents=True, exist_ok=True)
    n = pp.n_walk + 1
    frames, idmaps, warn = {}, {}, []
    for i in range(n):
        e, ei = pp.pose(i, "E", ids=True)
        if pp.has_west:
            w, wi = pp.pose(i, "W", ids=True)
            w, wi = w[:, ::-1].copy(), wi[:, ::-1].copy()     # posed facing east, turned back to face west
            xs = np.nonzero(w[..., 3].any(0))[0]
            if len(xs):
                shift = pp.canvas - 1 - xs.max() - (pp.canvas - 1 - np.nonzero(e[..., 3].any(0))[0].max())
                w, wi = np.roll(w, shift, 1), np.roll(wi, shift, 1)
        else:
            w, wi = mirror_frame(e, ei)
        frames["E", i], idmaps["E", i] = e, ei
        frames["W", i], idmaps["W", i] = w, wi
        frames["S", i], idmaps["S", i] = e.transpose(1, 0, 2).copy(), ei.T.copy()
        frames["N", i], idmaps["N", i] = w.transpose(1, 0, 2).copy(), wi.T.copy()
    if pp.stale:
        warn.append("the rig looks STALE (parts changed since it was made; re-run `puppet.py new <name>` and set the "
                    "groups again): " + "; ".join(pp.stale[:6]) + (" ..." if len(pp.stale) > 6 else ""))
    if not pp.has_west:
        warn.append("no west part set (parts_w/): west is the east frame flipped, a stand-in only")
    cut = [f"{d}_{i}" for (d, i), a in frames.items() if a[0, :, 3].any() or a[:, 0, 3].any()]
    if cut:
        warn.append(f"touches the top or left edge of the canvas in {', '.join(cut[:6])}: move root_at")
    names = ["none"] + list(pp.parts)
    flat_n = (np.array(lin_to_srgb(np.array([0.5, 0.5, 1.0]))) * 255).round().astype(np.uint8)
    for (d, i), a in frames.items():
        Image.fromarray(a, "RGBA").save(out / "frames" / f"{d}_{i}.png")
        idm = idmaps[d, i]
        idp = np.zeros((*idm.shape, 4), np.uint8)
        idp[..., 0] = (lin_to_srgb(idm * 8 / 255.0) * 255).round().astype(np.uint8)
        idp[..., 3] = np.where(idm > 0, 255, 0)
        Image.fromarray(idp, "RGBA").save(out / "passes" / f"{d}_{i}_id.png")
        nrm = np.zeros((*idm.shape, 4), np.uint8)
        nrm[..., :3] = flat_n
        nrm[..., 3] = np.where(idm > 0, 255, 0)
        Image.fromarray(nrm, "RGBA").save(out / "passes" / f"{d}_{i}_normal.png")
        dep = np.zeros((*idm.shape, 4), np.uint8)
        dep[..., 3] = np.where(idm > 0, 255, 0)
        Image.fromarray(dep, "RGBA").save(out / "passes" / f"{d}_{i}_depth.png")
    # each part's colours, darkest first: the puppet's ramp set
    ramps = {}
    for part, P in pp.sets["E"].items():
        cols = {tuple(int(v) for v in c) for c in P["img"][P["img"][..., 3] > 0][:, :3]}
        for alt in P["alts"].values():
            cols |= {tuple(int(v) for v in c) for c in alt[0][alt[0][..., 3] > 0][:, :3]}
        if "W" in pp.sets and part in pp.sets["W"]:
            Q = pp.sets["W"][part]["img"]
            cols |= {tuple(int(v) for v in c) for c in Q[Q[..., 3] > 0][:, :3]}
        ramps[part] = [list(c) for c in sorted(cols, key=lambda c: (float(C.luminance(np.array(c))), c))]
    (pp.dir / "ramps.json").write_bytes((json.dumps(ramps, indent=1) + "\n").encode("utf-8"))
    meta = {"name": pp.name, "parts": names, "palette": pp.name, "walk_frames": pp.n_walk, "order": list(DIRS),
            "supersample": 1, "view_tiles": pp.canvas / 32, "y_stretch": 1.0, "depth_range": 1.0,
            "diagonal_views": True, "puppet": f"art/puppets/{pp.name}", "rules": {},
            "ref": pp.rig.get("ref"), "auto_place": [1, 1]}
    (out / "meta.json").write_bytes((json.dumps(meta, indent=1) + "\n").encode("utf-8"))
    write_sheet_and_loops(pp.name, frames, n, out)
    return out, warn


def cell(img, zoom):
    c = Image.new("RGBA", (img.shape[1], img.shape[0]), (*BG, 255))
    c.alpha_composite(Image.fromarray(img, "RGBA"))
    return c.convert("RGB").resize((img.shape[1] * zoom, img.shape[0] * zoom), Image.NEAREST)


def write_sheet_and_loops(name, frames, n, out, zoom=3):
    """The sheet and walk loops pixelize.py writes: <name>_sheet.png (rows S E N W) and walk_<D>.gif / _4x.gif."""
    size = frames["S", 0].shape[0] * zoom
    pad = 6
    img = Image.new("RGB", (n * (size + pad) + 40, 4 * (size + pad) + 34), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    dr.text((40, 6), f"{name}: stand + {n - 1} walk frames, {zoom}x (puppet)", fill=(230, 230, 220))
    for r, d in enumerate(SHEET_ROWS):
        y = 26 + r * (size + pad)
        dr.text((12, y + size // 2 - 6), d, fill=(230, 230, 220))
        for f in range(n):
            img.paste(cell(frames[d, f], zoom), (40 + f * (size + pad), y))
    img.save(out / f"{name}_sheet.png")
    for d in DIRS:
        for z, suffix in ((1, ""), (4, "_4x")):
            seq = [cell(frames[d, f], z) for f in range(1, n)]
            seq[0].save(out / f"walk_{d}{suffix}.gif", save_all=True, append_images=seq[1:], duration=GIF_MS, loop=0)


# ================================================================ seeding from a reference's legs
def seed(pp, ref_spec, keep_other=True):
    """Fill the leg parts' walk angles, and the body's bob, from the reference's traced legs (angles and timing only).
    Each group (fore, hind) gets the angles of the reference's traced legs, frame by frame; a near leg missing in a
    frame borrows its group's other traced leg, and the far leg runs half a step behind the near one. Frames with no
    traced leg are filled in between their neighbours."""
    ref = C.load_look(ref_spec)
    legs = C.leg_study(ref)["E"]
    n_ref = len(legs) - 1
    n = pp.n_walk
    # per group and frame: segment world angles (top to bottom) of the best traced leg
    series = {}
    for group in ("fore", "hind"):
        for role in (f"near {group}", f"far {group}"):
            vals = []
            for k in range(1, n_ref + 1):
                cand = [l for l in legs[k]["legs"] if l.get("role") == role] or \
                       [l for l in legs[k]["legs"] if l.get("role", "").endswith(group)]
                vals.append([s["angle"] for s in cand[0]["segments"]] if cand else None)
            series[role] = vals
    timing = {}
    for role, vals in series.items():
        near = role.startswith("near")
        shift = 0 if near else n_ref // 2
        filled = _fill_cycle(vals)
        timing[role] = [filled[(k + shift) % n_ref] for k in range(n_ref)] if filled else None
    # body bob from the top of the reference's figure
    tops = []
    for f in ref.frames["E"][1:]:
        ys = np.nonzero(f[..., 3].any(1))[0]
        tops.append(int(ys.min()) if len(ys) else 0)
    base = int(np.median(tops)) if tops else 0
    walk = pp.rig.setdefault("frames", {}).setdefault("walk", [])
    while len(walk) < n:
        walk.append({"root": [0, 0], "angles": {}})
    for i in range(n):
        k = (i * n_ref) // n
        fr = walk[i]
        fr.setdefault("angles", {})
        fr["root"] = [fr.get("root", [0, 0])[0], tops[k] - base if tops else 0]
        for part, d in pp.parts.items():
            m = LEG.match(part)
            if not m:
                continue
            role = f"{m.group(1)} {m.group(2)}"
            seq = timing.get(role)
            if not seq:
                continue
            segs = seq[k]
            idx = {"upper": 0, "lower": 1, "hoof": 2}[m.group(3)]
            world_t = segs[min(idx, len(segs) - 1)]
            parent = d.get("parent")
            pm = LEG.match(parent or "")
            parent_world = segs[min(idx - 1, len(segs) - 1)] if pm and idx > 0 else 0.0
            fr["angles"][part] = round(world_t - parent_world - float(d.get("rest", 0))
                                       + (float(pp.parts[parent].get("rest", 0)) if pm else 0.0), 1)
    pp.rig["seeded_from"] = f"{ref_spec}: leg angles and body bob from its traced legs (construct.py), to adjust by hand"
    (pp.dir / "rig.json").write_bytes((json.dumps(pp.rig, indent=1) + "\n").encode("utf-8"))
    return timing


def _fill_cycle(vals):
    idx = [i for i, v in enumerate(vals) if v]
    if not idx:
        return None
    n = len(vals)
    out = []
    for i in range(n):
        if vals[i]:
            out.append(vals[i])
            continue
        before = max((j for j in idx if j < i), default=idx[-1] - n)
        after = min((j for j in idx if j > i), default=idx[0] + n)
        a_, b_ = vals[before % n], vals[after % n]
        t = (i - before) / (after - before)
        L = max(len(a_), len(b_))
        a_ = a_ + [a_[-1]] * (L - len(a_))
        b_ = b_ + [b_[-1]] * (L - len(b_))
        out.append([round(x + (y - x) * t, 1) for x, y in zip(a_, b_)])
    return out


# ================================================================ the viewer
def view(pp, ref_spec=None, bones=False, out_dir=None):
    out = C.guard_out(Path(out_dir) if out_dir else VIEW_OUT / pp.name)
    out.mkdir(parents=True, exist_ok=True)
    n = pp.n_walk + 1
    with tempfile.TemporaryDirectory() as tmp:
        bdir, _ = build(pp, Path(tmp) / pp.name)
        ours = C.ours_look(pp.name, root=None) if False else _look_from(bdir, pp.name)
    ref = C.load_look(ref_spec) if ref_spec else None
    written = []
    for zoom in (1, 4):
        rows = [(f"{pp.name} (puppet)", ours, True)] + ([(f"reference {ref.source}", ref, False)] if ref else [])
        cw = 64 * zoom
        pad = 4 * zoom
        img = Image.new("RGB", (40 + n * (cw + pad), sum(4 * (cw + pad) + 20 for _ in rows) + 10), (40, 44, 40))
        dr = ImageDraw.Draw(img)
        y = 6
        for label, lk, mine in rows:
            dr.text((40, y), label, fill=(230, 230, 220))
            y += 14
            for d in SHEET_ROWS:
                dr.text((10, y + cw // 2), d, fill=(230, 230, 220))
                for f in range(min(n, len(lk.frames[d]))):
                    c = cell(lk.frames[d][f], zoom)
                    if bones and mine and zoom >= 2 and d == "E":
                        _draw_bones(c, pp, f, zoom, d)
                    img.paste(c, (40 + f * (cw + pad), y))
                y += cw + pad
            y += 6
        p = out / f"sheet_{zoom}x.png"
        img.save(p)
        written.append(p)
        seq = []
        for f in range(1, n):
            parts = []
            for _label, lk, mine in rows:
                row = Image.new("RGB", (4 * cw, cw))
                for j, d in enumerate(SHEET_ROWS):
                    c = cell(lk.frames[d][min(f, len(lk.frames[d]) - 1)], zoom)
                    if bones and mine and zoom >= 2 and d == "E":
                        _draw_bones(c, pp, f, zoom, d)
                    row.paste(c, (j * cw, 0))
                parts.append(row)
            g = Image.new("RGB", (4 * cw, cw * len(parts)))
            for j, r in enumerate(parts):
                g.paste(r, (0, j * cw))
            seq.append(g)
        p = out / f"walk_{zoom}x.gif"
        seq[0].save(p, save_all=True, append_images=seq[1:], duration=GIF_MS, loop=0)
        written.append(p)
    return written


def _look_from(bdir, name):
    frames = {d: [np.array(Image.open(bdir / "frames" / f"{d}_{i}.png").convert("RGBA"))
                  for i in range(len(list((bdir / "frames").glob(f"{d}_*.png"))))] for d in DIRS}
    return C.Look(name, frames)


def _draw_bones(c, pp, f, zoom, d):
    lines, joints = pp.bones(f)
    dr = ImageDraw.Draw(c)
    W = pp.canvas

    def P(p):
        x, y = p
        return (x * zoom + zoom / 2, y * zoom + zoom / 2)
    for a, b in lines:
        dr.line([P(a), P(b)], fill=(255, 40, 200), width=2)
    for j in joints:
        x, y = P(j)
        dr.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(255, 255, 255), fill=(255, 40, 200))


# ================================================================ a starting rig
PARENTS = {"neck": "barrel", "head": "neck", "mane": "neck", "forelock": "head", "near_ear": "head",
           "far_ear": "head", "ear": "head", "tail": "barrel", "bridle": "head", "reins": "head", "saddle": "barrel",
           "blanket": "barrel"}


def parent_for(part, root):
    m = LEG.match(part)
    if m:
        return root if m.group(3) == "upper" else f"{m.group(1)}_{m.group(2)}_{'upper' if m.group(3) == 'lower' else 'lower'}"
    return PARENTS.get(part, root)


def rig_from_layout(d, layout):
    """A rig from an assembled layout (parts.json: each part's top-left "at" and its "pivot", both in the 64 px
    canvas of the standing east frame, plus a back-to-front "order"), as the pony's drawing script writes it."""
    parts = layout["parts"]
    order = layout.get("order") or list(parts)
    root = "barrel" if "barrel" in parts else order[0]
    zero = order.index(root)
    rig = {"name": d.name, "canvas": int(layout.get("cell", 64)), "root": root, "root_at": list(parts[root]["pivot"]),
           "walk_frames": 8, "replace_tolerance": 10, "outline": [34, 20, 10], "outline_side": "inside",
           "groups": {"coat": {"parts": [p for p in ("barrel", "neck", "head", "near_fore_upper", "near_hind_upper")
                                         if p in parts], "outline": [34, 20, 10]},
                      "hair": {"parts": [p for p in ("mane", "forelock", "tail") if p in parts], "outline": [14, 10, 8]}},
           "parts": {}, "frames": {"stand": {"root": [0, 0], "angles": {}},
                                   "walk": [{"root": [0, 0], "angles": {}} for _ in range(8)]},
           "layout": "parts.json"}
    for side in ("near", "far"):
        for grp in ("fore", "hind"):
            names = [f"{side}_{grp}_{k}" for k in ("upper", "lower", "hoof")
                     if f"{side}_{grp}_{k}" in parts and not (side == "near" and k == "upper")]
            if names:
                rig["groups"][f"{side}_{grp}_leg"] = {"parts": names}
    for p, spec in parts.items():
        ax, ay = spec["at"]
        px, py = spec["pivot"]
        entry = {"image": Path(spec.get("file", f"parts/{p}.png")).name, "pivot": [px - ax, py - ay],
                 "z": order.index(p) - zero if p in order else 0}
        ip = d / "parts" / entry["image"]
        if ip.exists():
            with Image.open(ip) as im_:
                entry["size"] = list(im_.size)
        if p != root:
            par = parent_for(p, root)
            if par not in parts:
                par = root
            pax, pay = parts[par]["at"]
            entry["parent"] = par
            entry["at"] = [px - pax, py - pay]
        rig["parts"][p] = entry
    return rig


def new_rig(name, root=None):
    d = (root or PUPPETS) / name
    if (d / "parts.json").exists():
        rig = rig_from_layout(d, json.loads((d / "parts.json").read_text(encoding="utf-8")))
        (d / "rig.json").write_bytes((json.dumps(rig, indent=1) + "\n").encode("utf-8"))
        return d / "rig.json"
    parts = sorted(p.stem for p in (d / "parts").glob("*.png") if "@" not in p.stem)
    if not parts:
        raise SystemExit(f"put the part images in {d / 'parts'} first")
    rig = {"name": name, "canvas": 64, "root": "barrel" if "barrel" in parts else parts[0], "root_at": [36, 38],
           "walk_frames": 8, "replace_tolerance": 10, "parts": {}, "frames": {"stand": {"root": [0, 0], "angles": {}},
                                                                             "walk": [{"root": [0, 0], "angles": {}}
                                                                                      for _ in range(8)]}}
    for p in parts:
        img = np.array(Image.open(d / "parts" / f"{p}.png").convert("RGBA"))
        ys, xs = np.nonzero(img[..., 3] > 0)
        m = LEG.match(p)
        piv = [int((xs.min() + xs.max()) // 2), int(ys.min())] if m else [int((xs.min() + xs.max()) // 2),
                                                                         int((ys.min() + ys.max()) // 2)]
        entry = {"image": f"{p}.png", "pivot": piv, "z": 0, "size": [int(img.shape[1]), int(img.shape[0])]}
        if p != rig["root"]:
            if m and m.group(3) != "upper":
                entry["parent"] = f"{m.group(1)}_{m.group(2)}_{'upper' if m.group(3) == 'lower' else 'lower'}"
            else:
                entry["parent"] = rig["root"]
            entry["at"] = [0, 0]
            entry["z"] = (5 if m.group(1) == "near" else -5) if m else 1
        rig["parts"][p] = entry
    (d / "rig.json").write_bytes((json.dumps(rig, indent=1) + "\n").encode("utf-8"))
    return d / "rig.json"


def value_range(frames):
    """Brightness range of the figure over frames: (5th, 95th percentile) as shares of full scale."""
    return C.value_range(frames)


def grey(img):
    g = C.luminance(img[..., :3]).round().clip(0, 255).astype(np.uint8)
    out = np.zeros_like(img)
    out[..., 0] = out[..., 1] = out[..., 2] = g
    out[..., 3] = img[..., 3]
    return out


def shade_preview(pp, settings, ref_spec=None, out_dir=None, frames=(0, 3, 6)):
    """Before | after (colour and greyscale) for a few east frames and the south stand, with the brightness range."""
    out = C.guard_out(Path(out_dir) if out_dir else VIEW_OUT / pp.name)
    out.mkdir(parents=True, exist_ok=True)
    keep = pp.rig.get("shading")
    pp.rig.pop("shading", None)
    pp._shade_preview = False
    before = [pp.pose(i) for i in frames]
    pp.rig["shading"] = settings
    after = [pp.pose(i) for i in frames]
    if keep is None:
        pp.rig.pop("shading", None)
    else:
        pp.rig["shading"] = keep
    before.append(before[0].transpose(1, 0, 2).copy())
    after.append(after[0].transpose(1, 0, 2).copy())
    labels = [f"E_{i}" for i in frames] + ["S_0"]
    ref = C.load_look(ref_spec) if ref_spec else None
    z = 4
    cw = pp.canvas * z
    rows = [("before", before), ("after", after), ("before, grey", [grey(f) for f in before]),
            ("after, grey", [grey(f) for f in after])]
    if ref:
        rf = [ref.frames["E"][min(i, len(ref.frames["E"]) - 1)] for i in frames] + [ref.frames["S"][0]]
        rows += [("reference, grey", [grey(f) for f in rf])]
    img = Image.new("RGB", (120 + len(labels) * (cw + 8), len(rows) * (cw + 8) + 60), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    b0, b1 = value_range(before)
    a0, a1 = value_range(after)
    line = f"brightness used: before {b0:.0%} to {b1:.0%}, after {a0:.0%} to {a1:.0%}"
    if ref:
        r0, r1 = value_range(rf)
        line += f"; the reference {r0:.0%} to {r1:.0%}"
    dr.text((10, 6), f"{pp.name}: volume shading preview. {line}", fill=(230, 230, 220))
    for j, lab in enumerate(labels):
        dr.text((120 + j * (cw + 8), 24), lab, fill=(230, 230, 220))
    for r, (lab, fr) in enumerate(rows):
        y = 40 + r * (cw + 8)
        dr.text((10, y + cw // 2), lab, fill=(230, 230, 220))
        for j, f in enumerate(fr):
            img.paste(cell(f, z), (120 + j * (cw + 8), y))
    path = out / "shade_preview.png"
    img.save(path)
    return path, (b0, b1), (a0, a1)


def cmd_shade(a):
    pp = Puppet(a.name)
    st = shade_settings(pp.rig)
    for k in ("strength", "cast", "depth", "bounce", "highlight"):
        if getattr(a, k) is not None:
            st[k] = getattr(a, k)
    if a.light:
        st["light"] = list(a.light)
    for kv in a.roundness or []:
        part, _, val = kv.partition("=")
        st["roundness"][part] = float(val)
    for kv in a.height or []:
        part, _, path = kv.partition("=")
        st.setdefault("height", {})[part] = path
    path, b, af = shade_preview(pp, st, a.ref)
    print(f"preview: {path}")
    print(f"brightness used: before {b[0]:.0%} to {b[1]:.0%}, after {af[0]:.0%} to {af[1]:.0%}")
    if not a.apply:
        print("nothing stored: look at the preview, then run again with --apply to save these settings in rig.json")
        return
    pp.rig["shading"] = {k: v for k, v in st.items()}
    (pp.dir / "rig.json").write_bytes((json.dumps(pp.rig, indent=1) + "\n").encode("utf-8"))
    print(f"saved the shading settings in {pp.dir / 'rig.json'}: every build repeats them")


def cmd_height_from(a):
    """Cut a rendered frame's depth pass into per-part height maps (grey PNGs beside the parts), lined up by the
    figure's box. Only useful where the render stands like the drawing: the overlap is reported."""
    pp = Puppet(a.name)
    src, _, key = a.render.partition(":")
    key = key or "E_0"
    rdir = OUTPUT / src
    meta = json.loads((rdir / "meta.json").read_text(encoding="utf-8"))
    ss = int(meta.get("supersample", 1))
    dep = np.array(Image.open(rdir / "passes" / f"{key}_depth.png").convert("RGBA"))
    d = _srgb_to_lin(dep[..., 0]) * float(meta.get("depth_range", 1.0))
    alpha = dep[..., 3] > 127
    h, w = d.shape[0] // ss, d.shape[1] // ss
    blk = lambda m: m[:h * ss, :w * ss].reshape(h, ss, w, ss).swapaxes(1, 2).reshape(h, w, ss * ss)   # noqa: E731
    am = blk(alpha)
    dm = np.where(am, blk(d), np.nan)
    with np.errstate(all="ignore"):
        depth = np.nanmean(dm, -1)
    rmask = am.mean(-1) >= 0.5
    rend = np.array(Image.open(rdir / "frames" / f"{key}.png").convert("RGBA"))[..., 3] > 0
    ours, idm = pp.pose(0, ids=True)
    om = ours[..., 3] > 0
    ry, rx = np.nonzero(rmask)
    oy, ox = np.nonzero(om)
    dy, dx = int(oy.max() - ry.max()), int(ox.max() - rx.max())
    rmask = np.roll(np.roll(rmask, dy, 0), dx, 1)
    depth = np.roll(np.roll(depth, dy, 0), dx, 1)
    overlap = float((rmask & om).sum() / max((rmask | om).sum(), 1))
    print(f"render {src} {key} lined up by its box: {overlap:.0%} of the two figures overlap"
          + ("" if overlap > 0.75 else " (low: the render does not stand like the drawing; the heights will be off)"))
    names = list(pp.parts)
    written = []
    for part in names:
        sel = (idm == names.index(part) + 1) & rmask & ~np.isnan(depth)
        if sel.sum() < 4:
            continue
        P = pp.sets["E"][part]
        wd = pp.world(0)
        ang, pos = wd[part]
        if abs(ang) > 0.5:
            continue                                  # only parts drawn as they stand in frame 0
        ph, pw = P["img"].shape[:2]
        ox0 = int(round(pos[0] - P["pivot"][0]))
        oy0 = int(round(pos[1] - P["pivot"][1]))
        hmap = np.zeros((ph, pw), np.uint8)
        dvals = depth[sel]
        lo, hi = float(np.nanmin(dvals)), float(np.nanmax(dvals))
        for y, x in zip(*np.nonzero(sel)):
            yy, xx = y - oy0, x - ox0
            if 0 <= yy < ph and 0 <= xx < pw:
                hmap[yy, xx] = int(255 * (hi - depth[y, x]) / max(hi - lo, 1e-6))
        rel = f"parts/{part}.height.png"
        Image.fromarray(hmap, "L").save(pp.dir / rel)
        written.append((part, rel))
    print("wrote " + ", ".join(r for _, r in written) if written else "no part overlapped the render")
    print("use them with: puppet.py shade " + a.name + " " + " ".join(f"--height {p}={r}" for p, r in written))


# ================================================================ commands
def cmd_palette(a):
    pp = Puppet(a.name)
    rp = pp.dir / "ramps.json"
    if not rp.exists():
        raise SystemExit("build it first (ramps.json is written by build)")
    path = ROOT / "art" / "pipeline" / "palette.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("ramps", {})[pp.name] = json.loads(rp.read_text(encoding="utf-8"))
    path.write_bytes((json.dumps(data, indent=1) + "\n").encode("utf-8"))
    print(f"added the ramp set '{pp.name}' to {path.name} (only its own entry)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new")
    p.add_argument("name")
    p = sub.add_parser("seed")
    p.add_argument("name"), p.add_argument("--from", dest="ref", required=True)
    p = sub.add_parser("build")
    p.add_argument("name"), p.add_argument("--out")
    p = sub.add_parser("view")
    p.add_argument("name"), p.add_argument("--ref"), p.add_argument("--bones", action="store_true")
    p.add_argument("--out")
    p = sub.add_parser("palette")
    p.add_argument("name")
    p = sub.add_parser("shade")
    p.add_argument("name")
    for k in ("strength", "cast", "depth", "bounce", "highlight"):
        p.add_argument(f"--{k}", type=float)
    p.add_argument("--light", type=float, nargs=3, metavar=("X", "Y", "Z"))
    p.add_argument("--roundness", nargs="*", help="part=value, 0 flat to 1 round")
    p.add_argument("--height", nargs="*", help="part=parts/<part>.height.png (hand-painted or cut from a render)")
    p.add_argument("--ref")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("height-from")
    p.add_argument("name"), p.add_argument("--render", required=True, help="fell_pony:E_0 (a render's frame)")
    sub.add_parser("demo")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "new":
        print("wrote", new_rig(a.name))
    elif a.cmd == "seed":
        pp = Puppet(a.name)
        t = seed(pp, a.ref)
        print(f"seeded {a.name} walk from {a.ref}: " + ", ".join(f"{r} {'yes' if v else 'not traced'}" for r, v in t.items()))
    elif a.cmd == "build":
        out, warn = build(Puppet(a.name), a.out)
        for w in warn:
            print("note:", w)
        print(f"wrote {out}: frames, passes, meta.json, {a.name}_sheet.png, walk loops")
    elif a.cmd == "view":
        pv = Puppet(a.name)
        for note in pv.stale:
            print("STALE rig:", note)
        for p in view(pv, a.ref, a.bones, a.out):
            print("wrote", p)
    elif a.cmd == "palette":
        cmd_palette(a)
    elif a.cmd == "shade":
        cmd_shade(a)
    elif a.cmd == "height-from":
        cmd_height_from(a)
    elif a.cmd == "demo":
        print("wrote", make_demo(PUPPETS / "puppet_demo"))
    elif a.cmd == "selftest":
        sys.exit(selftest())


# ================================================================ the demo animal (plain shapes, our own)
def _shape(w, h, fill, dark, kind="rect", shade=None, outline=True):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    if kind == "ellipse":
        dr.ellipse([0, 0, w - 1, h - 1], fill=fill)
    else:
        dr.rectangle([0, 0, w - 1, h - 1], fill=fill)
    a = np.array(img)
    m = a[..., 3] > 0
    if shade:                                   # a lighter top band and a darker belly: three tones
        ys = np.nonzero(m.any(1))[0]
        top, bot = ys.min(), ys.max()
        band = (np.arange(h)[:, None] - top) / max(bot - top, 1)
        a[m & (band < 0.3)] = (*shade[0], 255)
        a[m & (band > 0.72)] = (*shade[1], 255)
    if outline:
        edge = m & ~C.erode(m, 1)
        a[edge] = (*dark, 255)
    return a


def make_demo(d):
    """A plain test animal made of simple shapes (ours, for proving the rig), with a rig and a stand pose."""
    d = Path(d)
    (d / "parts").mkdir(parents=True, exist_ok=True)
    coat, light, shadow, dark = (150, 112, 70), (190, 150, 100), (112, 80, 48), (30, 20, 17)
    hoof = (60, 48, 40)
    # coat parts come WITHOUT outlines: the rig draws the line on the assembled figure (skin groups); the tail brings
    # its own outline, to show both ways
    shapes = {"barrel": _shape(28, 14, coat, dark, "ellipse", (light, shadow), outline=False),
              "neck": _shape(7, 12, coat, dark, "rect", (light, shadow), outline=False),
              "head": _shape(12, 7, coat, dark, "ellipse", (light, shadow), outline=False),
              "tail": _shape(4, 12, (70, 50, 34), (14, 10, 8)),
              "near_fore_upper": _shape(5, 8, coat, dark, outline=False),
              "near_fore_lower": _shape(4, 8, coat, dark, outline=False),
              "near_fore_hoof": _shape(5, 3, hoof, dark, outline=False)}
    for k, v in shapes.items():
        Image.fromarray(v).save(d / "parts" / f"{k}.png")
    # a folded-cannon replacement: the lower leg drawn bent, used near -60 degrees
    alt = _shape(4, 8, coat, dark, outline=False)
    alt[2:4, 1:3] = (*light, 255)
    Image.fromarray(alt).save(d / "parts" / "near_fore_lower@-60.png")
    parts = {
        "barrel": {"image": "barrel.png", "pivot": [14, 7], "z": 0},
        "neck": {"image": "neck.png", "pivot": [3, 11], "parent": "barrel", "at": [24, 4], "z": 1, "rest": 0},
        "head": {"image": "head.png", "pivot": [2, 3], "parent": "neck", "at": [4, 1], "z": 2},
        "tail": {"image": "tail.png", "pivot": [2, 0], "parent": "barrel", "at": [1, 4], "z": -1, "outline": "own"},
    }
    for side, z, dk in (("near", 5, 1.0), ("far", -5, 0.8)):
        for grp, x in (("fore", 22), ("hind", 6)):
            parts[f"{side}_{grp}_upper"] = {"image": "near_fore_upper.png", "pivot": [2, 0], "parent": "barrel",
                                            "at": [x - (2 if side == "far" else 0), 11], "z": z, "darken": dk}
            parts[f"{side}_{grp}_lower"] = {"image": "near_fore_lower.png", "pivot": [2, 0],
                                            "parent": f"{side}_{grp}_upper", "at": [2, 7], "z": z, "darken": dk}
            parts[f"{side}_{grp}_hoof"] = {"image": "near_fore_hoof.png", "pivot": [2, 0],
                                           "parent": f"{side}_{grp}_lower", "at": [2, 7], "z": z, "darken": dk}
    rig = {"name": "puppet_demo", "canvas": 64, "root": "barrel", "root_at": [36, 36], "walk_frames": 8,
           "replace_tolerance": 10, "ref": "look_435.png", "outline": list(dark), "outline_side": "inside",
           "groups": {"coat": {"parts": ["barrel", "neck", "head", "near_fore_upper", "near_hind_upper"],
                               "outline": list(dark)},
                      "near_fore_leg": {"parts": ["near_fore_lower", "near_fore_hoof"]},
                      "near_hind_leg": {"parts": ["near_hind_lower", "near_hind_hoof"]},
                      "far_fore_leg": {"parts": ["far_fore_upper", "far_fore_lower", "far_fore_hoof"],
                                       "outline": [24, 16, 14]},
                      "far_hind_leg": {"parts": ["far_hind_upper", "far_hind_lower", "far_hind_hoof"],
                                       "outline": [24, 16, 14]}},
           "parts": parts,
           "frames": {"stand": {"root": [0, 0], "angles": {"neck": -20, "head": 30, "tail": -15}},
                      "walk": [{"root": [0, 0], "angles": {"neck": -20, "head": 30, "tail": -15}} for _ in range(8)]}}
    for spec in rig["parts"].values():
        with Image.open(d / "parts" / spec["image"]) as im_:
            spec["size"] = list(im_.size)
    (d / "rig.json").write_bytes((json.dumps(rig, indent=1) + "\n").encode("utf-8"))
    return d


# ================================================================ self-test (made-up sprites only)
def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))

    # turning keeps the part's own colours and closes its outline
    part = _shape(5, 12, (150, 112, 70), (30, 20, 17), "rect")
    part[3:6, 1:4] = (200, 160, 110, 255)
    cols = {tuple(c) for c in part[part[..., 3] > 0][:, :3]}
    ok_cols, ok_edge, ok_piv = True, True, True
    for ang in (15, 30, 45, -40, 90, 137):
        t, tp = turn(part, ang, (2, 0), (30, 20, 17))
        tc = {tuple(c) for c in t[t[..., 3] > 0][:, :3]}
        ok_cols &= tc <= cols
        m = t[..., 3] > 0
        edge = m & ~C.erode(m, 1)
        ok_edge &= bool((t[edge][:, :3] == (30, 20, 17)).all())
        ok_piv &= m[int(round(tp[1])) - 1:int(round(tp[1])) + 2, int(round(tp[0])) - 1:int(round(tp[0])) + 2].any()
    check(ok_cols, "turning makes no new colours at any angle")
    check(ok_edge, "the turned part's outline is closed")
    check(ok_piv, "the pivot stays on the part")
    t90, _ = turn(part, 90, (2, 0))
    check(t90.shape[1] >= 11 and t90.shape[0] <= 8, "a quarter turn lays a standing part on its side", t90.shape)
    m0 = part[..., 3] > 0
    tz, _ = turn(part, 0, (2, 0))
    check(np.array_equal(tz, part), "no turn leaves the part untouched")
    tf, _ = turn(part, 30, (2, 0))
    check(abs(int((tf[..., 3] > 0).sum()) - int(m0.sum())) <= 0.25 * m0.sum(), "turning keeps the part's size",
          (int((tf[..., 3] > 0).sum()), int(m0.sum())))
    s2 = scale2x(part)
    check(s2.shape[:2] == (24, 10) and {tuple(c) for c in s2[s2[..., 3] > 0][:, :3]} <= cols,
          "Scale2x doubles without new colours")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_demo(root / "puppet_demo")
        pp = Puppet("puppet_demo", root)
        wd = pp.world(0)
        bx, by = wd["barrel"][1]
        check((bx, by) == (36, 36), "the root sits at root_at", (bx, by))
        nx, ny = wd["near_fore_upper"][1]
        check(abs(nx - (36 + 22 - 14)) < 0.01 and abs(ny - (36 + 11 - 7)) < 0.01, "a child sits at its 'at' point",
              (nx, ny))
        # turning the upper leg forward swings the hoof forward (+x in the east view)
        pp.rig["frames"]["walk"][0]["angles"]["near_fore_upper"] = 30
        hx0 = pp.world(0)["near_fore_hoof"][1][0]
        hx1 = pp.world(1)["near_fore_hoof"][1][0]
        check(hx1 > hx0 + 3, "a positive angle swings a leg forward", (hx0, hx1))
        img, idm = pp.pose(1, ids=True)
        names = list(pp.parts)
        near = idm == names.index("near_fore_upper") + 1
        far = idm == names.index("far_fore_upper") + 1
        check(near.any() and far.any(), "near and far legs are both drawn")
        bar = idm == names.index("barrel") + 1
        check(not (far & bar).any(), "far legs are drawn under the barrel (z)")
        fc = {tuple(c) for c in img[far][:, :3]}
        nc = {tuple(c) for c in img[near][:, :3]}
        check(fc and not (fc & nc), "darken gives the far legs their own darker colours", (len(fc), len(fc & nc)))
        # the hand-drawn replacement is used near its angle
        pp.rig["frames"]["walk"][1]["angles"]["near_fore_lower"] = -62
        alt = pp.sets["E"]["near_fore_lower"]["alts"]
        check(-60.0 in alt, "a part@deg.png replacement is found", list(alt))
        img2 = pp.pose(2)
        check((img2[..., :3] == (190, 150, 100)).all(-1).any(), "the replacement is drawn near its angle")
        # outline drawn on the assembled figure: none between coat parts, one where a leg of another group is in
        # front of the barrel, on the silhouette in the group's colour; the tail keeps its own drawn outline
        img0, idm0 = pp.pose(0, ids=True)
        nm = list(pp.parts)
        pid = lambda p: nm.index(p) + 1                                     # noqa: E731
        dark = (30, 20, 17)
        isline = np.all(img0[..., :3] == dark, -1) & (img0[..., 3] > 0)
        bar, nec = idm0 == pid("barrel"), idm0 == pid("neck")
        touch = nec & (np.roll(bar, 1, 0) | np.roll(bar, -1, 0) | np.roll(bar, 1, 1) | np.roll(bar, -1, 1))
        inner = touch & ~np.roll(idm0 == 0, 1, 0) & ~np.roll(idm0 == 0, -1, 0) & ~np.roll(idm0 == 0, 1, 1) \
            & ~np.roll(idm0 == 0, -1, 1)
        check(inner.any() and not (isline & inner).any(), "no line where two coat parts meet (one skin group)")
        nb = lambda m: np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)   # noqa: E731
        farl = np.isin(idm0, [pid(p) for p in nm if p.startswith("far_")])
        bar_over_far = bar & nb(farl)
        low = idm0 == pid("near_fore_lower")
        low_over_up = low & nb(idm0 == pid("near_fore_upper"))
        check(bar_over_far.any() and isline[bar_over_far].all() and low_over_up.any() and isline[low_over_up].all(),
              "a line where a front part meets a different group behind it (barrel over far legs, lower leg over upper)")
        fig = idm0 > 0
        sil = fig & ~C.erode(fig, 1) & ~(idm0 == pid("tail"))
        coat_sil = sil & np.isin(idm0, [pid(p) for p in ("barrel", "neck", "head")])
        check(coat_sil.any() and isline[coat_sil].all(), "the coat's silhouette is outlined in its group colour")
        far = np.isin(idm0, [pid(p) for p in ("far_fore_upper", "far_fore_lower", "far_hind_upper")]) & sil
        check(far.any() and np.all(img0[far][:, :3] == (24, 16, 14), -1).all(), "each group has its own outline colour")
        tail_src = pp.sets["E"]["tail"]["img"]
        tl = idm0 == pid("tail")
        check({tuple(c) for c in img0[tl][:, :3]} <= {tuple(c) for c in tail_src[tail_src[..., 3] > 0][:, :3]},
              "a part that brings its own outline is kept as drawn")
        pp.rig["frames"]["walk"][4]["angles"].update({"neck": 25, "near_fore_upper": 40})
        img4, idm4 = pp.pose(5, ids=True)
        f4 = idm4 > 0
        s4 = f4 & ~C.erode(f4, 1) & ~(idm4 == pid("tail"))
        check(np.all(img4[s4][:, :3] == dark, -1).sum() + np.all(img4[s4][:, :3] == (24, 16, 14), -1).sum() == s4.sum(),
              "after turning parts the assembled outline is closed all round")
        pp.rig["outline_side"] = "outside"
        img_o = pp.pose(0)
        check(int((img_o[..., 3] > 0).sum()) > int(fig.sum()), "outline_side outside grows the figure by its line")
        pp.rig["outline_side"] = "inside"
        # volume shading: own colours only, the same light in every frame, front parts cast shadows, far parts darker
        pp.rig["frames"]["walk"][4]["angles"].update({"neck": 0, "near_fore_upper": 0})
        plain = pp.pose(0)
        pp.rig["shading"] = shade_settings({})
        lit, lid = pp.pose(0, ids=True)
        own_cols = set()
        for P_ in pp.sets["E"].values():
            own_cols |= {tuple(int(c) for c in q) for q in P_["img"][P_["img"][..., 3] > 0][:, :3]}
        own_cols |= {tuple(pp.group_colour(g)) for g in (pp.rig.get("groups") or {})} | {tuple(pp.rig["outline"])}
        check({tuple(int(c) for c in q) for q in lit[lit[..., 3] > 0][:, :3]} <= own_cols,
              "shading uses only the parts' own colours")
        check(not np.array_equal(plain, lit) and np.array_equal(lit[..., 3] > 0, plain[..., 3] > 0),
              "shading changes the light, never the silhouette")
        pp.rig["frames"]["stand"]["root"] = [-3, -2]
        moved = pp.pose(0)
        check(np.array_equal(np.roll(np.roll(lit, -2, 0), -3, 1)[4:60, 4:60], moved[4:60, 4:60]),
              "the same pose moved gives the same shading moved (nothing flickers)")
        pp.rig["frames"]["stand"]["root"] = [0, 0]
        lumL = C.luminance(lit[..., :3])
        barrel = lid == nm.index("barrel") + 1
        under = barrel & np.roll(np.roll(np.isin(lid, [nm.index(p) + 1 for p in ("near_fore_lower",)]), 2, 0), 2, 1)
        pp.rig["shading"] = {**shade_settings({}), "cast": 0.0}
        nocast = C.luminance(pp.pose(0)[..., :3])
        check(not under.any() or lumL[under].mean() < nocast[under].mean() + 0.01,
              "a front part casts its shadow down and right onto the part behind")
        pp.rig["shading"] = {**shade_settings({}), "depth": 0.0}
        nodepth = C.luminance(pp.pose(0)[..., :3])
        farm = np.isin(lid, [nm.index(p) + 1 for p in nm if p.startswith("far_")]) & (lit[..., 3] > 0)
        farm &= ~np.all(lit[..., :3] == (24, 16, 14), -1)
        check(farm.any() and lumL[farm].mean() <= nodepth[farm].mean(), "far parts are darker by depth")
        pv, b0, a0 = shade_preview(pp, shade_settings({}), None, Path(tempfile.gettempdir()) / "puppet_shade_selftest")
        check(pv.exists() and "shading" not in json.loads((root / "puppet_demo" / "rig.json").read_text()),
              "the shading preview writes a picture and stores nothing")
        pp.rig["shading"] = shade_settings({})
        e_lit = pp.pose(2)
        out_s, _ = build(pp, root / "out_shaded")
        s2 = np.array(Image.open(out_s / "frames" / "S_2.png"))
        check(np.array_equal(s2, e_lit.transpose(1, 0, 2)), "south = east turned survives shading")
        pp.rig.pop("shading")
        # a parts.json layout (the pony's drawing script) becomes a rig
        lay = {"cell": 64, "order": ["far_fore_upper", "barrel", "near_fore_upper", "neck"],
               "parts": {"barrel": {"file": "parts/barrel.png", "at": [10, 30], "pivot": [24, 37]},
                         "neck": {"file": "parts/neck.png", "at": [30, 20], "pivot": [33, 31]},
                         "near_fore_upper": {"file": "parts/near_fore_upper.png", "at": [30, 40], "pivot": [32, 40]},
                         "far_fore_upper": {"file": "parts/near_fore_upper.png", "at": [27, 39], "pivot": [29, 39]}}}
        rg = rig_from_layout(root / "puppet_demo", lay)
        check(rg["root_at"] == [24, 37] and rg["parts"]["neck"]["pivot"] == [3, 11]
              and rg["parts"]["neck"]["at"] == [23, 1] and rg["parts"]["far_fore_upper"]["z"] < 0
              and rg["parts"]["near_fore_upper"]["z"] > 0 and "coat" in rg["groups"],
              "a parts.json layout becomes a rig (pivots, at points, order, skin groups)", rg["parts"]["neck"])
        out, warn = build(pp, root / "out")
        e = np.array(Image.open(out / "frames" / "E_1.png"))
        s = np.array(Image.open(out / "frames" / "S_1.png"))
        check(np.array_equal(s, e.transpose(1, 0, 2)), "south is east turned about the diagonal")
        check(all((out / "frames" / f"{d}_{i}.png").exists() for d in DIRS for i in range(9))
              and (out / "passes" / "E_0_id.png").exists() and (out / "meta.json").exists()
              and (out / "puppet_demo_sheet.png").exists() and (out / "walk_E_4x.gif").exists(),
              "build writes frames, passes, meta, the sheet and the walk loops like the pipeline")
        idp = np.array(Image.open(out / "passes" / "E_1_id.png"))
        back = np.rint(_srgb_to_lin(idp[..., 0]) * 255 / 8).astype(int)
        back[idp[..., 3] <= 127] = 0
        _, idm1 = pp.pose(1, ids=True)
        check(np.array_equal(back, idm1), "the id pass reads back to the part map the pipeline expects")
        check(any("west" in w for w in warn), "a missing west set is reported as a stand-in")
        rp = root / "puppet_demo" / "rig.json"
        rg_ = json.loads(rp.read_text())
        keep_size = rg_["parts"]["neck"]["size"]
        rg_["parts"]["neck"]["size"] = [99, 99]
        rp.write_text(json.dumps(rg_))
        check(any("neck" in n for n in Puppet("puppet_demo", root).stale), "a part redrawn at another size is reported")
        rg_["parts"]["neck"]["size"] = keep_size
        rp.write_text(json.dumps(rg_))
        meta = json.loads((out / "meta.json").read_text())
        check(meta["parts"][0] == "none" and meta["diagonal_views"], "meta lists the parts and the diagonal rule")
        try:
            view(pp, None, True, ROOT / "art" / "output" / "x")
            check(False, "the viewer refuses to write outside .local")
        except SystemExit:
            check(True, "the viewer refuses to write outside .local")
        vw = view(pp, None, True, Path(tempfile.gettempdir()) / "puppet_selftest_view")
        check(len(vw) == 4 and all(p.exists() for p in vw), "the viewer writes sheets and loops at 1x and 4x")
        # seeding from a made-up reference: angles land on the leg parts, nothing else changes
        toy = {d: [C._toy_horse(d, p) for p in range(9)] for d in "SENW"}
        orig = C.load_look
        C.load_look = lambda spec: C.Look("toy", toy)
        try:
            before_neck = pp.rig["frames"]["walk"][3]["angles"].get("neck")
            seed(pp, "toy")
        finally:
            C.load_look = orig
        rig = json.loads((root / "puppet_demo" / "rig.json").read_text())
        w3 = rig["frames"]["walk"][3]["angles"]
        check(any(LEG.match(k) for k in w3) and w3.get("neck") == before_neck,
              "seed fills leg angles and leaves the other parts alone", w3)
        check("seeded_from" in rig, "the rig records what it was seeded from")
    bad = results.count(False)
    print(f"puppet selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


def _srgb_to_lin(a):
    a = a.astype(np.float64) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


if __name__ == "__main__":
    main()
