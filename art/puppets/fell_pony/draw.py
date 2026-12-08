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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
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
SOCK = [tuple(min(255, int(c * 1.45)) for c in t) for t in SOCK]          # stockings dark, but not black sticks
COAT_FAR, SOCK_FAR, HOOF_FAR = tones("body", dark=0.22), SOCK[:1] * 3 + SOCK[:-3], tones("paw_near", dark=0.15)
HAIR_PALE = (126, 110, 90)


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
FAR = (-2.0, -2.0)                       # the far side sits up and to the left


# ---------------------------------------------------------------- legs (flat coords; fore knee forward, hind hock back)
def leg(name, top, knee, fetlock, hoof_x, far, hind, tip=False):
    """Upper leg, lower leg (the stocking) and hoof; tip rests the leg on the toe of its hoof, heel raised."""
    dx, dy = FAR if far else (0.0, 0.0)
    coat, sock, hoofr = (COAT_FAR, SOCK_FAR, HOOF_FAR) if far else (COAT, SOCK, HOOF)
    up = Shape().line([top, knee], 6.5 if hind else 5.6).ellipse(knee[0], knee[1], 2.6, 2.6)
    if hind:
        up.ellipse(top[0] + 0.6, top[1] + 2.2, 3.8, 3.8)               # the gaskin swells under the haunch
    else:
        up.ellipse(top[0] + 0.2, top[1] + 1.5, 3.0, 3.2)               # the forearm's muscle
    PARTS[f"{name}_upper"] = shade(up.mask(dx, dy), coat, bias=-0.04 if far else 0.0, flat=0.3)
    PIVOTS[f"{name}_upper"] = lean(*top, dx, dy)
    lo = Shape().line([knee, fetlock], 3.6).ellipse(fetlock[0], fetlock[1], 2.2, 1.9)
    s = shade(lo.mask(dx, dy), sock, bias=0.06, flat=0.5)
    ys = np.nonzero(s[..., 3])[0]
    for y, x in zip(*np.nonzero(s[..., 3])):                        # the stocking blends up into the coat
        if y <= ys.min() + 1:
            s[y, x, :3] = coat[3]
    PARTS[f"{name}_lower"] = s
    PIVOTS[f"{name}_lower"] = lean(*knee, dx, dy)
    fy = fetlock[1]
    if tip:
        hm = Shape().poly([(hoof_x - 2.2, fy + 0.8), (hoof_x + 1.6, fy + 0.6), (hoof_x + 3.2, GROUND + 0.6),
                           (hoof_x + 0.6, GROUND + 0.6)])
    else:
        hm = Shape().poly([(hoof_x - 2.2, fy + 0.8), (hoof_x + 1.8, fy + 0.8), (hoof_x + 2.8, GROUND + 0.6),
                           (hoof_x - 2.2, GROUND + 0.6)])
    h = shade(hm.mask(dx, dy), hoofr, bias=0.12, flat=0.6)
    hy, hxs = np.nonzero(h[..., 3])
    if len(hy):                                                     # a highlight on the hoof's front wall
        i = int(np.argmax(hxs - 2 * hy))
        put(h, [(int(hxs[i]) - 1, int(hy[i]) + 1)], hoofr[11])
    PARTS[f"{name}_hoof"] = h
    PIVOTS[f"{name}_hoof"] = lean(*fetlock, dx, dy)


# the stand: far legs first; the near hind rests on its toe, the forelegs a step apart
leg("far_hind", (31, 43), (28, 53), (30, 58), 30, far=True, hind=True)
leg("far_fore", (44, 45), (43, 52), (42, 58), 42, far=True, hind=False)
leg("near_hind", (25, 43), (23, 53), (26, 57.5), 27, far=False, hind=True, tip=True)
leg("near_fore", (49, 45), (50, 52), (50, 58), 50, far=False, hind=False)

# barrel: round croup, the back dipping a little to the withers, a deep chest, the belly rising to the flank
barrel = (Shape().ellipse(26, 39, 8.8, 8.6).ellipse(44, 40, 8.6, 9.0)
          .poly([(26, 30.6), (35, 31.6), (44, 31.2), (44, 49), (35, 48.6), (26, 47.6)]).mask())
PARTS["barrel"] = shade(barrel, COAT, flat=0.9)
PIVOTS["barrel"] = lean(35, 40)

# neck: arched, rising steeply from the withers; the throat curving into the jaw
neck = Shape().poly([(37, 38), (40, 30), (44, 24.5), (48.5, 20), (52.5, 17), (56, 18), (57.5, 22), (56, 27), (53, 32),
                     (50.5, 38), (49, 44), (41, 46)]).mask()
PARTS["neck"] = shade(neck, COAT, flat=0.4)
PIVOTS["neck"] = lean(43, 40)

# head: carried a little forward; broad forehead, the face sloping to a mealy muzzle, a round cheek and jaw
head = (Shape().poly([(51, 19), (54.5, 15), (58.5, 14.5), (61.5, 17.5), (64.5, 23), (66.8, 28.5), (66.8, 33),
                      (64.5, 35.4), (60, 35.4), (56.5, 31), (52.5, 27)]).ellipse(55.5, 25, 4.3, 4.8).mask())
PARTS["head"] = shade(head, COAT, bias=0.06, flat=0.2)
PIVOTS["head"] = lean(54, 18)
MUZZLE = Shape().ellipse(64.3, 31.8, 3.4, 3.7).mask() & head

for nm, pts, ramp, d in (("far_ear", [(52.5, 17.5), (52.8, 10.5), (55.2, 16)], COAT_FAR, FAR),
                         ("near_ear", [(55, 16.5), (56.4, 9), (58.6, 15.5)], COAT, (0.0, 0.0))):
    PARTS[nm] = shade(Shape().poly(pts).mask(*d), ramp, bias=0.04)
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
tail = Shape().poly([(20, 33), (16.8, 34), (14.6, 38.5), (13.8, 45), (14.3, 51), (15.8, 57), (18.6, 61.2), (20.6, 59.4),
                     (19.0, 54), (18.6, 47), (19.6, 41), (21, 36.5)]).mask()
t = shade(tail, HAIR, bias=0.08, flat=0.3, soft=0.7)
ys, xs = np.nonzero(tail)
for y in range(ys.min(), ys.max() + 1):
    row = xs[ys == y]
    if len(row) >= 3:
        x0 = row.min()
        put(t, [(x0 + 1, y)], HAIR_PALE if (y // 3) % 2 == 0 else HAIR[9])
        put(t, [(x0 + 3, y)], HAIR[2] if (y // 2) % 2 else HAIR[7])
PARTS["tail"] = t
LINES["tail"] = HAIR_LINE
PIVOTS["tail"] = lean(20, 34)

ORDER = ["far_hind_upper", "far_hind_lower", "far_hind_hoof", "far_fore_upper", "far_fore_lower", "far_fore_hoof",
         "tail", "far_ear", "barrel", "near_hind_upper", "near_hind_lower", "near_hind_hoof", "near_fore_upper",
         "near_fore_lower", "near_fore_hoof", "neck", "mane", "head", "near_ear", "forelock"]
SKIN = {"barrel", "neck", "head", "near_hind_upper", "near_fore_upper"}
BUMPS = [(lean(44, 37), 6.0, 0.22), (lean(26, 37), 6.5, 0.24), (lean(55.5, 25), 3.5, 0.16)]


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
    return 0.40 + lit + 0.28 * h + 0.34 * (fall - 0.5)


def hair_strokes(canvas, coat, v):
    """Short hair strokes in the coat following the form (along the body, down the neck and legs): a darker stroke
    in the light, a lighter one in the shadow, never on the outline."""
    r = np.random.default_rng(11)
    n = len(COAT)
    inner = ndimage.binary_erosion(coat, iterations=2)
    ys_, xs_ = np.nonzero(inner)
    for i in r.permutation(len(ys_))[: len(ys_) // 9]:
        y, x = ys_[i], xs_[i]
        k = int(np.clip(round(v[y, x] * (n - 1)), 0, n - 1))
        if k < 3 or k > n - 3:
            continue
        neck_zone = x > lean(40, y)[0] + 6 and y < 38
        dx, dy = ((1, 1) if neck_zone else (-1, 0)) if y < 46 else (0, 1)
        k2 = k - 2 if k > n * 0.55 else k + 2
        for s in range(2):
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
        canvas[y, x, :3] = COAT[int(np.clip(round(v[y, x] * (n - 1)), 0, n - 1))]
    mz = shade(MUZZLE, MUZ, bias=0.06, flat=0.3)                    # the mealy muzzle, pale enough for game size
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
    marks = [(lean(57, 19), (16, 10, 7)), (lean(57, 20), (16, 10, 7)), (lean(58, 19), (252, 248, 236))]   # the eye
    marks += [(lean(x, 18), COAT[4]) for x in (56, 57, 58)]         # the brow over the eye
    marks += [(lean(65.6, 30.6), (22, 13, 8)), (lean(64.8, 30.6), MUZ[5])]    # nostril
    marks += [(lean(x, 34.4), (70, 40, 20)) for x in (61, 62, 63)]  # mouth line
    marks += [(lean(x, 29), COAT[4]) for x in (55.5, 56.5, 57.5)]   # the cheek's lower edge
    marks += [(lean(x, 17.6 + (x - 57) * 0.55), COAT[13]) for x in (58, 59, 60, 61, 62)]   # light down the face
    for (x, y), c in marks:
        if 0 <= x < 64 and 0 <= y < 64 and canvas[y, x, 3]:
            canvas[y, x, :3] = c
    # the dun's spine stripe and the lit top of the back (seen a little from above)
    bi = order.index("barrel")
    for x in range(64):
        col = np.nonzero(owner[:, x] == bi)[0]
        if len(col) > 4 and col.min() < 40 and (col.min() == 0 or owner[col.min() - 1, x] < 0):   # the back's top only
            canvas[col[1], x, :3] = STRIPE[11]
            canvas[col[2], x, :3] = COAT[13]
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
    return out


FINISHED = {}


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
                layer[y, x, :3] = COAT[int(np.clip(round(v[y, x] * (n - 1)), 0, n - 1))]
        vis = m & (owner == i)
        layer[vis, :3] = canvas[vis, :3]


if __name__ == "__main__":
    (HERE / "parts").mkdir(exist_ok=True)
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
