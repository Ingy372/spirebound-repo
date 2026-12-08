#!/usr/bin/env python3
"""The wild dun Fell Pony drawn as 2D parts, east view, at final size (the lead, 2026-12-08: "draw, then pose").

    python art/puppets/fell_pony/draw.py        writes parts/<part>.png, parts.json and standing_E.png

Round 2 of the drawn frame (the lead: projection, richness, life):
- Projection: Tibia's east view is not a flat elevation. Height leans up and to the left (about 0.3 px left for every
  px of height, measured on its Horse 435 and used by our renders), the far side sits up and to the left of the near
  side, and the back is seen a little from above. Shapes are designed as a side view in FLAT coordinates, then
  rasterized through that lean (4x supersampled, so edges stay clean); far legs and the far ear are set up-left.
- Richness: ramps interpolated to 15 tones; short hair strokes in the coat following the form; mane and tail as
  strands with a pale edge; a pale mealy muzzle that reads at game size; facial planes; dark stockings with a hoof
  highlight.
- Life: a relaxed stand: the near hind leg resting on the toe, the forelegs a step apart, the neck arched, the head a
  little forward, the tail curved.
The coat (barrel, neck, head, near upper legs) is shaded as one surface and the outline drawn on the assembled figure
(no seams between coat parts). Colours are the pony's own ramps (art/pipeline/boss_palettes.py); nothing of Tibia's.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import sys

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent.parent.parent
# --deep: round 5, written beside round 4 to art/puppets/fell_pony_r5/ (the lead, 2026-12-08: a deeper key, as Tibia's
# horses get their depth from a dark body with bright accents: body medians 14-23% brightness, light only on rims)
DEEP = "--deep" in sys.argv
HERE = SRC.parent / "fell_pony_r5" if DEEP else SRC
RAMPS = json.loads((ROOT / "art" / "pipeline" / "palette.json").read_text())["ramps"]["fell_pony"]
OUTLINE = (34, 20, 10)
HAIR_LINE = (14, 10, 8)
LIGHT = np.array([-0.62, -0.78])          # from the upper left (screen x right, y down)
LEAN = 0.30                               # px left per px of height (Tibia's camera)
GROUND = 62                               # the feet stand on this row
SS = 4                                    # supersampling for the leaned shapes
FW = 96                                   # flat drawing width (wider than 64: the lean pulls the top left)
SHIFT_X = 4                               # where the leaned figure lands in the 64 px cell


def tones(name, n=15, dark=0.0):
    """The ramp interpolated to n tones (linear in RGB between the palette's own tones); dark sinks it."""
    r = np.array(RAMPS[name], float)
    out = []
    for x in np.linspace(0, len(r) - 1, n):
        i = int(math.floor(x))
        j = min(i + 1, len(r) - 1)
        out.append(tuple(int(v) for v in r[i] * (1 - (x - i)) + r[j] * (x - i)))
    if dark:
        k = int(round(dark * n))
        out = [out[0]] * k + out[:n - k]
    return out


COAT, HAIR, SOCK, HOOF, MUZ, STRIPE = (tones("body"), tones("mane"), tones("sock_near"), tones("paw_near"),
                                       tones("muzzle"), tones("stripe"))
SOCK = [tuple(min(255, int(c * (1.05 if "--deep" in sys.argv else 1.45))) for c in t) for t in SOCK]   # dark stockings


def wide(colours, n=21, dark=None, light=None):
    """A ramp stretched to a wide value range (Jay, round 3: ours "looks totally flat"; Horse 435 runs from near-white
    highlights to near-black shadows): the palette's tones with a near-black and a near-white anchor added."""
    a = ([dark] if dark else []) + [tuple(c) for c in colours] + ([light] if light else [])
    r = np.array(a, float)
    out = []
    for x in np.linspace(0, len(r) - 1, n):
        i = int(math.floor(x)); j = min(i + 1, len(r) - 1)
        out.append(tuple(int(v) for v in r[i] * (1 - (x - i)) + r[j] * (x - i)))
    return out


COAT = wide(RAMPS["body"], dark=(16, 9, 4), light=(255, 246, 216))
HAIR = wide(RAMPS["mane"], n=15, dark=(5, 4, 3), light=(112, 98, 80))
MUZ = wide(RAMPS["muzzle"], n=15, light=(255, 244, 214))
COAT_FAR = [COAT[0]] * 8 + COAT[:-8]                              # far legs and ear: much darker, clearly behind
SOCK_FAR, HOOF_FAR = SOCK[:1] * 4 + SOCK[:-4], tones("paw_near", dark=0.15)
HAIR_PALE = (196, 178, 142) if DEEP else (136, 120, 98)       # round 5: brighter rims to set the dark body off


# ---------------------------------------------------------------- shapes in flat coordinates, rasterized leaned
class Shape:
    def __init__(self):
        self.im = Image.new("L", (FW * SS, 64 * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        return self

    def ellipse(self, cx, cy, rx, ry):
        self.d.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=255)
        return self

    def line(self, pts, w):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=255, width=int(w * SS), joint="curve")
        for x, y in pts:
            self.d.ellipse(((x - w / 2) * SS, (y - w / 2) * SS, (x + w / 2) * SS, (y + w / 2) * SS), fill=255)
        return self

    def mask(self, dx=0.0, dy=0.0):
        """The leaned 64x64 mask: screen x = flat x - LEAN * (GROUND - y) + SHIFT_X (+ dx, dy for the far side)."""
        flat = np.asarray(self.im) > 127
        ys, xs = (np.mgrid[0:64 * SS, 0:64 * SS] + 0.5) / SS
        fy = ys - dy
        fx = xs - SHIFT_X - dx + LEAN * (GROUND - fy)
        ix = np.clip((fx * SS).astype(int), 0, FW * SS - 1)
        iy = np.clip((fy * SS).astype(int), 0, 64 * SS - 1)
        inside = flat[iy, ix] & (fx >= 0) & (fx < FW) & (fy >= 0) & (fy < 64)
        return inside.reshape(64, SS, 64, SS).mean((1, 3)) >= 0.5


def lean(x, y, dx=0.0, dy=0.0):
    """A flat point's pixel in the cell (for hand-placed marks and pivots)."""
    return int(round(x - LEAN * (GROUND - y) + SHIFT_X + dx)), int(round(y + dy))


def shade(mask, ramp, bias=0.0, flat=0.4, soft=1.0):
    out = np.zeros((64, 64, 4), np.uint8)
    if not mask.any():
        return out
    d = ndimage.distance_transform_edt(mask)
    h = np.sqrt(d / max(d.max(), 1.0)) * soft
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2))
    lit = (-gx * LIGHT[0] - gy * LIGHT[1]) * 2.4
    ys = np.nonzero(mask)[0]
    fall = 1.0 - (np.arange(64)[:, None] - ys.min()) / max(ys.max() - ys.min(), 1)
    v = 0.46 + lit + 0.28 * h + bias + flat * (fall - 0.5)
    idx = np.clip(np.round(v * (len(ramp) - 1)), 0, len(ramp) - 1).astype(int)
    for y, x in zip(*np.nonzero(mask)):
        out[y, x, :3] = ramp[idx[y, x]]
        out[y, x, 3] = 255
    return out


def put(layer, pts, colour):
    for x, y in pts:
        if 0 <= x < 64 and 0 <= y < 64 and layer[y, x, 3]:
            layer[y, x, :3] = colour


PARTS, PIVOTS, LINES = {}, {}, {}
KNEES = []                               # where the near knees and hocks catch the light


def taper(p0, p1, w0, w1):
    """A limb segment from p0 (width w0) to p1 (width w1)."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    ln = max(math.hypot(dx, dy), 1e-6)
    nx, ny = -dy / ln, dx / ln
    return [(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
            (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]
FAR = (-2.0, -2.0)                       # the far side sits up and to the left


# ---------------------------------------------------------------- legs (flat coords; fore knee forward, hind hock back)
def leg(name, top, knee, fetlock, hoof_x, far, hind, tip=False):
    """Upper leg, lower leg (the stocking) and hoof; tip rests the leg on the toe of its hoof, heel raised."""
    dx, dy = FAR if far else (0.0, 0.0)
    coat, sock, hoofr = (COAT_FAR, SOCK_FAR, HOOF_FAR) if far else (COAT, SOCK, HOOF)
    # a muscled forearm or gaskin tapering to the knee or hock (built forms, not even strips)
    # nearly as wide as the neck at the top (Horse 435), tapering to a sturdy knee or hock
    up = Shape().poly(taper(top, knee, 10.4 if hind else 9.2, 5.4)).ellipse(knee[0], knee[1], 3.1, 3.0)
    if hind:
        up.ellipse(top[0] + 0.8, top[1] + 2.8, 5.4, 5.4)               # the gaskin swells under the haunch
    else:
        up.ellipse(top[0] + 0.3, top[1] + 2.2, 4.6, 4.8)               # the forearm's muscle
    if not far:                                                     # the near shoulder and haunch, over the barrel
        if hind:
            up.ellipse(top[0] + 0.5, top[1] - 6.0, 7.0, 8.0)
        else:
            up.ellipse(top[0] - 1.5, top[1] - 6.5, 5.0, 8.6)
        KNEES.append(lean(knee[0] + (1.4 if not hind else -0.6), knee[1] - 0.8))
    PARTS[f"{name}_upper"] = shade(up.mask(dx, dy), coat, bias=-0.04 if far else 0.0, flat=0.3)
    PIVOTS[f"{name}_upper"] = lean(*top, dx, dy)
    lo = Shape().poly(taper(knee, fetlock, 5.0, 4.4)).ellipse(fetlock[0], fetlock[1], 3.0, 2.6)   # a sturdy cannon
    s = shade(lo.mask(dx, dy), sock, bias=0.16 if not far else 0.04, flat=0.5)
    ys = np.nonzero(s[..., 3])[0]
    for y, x in zip(*np.nonzero(s[..., 3])):                        # the stocking blends up into the coat
        if y <= ys.min() + 1:
            s[y, x, :3] = coat[3]
    PARTS[f"{name}_lower"] = s
    PIVOTS[f"{name}_lower"] = lean(*knee, dx, dy)
    fy = fetlock[1]
    # big, clearly shaped hooves: a wall sloping forward and a top plane, with the pony's feathering falling over it
    if tip:
        hm = Shape().poly([(hoof_x - 3.0, fy + 1.4), (hoof_x + 2.0, fy + 1.0), (hoof_x + 4.4, GROUND + 0.6),
                           (hoof_x + 0.4, GROUND + 0.6)])
    else:
        hm = Shape().poly([(hoof_x - 3.2, fy + 1.4), (hoof_x + 2.4, fy + 1.4), (hoof_x + 3.8, GROUND + 0.6),
                           (hoof_x - 3.2, GROUND + 0.6)])
    feather = Shape().poly([(hoof_x - 3.6, fy - 0.6), (hoof_x + 2.8, fy - 0.6), (hoof_x + 3.6, fy + 2.8),
                            (hoof_x + 1.2, fy + 2.2), (hoof_x - 0.4, fy + 3.2), (hoof_x - 2.2, fy + 2.4), (hoof_x - 3.8, fy + 3.0)])
    fm = feather.mask(dx, dy)
    fs = shade(fm, sock, bias=0.10 if not far else 0.0, flat=0.6)
    fy_, fx_ = np.nonzero(fm)
    for y, x in zip(fy_, fx_):                                      # the feathering's pale edge, its strands' tips
        if not fm[min(y + 1, 63), x] and (x % 2 == 0):
            fs[y, x, :3] = HAIR_PALE if not far else SOCK[6]
    s[fm] = fs[fm]
    h = shade(hm.mask(dx, dy), hoofr, bias=0.12, flat=0.6)
    hy, hxs = np.nonzero(h[..., 3])
    for y, x in zip(hy, hxs):                                       # the hoof's top plane and front wall catch the light
        if y == hy.min() or x == hxs[hy == y].max() - 1:
            h[y, x, :3] = hoofr[9] if y == hy.min() else hoofr[11]
    if len(hy):                                                     # a highlight on the hoof's front wall
        i = int(np.argmax(hxs - 2 * hy))
        put(h, [(int(hxs[i]) - 1, int(hy[i]) + 1)], hoofr[11])
    PARTS[f"{name}_hoof"] = h
    PIVOTS[f"{name}_hoof"] = lean(*fetlock, dx, dy)


# the stand: far legs first; the near hind rests on its toe, the forelegs a step apart
if DEEP:                                 # round 5: the far hind stands clear of the near one (each foot reads)
    leg("far_hind", (34, 43), (32, 53), (34.5, 58), 34.5, far=True, hind=True)
else:
    leg("far_hind", (31, 43), (28, 53), (30, 58), 30, far=True, hind=True)
leg("far_fore", (44, 45), (43, 52), (42, 58), 42, far=True, hind=False)
leg("near_hind", (25, 43), (23, 53), (26, 57.5), 27, far=False, hind=True, tip=True)
leg("near_fore", (49, 45), (50, 52), (50, 58), 50, far=False, hind=False)

# barrel: round croup, the back dipping a little to the withers, a deep chest, the belly rising to the flank
barrel = (Shape().ellipse(26, 39, 8.8, 8.6).ellipse(44, 40, 8.6, 9.0)
          .poly([(26, 30.6), (35, 31.6), (44, 31.2), (44, 49), (35, 48.6), (26, 47.6)]).mask())
PARTS["barrel"] = shade(barrel, COAT, flat=0.9)
BARREL = barrel
PIVOTS["barrel"] = lean(35, 40)

# neck: arched, rising steeply from the withers; the throat curving into the jaw
neck = Shape().poly([(37, 38), (40, 30), (44, 24.5), (48.5, 20), (52.5, 17), (56, 18), (57.5, 22), (56, 27), (53, 32),
                     (50.5, 38), (49, 44), (41, 46)]).mask()
PARTS["neck"] = shade(neck, COAT, flat=0.4)
PIVOTS["neck"] = lean(43, 40)

# head: carried a little forward; broad forehead, the face sloping to a mealy muzzle, a round cheek and jaw
_HP = [(51, 19), (54.5, 15), (58.5, 14.5), (61.5, 17.5), (64.5, 23), (66.8, 28.5), (66.8, 33), (64.5, 35.4), (60, 35.4),
       (56.5, 31), (52.5, 27)]
_HP = [(57 + (x - 57) * 1.1, 23 + (y - 23) * 1.1) for x, y in _HP]          # a little bigger: the face needs the room
head = Shape().poly(_HP).ellipse(55.2, 25.4, 4.8, 5.3).mask()
HEAD = head
PARTS["head"] = shade(head, COAT, bias=0.06, flat=0.2)
PIVOTS["head"] = lean(54, 18)
MUZZLE = Shape().ellipse(66.0, 33.0, 2.6, 2.9).mask() & head    # mealy only at the muzzle's tip

for nm, pts, ramp, d in (("far_ear", [(52.5, 17.5), (52.8, 10.5), (55.2, 16)], COAT_FAR, FAR),
                         ("near_ear", [(55, 16.5), (56.4, 9), (58.6, 15.5)], COAT, (0.0, 0.0))):
    e = shade(Shape().poly(pts).mask(*d), ramp, bias=0.04)
    ein = ndimage.binary_erosion(e[..., 3] > 0)
    e[ein, :3] = STRIPE[5]                                          # the dark inside of the ear
    PARTS[nm] = e
    LINES[nm] = tuple(STRIPE[2])
    PIVOTS[nm] = lean(*pts[0], *d)

# the upright brush mane along the crest, poll to withers: tufts of strands with a pale tip and dark partings
crest = [(39.5, 31), (41.5, 28.5), (43.5, 26), (45.5, 23.8), (47.5, 21.7), (49.5, 19.7), (51.5, 18), (53.4, 16.4)]
mane = Shape()
for i, (x, y) in enumerate(crest):
    hgt = 4.2 + (i % 2) * 1.2 + (1.0 if 2 <= i <= 5 else 0.0)
    mane.poly([(x - 1.6, y + 1.2), (x - 2.4, y - hgt + 1.0), (x + 0.4, y - hgt), (x + 2.0, y + 1.2)])
mm = mane.mask()
m = shade(mm, HAIR, bias=0.10, flat=0.2, soft=0.6)
r = np.random.default_rng(3)
for y, x in zip(*np.nonzero(mm)):
    if y and not mm[y - 1, x]:
        put(m, [(x, y), (x, y + 1)], HAIR_PALE)                     # the pale tip of each strand
    elif r.random() < 0.18:
        put(m, [(x, y)], HAIR[2])                                   # a dark parting between strands
PARTS["mane"] = m
LINES["mane"] = HAIR_LINE
PIVOTS["mane"] = lean(46, 26)

fl = Shape().poly([(56.5, 14.2), (59.8, 14.6), (61.6, 18.6), (59.6, 19.8), (57.6, 17.6)]).mask()
f = shade(fl, HAIR, bias=0.12, soft=0.6)
for y, x in zip(*np.nonzero(fl)):
    if not fl[y - 1, x]:
        put(f, [(x, y)], HAIR_PALE)
PARTS["forelock"] = f
LINES["forelock"] = HAIR_LINE
PIVOTS["forelock"] = lean(57.5, 14.5)

# the tail: full, hanging in a curve from the croup to the ground, strands with a pale edge
tailS = Shape().poly([(22, 32.4), (16.4, 33.2), (12.6, 37.6), (11.4, 44.5), (11.8, 51.5), (13.4, 57.4), (16.8, 61.8),
                      (21.2, 61.0), (21.0, 55.5), (21.2, 48.5), (22.4, 41.5), (23.2, 36.0)])
for sx, sy, ex, ey in ((12.0, 50.0, 10.6, 56.5), (14.0, 57.0, 13.2, 62.0), (20.8, 57.0, 22.4, 62.0)):
    tailS.line([(sx, sy), (ex, ey)], 1.2)                           # strands breaking the edge
tail = tailS.mask()
t = shade(tail, HAIR, bias=-0.02, flat=0.25, soft=1.2)
ys, xs = np.nonzero(tail)
for y in range(ys.min(), ys.max() + 1):                             # strands down the lit side, partings in the dark side
    row = np.sort(xs[ys == y])
    if len(row) >= 4:
        put(t, [(row[1], y)], HAIR_PALE if (y // 3) % 2 == 0 else HAIR[11])
        put(t, [(row[len(row) // 2], y)], HAIR[1] if (y // 2) % 2 else HAIR[5])
PARTS["tail"] = t
LINES["tail"] = HAIR_LINE
PIVOTS["tail"] = lean(20, 34)

ORDER = ["far_hind_upper", "far_hind_lower", "far_hind_hoof", "far_fore_upper", "far_fore_lower", "far_fore_hoof",
         "tail", "far_ear", "barrel", "near_hind_upper", "near_hind_lower", "near_hind_hoof", "near_fore_upper",
         "near_fore_lower", "near_fore_hoof", "neck", "mane", "head", "near_ear", "forelock"]
SKIN = {"barrel", "neck", "head", "near_hind_upper", "near_fore_upper"}
SHADOW_EDGES = {("near_fore_upper", "barrel"), ("near_hind_upper", "barrel"), ("head", "neck")}
BUMPS = [(lean(44, 37), 6.0, 0.22), (lean(26, 37), 6.5, 0.24), (lean(55.5, 25), 3.5, 0.16)]
if DEEP:                                 # round 5: the shoulder and haunch stand out as forms with a lit top plane
    BUMPS = [(lean(43, 37), 4.8, 0.30), (lean(26, 35), 5.0, 0.36), (lean(55.5, 25), 3.5, 0.18),
             (lean(25.5, 47), 2.8, 0.30), (lean(49.5, 48), 2.6, 0.26)]   # the near gaskin and forearm catch the light


def coat_field(mask):
    """One light value for the whole coat: a dome over the joined silhouette plus soft rises (shoulder, haunch,
    cheek), lit from the upper left, the underside in shadow."""
    d = ndimage.distance_transform_edt(mask)
    h = np.sqrt(d / max(d.max(), 1.0))
    yy, xx = np.mgrid[0:64, 0:64]
    for (cx, cy), rr, amp in BUMPS:
        h = h + amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rr * rr))
    h = ndimage.gaussian_filter(h, 1.2)
    gy, gx = np.gradient(h)
    lit = (-gx * LIGHT[0] - gy * LIGHT[1]) * 3.0
    ys_ = np.nonzero(mask)[0]
    fall = 1.0 - (yy - ys_.min()) / max(ys_.max() - ys_.min(), 1)
    v = 0.40 + lit + 0.28 * h + 0.34 * (fall - 0.5)
    v[HEAD] -= 0.12                                                  # the head stays in the coat's colour
    # the barrel is a cylinder: lit along the top, falling into deep shadow, darkest just above the belly line, a little
    # bounce light on the very bottom edge
    for x in range(64):
        col = np.nonzero(BARREL[:, x] & mask[:, x])[0]
        if len(col) < 4:
            continue
        t = (np.arange(64) - col.min()) / max(col.max() - col.min(), 1)
        cyl = np.where(t < 0.84, 1.06 - 1.30 * t, -0.03 + 0.9 * (t - 0.84))
        sel = BARREL[:, x] & mask[:, x]
        v[sel, x] = 0.62 * cyl[sel] + 0.38 * v[sel, x]
    return ndimage.gaussian_filter(v, 1.0)                           # tones in clusters, not stipple


def key(value):
    """The coat tone for a light value. Round 5 (DEEP) bends the mid-tones down, so the shadow side, belly and upper legs
    sit in rich dark golden brown and only the brightest light (back line, croup, face, knees) stays pale."""
    n = len(COAT)
    t = float(np.clip(value, 0, 1))
    if DEEP:
        t = t ** 1.9
    return int(np.clip(round(t * (n - 1)), 0, n - 1))


def hair_strokes(canvas, coat, v):
    """Short hair strokes in the coat following the form (along the body, down the neck and legs): a darker stroke
    in the light, a lighter one in the shadow, never on the outline."""
    r = np.random.default_rng(11)
    n = len(COAT)
    inner = ndimage.binary_erosion(coat, iterations=2)
    ys_, xs_ = np.nonzero(inner)
    for i in r.permutation(len(ys_))[: len(ys_) // 28]:
        y, x = ys_[i], xs_[i]
        k = key(v[y, x])
        if k < 3 or k > n - 3:
            continue
        neck_zone = x > lean(40, y)[0] + 6 and y < 38
        dx, dy = ((1, 1) if neck_zone else (-1, 0)) if y < 46 else (0, 1)
        k2 = k - 2 if k > n * 0.55 else k + 2
        for s in range(3 + (i % 2)):                               # strokes: runs of 3 to 4 px along the form
            yy, xx = y + dy * s, x + dx * s
            if 0 <= yy < 64 and 0 <= xx < 64 and inner[yy, xx]:
                canvas[yy, xx, :3] = COAT[k2]


def assemble(parts=None, order=None):
    parts, order = parts or PARTS, order or ORDER
    canvas = np.zeros((64, 64, 4), np.uint8)
    owner = np.full((64, 64), -1)
    for i, name in enumerate(order):
        mk = parts[name][..., 3] > 0
        canvas[mk] = parts[name][mk]
        owner[mk] = i
    skin = np.isin(owner, [i for i, nm in enumerate(order) if nm in SKIN])
    v = coat_field(skin)
    n = len(COAT)
    for y, x in zip(*np.nonzero(skin & ~MUZZLE)):
        canvas[y, x, :3] = COAT[key(v[y, x])]
    mz = shade(MUZZLE, MUZ, bias=0.10 if DEEP else -0.08, flat=0.3)                    # the mealy muzzle, pale enough for game size
    canvas[MUZZLE] = mz[MUZZLE]
    hair_strokes(canvas, skin & ~MUZZLE, v)
    # clean-up: a pixel unlike all eight neighbours inside the coat (a far part peeking through, a stroke gone too dark)
    # takes the colour most of them share
    for y in range(1, 63):
        for x in range(1, 63):
            if not skin[y, x]:
                continue
            nb = [tuple(canvas[y + j, x + i, :3]) for j in (-1, 0, 1) for i in (-1, 0, 1) if (i or j)]
            if all(skin[y + j, x + i] for j in (-1, 0, 1) for i in (-1, 0, 1)) or owner[y, x] < 0:
                pass
            me = tuple(canvas[y, x, :3])
            if me not in nb and abs(int(np.mean(me)) - int(np.mean([np.mean(c) for c in nb]))) > 28:
                vals, cnt = np.unique(np.array(nb), axis=0, return_counts=True)
                canvas[y, x, :3] = vals[cnt.argmax()]
    for y in range(1, 63):                                          # far parts showing through a gap in the coat
        for x in range(1, 63):
            if owner[y, x] >= 0 and order[owner[y, x]] not in SKIN and                     sum(skin[y + j, x + i] for j in (-1, 0, 1) for i in (-1, 0, 1)) >= 7:
                nb = np.array([canvas[y + j, x + i, :3] for j in (-1, 0, 1) for i in (-1, 0, 1) if skin[y + j, x + i]])
                canvas[y, x, :3] = nb[len(nb) // 2]
                owner[y, x] = order.index("barrel")
    marks = [(lean(x, y), COAT[9]) for x, y in ((56, 18.5), (56, 20.5), (58, 20.5), (59, 19.5))]   # the eye socket
    marks += [(lean(x, y), (12, 7, 5)) for x, y in ((57, 19), (57, 20), (58, 20), (56, 20))]          # a clear dark eye
    marks += [(lean(58, 19), (255, 252, 240))]                                                      # its catch-light
    marks += [(lean(x, y), COAT[10]) for x, y in ((55, 23), (56, 23), (55.5, 24), (54.5, 24))]   # the cheek hollow
    marks += [(p, COAT[19]) for p in KNEES]                          # knees and hocks catching the light
    marks += [(lean(x, 18), COAT[4]) for x in (56, 57, 58)]         # the brow over the eye
    marks += [(lean(65.6, 30.6), (22, 13, 8)), (lean(64.8, 30.6), MUZ[5])]    # nostril
    marks += [(lean(x, 34.4), (70, 40, 20)) for x in (61, 62, 63)]  # mouth line
    marks += [(lean(x, 29), COAT[4]) for x in (55.5, 56.5, 57.5)]   # the cheek's lower edge
    marks += [(lean(x, 16.8 + (x - 57) * 0.62), COAT[16]) for x in (57, 58, 59, 60, 61, 62, 63)]   # forehead and nose bridge
    marks += [(lean(x, 15.6), COAT[17]) for x in (55, 56)]          # the brightest light, on the forehead
    for (x, y), c in marks:
        if 0 <= x < 64 and 0 <= y < 64 and canvas[y, x, 3]:
            canvas[y, x, :3] = c
    # the dun's spine stripe and the lit top of the back (seen a little from above)
    bi = order.index("barrel")
    for x in range(64):
        col = np.nonzero(owner[:, x] == bi)[0]
        if len(col) > 4 and col.min() < 40 and (col.min() == 0 or owner[col.min() - 1, x] < 0):   # the back's top only
            canvas[col[1], x, :3] = STRIPE[11]
            canvas[col[2], x, :3] = COAT[20]
    mark_px = {p for p, _ in marks} | set(KNEES)
    glints = {lean(58, 19)} | set(KNEES)
    for _ in range(3):                                              # no lone pixels anywhere (glints excepted)
        for y in range(1, 63):
            for x in range(1, 63):
                if owner[y, x] < 0 or (x, y) in glints:
                    continue
                me = tuple(canvas[y, x, :3])
                nb4 = [tuple(canvas[y + j, x + i, :3]) for j, i in ((0, 1), (1, 0), (0, -1), (-1, 0))
                       if owner[y + j, x + i] == owner[y, x]]
                if len(nb4) == 4 and me not in nb4:
                    vals, cnt = np.unique(np.array(nb4), axis=0, return_counts=True)
                    canvas[y, x, :3] = vals[cnt.argmax()]
    FINISHED.update(canvas=canvas.copy(), owner=owner.copy(), v=v, order=list(order))
    # the outline: on the silhouette, and where a front part meets a different part behind it (none inside the coat)
    out = canvas.copy()
    for y in range(64):
        for x in range(64):
            o = owner[y, x]
            if o < 0:
                continue
            me = order[o]
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy, xx = y + dy, x + dx
                other = owner[yy, xx] if 0 <= yy < 64 and 0 <= xx < 64 else -1
                if other == o:
                    continue
                if other < 0 or (other < o and not (me in SKIN and order[other] in SKIN)):
                    out[y, x, :3] = LINES.get(me, OUTLINE)
                    break
                # overlap inside the coat: where the near shoulder, haunch, neck or jaw lies over the part behind, a
                # shadow edge on its lower and rear side (not a line all round)
                if other < o and (me, order[other]) in SHADOW_EDGES and (dy, dx) in ((1, 0), (0, -1)):
                    out[y, x, :3] = COAT[3 if DEEP else 6]
                    SHADOW_PX.setdefault(me, []).append((y, x))
                    break
    return out


FINISHED = {}
SHADOW_PX = {}          # the soft shadow edges, per front part (baked into it so the rig's poses keep them)


def bake():
    """Carry the finish done on the assembled figure (the coat shaded as one surface, hair strokes, the muzzle, the face
    marks, the spine stripe, clean-up) back into the part images, so the puppet rig's posed frames keep it: each
    visible pixel takes its finished colour; a coat pixel hidden under another part takes the coat's light at that
    spot, so it matches if a pose uncovers it."""
    canvas, owner, v, order = FINISHED["canvas"], FINISHED["owner"], FINISHED["v"], FINISHED["order"]
    n = len(COAT)
    for i, name in enumerate(order):
        layer = PARTS[name]
        m = layer[..., 3] > 0
        if name in SKIN:
            for y, x in zip(*np.nonzero(m)):
                layer[y, x, :3] = COAT[key(v[y, x])]
        vis = m & (owner == i)
        layer[vis, :3] = canvas[vis, :3]
        for y, x in SHADOW_PX.get(name, []):
            layer[y, x, :3] = COAT[3 if DEEP else 6]


if __name__ == "__main__":
    (HERE / "parts").mkdir(parents=True, exist_ok=True)
    for old in (HERE / "parts").glob("*.png"):
        old.unlink()
    standing = assemble()
    bake()
    meta = {"view": "E", "cell": 64, "lean": LEAN, "order": ORDER, "parts": {}}
    for name in ORDER:
        layer = PARTS[name]
        ys, xs = np.nonzero(layer[..., 3])
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        Image.fromarray(layer[y0:y1, x0:x1]).save(HERE / "parts" / f"{name}.png")
        meta["parts"][name] = {"file": f"parts/{name}.png", "at": [x0, y0], "pivot": list(PIVOTS[name])}
    Image.fromarray(standing).save(HERE / "standing_E.png")
    (HERE / "parts.json").write_text(json.dumps(meta, indent=1) + "\n")
    print("wrote", len(ORDER), "parts, parts.json and standing_E.png")
