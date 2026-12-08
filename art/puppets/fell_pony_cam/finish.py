#!/usr/bin/env python3
"""The Fell Pony's hand finish on the accepted silhouette (the lead, 2026-12-08: "draw it, do not derive it").

    python art/puppets/fell_pony_cam/finish.py     writes standing_E.png, parts/<part>.png and parts.json here

The camera and silhouette come from the posed underlay (art/models/fell_pony_cam.py: 84% of Horse 435's silhouette
covered in Tibia's camera). Every part is DRAWN here at final size, with coordinates read off that underlay (64 px
cell, the frame placed where Tibia places its horse): nothing is cut from the render's part pass any more, because the
automatic split mixed the legs up and the derived finish came out muddy.

The finish (round 5's level of drawing on this silhouette):
- coat in four broad tone areas with clean edges (lit back and croup, mid flank, shadow, dark belly and far side),
  plus a few short hair strokes; small highlights on forehead, knees and hocks;
- head the largest clear shape at the top right: light forehead and nose bridge, mid cheek, shadowed under-jaw (coat
  colour, not a dark mass), a dark eye with a catch-light, a pale mealy muzzle tip with a nostril and mouth line, two
  ears dark inside;
- an upright brush mane breaking the top outline along the crest, dark with pale tips, and separate tufts falling on
  the near side of the neck; a forelock between the ears;
- each leg one clean tapering form with a single shadow side, joints as small highlights, pale-edged feathering over
  big hooves with a lit top plane; the near foreleg lifted: knee up, cannon hanging, hoof clear of the ground;
- a full tail to the hocks with pale strands on the lit side;
- a dark outline on the assembled figure, none between parts of the coat.
Colours are the pony's own ramps; nothing of Tibia's is used.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
RAMPS = json.loads((ROOT / "art" / "pipeline" / "palette.json").read_text())["ramps"]["fell_pony"]
SS = 4


def wide(colours, n, dark=None, light=None):
    a = ([dark] if dark else []) + [tuple(c) for c in colours] + ([light] if light else [])
    r = np.array(a, float)
    out = []
    for x in np.linspace(0, len(r) - 1, n):
        i = int(math.floor(x)); j = min(i + 1, len(r) - 1)
        out.append(tuple(int(v) for v in r[i] * (1 - (x - i)) + r[j] * (x - i)))
    return out


COAT = wide(RAMPS["body"], 32, dark=(16, 9, 4), light=(255, 246, 216))
HAIR = wide(RAMPS["mane"], 16, dark=(5, 4, 3), light=(96, 84, 68))
PALE = (200, 182, 146)                   # pale hair tips and feathering edges
SOCK = wide(RAMPS["sock_near"], 12)
HOOF = wide(RAMPS["paw_near"], 12, light=(118, 106, 96))
MUZ = wide(RAMPS["muzzle"], 12, light=(255, 244, 214))
OUTLINE, HAIR_LINE, EAR_IN = (34, 20, 10), (14, 10, 8), (60, 40, 22)
# the coat's four broad areas (indexes into COAT) and its highlight
LIT, MID, SHADE, DEEP, HIGH = 21, 13, 8, 4, 28   # round 5's deeper key: a dark golden body, bright accents
FAR_SHIFT = 5                            # far legs: this many tones darker throughout


class Mask:
    def __init__(self):
        self.im = Image.new("L", (64 * SS, 64 * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=255); return self

    def ellipse(self, cx, cy, rx, ry):
        self.d.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=255); return self

    def get(self):
        return np.asarray(self.im).reshape(64, SS, 64, SS).mean((1, 3)) >= 127.5


def taper(p0, p1, w0, w1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    ln = max(math.hypot(dx, dy), 1e-6)
    nx, ny = -dy / ln, dx / ln
    return [(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
            (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]


def leg_mask(pts, widths):
    """One clean tapering leg through its joints (no bumps where segments meet: round joints of the same width)."""
    m = Mask()
    for (a, b), (wa, wb) in zip(zip(pts, pts[1:]), zip(widths, widths[1:])):
        m.poly(taper(a, b, wa, wb))
    for (x, y), w in zip(pts[1:-1], widths[1:-1]):
        m.ellipse(x, y, w / 2, w / 2)
    return m.get()


# ---------------------------------------------------------------- shapes (64 px cell coordinates, from the underlay)
SHAPES = {}
SHAPES["barrel"] = (Mask().ellipse(23, 40.5, 7.5, 7.8).ellipse(40, 41, 8.5, 8.0)
                    .poly([(22, 33), (31, 33.6), (40, 33), (46, 36), (46, 47), (31, 48.6), (22, 48)]).get())
SHAPES["neck"] = Mask().poly([(37, 35), (39, 29.5), (42.5, 25), (46.5, 21.6), (50, 21), (51.5, 25), (52, 30),
                               (52.5, 35), (51.5, 41), (48, 46), (41, 45)]).get()
# The head study (Horse 435, east, standing): a compact wedge seen from above and in front, pointing steeply down
# (the nose line about 65 degrees from level), about 9 px wide and 17 tall, its length along the face about twice the
# neck's width; a broad forehead (about 5 px) tapering to a narrower muzzle (about 4); the eye high and well back at
# the head's rear edge; one tall ear standing up with the far ear's tip behind it. Ours keeps that construction about
# 10% bigger (the pony's big head): about 10 px wide and 18 tall.
SHAPES["head"] = (Mask().poly([(50.6, 21.0), (53.0, 18.6), (56.6, 18.4), (58.8, 21.0), (60.6, 25.0), (61.8, 29.4),
                               (62.0, 33.0), (60.8, 36.2), (58.0, 37.0), (55.2, 36.2), (53.4, 33.6), (51.4, 29.0)])
                   .ellipse(53.4, 26.0, 2.8, 4.6).get())
# ears a pixel taller and wider at the base (Jay, 2026-12-08: "its ears can be slightly bigger"), still pricked
# Jay, 2026-12-08: "ears are too skinny. compar them, tibias are a lot wider". Horse 435's near ear (16x): 5 px tall
# above the mane, 5 px wide at the base, 3 through the middle, 1 at the tip, a 2 px dark opening; a leaf, its front
# edge upright and its back edge curving. Ours at the pony's scale: 7 tall, 6 at the base, 4-5 through the middle.
SHAPES["near_ear"] = Mask().poly([(50.0, 20.8), (50.4, 17.4), (51.4, 14.6), (52.8, 12.6), (54.0, 13.0), (55.0, 15.4),
                                  (55.8, 18.4), (56.2, 20.4)]).get()   # tall, standing up
SHAPES["far_ear"] = Mask().poly([(55.0, 20.4), (55.4, 17.6), (56.4, 15.2), (57.6, 13.8), (58.6, 14.4), (59.4, 16.8),
                                 (60.0, 20.4)]).get()    # its tip behind
SHAPES["tail"] = Mask().poly([(19.5, 34.5), (15.6, 35.4), (13.0, 39.5), (12.0, 46), (12.4, 52.5), (14.0, 57.5),
                              (17.0, 60.6), (20.2, 59.4), (19.6, 53), (19.4, 46), (20.4, 40.5), (21.6, 36.5)]).get()
# legs: ON THE UNDERLAY'S OWN POSITIONS (the lead, after the legs fell back to plumb posts on one ground line: "put
# each hoof exactly where the underlay's hoof is ... each joint where the underlay's joint is"). Each leg's upper, lower
# and hoof footprints come from the posed underlay's part pass, assigned to legs by hand from its components (the
# renderer's near/far labels are unreliable on the lifted leg), then cleaned into one smooth form in place.
def underlay_legs():
    import importlib.util
    import sys as _s
    argv, _s.argv = _s.argv, ["x"]
    spec = importlib.util.spec_from_file_location("cam_draw", HERE / "draw.py")
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    _s.argv = argv
    P, k = d.PART, d.k
    has = lambda *n: np.isin(P, [k[x] for x in n if x in k])
    yy, xx = np.mgrid[0:64, 0:64]
    up_all = has("leg_near", "leg_far", "muscle")
    lo_all = has("sock_mid", "sock_near", "sock_far", "bar")
    paw = has("paw_near", "paw_far")
    fore, hind = xx >= 40, xx < 40
    # forelegs (the lead, after the lifted foreleg tangled with the far one: plant it a step forward): the near fore
    # planted ahead, the far fore set in under the chest behind it, each from its own labelled parts
    far_f = has("leg_far", "sock_far") & fore & (yy >= 38)
    legs = {
        "near_fore": (has("leg_near") & fore & (yy >= 45), has("sock_mid", "sock_near", "paw_near") & fore, False),
        "far_fore": (far_f & (yy < 52), far_f & (yy >= 52), False),
        "near_hind": (up_all & hind & (xx <= 28), lo_all & hind & (xx <= 28), False),
        "far_hind": (up_all & hind & (xx > 28) & (yy >= 50), lo_all & hind & (xx > 28), False),
    }
    out = {}
    for nm, (up, lo, lifted) in legs.items():
        clean = lambda m: ndimage.binary_closing(m, iterations=1) & ndimage.binary_dilation(m, iterations=1)
        up = clean(up)
        lo = clean(lo) & ~up
        if nm == "far_fore":
            hoof = has("paw_far") & fore & (yy >= 56)
        elif nm == "near_fore":
            hoof = has("paw_near") & fore
            if hoof.sum() < 6:                                    # mostly hidden in the pass: the lowest rows too
                ly = np.nonzero(lo)[0]
                hoof = hoof | (lo & (yy >= ly.max() - 2))
        elif nm == "far_hind":
            hoof = paw & hind & (xx > 28)
        elif nm == "near_hind":                                   # its hoof hides in the pass: the lowest rows
            hoof = lo & (yy >= 60)
        else:                                                     # the lifted hoof: the bottom of the hanging cannon
            ly = np.nonzero(lo)[0]
            hoof = lo & (yy >= (ly.max() - 1 if len(ly) else 99))
        lo = lo & ~hoof
        out[nm] = (up, lo, hoof, lifted)
    return out


ULEGS = underlay_legs()
# The leg study (Horse 435, east, standing): wide upper legs (gaskin about 10-12 px, forearm about 8-10) tapering
# smoothly to a knee or hock of about 4-5 px, short cannons of about 3-4 px, big hooves of about 5-6 px with pale
# feathering round the top; the lifted foreleg tucked at the chest with the knee up and a pale-feathered hoof. Ours
# keeps those widths (a pony's legs are about 8% stockier and a little shorter: same widths over shorter segments) on
# the underlay's own hoof and joint positions (the camera is right; the forms between the points were wrong).
# leg: (top, knee or hock, fetlock, hoof centre), (width at top, joint, fetlock), hoof width, lifted
HAND_LEGS = {
    "near_hind": ((24.6, 46.6), (22.9, 56.2), (25.0, 58.6), (25.3, 60.4), (11.0, 6.0, 4.8), 6.4, False),
    "far_hind": ((32.2, 48.6), (31.8, 54.4), (33.4, 57.8), (33.9, 59.5), (8.6, 5.4, 4.4), 5.8, False),
    # the forelegs planted (the lead: the lifted near fore and the far fore made one knot under the chest): the near
    # fore a step ahead, the far fore in under the chest behind it, background between them
    "near_fore": ((49.4, 46.0), (52.8, 57.2), (55.6, 59.2), (58.6, 60.6), (8.2, 5.0, 4.6), 6.2, False),
    "far_fore": ((48.0, 45.0), (44.2, 53.2), (45.6, 56.6), (47.9, 58.8), (7.0, 5.0, 4.0), 5.4, False),
}
LEGS = {}
# Jay, 2026-12-08: "the legs are choppy and broken. its not a complete leg all the way down". Each leg is now ONE
# shape: a single taper from the body through the joint and fetlock flaring into the feathering and hoof, so its outline
# runs unbroken down both sides; the pieces (upper, lower, hoof) are cut from it only for the parts files.
_yy, _xx = np.mgrid[0:64, 0:64]
for _nm, (top, joint, fet, hoof_c, (w0, w1, w2), hw, lifted) in HAND_LEGS.items():
    hx, hy = hoof_c
    hb = hy + 2.4
    full = leg_mask([top, joint, fet, (hx - 0.2, hy - 0.6)], [w0, w1 + 0.6, w2, hw])
    full |= Mask().poly([(hx - hw / 2, hy - 1.0), (hx + hw / 2, hy - 1.0), (hx + hw / 2 + 0.5, hb),
                         (hx - hw / 2 - 0.3, hb)]).get()
    full = ndimage.binary_closing(full, iterations=1) | full
    hoof = full & (_yy >= int(round(hy - 0.6)))
    up = full & (_yy < int(round(joint[1])))
    lo = full & ~up & ~hoof
    SHAPES[f"{_nm}_upper"], SHAPES[f"{_nm}_lower"], SHAPES[f"{_nm}_hoof"] = up, lo, hoof
    LEGS[_nm] = (lifted,)
# no background pinholes between overlapping legs (the lead: "every pixel between body and ground on the leg's line is
# leg"): small enclosed holes between the two forelegs, or the two hind legs, go to the leg behind
for _pair in (("far_fore", "near_fore"), ("far_hind", "near_hind")):
    _u = SHAPES["barrel"].copy()                                       # the belly closes holes from above
    for _l in _pair:
        _u |= SHAPES[f"{_l}_upper"] | SHAPES[f"{_l}_lower"] | SHAPES[f"{_l}_hoof"]
    _holes, _n = ndimage.label(ndimage.binary_fill_holes(_u) & ~_u)
    for _i in range(1, _n + 1):
        if (_holes == _i).sum() <= 6:
            _h = _holes == _i
            _part = "upper" if np.nonzero(_h)[0].mean() < HAND_LEGS[_pair[0]][1][1] else "lower"
            SHAPES[f"{_pair[0]}_{_part}"] |= _h


def joints(up, lo, hoof):
    """(hoof centre, knee/hock centre) of a leg: the joint is where the upper leg meets the lower."""
    hy, hx = np.nonzero(hoof)
    touch = up & ndimage.binary_dilation(lo)
    jy, jx = np.nonzero(touch)
    h = (round(float(hx.mean()), 1), round(float(hy.mean()), 1)) if len(hy) else None
    j = (round(float(jx.mean()), 1), round(float(jy.mean()), 1)) if len(jy) else None
    return h, j


# the mane: an upright brush along the crest (breaking the top outline) and tufts falling on the near side
# Jay, 2026-12-08: "the mane isnt comeplete and makes the horses head look a little funny": it now runs unbroken from
# the withers over the whole crest to the poll between the ears, where the forelock falls onto the forehead, and hangs
# down the near side of the neck, framing the head as Horse 435's mane does (ours a dark brush with pale tips)
CREST = [(34.4, 32.8), (36.4, 31.6), (38.6, 30.2), (40.4, 27.8), (42.2, 25.8), (44.2, 24.0), (46.2, 22.4),
         (48.2, 21.2), (50.0, 19.8), (51.6, 18.8)]
mane = Mask()
for i, (x, y) in enumerate(CREST):
    h = 3.6 + (i % 2) * 1.4 + (0.8 if 3 <= i <= 6 else 0) - (1.2 if i < 2 else 0) - (0.6 if i >= 8 else 0)
    mane.poly([(x - 1.4, y + 1.4), (x - 2.2, y - h), (x + 0.4, y - h - 0.6), (x + 1.8, y + 1.4)])
for x, y, l in ((37.4, 32.4, 3.0), (40.6, 30.6, 4.0), (43.4, 28.0, 4.6), (46.2, 25.6, 4.2),
                (49.0, 22.8, 3.8)):                                         # near-side tufts down the neck
    mane.poly([(x - 1.0, y), (x + 1.2, y), (x + 0.6, y + l), (x - 0.4, y + l + 0.6)])
SHAPES["mane"] = mane.get()
SHAPES["forelock"] = Mask().poly([(52.8, 17.4), (55.0, 16.8), (56.6, 18.6), (57.4, 22.4), (56.0, 23.4),
                                   (54.8, 21.4), (53.6, 21.8)]).get()       # falling onto the forehead

ORDER = ["far_hind_upper", "far_hind_lower", "far_hind_hoof", "far_fore_upper", "far_fore_lower", "far_fore_hoof",
         "far_ear", "tail", "barrel", "near_hind_upper", "near_hind_lower", "near_hind_hoof", "neck",
         "near_fore_upper", "near_fore_lower", "near_fore_hoof", "mane", "head", "near_ear", "forelock"]
BODY_FROZEN = ("barrel", "neck", "head", "tail", "mane", "forelock")   # frozen from 5a37f869 (Jay: "mane looks good. eyes look good")
SKIN = {"barrel", "neck", "head", "near_hind_upper", "near_fore_upper"}
LINE = {"mane": HAIR_LINE, "forelock": HAIR_LINE, "tail": HAIR_LINE}


# ---------------------------------------------------------------- the coat: four broad areas with clean edges
def coat_zones(skin):
    """Light over the joined coat: lit along the top (the back seen from above), falling to a dark belly, the near
    shoulder and haunch rounded. Smoothed, then cut into four areas, so every edge is a clean cluster edge."""
    yy, xx = np.mgrid[0:64, 0:64]
    d = ndimage.distance_transform_edt(skin)
    dome = np.sqrt(d / max(d.max(), 1.0))
    top = np.zeros((64, 64))
    for x in range(64):
        col = np.nonzero(skin[:, x])[0]
        if len(col):
            top[:, x] = (yy[:, x] - col.min()) / max(col.max() - col.min(), 1)
    v = 0.95 - 1.05 * top + 0.35 * dome
    for cx, cy, r, a in ((42, 38, 5.0, 0.20), (24, 38, 5.5, 0.22), (52, 27, 3.5, 0.18)):   # shoulder, haunch, cheek
        v += a * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))
    v = ndimage.gaussian_filter(v, 1.6)
    zone = np.full((64, 64), DEEP)
    zone[v > 0.40] = SHADE
    zone[v > 0.62] = MID
    zone[v > 0.88] = LIT                                               # only the back line, croup and crest stay bright
    zone = ndimage.median_filter(zone, size=3)                         # no lone pixels at the area edges
    return zone, v


def draw():
    canvas = np.zeros((64, 64, 4), np.uint8)
    owner = np.full((64, 64), -1)
    for i, nm in enumerate(ORDER):
        m = SHAPES[nm]
        canvas[m, 3] = 255
        owner[m] = i
    skin = np.isin(owner, [ORDER.index(n) for n in SKIN])
    zone, v = coat_zones(skin)
    for y, x in zip(*np.nonzero(skin)):
        canvas[y, x, :3] = COAT[zone[y, x]]
    # short hair strokes: runs of 3 pixels along the form in the next area's tone, sparse and inside an area
    r = np.random.default_rng(7)
    inner = ndimage.binary_erosion(skin, iterations=2)
    ys, xs = np.nonzero(inner)
    for i in r.permutation(len(ys))[: len(ys) // 30]:
        y, x = ys[i], xs[i]
        z = zone[y, x]
        dark = {LIT: MID + 3, MID: SHADE + 3, SHADE: DEEP + 2, DEEP: DEEP}[z]
        dx, dy = (-1, 0) if owner[y, x] == ORDER.index("barrel") else (1, 1)
        run = [(y + dy * s, x + dx * s) for s in range(3)]
        if all(0 <= a < 64 and 0 <= b < 64 and inner[a, b] and zone[a, b] == z for a, b in run):
            for a, b in run:
                canvas[a, b, :3] = COAT[dark]
    # legs: one clean form each on the underlay's positions, a single shadow side (away from the light), a small
    # highlight at the knee or hock, pale-edged feathering over a hoof with a lit top plane
    # legs (the lead after Jay's "choppy and broken"): shading runs the length of each leg (a lit edge, a mid, a shadow
    # edge); the stocking is a colour change inside the one shape with a soft edge of three tone steps and no dither;
    # the feathering widens the bottom and overlaps the hoof's top; the joint shows as a small highlight, never a break
    for nm, (lifted,) in LEGS.items():
        far = nm.startswith("far")
        _t, joint, _f, (hx, hy), _w, _hw, _l = HAND_LEGS[nm]
        jy0 = joint[1]
        mine = np.isin(owner, [ORDER.index(f"{nm}_{p}") for p in ("upper", "lower", "hoof")])
        shape = SHAPES[f"{nm}_upper"] | SHAPES[f"{nm}_lower"] | SHAPES[f"{nm}_hoof"]
        ys, xs = np.nonzero(mine)
        hoof_top = int(round(hy - 0.6))
        for y, x in zip(ys, xs):
            row = np.nonzero(shape[y])[0]
            x0, x1 = row.min(), row.max()
            t = (x - x0) / max(x1 - x0, 1)
            band = 0 if t < 0.34 else (1 if t < 0.8 else 2)            # lit edge, mid, shadow edge
            coat = [COAT[LIT - 1], COAT[MID], COAT[SHADE]] if not far else [COAT[MID - 1], COAT[SHADE + 1], COAT[DEEP + 1]]
            sock = [SOCK[9], SOCK[6], SOCK[3]] if not far else [SOCK[7], SOCK[4], SOCK[2]]
            k = min(max((y - (jy0 - 1.5)) / 3.0, 0.0), 1.0)              # 0 above the joint, 1 below: three steps
            k = round(k * 3) / 3
            c = tuple(int(a * (1 - k) + b * k) for a, b in zip(coat[band], sock[band]))
            if y >= hoof_top:                                          # the hoof: lit top plane, dark sole
                c = HOOF[(9 if band == 0 else 6 if band == 1 else 3) - (3 if far else 0)] if y < hoof_top + 2 else HOOF[2 if far else 3]
            elif y >= hoof_top - 2:                                    # the feathering over it, pale on the lit edge
                fp = PALE if not far else SOCK[10]
                c = fp if band == 0 else (tuple(int(a * 0.55 + b * 0.45) for a, b in zip(fp, sock[1])) if band == 1 else sock[1])
            canvas[y, x, :3] = c
        jr = int(round(jy0))                                            # the knee or hock: a small highlight
        row = np.nonzero(shape[jr])[0] if 0 <= jr < 64 else []
        if len(row) >= 3 and owner[jr, row.min() + 1] in [ORDER.index(f"{nm}_{p}") for p in ("upper", "lower")]:
            canvas[jr, row.min() + 1, :3] = SOCK[11] if not far else SOCK[9]
    # head (the study's construction): the forehead's top plane lit, the face plane down the front a step lighter
    # than the cheek, the cheek behind the eye mid, the jaw and throat in shadow (coat colour, never a dark mass)
    hm = owner == ORDER.index("head")
    for y, x in zip(*np.nonzero(hm)):
        if y <= 21:
            c = LIT + 3                                              # the forehead's top plane, seen from above
        elif x >= 57.5 - (y - 22) * 0.12 and y <= 31:
            c = LIT                                                  # the face plane, down the front to the muzzle
        elif y >= 31 and x <= 57:
            c = SHADE                                                # the jaw's underside
        else:
            c = MID + 2                                              # the cheek
        canvas[y, x, :3] = COAT[c]
    for x, y in ((55, 19), (56, 19), (57, 20), (58, 21), (59, 23), (60, 25), (60, 27), (61, 29)):   # the bright nose line
        if hm[y, x]:
            canvas[y, x, :3] = COAT[HIGH]
    muz = Mask().ellipse(59.4, 34.2, 2.6, 2.6).get() & hm            # the pale mealy muzzle, narrower than the forehead
    for y, x in zip(*np.nonzero(muz)):
        canvas[y, x, :3] = MUZ[9 if y < 34 else 7]
    for x, y, c in ((61, 33, (22, 13, 8)), (57, 36, (70, 40, 20)), (58, 36, (70, 40, 20))):  # nostril, mouth line
        if owner[y, x] >= 0:
            canvas[y, x, :3] = c
    for x, y in ((53, 24), (54, 24), (53, 25), (54, 25)):            # the eye, high and well back
        canvas[y, x, :3] = (14, 8, 5)
    canvas[24, 54, :3] = (255, 252, 240)                             # its catch-light
    for x, y in ((52, 23), (53, 23), (54, 23), (55, 23)):            # the brow ridge over it
        if hm[y, x]:
            canvas[y, x, :3] = COAT[SHADE + 2]
    for nm in ("near_ear", "far_ear"):                               # ears: coat outside, dark inside
        m = owner == ORDER.index(nm)
        inner = ndimage.binary_erosion(m)
        canvas[m & ~inner, :3] = COAT[MID if nm == "near_ear" else SHADE]
        # the ear's back in coat colour, lit on the left; the opening a dark wedge on the right half, deepest low down
        canvas[inner, :3] = COAT[LIT if nm == "near_ear" else MID]
        ys_ = np.nonzero(m)[0]
        top_ = ys_.min()
        for y in sorted(set(np.nonzero(inner)[0])):
            xs_ = np.nonzero(inner[y])[0]
            if y < top_ + 2 or len(xs_) < 2:
                continue
            k = 1 if len(xs_) < 4 else 2
            for x in xs_[-k:]:
                canvas[y, x, :3] = EAR_IN if y > top_ + 3 else COAT[SHADE]
    # mane and forelock: dark tufts with pale tips; tail: dark with pale strands on its lit (left) side
    for nm in ("mane", "forelock", "tail"):
        m = owner == ORDER.index(nm)
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            canvas[y, x, :3] = HAIR[11 if x < np.median(xs[ys == y]) else 7]
        if nm == "tail":
            for y in range(ys.min(), ys.max() + 1):
                row = np.sort(xs[ys == y])
                if len(row) >= 3:
                    canvas[y, row[1], :3] = PALE if (y // 3) % 3 != 2 else HAIR[11]
                    if len(row) >= 5 and (y // 2) % 2 == 0:
                        canvas[y, row[3], :3] = HAIR[10]
        else:
            for y, x in zip(ys, xs):
                if y > 0 and not m[y - 1, x]:
                    canvas[y, x, :3] = PALE                          # the pale tip of each tuft
                    if y + 1 < 64 and m[y + 1, x]:
                        canvas[y + 1, x, :3] = HAIR[14]
            if nm == "mane":                                          # dark partings between the tufts
                for x0, y0 in CREST:
                    for k in range(3):
                        px, py = int(round(x0 + 1.6)), int(round(y0 - k))
                        if 0 <= py < 64 and m[py, px] and canvas[py, px, 0] != PALE[0]:
                            canvas[py, px, :3] = HAIR[3]
    # the body is frozen as Jay accepted it (the lead, 2026-12-08: "freeze the barrel, back, croup, tail and mane exactly
    # as they are"; then the head too): body_frozen.png holds those parts' pixels from commit 5a37f869. Wherever a body
    # part still owns a pixel it had then, its accepted colour goes back (the legs' changes would otherwise reshuffle the
    # random hair strokes); only pixels the body newly owns (where the lifted foreleg was) are drawn fresh.
    frozen = np.asarray(Image.open(HERE / "body_frozen.png").convert("RGBA"))
    body_now = np.isin(owner, [ORDER.index(n) for n in BODY_FROZEN])
    back = body_now & (frozen[..., 3] > 0)
    canvas[back, :3] = frozen[back, :3]
    # the outline: on the silhouette, and where a front part meets a different part behind it (none inside the coat)
    out = canvas.copy()
    for y in range(64):
        for x in range(64):
            o = owner[y, x]
            if o < 0:
                continue
            me = ORDER[o]
            if tuple(canvas[y, x, :3]) == PALE:                       # pale hair tips break the outline (as Tibia's mane)
                continue
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy, xx = y + dy, x + dx
                other = owner[yy, xx] if 0 <= yy < 64 and 0 <= xx < 64 else -1
                if other == o:
                    continue
                same_leg = other >= 0 and me.rsplit('_', 1)[0] == ORDER[other].rsplit('_', 1)[0] and me.split('_')[0] in ('near', 'far') and 'ear' not in me
                if other < 0 or (other < o and not same_leg and not (me in SKIN and ORDER[other] in SKIN)):
                    out[y, x, :3] = LINE.get(me, OUTLINE)
                    break
    return out, canvas, owner


if __name__ == "__main__":
    out, canvas, owner = draw()
    Image.fromarray(out).save(HERE / "standing_E.png")
    (HERE / "parts").mkdir(exist_ok=True)
    for old in (HERE / "parts").glob("*.png"):
        old.unlink()
    meta = {"view": "E", "cell": 64, "camera": "posed underlay art/models/fell_pony_cam.py (silhouette); drawn by hand",
            "order": ORDER, "parts": {}}
    for i, nm in enumerate(ORDER):
        m = SHAPES[nm]
        if not m.any():
            continue
        L = np.zeros((64, 64, 4), np.uint8)
        L[m, :3] = canvas[m, :3]
        L[m, 3] = 255
        ys, xs = np.nonzero(m)
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        Image.fromarray(L[y0:y1, x0:x1]).save(HERE / "parts" / f"{nm}.png")
        meta["parts"][nm] = {"file": f"parts/{nm}.png", "at": [x0, y0], "pivot": [x0 + (x1 - x0) // 2, y0]}
    (HERE / "parts.json").write_text(json.dumps(meta, indent=1) + "\n")
    # the check (the lead): each hoof and knee/hock of the drawn frame against the underlay's, nothing over 1 px
    print("leg        hoof: underlay -> drawn (px)         knee/hock: underlay -> drawn (px)")
    worst = 0.0
    for nm, (up, lo, hoof, _l) in ULEGS.items():
        uh, uj = joints(up, lo, hoof)
        dm = lambda part: owner == ORDER.index(f"{nm}_{part}")
        dh, dj = joints(dm("upper") | (SHAPES[f"{nm}_upper"] & False), dm("lower"), dm("hoof"))
        dist = lambda a, b: round(math.hypot(a[0] - b[0], a[1] - b[1]), 1) if a and b else 0.0
        worst = max(worst, dist(uh, dh), dist(uj, dj))
        print(f"{nm:10s} {uh} -> {dh} ({dist(uh, dh)})    {uj} -> {dj} ({dist(uj, dj)})")
    print("largest difference:", worst, "px", "(ok)" if worst <= 1.0 else "(OVER 1 px)")
    print("wrote", len(meta["parts"]), "parts, parts.json and standing_E.png")
