#!/usr/bin/env python3
"""PL4, the Grey Foreman (east and south, standing) stood on Tibia's stone golem, the way Duskfang was stood on the
war wolf (Jay, 2026-12-25, on the one built over our granite warden: "am i seeing a pickaxe and a spear in this
image...? ... i cant tell which direction he is facing"; art/JAY_SAID.md).

The golem's frames are read from the local Tibia files when this runs; nothing made from them is committed (pictures
go under .local/). The golem's: the stone body and limbs. Ours: the warm granite coat in whole tone steps, the iron
lamp helmet with its peak and lamp on the side he faces, one lit eye slit on that side, pale quartz veins, and ONE
pickaxe, upright, in the hand he holds out ahead of him. No spear anywhere.

  python art/sketches/pl4_foreman_pick.py      # -> .local/review/pl4/foreman_pick/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
import pl4_three_back as T  # noqa: E402
from pl4_cousins_finish import FIST, FISTP, H, IRONR, LAMP, LAMPP, LINE, edge, font, lum, patch  # noqa: E402

OUT = T.ROOT / ".local" / "review" / "pl4" / "foreman_pick"
STONE_GOLEM = 67
GRANITE = H("#241c1c #3a2e2c #54443f #6f5d55 #8c796e #a9968a #c8b8aa #e6dccf")
AMBER = ((255, 176, 48), (255, 242, 160))


def golem(view):
    import construct as C
    return np.array(C.tibia_look(STONE_GOLEM).frames[view][0]).copy()


def pick(a, foot, eye, reach=8.5):
    """The haft from its foot up to the eye of the head, and the head across its top: two arms that droop a little."""
    T.haft(a, eye, foot)
    ux, uy = foot[0] - eye[0], foot[1] - eye[1]
    n = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / n, uy / n
    px, py = uy, -ux
    arm = lambda s, k, d: (eye[0] + s * px * k + ux * d, eye[1] + s * py * k + uy * d)   # noqa: E731
    T.pick_head(a, eye, arm(1, reach, 2.4), arm(-1, reach, 2.4), (arm(1, reach * .5, .2), arm(-1, reach * .5, .2)))


# where things sit in each view: the helmet covers the head above `brim`; the peak and lamp are on the facing side
PLAN = {"E": dict(head=(8, 3, 24, 23), brim=11, peak=[(21, 11), (22, 11), (23, 12), (24, 12), (25, 13)], lamp=(19, 5),
                  eyes=[(19, 14), (20, 14), (21, 14)], socket=(11, 12, 22, 20), foot=(46, 31), eye=(46, 5), fist=(44, 15),
                  veins=[[(30, 24), (33, 27), (32, 31)], [(40, 36), (44, 39), (43, 43)], [(52, 44), (55, 48)], [(20, 38), (24, 42)]]),
        "S": dict(head=(3, 7, 24, 23), brim=12, peak=[], lamp=(11, 8), eyes=[(11, 17), (12, 17), (17, 17), (18, 17)],
                  socket=(9, 13, 21, 21), foot=(53, 49), eye=(53, 17), fist=(51, 38),
                  veins=[[(28, 22), (31, 25), (30, 29)], [(38, 34), (41, 38)], [(46, 46), (48, 50)], [(22, 34), (24, 38)]])}


def foreman(view):
    w = golem(view)
    a = w.copy()
    op = w[..., 3] > 0
    l = np.array([[lum(w[y, x]) for x in range(64)] for y in range(64)])
    line = op & (l < 34)
    fur = op & ~line
    lo, hi = np.percentile(l[fur], 3), np.percentile(l[fur], 97)
    k = np.clip(np.rint((l - lo) / (hi - lo) * 7), 0, 7).astype(int)
    P = PLAN[view]
    x0, y0, x1, y1 = P["head"]
    for y, x in zip(*np.nonzero(fur)):
        a[y, x, :3] = GRANITE[k[y, x]]
    sx0, sy0, sx1, sy1 = P["socket"]                       # the golem's own face goes: plain stone, a tone darker
    for y in range(sy0, sy1):
        for x in range(sx0, sx1):
            if fur[y, x]:
                a[y, x, :3] = GRANITE[max(1, min(5, k[y, x]) - 1)]
    for y in range(y0, P["brim"]):                         # the iron helmet over the top of the head
        for x in range(x0, x1):
            if fur[y, x]:
                a[y, x, :3] = IRONR[max(1, min(len(IRONR) - 1, k[y, x] * (len(IRONR) - 1) // 7))]
    for x in range(x0, x1):                                # its brim, a dark band with a lit lip
        if op[P["brim"], x]:
            a[P["brim"], x, :3] = IRONR[1]
            if op[P["brim"] - 1, x] and not line[P["brim"] - 1, x]:
                a[P["brim"] - 1, x, :3] = IRONR[-1]
    for x, y in P["peak"]:                                 # the peak, out over the side he faces
        a[y, x] = (*IRONR[3], 255)
    for x, y in P["eyes"]:
        a[y, x] = (*AMBER[0], 255)
        if a[y - 1, x, 3]:
            a[y - 1, x, :3] = LINE
    for pts in P["veins"]:                                 # quartz veins
        for q0, q1 in zip(pts, pts[1:]):
            n = max(abs(q1[0] - q0[0]), abs(q1[1] - q0[1]))
            for i in range(n + 1):
                x, y = round(q0[0] + (q1[0] - q0[0]) * i / n), round(q0[1] + (q1[1] - q0[1]) * i / n)
                if fur[y, x]:
                    a[y, x, :3] = (232, 222, 204)
    pick(a, P["foot"], P["eye"])
    patch(a, *P["fist"], FIST, FISTP)
    patch(a, *P["lamp"], LAMP, LAMPP)
    return edge(a)


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    new = {v: foreman(v) for v in "ES"}
    for v, f in new.items():
        Image.fromarray(f).save(OUT / f"foreman_{v}.png")
    im = Image.new("RGBA", (1100, 640), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), "The Grey Foreman: facing east, then facing south", fill="white", font=font(19))
    d.text((20, 40), "GAME SIZE: new", fill="white", font=font(12))
    d.text((330, 40), "game size: Tibia's stone golem, which he stands on", fill="white", font=font(12))
    for j, v in enumerate("ES"):
        im.alpha_composite(cell(new[v], 1), (20 + j * 74, 58))
        im.alpha_composite(cell(new[v], 2), (170 + j * 0, 58)) if j == 0 else None
        im.alpha_composite(cell(golem(v), 1), (330 + j * 74, 58))
    for j, v in enumerate("ES"):
        d.text((20 + j * 400, 196), "enlarged: facing " + ("east" if v == "E" else "south"), fill="white", font=font(14))
        im.alpha_composite(cell(new[v], 6), (20 + j * 400, 218))
        im.alpha_composite(cell(golem(v), 3), (820, 218 + j * 200))
    d.text((820, 196), "the stone golem", fill="white", font=font(14))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
