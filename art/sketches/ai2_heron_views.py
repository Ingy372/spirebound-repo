#!/usr/bin/env python3
"""AI2, the Heron King's other three standing views, from the east picture Jay approved (2026-12-27: "approve").
East is the approved file itself, untouched. West is that picture turned round. South and north are drawn new in
its colours: he is an upright bird, so south shows his front (pale breast between the folded wings, the beak coming
down toward us, an eye each side, the crown with its jewels) and north his back (the black plume down the neck, the
pale mantle, the slate wings meeting over the back, the dark tail hanging below).

  python art/sketches/ai2_heron_views.py   # -> .local/review/season2/heron_king/views/{frames/*_0.png, sample.png}
(the sample holds Tibia's flamingo and stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
EAST = ROOT / ".local" / "review" / "season2" / "heron_king" / "stand" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "heron_king" / "views"
CX = 38
PAL = {"#": (10, 12, 20), "a": (220, 224, 232), "b": (191, 196, 207), "h": (160, 168, 182), "e": (120, 130, 148),
       "c": (77, 89, 110), "f": (54, 64, 82), "s": (30, 36, 50), "k": (18, 22, 31), "g": (110, 74, 18),
       "i": (206, 160, 60), "o": (156, 108, 28), "z": (240, 204, 100), "x": (20, 11, 1),
       "v": (222, 170, 60), "t": (176, 128, 36), "w": (120, 84, 22)}
PALE = [PAL["e"], PAL["h"], PAL["b"], PAL["a"]]
SLATE = [PAL["k"], PAL["s"], PAL["f"], PAL["c"], PAL["e"]]
BLACK = [(4, 4, 6), PAL["#"], PAL["s"]]
BEAK = [PAL["g"], PAL["o"], PAL["i"], PAL["z"]]
LEGS = [PAL["w"], PAL["t"], PAL["v"]]


def tube(a, pts, widths, ramp, only=None):
    """a rounded form through the points, lit from the upper left: the ramp runs dark to light"""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            u = k / n
            cx, cy, w = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, w0 + (w1 - w0) * u
            for y in range(int(cy - w) - 1, int(cy + w) + 2):
                for x in range(int(cx - w) - 1, int(cx + w) + 2):
                    if 0 <= x < 64 and 0 <= y < 64 and (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= w * w:
                        if only is not None and not only(x, y):
                            continue
                        v = -((x + .5 - cx) + (y + .5 - cy)) / (1.42 * max(w, 1))        # +1 on the lit side
                        i = int(round((v + 1) / 2 * (len(ramp) - 1) + ((x * 3 + y * 5) % 7 == 0) * 0.4))
                        a[y, x] = (*ramp[max(0, min(len(ramp) - 1, i))], 255)


def leaning(east, back):
    """south (front) or north (back) on Tibia's lean: the feet at the lower right, the body up and to the left of
    them, the neck rising in a curve to a head at the upper left, as the flamingo is drawn in both views"""
    a = np.zeros_like(east)
    slate = lambda p: int(p[2]) > int(p[0]) and sum(int(v) for v in p[:3]) < 420
    # the legs, trailing down to the right, the far one first; three toes at each foot
    for (x0, y0, x1, y1, x2, y2), far in (((34, 49, 39, 55, 44, 60), True), ((38, 47, 44, 53, 50, 59), False)):
        ramp = [tuple(int(c * .7) for c in t) for t in LEGS] if far else LEGS
        tube(a, [(x0, y0), (x1, y1), (x2, y2)], [1.3, 1.5, 1.1], ramp)
        for dx, dy, i in ((-2, 2, 1), (-1, 1, 2), (0, 2, 1), (1, 1, 2), (2, 1, 1), (3, 2, 0), (-3, 3, 0), (1, 3, 0)):
            if 0 <= y2 + dy < 64:
                a[y2 + dy, x2 + dx] = (*ramp[i], 255)
    # the tail's dark tip beyond the rump
    tube(a, [(40, 45), (45, 49), (48 if back else 46, 52 if back else 50)], [4.2, 2.6, 1.2], BLACK + [PAL["f"]])
    # the body, leaning: from behind the folded wings cover it; from the front the pale breast shows below the axis
    body = np.zeros_like(a)
    tube(body, [(40, 45), (34, 40), (29, 35)], [5.6, 7.6, 6.4], PALE)
    for y, x in zip(*np.nonzero(body[..., 3])):
        side = (x - 34) + (y - 40)                                    # below-left of the body's axis is negative
        wing = True if back else (x - y) > -4 or side > 5
        if back and (x + y) < 66 and (x - y) in range(-9, 0):         # the pale mantle between the shoulders
            wing = False
        if wing:
            t = east[min(49, max(36, y + 2)), min(44, max(17, x - 6))]  # the east wing's own hand-laid feathers
            body[y, x] = t if t[3] and slate(t) else (*SLATE[2], 255)
            if not back and (x - y) == -3 and side <= 5:
                body[y, x] = (*PAL["e"], 255)                         # the wing's lit edge against the breast
    m = body[..., 3] > 0
    a[m] = body[m]
    # the neck: an S-curve up from the shoulders; from behind the black plume runs down it
    npts = [(28, 33), (25, 28), (26, 22), (24, 17)] if not back else [(28, 33), (26, 27), (25, 22), (23, 17)]
    tube(a, npts, [3.0, 2.6, 2.4, 2.4], PALE)
    if back:
        tube(a, [(27.5, 31), (26.5, 26), (25.5, 21), (24, 16)], [1.3, 1.2, 1.2, 1.4], BLACK)
    # the head: pale face and black cap from the front, the black cap and plume from behind; the beak
    hx, hy = (23.5, 15.5) if not back else (22.5, 15)
    tube(a, [(hx, hy), (hx + .1, hy)], [3.7, 3.7], BLACK if back else PALE)
    if back:
        tube(a, [(19.5, 15), (15.5, 14), (11.5, 12.5)], [1.5, 1.1, 0.6], BEAK)       # pointing away, to the left and a little up
        for x, y in ((20, 17), (21, 18), (19, 16)):
            a[y, x] = (*PAL["b"], 255)                                                # a sliver of pale cheek
    else:
        tube(a, [(hx + 1.5, hy - 2.5), (hx + 2.6, hy - 1)], [2.2, 1.8], BLACK)        # the cap, on the far side
        tube(a, [(21.5, 17.5), (18, 21.5), (14.5, 25.5)], [1.7, 1.3, 0.6], BEAK)      # coming down toward us
        for x, y in ((20, 15), (24, 18)):                                            # an eye each side of the beak
            a[y, x] = (*PAL["x"], 255)
        a[14, 20] = (*PAL["z"], 255)
    # the crown, his own pixels, set on the head
    for y in range(7, 15):
        for x in range(38, 49):
            if east[y, x, 3]:
                q = east[y, x].copy()
                if back and int(q[0]) > 150 and int(q[1]) < 80:
                    q[:3] = PAL["o"]
                a[y - 3, x - (20 if not back else 21)] = q
    # the dark line round him, last (the legs carry none, as in the east picture)
    op = a[..., 3] > 0
    gold = op & (a[..., 0].astype(int) > a[..., 2].astype(int) + 40)
    legs = gold & (np.indices((64, 64))[0] > 46)
    pd = np.pad(op & ~legs, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*PAL["#"], 255)
    return a


def view(east, back):
    return leaning(east, back)


def main():
    east = np.array(Image.open(EAST).convert("RGBA"))
    fr = {"E": east, "S": view(east, False), "W": np.ascontiguousarray(east[:, ::-1]), "N": view(east, True)}
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    for d, f in fr.items():
        Image.fromarray(f).save(OUT / "frames" / f"{d}_0.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        fl = {d: np.array(C._canvas([C.tibia_look(212).frames[d][0]], 64)[0]) for d in "ESWN"}
    Z = 5
    im = Image.new("RGBA", (16 + 4 * (64 * Z + 8), 30 + 70 + 2 * (64 * Z + 22)), (128, 128, 128, 255))
    dr = ImageDraw.Draw(im)
    dr.text((12, 6), "The Heron King standing: east (approved), south, west, north. Game size first, then enlarged; Tibia's flamingo below.", fill=(255, 255, 255))
    for i, d in enumerate("ESWN"):
        x = 12 + i * (64 * Z + 8)
        im.alpha_composite(Image.fromarray(fr[d]), (x, 26))
        dr.text((x + 70, 50), {"E": "east (approved, untouched)", "S": "south: NEW", "W": "west: east turned round", "N": "north: NEW"}[d], fill=(255, 255, 255))
        im.alpha_composite(Image.fromarray(fr[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96))
        im.alpha_composite(Image.fromarray(fl[d]).resize((64 * Z, 64 * Z), Image.NEAREST), (x, 96 + 64 * Z + 20))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
