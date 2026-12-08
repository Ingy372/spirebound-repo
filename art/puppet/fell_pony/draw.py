#!/usr/bin/env python3
"""The wild dun Fell Pony drawn as 2D parts, east side view, at final size (the lead, 2026-12-08: "draw, then pose").

    python art/puppet/fell_pony/draw.py        writes parts/<part>.png, parts.json and standing_E.png

Each part is a shape placed by hand on the 64 px cell (proportions from the round 4-6 renders and the construction
measured on Tibia's Horse 435: art/QUADRUPED_RULES.md "How Tibia builds a horse"), then finished as Tibia draws:
a firm one-pixel dark outline, clean tone steps from a light in the upper left (no grain), highlights on the back,
croup and face, hair with a lighter edge. Far legs are a tone darker. Parts are kept separate (with their pivot) for
the puppet rig (art/workbench/puppet.py) to pose per frame; south and north come from the diagonal rule.
No pixel or colour of Tibia's is used: the colours are the pony's own ramps (art/pipeline/boss_palettes.py).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
RAMPS = json.loads((ROOT / "art" / "pipeline" / "palette.json").read_text())["ramps"]["fell_pony"]
OUTLINE = (34, 20, 10)
LIGHT = np.array([-0.62, -0.78])          # from the upper left (screen x right, y down)


def ramp(name, dark=0):
    r = [tuple(c) for c in RAMPS[name]]
    return [r[0]] * dark + r[:len(r) - dark] if dark else r


def mask_poly(points):
    im = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(im).polygon(points, fill=255)
    return np.asarray(im) > 0


def mask_ellipse(cx, cy, rx, ry):
    im = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(im).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    return np.asarray(im) > 0


def mask_line(points, width):
    im = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(im).line(points, fill=255, width=width, joint="curve")
    return np.asarray(im) > 0


def shade(mask, tones, bias=0.0, soft=1.0, flat=0.0):
    """Dome shading lit from the upper left, cut into the ramp's tone steps (no dither). bias lifts or sinks the whole
    part; flat mixes in a plain top-to-bottom fall so long forms keep a lit top and a shadowed underside."""
    out = np.zeros((64, 64, 4), np.uint8)
    if not mask.any():
        return out
    d = ndimage.distance_transform_edt(mask)
    h = np.sqrt(d / max(d.max(), 1.0)) * soft
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.4))
    n = np.stack([-gx, -gy], -1)
    lit = (n[..., 0] * LIGHT[0] + n[..., 1] * LIGHT[1]) * 2.2
    ys = np.nonzero(mask)[0]
    y0, y1 = ys.min(), ys.max()
    fall = 1.0 - (np.arange(64)[:, None] - y0) / max(y1 - y0, 1)
    v = 0.48 + lit + 0.30 * h - 0.10 + bias + flat * (fall - 0.5)
    idx = np.clip(np.round(v * (len(tones) - 1)), 0, len(tones) - 1).astype(int)
    for y, x in zip(*np.nonzero(mask)):
        out[y, x, :3] = tones[idx[y, x]]
        out[y, x, 3] = 255
    return out


LINE_COLOUR = {}


def outline(layer, colour=OUTLINE):
    """Remember the part's line colour; the line itself is drawn on the assembled figure (assemble()), so parts of one
    surface (barrel, neck, head, near upper legs) join without seams."""
    layer = layer.copy()
    layer[..., 3] = np.where(layer[..., 3] > 0, 255, 0)
    LINE_COLOUR[id(layer)] = colour
    return layer


def _outline_part(layer, colour=OUTLINE):
    m = layer[..., 3] > 0
    edge = m & ~ndimage.binary_erosion(m, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    layer[edge, :3] = colour
    return layer


MARKS = {}          # hand-placed pixels per part, kept when the coat is re-shaded as one surface
MUZZLE_PIXELS = []
_CUR = [None]


def put(layer, pts, colour):
    if _CUR[0]:
        MARKS.setdefault(_CUR[0], []).extend(pts)
    for x, y in pts:
        if 0 <= x < 64 and 0 <= y < 64 and layer[y, x, 3]:
            layer[y, x, :3] = colour


def over(base, top):
    a = top[..., 3:4] > 0
    return np.where(a, top, base)


# ---------------------------------------------------------------- the parts (east view; feet on y 62, nose at x 61)
PARTS = {}
PIVOTS = {}
LINES = {}          # a part's own line colour (hair and ears are lined darker than the coat)
COAT, HAIR, SOCK, HOOF, MUZ = ramp("body"), ramp("mane"), ramp("sock_near"), ramp("paw_near"), ramp("muzzle")
COAT_FAR, SOCK_FAR, HOOF_FAR = ramp("body", 2), ramp("sock_near", 2), ramp("paw_near", 1)


def leg(name, top, knee, fetlock, hoof_x, far, hind):
    """upper leg (forearm or gaskin), lower leg (cannon in the stocking) and hoof, as three parts."""
    coat, sock, hoofc = (COAT_FAR, SOCK_FAR, HOOF_FAR) if far else (COAT, SOCK, HOOF)
    up = mask_line([top, knee], 7 if hind else 6) | mask_ellipse(knee[0], knee[1], 2.5, 2.5)
    if hind:                                        # the gaskin swells under the haunch
        up |= mask_ellipse(top[0] + 0.5, top[1] + 2, 3.6, 3.5)
    PARTS[f"{name}_upper"] = outline(shade(up, coat, bias=-0.10 if far else -0.02, flat=0.25))
    PIVOTS[f"{name}_upper"] = top
    lo = mask_line([knee, fetlock], 4) | mask_ellipse(fetlock[0], fetlock[1], 2.2, 1.8)
    PARTS[f"{name}_lower"] = outline(shade(lo, sock, bias=0.05, flat=0.4))
    PIVOTS[f"{name}_lower"] = knee
    h = mask_poly([(hoof_x - 2, fetlock[1] + 1), (hoof_x + 2, fetlock[1] + 1), (hoof_x + 3, 62), (hoof_x - 2, 62)])
    PARTS[f"{name}_hoof"] = outline(shade(h, hoofc, bias=0.1, flat=0.6))
    PIVOTS[f"{name}_hoof"] = fetlock


# far legs (behind the barrel), then near legs. Fore knee bends forward, hind hock points backward.
leg("hind_far", (27, 43), (24, 53), (26, 58), 26, far=True, hind=True)
leg("fore_far", (39, 45), (38, 52), (37, 58), 37, far=True, hind=False)
leg("hind_near", (21, 43), (18, 53), (20, 58), 20, far=False, hind=True)
leg("fore_near", (44, 45), (45, 52), (45, 58), 45, far=False, hind=False)

# barrel: a round croup, the back dipping a little, a deep chest; the belly line rising to the flank
_CUR[0] = "barrel"
barrel = (mask_ellipse(21, 39, 8.5, 8.5) | mask_ellipse(39, 40, 8.5, 9.0) |
          mask_poly([(21, 31), (30, 32), (39, 31), (39, 49), (30, 48), (21, 47)]))
b = shade(barrel, COAT, bias=0.00, flat=0.95)        # re-shaded with the whole coat in assemble() (one surface)
# the dun's dark spine stripe along the top of the back, and the light on back and croup above it
# (the stripe is drawn on the assembled figure, just under the back line: see assemble())
PARTS["barrel"] = outline(b)
PIVOTS["barrel"] = (30, 40)

_CUR[0] = "neck"
# neck: rising steeply from the withers, arched, the throat curving into the jaw
neck = mask_poly([(32, 38), (36, 30), (40, 25), (45, 20), (49, 17), (52, 19), (53, 24), (50, 30), (47, 36), (45, 43), (36, 45)])
n = shade(neck, COAT, bias=0.04, flat=0.35)
put(n, [(38, 30), (41, 26), (44, 23), (47, 20)], COAT[7])            # light along the crest under the mane
PARTS["neck"] = outline(n)
PIVOTS["neck"] = (38, 38)

_CUR[0] = "head"
# head: broad forehead, the face angled down to a mealy muzzle; a round cheek and jaw
head = mask_poly([(47, 19), (50, 15), (54, 14), (57, 17), (60, 23), (62, 28), (62, 33), (60, 35), (56, 35), (53, 31),
                  (49, 27)]) | mask_ellipse(51.5, 25, 4.0, 4.6)
hd = shade(head, COAT, bias=0.08, flat=0.2)
muz = mask_ellipse(60, 31.5, 3.0, 3.4) & head
mz = shade(muz, MUZ, bias=0.12)
MUZZLE_PIXELS.extend((int(x), int(y)) for y, x in zip(*np.nonzero(muz)))
hd = over(hd, mz)
put(hd, [(52, 16), (53, 15), (55, 15), (56, 17), (57, 19)], COAT[7])  # light on the forehead and face
put(hd, [(51, 28), (52, 29), (53, 30)], COAT[2])                    # the jaw line
put(hd, [(61, 30)], (20, 12, 8)); put(hd, [(60, 30)], MUZ[2])        # nostril
put(hd, [(57, 34), (58, 34), (59, 34)], (60, 34, 18))               # mouth line
put(hd, [(53, 19), (54, 19), (53, 20)], (14, 9, 6)); put(hd, [(54, 19)], (250, 246, 232))   # eye with a catch-light
put(hd, [(52, 18), (53, 18), (54, 18)], COAT[2])                    # the brow over the eye
PARTS["head"] = outline(hd)
PIVOTS["head"] = (50, 18)

_CUR[0] = None
ears = {}
for nm, pts, tones in (("ear_far", [(48, 17), (48, 11), (51, 16)], COAT_FAR),
                       ("ear_near", [(51, 16), (52, 9), (54, 15)], COAT)):
    e = shade(mask_poly(pts), tones, bias=0.05)
    PARTS[nm] = outline(e, ramp("stripe")[1])                       # dark-rimmed ears
    LINES[nm] = tuple(ramp("stripe")[1])
    PIVOTS[nm] = pts[0]

# the upright brush mane along the crest, poll to withers: dark tufts, each with a lighter edge on its lit side
mane = np.zeros((64, 64), bool)
crest = [(36, 30), (38, 28), (40, 26), (42, 24), (44, 22), (46, 20), (48, 18), (50, 16)]
for i, (x, y) in enumerate(crest):
    hgt = 4 + (i % 2) + (1 if 2 <= i <= 5 else 0)
    mane |= mask_poly([(x - 1, y + 1), (x - 1 - 1, y - hgt + 1), (x + 1, y - hgt), (x + 2, y + 1)])
m = shade(mane, HAIR, bias=0.10, soft=0.6)
for i, (x, y) in enumerate(crest):                                  # the light edge of each tuft (hair, not cloth)
    hgt = 4 + (i % 2) + (1 if 2 <= i <= 5 else 0)
    put(m, [(x - 1, y - hgt + 2), (x - 1, y - hgt + 3), (x, y - hgt + 2)], (112, 98, 80))
PARTS["mane"] = outline(m, (14, 10, 8)); LINES["mane"] = (14, 10, 8)
PIVOTS["mane"] = (42, 26)
fl = mask_poly([(52, 14), (55, 14), (57, 18), (55, 19), (53, 17)])
f = shade(fl, HAIR, bias=0.12, soft=0.6)
put(f, [(54, 15), (55, 16)], (112, 98, 80))
PARTS["forelock"] = outline(f, (14, 10, 8)); LINES["forelock"] = (14, 10, 8)
PIVOTS["forelock"] = (53, 14)

# the tail: full, hanging from the croup to the ground, strands with a light edge
tail = mask_poly([(15, 33), (12, 34), (10, 38), (9, 45), (9, 52), (10, 58), (13, 61), (15, 58), (14, 50), (15, 42), (16, 37)])
t = shade(tail, HAIR, bias=0.08, soft=0.7, flat=0.3)
put(t, [(11, 38), (10, 42), (10, 46), (10, 50), (11, 54), (12, 58)], (112, 98, 80))
put(t, [(13, 40), (12, 45), (12, 50), (13, 55)], HAIR[5])
PARTS["tail"] = outline(t, (14, 10, 8)); LINES["tail"] = (14, 10, 8)
PIVOTS["tail"] = (15, 34)

ORDER = ["hind_far_upper", "hind_far_lower", "hind_far_hoof", "fore_far_upper", "fore_far_lower", "fore_far_hoof",
         "tail", "ear_far", "barrel", "hind_near_upper", "hind_near_lower", "hind_near_hoof", "fore_near_upper",
         "fore_near_lower", "fore_near_hoof", "neck", "mane", "head", "ear_near", "forelock"]

# one surface: no line where these meet each other (the coat flows from barrel to neck to head and into the near legs)
SKIN = {"barrel", "neck", "head", "hind_near_upper", "fore_near_upper"}


# soft rises in the coat's surface: the shoulder, the haunch, the cheek (x, y, radius, height)
BUMPS = [(39, 37, 6.0, 0.22), (21, 37, 6.5, 0.24), (52, 25, 3.5, 0.15)]


def coat_field(mask):
    """One height field for the whole coat: a dome over the joined silhouette plus the soft rises in BUMPS, lit from the
    upper left, with the underside falling into shadow. Returns the light value 0..1 per pixel."""
    d = ndimage.distance_transform_edt(mask)
    h = np.sqrt(d / max(d.max(), 1.0))
    yy, xx = np.mgrid[0:64, 0:64]
    for cx, cy, r, amp in BUMPS:
        h = h + amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))
    h = ndimage.gaussian_filter(h, 1.2)
    gy, gx = np.gradient(h)
    lit = (-gx * LIGHT[0] - gy * LIGHT[1]) * 3.0
    ys = np.nonzero(mask)[0]
    fall = 1.0 - (yy - ys.min()) / max(ys.max() - ys.min(), 1)
    return 0.42 + lit + 0.28 * h + 0.30 * (fall - 0.5)


def assemble(parts=None, order=None):
    """Composite the parts and draw the outline on the result: on the silhouette, and inside wherever a part in front
    meets a different part behind it, except between parts of one surface (SKIN), which is shaded as one."""
    parts, order = parts or PARTS, order or ORDER
    canvas = np.zeros((64, 64, 4), np.uint8)
    owner = np.full((64, 64), -1)
    for i, name in enumerate(order):
        m = parts[name][..., 3] > 0
        canvas[m] = parts[name][m]
        owner[m] = i
    skin = np.isin(owner, [i for i, n in enumerate(order) if n in SKIN])
    v = coat_field(skin)
    keep = np.zeros_like(skin)          # hand-drawn marks (eye, nostril, stripe, light) are not re-shaded
    for name in SKIN:
        if name in MARKS:
            for x, y in MARKS[name]:
                keep[y, x] = True
    muzzle = np.zeros_like(skin)
    for x, y in MUZZLE_PIXELS:
        muzzle[y, x] = True
    for y, x in zip(*np.nonzero(skin & ~keep & ~muzzle)):
        canvas[y, x, :3] = COAT[int(np.clip(round(v[y, x] * 7), 0, 7))]
    # the dun's spine stripe: the first coat pixel under the back line from the withers to the croup, a soft dark
    # brown (not a second outline)
    barrel_i = order.index("barrel")
    for x in range(17, 37):
        col = np.nonzero(owner[:, x] == barrel_i)[0]
        if len(col) > 2:
            canvas[col[1], x, :3] = ramp("stripe")[6]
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


if __name__ == "__main__":
    (HERE / "parts").mkdir(exist_ok=True)
    meta = {"view": "E", "cell": 64, "order": ORDER, "parts": {}}
    for name in ORDER:
        layer = PARTS[name]
        ys, xs = np.nonzero(layer[..., 3])
        x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
        Image.fromarray(layer[y0:y1, x0:x1]).save(HERE / "parts" / f"{name}.png")
        meta["parts"][name] = {"file": f"parts/{name}.png", "at": [x0, y0], "pivot": list(PIVOTS[name])}
    Image.fromarray(assemble()).save(HERE / "standing_E.png")
    (HERE / "parts.json").write_text(json.dumps(meta, indent=1) + "\n")
    print("wrote", len(ORDER), "parts, parts.json and standing_E.png")
