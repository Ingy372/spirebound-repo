#!/usr/bin/env python3
"""The pixel workbench: read, draw, compare and check sprites one pixel at a time (roadmap WB1).

Design: docs/superpowers/specs/2026-12-06-pixel-workbench-design.md. How to use it: art/workbench/README.md.

  python art/workbench/bench.py grid    <name> <frame> [--region x y w h | --full]
  python art/workbench/bench.py show    <name> <frame> [--region x y w h | --full]
  python art/workbench/bench.py edit    <name> --frames S_1,S_2|S|all [--anchor part] [--from S_1]
                                        (--ops ops.json | --op '{"op":"set",...}' | --grid edited.txt) --note "why"
  python art/workbench/bench.py undo    <name>
  python art/workbench/bench.py history <name>
  python art/workbench/bench.py apply   <name>             (art/pipeline/render.sh runs this after every render)
  python art/workbench/bench.py compare <name> [--ref ref_knight.png]
  python art/workbench/bench.py motion  <name> <dir>
  python art/workbench/bench.py sheet   <name>
  python art/workbench/bench.py lint    <name> [--strict]
  python art/workbench/bench.py smooth  <name> --parts body,neck --strength 0.5 [--frames all] [--gradient 1.5]
                                        [--light -1 -1] [--dither none|edges] [--apply --note "why"]
  python art/workbench/bench.py palette add <name> <rrggbb> --reason "why" [--part skin]
  python art/workbench/bench.py book add <entry> --sprite <name> --edits 3,4 --rule "..." --jay "his words" [--piece]
  python art/workbench/bench.py book list
  python art/workbench/bench.py book use <entry> <name> --note "why" [--frames S]
  python art/workbench/bench.py selftest

Hard rules built in:
  * No pixel of Tibia's art can enter ours: only `compare` reads .local/artref (through load_reference), every
    colour an edit writes comes from the sprite's own ramps (or an extra colour added with `palette add` and a
    reason), and `copy` / `mirror` read only frames of the same sprite.
  * Nothing is applied blind: every edit remembers the pixels it was drawn over; when a render changed them, the
    edit is reported as stale (with a picture) and left out.
  * Frozen sprites (art/APPROVED.txt) are refused unless FORCE=1, as art/pipeline/render.sh does.
Standard library, Pillow and numpy only.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import math
import os
import re
import shutil
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

# ------------------------------------------------------------------ places (selftest points these at a temp copy)
ROOT = Path(__file__).resolve().parents[2]


def set_root(root):
    """Point every path at `root` (the real repo, or a made-up one for the self-test)."""
    global ROOT, ART, OUT, TOUCH, BOOK_DIR, BOOK_MD, ARTREF, BENCH_OUT, APPROVED, PALETTE_FILE
    ROOT = Path(root)
    ART = ROOT / "art"
    OUT = ART / "output"
    TOUCH = ART / "touchups"
    BOOK_DIR = ART / "stylebook"
    BOOK_MD = ART / "STYLE_BOOK.md"
    ARTREF = ROOT / ".local" / "artref"            # Tibia's art: read ONLY by load_reference (compare)
    BENCH_OUT = ROOT / ".local" / "bench"          # pictures for the session to look at (never committed)
    APPROVED = ART / "APPROVED.txt"
    PALETTE_FILE = ART / "pipeline" / "palette.json"


set_root(ROOT)

DIRS = "NESW"
SHEET_ROWS = "SENW"                     # the sheet order Jay asked for (same as pixelize.py)
BG = (196, 194, 188)                    # plain light grey (same as pixelize.py)
GIF_MS = 110
TONE_CH = "0123456789abcdefghijklmnopqrstuvwxyz"
STALE_SHARE = 0.20                      # an edit is stale when more than this share of the pixels under it changed
EMPTY, OUTLINE, UNKNOWN = "..", "##", "??"
LIMB = re.compile(r"(arm|leg|hand|foot|feet|boot|paw|shin|thigh|claw|sleeve|cuff|forearm)")
BODY = re.compile(r"(torso|body|robe|chest|cloak|coat|tunic|belly|hip|pelvis|skirt|hem|cape|shirt|vest|trunk)")
SMALL = re.compile(r"(eye|glint|pupil|nose|names|mouth|brow)")
SIDE = re.compile(r"(_l|_r|_left|_right|_near|_far|_a|_b|_front|_back)$")
FAULT_KINDS = ("stray", "gap", "off-ramp", "tones", "crossing", "mirror", "outline")
COORD_FIELDS = ("x", "y", "x0", "y0", "x1", "y1", "to_x", "to_y")


class Refused(Exception):
    """A request the workbench will not carry out (said plainly, exit code 1)."""


def lum(rgb):
    rgb = np.asarray(rgb, float)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def hexrgb(c):
    return "%02x%02x%02x" % tuple(int(v) for v in c[:3])


def parse_hex(s):
    s = s.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        raise Refused(f"'{s}' is not a colour like c89070")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def sha(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()


def srgb_to_lin(a):
    a = a.astype(np.float64) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def frozen(name):
    if not APPROVED.exists():
        return False
    return name in {ln.strip() for ln in APPROVED.read_text(encoding="utf-8").splitlines() if ln.strip()
                    and not ln.startswith("#")}


def guard_frozen(name):
    if frozen(name) and os.environ.get("FORCE") != "1":
        raise Refused(f"'{name}' is approved by Jay and frozen (art/APPROVED.txt). Use FORCE=1 only if Jay asked "
                      f"for a change.")


def load_png(path):
    """Read one of OUR images. Refuses anything under .local/artref (Tibia's art never enters an edit)."""
    p = Path(path).resolve()
    if ARTREF.resolve() in p.parents or p == ARTREF.resolve():
        raise Refused(f"{path}: reference art can only be looked at with `compare`, never drawn from")
    return np.array(Image.open(p).convert("RGBA"))


def save_png(arr, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.asarray(arr, np.uint8), "RGBA").save(path)


def key_parts(key):
    m = re.fullmatch(r"([NESW])_(\d+)", key)
    if not m:
        raise Refused(f"'{key}' is not a frame like S_3")
    return m.group(1), int(m.group(2))


# ------------------------------------------------------------------ one sprite
class Sprite:
    def __init__(self, name):
        if not re.fullmatch(r"[A-Za-z0-9_]+", name):
            raise Refused(f"'{name}' is not a sprite name")
        self.name = name
        self.dir = OUT / name
        self.fdir = self.dir / "frames"
        if not self.fdir.is_dir():
            raise Refused(f"no frames for '{name}' (art/output/{name}/frames): render it first")
        self.base_dir = self.dir / "bench_base"
        self.state_file = self.dir / "bench_state.json"
        self.touch_file = TOUCH / f"{name}.json"
        mp = self.dir / "meta.json"
        self.meta = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {}
        self.rules = self.meta.get("rules", {})
        self.keys = sorted((p.stem for p in self.fdir.glob("*.png") if re.fullmatch(r"[NESW]_\d+", p.stem)),
                           key=lambda k: (DIRS.index(k[0]), int(k[2:])))
        self.n_frames = 1 + max(int(k[2:]) for k in self.keys)
        self.touch = self._load_touch()
        self._build_codes()
        self._base = None
        self._base_parts = {}

    # ---------------------------------------------------------- the colour codes
    def _load_touch(self):
        if self.touch_file.exists():
            return json.loads(self.touch_file.read_text(encoding="utf-8"))
        return {"sprite": self.name, "next_id": 1, "extra": [], "edits": []}

    def save_touch(self):
        TOUCH.mkdir(parents=True, exist_ok=True)
        self.touch_file.write_text(json.dumps(self.touch, indent=1) + "\n", encoding="utf-8")

    def _build_codes(self):
        pal = json.loads(PALETTE_FILE.read_text(encoding="utf-8")) if PALETTE_FILE.exists() else {}
        self.outline = tuple((pal.get("shared") or {}).get("outline", (30, 20, 17)))
        ramps = (pal.get("ramps") or {}).get(self.meta.get("palette", ""), None)
        self.code_canon = {EMPTY: "empty", OUTLINE: "outline"}    # code -> canonical name ("skin:5")
        self.canon_rgb = {"outline": self.outline}               # canonical -> rgb
        self.code_part = {EMPTY: "", OUTLINE: "#", UNKNOWN: "?"}
        self.legend_name = {EMPTY: "empty", OUTLINE: "outline", UNKNOWN: "colour not in this sprite's ramps"}
        self.rgb_codes = {}                                       # rgb -> [codes], best first
        self.ramps = {}
        if ramps:
            self.palette_mode = False
            order = [p for p in self.meta.get("parts", []) if p in ramps and p != "none"]
            order += sorted(p for p in ramps if p not in order)
            used = set()
            self.part_letter = {}
            for part in order:
                cands = [part[0].lower(), part[0].upper()] + [c.lower() for c in part[1:] if c.isalpha()] + \
                        [c.upper() for c in part[1:] if c.isalpha()] + list("abcdefghijklmnopqrstuvwxyz") + \
                        list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
                letter = next((c for c in cands if c not in used), None)
                if letter is None:
                    raise Refused(f"{self.name}: more than 52 parts")
                used.add(letter)
                self.part_letter[part] = letter
                self.ramps[part] = [tuple(c) for c in ramps[part]]
                for t, rgb in enumerate(self.ramps[part]):
                    code = letter + TONE_CH[t]
                    canon = f"{part}:{t}"
                    self.code_canon[code], self.canon_rgb[canon] = canon, rgb
                    self.code_part[code] = part
                    self.legend_name[code] = f"{part} tone {t}"
                    self.rgb_codes.setdefault(rgb, []).append(code)
        else:                                                     # no part ramps (icons, effects): palette numbers
            self.palette_mode = True
            self.part_letter = {}
            cols = set()
            for k in self.keys:
                a = load_png(self.fdir / f"{k}.png")
                for c in a[a[..., 3] > 0][:, :3]:
                    cols.add(tuple(int(v) for v in c))
            if (self.base_dir).is_dir():
                for p in self.base_dir.glob("*.png"):
                    a = load_png(p)
                    for c in a[a[..., 3] > 0][:, :3]:
                        cols.add(tuple(int(v) for v in c))
            cols.discard(self.outline)
            for i, rgb in enumerate(sorted(cols, key=lambda c: (lum(c), c))):
                code = TONE_CH[i // 36] + TONE_CH[i % 36]
                canon = "#" + hexrgb(rgb)
                self.code_canon[code], self.canon_rgb[canon] = canon, rgb
                self.code_part[code] = "palette"
                self.legend_name[code] = f"palette colour {i}"
                self.rgb_codes.setdefault(rgb, []).append(code)
        for i, ex in enumerate(self.touch.get("extra", [])):     # colours added with `palette add`
            code = "+" + TONE_CH[i]
            rgb = tuple(ex["rgb"])
            canon = f"extra:{i}"
            self.code_canon[code], self.canon_rgb[canon] = canon, rgb
            self.code_part[code] = ex.get("part") or "extra"
            self.legend_name[code] = f"extra colour {i} ({ex.get('reason', '')})"
            self.rgb_codes.setdefault(rgb, []).append(code)
        self.rgb_codes.setdefault(self.outline, []).insert(0, OUTLINE)
        self.canon_code = {v: k for k, v in self.code_canon.items()}

    def colour(self, value):
        """A colour as written in an op ('s5', 'skin:5', 'outline', '..', '+0', {'part':..,'tone':..}) -> canonical
        name. Only the sprite's own colours exist; anything else is refused."""
        if isinstance(value, dict):
            value = f"{value['part']}:{value['tone']}"
        v = str(value).strip()
        if v in self.code_canon:
            return self.code_canon[v]
        if v in ("empty", "transparent"):
            return "empty"
        if v in self.canon_rgb:
            return v
        if self.palette_mode and re.fullmatch(r"#?[0-9a-fA-F]{6}", v):
            c = "#" + v.lstrip("#").lower()
            if c in self.canon_rgb:
                return c
        raise Refused(f"colour '{value}' is not one of {self.name}'s own colours (see the grid's legend; a new "
                      f"colour needs `palette add` with a reason)")

    def rgba(self, canon):
        if canon == "empty":
            return np.array([0, 0, 0, 0], np.uint8)
        return np.array([*self.canon_rgb[canon], 255], np.uint8)

    # ---------------------------------------------------------- frames, base and codes
    def base(self):
        """The frames as the pipeline rendered them (before any touch-up)."""
        if self._base is None:
            src = self.base_dir if self.base_dir.is_dir() and all((self.base_dir / f"{k}.png").exists()
                                                                  for k in self.keys) else self.fdir
            self._base = {k: load_png(src / f"{k}.png") for k in self.keys}
        return self._base

    def current(self):
        return {k: load_png(self.fdir / f"{k}.png") for k in self.keys}

    def sync_base(self):
        """frames/ holds either our last output (base kept in bench_base/) or a fresh render (it becomes the base)."""
        state = json.loads(self.state_file.read_text(encoding="utf-8")) if self.state_file.exists() else {}
        ours = state.get("written", {})
        fresh = not self.base_dir.is_dir() or any(ours.get(k) != sha(self.fdir / f"{k}.png") for k in self.keys)
        if fresh:
            if self.base_dir.is_dir():
                shutil.rmtree(self.base_dir)
            self.base_dir.mkdir(parents=True)
            for k in self.keys:
                shutil.copyfile(self.fdir / f"{k}.png", self.base_dir / f"{k}.png")
        self._base = None
        self._base_parts = {}
        return fresh

    def pass_hint(self, key):
        """Which part each pixel is, from the render's id pass (if it is on this PC), lined up with the frame."""
        p = self.dir / "passes" / f"{key}_id.png"
        parts = self.meta.get("parts")
        if not p.exists() or not parts:
            return None
        idp = np.array(Image.open(p).convert("RGBA"))
        ids = np.rint(srgb_to_lin(idp[..., 0]) * 255 / 8).astype(int)
        ids[idp[..., 3] <= 127] = 0
        s = int(self.meta.get("supersample", 4))
        h, w = ids.shape[0] // s, ids.shape[1] // s
        b = ids[:h * s, :w * s].reshape(h, s, w, s).swapaxes(1, 2).reshape(h, w, s * s)
        n = len(parts)
        cnt = np.stack([(b == k).sum(-1) for k in range(n)], -1)
        cnt[..., 0] = 0
        small = cnt.argmax(-1)
        small[cnt.max(-1) == 0] = 0
        frame = self.base()[key][..., 3] > 0
        if not frame.any() or not (small > 0).any():
            return None
        fy, fx = np.nonzero(frame)
        hy, hx = np.nonzero(small > 0)
        best, bo = -1, (0, 0)
        for oy in range(fy.min() - hy.min() - 2, fy.min() - hy.min() + 3):
            for ox in range(fx.min() - hx.min() - 2, fx.min() - hx.min() + 3):
                yy, xx = hy + oy, hx + ox
                ok = (yy >= 0) & (yy < 64) & (xx >= 0) & (xx < 64)
                sc = int(frame[yy[ok], xx[ok]].sum())
                if sc > best:
                    best, bo = sc, (oy, ox)
        out = np.full(frame.shape, "", object)
        yy, xx = hy + bo[0], hx + bo[1]
        ok = (yy >= 0) & (yy < frame.shape[0]) & (xx >= 0) & (xx < frame.shape[1])
        for y0, x0, y1, x1 in zip(hy[ok], hx[ok], yy[ok], xx[ok]):
            out[y1, x1] = parts[small[y0, x0]]
        return out

    def decode(self, img, hint=None):
        """Image -> array of two-character codes. A colour shared by two parts goes to the part the hint names."""
        h, w = img.shape[:2]
        codes = np.full((h, w), EMPTY, object)
        for y, x in zip(*np.nonzero(img[..., 3] > 0)):
            rgb = tuple(int(v) for v in img[y, x, :3])
            cands = self.rgb_codes.get(rgb)
            if not cands:
                codes[y, x] = UNKNOWN
                continue
            code = cands[0]
            if hint is not None and len(cands) > 1 and hint[y, x]:
                code = next((c for c in cands if self.code_part.get(c) == hint[y, x]), code)
            codes[y, x] = code
        return codes

    def base_parts(self, key):
        """Part name of each pixel of the rendered (untouched) frame: '' empty, '#' outline, '?' unknown."""
        if key not in self._base_parts:
            codes = self.decode(self.base()[key], self.pass_hint(key))
            self._base_parts[key] = self.parts_of(codes)
        return self._base_parts[key]

    def parts_of(self, codes):
        out = np.full(codes.shape, "", object)
        for y, x in zip(*np.nonzero(codes != EMPTY)):
            out[y, x] = self.code_part.get(codes[y, x], "?")
        return out

    def codes(self, img, key):
        return self.decode(img, self.base_parts(key))

    def encode(self, codes):
        out = np.zeros((*codes.shape, 4), np.uint8)
        for y, x in zip(*np.nonzero(codes != EMPTY)):
            c = codes[y, x]
            if c == UNKNOWN:
                raise Refused(f"cannot draw '??' at {x},{y}: name one of the sprite's colours")
            out[y, x] = self.rgba(self.code_canon[c] if c in self.code_canon else self.colour(c))
        return out

    def origin(self, key, anchor):
        """Where an anchored edit is measured from: the top-left of the anchor part in the rendered frame."""
        if not anchor:
            return (0, 0)
        ys, xs = np.nonzero(self.base_parts(key) == anchor)
        if not len(xs):
            return None
        return (int(xs.min()), int(ys.min()))

    def bbox(self, img):
        ys, xs = np.nonzero(img[..., 3] > 0)
        if not len(xs):
            return (0, 0, 0, 0)
        return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    # ---------------------------------------------------------- composing the touch-up layer
    def compose(self, edits=None, check=True):
        """Base + every edit in order. Returns (frames, stale list)."""
        frames = {k: v.copy() for k, v in self.base().items()}
        stale = []
        for e in (self.touch["edits"] if edits is None else edits):
            stale += apply_edit(self, e, frames, check)
        return frames, stale

    def write(self, frames):
        """Write the finished frames, remember they are ours, and redo the sheet and walk loops like pixelize."""
        written = {}
        for k, a in frames.items():
            save_png(a, self.fdir / f"{k}.png")
            written[k] = sha(self.fdir / f"{k}.png")
        self.state_file.write_text(json.dumps({"written": written}, indent=1) + "\n", encoding="utf-8")
        write_pipeline_sheet(self, frames)


# ------------------------------------------------------------------ drawing
class Canvas:
    """One frame being drawn on, with coordinates measured from an origin (the anchor)."""

    def __init__(self, img, origin):
        self.img = img
        self.ox, self.oy = origin
        self.touched = set()

    def inside(self, X, Y):
        return 0 <= X < self.img.shape[1] and 0 <= Y < self.img.shape[0]

    def put_abs(self, X, Y, rgba):
        if self.inside(X, Y):
            self.img[Y, X] = rgba
            self.touched.add((X, Y))

    def put(self, x, y, rgba):
        self.put_abs(x + self.ox, y + self.oy, rgba)


def line_points(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


BAYER2 = ((0.3, 0.7), (0.7, 0.3))       # a 2x2 checker, the same turned about the diagonal (south = east turned survives)


def smooth_frame(sp, key, img, parts, strength, light=(-1.0, -1.0), gradient=1.5, dither="none", keep_edge=True):
    """Turn flat shaded planes of the chosen parts into a gradient (the `smooth` operation).

    Every pixel of the chosen parts whose colour is a tone of its own part's ramp gets a new tone:
      tone + strength x ((the average tone around it inside the chosen parts - tone) + a slope along the light)
    so hard steps between flat planes soften into more steps, and the side facing the light is lighter. The slope
    spans `gradient` tones across the parts, measured on the parts' own box, so it is the same in every frame and the
    walk does not flicker. The outline, other parts, colours outside the ramps and (with keep_edge) the figure's edge
    pixels are never touched. Tones come only from each part's own ramp. dither="edges" puts a 2x2 checker only where
    the new value falls half-way between two tones on a wide plane (where Tibia's artists dither), anchored to the
    parts' top-left corner so it moves with the body; "none" rounds."""
    bp = sp.base_parts(key)
    fig = img[..., 3] > 0
    tone = np.full(img.shape[:2], -1.0)
    owner = np.full(img.shape[:2], "", object)
    for part in parts:
        ramp = sp.ramps[part]
        lookup = {rgb: t for t, rgb in enumerate(ramp)}
        for y, x in zip(*np.nonzero((bp == part) & fig)):
            t = lookup.get(tuple(int(v) for v in img[y, x, :3]))
            if t is not None:
                tone[y, x], owner[y, x] = t, part
    sel = tone >= 0
    if keep_edge:
        pad = np.pad(fig, 1)
        inner = pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
        sel &= inner
    if sel.sum() < 4:
        return img
    # the average tone around each pixel, from the chosen parts only (a 5x5 window, nearer pixels count more)
    val = np.where(tone >= 0, tone, 0.0)
    w = (tone >= 0).astype(float)
    acc, wsum = np.zeros_like(val), np.zeros_like(val)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            k = 1.0 / (1 + abs(dy) + abs(dx))
            acc += k * np.roll(np.roll(val * w, dy, 0), dx, 1)
            wsum += k * np.roll(np.roll(w, dy, 0), dx, 1)
    avg = acc / np.maximum(wsum, 1e-9)
    ys, xs = np.nonzero(tone >= 0)
    lx, ly = light
    norm = math.hypot(lx, ly) or 1.0
    lx, ly = lx / norm, ly / norm
    proj = xs * lx + ys * ly                       # larger = nearer the light
    lo, hi = proj.min(), proj.max()
    slope = np.zeros_like(val)
    slope[ys, xs] = ((proj - lo) / max(hi - lo, 1e-9) - 0.5) * gradient
    target = tone + strength * ((avg - tone) + slope)
    ox, oy = int(xs.min()), int(ys.min())
    out = img.copy()
    for y, x in zip(*np.nonzero(sel)):
        part = owner[y, x]
        top = len(sp.ramps[part]) - 1
        v = min(max(target[y, x], 0.0), top)
        lo_t = math.floor(v)
        f = v - lo_t
        if dither == "edges" and 0.35 <= f <= 0.65 and lo_t < top:
            around = tone[max(0, y - 2):y + 3, max(0, x - 2):x + 3]
            wide = (around >= 0).all()             # only on a wide plane, never next to another part or the edge
            t = lo_t + (1 if wide and f >= BAYER2[(y - oy) % 2][(x - ox) % 2] else (1 if not wide and f >= 0.5 else 0))
        else:
            t = int(round(v))
        out[y, x, :3] = sp.ramps[part][min(max(t, 0), top)]
    # a lone tone with all four neighbours agreeing on another is folded back in (smoothing must not speckle)
    if dither == "none":
        res = out.copy()
        for y, x in zip(*np.nonzero(sel)):
            nb = [tuple(out[y + dy, x + dx, :3]) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                  if 0 <= y + dy < out.shape[0] and 0 <= x + dx < out.shape[1] and sel[y + dy, x + dx]
                  and owner[y + dy, x + dx] == owner[y, x]]
            if len(nb) == 4 and len(set(nb)) == 1 and nb[0] != tuple(out[y, x, :3]):
                res[y, x, :3] = nb[0]
        out = res
    return out


def run_op(sp, op, cv, key, frames, anchor):
    """Carry out one operation on one frame. Colours are canonical names (checked when the edit was made)."""
    kind = op["op"]
    col = lambda f="c": sp.rgba(op[f])
    if kind == "set":
        cv.put(op["x"], op["y"], col())
    elif kind == "line":
        for x, y in line_points(op["x0"], op["y0"], op["x1"], op["y1"]):
            cv.put(x, y, col())
    elif kind == "rect":
        for y in range(op["y"], op["y"] + op["h"]):
            for x in range(op["x"], op["x"] + op["w"]):
                edge = x in (op["x"], op["x"] + op["w"] - 1) or y in (op["y"], op["y"] + op["h"] - 1)
                if op.get("fill", True) or edge:
                    cv.put(x, y, col())
    elif kind == "erase":
        for y in range(op["y"], op["y"] + op.get("h", 1)):
            for x in range(op["x"], op["x"] + op.get("w", 1)):
                cv.put(x, y, sp.rgba("empty"))
    elif kind == "fill":
        X, Y = op["x"] + cv.ox, op["y"] + cv.oy
        if not cv.inside(X, Y):
            return
        target = cv.img[Y, X].copy()
        new = col()
        seen, q = {(X, Y)}, deque([(X, Y)])
        while q:
            x, y = q.popleft()
            cv.put_abs(x, y, new)
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in seen and cv.inside(nx, ny) and (cv.img[ny, nx] == target).all():
                    seen.add((nx, ny))
                    q.append((nx, ny))
    elif kind == "replace":
        old, new = sp.rgba(op["from"]), sp.rgba(op["to"])
        for y in range(op["y"], op["y"] + op["h"]):
            for x in range(op["x"], op["x"] + op["w"]):
                X, Y = x + cv.ox, y + cv.oy
                if cv.inside(X, Y) and ((cv.img[Y, X] == old).all() or (old[3] == 0 and cv.img[Y, X, 3] == 0)):
                    cv.put_abs(X, Y, new)
    elif kind == "shift":
        x0, y0 = op["x"] + cv.ox, op["y"] + cv.oy
        region = {}
        for y in range(y0, y0 + op["h"]):
            for x in range(x0, x0 + op["w"]):
                if cv.inside(x, y):
                    region[x, y] = cv.img[y, x].copy()
        fill = sp.rgba(op.get("fill", "empty"))
        for (x, y) in region:
            cv.put_abs(x, y, fill)
        for (x, y), v in region.items():
            if v[3] or op.get("with_empty"):
                cv.put_abs(x + op["dx"], y + op["dy"], v)
    elif kind == "copy":
        src_key = op["from"]
        if src_key not in frames:                       # only frames of this same sprite exist here
            raise Refused(f"copy: '{src_key}' is not a frame of {sp.name}")
        so = sp.origin(src_key, anchor)
        if so is None:
            raise StaleOp(f"anchor '{anchor}' is not in {src_key}")
        src = frames[src_key]
        for dy in range(op["h"]):
            for dx in range(op["w"]):
                X, Y = op["x"] + so[0] + dx, op["y"] + so[1] + dy
                if not (0 <= X < src.shape[1] and 0 <= Y < src.shape[0]):
                    continue
                v = src[Y, X].copy()
                if v[3] or op.get("with_empty"):
                    cv.put(op["to_x"] + dx, op["to_y"] + dy, v)
    elif kind == "mirror":
        d, f = key_parts(key)
        frm = op["from"]
        if {frm, d} != {"E", "W"}:
            raise Refused(f"mirror works between the east and west views; {key} cannot take {frm}")
        src_key = f"{frm}_{f}"
        if src_key not in frames:
            raise Refused(f"mirror: no frame {src_key}")
        src = frames[src_key]
        sL, sT, sR, sB = sp.bbox(sp.base()[src_key])
        tL, tT, tR, tB = sp.bbox(sp.base()[key])
        if "w" in op:
            so = sp.origin(src_key, anchor)
            if so is None:
                raise StaleOp(f"anchor '{anchor}' is not in {src_key}")
            xs = range(op["x"] + so[0], op["x"] + so[0] + op["w"])
            ys = range(op["y"] + so[1], op["y"] + so[1] + op["h"])
        else:                                           # the whole figure: the target becomes the exact mirror
            xs, ys = range(sL, sR + 1), range(sT, sB + 1)
            for Y in range(tT, tB + 1):
                for X in range(tL, tR + 1):
                    cv.put_abs(X, Y, sp.rgba("empty"))
        for Y in ys:
            for X in xs:
                if 0 <= X < src.shape[1] and 0 <= Y < src.shape[0]:
                    cv.put_abs(tL + (sR - X) + op.get("dx", 0), Y + (tB - sB) + op.get("dy", 0), src[Y, X].copy())
    elif kind == "smooth":
        new = smooth_frame(sp, key, cv.img, op["parts"], op["strength"], tuple(op.get("light", (-1, -1))),
                           op.get("gradient", 1.5), op.get("dither", "none"), op.get("keep_edge", True))
        for y, x in zip(*np.nonzero(np.any(new != cv.img, axis=-1))):
            cv.put_abs(int(x), int(y), new[y, x])
    else:
        raise Refused(f"unknown operation '{kind}' (set, line, rect, fill, replace, shift, copy, mirror, erase, smooth)")


class StaleOp(Exception):
    pass


def patch(img, x0, y0, w, h):
    rows = []
    for y in range(y0, y0 + h):
        row = []
        for x in range(x0, x0 + w):
            if 0 <= x < img.shape[1] and 0 <= y < img.shape[0] and img[y, x, 3]:
                row.append(hexrgb(img[y, x]))
            else:
                row.append("-")
        rows.append(" ".join(row))
    return rows


def apply_edit(sp, e, frames, check=True):
    """Apply one stored edit to every frame it names. Stale frames are skipped and reported."""
    stale = []
    for key in e["frames"]:
        if key not in frames:
            stale.append({"edit": e["id"], "frame": key, "why": "the frame no longer exists"})
            continue
        o = sp.origin(key, e.get("anchor"))
        if o is None:
            stale.append({"edit": e["id"], "frame": key, "why": f"the anchor part '{e['anchor']}' is not in it"})
            continue
        u = e.get("under", {}).get(key)
        if check and u:
            now = patch(frames[key], o[0] + u["dx"], o[1] + u["dy"], u["w"], u["h"])
            old = [r.split(" ") for r in u["rows"]]
            new = [r.split(" ") for r in now]
            total = sum(len(r) for r in old)
            diff = sum(a != b for ra, rb in zip(old, new) for a, b in zip(ra, rb))
            if total and diff / total > STALE_SHARE:
                stale.append({"edit": e["id"], "frame": key, "why": f"{diff} of {total} pixels under it changed",
                              "old": u["rows"], "new": now})
                continue
        img = frames[key].copy()
        cv = Canvas(img, o)
        try:
            for op in e["ops"]:
                run_op(sp, op, cv, key, frames, e.get("anchor"))
        except StaleOp as err:
            stale.append({"edit": e["id"], "frame": key, "why": str(err)})
            continue
        frames[key] = img
    return stale


# ------------------------------------------------------------------ the guard (lint)
def lint_frame(sp, key, img, settings=None):
    """Faults in one frame: (kind, key, x, y, message)."""
    st = settings or {}
    faults = []
    codes = sp.codes(img, key)
    parts = sp.parts_of(codes)
    h, w = codes.shape
    thin = set(sp.rules.get("thin", {})) | set(sp.rules.get("keep", [])) | set(st.get("stray_ok", []))
    no_out = set(sp.rules.get("no_outline", [])) | set(st.get("gap_ok", []))
    soft = [set(g) for g in sp.rules.get("soft", [])]
    opaque = img[..., 3] > 0
    for y, x in zip(*np.nonzero(opaque)):
        c, p = codes[y, x], parts[y, x]
        if c == UNKNOWN:
            faults.append(("off-ramp", key, x, y, f"#{hexrgb(img[y, x])} is not in the sprite's ramps"))
            continue
        nb4 = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if p not in ("#", "?") and p not in thin and not SMALL.search(p):
            near = [parts[yy, xx] for yy in range(y - 1, y + 2) for xx in range(x - 1, x + 2)
                    if (yy, xx) != (y, x) and 0 <= yy < h and 0 <= xx < w]
            if p not in near:
                faults.append(("stray", key, x, y, f"a lone pixel of {p} ({c})"))
        edge = any(not (0 <= xx < w and 0 <= yy < h) or not opaque[yy, xx] for xx, yy in nb4)
        if edge and c != OUTLINE and p not in no_out and lum(img[y, x, :3]) >= 60:
            faults.append(("gap", key, x, y, f"the outline is open here ({c}, {p})"))
        if p and p not in ("#", "?"):
            for xx, yy in nb4:
                if not (0 <= xx < w and 0 <= yy < h):
                    continue
                q = parts[yy, xx]
                if not q or q in ("#", "?") or q == p or any(p in g and q in g for g in soft):
                    continue
                limb_body = LIMB.search(p) and BODY.search(q) and not LIMB.search(q)
                cross_limbs = LIMB.search(p) and LIMB.search(q) and SIDE.sub("", p) == SIDE.sub("", q)
                if limb_body or (cross_limbs and (yy, xx) > (y, x)):
                    faults.append(("crossing", key, x, y, f"{p} meets {q} at {xx},{yy} with no dark line"))
                    break
    mt = st.get("max_tones")
    if mt is None and sp.rules.get("finish") == "pixel":
        mt = len(sp.rules.get("tones") or [1, 3, 5, 7])
    if mt:
        seen = {}
        for y, x in zip(*np.nonzero(opaque)):
            p = parts[y, x]
            if p in ("#", "?", "") or SMALL.search(p) or p in st.get("tones_ok", []):
                continue
            seen.setdefault(p, {}).setdefault(codes[y, x], (x, y))
        for p, tones in seen.items():
            if len(tones) > mt:
                x, y = list(tones.values())[mt]
                faults.append(("tones", key, x, y, f"{p} uses {len(tones)} tones (most allowed: {mt})"))
    return faults


def mirror_share(sp, frames, f):
    """How much the east and west views of walk frame f disagree, part by part, once mirrored onto each other."""
    e, wk = f"E_{f}", f"W_{f}"
    if e not in frames or wk not in frames:
        return None
    pe = sp.parts_of(sp.codes(frames[e], e))
    pw = sp.parts_of(sp.codes(frames[wk], wk))
    eL, eT, eR, eB = sp.bbox(frames[e])
    wL, wT, wR, wB = sp.bbox(frames[wk])
    a, b, union = 0, 0, 0
    H, W = pe.shape
    for y in range(H):
        for x in range(W):
            X, Y = wL + (eR - x), y + (wB - eB)
            pa = pe[y, x]
            pb = pw[Y, X] if 0 <= X < W and 0 <= Y < H else ""
            if not pa and not pb:
                continue
            union += 1
            if SIDE.sub("", pa) != SIDE.sub("", pb):
                b += 1
    return b / union if union else 0.0


def lint_all(sp, frames, keys=None, settings=None):
    st = settings if settings is not None else sp.touch.get("lint", {})
    keys = keys or list(frames)
    faults = []
    for k in keys:
        faults += lint_frame(sp, k, frames[k], st)
    limit = st.get("mirror_share", 0.15)
    for f in sorted({int(k[2:]) for k in keys if k[0] in "EW"}):
        s = mirror_share(sp, frames, f)
        if s is not None and s > limit:
            faults.append(("mirror", f"E_{f}", 0, 0, f"east and west disagree on {s:.0%} of the figure "
                                                     f"(more than {limit:.0%})"))
    return faults


def outline_faults(sp, before, after, keys):
    out = []
    for k in keys:
        n = int(((before[k][..., 3] > 0) != (after[k][..., 3] > 0)).sum())
        if n:
            out.append(("outline", k, 0, 0, f"the figure's outline changed by {n} pixels"))
    return out


def fault_key(f):
    return (f[0], f[1]) if f[0] in ("mirror", "outline") else f[:4]


def mentioned(kind, note):
    words = {"off-ramp": ("off-ramp", "offramp", "off ramp")}.get(kind, (kind,))
    return any(w in note.lower() for w in words)


# ------------------------------------------------------------------ making an edit
def make_edit(sp, frames_arg, ops, note, anchor=None, ref=None, convert=True):
    """Check, record and apply a new edit. Returns the stored edit. Raises Refused when it must not happen."""
    guard_frozen(sp.name)
    if not note or not note.strip():
        raise Refused("every edit needs a --note saying why")
    sp.sync_base()                               # a fresh render in frames/ becomes the base first
    targets = parse_frames(sp, frames_arg)
    if anchor and sp.palette_mode:
        raise Refused("this sprite has no parts to anchor to")
    if anchor and anchor not in sp.ramps:
        raise Refused(f"'{anchor}' is not a part of {sp.name} ({', '.join(sp.ramps)})")
    clean = []
    for op in ops:
        op = dict(op)
        if op.get("op") not in ("set", "line", "rect", "fill", "replace", "shift", "copy", "mirror", "erase", "smooth"):
            raise Refused(f"unknown operation {op.get('op')!r}")
        if op["op"] == "smooth":
            check_smooth(sp, op)
            clean.append(op)
            continue
        for f in ("c", "from", "to", "fill"):
            if f in op and not (op["op"] in ("copy", "mirror") and f == "from") and not \
                    (op["op"] == "rect" and f == "fill"):
                op[f] = sp.colour(op[f])
        if op["op"] == "copy":
            src = str(op.get("from", ""))
            if not re.fullmatch(r"[NESW]_\d+", src) or src not in sp.keys:
                raise Refused(f"copy can only take pixels from another frame of {sp.name} (like S_3), not '{src}'")
        if op["op"] == "mirror" and op.get("from") not in ("E", "W"):
            raise Refused("mirror takes \"from\": \"E\" or \"W\"")
        for f in COORD_FIELDS + ("w", "h", "dx", "dy"):
            if f in op:
                op[f] = int(op[f])
        clean.append(op)
    if anchor and convert:                       # coordinates were read from the grid of the reference frame
        ref = ref or targets[0]
        ro = sp.origin(ref, anchor)
        if ro is None:
            raise Refused(f"'{anchor}' is not in {ref}")
        for op in clean:
            src_o = ro
            if op["op"] == "copy":
                src_o = sp.origin(op["from"], anchor)
            elif op["op"] == "mirror":
                src_o = sp.origin(f"{op['from']}_{ref[2:]}", anchor)
            if src_o is None:
                raise Refused(f"'{anchor}' is missing from the source frame")
            for f in ("x", "y", "x0", "y0", "x1", "y1"):
                if f in op:
                    op[f] -= (src_o if op["op"] in ("copy", "mirror") and f in ("x", "y") else ro)["xy".index(f[0])]
            for f in ("to_x", "to_y"):
                if f in op:
                    op[f] -= ro["xy".index(f[3])]
    before, stale = sp.compose()
    if stale:
        raise Refused(f"{len(stale)} stored edit(s) are stale; run `apply` and redo or `undo` them first")
    e = {"id": sp.touch["next_id"], "date": _dt.date.today().isoformat(), "note": note.strip(),
         "anchor": anchor, "frames": targets, "ops": clean, "under": {}}
    after = {k: v.copy() for k, v in before.items()}
    for key in targets:
        o = sp.origin(key, anchor)
        if o is None:
            raise Refused(f"'{anchor}' is not in {key}")
        img = after[key].copy()
        cv = Canvas(img, o)
        try:
            for op in clean:
                run_op(sp, op, cv, key, after, anchor)
        except StaleOp as err:
            raise Refused(str(err))
        after[key] = img
        if cv.touched and not all(op["op"] == "smooth" for op in clean):
            xs = [p[0] for p in cv.touched]
            ys = [p[1] for p in cv.touched]
            x0, y0 = min(xs) - 1, min(ys) - 1
            w, h = max(xs) - x0 + 2, max(ys) - y0 + 2
            e["under"][key] = {"dx": x0 - o[0], "dy": y0 - o[1], "w": w, "h": h,
                               "rows": patch(before[key], x0, y0, w, h)}
    check = sorted(set(targets) | {f"{'W' if k[0] == 'E' else 'E'}_{k[2:]}" for k in targets if k[0] in "EW"}
                   & set(sp.keys), key=sp.keys.index)
    old = {fault_key(f) for f in lint_all(sp, before, check)}
    new_faults = [f for f in lint_all(sp, after, check) if fault_key(f) not in old]
    new_faults += outline_faults(sp, before, after, targets)
    unnamed = [f for f in new_faults if not mentioned(f[0], note)]
    if unnamed:
        lines = "\n".join(f"  {f[0]:9} {f[1]} {f[2]},{f[3]}: {f[4]}" for f in unnamed[:20])
        kinds = sorted({f[0] for f in unnamed})
        raise Refused(f"this edit adds {len(unnamed)} fault(s) the note does not name:\n{lines}\n"
                      f"Fix the ops, or name the fault in the note ({', '.join(kinds)}) if it is meant.")
    sp.touch["edits"].append(e)
    sp.touch["next_id"] += 1
    sp.save_touch()
    sp.write(after)
    return e


def parse_frames(sp, arg):
    out = []
    for part in str(arg).split(","):
        part = part.strip()
        if part == "all":
            out += sp.keys
        elif part in DIRS and len(part) == 1:
            out += [k for k in sp.keys if k[0] == part]
        elif part in sp.keys:
            out.append(part)
        else:
            raise Refused(f"'{part}' is not a frame of {sp.name} (like S_3, a direction like S, or all)")
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ text grid
def region_of(sp, img, region=None, full=False):
    if full:
        return (0, 0, img.shape[1], img.shape[0])
    if region:
        return tuple(region)
    L, T, R, B = sp.bbox(img)
    x0, y0 = max(L - 1, 0), max(T - 1, 0)
    return (x0, y0, min(R + 2, img.shape[1]) - x0, min(B + 2, img.shape[0]) - y0)


def grid_text(sp, key, img, region=None, full=False):
    codes = sp.codes(img, key)
    x0, y0, w, h = region_of(sp, img, region, full)
    head = "  x| " + " ".join(f"{x:02d}" for x in range(x0, x0 + w))
    lines = [f"{sp.name} {key}  (part letter + tone digit, 0 = darkest; .. empty, ## outline, ?? not in the ramps)",
             head]
    counts = {}
    for y in range(y0, y0 + h):
        row = []
        for x in range(x0, x0 + w):
            c = codes[y, x] if 0 <= x < codes.shape[1] and 0 <= y < codes.shape[0] else EMPTY
            row.append(c)
            if c != EMPTY:
                counts[c] = counts.get(c, 0) + 1
        lines.append(f"{y:3d}| " + " ".join(row))
    lines.append(head)
    lines.append("legend:")
    for c in sorted(counts, key=lambda c: (sp.code_part.get(c, "~"), c)):
        if c == UNKNOWN:
            rgbs = {hexrgb(img[y, x]) for y, x in zip(*np.nonzero(codes == UNKNOWN))}
            lines.append(f"  ??  {sp.legend_name[c]}: {', '.join(sorted(rgbs))}  {counts[c]} px")
            continue
        rgb = sp.canon_rgb[sp.code_canon[c]]
        lines.append(f"  {c}  {sp.legend_name.get(c, c):28} #{hexrgb(rgb)}  {counts[c]} px")
    return "\n".join(lines)


def parse_grid(text):
    """Grid text -> {(x, y): code}. The exact inverse of grid_text for the cells it shows."""
    xs, cells = None, {}
    for ln in text.splitlines():
        if "|" not in ln:
            continue
        left, right = ln.split("|", 1)
        toks = right.split()
        if left.strip() == "x":
            xs = [int(t) for t in toks]
        elif left.strip().isdigit() and xs is not None:
            y = int(left)
            for x, t in zip(xs, toks):
                cells[x, y] = t
    return cells


# ------------------------------------------------------------------ pictures
def font():
    from PIL import ImageFont
    return ImageFont.load_default()


def big_picture(img, zoom=12, origin=(0, 0), rulers=True, bg=BG):
    """A frame region at `zoom` with pixel grid lines and x / y rulers matching the text grid."""
    h, w = img.shape[:2]
    m = 28 if rulers else 0
    out = Image.new("RGB", (m + w * zoom + 1, m + h * zoom + 1), (40, 44, 40))
    cell = Image.new("RGBA", (w, h), (*bg, 255))
    cell.alpha_composite(Image.fromarray(img, "RGBA"))
    out.paste(cell.convert("RGB").resize((w * zoom, h * zoom), Image.NEAREST), (m, m))
    dr = ImageDraw.Draw(out)
    f = font()
    for i in range(w + 1):
        X = m + i * zoom
        x = origin[0] + i
        dr.line([(X, m), (X, m + h * zoom)], fill=(90, 90, 90) if x % 8 else (20, 20, 160))
        if rulers and i < w and (x % 2 == 0):
            dr.text((X + 1, 2 + (10 if x % 4 else 0)), f"{x}", fill=(230, 230, 220), font=f)
    for j in range(h + 1):
        Y = m + j * zoom
        y = origin[1] + j
        dr.line([(m, Y), (m + w * zoom, Y)], fill=(90, 90, 90) if y % 8 else (20, 20, 160))
        if rulers and j < h:
            dr.text((2, Y + 1), f"{y}", fill=(230, 230, 220), font=f)
    return out


def grey_cell(img, zoom, view=None):
    view = view or (0, 0, img.shape[1], img.shape[0])
    c = Image.new("RGBA", (view[2] - view[0], view[3] - view[1]), (*BG, 255))
    c.alpha_composite(Image.fromarray(img, "RGBA").crop(view))
    return c.resize((c.width * zoom, c.height * zoom), Image.NEAREST)


def write_pipeline_sheet(sp, frames):
    """The same sheet and walk loops pixelize.py writes (so they show the touch-ups too)."""
    boxes = [Image.fromarray(a, "RGBA").getbbox() for a in frames.values()]
    boxes = [b for b in boxes if b]
    fits = boxes and all(b[0] >= 32 and b[1] >= 32 for b in boxes)
    view = (32, 32, 64, 64) if fits else (0, 0, 64, 64)
    zoom = 4 if fits else 3
    n = view[2] - view[0]
    cols = sp.n_frames
    cell, pad = n * zoom, 6
    img = Image.new("RGB", (cols * (cell + pad) + 40, 4 * (cell + pad) + 34), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    dr.text((40, 6), f"{sp.name}: stand + {cols - 1} walk frames, {zoom}x", fill=(230, 230, 220))
    for r, d in enumerate(SHEET_ROWS):
        y = 26 + r * (cell + pad)
        dr.text((12, y + cell // 2 - 6), d, fill=(230, 230, 220))
        for f in range(cols):
            if f"{d}_{f}" in frames:
                img.paste(grey_cell(frames[f"{d}_{f}"], zoom, view), (40 + f * (cell + pad), y))
    img.save(sp.dir / f"{sp.name}_sheet.png")
    if cols > 1:
        for d in SHEET_ROWS:
            ks = [f"{d}_{f}" for f in range(1, cols) if f"{d}_{f}" in frames]
            for z, suffix in ((1, ""), (4, "_4x")):
                ims = [grey_cell(frames[k], z, view).convert("RGB") for k in ks]
                if ims:
                    ims[0].save(sp.dir / f"walk_{d}{suffix}.gif", save_all=True, append_images=ims[1:],
                                duration=GIF_MS, loop=0)


def outdir(sp):
    p = BENCH_OUT / sp.name
    p.mkdir(parents=True, exist_ok=True)
    return p


def stale_picture(sp, s):
    """Old and new pixels under a stale edit, side by side at 12x."""
    def arr(rows):
        rr = [r.split(" ") for r in rows]
        a = np.zeros((len(rr), len(rr[0]), 4), np.uint8)
        for y, r in enumerate(rr):
            for x, v in enumerate(r):
                if v != "-":
                    a[y, x] = (*parse_hex(v), 255)
        return a
    old, new = arr(s["old"]), arr(s["new"])
    zoom = max(12, 120 // max(old.shape[:2]))
    a, b = big_picture(old, zoom, rulers=False), big_picture(new, zoom, rulers=False)
    out = Image.new("RGB", (max(a.width + b.width + 30, 330), max(a.height, b.height) + 24), (40, 44, 40))
    out.paste(a, (0, 22))
    out.paste(b, (a.width + 30, 22))
    ImageDraw.Draw(out).text((2, 4), f"edit {s['edit']} {s['frame']}: drawn over (left) / now (right)",
                             fill=(230, 230, 220))
    p = outdir(sp) / f"stale_edit{s['edit']}_{s['frame']}.png"
    out.save(p)
    return p


# ------------------------------------------------------------------ measurements (the outfit review's numbers)
def person_stats(fr, n_walk):
    """docs/reviews/class-outfits-art-review-2026-12-06.md: size, width, colour strength, outline, motion."""
    out = {}
    a = {d: fr[f"{d}_0"][..., 3] > 0 for d in DIRS if f"{d}_0" in fr}
    width = lambda m: int(np.ptp(np.nonzero(m.any(0))[0]) + 1) if m.any() else 0
    out["cover"] = int(a["S"].sum()) if "S" in a else None
    out["width"] = max(width(m) for m in a.values())
    sats, edges = [], []
    for d, m in a.items():
        px = fr[f"{d}_0"][..., :3][m].astype(float)
        lit = px[lum(px) > 50] / 255
        if len(lit):
            mx = lit.max(1)
            sats.append(float(np.mean((mx - lit.min(1)) / np.maximum(mx, 1e-6))))
        pad = np.pad(m, 1)
        edge = m & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        if edge.any():
            edges.append(float((lum(fr[f"{d}_0"][..., :3].astype(float))[edge] < 60).mean()))
    out["colour"] = float(np.mean(sats)) if sats else 0.0
    out["outline"] = float(np.mean(edges)) if edges else 0.0
    for d in DIRS:
        ks = [f"{d}_{f}" for f in range(1, n_walk + 1)]
        if all(k in fr for k in ks) and n_walk > 1:
            out[f"motion_{d}"] = float(np.mean([motion_pair(fr[ks[i]], fr[ks[(i + 1) % n_walk]])["share"]
                                                for i in range(n_walk)]))
    return out


def motion_pair(x, y):
    fx, fy = x[..., 3] > 0, y[..., 3] > 0
    moved = (np.sqrt(((x[..., :3].astype(float) - y[..., :3].astype(float)) ** 2).sum(-1)) > 40) & fx & fy
    union = max(int((fx | fy).sum()), 1)
    return {"appeared": int((fy & ~fx).sum()), "vanished": int((fx & ~fy).sum()),
            "recoloured": int(moved.sum()), "stayed": int((fx & fy & ~moved).sum()),
            "share": float(((fx ^ fy) | moved).sum() / union), "masks": (fx, fy, moved)}


def load_reference(ref):
    """Tibia's reference sheet from .local/artref (rows N/E/S/W, stand + 8 walk, 64x64 cells). Pictures and numbers
    only: called by `compare` and nothing else, and what it returns never reaches an edit."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.png", ref or ""):
        raise Refused(f"'{ref}' is not a reference file name like ref_knight.png")
    p = ARTREF / ref
    if not p.exists():
        raise Refused(f"no reference {p} (python tools/art_refs.py pulls them onto this PC)")
    im = np.array(Image.open(p).convert("RGBA"))
    out = {}
    for r, d in enumerate("NESW"):
        for f in range(im.shape[1] // 64):
            out[f"{d}_{f}"] = im[r * 64:(r + 1) * 64, f * 64:(f + 1) * 64].copy()
    return out


# ------------------------------------------------------------------ commands
def cmd_grid(a):
    sp = Sprite(a.name)
    key_parts(a.frame)
    img = sp.current()[a.frame]
    print(grid_text(sp, a.frame, img, a.region, a.full))


def cmd_show(a):
    sp = Sprite(a.name)
    img = sp.current()[a.frame]
    x0, y0, w, h = region_of(sp, img, a.region, a.full)
    crop = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            if 0 <= y0 + y < img.shape[0] and 0 <= x0 + x < img.shape[1]:
                crop[y, x] = img[y0 + y, x0 + x]
    p = a.out or outdir(sp) / f"show_{a.frame}.png"
    big_picture(crop, 12, (x0, y0)).save(p)
    print(f"wrote {p} (12x, rulers match `grid`)")


def cmd_edit(a):
    sp = Sprite(a.name)
    guard_frozen(sp.name)
    sp.sync_base()
    sp = Sprite(a.name)
    ops = []
    if a.ops:
        data = json.loads(Path(a.ops).read_text(encoding="utf-8"))
        ops += data if isinstance(data, list) else data["ops"]
    for o in a.op or []:
        ops.append(json.loads(o))
    if a.grid:
        ref = a.ref or parse_frames(sp, a.frames)[0]
        cur = sp.codes(sp.current()[ref], ref)
        for (x, y), c in sorted(parse_grid(Path(a.grid).read_text(encoding="utf-8")).items()):
            if 0 <= x < cur.shape[1] and 0 <= y < cur.shape[0] and cur[y, x] != c:
                ops.append({"op": "set", "x": x, "y": y, "c": c})
    if not ops:
        raise Refused("nothing to do: give --ops, --op or --grid")
    e = make_edit(sp, a.frames, ops, a.note, a.anchor, a.ref)
    print(f"edit {e['id']} stored in art/touchups/{sp.name}.json and drawn on {len(e['frames'])} frame(s): "
          f"{', '.join(e['frames'])}")


def check_smooth(sp, op):
    """A smoothing op names the parts and the strength itself: nothing runs on a guess."""
    parts = op.get("parts")
    if isinstance(parts, str):
        parts = op["parts"] = [p.strip() for p in parts.split(",") if p.strip()]
    if not parts or sp.palette_mode:
        raise Refused("smooth needs the parts to work on (--parts body,neck), from the sprite's ramps")
    bad = [p for p in parts if p not in sp.ramps]
    if bad:
        raise Refused(f"{', '.join(bad)} not a part of {sp.name} ({', '.join(sp.ramps)})")
    st = op.get("strength")
    if not isinstance(st, (int, float)) or not 0 < st <= 1:
        raise Refused("smooth needs a --strength between 0 and 1 (the artist picks it)")
    if op.get("dither", "none") not in ("none", "edges"):
        raise Refused("dither is none or edges")
    op["strength"] = float(st)
    op["gradient"] = float(op.get("gradient", 1.5))
    op["light"] = [float(v) for v in op.get("light", (-1, -1))]
    op["keep_edge"] = bool(op.get("keep_edge", True))


def smooth_preview(sp, before, after, keys, path):
    """Before | after for the chosen frames at 6x on grey, one row per frame, with the changed share."""
    z = 6
    rows = []
    for k in keys:
        b, a = before[k], after[k]
        L, T, R, B = sp.bbox(b)
        view = (max(L - 2, 0), max(T - 2, 0), min(R + 3, 64), min(B + 3, 64))
        changed = int(np.any(a != b, axis=-1).sum())
        rows.append((k, grey_cell(b, z, view), grey_cell(a, z, view), changed, int((b[..., 3] > 0).sum())))
    W = max(r[1].width for r in rows) * 2 + 40
    H = sum(r[1].height + 20 for r in rows) + 24
    out = Image.new("RGB", (W, H), (40, 44, 40))
    dr = ImageDraw.Draw(out)
    dr.text((8, 4), f"{sp.name}: before | after smoothing", fill=(230, 230, 220), font=font())
    y = 24
    for k, b, a, ch, tot in rows:
        dr.text((8, y), f"{k}: {ch} of {tot} pixels changed", fill=(230, 230, 220), font=font())
        out.paste(b.convert("RGB"), (8, y + 14))
        out.paste(a.convert("RGB"), (24 + b.width, y + 14))
        y += b.height + 20
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)


def cmd_smooth(a):
    """Preview (default) or store a tone smoothing of chosen parts. Never runs without the artist's parts and strength."""
    sp = Sprite(a.name)
    guard_frozen(sp.name)
    op = {"op": "smooth", "parts": a.parts, "strength": a.strength, "gradient": a.gradient,
          "light": a.light or [-1, -1], "dither": a.dither, "keep_edge": not a.include_edge}
    check_smooth(sp, op)
    targets = parse_frames(sp, a.frames)
    before, stale = sp.compose()
    if stale:
        raise Refused(f"{len(stale)} stored edit(s) are stale; run `apply` and redo or `undo` them first")
    after = {k: v.copy() for k, v in before.items()}
    for k in targets:
        cv = Canvas(after[k].copy(), (0, 0))
        run_op(sp, op, cv, k, after, None)
        after[k] = cv.img
    show = [k for k in (f"{d}_{i}" for d in SHEET_ROWS for i in (0, 3)) if k in targets] or targets[:4]
    path = BENCH_OUT / sp.name / "smooth_preview.png"
    smooth_preview(sp, before, after, show, path)
    tones = {p: sorted({tuple(c) for k in targets for c in after[k][(sp.base_parts(k) == p) & (after[k][..., 3] > 0)][:, :3]
                        if tuple(c) in sp.ramps[p]}) for p in op["parts"]}
    print(f"preview: {path}")
    print("tones used after: " + ", ".join(f"{p} {len(v)}" for p, v in tones.items()))
    if not a.apply:
        print("nothing stored: look at the preview, then run again with --apply --note \"why\" to keep it")
        return 0
    if not a.note:
        raise Refused("--apply needs a --note saying why")
    note = a.note.strip() + " (smoothing adds tone steps: tones)"
    e = make_edit(sp, a.frames, [op], note)
    print(f"edit {e['id']} stored in art/touchups/{sp.name}.json: smoothing on {len(e['frames'])} frame(s); "
          f"every render puts it back, computed from the new pixels; `undo` removes it")
    return 0


def cmd_undo(a):
    sp = Sprite(a.name)
    guard_frozen(sp.name)
    sp.sync_base()
    sp = Sprite(a.name)
    if not sp.touch["edits"]:
        raise Refused("no edits to undo")
    e = sp.touch["edits"].pop()
    sp.save_touch()
    frames, stale = sp.compose()
    sp.write(frames)
    print(f"removed edit {e['id']} ({e['note']})")


def cmd_history(a):
    sp = Sprite(a.name)
    if not sp.touch["edits"]:
        print(f"{sp.name}: no touch-ups")
        return
    _, stale = sp.compose()
    bad = {}
    for s in stale:
        bad.setdefault(s["edit"], []).append(s["frame"])
    for e in sp.touch["edits"]:
        ops = ", ".join(o["op"] for o in e["ops"])
        st = f"  STALE on {', '.join(bad[e['id']])}" if e["id"] in bad else ""
        print(f"#{e['id']} {e['date']} anchor={e.get('anchor') or '-'} frames={','.join(e['frames'])} "
              f"ops=[{ops}]  {e['note']}{st}")
    for i, ex in enumerate(sp.touch.get("extra", [])):
        print(f"extra colour +{TONE_CH[i]} #{hexrgb(ex['rgb'])} ({ex.get('part') or '-'}): {ex['reason']}")


def cmd_apply(a):
    tf = TOUCH / f"{a.name}.json"
    if not tf.exists() or not json.loads(tf.read_text(encoding="utf-8")).get("edits"):
        print(f"bench: no touch-ups for {a.name}")
        return 0
    guard_frozen(a.name)
    sp = Sprite(a.name)
    fresh = sp.sync_base()
    sp = Sprite(a.name)
    frames, stale = sp.compose()
    sp.write(frames)
    n = len(sp.touch["edits"])
    print(f"bench: {n} touch-up(s) put back on {a.name}" + (" after a new render" if fresh else ""))
    for s in stale:
        pic = stale_picture(sp, s) if "old" in s else None
        print(f"  STALE edit {s['edit']} on {s['frame']}: {s['why']} -- NOT applied"
              + (f" (picture: {pic})" if pic else "") + ". Redo it or undo it.")
    faults = lint_all(sp, frames)
    if faults:
        kinds = {}
        for f in faults:
            kinds[f[0]] = kinds.get(f[0], 0) + 1
        print("  lint: " + ", ".join(f"{k} {v}" for k, v in kinds.items()) + f" (bench.py lint {a.name})")
    return 0


def cmd_lint(a):
    sp = Sprite(a.name)
    frames = sp.current()
    faults = lint_all(sp, frames)
    if sp.touch["edits"] and sp.base_dir.is_dir():
        for f in outline_faults(sp, sp.base(), frames, sp.keys):
            faults.append(f[:4] + (f[4] + " by hand edits (allowed when the edit's note says so)",))
    if not faults:
        print(f"{sp.name}: no faults")
        return 0
    for kind in FAULT_KINDS:
        fs = [f for f in faults if f[0] == kind]
        if fs:
            print(f"{kind}: {len(fs)}")
            for f in fs[:12]:
                print(f"  {f[1]} {f[2]},{f[3]}: {f[4]}")
            if len(fs) > 12:
                print(f"  ... and {len(fs) - 12} more")
    return 1 if a.strict else 0


def cmd_compare(a):
    sp = Sprite(a.name)
    ref = a.ref or sp.meta.get("ref")
    if not ref:
        raise Refused("no reference named: give --ref (a file in .local/artref, like ref_knight.png)")
    refs = load_reference(ref)
    ours = sp.current()
    nw = sp.n_frames - 1
    so, sr = person_stats(ours, nw), person_stats(refs, 8)
    zoom = 6
    cell = 64 * zoom
    img = Image.new("RGB", (40 + 2 * (cell + 8) + 20, 30 + 4 * (cell + 8)), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    dr.text((40, 8), f"{sp.name} (ours, left) | {ref} (REFERENCE ONLY, local, never shipped)",
            fill=(230, 230, 220))
    for r, d in enumerate(SHEET_ROWS):
        y = 26 + r * (cell + 8)
        dr.text((12, y + cell // 2), d, fill=(230, 230, 220))
        if f"{d}_0" in ours:
            img.paste(grey_cell(ours[f"{d}_0"], zoom), (40, y))
        if f"{d}_0" in refs:
            img.paste(grey_cell(refs[f"{d}_0"], zoom), (40 + cell + 8 + 20, y))
    p = outdir(sp) / f"compare_{Path(ref).stem}.png"
    img.save(p)
    codes = sp.codes(ours["S_0"], "S_0") if "S_0" in ours else None
    rows = [("pixels covered (facing south)", "cover", "{}"), ("width (widest standing view)", "width", "{}"),
            ("colour strength (0-1)", "colour", "{:.2f}"), ("dark outline all round", "outline", "{:.0%}")]
    rows += [(f"walk change facing {d}", f"motion_{d}", "{:.0%}") for d in DIRS]
    print(f"{'':34}{'ours':>10}{'reference':>12}")
    for label, k, fmt in rows:
        fo = fmt.format(so[k]) if so.get(k) is not None else "-"
        fr = fmt.format(sr[k]) if sr.get(k) is not None else "-"
        print(f"{label:34}{fo:>10}{fr:>12}")
    if codes is not None:
        tones = {}
        for c in codes.flatten():
            if c not in (EMPTY, OUTLINE, UNKNOWN):
                tones.setdefault(sp.code_part.get(c), set()).add(c)
        print("tones per part facing south (ours): " + ", ".join(f"{p} {len(t)}" for p, t in tones.items()))
        eyes = sum(1 for c in codes.flatten() if "eye" in sp.code_part.get(c, ""))
        skin = sum(1 for c in codes.flatten() if sp.code_part.get(c) == "skin")
        print(f"face facing south (ours): {eyes} eye pixel(s), {skin} skin pixel(s) "
              f"({'present' if eyes >= 2 and skin >= 10 else 'not readable'})")
    if "S_0" in refs:
        r = refs["S_0"]
        print(f"reference colours facing south: {len({hexrgb(c) for c in r[r[..., 3] > 0]})} "
              f"(its parts are not known)")
    print(f"wrote {p} (local only)")


def cmd_motion(a):
    sp = Sprite(a.name)
    if a.dir not in DIRS:
        raise Refused("direction is N, E, S or W")
    fr = sp.current()
    nw = sp.n_frames - 1
    if nw < 2:
        raise Refused(f"{sp.name} has no walk")
    zoom = 6
    cells = []
    centroids = {}
    for f in range(1, nw + 1):
        k = f"{a.dir}_{f}"
        parts = sp.parts_of(sp.codes(fr[k], k))
        for p in set(parts.flatten()) - {"", "#", "?"}:
            ys, xs = np.nonzero(parts == p)
            centroids.setdefault(p, {})[f] = (xs.mean(), ys.mean(), len(xs))
    print(f"{sp.name} facing {a.dir}: {'pair':8}{'appeared':>9}{'vanished':>9}{'recolour':>9}{'stayed':>8}"
          f"{'changed':>9}")
    shares = []
    for f in range(1, nw + 1):
        g = f % nw + 1
        m = motion_pair(fr[f"{a.dir}_{f}"], fr[f"{a.dir}_{g}"])
        shares.append(m["share"])
        print(f"{'':26}{f}->{g:<5}{m['appeared']:>9}{m['vanished']:>9}{m['recoloured']:>9}{m['stayed']:>8}"
              f"{m['share']:>9.0%}")
        fx, fy, moved = m["masks"]
        pic = np.zeros((64, 64, 4), np.uint8)
        pic[fx & fy] = (120, 120, 120, 255)
        pic[moved] = (230, 200, 40, 255)
        pic[fy & ~fx] = (40, 200, 60, 255)
        pic[fx & ~fy] = (220, 50, 40, 255)
        cells.append(grey_cell(pic, zoom))
    print(f"{'':26}average {np.mean(shares):.0%} (Tibia's outfits: 57 to 63%)")
    for p, c in sorted(centroids.items()):
        if len(c) < nw:
            continue
        steps = [max(abs(c[f % nw + 1][0] - c[f][0]), abs(c[f % nw + 1][1] - c[f][1])) for f in range(1, nw + 1)]
        big = max(steps)
        if big >= 3:
            f = steps.index(big) + 1
            print(f"  {p} jumps {big:.1f} px between frames {f} and {f % nw + 1}")
        elif max(steps) < 0.5 and min(v[2] for v in c.values()) >= 4:
            print(f"  {p} does not move at all")
    img = Image.new("RGB", (len(cells) * (64 * zoom + 6) + 6, 64 * zoom + 30), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    dr.text((6, 6), "grey stayed, green appeared, red vanished, yellow recoloured", fill=(230, 230, 220))
    for i, c in enumerate(cells):
        img.paste(c, (6 + i * (64 * zoom + 6), 24))
        dr.text((10 + i * (64 * zoom + 6), 26), f"{i + 1}->{(i + 1) % nw + 1}", fill=(20, 20, 20))
    p = outdir(sp) / f"motion_{a.dir}.png"
    img.save(p)
    print(f"wrote {p}")


def cmd_sheet(a):
    sp = Sprite(a.name)
    fr = sp.current()
    zoom = 3
    cols = sp.n_frames
    cell = 64 * zoom
    img = Image.new("RGB", (40 + cols * (cell + 6), 30 + 4 * (cell + 6)), (40, 44, 40))
    dr = ImageDraw.Draw(img)
    dr.text((40, 8), f"{sp.name}: stand + walk, {zoom}x, plain grey", fill=(230, 230, 220))
    for r, d in enumerate(SHEET_ROWS):
        y = 26 + r * (cell + 6)
        dr.text((12, y + cell // 2), d, fill=(230, 230, 220))
        for f in range(cols):
            if f"{d}_{f}" in fr:
                img.paste(grey_cell(fr[f"{d}_{f}"], zoom), (40 + f * (cell + 6), y))
    od = outdir(sp)
    img.save(od / f"{sp.name}_sheet.png")
    if cols > 2:
        for d in SHEET_ROWS:
            ims = [grey_cell(fr[f"{d}_{f}"], 4).convert("RGB") for f in range(1, cols) if f"{d}_{f}" in fr]
            ims[0].save(od / f"walk_{d}_4x.gif", save_all=True, append_images=ims[1:], duration=GIF_MS, loop=0)
        loop = []
        for f in range(1, cols):
            row = Image.new("RGB", (4 * (64 * 4 + 6), 64 * 4), (40, 44, 40))
            for i, d in enumerate(SHEET_ROWS):
                row.paste(grey_cell(fr[f"{d}_{f}"], 4), (i * (64 * 4 + 6), 0))
            loop.append(row)
        loop[0].save(od / "walk_all_4x.gif", save_all=True, append_images=loop[1:], duration=GIF_MS, loop=0)
    print(f"wrote {od} ({sp.name}_sheet.png and the 4x walk loops)")


def cmd_palette_add(a):
    sp = Sprite(a.name)
    guard_frozen(sp.name)
    if not a.reason or not a.reason.strip():
        raise Refused("a new colour needs --reason")
    rgb = parse_hex(a.colour)
    if rgb in sp.rgb_codes:
        raise Refused(f"#{hexrgb(rgb)} is already one of {sp.name}'s colours ({sp.rgb_codes[rgb][0]})")
    if a.part and a.part not in sp.ramps:
        raise Refused(f"'{a.part}' is not a part of {sp.name}")
    ex = sp.touch.setdefault("extra", [])
    if len(ex) >= 36:
        raise Refused("36 extra colours already: the colour count must not creep")
    ex.append({"rgb": list(rgb), "reason": a.reason.strip(), "part": a.part})
    sp.save_touch()
    print(f"added #{hexrgb(rgb)} to {sp.name} as +{TONE_CH[len(ex) - 1]} ({a.reason.strip()})")


def book_entries():
    out = []
    if BOOK_DIR.is_dir():
        for d in sorted(BOOK_DIR.iterdir()):
            if (d / "entry.json").exists():
                out.append(json.loads((d / "entry.json").read_text(encoding="utf-8")))
    return out


def cmd_book_add(a):
    if not re.fullmatch(r"[a-z0-9_]+", a.entry):
        raise Refused("an entry name is lower case letters, digits and _")
    if not a.jay or not a.jay.strip():
        raise Refused("the style book only keeps what Jay approved: give his words with --jay")
    if not a.rule or not a.rule.strip():
        raise Refused("give the one-sentence rule the entry teaches with --rule")
    sp = Sprite(a.sprite)
    ids = [int(i) for i in a.edits.split(",")]
    chosen = [e for e in sp.touch["edits"] if e["id"] in ids]
    if len(chosen) != len(ids):
        raise Refused(f"{sp.name} has no edit(s) {a.edits}")
    if a.piece and any(not e.get("anchor") for e in chosen):
        raise Refused("a piece must be anchored to a part (edit --anchor) so it can be placed on another figure")
    keys = parse_frames(sp, a.frames) if a.frames else list(dict.fromkeys(k for e in chosen for k in e["frames"]))
    keys = list(dict.fromkeys([next(k for k in keys if k[0] == d) for d in SHEET_ROWS
                               if any(k[0] == d for k in keys)] or keys))[:4]
    before, _ = sp.compose([e for e in sp.touch["edits"] if e["id"] not in ids])
    after, _ = sp.compose()
    d = BOOK_DIR / a.entry
    if d.exists():
        raise Refused(f"entry '{a.entry}' already exists")
    d.mkdir(parents=True)
    for label, fr in (("before", before), ("after", after)):
        for zoom in (6, 1):
            row = Image.new("RGB", (len(keys) * (64 * zoom + 4), 64 * zoom), BG)
            for i, k in enumerate(keys):
                row.paste(grey_cell(fr[k], zoom), (i * (64 * zoom + 4), 0))
            row.save(d / f"{label}_{zoom}x.png")
    entry = {"entry": a.entry, "date": _dt.date.today().isoformat(), "sprite": sp.name, "frames": keys,
             "rule": a.rule.strip(), "jay": a.jay.strip(), "piece": bool(a.piece),
             "edits": [{k: v for k, v in e.items() if k != "under"} for e in chosen]}
    (d / "entry.json").write_text(json.dumps(entry, indent=1) + "\n", encoding="utf-8")
    if not BOOK_MD.exists():
        BOOK_MD.write_text(BOOK_HEADER, encoding="utf-8")
    with BOOK_MD.open("a", encoding="utf-8") as fh:
        fh.write(f"\n## {a.entry} ({entry['date']}, {sp.name})\n\n- Rule: {entry['rule']}\n"
                 f"- Jay: \"{entry['jay']}\"\n"
                 f"- Pictures: `art/stylebook/{a.entry}/` (before and after, 6x and game size: "
                 f"{', '.join(keys)})\n"
                 f"- {'Approved piece: place it with `bench.py book use ' + a.entry + ' <name>`' if a.piece else 'A lesson, not a piece'}\n")
    print(f"wrote art/stylebook/{a.entry}/ and its entry in art/STYLE_BOOK.md")


BOOK_HEADER = """# The style book

Every art session reads this first (art/workbench/README.md, docs/superpowers/specs/2026-12-06-pixel-workbench-design.md
section 10). Each entry is one choice Jay approved: the rule it teaches, his words, the before and after pictures in
`art/stylebook/<entry>/` (our art only), and the workbench operations that made it (`entry.json`). An entry marked as
an approved piece can be placed on another figure with `python art/workbench/bench.py book use <entry> <name>`.
Only what Jay approved goes here; the pipeline never invents and stamps a piece by itself. When a lesson becomes
automatic (moved into the model, the pixel cleanup or the lint), its entry says where it went.
"""


def cmd_book_list(a):
    es = book_entries()
    if not es:
        print("the style book is empty")
    for e in es:
        print(f"{e['entry']:24} {'piece ' if e['piece'] else 'lesson'} {e['sprite']:12} {e['rule']}  "
              f"(Jay: \"{e['jay']}\")")


def cmd_book_use(a):
    e = next((x for x in book_entries() if x["entry"] == a.entry), None)
    if not e:
        raise Refused(f"no style book entry '{a.entry}'")
    if not e["piece"]:
        raise Refused(f"'{a.entry}' is a lesson, not an approved piece")
    sp = Sprite(a.name)
    guard_frozen(sp.name)
    sp.sync_base()
    sp = Sprite(a.name)
    done = []
    for src in e["edits"]:
        ops = []
        for op in src["ops"]:
            op = dict(op)
            for f in ("c", "from", "to", "fill"):
                if f in op and isinstance(op[f], str) and ":" in op[f] and not op[f].startswith("extra"):
                    part, tone = op[f].split(":")
                    if part not in sp.ramps:
                        raise Refused(f"{sp.name} has no part '{part}' for this piece")
                    if int(tone) >= len(sp.ramps[part]):
                        raise Refused(f"{sp.name}'s {part} has no tone {tone}")
                elif f in op and isinstance(op[f], str) and op[f].startswith("extra"):
                    raise Refused("a piece that uses an extra colour must have it added to this sprite first")
            if op["op"] in ("copy", "mirror"):
                raise Refused("a piece can only hold drawing operations (no copy or mirror)")
            ops.append(op)
        frames = a.frames or ",".join(k for k in src["frames"] if k in sp.keys)
        if not frames:
            raise Refused(f"{sp.name} has none of the frames {src['frames']}; give --frames")
        new = make_edit(sp, frames, ops, f"style book '{a.entry}': {a.note}", src["anchor"], convert=False)
        done.append(new["id"])
        sp = Sprite(a.name)
    print(f"placed '{a.entry}' on {sp.name} as edit(s) {', '.join(map(str, done))}")


# ------------------------------------------------------------------ self-test
def cmd_selftest(a):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bench_selftest import run  # noqa: E402  (art/workbench/bench_selftest.py)
    return run(sys.modules[__name__])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bench.py", description="The pixel workbench (art/workbench/README.md)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def region(p):
        p.add_argument("--region", nargs=4, type=int, metavar=("X", "Y", "W", "H"))
        p.add_argument("--full", action="store_true", help="the whole 64x64 canvas")

    p = sub.add_parser("grid")
    p.add_argument("name"), p.add_argument("frame"), region(p)
    p = sub.add_parser("show")
    p.add_argument("name"), p.add_argument("frame"), region(p), p.add_argument("--out")
    p = sub.add_parser("edit")
    p.add_argument("name")
    p.add_argument("--frames", required=True)
    p.add_argument("--anchor")
    p.add_argument("--from", dest="ref")
    p.add_argument("--ops")
    p.add_argument("--op", action="append")
    p.add_argument("--grid")
    p.add_argument("--note", required=True)
    p = sub.add_parser("smooth")
    p.add_argument("name")
    p.add_argument("--parts", required=True, help="part names, comma separated (body,neck,muscle)")
    p.add_argument("--strength", type=float, required=True, help="0 to 1")
    p.add_argument("--frames", default="all")
    p.add_argument("--gradient", type=float, default=1.5, help="tones the light slope spans across the parts")
    p.add_argument("--light", type=float, nargs=2, metavar=("DX", "DY"), help="direction the light comes from (-1 -1)")
    p.add_argument("--dither", choices=("none", "edges"), default="none")
    p.add_argument("--include-edge", action="store_true", help="also change the figure's edge pixels")
    p.add_argument("--apply", action="store_true", help="store it (otherwise only the preview is written)")
    p.add_argument("--note")
    for c in ("undo", "history", "apply", "sheet"):
        sub.add_parser(c).add_argument("name")
    p = sub.add_parser("lint")
    p.add_argument("name"), p.add_argument("--strict", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("name"), p.add_argument("--ref")
    p = sub.add_parser("motion")
    p.add_argument("name"), p.add_argument("dir")
    p = sub.add_parser("palette")
    ps = p.add_subparsers(dest="pcmd", required=True)
    q = ps.add_parser("add")
    q.add_argument("name"), q.add_argument("colour"), q.add_argument("--reason", required=True)
    q.add_argument("--part")
    p = sub.add_parser("book")
    bs = p.add_subparsers(dest="bcmd", required=True)
    q = bs.add_parser("add")
    q.add_argument("entry"), q.add_argument("--sprite", required=True), q.add_argument("--edits", required=True)
    q.add_argument("--frames"), q.add_argument("--rule", required=True), q.add_argument("--jay", required=True)
    q.add_argument("--piece", action="store_true")
    bs.add_parser("list")
    q = bs.add_parser("use")
    q.add_argument("entry"), q.add_argument("name"), q.add_argument("--note", required=True)
    q.add_argument("--frames")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    fn = {"grid": cmd_grid, "show": cmd_show, "edit": cmd_edit, "undo": cmd_undo, "history": cmd_history,
          "apply": cmd_apply, "lint": cmd_lint, "compare": cmd_compare, "motion": cmd_motion, "sheet": cmd_sheet,
          "selftest": cmd_selftest, "smooth": cmd_smooth}.get(a.cmd)
    if a.cmd == "palette":
        fn = cmd_palette_add
    elif a.cmd == "book":
        fn = {"add": cmd_book_add, "list": cmd_book_list, "use": cmd_book_use}[a.bcmd]
    try:
        return fn(a) or 0
    except Refused as err:
        print(f"REFUSED: {err}")
        return 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
