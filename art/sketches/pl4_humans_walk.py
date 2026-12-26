#!/usr/bin/env python3
"""PL4, the Iron Shade and Patrolman Teodric: the other three views and the walk, after Jay's yes to each east
picture ("approve pl4-iron-shade-east", "approve pl4-patrolman-teodric-east", 2026-12-25).

  shade    empty black plate; the helm floats above the collar on violet fire; lightning between the gauntlets,
           which flickers from step to step
  teodric  Old Teodric before he came home: grey hair, white beard, bandaged head, arm in a sling, leaning on a
           broken halberd, the patrol's red coat

Everything added rides on the body: its place on each step is found by matching the body under it. The bases are
read from the local Tibia files when this runs and nothing made from them is committed.

  python art/sketches/pl4_humans_walk.py [shade] [teodric]     # -> .local/review/pl4/<name>_walk/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, spike  # noqa: E402
from pl4_drowned_east import inside, tone  # noqa: E402
from pl4_drowned_walk import publish, sh  # noqa: E402
from pl4_samples import BLACK, VIO, COAT, WHITE, WOOD, IRON, MAROON, HAIRD, LEATH, human  # noqa: E402
from pl4_vault_giant import _gray, ride  # noqa: E402

_LOOK = {}
SPAN = {}
POS = {}


def base(look, view, step=0):
    if look not in _LOOK:
        import construct as C
        _LOOK[look] = C.tibia_look(look)
    return np.array(_LOOK[look].frames[view][step]).copy()


def read(w):
    kind = np.full((64, 64), "", "U6")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(w[..., 3] > 0)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        kind[y, x] = "line" if l < 30 else human(h * 360, s, v, x, y)
    return kind, lum


def paint(a, kind, lum, ramps, key, step):
    for k, (ramp, lo, hi) in ramps.items():
        m = np.isin(kind, k.split("+"))
        if not m.any():
            continue
        if step == 0 or (key, k) not in SPAN:
            SPAN[key, k] = (np.percentile(lum[m], 4), np.percentile(lum[m], 96))
        p0, p1 = SPAN[key, k]
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "line", :3] = LINE


def body_off(look, view, step, w, c=(42, 46)):
    if not step:
        return (0, 0)
    return ride(_gray(base(look, view, 0)), _gray(w), c, 4, 6)


def rim(a, before, keep=None):
    mine = (a != before).any(2) & (a[..., 3] > 0)
    if keep is not None:
        mine &= keep
    pd = np.pad(mine, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & (a[..., 3] == 0)] = (*LINE, 255)


# ---------------------------------------------------------------- the Iron Shade
HELM0 = [(33, 27), (36, 24), (41, 23), (45, 25), (46, 29), (45, 34), (41, 36), (36, 35), (33, 32)]      # round (39.5, 29.5)
SHADE = {
    "E": dict(head=lambda x, y: (y <= 43 and x <= 45 and x + y <= 87) or (y <= 41 and x <= 49), helm=(39.5, 29.5), collar=(42, 43), flip=False,
              slit=[(x, 29) for x in range(40, 46)], bolt=[(47, 52), (51, 49), (50, 46), (55, 44), (53, 41), (57, 39), (54, 37), (51, 38)]),
    "W": dict(head=lambda x, y: 27 <= x <= 42 and y <= 44 and (x <= 40 or y <= 34), helm=(34.5, 29.5), collar=(36, 43), flip=True,
              slit=[(x, 29) for x in range(29, 35)], bolt=[(37, 57), (33, 54), (34, 51), (29, 49), (31, 46), (27, 44), (30, 42)]),
    "S": dict(head=lambda x, y: 31 <= x <= 45 and y <= 45, helm=(38.5, 29.5), collar=(39, 42), flip=False,
              slit=[(x, 30) for x in range(35, 43)], bolt=[(31, 47), (35, 50), (38, 48), (42, 52), (46, 49), (50, 51), (53, 48)]),
    "N": dict(head=lambda x, y: 29 <= x <= 44 and y <= 41, helm=(36.5, 28.5), collar=(37, 40), flip=False,
              slit=[], bolt=[(28, 47), (26, 45), (27, 43)]),
}


def shade(view, step=0):
    V = SHADE[view]
    w = base(268, view, step)
    a = w.copy()
    kind, lum = read(w)
    paint(a, kind, lum, {"cloth+metal+hair+skin+leath": (BLACK, 1, 5)}, ("shade", view), step)
    dx, dy = body_off(268, view, step, w)
    POS["shade", view, step] = (dx, dy)
    for y in range(64):
        for x in range(64):
            if a[y, x, 3] and V["head"](x - dx, y - dy):
                if view in "NS" and y - dy >= V["collar"][1] - 5:
                    a[y, x, :3] = BLACK[0] if kind[y, x] != "line" else LINE   # the dark inside of the empty collar
                else:
                    a[y, x] = 0                                      # nobody inside
    before = a.copy()
    cx, cy = V["collar"][0] + dx, V["collar"][1] + dy
    m = -1 if V["flip"] else 1
    for pts, w0 in (([(0, 0), (-1 * m, -5), (-3 * m, -8)], 3.4), ([(2 * m, -1), (2 * m, -5), (1 * m, -7)], 2.4), ([(-2 * m, 1), (-4 * m, -3)], 2.0)):
        lick = (1 if step % 2 else 0)                                # the fire licks from step to step
        pts = [(cx + p[0], cy + p[1] - (lick if i == len(pts) - 1 else 0)) for i, p in enumerate(pts)]
        spike(a, pts, w0, 1.0, (VIO[1], VIO[2], VIO[3]))
    a[cy - 3, cx] = (*VIO[0], 255)
    a[cy - 2, cx] = (*VIO[0], 255)
    hx, hy = V["helm"]
    helm = [((79 - p[0] if V["flip"] else p[0]) + hx - 39.5 + dx, p[1] + hy - 29.5 + dy) for p in HELM0]
    for y in range(64):
        for x in range(64):
            if inside(helm, x + .5, y + .5):
                a[y, x] = (*tone(BLACK, 0.95 - ((x - (hx - 6 + dx)) * .03 + (y - (hy - 6.5 + dy)) * .07), 1, 5), 255)
    n = len(V["slit"])
    for i, (x, y) in enumerate(V["slit"]):                           # the eye-slit, fire behind it
        bright = i >= n - 2 if not V["flip"] else i < 2
        if view == "S":
            bright = i in (2, 5)
        a[y + dy, x + dx, :3] = VIO[0] if bright else VIO[2]
    if not V["slit"]:
        for y in range(int(hy - 4 + dy), int(hy + 5 + dy)):          # the back of the helm: its ridge
            a[y, int(hx + dx), :3] = BLACK[5]
    crest = [(hx - 1.5, hy - 5.5), (hx - 4.5, hy - 8.5), (hx - 6.5, hy - 9.5)] if not V["flip"] else [(hx + 1.5, hy - 5.5), (hx + 4.5, hy - 8.5), (hx + 6.5, hy - 9.5)]
    spike(a, [(round(p[0] + dx), round(p[1] + dy)) for p in crest], 2.2, 1.0, (BLACK[5], BLACK[3], BLACK[1]))
    yy, xx = np.mgrid[0:64, 0:64]
    rim(a, before, yy <= hy + 8 + dy)                                # dark rim on helm and fire, the bolt glows bare
    bolt = [(x + dx + ((1 if (i + step) % 2 else 0) if 0 < i < len(V["bolt"]) - 1 and step else 0), y + dy) for i, (x, y) in enumerate(V["bolt"])]
    for (x0, y0), (x1, y1) in zip(bolt, bolt[1:]):                   # lightning between the gauntlets
        k = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(k + 1):
            x, y = round(x0 + (x1 - x0) * i / k), round(y0 + (y1 - y0) * i / k)
            if 0 <= x < 63 and 0 <= y < 63:
                a[y, x] = (*VIO[0], 255)
                for ex, ey in ((1, 0), (0, 1)):
                    if not a[y + ey, x + ex, 3]:
                        a[y + ey, x + ex] = (*VIO[2], 255)
    return a


# ---------------------------------------------------------------- Patrolman Teodric
TEO = {
    "E": dict(band=(31, 43, 35), tilt=lambda x: 1 if x < 35 else 0, blood=[(38, 36), (39, 35)], beard=[(40, 42), (41, 42), (42, 42), (43, 42), (40, 43), (41, 43), (42, 43)],
              sling=[(42, 45), (47, 44), (49, 49), (44, 50)], hand=[(47, 48), (47, 49)], haft=[(50, 33), (56, 43), (62, 55)], blade=[(51, 32), (55, 29), (57, 31), (54, 34)]),
    "S": dict(band=(33, 44, 34), tilt=lambda x: 0, blood=[(40, 35), (41, 34)], beard=[(37, 44), (38, 44), (39, 44), (40, 44), (38, 45), (39, 45)],
              sling=[(39, 46), (45, 45), (47, 50), (41, 51)], hand=[(45, 49), (46, 49)], haft=[(29, 36), (34, 47), (40, 61)], blade=[(30, 35), (27, 32), (25, 34), (28, 37)]),
    "W": dict(band=(31, 43, 36), tilt=lambda x: 1 if x > 39 else 0, blood=[(34, 37)], beard=[(31, 44), (32, 44), (32, 45)],
              sling=[(35, 47), (40, 46), (41, 51), (36, 52)], hand=[(36, 50), (36, 51)], haft=[(27, 40), (35, 50), (44, 61)], blade=[(28, 39), (25, 36), (23, 38), (26, 41)]),
    "N": dict(band=(33, 44, 34), tilt=lambda x: 0, blood=[], beard=[], sling=None, hand=[], strap=[(35, 43), (44, 47)],
              haft=[(47, 33), (53, 43), (60, 55)], blade=[(48, 32), (52, 29), (54, 31), (51, 34)]),
}


def teodric(view, step=0):
    V = TEO[view]
    w = base(131, view, step)
    a = w.copy()
    kind, lum = read(w)
    kind[(kind == "metal") & (lum > 125)] = "cloth"                  # the sword is lost with the patrol
    paint(a, kind, lum, {"cloth": (COAT, 1, 4), "hair": (WHITE, 0, 3), "leath": (WOOD, 0, 2), "metal": (IRON, 1, 4)}, ("teo", view), step)
    dx, dy = body_off(131, view, step, w)
    hd = body_off(131, view, step, w, (38, 38))                      # the head bobs on its own
    POS["teo", view, step] = (dx, dy)
    before = a.copy()
    for x, y in V["beard"]:
        if a[y + hd[1], x + hd[0], 3]:
            a[y + hd[1], x + hd[0], :3] = WHITE[3 if (x + y) % 2 else 2]
    x0, x1, by = V["band"]
    for x in range(x0, x1 + 1):                                      # the bandage round his bare head
        for k in (0, 1):
            yy = by + k + V["tilt"](x) + hd[1]
            xx = x + hd[0]
            if a[yy, xx, 3] and kind[yy, xx] in ("hair", "skin"):
                a[yy, xx, :3] = (246, 242, 230) if k == 0 else (214, 206, 190)
                if k == 1 and a[yy + 1, xx, 3] and kind[yy + 1, xx] == "hair":
                    a[yy + 1, xx, :3] = WHITE[0]
    for x, y in V["blood"]:
        a[y + hd[1], x + hd[0], :3] = (176, 40, 34)
    if V["sling"]:
        S = [(p[0] + dx, p[1] + dy) for p in V["sling"]]
        for y in range(64):
            for x in range(64):
                if inside(S, x + .5, y + .5) and a[y, x, 3]:
                    a[y, x, :3] = (236, 232, 220) if (x - dx + y - dy) % 5 else (196, 190, 176)
        sx, sy = V["sling"][0]
        for i in range(6):                                           # its strap up to the neck
            x, y = sx + i // 2 + dx, sy - 1 - i // 2 + dy
            if a[y, x, 3]:
                a[y, x, :3] = (214, 208, 194)
        for x, y in V["hand"]:
            a[y + dy, x + dx, :3] = (226, 186, 150)
    else:
        (sx0, sy0), (sx1, sy1) = V["strap"]
        for i in range(sx1 - sx0 + 1):                               # the sling's strap across his back
            x, y = sx0 + i + dx, round(sy0 + (sy1 - sy0) * i / (sx1 - sx0)) + dy
            if a[y, x, 3]:
                a[y, x, :3] = (214, 208, 194)
    haft = (WOOD[3], WOOD[2], WOOD[0])
    lean = (1, 0) if step in (2, 3, 6, 7) else (0, 0)                # the crutch is planted, then swung forward
    top = (V["haft"][0][0] + dx, V["haft"][0][1] + dy)
    pts = [top, (V["haft"][1][0] + dx, V["haft"][1][1] + dy), (min(61, V["haft"][2][0] + lean[0]), min(61, V["haft"][2][1]))]
    spike(a, pts, 2.4, 2.4, haft)
    spike(a, [top, (top[0] - 2, top[1] - 3), (top[0] - 1, top[1] - 5)], 2.2, 1.0, haft)
    spike(a, sh(V["blade"], (dx, dy)), 3.0, 1.2, (IRON[5], IRON[3], IRON[1]))
    rim(a, before)
    return a


# ---------------------------------------------------------------- Ironpurse
PURSE = {
    "E": dict(box=[(21, 36), (30, 26), (37, 32), (28, 42)], front=True, rag=(30, 40, 37, lambda i: -(i // 4)), lock=[(29, 34), (30, 33)],
              straps=[((36, 42), (48, 49)), ((34, 46), (44, 53))], buckle=[(42, 46), (43, 47)],
              haft=[(47, 49), (51, 44), (55, 38)], blade=[(53, 36), (57, 33), (61, 36), (61, 41), (58, 42), (56, 39)], edge=(61, 36, 42)),
    "S": dict(box=[(28, 31), (42, 25), (47, 33), (33, 39)], front=True, rag=(33, 43, 35, lambda i: 0), lock=[(38, 30), (39, 30)],
              straps=[((40, 46), (50, 50)), ((38, 49), (48, 54))], buckle=[(45, 48), (46, 49)],
              haft=[(54, 46), (56, 40), (57, 34)], blade=[(55, 32), (58, 29), (61, 32), (61, 37), (59, 38), (57, 35)], edge=(61, 32, 38)),
    "N": dict(box=[(38, 41), (48, 37), (54, 46), (44, 50)], front=False, rag=(31, 41, 36, lambda i: 0), lock=[],
              straps=[], buckle=[],
              haft=[(53, 50), (56, 44), (58, 39)], blade=[(56, 37), (59, 34), (61, 37), (61, 42), (59, 42), (58, 40)], edge=(61, 37, 43)),
    "W": dict(box=[(45, 31), (55, 36), (52, 45), (42, 40)], front=False, rag=(33, 43, 37, lambda i: 0), lock=[(49, 37), (50, 38)],
              straps=[((36, 46), (46, 52))], buckle=[(41, 49)],
              haft=[(41, 53), (37, 47), (34, 41)], blade=[(36, 39), (32, 36), (28, 39), (28, 44), (31, 45), (33, 42)], edge=(28, 39, 45)),
}


def purse(view, step=0):
    V = PURSE[view]
    w = base(129, view, step)
    a = w.copy()
    kind, lum = read(w)
    paint(a, kind, lum, {"cloth": (MAROON, 0, 4), "hair": (HAIRD, 0, 3), "leath": (LEATH, 0, 3), "metal": (IRON, 0, 3)}, ("purse", view), step)
    dx, dy = body_off(129, view, step, w)
    hd = body_off(129, view, step, w, (37, 39))
    POS["purse", view, step] = (dx, dy)
    before = a.copy()
    B = [(p[0] + dx, p[1] + dy) for p in V["box"]]
    L1 = ((B[1][0] - B[0][0]) ** 2 + (B[1][1] - B[0][1]) ** 2) ** 0.5
    L2 = ((B[2][0] - B[1][0]) ** 2 + (B[2][1] - B[1][1]) ** 2) ** 0.5
    ax, ay = (B[1][0] - B[0][0]) / L1, (B[1][1] - B[0][1]) / L1
    bx, by = (B[2][0] - B[1][0]) / L2, (B[2][1] - B[1][1]) / L2
    for y in range(64):
        for x in range(64):
            if not inside(B, x + .5, y + .5):
                continue
            if V["front"] and before[y, x, 3] and kind[y, x] in ("hair", "skin", "line") and y - hd[1] <= 46:
                continue                                             # his head stays in front of the box
            t = ((x - B[0][0]) * ax + (y - B[0][1]) * ay) / L1
            u = ((x - B[1][0]) * bx + (y - B[1][1]) * by) / L2
            if abs(t - 0.2) < 0.07 or abs(t - 0.8) < 0.07 or u < 0.08 or u > 0.92:
                a[y, x] = (*tone(IRON, 0.75 - u * 0.5, 1, 5), 255)   # the iron bands and edges
            else:
                a[y, x] = (*tone(WOOD, 0.9 - u * 0.75 - (0.2 if int(u * 11) % 3 == 0 else 0), 0, 3), 255)
    for i, (x, y) in enumerate(V["lock"]):
        a[y + dy, x + dx, :3] = (240, 200, 90)
    x0, x1, ry, tilt = V["rag"]
    for x in range(x0, x1 + 1):                                      # a red rag round his brow
        yy, xx = ry + tilt(x - x0) + hd[1], x + hd[0]
        if a[yy, xx, 3] and kind[yy, xx] == "hair" and not inside(B, xx + .5, yy + .5) or (V["front"] and a[yy, xx, 3] and kind[yy, xx] == "hair"):
            a[yy, xx, :3] = (170, 40, 34)
    for (sx0, sy0), (sx1, sy1) in V["straps"]:                       # leather straps hold the box tight
        n = sx1 - sx0
        for i in range(n + 1):
            x, y = sx0 + i + dx, round(sy0 + (sy1 - sy0) * i / n) + dy
            if a[y, x, 3] and kind[y, x] in ("cloth", "leath"):
                a[y, x, :3] = WOOD[3]
                if a[y + 1, x, 3] and kind[y + 1, x] in ("cloth", "leath"):
                    a[y + 1, x, :3] = WOOD[0]
    for x, y in V["buckle"]:
        a[y + dy, x + dx, :3] = (240, 200, 90)
    spike(a, sh(V["haft"], (dx, dy)), 2.2, 2.2, (WOOD[3], WOOD[2], WOOD[0]))
    BL = [(min(62, max(1, p[0] + dx)), p[1] + dy) for p in V["blade"]]
    bx0 = min(p[0] for p in BL)
    for y in range(64):
        for x in range(64):
            if inside(BL, x + .5, y + .5):
                a[y, x] = (*tone(IRON, 0.35 + abs(x - (bx0 if V["edge"][0] > 40 else bx0 + 8)) * .08 - (y - BL[1][1]) * .03, 2, 5), 255)
    ex, ey0, ey1 = V["edge"]
    for y in range(ey0, ey1):
        if a[y + dy, min(62, max(1, ex + dx)), 3]:
            a[y + dy, min(62, max(1, ex + dx)), :3] = IRON[5]        # the edge
    rim(a, before)
    return a


WHO = {"purse": ("Ironpurse", purse, "samples/purse/E_0.png"), "shade": ("The Iron Shade", shade, "samples/shade/E_0.png"), "teodric": ("Patrolman Teodric", teodric, "samples/teodric/E_0.png")}


def main(names):
    for n in names:
        title, fn, old = WHO[n]
        out = ROOT / ".local" / "review" / "pl4" / f"{n}_walk"
        fr = publish(title, fn, out)
        o = np.array(Image.open(ROOT / ".local/review/pl4" / old).convert("RGBA"))
        print(n, "east standing vs the approved picture: %d of 4096 pixels differ" % int((o != fr["E", 0]).any(2).sum()))
        z = Image.new("RGB", (9 * 192, 4 * 160), (128, 128, 128))
        for r_, v in enumerate("NESW"):
            for i in range(9):
                c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
                c.alpha_composite(Image.fromarray(fr[v, i]))
                z.paste(c.crop((16, 20, 64, 60)).resize((192, 160), Image.NEAREST).convert("RGB"), (i * 192, r_ * 160))
        z.save(out / "zoom.png")


if __name__ == "__main__":
    main(sys.argv[1:] or list(WHO))
