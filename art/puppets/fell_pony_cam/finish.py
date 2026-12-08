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
SHAPES["head"] = (Mask().poly([(47.5, 24), (50, 20.4), (54.5, 20), (58, 22.4), (60.6, 27), (62.2, 31.4), (62.2, 35),
                               (60.4, 37), (56.6, 37), (54.4, 34.6), (51.6, 32.4)]).ellipse(51.8, 28.2, 4.2, 4.4).get())
SHAPES["near_ear"] = Mask().poly([(50.2, 21.2), (51.6, 15.6), (53.6, 20.4)]).get()
SHAPES["far_ear"] = Mask().poly([(48.0, 22.2), (47.8, 17.0), (50.0, 21.0)]).get()
SHAPES["tail"] = Mask().poly([(19.5, 34.5), (15.6, 35.4), (13.0, 39.5), (12.0, 46), (12.4, 52.5), (14.0, 57.5),
                              (17.0, 60.6), (20.2, 59.4), (19.6, 53), (19.4, 46), (20.4, 40.5), (21.6, 36.5)]).get()
# legs: (joints top -> knee/hock -> fetlock -> hoof top, widths); the hoof is drawn separately below
LEGS = {
    "far_hind": ([(31, 45), (29.5, 52.5), (31.4, 57.4)], [7.4, 4.4, 3.8], (31.4, 57.4), False),
    "far_fore": ([(43.5, 46), (44.2, 53), (44.4, 58.4)], [6.6, 4.4, 3.8], (44.4, 58.4), False),
    "near_hind": ([(24.5, 46), (21.6, 54), (23.4, 59.2)], [8.6, 5.0, 4.4], (23.4, 59.2), False),
    "near_fore": ([(47.5, 45.5), (54.4, 50.6), (54.0, 55.6)], [7.6, 5.0, 4.4], (54.0, 55.6), True),   # lifted
}
for nm, (pts, ws, (fx, fy), lifted) in LEGS.items():
    SHAPES[f"{nm}_upper"] = leg_mask(pts[:2], ws[:2])
    SHAPES[f"{nm}_lower"] = leg_mask(pts[1:], ws[1:]) & ~SHAPES[f"{nm}_upper"]
    bottom = fy + 3.2 if lifted else 62.6
    SHAPES[f"{nm}_hoof"] = Mask().poly([(fx - 2.6, fy + 0.8), (fx + 2.2, fy + 0.8), (fx + 3.4, bottom),
                                        (fx - 2.6, bottom)]).get()
# the mane: an upright brush along the crest (breaking the top outline) and tufts falling on the near side
CREST = [(38.6, 30.2), (40.4, 27.8), (42.2, 25.8), (44.2, 24.0), (46.2, 22.4), (48.2, 21.2)]
mane = Mask()
for i, (x, y) in enumerate(CREST):
    h = 3.6 + (i % 2) * 1.4 + (0.8 if 1 <= i <= 4 else 0)
    mane.poly([(x - 1.4, y + 1.4), (x - 2.2, y - h), (x + 0.4, y - h - 0.6), (x + 1.8, y + 1.4)])
for x, y, l in ((40.6, 30.6, 4.0), (43.4, 28.0, 4.6), (46.2, 25.6, 4.2)):   # near-side tufts down the neck
    mane.poly([(x - 1.0, y), (x + 1.2, y), (x + 0.6, y + l), (x - 0.4, y + l + 0.6)])
SHAPES["mane"] = mane.get()
SHAPES["forelock"] = Mask().poly([(51.4, 19.8), (54.0, 19.6), (55.2, 23.2), (53.4, 24.0), (52.0, 22.0)]).get()

ORDER = ["far_hind_upper", "far_hind_lower", "far_hind_hoof", "far_fore_upper", "far_fore_lower", "far_fore_hoof",
         "far_ear", "tail", "barrel", "near_hind_upper", "near_hind_lower", "near_hind_hoof", "neck",
         "near_fore_upper", "near_fore_lower", "near_fore_hoof", "mane", "head", "near_ear", "forelock"]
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
    # legs: one clean form each, a single shadow side (away from the light: the right), small joint highlights
    for nm, (pts, ws, (fx, fy), lifted) in LEGS.items():
        far = nm.startswith("far")
        for piece, ramp_up in (("upper", True), ("lower", False)):
            key = f"{nm}_{piece}"
            m = (owner == ORDER.index(key))
            near_up = piece == "upper" and key in SKIN
            ys, xs = np.nonzero(m)
            for y, x in zip(ys, xs):
                row = xs[ys == y]
                rightish = x >= (row.min() + row.max()) / 2 + 0.5
                if near_up:                                           # near forearm or gaskin: lit front, one shadow side
                    c = COAT[MID if rightish else LIT - 2]
                elif piece == "upper":
                    c = COAT[(SHADE if rightish else MID) - FAR_SHIFT]
                else:                                                 # the stocking: dark, lit down its front edge
                    c = SOCK[(5 if rightish else 9) - (3 if far else 0)]
                canvas[y, x, :3] = c
        for (jx, jy) in pts[1:2]:                                      # the knee or hock catches the light
            jx_, jy_ = int(round(jx - 1)), int(round(jy - 1))
            if owner[jy_, jx_] >= 0:
                canvas[jy_, jx_, :3] = COAT[HIGH - (FAR_SHIFT + 6 if far else 0)] if not far else COAT[MID]
        hm = owner == ORDER.index(f"{nm}_hoof")
        hy, hx = np.nonzero(hm)
        for y, x in zip(hy, hx):
            canvas[y, x, :3] = HOOF[3 if far else 5]
            if y == hy.min():
                canvas[y, x, :3] = HOOF[7 if far else 10]           # the lit top plane
        # feathering: pale-edged strands falling over the hoof's top
        fyi = int(round(fy + 0.6))
        for x in range(int(round(fx - 2)), int(round(fx + 2)) + 1):
            for y in (fyi, fyi + 1):
                if 0 <= y < 64 and owner[y, x] >= 0 and (x + y) % 2 == 0:
                    canvas[y, x, :3] = PALE if not far else SOCK[8]
    # head: light forehead and nose bridge, the mid cheek, the under-jaw in shadow (coat colour)
    hm = owner == ORDER.index("head")
    for y, x in zip(*np.nonzero(hm)):
        forehead = (y <= 24 and x >= 50) or (y - 20.5) < (x - 51) * 0.95 - 1.5      # the plane facing up and forward
        jaw = (y >= 31 and x <= 55) or (y >= 33.5 and x <= 57.5)
        canvas[y, x, :3] = COAT[LIT + 2 if forehead else (SHADE if jaw else MID + 2)]
    for x, y in ((53, 21), (54, 21), (55, 22), (56, 23), (57, 24), (58, 25), (59, 27)):   # the brightest line
        if hm[y, x]:
            canvas[y, x, :3] = COAT[HIGH]
    muz = Mask().ellipse(60.2, 34.0, 2.6, 2.6).get() & hm            # the pale mealy muzzle tip
    for y, x in zip(*np.nonzero(muz)):
        canvas[y, x, :3] = MUZ[9 if y < 34 else 7]
    for x, y, c in ((61, 33, (22, 13, 8)), (58, 36, (70, 40, 20)), (59, 36, (70, 40, 20))):  # nostril, mouth line
        if owner[y, x] >= 0:
            canvas[y, x, :3] = c
    for x, y in ((53, 27), (54, 27), (53, 28), (54, 28)):            # the eye: a clear dark shape
        canvas[y, x, :3] = (14, 8, 5)
    canvas[27, 54, :3] = (255, 252, 240)                             # its catch-light
    for x, y in ((52, 26), (53, 26), (54, 26)):                      # the brow over it
        if hm[y, x]:
            canvas[y, x, :3] = COAT[SHADE + 2]
    for nm in ("near_ear", "far_ear"):                               # ears: coat outside, dark inside
        m = owner == ORDER.index(nm)
        inner = ndimage.binary_erosion(m)
        canvas[m & ~inner, :3] = COAT[MID if nm == "near_ear" else SHADE]
        canvas[inner, :3] = EAR_IN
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
                if other < 0 or (other < o and not (me in SKIN and ORDER[other] in SKIN)):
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
    print("wrote", len(meta["parts"]), "parts, parts.json and standing_E.png")
