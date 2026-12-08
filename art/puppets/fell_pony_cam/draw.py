#!/usr/bin/env python3
"""The Fell Pony drawn on the model's camera (the lead, 2026-12-08, after Jay: "the camera angle is wrong for the pony.
its still off"): THE MODEL GIVES THE CAMERA, THE HAND GIVES THE FINISH.

    python art/puppets/fell_pony_cam/draw.py      writes parts/<part>.png, parts.json and standing_E.png here

Rounds 1-5 of the drawn frame were side profiles (later with a slant added). Tibia's east view is a different camera:
looking down on the animal from above and in front of its near side, so the back and croup are a broad surface, the
body is foreshortened (about as tall as it is wide), the far legs stand up and left by the body's width, the rump sits
higher than the chest. The round 6 model's render has that camera (construction study: outline box, stacking and feet
match Horse 435). So each part's FOOTPRINT (shape, position, overlap) is taken from that render's part-ID pass for the
east standing frame, and the finished pixel art is drawn onto it:
- lumpy joins (muzzle, neck to body and head) are smoothed by hand-set morphology, keeping where they sit and turn;
- legs are widened by one pixel into empty space only (Jay: the legs read "weak"), never moving them;
- the coat's light is the model's own lighting value (real normals in the right camera), smoothed so tones sit in
  clusters, then put through round 5's deeper key (dark golden body, bright back line, croup, face, knees);
- round 4/5's finish: wide ramps, hair strokes as short runs, pale rims on mane tufts and tail strands, a clear eye
  with a catch-light, a pale mealy muzzle tip, hooves with a lit top plane, far parts much darker, the outline drawn
  on the assembled figure (none inside the coat).
Colours are the pony's own ramps; nothing of Tibia's is used.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "pipeline"))
RAMPS = json.loads((ROOT / "art" / "pipeline" / "palette.json").read_text())["ramps"]["fell_pony"]
OUTLINE, HAIR_LINE, EAR_LINE = (34, 20, 10), (14, 10, 8), (27, 19, 13)


def wide(colours, n=21, dark=None, light=None):
    a = ([dark] if dark else []) + [tuple(c) for c in colours] + ([light] if light else [])
    r = np.array(a, float)
    out = []
    for x in np.linspace(0, len(r) - 1, n):
        i = int(math.floor(x)); j = min(i + 1, len(r) - 1)
        out.append(tuple(int(v) for v in r[i] * (1 - (x - i)) + r[j] * (x - i)))
    return out


COAT = wide(RAMPS["body"], n=32, dark=(16, 9, 4), light=(255, 246, 216))    # long ramps: as many tones as the forms need
COAT_FAR = [COAT[0]] * 12 + COAT[:-12]
HAIR = wide(RAMPS["mane"], n=24, dark=(5, 4, 3), light=(112, 98, 80))
HAIR_PALE = (196, 178, 142)
SOCK = wide(RAMPS["sock_near"], n=15)
SOCK_FAR = [SOCK[0]] * 4 + SOCK[:-4]
HOOF = wide(RAMPS["paw_near"], n=15, light=(110, 100, 92))
HOOF_FAR = [HOOF[0]] * 3 + HOOF[:-3]
MUZ = wide(RAMPS["muzzle"], n=15, light=(255, 244, 214))
STRIPE = wide(RAMPS["stripe"], n=15)


def key(value, ramp=COAT):
    """Round 5's deeper key: mid-tones bent down, only the brightest light stays pale."""
    t = float(np.clip(value, 0, 1)) ** 1.5
    return ramp[int(np.clip(round(t * (len(ramp) - 1)), 0, len(ramp) - 1))]


# ---------------------------------------------------------------- the footprints, from the round 6 render's part pass
def footprints():
    import pixelize as P
    argv, sys.argv = sys.argv, ["pixelize", "fell_pony_cam"]
    try:
        c = P.Creature("fell_pony_cam")
    finally:
        sys.argv = argv
    part, val, dep = c.shrink(*c.load("E", 0))
    final = np.asarray(Image.open(ROOT / "art" / "output" / "fell_pony_cam" / "frames" / "E_0.png"))[..., 3] > 0
    m = part > 0
    best = max(((m[oy:oy + 64, ox:ox + 64] == final).mean(), ox, oy)
               for oy in range(part.shape[0] - 63) for ox in range(part.shape[1] - 63))
    _, ox, oy = best
    sl = (slice(oy, oy + 64), slice(ox, ox + 64))
    # placed where Tibia places its horse: the standing silhouette lies best over Horse 435's 3 px right, 2 px down
    # (the render's window is set over the whole walk); the puppet rig sets its own root later
    sh = lambda a: np.roll(np.roll(a, SHIFT[1], 0), SHIFT[0], 1)
    return c.parts, sh(part[sl]), sh(val[sl]), sh(dep[sl])


SHIFT = (3, 2)


NAMES, PART, VAL, DEP = footprints()
k = {n: i for i, n in enumerate(NAMES)}
isp = lambda *names: np.isin(PART, [k[n] for n in names if n in k])
ys, xs = np.nonzero(PART > 0)
BODY = isp("body", "belly", "stripe")
cx = int(np.median(np.nonzero(BODY)[1]))                      # fore legs to the right of the body's middle (east)


def side(mask, fore):
    sel = np.zeros_like(mask)
    sel[:, cx:] = fore
    sel[:, :cx] = not fore
    return mask & sel


smooth = lambda m, r=1: ndimage.binary_opening(ndimage.binary_closing(m, iterations=r), iterations=1) | (m & False)
MASKS = {
    "barrel": smooth(BODY),
    "neck": smooth(isp("neck")),
    "head": smooth(isp("head", "snout", "nose", "eye", "muzzle", "jaw", "line", "rim", "glint"), 1),
    "mane": isp("mane", "mane_hi"),
    "tail": isp("tail_base", "tail_tip"),
}
for f, nm in ((True, "fore"), (False, "hind")):
    MASKS[f"near_{nm}_upper"] = side(isp("leg_near", "muscle"), f)
    MASKS[f"near_{nm}_lower"] = side(isp("sock_mid", "sock_near", "bar"), f)
    MASKS[f"near_{nm}_hoof"] = side(isp("paw_near"), f)
    MASKS[f"far_{nm}_upper"] = side(isp("leg_far"), f)
    MASKS[f"far_{nm}_lower"] = side(isp("sock_far"), f)
    MASKS[f"far_{nm}_hoof"] = side(isp("paw_far"), f)
ear = isp("ear")
lab, n = ndimage.label(ear)
MASKS["near_ear"] = lab == (1 if n else 0)
MASKS["far_ear"] = (lab > 1) if n > 1 else np.zeros_like(ear)

# legs read weak: widen each leg piece by one pixel sideways, into empty space only (they never move)
taken = PART > 0
for nm in [m for m in MASKS if any(m.endswith(s) for s in ("_upper", "_lower", "_hoof"))]:
    grown = ndimage.binary_dilation(MASKS[nm], structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))
    MASKS[nm] = MASKS[nm] | (grown & ~taken)
    taken = taken | MASKS[nm]

ORDER = ["far_hind_upper", "far_hind_lower", "far_hind_hoof", "far_fore_upper", "far_fore_lower", "far_fore_hoof",
         "far_ear", "tail", "barrel", "near_hind_upper", "near_hind_lower", "near_hind_hoof", "near_fore_upper",
         "near_fore_lower", "near_fore_hoof", "neck", "mane", "head", "near_ear"]
SKIN = {"barrel", "neck", "head", "near_hind_upper", "near_fore_upper"}
SHADOW_EDGES = {("near_fore_upper", "barrel"), ("near_hind_upper", "barrel"), ("head", "neck")}
LINES = {"mane": HAIR_LINE, "tail": HAIR_LINE, "near_ear": EAR_LINE, "far_ear": EAR_LINE}


def light_field():
    """The model's own light (its real normals in Tibia's camera), smoothed so tones sit in clusters, stretched to
    0..1 over the coat, the top of the back lifted (it is a surface seen from above)."""
    coat = np.zeros((64, 64), bool)
    for nm in SKIN:
        coat |= MASKS[nm]
    v = VAL.copy()
    lo, hi = np.percentile(v[coat], 3), np.percentile(v[coat], 99)
    v = (v - lo) / max(hi - lo, 1e-6)
    v = ndimage.gaussian_filter(np.where(coat, v, np.nan_to_num(v)), 1.2)
    d = ndimage.distance_transform_edt(coat)
    dome = np.sqrt(d / max(d.max(), 1.0))
    gy, gx = np.gradient(ndimage.gaussian_filter(dome, 1.2))
    dome_v = 0.45 + (gx * 0.62 + gy * 0.78) * 3.0 * -1 + 0.3 * dome
    v = 0.5 * v + 0.5 * dome_v                                       # the model's light, cleaned by a dome over the coat
    v[isp("stripe")] += 0.12
    return np.clip(v, 0, 1.15), coat


def build():
    v, coat = light_field()
    layers = {}
    for nm in ORDER:
        m = MASKS[nm]
        L = np.zeros((64, 64, 4), np.uint8)
        far = nm.startswith("far_")
        for y, x in zip(*np.nonzero(m)):
            if nm in SKIN:
                c = key(v[y, x])
            elif nm in ("mane", "tail"):
                c = HAIR[int(np.clip(round(v[y, x] * 16), 1, 19))]
            elif nm.endswith("_lower"):
                c = key(v[y, x] * 0.9 + 0.1, SOCK_FAR if far else SOCK)
            elif nm.endswith("_hoof"):
                c = (HOOF_FAR if far else HOOF)[6]
            elif nm.endswith("_upper"):
                c = key(v[y, x] * 0.7, COAT_FAR) if far else key(v[y, x])
            elif nm.endswith("_ear"):
                c = key(v[y, x] * (0.6 if far else 1.0), COAT_FAR if far else COAT)
            else:
                c = key(v[y, x])
            L[y, x, :3] = c
            L[y, x, 3] = 255
        layers[nm] = L
    # hoof top planes, ear insides, the mealy muzzle tip, the eye
    for nm in [n for n in ORDER if n.endswith("_hoof")]:
        hy, hx = np.nonzero(layers[nm][..., 3])
        if len(hy):
            for y, x in zip(hy, hx):
                if y == hy.min():
                    layers[nm][y, x, :3] = (HOOF_FAR if nm.startswith("far") else HOOF)[11]
    for nm in ("near_ear", "far_ear"):
        inner = ndimage.binary_erosion(layers[nm][..., 3] > 0)
        layers[nm][inner, :3] = STRIPE[5]
    hd = layers["head"]
    muz = isp("muzzle", "nose") & MASKS["head"]
    for y, x in zip(*np.nonzero(muz)):
        hd[y, x, :3] = MUZ[int(np.clip(round(v[y, x] * 12) + 2, 4, 14))]
    for y, x in zip(*np.nonzero(isp("nose") & MASKS["head"])):
        if (x + y) % 2 == 0:
            hd[y, x, :3] = (22, 13, 8)                               # nostril
    eye = isp("eye") & MASKS["head"]
    ey, ex = np.nonzero(eye)
    if len(ey):
        for y, x in zip(ey, ex):
            hd[y, x, :3] = (12, 7, 5)
        hd[ey.min(), ex.max(), :3] = (255, 252, 240)                 # the catch-light
    # mane and tail: pale tips on the tufts, strands down the tail's lit side
    mn = layers["mane"]; mm = mn[..., 3] > 0
    for y, x in zip(*np.nonzero(mm)):
        if y and not mm[y - 1, x]:
            mn[y, x, :3] = HAIR_PALE
    tl = layers["tail"]; tm = tl[..., 3] > 0
    tys, txs = np.nonzero(tm)
    for y in range(tys.min(), tys.max() + 1) if len(tys) else []:
        row = np.sort(txs[tys == y])
        if len(row) >= 2:
            tl[y, row[0] + (1 if len(row) > 2 else 0), :3] = HAIR_PALE if (y // 3) % 2 == 0 else HAIR[18]
    # hair strokes in the coat: short runs along the form, darker in the light, lighter in shadow
    r = np.random.default_rng(11)
    inner = ndimage.binary_erosion(coat, iterations=2)
    iy, ix = np.nonzero(inner)
    for i in r.permutation(len(iy))[: len(iy) // 45]:
        y, x = iy[i], ix[i]
        own = next(nm for nm in reversed(ORDER) if nm in SKIN and MASKS[nm][y, x])
        t = v[y, x]
        if t < 0.25 or t > 0.95:
            continue
        c = key(t - 0.16) if t > 0.55 else key(t + 0.16)
        dx, dy = ((-1, 0) if own == "barrel" else (1, 1) if own == "neck" else (0, 1))
        for s in range(3 + (i % 2)):
            yy, xx = y + dy * s, x + dx * s
            if 0 <= yy < 64 and 0 <= xx < 64 and inner[yy, xx] and layers[own][yy, xx, 3]:
                layers[own][yy, xx, :3] = c
    return layers


def assemble(layers):
    canvas = np.zeros((64, 64, 4), np.uint8)
    owner = np.full((64, 64), -1)
    for i, nm in enumerate(ORDER):
        m = layers[nm][..., 3] > 0
        canvas[m] = layers[nm][m]
        owner[m] = i
    glints = {(int(x), int(y)) for y, x in zip(*np.nonzero(isp("eye")))}
    for _ in range(2):                                              # no lone pixels inside a part (the eye excepted)
        for y in range(1, 63):
            for x in range(1, 63):
                o = owner[y, x]
                if o < 0 or (x, y) in glints:
                    continue
                nb = [tuple(canvas[y + j, x + i, :3]) for j, i in ((0, 1), (1, 0), (0, -1), (-1, 0)) if owner[y + j, x + i] == o]
                if len(nb) == 4 and tuple(canvas[y, x, :3]) not in nb:
                    vals, cnt = np.unique(np.array(nb), axis=0, return_counts=True)
                    canvas[y, x, :3] = vals[cnt.argmax()]
    finished = canvas.copy()
    out = canvas.copy()
    shadow = {}
    for y in range(64):
        for x in range(64):
            o = owner[y, x]
            if o < 0:
                continue
            me = ORDER[o]
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                yy, xx = y + dy, x + dx
                other = owner[yy, xx] if 0 <= yy < 64 and 0 <= xx < 64 else -1
                if other == o:
                    continue
                if other < 0 or (other < o and not (me in SKIN and ORDER[other] in SKIN)):
                    out[y, x, :3] = LINES.get(me, OUTLINE)
                    break
                if other < o and (me, ORDER[other]) in SHADOW_EDGES and (dy, dx) in ((1, 0), (0, -1)):
                    out[y, x, :3] = COAT[3]
                    shadow.setdefault(me, []).append((y, x))
                    break
    return out, finished, owner, shadow


if __name__ == "__main__":
    layers = build()
    standing, finished, owner, shadow = assemble(layers)
    (HERE / "parts").mkdir(exist_ok=True)
    for old in (HERE / "parts").glob("*.png"):
        old.unlink()
    meta = {"view": "E", "cell": 64, "camera": "art/models/fell_pony_cam.py render (part-ID pass), E_0", "order": ORDER, "parts": {}}
    for i, nm in enumerate(ORDER):
        L = layers[nm]
        vis = (L[..., 3] > 0) & (owner == i)
        L[vis, :3] = finished[vis, :3]
        for y, x in shadow.get(nm, []):
            L[y, x, :3] = COAT[3]
        pys, pxs = np.nonzero(L[..., 3])
        if not len(pys):
            continue
        x0, y0, x1, y1 = int(pxs.min()), int(pys.min()), int(pxs.max()) + 1, int(pys.max()) + 1
        Image.fromarray(L[y0:y1, x0:x1]).save(HERE / "parts" / f"{nm}.png")
        meta["parts"][nm] = {"file": f"parts/{nm}.png", "at": [x0, y0], "pivot": [x0 + (x1 - x0) // 2, y0]}
    Image.fromarray(standing).save(HERE / "standing_E.png")
    (HERE / "parts.json").write_text(json.dumps(meta, indent=1) + "\n")
    print("wrote", len(meta["parts"]), "parts, parts.json and standing_E.png")
