#!/usr/bin/env python3
"""The sprite studio: a sprite as a small project of layers, drawn and posed by commands, looked at through pictures
(Jay, 2026-12-08: "lets get it built so you have the best tools available to you to build the best art we can").
Design: docs/superpowers/specs/2026-12-08-sprite-studio-and-camera-tool-design.md, part 2.

  python art/workbench/studio.py new <name> [--size 64] [--views E,W] [--from ours:<sprite>] [--parts body=body,belly ...]
  python art/workbench/studio.py info <name>
  python art/workbench/studio.py layer <name> add|tag|pivot|z|rename|delete|lock|unlock <layer> [...]
  python art/workbench/studio.py ramp <name> <ramp> --from "#7a5230" [--steps 6]   (clean tone steps from one colour)
  python art/workbench/studio.py px|line|rect|ellipse|fill <name> --layer L [--view E] [--frame 0] <coords> <colour>
  python art/workbench/studio.py outline <name> --layer L|--all <colour> [--side inside|outside]
  python art/workbench/studio.py shade <name> --layer L --ramp R [--light ul] [--keep-outline]
  python art/workbench/studio.py move|nudge|flip|turn <name> --layer L [--box x0,y0,x1,y1] ...
  python art/workbench/studio.py lock <name> --layer L [--box ...] | --verify
  python art/workbench/studio.py undo <name>
  python art/workbench/studio.py view|onion|beside|sheet|gif <name> [--view E] [--frame 0] [--scale 8] [...]
  python art/workbench/studio.py frame <name> add|copy|time|pose|swap ...      (animation, part 3)
  python art/workbench/studio.py export <name> [--to <sprite>]                  (to the pipeline's folders, part 3)
  python art/workbench/studio.py selftest

A project lives in art/studio/<name>/: project.json (canvas, palette ramps, layers, frames and poses, locks' proof),
layers/<view>/<layer>.png (each layer's drawing on the canvas), swaps/<view>/<layer>@<frame>.png (a different drawing
of a part for one frame), locks/<view>/<layer>.png (approved pixels, which refuse paint). Undo history and previews
are local (.local/studio/<name>/). Every drawing command writes a preview (the frame at 8x beside it at game size) and
prints its path. Colours: "#rrggbb", "<ramp>:<step>" (step 0 = darkest), or "clear".

Nothing Tibia-made enters a project: `beside` only draws a Tibia look next to ours in a local picture. Our own
approved sprites may be imported (`new --from ours:<sprite>`), split into layers by the pipeline's part-id pass.
"""
from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import construct as cs  # noqa: E402

ROOT = HERE.parents[1]
STUDIO = Path(os.environ["SPIRE_STUDIO"]) if os.environ.get("SPIRE_STUDIO") else ROOT / "art" / "studio"
LOCAL = cs.LOCAL
WORK = LOCAL / "studio"
BG = cs.BG

# the pipeline's parts gathered into layers when a finished sprite is imported (first match wins)
DEFAULT_PARTS = [("tack", ("pad", "pad_rim", "strap", "rope", "bar")),
                 ("mane", ("mane", "mane_hi")),
                 ("head", ("head", "snout", "nose", "ear", "jaw", "muzzle", "eye", "rim", "glint", "line")),
                 ("near_legs", ("leg_near", "paw_near", "sock_near", "sock_mid")),
                 ("far_legs", ("leg_far", "paw_far", "sock_far")),
                 ("tail", ("tail_base", "tail_tip")),
                 ("body", ("body", "belly", "neck", "stripe", "muscle"))]
Z_ORDER = ["far_legs", "tail", "body", "near_legs", "head", "mane", "tack"]


# ================================================================ the project on disk
class Project:
    def __init__(self, name, root=None):
        self.name = name
        self.dir = (root or STUDIO) / name
        self.work = WORK / name
        p = self.dir / "project.json"
        if not p.exists():
            raise SystemExit(f"no studio project {self.dir}; make one with: studio.py new {name}")
        self.data = json.loads(p.read_text(encoding="utf-8"))

    # ---- files
    @property
    def size(self):
        return self.data["size"]

    def layer_names(self):
        return [l["name"] for l in sorted(self.data["layers"], key=lambda l: l["z"])]

    def layer(self, name):
        for l in self.data["layers"]:
            if l["name"] == name:
                return l
        raise SystemExit(f"no layer '{name}' in {self.name} (layers: {', '.join(self.layer_names())})")

    def _path(self, kind, view, name):
        return self.dir / kind / view / f"{name}.png"

    def image(self, view, name, frame=None):
        """A layer's drawing (or its swap drawing for that frame, when the frame has one)."""
        if frame is not None:
            sw = self.pose(view, frame).get(name, {}).get("swap")
            if sw:
                p = self.dir / "swaps" / view / f"{name}@{sw}.png"
                if p.exists():
                    return np.array(Image.open(p).convert("RGBA"))
        p = self._path("layers", view, name)
        if p.exists():
            return np.array(Image.open(p).convert("RGBA"))
        return np.zeros((self.size, self.size, 4), np.uint8)

    def save_image(self, view, name, img, frame=None):
        sw = self.pose(view, frame).get(name, {}).get("swap") if frame is not None else None
        p = self.dir / "swaps" / view / f"{name}@{sw}.png" if sw else self._path("layers", view, name)
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img.astype(np.uint8)).save(p)

    def lock_mask(self, view, name):
        p = self._path("locks", view, name)
        if p.exists():
            return np.array(Image.open(p).convert("L")) > 0
        return np.zeros((self.size, self.size), bool)

    def save(self):
        (self.dir / "project.json").write_text(json.dumps(self.data, indent=1) + "\n", encoding="utf-8")

    # ---- frames
    def frames(self, view):
        return self.data["frames"][view]

    def pose(self, view, frame):
        fr = self.frames(view)
        if not (0 <= frame < len(fr)):
            raise SystemExit(f"{self.name} facing {view} has frames 0-{len(fr) - 1}")
        return fr[frame]["pose"]

    # ---- history
    def snapshot(self, what):
        """Keep a copy of the project before a change (local), so undo can put it back."""
        hist = self.work / "history"
        hist.mkdir(parents=True, exist_ok=True)
        n = len([d for d in hist.iterdir() if d.is_dir()])
        dst = hist / f"{n:04d}"
        shutil.copytree(self.dir, dst)
        (dst / "_what.txt").write_text(what, encoding="utf-8")

    def undo(self):
        hist = self.work / "history"
        steps = sorted(d for d in hist.iterdir() if d.is_dir()) if hist.exists() else []
        if not steps:
            raise SystemExit("nothing to undo")
        last = steps[-1]
        what = (last / "_what.txt").read_text(encoding="utf-8")
        shutil.rmtree(self.dir)
        shutil.copytree(last, self.dir)
        (self.dir / "_what.txt").unlink()
        shutil.rmtree(last)
        self.data = json.loads((self.dir / "project.json").read_text(encoding="utf-8"))
        return what


def new_project(name, size=64, views=("E", "W"), diagonal=True, root=None):
    d = (root or STUDIO) / name
    if (d / "project.json").exists():
        raise SystemExit(f"{d} already exists")
    d.mkdir(parents=True, exist_ok=True)
    data = {"name": name, "size": size, "views": list(views), "diagonal": diagonal,
            "note": "south = east turned about the diagonal, north = west turned (Tibia's rule)" if diagonal else "",
            "palette": {}, "layers": [], "locks": {},
            "frames": {v: [{"name": "stand", "ms": 0, "pose": {}}] for v in views}, "source": None}
    (d / "project.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return Project(name, root)


# ================================================================ colours
def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def colour(pr, spec):
    """'#rrggbb' -> (r, g, b, 255); '<ramp>:<step>' -> that step; 'clear' -> transparent."""
    if spec == "clear":
        return (0, 0, 0, 0)
    if spec.startswith("#"):
        return hexrgb(spec) + (255,)
    if ":" in spec:
        ramp, step = spec.rsplit(":", 1)
        r = pr.data["palette"].get(ramp)
        if r is None:
            raise SystemExit(f"no ramp '{ramp}' (ramps: {', '.join(pr.data['palette']) or 'none'})")
        return hexrgb(r[max(0, min(len(r) - 1, int(step)))]) + (255,)
    raise SystemExit(f"colour '{spec}': use #rrggbb, <ramp>:<step> or clear")


def make_ramp(base, steps=6, spread=0.62, hue_shift=0.035):
    """Clean tone steps from one colour: darker steps cooler and a little more saturated, lighter steps warmer and a
    little less saturated (the way hand-made sprites shade), evenly spaced in value round the given colour."""
    r, g, b = [v / 255 for v in hexrgb(base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    mid = (steps - 1) / 2
    for i in range(steps):
        t = (i - mid) / max(mid, 1)                              # -1 darkest .. +1 lightest
        vv = min(1.0, max(0.04, v * (1 + t * spread) if t < 0 else v + (1 - v) * t * spread * 0.85))
        ss = min(1.0, max(0.0, s * (1 - 0.25 * t)))
        hh = (h - hue_shift * t) % 1.0 if s > 0.05 else h       # warm (toward orange) as it lightens
        rr, gg, bb = colorsys.hsv_to_rgb(hh, ss, vv)
        out.append("#%02x%02x%02x" % (round(rr * 255), round(gg * 255), round(bb * 255)))
    return out


# ================================================================ painting with locks
def paint(pr, view, layer, frame, mask, col):
    """Set the pixels in mask to col on a layer (its swap drawing for the frame, if any). Locked pixels refuse.
    Returns (changed, refused)."""
    lay = pr.layer(layer)
    if lay.get("locked"):
        raise SystemExit(f"layer '{layer}' is locked whole (studio.py layer {pr.name} unlock {layer})")
    img = pr.image(view, layer, frame)
    lk = pr.lock_mask(view, layer)
    refused = int((mask & lk).sum())
    m = mask & ~lk
    before = img.copy()
    img[m] = col
    changed = int(np.any(before != img, axis=-1).sum())
    pr.save_image(view, layer, img, frame)
    return changed, refused


def shape_mask(size, kind, args):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    if kind == "px":
        for xy in args.points:
            x, y = (int(v) for v in xy.split(","))
            d.point((x, y), fill=255)
    elif kind == "line":
        pts = [tuple(int(v) for v in xy.split(",")) for xy in args.points]
        d.line(pts, fill=255, width=args.width)
    elif kind in ("rect", "ellipse"):
        x0, y0, x1, y1 = (int(v) for v in args.box.split(","))
        (d.rectangle if kind == "rect" else d.ellipse)([x0, y0, x1, y1], fill=255 if args.filled else None,
                                                         outline=255)
    return np.array(m) > 0


def flood(img, x, y):
    """Pixels of the same colour joined to (x, y) (four-way)."""
    h, w = img.shape[:2]
    target = img[y, x].copy()
    same = np.all(img == target, axis=-1)
    out = np.zeros((h, w), bool)
    stack = [(y, x)]
    while stack:
        cy, cx = stack.pop()
        if 0 <= cy < h and 0 <= cx < w and same[cy, cx] and not out[cy, cx]:
            out[cy, cx] = True
            stack += [(cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)]
    return out


def shade_layer(img, ramp_cols, light=(-0.62, -0.78), keep_outline=True, core=0.62, bounce=0.18):
    """A ramp laid over a layer's own shape: lit toward the light, a core shadow band past the turn of the form, a
    little bounce light at the far edge; values snapped to the ramp's clean steps. Outline pixels stay."""
    a = img[..., 3] > 0
    if not a.any():
        return img
    L = cs.luminance(img[..., :3])
    edge = a & ~cs.erode(a, 1)
    keep = edge & (L < cs.OUTLINE_LUM) if keep_outline else np.zeros_like(a)
    inner = a & ~keep
    # roundness from the distance to the edge, direction from the light
    dist = np.zeros(a.shape, float)
    cur = inner.copy()
    k = 0
    while cur.any():
        k += 1
        dist[cur] = k
        cur = cs.erode(cur, 1)
    dome = np.sqrt(np.clip(dist / max(dist.max(), 1), 0, 1))
    ys, xs = np.nonzero(inner)
    cx, cy = xs.mean(), ys.mean()
    span = max(1.0, max(xs.max() - xs.min(), ys.max() - ys.min()) / 2)
    lx, ly = light
    facing = ((np.arange(a.shape[1])[None, :] - cx) * lx + (np.arange(a.shape[0])[:, None] - cy) * ly) / span
    v = 0.55 * np.clip(facing, -1, 1) + 0.45 * (dome * 2 - 1)
    v = (v - v[inner].min()) / max(np.ptp(v[inner]), 1e-6)
    v = np.where(inner & (v < 1 - core) & (v > 1 - core - 0.18), v - 0.12, v)        # core shadow band
    far_edge = inner & (dist <= 1.5) & (facing < -0.4)
    v = np.where(far_edge, v + bounce, v)                                               # bounce light
    n = len(ramp_cols)
    idx = np.clip((v * n).astype(int), 0, n - 1)
    out = img.copy()
    cols = np.array([hexrgb(c) for c in ramp_cols], np.uint8)
    out[inner, :3] = cols[idx[inner]]
    return out


def outline_layer(img, col, side="inside"):
    a = img[..., 3] > 0
    out = img.copy()
    if side == "inside":
        out[a & ~cs.erode(a, 1)] = col
    else:
        ring = cs.dilate(a, 1) & ~a
        ring &= ~(cs.dilate(a, 1) & ~cs.erode(cs.dilate(a, 1), 1) & False)
        out[ring] = col
    return out


# ================================================================ composing a frame
def compose(pr, view, frame, hide=(), only=None):
    """The frame as the game shows it: each layer (or its swap) posed by the frame's offset and turn, in z order."""
    sys.path.insert(0, str(HERE))
    from puppet import turn as pturn
    size = pr.size
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pose = pr.pose(view, frame)
    for name in pr.layer_names():
        if name in hide or (only and name not in only):
            continue
        p = pose.get(name, {})
        if p.get("hide"):
            continue
        img = pr.image(view, name, frame)
        if not (img[..., 3] > 0).any():
            continue
        dx, dy, ang = int(p.get("dx", 0)), int(p.get("dy", 0)), float(p.get("turn", 0))
        if ang:
            piv = pr.layer(name).get("pivot") or [size // 2, size // 2]
            t, (px_, py_) = pturn(img, ang, tuple(piv))
            layer_img = np.zeros((size, size, 4), np.uint8)
            ox, oy = int(round(piv[0] - px_)), int(round(piv[1] - py_))
            th, tw = t.shape[:2]
            ys0, xs0 = max(0, oy), max(0, ox)
            ys1, xs1 = min(size, oy + th), min(size, ox + tw)
            if ys1 > ys0 and xs1 > xs0:
                layer_img[ys0:ys1, xs0:xs1] = t[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
            img = layer_img
        if dx or dy:
            img = np.roll(np.roll(img, dy, 0), dx, 1)
        out.alpha_composite(Image.fromarray(img))
    return np.array(out)


def full_view(pr, view, frame):
    """Any of the four directions: drawn views directly, south and north turned from east and west."""
    if view in pr.data["views"]:
        return compose(pr, view, frame)
    if pr.data.get("diagonal") and view in "SN":
        src = "E" if view == "S" else "W"
        if src in pr.data["views"]:
            return compose(pr, src, frame).transpose(1, 0, 2).copy()
    raise SystemExit(f"{pr.name} has no {view} view")


# ================================================================ pictures
def _ground_tile():
    p = LOCAL / "artref" / "ground.png"
    return np.array(Image.open(p).convert("RGBA")) if p.exists() else None


def picture(img, scale=8, grid=True, ground=False):
    h, w = img.shape[:2]
    base = Image.new("RGBA", (w, h), BG + (255,))
    if ground:
        g = _ground_tile()
        if g is not None:
            for y in range(0, h, g.shape[0]):
                for x in range(0, w, g.shape[1]):
                    base.alpha_composite(Image.fromarray(g), (x, y))
    base.alpha_composite(Image.fromarray(img))
    big = base.convert("RGB").resize((w * scale, h * scale), Image.NEAREST)
    if grid and scale >= 4:
        d = ImageDraw.Draw(big)
        for i in range(0, w + 1):
            col = (120, 120, 120) if i % 8 else (70, 70, 70)
            d.line([(i * scale, 0), (i * scale, h * scale)], fill=col)
            d.line([(0, i * scale), (w * scale, i * scale)], fill=col)
    return big


def preview(pr, view, frame, note=""):
    """The frame at 8x with a grid, beside it at game size: written after every drawing command."""
    img = full_view(pr, view, frame)
    big = picture(img, 8)
    small = picture(img, 1, grid=False)
    sheet = Image.new("RGB", (big.width + small.width + 30, big.height + 24), (40, 40, 40))
    sheet.paste(big, (6, 20))
    sheet.paste(small, (big.width + 18, 20))
    ImageDraw.Draw(sheet).text((6, 4), f"{pr.name} facing {view} frame {frame}  {note}"[:150], fill=(230, 230, 230),
                               font=cs._font(11))
    pr.work.mkdir(parents=True, exist_ok=True)
    p = pr.work / "preview.png"
    sheet.save(p)
    return p


def onion_picture(pr, view, frame, scale=8):
    n = len(pr.frames(view))
    prev, nxt = full_view(pr, view, (frame - 1) % n), full_view(pr, view, (frame + 1) % n)
    cur = full_view(pr, view, frame)
    base = Image.new("RGBA", cur.shape[1::-1], BG + (255,))
    for im, tint in ((prev, (60, 120, 255)), (nxt, (255, 70, 70))):
        t = im.copy()
        a = t[..., 3] > 0
        t[a, :3] = (t[a, :3] * 0.4 + np.array(tint) * 0.6).astype(np.uint8)
        t[..., 3] = np.where(a, 110, 0)
        base.alpha_composite(Image.fromarray(t))
    base.alpha_composite(Image.fromarray(cur))
    return base.convert("RGB").resize((cur.shape[1] * scale, cur.shape[0] * scale), Image.NEAREST)


# ================================================================ importing one of our finished sprites
def _ids_for(sprite, d, f, frame_img, meta):
    """The part of each pixel of a finished frame, from the pipeline's id pass (scaled down and lined up)."""
    from io import BytesIO  # noqa: F401
    p = ROOT / "art" / "output" / sprite / "passes" / f"{d}_{f}_id.png"
    if not p.exists():
        return None
    idp = np.array(Image.open(p))
    ss = int(meta.get("supersample", idp.shape[0] // frame_img.shape[0]))
    lin = np.where(idp[..., 0] / 255 <= 0.04045, idp[..., 0] / 255 / 12.92, ((idp[..., 0] / 255 + 0.055) / 1.055) ** 2.4)
    ids = np.rint(lin * 255 / 8).astype(int)
    ids[idp[..., 3] <= 127] = 0
    n = ids.shape[0] // ss
    blocks = ids[:n * ss, :n * ss].reshape(n, ss, n, ss).transpose(0, 2, 1, 3).reshape(n, n, ss * ss)
    small = np.zeros((n, n), int)
    for y in range(n):
        for x in range(n):
            blk = blocks[y, x]
            blk = blk[blk > 0]
            if len(blk):
                small[y, x] = np.bincount(blk).argmax()
    H = frame_img.shape[0]
    fa = frame_img[..., 3] > 0
    big = np.zeros((n + 2 * H, n + 2 * H), int)
    big[H:H + n, H:H + n] = small
    best, bs = (0, 0), -1e9
    for oy in range(0, n + H + 1):                         # where the frame's window sits on the render
        for ox in range(0, n + H + 1):
            win = big[oy:oy + H, ox:ox + H] > 0
            if not win.any():
                continue
            sc = (win & fa).sum() - 0.5 * (win ^ fa).sum()
            if sc > bs:
                best, bs = (ox, oy), sc
    small = big[best[1]:best[1] + H, best[0]:best[0] + H].copy()
    # pixels of the frame with no part: the nearest part
    lab = np.where(fa, small, 0)
    todo = fa & (lab == 0)
    for _ in range(12):
        if not todo.any():
            break
        for oy, ox in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb = np.roll(np.roll(lab, oy, 0), ox, 1)
            fill = todo & (nb > 0)
            lab[fill] = nb[fill]
            todo = fa & (lab == 0)
    return lab


def import_sprite(pr, sprite, groups=None, frames=("stand",)):
    spec = f"ours:{sprite}"
    look = cs.load_look(spec)
    meta_p = ROOT / "art" / "output" / sprite.split("@")[0] / "meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    parts = meta.get("parts", [])
    groups = groups or DEFAULT_PARTS
    made = {}
    for v in pr.data["views"]:
        img = look.frames[v][0]
        size = pr.size
        if img.shape[0] != size:
            raise SystemExit(f"{sprite} is {img.shape[0]} px, the project {size}")
        lab = _ids_for(sprite.split("@")[0], v, 0, img, meta)
        layers = {}
        if lab is None or not parts:
            layers["drawing"] = img.copy()
        else:
            used = np.zeros(lab.shape, bool)
            for gname, members in groups:
                ids = [parts.index(m) for m in members if m in parts]
                m = np.isin(lab, ids) & (img[..., 3] > 0) & ~used
                if m.any():
                    li = np.zeros_like(img)
                    li[m] = img[m]
                    layers[gname] = li
                    used |= m
            rest = (img[..., 3] > 0) & ~used
            if rest.any():
                li = np.zeros_like(img)
                li[rest] = img[rest]
                layers["other"] = li
        for gname, li in layers.items():
            if gname not in [l["name"] for l in pr.data["layers"]]:
                z = Z_ORDER.index(gname) if gname in Z_ORDER else len(Z_ORDER)
                pr.data["layers"].append({"name": gname, "tag": gname, "pivot": None, "z": z, "locked": False})
            pr.save_image(v, gname, li)
            made.setdefault(gname, 0)
            made[gname] += int((li[..., 3] > 0).sum())
        # the layers must put the frame back together exactly
        back = compose(pr, v, 0)
        diff = int(np.any(back != img, axis=-1).sum())
        made[f"rebuilt_{v}_differs_px"] = diff
    pr.data["source"] = spec
    # a ramp per layer from its commonest mid colour
    pr.save()
    return made


# ================================================================ locks and their proof
def lock_proof(pr, view, layer):
    img = pr.image(view, layer)
    m = pr.lock_mask(view, layer)
    hsh = hashlib.sha1(np.ascontiguousarray(img[m]).tobytes() + np.packbits(m).tobytes()).hexdigest()[:16]
    return int(m.sum()), hsh


# ================================================================ commands
def _pr(a):
    return Project(a.name)


def _done(pr, view, frame, note):
    p = preview(pr, view, frame, note)
    print(f"{note}\npreview: {p}")
    open_ = [n for n in load_notes(pr) if n["status"] == "open"]
    if open_:
        print(f"open notes from the marking page ({len(open_)}; studio.py notes {pr.name}):")
        for n in open_[:5]:
            print("  " + note_line(n))


def cmd_new(a):
    views = a.views.split(",")
    pr = new_project(a.name, a.size, views, not a.no_diagonal)
    if a.from_puppet:
        rep = import_puppet(pr, a.from_puppet)
        for v, diffs in rep.items():
            print(f"facing {v}: {len(diffs)} frames from the puppet; px differing from its own render per frame: {diffs}")
    if a.from_:
        groups = None
        if a.parts:
            groups = [(g.split("=")[0], tuple(g.split("=")[1].split(","))) for g in a.parts]
        made = import_sprite(pr, a.from_.replace("ours:", ""), groups)
        print("layers: " + ", ".join(f"{k} {v} px" for k, v in made.items() if not k.startswith("rebuilt")))
        for k, v in made.items():
            if k.startswith("rebuilt"):
                print(f"{k.replace('rebuilt_', 'rebuilt facing ').replace('_differs_px', '')}: "
                      + ("the layers give back the frame exactly" if v == 0 else f"{v} px differ"))
    _done(pr, views[0], 0, f"new project {a.name}")


def cmd_info(a):
    pr = _pr(a)
    d = pr.data
    print(f"{pr.name}: {d['size']} px, views {','.join(d['views'])}" + (" (+ S, N by the diagonal turn)" if d["diagonal"] else ""))
    print("layers (bottom to top): " + ", ".join(
        f"{n}{' [locked]' if pr.layer(n).get('locked') else ''}" for n in pr.layer_names()))
    for v in d["views"]:
        print(f"  facing {v}: {len(d['frames'][v])} frame(s): " + ", ".join(
            f"{i}:{f['name']}{'(' + str(f['ms']) + ' ms)' if f.get('ms') else ''}" for i, f in enumerate(d["frames"][v])))
        for n in pr.layer_names():
            c, h = lock_proof(pr, v, n)
            if c:
                print(f"    {n}: {c} locked px, proof {h}")
    for r, cols in d["palette"].items():
        print(f"  ramp {r}: {' '.join(cols)}")


def cmd_layer(a):
    pr = _pr(a)
    pr.snapshot(f"layer {a.action} {a.layer}")
    if a.action == "add":
        if a.layer in pr.layer_names():
            raise SystemExit(f"layer {a.layer} exists")
        z = max([l["z"] for l in pr.data["layers"]] + [-1]) + 1
        pr.data["layers"].append({"name": a.layer, "tag": a.value or a.layer, "pivot": None, "z": z, "locked": False})
    elif a.action == "tag":
        pr.layer(a.layer)["tag"] = a.value
    elif a.action == "pivot":
        pr.layer(a.layer)["pivot"] = [int(v) for v in a.value.split(",")]
    elif a.action == "z":
        pr.layer(a.layer)["z"] = float(a.value)
    elif a.action == "rename":
        l = pr.layer(a.layer)
        for kind in ("layers", "locks"):
            for v in pr.data["views"]:
                p = pr._path(kind, v, a.layer)
                if p.exists():
                    p.rename(pr._path(kind, v, a.value))
        l["name"] = a.value
    elif a.action == "delete":
        pr.data["layers"] = [l for l in pr.data["layers"] if l["name"] != a.layer]
        for kind in ("layers", "locks"):
            for v in pr.data["views"]:
                p = pr._path(kind, v, a.layer)
                if p.exists():
                    p.unlink()
    elif a.action in ("lock", "unlock"):
        pr.layer(a.layer)["locked"] = a.action == "lock"
    pr.save()
    _done(pr, pr.data["views"][0], 0, f"layer {a.action} {a.layer}")


def cmd_ramp(a):
    pr = _pr(a)
    pr.snapshot(f"ramp {a.ramp}")
    cols = a.colours.split(",") if a.colours else make_ramp(a.from_, a.steps)
    pr.data["palette"][a.ramp] = cols
    pr.save()
    pr.work.mkdir(parents=True, exist_ok=True)
    sw = Image.new("RGB", (len(cols) * 40, 40))
    d = ImageDraw.Draw(sw)
    for i, c in enumerate(cols):
        d.rectangle([i * 40, 0, i * 40 + 39, 39], fill=hexrgb(c))
    sw.save(pr.work / f"ramp_{a.ramp}.png")
    print(f"ramp {a.ramp}: {' '.join(cols)}\nswatch: {pr.work / ('ramp_' + a.ramp + '.png')}")


def cmd_draw(a):
    pr = _pr(a)
    view, frame = a.view or pr.data["views"][0], a.frame
    pr.snapshot(f"{a.cmd} on {a.layer}")
    if a.cmd == "fill":
        x, y = (int(v) for v in a.points[0].split(","))
        mask = flood(pr.image(view, a.layer, frame), x, y)
    else:
        mask = shape_mask(pr.size, a.cmd, a)
    ch, ref = paint(pr, view, a.layer, frame, mask, colour(pr, a.colour))
    _done(pr, view, frame, f"{a.cmd} on {a.layer}: {ch} px changed" + (f", {ref} locked px refused" if ref else ""))


def cmd_outline(a):
    pr = _pr(a)
    view, frame = a.view or pr.data["views"][0], a.frame
    pr.snapshot(f"outline {a.layer or 'all'}")
    col = colour(pr, a.colour)
    names = pr.layer_names() if a.all else [a.layer]
    total, refused = 0, 0
    if a.all:                      # one outline round the whole figure, drawn on each layer where it falls
        fig = compose(pr, view, frame)[..., 3] > 0
        ring = (fig & ~cs.erode(fig, 1)) if a.side == "inside" else (cs.dilate(fig, 1) & ~fig)
        for n in names:
            own = pr.image(view, n, frame)[..., 3] > 0
            target = ring & (own if a.side == "inside" else cs.dilate(own, 1))
            ring = ring & ~target
            c, r = paint(pr, view, n, frame, target, col)
            total, refused = total + c, refused + r
    else:
        img = pr.image(view, a.layer, frame)
        new = outline_layer(img, col, a.side)
        mask = np.any(new != img, axis=-1)
        total, refused = paint(pr, view, a.layer, frame, mask, col)
    _done(pr, view, frame, f"outline: {total} px" + (f", {refused} locked px refused" if refused else ""))


def cmd_shade(a):
    pr = _pr(a)
    view, frame = a.view or pr.data["views"][0], a.frame
    ramp = pr.data["palette"].get(a.ramp)
    if not ramp:
        raise SystemExit(f"no ramp {a.ramp}")
    pr.snapshot(f"shade {a.layer} with {a.ramp}")
    lights = {"ul": (-0.62, -0.78), "u": (0, -1), "l": (-1, 0), "ur": (0.62, -0.78)}
    img = pr.image(view, a.layer, frame)
    new = shade_layer(img, ramp, lights[a.light], not a.no_keep_outline)
    diff = np.any(new != img, axis=-1)
    lk = pr.lock_mask(view, a.layer)
    out = img.copy()
    out[diff & ~lk] = new[diff & ~lk]
    pr.save_image(view, a.layer, out, frame)
    _done(pr, view, frame, f"shade {a.layer}: {int((diff & ~lk).sum())} px" +
          (f", {int((diff & lk).sum())} locked px refused" if (diff & lk).any() else ""))


def cmd_transform(a):
    pr = _pr(a)
    view, frame = a.view or pr.data["views"][0], a.frame
    pr.snapshot(f"{a.cmd} {a.layer}")
    img = pr.image(view, a.layer, frame)
    size = pr.size
    sel = np.zeros((size, size), bool)
    if a.box:
        x0, y0, x1, y1 = (int(v) for v in a.box.split(","))
        sel[y0:y1 + 1, x0:x1 + 1] = True
    else:
        sel[:] = True
    sel &= img[..., 3] > 0
    piece = np.zeros_like(img)
    piece[sel] = img[sel]
    if a.cmd in ("move", "nudge"):
        dx, dy = (int(v) for v in a.by.split(","))
        moved = np.roll(np.roll(piece, dy, 0), dx, 1)
    elif a.cmd == "flip":
        ys, xs = np.nonzero(sel)
        moved = np.zeros_like(piece)
        if a.axis == "h":
            c = xs.min() + xs.max()
            moved[ys, c - xs] = piece[ys, xs]
        else:
            c = ys.min() + ys.max()
            moved[c - ys, xs] = piece[ys, xs]
    else:
        from puppet import turn as pturn
        ys, xs = np.nonzero(sel)
        piv = tuple(int(v) for v in a.pivot.split(",")) if a.pivot else (int(xs.mean()), int(ys.mean()))
        t, (px_, py_) = pturn(piece, float(a.angle), piv)
        moved = np.zeros_like(piece)
        ox, oy = int(round(piv[0] - px_)), int(round(piv[1] - py_))
        th, tw = t.shape[:2]
        for yy in range(th):
            for xx in range(tw):
                Y, X = yy + oy, xx + ox
                if 0 <= Y < size and 0 <= X < size and t[yy, xx, 3]:
                    moved[Y, X] = t[yy, xx]
    lk = pr.lock_mask(view, a.layer)
    touched = sel | (moved[..., 3] > 0)
    if (touched & lk).any():
        raise SystemExit(f"refused: the {a.cmd} would change {int((touched & lk).sum())} locked px on {a.layer}")
    out = img.copy()
    out[sel] = 0
    m = moved[..., 3] > 0
    out[m] = moved[m]
    pr.save_image(view, a.layer, out, frame)
    _done(pr, view, frame, f"{a.cmd} {a.layer}: {int(sel.sum())} px")


def cmd_lock(a):
    pr = _pr(a)
    view = a.view or pr.data["views"][0]
    if a.verify:
        bad = []
        for v in pr.data["views"]:
            for n in pr.layer_names():
                c, h = lock_proof(pr, v, n)
                want = pr.data["locks"].get(f"{v}/{n}")
                if c and want and want != h:
                    bad.append(f"{v}/{n}")
                if c:
                    print(f"  facing {v} {n}: {c} locked px, proof {h} " + ("(unchanged)" if want == h else "(CHANGED)"))
        print("every locked pixel is as it was locked" if not bad else f"CHANGED since locked: {', '.join(bad)}")
        return
    pr.snapshot(f"lock {a.layer}")
    img = pr.image(view, a.layer)
    m = img[..., 3] > 0
    if a.box:
        x0, y0, x1, y1 = (int(v) for v in a.box.split(","))
        b = np.zeros_like(m)
        b[y0:y1 + 1, x0:x1 + 1] = True
        m &= b
    lk = pr.lock_mask(view, a.layer) | m
    if a.release:
        lk = pr.lock_mask(view, a.layer) & ~m
    p = pr._path("locks", view, a.layer)
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((lk * 255).astype(np.uint8)).save(p)
    c, h = lock_proof(pr, view, a.layer)
    pr.data["locks"][f"{view}/{a.layer}"] = h
    pr.save()
    print(f"facing {view} {a.layer}: {c} px locked, proof {h} (studio.py lock {pr.name} --verify checks it)")


def cmd_undo(a):
    pr = _pr(a)
    what = pr.undo()
    _done(pr, pr.data["views"][0], 0, f"undid: {what}")


def cmd_view(a):
    pr = _pr(a)
    view = a.view or pr.data["views"][0]
    pr.work.mkdir(parents=True, exist_ok=True)
    if a.cmd == "view":
        img = full_view(pr, view, a.frame)
        if a.hide:
            img = compose(pr, view, a.frame, hide=a.hide.split(","))
        pic = picture(img, a.scale, not a.no_grid, a.ground)
        p = pr.work / f"view_{view}_{a.frame}.png"
    elif a.cmd == "onion":
        pic = onion_picture(pr, view, a.frame, a.scale)
        p = pr.work / f"onion_{view}_{a.frame}.png"
    elif a.cmd == "beside":
        look = cs.load_look(a.ref)
        ours = picture(full_view(pr, view, a.frame), a.scale, not a.no_grid)
        fi = min(a.frame, len(look.frames[view]) - 1)
        theirs = picture(look.frames[view][fi], a.scale, not a.no_grid)
        pic = Image.new("RGB", (ours.width + theirs.width + 18, max(ours.height, theirs.height) + 22), (40, 40, 40))
        pic.paste(ours, (6, 18))
        pic.paste(theirs, (ours.width + 12, 18))
        ImageDraw.Draw(pic).text((6, 3), f"{pr.name} | {look.label}, facing {view} frame {a.frame}", fill=(230, 230, 230),
                                 font=cs._font(11))
        p = cs.guard_out(pr.work / f"beside_{view}_{a.frame}.png")
    elif a.cmd == "sheet":
        dirs = "NESW"
        n = max(len(pr.frames(v)) for v in pr.data["views"])
        cell = pr.size * a.scale
        pic = Image.new("RGB", (n * (cell + 4) + 4, 4 * (cell + 4) + 4), (40, 40, 40))
        for r, d in enumerate(dirs):
            try:
                for f in range(n):
                    pic.paste(picture(full_view(pr, d, min(f, len(pr.frames('E' if d in 'ES' else 'W')) - 1)),
                                      a.scale, False), (4 + f * (cell + 4), 4 + r * (cell + 4)))
            except SystemExit:
                continue
        p = pr.work / "sheet.png"
    else:  # gif
        n = len(pr.frames(view))
        start = 1 if n > 1 else 0
        ims = [picture(full_view(pr, view, f), a.scale, False) for f in range(start, n)]
        ms = [max(40, pr.frames(view)[f].get("ms") or 120) for f in range(start, n)]
        p = pr.work / f"walk_{view}.gif"
        ims[0].save(p, save_all=True, append_images=ims[1:], duration=ms, loop=0, disposal=2)
        print(f"wrote {p}")
        return
    pic.save(p)
    print(f"wrote {p}")


# ================================================================ animating (part 3)
def _view_arg(pr, a):
    return a.view or pr.data["views"][0]


def cmd_frame(a):
    pr = _pr(a)
    view = _view_arg(pr, a)
    frs = pr.frames(view)
    pr.snapshot(f"frame {a.action}")
    if a.action == "add":
        src = frs[a.copy if a.copy is not None else len(frs) - 1]
        frs.append({"name": a.label or f"walk{len(frs)}", "ms": a.ms or src.get("ms", 0),
                    "pose": json.loads(json.dumps(src["pose"]))})
        a.frame = len(frs) - 1
        note = f"added frame {a.frame} (pose copied from {a.copy if a.copy is not None else len(frs) - 2})"
    elif a.action == "copy":
        frs[a.frame]["pose"] = json.loads(json.dumps(frs[a.copy]["pose"]))
        note = f"frame {a.frame} takes frame {a.copy}'s pose"
    elif a.action == "time":
        frs[a.frame]["ms"] = int(a.ms)
        note = f"frame {a.frame}: {a.ms} ms"
    elif a.action == "pose":
        p = frs[a.frame]["pose"].setdefault(a.layer, {})
        for k in ("dx", "dy", "turn"):
            v = getattr(a, k)
            if v is not None:
                p[k] = float(v) if k == "turn" else int(v)
        if a.hide:
            p["hide"] = True
        if a.show:
            p.pop("hide", None)
        note = f"frame {a.frame} {a.layer}: " + ", ".join(f"{k} {p[k]}" for k in ("dx", "dy", "turn") if k in p)
    elif a.action == "swap":
        # bake the layer as this frame poses it into its own drawing for the frame, ready to be cleaned by hand
        posed = compose(pr, view, a.frame, only=[a.layer])
        key = f"{a.frame}"
        p = frs[a.frame]["pose"].setdefault(a.layer, {})
        p.update({"dx": 0, "dy": 0, "turn": 0, "swap": key})
        pth = pr.dir / "swaps" / view / f"{a.layer}@{key}.png"
        pth.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(posed).save(pth)
        note = (f"frame {a.frame} {a.layer}: now its own drawing (swaps/{view}/{a.layer}@{key}.png), baked from its pose; "
                f"draw on it with --frame {a.frame}")
    elif a.action == "unswap":
        frs[a.frame]["pose"].get(a.layer, {}).pop("swap", None)
        note = f"frame {a.frame} {a.layer}: back to the shared drawing"
    elif a.action == "delete":
        frs.pop(a.frame)
        a.frame = 0
        note = "frame deleted"
    pr.save()
    _done(pr, view, a.frame, note)


def seed_walk(pr, ref_spec, view, frames=None, ms=None):
    """Walk frames seeded from a Tibia look's walk: how many frames, and how far the head, mane, back and tail of the
    look rise and fall in each (the motion check's tracks). Only those offsets are taken, never a pixel. Legs: when the
    project has layers tagged near_fore, far_fore, near_hind, far_hind, each gets the look's leg angle per frame (the
    construction study's leg tracer); otherwise the angles are printed for posing by hand."""
    look = cs.load_look(ref_spec)
    ms_ = cs.motion_study(look, view)
    n = frames or look.n_walk
    tr = ms_["track"]
    stand = pr.frames(view)[0]
    bodyish = {"head": "head", "mane": "mane", "tail": "tail", "body": "back line", "neck": "mane"}
    out = [pr.frames(view)[0]]
    legs_note = []
    leg_layers = {l["tag"]: l["name"] for l in pr.data["layers"] if l.get("tag") in
                  ("near_fore", "far_fore", "near_hind", "far_hind")}
    traced = [cs.trace_legs(f, view)[0] for f in look.frames[view][1:n + 1]] if view in "EW" else []
    for i in range(n):
        pose = json.loads(json.dumps(stand["pose"]))
        for l in pr.data["layers"]:
            key = bodyish.get(l["tag"]) or bodyish.get(l["name"])
            if key and key in tr:
                t = tr[key]
                pose.setdefault(l["name"], {})["dy"] = int(round(t["dy"][i % len(t["dy"])]))
        if traced:
            row = []
            for leg in traced[i % len(traced)]:
                role = leg.get("role", "")
                tag = role.replace(" ", "_")
                if leg["segments"]:
                    ang = leg["segments"][0]["angle"]
                    row.append(f"{role} {ang:+.0f}")
                    if tag in leg_layers:
                        pose.setdefault(leg_layers[tag], {})["turn"] = float(-ang if view == "E" else ang)
            legs_note.append(f"frame {i + 1}: " + (", ".join(row) or "no leg traced"))
        out.append({"name": f"walk{i + 1}", "ms": ms or 120, "pose": pose})
    pr.data["frames"][view] = out
    return legs_note


def cmd_seed(a):
    pr = _pr(a)
    view = _view_arg(pr, a)
    pr.snapshot(f"seed walk from {a.ref}")
    notes = seed_walk(pr, a.ref, view, a.frames, a.ms)
    pr.save()
    print(f"seeded {len(pr.frames(view)) - 1} walk frames facing {view} from {a.ref}'s bob (offsets only, no pixels)")
    if notes:
        print("the look's upper-leg angles per frame (degrees from straight down, plus = toward the way it faces):")
        for nt in notes:
            print("  " + nt)
    _done(pr, view, 1, "seeded walk, frame 1")


# ================================================================ out to the pipeline
def export(pr, to, force=False):
    """Frames to art/output/<to>/frames/<D>_<i>.png in every direction (S and N by the diagonal turn), meta.json,
    a sheet and walk loops: the form the installers and the checks already read."""
    out = ROOT / "art" / "output" / to
    meta_p = out / "meta.json"
    if meta_p.exists() and not force:
        m = json.loads(meta_p.read_text(encoding="utf-8"))
        if m.get("studio") != pr.name:
            raise SystemExit(f"refused: {out} was not written by studio project {pr.name} (pass --force only if it "
                             f"is yours to overwrite)")
    (out / "frames").mkdir(parents=True, exist_ok=True)
    n = max(len(pr.frames(v)) for v in pr.data["views"])
    dirs = "NESW" if pr.data.get("diagonal") or set(pr.data["views"]) >= set("NESW") else "".join(pr.data["views"])
    for f in (out / "frames").glob("*.png"):
        f.unlink()
    for d in dirs:
        src = d if d in pr.data["views"] else ("E" if d == "S" else "W")
        for i in range(len(pr.frames(src))):
            Image.fromarray(full_view(pr, d, i)).save(out / "frames" / f"{d}_{i}.png")
    meta = {"name": to, "studio": pr.name, "walk_frames": n - 1, "order": list("NESW"),
            "diagonal_views": bool(pr.data.get("diagonal")), "shift": [0, 0], "auto_place": None,
            "ms": {v: [f.get("ms", 0) for f in pr.frames(v)] for v in pr.data["views"]}}
    meta_p.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    cell = pr.size
    sheet = Image.new("RGBA", (n * cell, 4 * cell), (0, 0, 0, 0))
    for r, d in enumerate("NESW"):
        p_ = out / "frames" / f"{d}_0.png"
        if not p_.exists():
            continue
        for i in range(n):
            q = out / "frames" / f"{d}_{i}.png"
            if q.exists():
                sheet.paste(Image.open(q), (i * cell, r * cell))
    sheet.save(out / f"{to}_sheet.png")
    for d in "NESW":
        fr = sorted((out / "frames").glob(f"{d}_*.png"), key=lambda q: int(q.stem.split("_")[1]))[1:]
        if len(fr) > 1:
            ims = [picture(np.array(Image.open(q)), 1, False) for q in fr]
            ims[0].save(out / f"walk_{d}.gif", save_all=True, append_images=ims[1:], duration=120, loop=0)
    return out


# ================================================================ the camera's silhouette mask (the camera ladder)
CAMERAS = HERE / "cameras"
MASK_BUDGET = 0.02            # pixels drawn more than 1 px outside the mask, as a share of the figure, before export refuses


def load_masks(camera):
    out = {}
    for d in "NESW":
        q = CAMERAS / f"{camera}_mask_{d}.png"
        if q.exists():
            out[d] = np.array(Image.open(q).convert("L")) > 0
    if not out:
        raise SystemExit(f"no masks for camera '{camera}' (camera.py ladder --pick <rung> --name {camera} writes them)")
    return out


def mask_report(pr, camera, frame=0):
    """For each direction, our drawn frame against the camera's silhouette mask, lined up by the shift that fits best
    (within 6 px): every pixel drawn more than 1 px outside the mask, grouped into boxes, and the share of the figure."""
    masks = load_masks(camera)
    rep = {}
    for d, m in masks.items():
        try:
            img = full_view(pr, d, frame)
        except SystemExit:
            continue
        a = img[..., 3] > 0
        if not a.any():
            continue
        best, bs = (0, 0), -1.0
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                sh = np.roll(np.roll(m, dy, 0), dx, 1)
                u = (a | sh).sum()
                sc = (a & sh).sum() / u if u else 0
                if sc > bs:
                    best, bs = (dx, dy), sc
        mm = np.roll(np.roll(m, best[1], 0), best[0], 1)
        out = a & ~cs.dilate(mm, 1)
        missing = cs.erode(mm, 1) & ~a
        boxes = [cs.box_of(cy, cx) + [int(n)] for n, cy, cx in cs.components(out)]
        rep[d] = {"outside": int(out.sum()), "figure": int(a.sum()), "share": round(float(out.sum() / a.sum()), 4),
                  "missing": int(missing.sum()), "shift": list(best), "overlap": round(float(bs), 3), "boxes": boxes,
                  "_out": out, "_mask": mm, "_img": img}
    return rep


def mask_lines(rep, budget):
    lines = []
    for d, r in rep.items():
        over = r["share"] > budget
        lines.append(f"facing {d}: {r['outside']} px drawn more than 1 px outside the camera's silhouette "
                     f"({r['share']:.1%} of the figure; budget {budget:.0%}){' OVER' if over else ''}; "
                     f"{r['missing']} px of the silhouette left empty; outline overlap {r['overlap']:.0%}"
                     + (f" (mask lined up {r['shift'][0]:+d},{r['shift'][1]:+d} px)" if any(r["shift"]) else ""))
        for x0, y0, x1, y1, n in sorted(r["boxes"], key=lambda b: -b[4])[:8]:
            lines.append(f"    x {x0}-{x1} y {y0}-{y1}: {n} px")
    return lines


def mask_picture(pr, rep, path, scale=6):
    cells = []
    for d, r in rep.items():
        base = np.array(picture(r["_img"], 1, False)).copy()
        edge = r["_mask"] & ~cs.erode(r["_mask"], 1)
        base[edge] = (0, 200, 255)
        base[r["_out"]] = (255, 30, 30)
        cells.append(Image.fromarray(base).resize((pr.size * scale, pr.size * scale), Image.NEAREST))
    sheet = Image.new("RGB", (len(cells) * (pr.size * scale + 6) + 6, pr.size * scale + 12), (40, 40, 40))
    for i, c in enumerate(cells):
        sheet.paste(c, (6 + i * (pr.size * scale + 6), 6))
    sheet.save(path)


def cmd_mask(a):
    pr = _pr(a)
    if a.camera:
        pr.data["mask"] = {"camera": a.camera, "budget": a.budget if a.budget is not None else MASK_BUDGET}
        pr.save()
    cfg = pr.data.get("mask")
    if not cfg:
        raise SystemExit(f"no camera set: studio.py mask {pr.name} --camera horse")
    rep = mask_report(pr, cfg["camera"], a.frame)
    print(f"{pr.name} frame {a.frame} against camera '{cfg['camera']}' (red = outside by more than 1 px, cyan = the "
          f"camera's silhouette):")
    for line in mask_lines(rep, cfg["budget"]):
        print("  " + line)
    pr.work.mkdir(parents=True, exist_ok=True)
    pic = pr.work / "mask.png"
    mask_picture(pr, rep, pic)
    print(f"picture: {pic}")
    return rep


def mask_gate(pr, override=None):
    """Export to the lead refuses a standing frame drawn outside its camera's silhouette by more than the budget,
    unless an override note says why (kept in the project)."""
    cfg = pr.data.get("mask")
    if not cfg:
        return
    rep = mask_report(pr, cfg["camera"], 0)
    over = {d: r for d, r in rep.items() if r["share"] > cfg["budget"]}
    if not over:
        return
    if override:
        import datetime
        pr.data.setdefault("mask_overrides", []).append(
            {"when": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "note": override,
             "over": {d: r["share"] for d, r in over.items()}})
        pr.save()
        print("exporting over the silhouette budget, override noted: " + override)
        return
    raise SystemExit("refused: the standing frame leaves the camera's silhouette by more than the budget:\n  "
                     + "\n  ".join(mask_lines(over, cfg["budget"]))
                     + f"\n(studio.py mask {pr.name} shows where; export --override \"<why>\" sends it anyway, noted)")


def cmd_export(a):
    pr = _pr(a)
    mask_gate(pr, a.override)
    out = export(pr, a.to or pr.name + "_studio", a.force)
    print(f"wrote {out} (frames for N E S W, meta.json, sheet, walk loops)")


def cmd_check(a):
    """Export to a scratch sprite and run the existing checks on it against a Tibia look."""
    import subprocess
    pr = _pr(a)
    to = a.to or pr.name + "_studio"
    export(pr, to, a.force)
    py = sys.executable
    runs = {"compare": [py, str(HERE / "construct.py"), "compare", f"ours:{to}", a.ref, "--top", "12"],
            "motion": [py, str(HERE / "construct.py"), "motion", f"ours:{to}", a.ref],
            "angle": [py, str(HERE / "construct.py"), "angle", f"ours:{to}", a.ref]}
    if a.camera:
        runs["camera"] = [py, str(HERE / "camera.py"), "check", f"ours:{to}", "--camera", a.camera] + \
                         (["--body", a.body] if a.body else [])
    for k in a.checks.split(","):
        print(f"===== {k} =====")
        r = subprocess.run(runs[k], capture_output=True, text=True, cwd=ROOT)
        print((r.stdout or "")[-4000:] + (r.stderr[-1500:] if r.returncode else ""))


# ================================================================ opening a puppet as a studio project
def import_puppet(pr, puppet_name):
    """Each puppet part becomes a layer (its pixels as the stand frame shows them), its pivot where the stand puts
    it; each walk frame becomes a pose: the part's turn and how far its pivot moved. Returns per-frame differences
    from the puppet's own render (turning an already turned part can differ by a few pixels)."""
    from puppet import Puppet
    pp = Puppet(puppet_name)
    names = list(pp.parts)
    wd0 = pp.world(0)
    report = {}
    for v in pr.data["views"]:
        if v not in pp.sets:
            continue
        img, idm = pp.pose(0, v, ids=True)
        for k, part in enumerate(names):
            m = idm == k + 1
            if not m.any():
                continue
            li = np.zeros_like(img)
            li[m] = img[m]
            if part not in pr.layer_names():
                pr.data["layers"].append({"name": part, "tag": part, "z": float(pp.parts[part].get("z", 0)) + k / 1000,
                                          "pivot": [int(round(wd0[part][1][0])), int(round(wd0[part][1][1]))],
                                          "locked": False})
            pr.save_image(v, part, li)
        frames = [{"name": "stand", "ms": 0, "pose": {}}]
        for i in range(1, pp.n_walk + 1):
            wd = pp.world(i)
            pose = {}
            for part in names:
                da = float(wd[part][0] - wd0[part][0])
                dx = int(round(wd[part][1][0] - wd0[part][1][0]))
                dy = int(round(wd[part][1][1] - wd0[part][1][1]))
                if da or dx or dy:
                    pose[part] = {"dx": dx, "dy": dy, "turn": round(da, 2)}
            # exact pixels: every part as the rig draws it in this frame becomes the frame's own drawing (a swap);
            # the rig's turn and offset are kept beside it ("rig") for re-posing by hand
            fimg, fidm = pp.pose(i, v, ids=True)
            for k, part in enumerate(names):
                m = fidm == k + 1
                if part not in pr.layer_names():
                    continue
                li = np.zeros_like(fimg)
                li[m] = fimg[m]
                rig = pose.get(part, {"dx": 0, "dy": 0, "turn": 0.0})
                pose[part] = {"dx": 0, "dy": 0, "turn": 0, "swap": str(i), "rig": rig}
                q = pr.dir / "swaps" / v / f"{part}@{i}.png"
                q.parent.mkdir(parents=True, exist_ok=True)
                Image.fromarray(li).save(q)
            frames.append({"name": f"walk{i}", "ms": 120, "pose": pose})
        pr.data["frames"][v] = frames
        pr.save()
        report[v] = [int(np.any(compose(pr, v, i) != pp.pose(i, v), axis=-1).sum()) for i in range(len(frames))]
    pr.data["source"] = f"puppet:{puppet_name}"
    pr.save()
    return report


# ================================================================ the marking page (part 4)
MARK_PORT = 8096
NOTE_LAYER_SKIP = ()

MARK_HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mark: %(name)s</title>
<style>
body{background:#2a2a2a;color:#eee;font:15px system-ui,sans-serif;margin:10px}
.row{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start}
canvas{background:#c4c2bc;touch-action:none;image-rendering:pixelated;max-width:100%%}
button,select,input{font-size:16px;padding:6px 10px;margin:2px;border-radius:6px;border:1px solid #666;background:#444;color:#eee}
#text{width:min(520px,90vw)}
.note{background:#383838;margin:4px 0;padding:6px;border-radius:6px}
.done{opacity:.5}
small{color:#aaa}
</style></head><body>
<h2>%(name)s <small>circle a spot, type a few words, Save</small></h2>
<div>
 <select id="view"></select>
 <button id="prev">&#9664; step</button><button id="play">play</button><button id="next">step &#9654;</button>
 <span id="flabel"></span>
 <label><input type="checkbox" id="grid" checked> grid</label>
</div>
<div class="row">
 <div><div><small>ours</small></div><canvas id="ours"></canvas></div>
 <div><div><small id="reflabel">%(ref)s</small></div><canvas id="ref"></canvas></div>
</div>
<div><input id="text" placeholder="what is wrong here? (e.g. looks broken)"> <button id="save">Save</button>
 <button id="clear">clear circle</button> <span id="msg"></span></div>
<h3>Notes</h3><div id="notes"></div>
<script>
const D = %(data)s;
let view = D.views[0], frame = 0, timer = null, box = null, drag = null;
const S = 8;
const oc = document.getElementById('ours'), rc = document.getElementById('ref');
const imgs = {};
function load(src){ if(!imgs[src]){ const i = new Image(); i.src = src; i.onload = draw; imgs[src] = i; } return imgs[src]; }
const sel = document.getElementById('view');
D.views.forEach(v => { const o = document.createElement('option'); o.value = v; o.textContent = 'facing ' + v; sel.appendChild(o); });
sel.onchange = () => { view = sel.value; frame = 0; box = null; draw(); };
function n(){ return D.frames[view].length; }
function paint(c, src, mark){
  c.width = D.size * S; c.height = D.size * S;
  const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
  g.fillStyle = '#c4c2bc'; g.fillRect(0, 0, c.width, c.height);
  if (src){ const i = load(src); if (i.complete) g.drawImage(i, 0, 0, c.width, c.height); }
  if (document.getElementById('grid').checked){
    for (let k = 0; k <= D.size; k++){ g.strokeStyle = k %% 8 ? 'rgba(0,0,0,.12)' : 'rgba(0,0,0,.3)';
      g.beginPath(); g.moveTo(k*S+.5, 0); g.lineTo(k*S+.5, c.height); g.stroke();
      g.beginPath(); g.moveTo(0, k*S+.5); g.lineTo(c.width, k*S+.5); g.stroke(); } }
  if (mark && box){ g.strokeStyle = '#ff2bd6'; g.lineWidth = 3;
    g.strokeRect(box[0]*S, box[1]*S, (box[2]-box[0]+1)*S, (box[3]-box[1]+1)*S); }
}
function draw(){
  paint(oc, D.frames[view][frame], true);
  const r = D.ref[view] || []; paint(rc, r.length ? r[Math.min(frame, r.length-1)] : null, false);
  document.getElementById('flabel').textContent = 'frame ' + frame + ' of ' + (n()-1);
}
function px(e){ const r = oc.getBoundingClientRect();
  return [Math.max(0, Math.min(D.size-1, Math.floor((e.clientX - r.left) / r.width * D.size))),
          Math.max(0, Math.min(D.size-1, Math.floor((e.clientY - r.top) / r.height * D.size)))]; }
oc.onpointerdown = e => { drag = px(e); box = [drag[0], drag[1], drag[0], drag[1]]; oc.setPointerCapture(e.pointerId); draw(); };
oc.onpointermove = e => { if (!drag) return; const p = px(e);
  box = [Math.min(drag[0], p[0]), Math.min(drag[1], p[1]), Math.max(drag[0], p[0]), Math.max(drag[1], p[1])]; draw(); };
oc.onpointerup = () => { drag = null; if (box && box[0] == box[2] && box[1] == box[3]){
  box = [Math.max(0, box[0]-2), Math.max(0, box[1]-2), Math.min(D.size-1, box[2]+2), Math.min(D.size-1, box[3]+2)]; draw(); } };
document.getElementById('prev').onclick = () => { frame = (frame - 1 + n()) %% n(); draw(); };
document.getElementById('next').onclick = () => { frame = (frame + 1) %% n(); draw(); };
document.getElementById('play').onclick = () => {
  if (timer){ clearInterval(timer); timer = null; document.getElementById('play').textContent = 'play'; return; }
  document.getElementById('play').textContent = 'stop';
  timer = setInterval(() => { frame = n() > 1 ? (frame %% (n()-1)) + 1 : 0; draw(); }, 160); };
document.getElementById('grid').onchange = draw;
document.getElementById('clear').onclick = () => { box = null; draw(); };
document.getElementById('save').onclick = async () => {
  const text = document.getElementById('text').value.trim();
  if (!box || !text){ document.getElementById('msg').textContent = 'circle a spot and type a few words first'; return; }
  const r = await fetch('note', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({view: view, frame: frame, box: box, text: text})});
  const j = await r.json();
  document.getElementById('msg').textContent = r.ok ? 'saved: ' + j.line : 'not saved: ' + (j.error || r.status);
  if (r.ok){ document.getElementById('text').value = ''; box = null; listNotes(); draw(); }
};
async function listNotes(){
  const r = await fetch('notes'); const j = await r.json();
  document.getElementById('notes').innerHTML = j.map(x => '<div class="note ' + (x.status == 'done' ? 'done' : '') + '">'
    + x.line.replace(/</g, '&lt;') + (x.status == 'done' ? ' <small>(done: ' + (x.fix || '').replace(/</g, '&lt;') + ')</small>' : '')
    + '</div>').join('') || '<small>none yet</small>';
}
draw(); listNotes();
</script></body></html>"""


def _notes_path(pr):
    return pr.dir / "notes.json"


def load_notes(pr):
    p = _notes_path(pr)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def note_line(n):
    b = n["box"]
    return (f"#{n['id']} facing {n['view']} frame {n['frame']}, {n['layer']}, x {b[0]}-{b[2]} y {b[1]}-{b[3]}: "
            f"'{n['text']}'")


def add_note(pr, view, frame, box, text):
    """Save a note with its frame and exact pixel box; the layer is the one that covers most of the box there."""
    if view not in pr.data["views"] and view not in "SN":
        raise ValueError(f"no view {view}")
    x0, y0, x1, y1 = (max(0, min(pr.size - 1, int(v))) for v in box)
    text = str(text).strip()[:500]
    if not text:
        raise ValueError("empty note")
    src, fx = view, lambda m: m
    if view not in pr.data["views"]:                        # S and N are turned from E and W
        src = "E" if view == "S" else "W"
        x0, y0, x1, y1 = y0, x0, y1, x1
    frame = max(0, min(int(frame), len(pr.frames(src)) - 1))
    counts = {}
    for name in pr.layer_names():
        posed = compose(pr, src, frame, only=[name])[..., 3] > 0
        c = int(posed[y0:y1 + 1, x0:x1 + 1].sum())
        if c:
            counts[name] = c
    layer = max(counts, key=counts.get) if counts else "background"
    notes = load_notes(pr)
    b = list(box) if view in pr.data["views"] else [int(v) for v in box]
    n = {"id": (max([x["id"] for x in notes]) + 1) if notes else 1, "view": view, "frame": frame,
         "box": [int(v) for v in b], "layer": layer, "text": text, "status": "open"}
    import datetime
    n["when"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    notes.append(n)
    _notes_path(pr).write_text(json.dumps(notes, indent=1) + "\n", encoding="utf-8")
    return n


def build_mark(pr, ref=None):
    """The page and its pictures under .local/studio/<name>/mark/ (a Tibia look shown beside ours stays local)."""
    out = cs.guard_out(pr.work / "mark")
    (out / "f").mkdir(parents=True, exist_ok=True)
    views = list(pr.data["views"]) + ([v for v in "SN" if pr.data.get("diagonal")])
    frames, refs = {}, {}
    look = cs.load_look(ref) if ref else None
    for v in views:
        src = v if v in pr.data["views"] else ("E" if v == "S" else "W")
        frames[v] = []
        for i in range(len(pr.frames(src))):
            fn = f"f/{v}_{i}.png"
            Image.fromarray(full_view(pr, v, i)).save(out / fn)
            frames[v].append(fn)
        if look is not None:
            refs[v] = []
            for i, im in enumerate(look.frames[v]):
                fn = f"f/ref_{v}_{i}.png"
                Image.fromarray(im).save(out / fn)
                refs[v].append(fn)
    data = {"name": pr.name, "size": pr.size, "views": views, "frames": frames, "ref": refs}
    (out / "index.html").write_text(MARK_HTML % {"name": pr.name, "ref": look.label if look else "",
                                                  "data": json.dumps(data)}, encoding="utf-8")
    return out


def mark_handler(projects_root, work_root, key=None):
    import http.server
    prefix = f"/k/{key}" if key else ""

    class H(http.server.BaseHTTPRequestHandler):
        def _split(self):
            path = self.path.split("?")[0]
            if prefix:
                if not path.startswith(prefix + "/"):
                    return None, None
                path = path[len(prefix):]
            parts = [p for p in path.split("/") if p]
            if not parts:
                return "", []
            return parts[0], parts[1:]

        def _send(self, code, body, ctype="application/json"):
            b = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            name, rest = self._split()
            if name is None:
                return self._send(404, "{}")
            if name == "":
                items = sorted(p.name for p in projects_root.iterdir() if (p / "project.json").exists()) \
                    if projects_root.exists() else []
                links = "".join(f'<li><a href="{n}/">{n}</a></li>' for n in items
                                if (work_root / n / "mark" / "index.html").exists())
                return self._send(200, f"<!doctype html><meta name=viewport content='width=device-width'>"
                                       f"<body style='font:16px system-ui;background:#2a2a2a;color:#eee'>"
                                       f"<h2>Sprites to mark</h2><ul>{links or '<li>none built</li>'}</ul>", "text/html")
            if not (projects_root / name / "project.json").exists():
                return self._send(404, "{}")
            if rest == ["notes"]:
                pr = Project(name, projects_root)
                return self._send(200, json.dumps([dict(n, line=note_line(n)) for n in load_notes(pr)]))
            fn = "/".join(rest) or "index.html"
            p = (work_root / name / "mark" / fn).resolve()
            base = (work_root / name / "mark").resolve()
            if not str(p).startswith(str(base)) or not p.is_file():
                return self._send(404, "{}")
            ctype = "text/html" if p.suffix == ".html" else "image/png"
            return self._send(200, p.read_bytes(), ctype)

        def do_POST(self):
            name, rest = self._split()
            if name is None or rest != ["note"] or not (projects_root / name / "project.json").exists():
                return self._send(404, "{}")
            try:
                ln = min(int(self.headers.get("Content-Length", 0)), 20000)
                d = json.loads(self.rfile.read(ln).decode("utf-8"))
                pr = Project(name, projects_root)
                n = add_note(pr, d["view"], d["frame"], d["box"], d["text"])
                return self._send(200, json.dumps({"line": note_line(n)}))
            except (ValueError, KeyError, TypeError, SystemExit) as e:
                return self._send(400, json.dumps({"error": str(e)}))

        def log_message(self, fmt, *args):
            pass
    return H


def cmd_mark(a):
    import http.server
    import threading
    pr = _pr(a)
    out = build_mark(pr, a.ref)
    print(f"built {out / 'index.html'}")
    if not a.serve:
        print(f"serve it with: studio.py mark {pr.name} --serve  (then http://127.0.0.1:{a.port}/{pr.name}/)")
        return
    servers = [http.server.ThreadingHTTPServer(("127.0.0.1", a.port), mark_handler(STUDIO, WORK))]
    print(f"The marking page: http://127.0.0.1:{a.port}/{pr.name}/  (this PC only)")
    if a.tailscale:
        sys.path.insert(0, str(ROOT / "tools"))
        import secrets
        from approvals import tailscale_ip
        ip = tailscale_ip()
        if not ip:
            print("Tailscale is not running here, so the page is on this PC only.")
        else:
            kp = WORK / "mark_key.txt"
            if kp.exists():
                key = kp.read_text(encoding="utf-8").strip()
            else:
                key = secrets.token_urlsafe(18)
                kp.parent.mkdir(parents=True, exist_ok=True)
                kp.write_text(key + "\n", encoding="utf-8")
            servers.append(http.server.ThreadingHTTPServer((ip, a.port), mark_handler(STUDIO, WORK, key)))
            print(f"On your phone (Tailscale on): http://{ip}:{a.port}/k/{key}/{pr.name}/")
    print("Leave this window open. Ctrl+C stops it.")
    for s in servers[1:]:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        servers[0].serve_forever()
    except KeyboardInterrupt:
        pass


def cmd_notes(a):
    pr = _pr(a)
    notes = load_notes(pr)
    if a.done is not None:
        for n in notes:
            if n["id"] == a.done:
                n["status"], n["fix"] = "done", a.fix or ""
        _notes_path(pr).write_text(json.dumps(notes, indent=1) + "\n", encoding="utf-8")
        print(f"note #{a.done} marked done")
        return
    open_ = [n for n in notes if n["status"] == "open" or a.all]
    if not open_:
        print(f"{pr.name}: no open notes")
    for n in open_:
        print(note_line(n) + ("" if n["status"] == "open" else f"  (done: {n.get('fix', '')})"))


# ================================================================ self-test (made-up sprites only)
def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))
    global STUDIO, WORK
    keep = STUDIO, WORK
    with tempfile.TemporaryDirectory() as tmp:
        STUDIO, WORK = Path(tmp) / "studio", Path(tmp) / "work"
        try:
            pr = new_project("toy", 32, ("E", "W"))
            run = lambda *args: main(list(args))          # noqa: E731
            run("layer", "toy", "add", "body")
            run("layer", "toy", "add", "head")
            run("ramp", "toy", "coat", "--from", "#7a5230", "--steps", "5")
            pr = Project("toy")
            cols = pr.data["palette"]["coat"]
            lum = [cs.luminance(np.array([hexrgb(c)], float))[0] for c in cols]
            check(len(cols) == 5 and all(b > a for a, b in zip(lum, lum[1:])), "a ramp runs dark to light in clean steps", cols)
            run("rect", "toy", "--layer", "body", "--box", "6,12,24,22", "--filled", "coat:2")
            run("ellipse", "toy", "--layer", "head", "--box", "20,4,29,13", "--filled", "#c08050")
            pr = Project("toy")
            img = compose(pr, "E", 0)
            check((img[..., 3] > 0).sum() > 200, "shapes are drawn on their layers and composed")
            run("outline", "toy", "--all", "#201410")
            run("shade", "toy", "--layer", "body", "--ramp", "coat")
            pr = Project("toy")
            body = pr.image("E", "body")
            tones = len(np.unique(body[body[..., 3] > 0][:, :3], axis=0))
            check(tones >= 3, "shading lays the ramp over the body in steps, keeping the outline", tones)
            before = compose(pr, "E", 0).copy()
            run("lock", "toy", "--layer", "head")
            run("rect", "toy", "--layer", "head", "--box", "18,2,31,15", "--filled", "#ff0000")
            pr = Project("toy")
            check(np.array_equal(compose(pr, "E", 0)[..., :3][pr.lock_mask("E", "head")],
                                 before[..., :3][pr.lock_mask("E", "head")]), "locked pixels refuse paint")
            out = []
            import io
            import contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run("lock", "toy", "--verify")
            check("unchanged" in buf.getvalue() and "CHANGED" not in buf.getvalue(), "the lock proof is printed and holds")
            run("px", "toy", "--layer", "body", "10,15", "#00ff00")
            pr = Project("toy")
            check(tuple(pr.image("E", "body")[15, 10, :3]) == (0, 255, 0), "a pixel is set")
            run("undo", "toy")
            pr = Project("toy")
            check(tuple(pr.image("E", "body")[15, 10, :3]) != (0, 255, 0), "undo puts it back")
            run("nudge", "toy", "--layer", "body", "--by", "1,0")
            pr = Project("toy")
            check((pr.image("E", "body")[..., 3] > 0)[:, 25].any(), "a layer is nudged")
            check(np.array_equal(full_view(pr, "S", 0), compose(pr, "E", 0).transpose(1, 0, 2)),
                  "south is east turned about the diagonal")
            check((WORK / "toy" / "preview.png").exists(), "every command writes a preview")
            run("frame", "toy", "add", "--copy", "0", "--ms", "150")
            run("layer", "toy", "pivot", "head", "24,12")
            run("frame", "toy", "pose", "--frame", "1", "--layer", "head", "--dy", "2", "--turn", "10")
            pr = Project("toy")
            moved = compose(pr, "E", 1)
            check(not np.array_equal(moved, compose(pr, "E", 0)), "a frame poses a layer (offset and turn)")
            run("frame", "toy", "swap", "--frame", "1", "--layer", "head")
            pr = Project("toy")
            check(np.array_equal(compose(pr, "E", 1), moved), "a swap bakes the posed part into its own drawing, unchanged")
            run("px", "toy", "--layer", "head", "--frame", "1", "24,14", "#0000ff")
            pr = Project("toy")
            check(tuple(pr.image("E", "head", 1)[14, 24, :3]) == (0, 0, 255) and
                  tuple(pr.image("E", "head")[14, 24, :3]) != (0, 0, 255), "drawing on a swap leaves the shared drawing alone")
            global ROOT
            keep_root = ROOT
            ROOT = Path(tmp)
            try:
                out = export(pr, "toy_out")
                ok = all((out / "frames" / f"{d}_0.png").exists() for d in "NESW") and                     all((out / "frames" / f"{d}_1.png").exists() for d in "ES")
                check(ok and json.loads((out / "meta.json").read_text())["diagonal_views"], "export writes every direction")
                try:
                    (Path(tmp) / "art" / "output" / "other").mkdir(parents=True)
                    (Path(tmp) / "art" / "output" / "other" / "meta.json").write_text("{}")
                    export(pr, "other")
                    check(False, "export refuses a folder another tool wrote")
                except SystemExit:
                    check(True, "export refuses a folder another tool wrote")
            finally:
                ROOT = keep_root
            import http.server
            import threading
            import urllib.request
            pr = Project("toy")
            build_mark(pr, None)
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), mark_handler(STUDIO, WORK))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            port = srv.server_address[1]
            page = urllib.request.urlopen(f"http://127.0.0.1:{port}/toy/").read().decode("utf-8")
            check("circle a spot" in page, "the marking page is served")
            req = urllib.request.Request(f"http://127.0.0.1:{port}/toy/note", method="POST",
                                         data=json.dumps({"view": "E", "frame": 1, "box": [22, 8, 26, 12],
                                                          "text": "looks broken"}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req).read()
            srv.shutdown()
            srv.server_close()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run("notes", "toy")
            check("facing E frame 1, head, x 22-26 y 8-12: 'looks broken'" in buf.getvalue(),
                  "a note saved on the page is printed with its frame, layer and pixel box", buf.getvalue().strip())
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run("px", "toy", "--layer", "body", "10,16", "#00ff00")
            check("open notes from the marking page" in buf.getvalue(), "the next command shows the open note")
            global CAMERAS
            keep_cam = CAMERAS
            CAMERAS = Path(tmp) / "cameras"
            CAMERAS.mkdir()
            try:
                pr = Project("toy")
                fig = compose(pr, "E", 0)[..., 3] > 0
                for d, m in (("E", fig), ("S", fig.T)):
                    Image.fromarray((cs.dilate(m, 1) * 255).astype(np.uint8)).save(CAMERAS / f"toycam_mask_{d}.png")
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    run("mask", "toy", "--camera", "toycam")
                check("facing E: 0 px drawn more than 1 px outside" in buf.getvalue(), "a sprite inside its silhouette passes",
                      buf.getvalue().splitlines()[1:2])
                run("rect", "toy", "--layer", "body", "--box", "0,0,5,5", "--filled", "#00ff00")
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    run("mask", "toy")
                check("x 0-5 y " in buf.getvalue() and "OVER" in buf.getvalue(), "pixels outside the silhouette are listed by box",
                      [l for l in buf.getvalue().splitlines() if "x 0-5" in l][:1])
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        run("export", "toy", "--to", "toy_masked")
                    check(False, "export refuses a sprite over the silhouette budget")
                except SystemExit as e:
                    check("refused" in str(e), "export refuses a sprite over the silhouette budget")
                keep_root2 = ROOT
                ROOT = Path(tmp)
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        run("export", "toy", "--to", "toy_masked", "--override", "test: a deliberate stray")
                finally:
                    ROOT = keep_root2
                check(Project("toy").data.get("mask_overrides", [{}])[-1].get("note") == "test: a deliberate stray",
                      "an override exports and is noted in the project")
            finally:
                CAMERAS = keep_cam
        finally:
            STUDIO, WORK = keep
    bad = results.count(False)
    print(f"studio selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("name")
    n.add_argument("--size", type=int, default=64)
    n.add_argument("--views", default="E,W")
    n.add_argument("--no-diagonal", action="store_true")
    n.add_argument("--from", dest="from_")
    n.add_argument("--parts", nargs="*", help="layer=part,part ... (default: the pipeline's quadruped parts)")
    n.add_argument("--from-puppet")
    n.set_defaults(fn=cmd_new)
    i = sub.add_parser("info")
    i.add_argument("name")
    i.set_defaults(fn=cmd_info)
    l = sub.add_parser("layer")
    l.add_argument("name")
    l.add_argument("action", choices=["add", "tag", "pivot", "z", "rename", "delete", "lock", "unlock"])
    l.add_argument("layer")
    l.add_argument("value", nargs="?")
    l.set_defaults(fn=cmd_layer)
    r = sub.add_parser("ramp")
    r.add_argument("name")
    r.add_argument("ramp")
    r.add_argument("--from", dest="from_")
    r.add_argument("--steps", type=int, default=6)
    r.add_argument("--colours", help="set the ramp by hand: #a,#b,#c (dark to light)")
    r.set_defaults(fn=cmd_ramp)

    def common(q, layer_required=True):
        q.add_argument("name")
        q.add_argument("--layer", required=layer_required)
        q.add_argument("--view")
        q.add_argument("--frame", type=int, default=0)
    for kind in ("px", "line", "rect", "ellipse", "fill"):
        q = sub.add_parser(kind)
        common(q)
        if kind in ("px", "line", "fill"):
            q.add_argument("points", nargs="+", help="x,y ... then the colour last")
        else:
            q.add_argument("--box", required=True)
            q.add_argument("--filled", action="store_true")
            q.add_argument("colour")
        q.add_argument("--width", type=int, default=1)
        q.set_defaults(fn=lambda a: (setattr(a, "colour", a.points.pop()) if hasattr(a, "points") and kind_needs(a) else None,
                                     cmd_draw(a)))
    o = sub.add_parser("outline")
    common(o, False)
    o.add_argument("--all", action="store_true")
    o.add_argument("--side", default="inside", choices=["inside", "outside"])
    o.add_argument("colour")
    o.set_defaults(fn=cmd_outline)
    s = sub.add_parser("shade")
    common(s)
    s.add_argument("--ramp", required=True)
    s.add_argument("--light", default="ul", choices=["ul", "u", "l", "ur"])
    s.add_argument("--no-keep-outline", action="store_true")
    s.set_defaults(fn=cmd_shade)
    for kind in ("move", "nudge", "flip", "turn"):
        q = sub.add_parser(kind)
        common(q)
        q.add_argument("--box")
        q.add_argument("--by", default="0,0")
        q.add_argument("--axis", default="h", choices=["h", "v"])
        q.add_argument("--angle", default="0")
        q.add_argument("--pivot")
        q.set_defaults(fn=cmd_transform)
    k = sub.add_parser("lock")
    common(k, False)
    k.add_argument("--box")
    k.add_argument("--verify", action="store_true")
    k.add_argument("--release", action="store_true")
    k.set_defaults(fn=cmd_lock)
    u = sub.add_parser("undo")
    u.add_argument("name")
    u.set_defaults(fn=cmd_undo)
    for kind in ("view", "onion", "beside", "sheet", "gif"):
        q = sub.add_parser(kind)
        common(q, False)
        q.add_argument("--scale", type=int, default=8 if kind in ("view", "onion", "beside") else 3)
        q.add_argument("--no-grid", action="store_true")
        q.add_argument("--ground", action="store_true")
        q.add_argument("--hide")
        q.add_argument("--ref", default="tibia:435")
        q.set_defaults(fn=cmd_view)
    f = sub.add_parser("frame")
    f.add_argument("name")
    f.add_argument("action", choices=["add", "copy", "time", "pose", "swap", "unswap", "delete"])
    f.add_argument("--view")
    f.add_argument("--frame", type=int, default=0)
    f.add_argument("--copy", type=int)
    f.add_argument("--label")
    f.add_argument("--ms", type=int)
    f.add_argument("--layer")
    f.add_argument("--dx")
    f.add_argument("--dy")
    f.add_argument("--turn")
    f.add_argument("--hide", action="store_true")
    f.add_argument("--show", action="store_true")
    f.set_defaults(fn=cmd_frame)
    sd = sub.add_parser("seed")
    sd.add_argument("name")
    sd.add_argument("--ref", required=True)
    sd.add_argument("--view")
    sd.add_argument("--frames", type=int)
    sd.add_argument("--ms", type=int)
    sd.set_defaults(fn=cmd_seed)
    ex = sub.add_parser("export")
    ex.add_argument("name")
    ex.add_argument("--to")
    ex.add_argument("--force", action="store_true")
    ex.add_argument("--override", help="export although the standing frame leaves the camera's silhouette; why")
    ex.set_defaults(fn=cmd_export)
    ck = sub.add_parser("check")
    ck.add_argument("name")
    ck.add_argument("--ref", default="tibia:435")
    ck.add_argument("--to")
    ck.add_argument("--force", action="store_true")
    ck.add_argument("--checks", default="compare,motion,angle")
    ck.add_argument("--camera")
    ck.add_argument("--body")
    ck.set_defaults(fn=cmd_check)
    mk = sub.add_parser("mark")
    mk.add_argument("name")
    mk.add_argument("--ref", default="tibia:435")
    mk.add_argument("--serve", action="store_true")
    mk.add_argument("--port", type=int, default=MARK_PORT)
    mk.add_argument("--tailscale", action="store_true")
    mk.set_defaults(fn=cmd_mark)
    nt = sub.add_parser("notes")
    nt.add_argument("name")
    nt.add_argument("--all", action="store_true")
    nt.add_argument("--done", type=int)
    nt.add_argument("--fix")
    nt.set_defaults(fn=cmd_notes)
    mz = sub.add_parser("mask")
    mz.add_argument("name")
    mz.add_argument("--camera", help="set the camera whose silhouette the sprite must keep to (cameras/<name>_mask_<D>.png)")
    mz.add_argument("--budget", type=float, help="share of the figure allowed outside by more than 1 px (default 0.02)")
    mz.add_argument("--frame", type=int, default=0)
    mz.set_defaults(fn=cmd_mask)
    t = sub.add_parser("selftest")
    t.set_defaults(fn=lambda a: sys.exit(selftest()))
    a = p.parse_args(argv)
    a.fn(a)


def kind_needs(a):
    return a.cmd in ("px", "line", "fill")


if __name__ == "__main__":
    main()
