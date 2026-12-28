#!/usr/bin/env python3
"""The horse's war armour in the other three directions standing (south, west, north), after Jay's "approve" of
east (2026-12-28). The same four pieces in the same steel, gold edge and red lining as east (hl22_horse_armour):
the crinet of overlapping lames down the neck, the chanfron on the face, the peytral round the chest in lapping
plates, the crupper over the rump with its scalloped edge. Each is laid on Jay's approved dun horse's own standing
picture for that direction (local only: those are built on Tibia's frames); the horse's outline, eye, saddle cloth
and reins stay as they are. From behind (north) the chest is hidden, so there is no peytral, and the face plate
shows as the poll plate between the ears.

  python art/sketches/hl27_armour_views.py     # -> .local/review/hl21/war_armour/views/
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hl21_horse_skins as H  # noqa: E402
import hl22_horse_armour as A  # noqa: E402

FRAMES = H.BASE.parent
OUT = H.OUT / "war_armour" / "views"
STEEL, GOLD, RED = A.STEEL, A.GOLD, A.RED
# per direction, per plate: its outline on that picture; for plates made of lames, the line they are stacked along and how many
PLATES = {
    "W": {
        "crinet": dict(poly=[(15, 27), (20, 27), (26, 30), (31, 34), (31, 40), (26, 42), (21, 41), (17, 37), (15, 33)], axis=((30, 38), (16, 29)), lames=5),
        "chanfron": dict(poly=[(8, 30), (13, 29), (15, 33), (13, 38), (11, 44), (7, 44), (7, 37)]),
        "peytral": dict(poly=[(17, 40), (23, 42), (29, 43), (30, 49), (27, 53), (21, 53), (17, 48)], axis=((23, 41), (24, 53)), lames=3),
        "crupper": dict(poly=[(49, 33), (55, 34), (59, 38), (60, 46), (57, 51), (49, 51)], scallop=49),
    },
    "S": {
        "crinet": dict(poly=[(24, 36), (31, 36), (38, 40), (38, 47), (33, 48), (27, 46), (22, 42)], axis=((34, 38), (27, 46)), lames=4),
        "chanfron": dict(poly=[(23, 49), (31, 48), (32, 53), (30, 59), (25, 59), (22, 54)]),
        "peytral": dict(poly=[(39, 40), (47, 40), (50, 45), (48, 51), (42, 52), (39, 47)], axis=((43, 40), (45, 52)), lames=3),
        "crupper": dict(poly=[(33, 11), (42, 10), (48, 13), (49, 19), (44, 18), (36, 18), (32, 17)]),
    },
    "N": {
        "crinet": dict(poly=[(30, 16), (42, 18), (45, 24), (44, 32), (36, 32), (31, 26)], axis=((40, 32), (36, 16)), lames=5),
        "chanfron": dict(poly=[(31, 7), (44, 6), (47, 10), (45, 15), (34, 15), (30, 11)]),
        "crupper": dict(poly=[(35, 50), (52, 50), (56, 54), (54, 60), (40, 61), (35, 56)], scallop=59),
    },
}


def masks(base, plates):
    op = base[..., 3] > 0
    pd = np.pad(op, 1)
    rim = op & ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    blueish = lambda c: int(c[2]) > int(c[0]) + 6 and int(c[2]) > int(c[1])
    out = {}
    for name, p in plates.items():
        im = Image.new("L", (64, 64), 0)
        ImageDraw.Draw(im).polygon(p["poly"], fill=255)
        m = (np.array(im) > 0) & op & ~rim
        for y, x in zip(*np.nonzero(m)):
            c = base[y, x, :3]
            s = int(c[0]) + int(c[1]) + int(c[2])
            if s < 60:                                                   # the horse's own inner lines stay
                m[y, x] = False
            if s > 560 and name == "chanfron":                           # the eye's light pixel
                m[y, x] = False
            if H.is_red(c) and name != "peytral":                        # the cloth, reins and bridle lie over the plates
                m[y, x] = False
            if name == "crinet" and blueish(c) and s < 330:              # the mane falls over the neck plates
                m[y, x] = False
            if "scallop" in p and y >= p["scallop"] - (1 if x % 4 in (0, 3) else 0):
                m[y, x] = False
        out[name] = m
    return out


def armour(base, plates):
    a = base.copy()
    ms = masks(base, plates)
    every = np.zeros((64, 64), bool)
    tone = lambda t: STEEL[max(0, min(5, int(round(t))))]
    for name, m in ms.items():
        if not m.any():
            continue
        every |= m
        edge = A.ring(m)
        ys, xs = np.nonzero(m)
        cy, cx = ys.mean(), xs.mean()
        p = plates[name]
        for y, x in zip(ys, xs):
            lit = -((x - cx) + (y - cy)) * 0.17                          # light from the upper left, as on the east picture
            if "axis" in p:
                (ax, ay), (bx, by) = p["axis"]
                ln = math.hypot(bx - ax, by - ay)
                s = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ln / ln * p["lames"]
                q = s - math.floor(s)
                t = 2.7 + lit
                if q > 0.74:
                    t = 4.4 + lit * 0.5                                  # each lame's light upper edge
                elif q < 0.2:
                    t = 0                                                # its dark edge, under the next
            else:
                t = 3.2 + lit + (1.0 if not m[y - 1, x] else 0) - (1.2 if name == "chanfron" and not m[y + 1, x] else 0)
            c = tone(t)
            if edge[y, x] and name != "chanfron" and (not m[y + 1, x] or (name == "crinet" and not m[y, x + 1])):
                c = GOLD[1] if (x + y) % 3 else GOLD[0]                  # the thin gold edge
            a[y, x, :3] = c
        for y, x in zip(ys, xs):                                         # the red lining under the lower edge
            if name in ("peytral", "crupper") and y + 1 < 64 and not m[y + 1, x] and base[y + 1, x, 3] \
                    and int(base[y + 1, x, :3].astype(int).sum()) >= 60 and not every[y + 1, x] and not H.is_red(base[y + 1, x, :3]):
                a[y + 1, x, :3] = RED[1] if x % 2 else RED[0]
                every[y + 1, x] = True
    return a, every


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    east = np.array(Image.open(H.OUT / "war_armour" / "frames" / "E_0_0.png").convert("RGBA"))
    cell = lambda fr, z: Image.alpha_composite(Image.new("RGBA", (64, 64), H.GREY), Image.fromarray(fr)).resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")
    views = {"E": east}
    for d, plates in PLATES.items():
        base = np.array(Image.open(FRAMES / f"{d}_0.png").convert("RGBA"))
        views[d], every = armour(base, plates)
        Image.fromarray(views[d]).save(OUT / f"{d}_0.png")
        out = int(((views[d] != base).any(-1) & ~every).sum())
        print(f"{d}: plates in pixels {({k: int(m.sum()) for k, m in masks(base, plates).items()})}; pixels changed outside the plates and their lining: {out}; "
              f"outline pixels changed: {int(((views[d][..., 3] > 0) != (base[..., 3] > 0)).sum())}; steel share of the horse {round(100 * every.sum() / (base[..., 3] > 0).sum())} in 100 "
              f"(east {round(100 * (east != np.array(Image.open(H.BASE).convert('RGBA'))).any(-1).sum() / (east[..., 3] > 0).sum())})")
    Z = 5
    sheet = Image.new("RGB", (4 * (64 * Z + 4) + 4, 22 + 70 + 64 * Z + 8), (128, 128, 128))
    ImageDraw.Draw(sheet).text((6, 4), "War armour: east (approved), south, west, north. Game size, then 5x.", fill=(255, 255, 255))
    for n, d in enumerate("ESWN"):
        sheet.paste(cell(views[d], 1), (4 + n * (64 * Z + 4) + 128, 22))
        sheet.paste(cell(views[d], Z), (4 + n * (64 * Z + 4), 22 + 70))
    sheet.save(OUT / "sheet.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
