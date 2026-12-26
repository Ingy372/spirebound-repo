#!/usr/bin/env python3
"""AI2: the Glass Fox and the Heron King started again from Tibia's angle (Jay, 2026-12-26: the fox "still looks like
something from a different game"; the heron "does it look like it belongs? the art style almost looks different to
me"). Both were side views: the fox a smooth render inside a side-on outline, the heron flat and straight side-on.

Tibia's wolf and fox are seen from above and in front: the back is a plane of its own, lighter than the flank, the
near legs stand lower in the picture than the far legs, which show beside them, and the whole animal sits against
the lower right of its tile. Tibia's flamingo stands on the diagonal: body in the middle, the neck rising up and
left of it, the legs running down to the right to feet at the lower right corner.
Both are drawn new here that way, by hand as flat hard shapes (nothing taken from Tibia's pictures; they are only
laid beside ours on the local sheet). The fox's glass is a few hard facets a tone apart with bright cut edges.
ONE picture each, facing east.

  python art/sketches/ai2_tibia_angle.py [glass_fox] [heron_king]   # -> .local/review/season2/<name>/{E_0.png, angle.png}
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
import ai2_round as R  # noqa: E402

OUT = R.OUT
ICE = R.ICE
GREY = [(30, 36, 50), (56, 66, 86), (88, 100, 122), (124, 138, 160), (166, 178, 196), (206, 214, 226)]
WHITE = [(120, 126, 140), (176, 182, 194), (220, 224, 232), (250, 250, 252)]
INK = [(10, 12, 20), (24, 28, 42), (44, 50, 70)]
BEAK = [(120, 70, 10), (190, 124, 20), (240, 180, 40), (255, 226, 110)]
LEG = [(96, 60, 14), (156, 108, 28), (206, 160, 60)]
GOLD = [(110, 70, 8), (180, 126, 20), (236, 190, 50), (255, 236, 140)]


def dark_line(f):
    """finish, then the outline taken down near black as Tibia's is"""
    a = f.finish()
    line = (f.part == 0) & (a[..., 3] > 0)
    a[line, :3] = (a[line, :3] * 0.4).astype(np.uint8)
    return a


Y, X = np.mgrid[0:64, 0:64]
BLUE5 = [(22, 44, 92), (44, 84, 140), (80, 128, 184), (132, 178, 220), (196, 226, 244)]


def glass_fox():
    """Fourth drawing, a new start (lead, 2026-12-26: the third was "built from separate segments with dark gaps
    between them ... reads as a jointed dinosaur, and the muzzle is cut off by the frame edge"). The stance and
    build of Tibia's small fox: chest up, head high, slim legs, a narrow muzzle, the brush down behind; about one
    and a half times its size and wholly inside the frame. ONE silhouette with one unbroken outline, shaded as one
    body in five blue tone steps, lit from above and the left; the far legs are only a tone darker, not outlined
    apart. Then the glass, and no more of it: four hard white glints along the back, one pale see-through patch in
    the brush, and the small ember in the chest."""
    P = R.poly
    near = [[(30, 50), (24, 52), (17, 55), (12, 59), (15, 61), (22, 60), (30, 56)],                    # the brush
            [(28, 48), (32, 42), (38, 37), (45, 34), (50, 35), (52, 40), (51, 47), (47, 51), (40, 53), (32, 54)],   # the body
            [(31, 52), (36, 52), (37, 57), (40, 60), (34, 60), (32, 57)],                              # near hind leg
            [(46, 48), (49, 48), (49, 57), (51, 60), (46, 60)],                                        # near foreleg
            [(45, 34), (49, 29), (54, 30), (54, 40), (51, 44)],                                        # neck and chest, up
            [(48, 24), (55, 24), (58, 28), (57, 33), (51, 34), (47, 30)],                              # the head
            [(56, 28), (62, 30), (62, 32), (56, 33)],                                                  # a narrow muzzle
            [(48, 25), (48, 19), (52, 24)], [(52, 24), (54, 19), (56, 25)]]                            # the ears
    far = [[(37, 53), (40, 53), (42, 58), (44, 59), (40, 59)], [(50, 46), (53, 46), (53, 55), (55, 57), (51, 57)]]
    body = np.zeros((64, 64), bool)
    for pts in near:
        body |= P(pts)
    back = np.zeros((64, 64), bool)
    for pts in far:
        back |= P(pts)
    back &= ~body
    allm = body | back
    sm = R.blur(allm, 5)
    gy, gx = np.gradient(sm)
    lit = 0.46 + 4.2 * (0.45 * gx + 0.9 * gy)                                           # one body, lit from above and the left
    lit += 0.14 * (((X * 7 + Y * 13 + (X * Y) % 3) % 5) == 0) - 0.14 * (((X * 5 + Y * 11) % 7) == 0)   # fur-sized flecks
    top = np.where(allm.any(0), allm.argmax(0), 0)
    depth = (Y - top[None, :]) / 22.0                                                  # the back light, the belly and legs dark
    lit += 0.22 - 0.5 * np.clip(depth, 0, 1) - (X - 36) * 0.004
    lit[back] -= 0.3
    lit[P([(51, 35), (54, 34), (54, 41), (51, 44)])] += 0.25                           # the pale bib
    lit[P([(34, 58), (40, 58), (40, 60), (34, 60)]) | P([(46, 58), (51, 58), (51, 60), (46, 60)])] += 0.3   # pale socks
    idx = np.clip(np.rint(np.clip(lit, 0, 1) * 4), 0, 4).astype(int)
    a = np.zeros((64, 64, 4), np.uint8)
    a[allm, :3] = np.array(BLUE5, np.uint8)[idx[allm]]
    a[allm, 3] = 255
    a[P([(13, 57), (18, 55), (21, 57), (17, 60), (13, 60)]) & allm, :3] = (226, 242, 252)     # the see-through patch in the brush
    pd = np.pad(allm, 1)
    line = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & ~allm
    a[line] = (8, 14, 38, 255)                                                         # one unbroken outline
    for x, y in ((31, 45), (32, 44), (37, 39), (38, 38), (43, 36), (44, 35), (49, 31), (50, 30)):   # four hard glints along the back
        a[y, x, :3] = (255, 255, 255)
    a[28, 55, :3] = (255, 226, 130)                                                    # the eye
    a[28, 54, :3] = (8, 14, 38)
    a[30:32, 62, :3] = (8, 14, 38)                                                     # the nose
    a[21:24, 49, :3] = BLUE5[0]                                                        # the ear's hollow
    for x, y in ((50, 40), (51, 40), (50, 41)):                                        # the ember in the chest, small
        a[y, x, :3] = (255, 200, 110)
    a[40, 50, :3] = (255, 248, 220)
    return np.roll(a, -2, axis=1)                                                      # wholly inside the frame


def heron_king():
    f = R.Fig()
    # the legs first: two long thin legs running down to the right, feet at the lower right
    f.flat([(42, 47), (44, 46), (57, 57), (55, 58)], LEG[1])
    f.flat([(38, 49), (40, 48), (52, 60), (50, 61)], LEG[2])
    for pts in ([(55, 57), (61, 56), (61, 58), (56, 59)], [(56, 58), (60, 61), (58, 62), (55, 59)],
                [(50, 60), (56, 60), (56, 62), (51, 62)], [(51, 61), (54, 63), (52, 63.9), (50, 62)]):
        f.flat(pts, LEG[2])
    # the tail and the folded wing tips, dark
    f.put([(24, 50), (17, 56), (14, 60), (20, 59), (29, 54)], INK, round_=0.5, base=0.6)
    # the body: an egg lying on the diagonal, the back seen from above
    f.put([(24, 43), (29, 37), (38, 35), (45, 39), (47, 45), (43, 51), (34, 54), (26, 51)], GREY, round_=1.0, base=0.5)
    # the folded wing over it: slate, with a row of long dark flight feathers
    f.put([(24, 44), (30, 39), (40, 39), (44, 44), (38, 51), (27, 52), (21, 53)], GREY, round_=0.7, base=0.36)
    for k in range(5):
        x, y = 25 + k * 3.4, 49.5 - k * 0.5
        f.flat([(x, y - 3.5), (x + 2.2, y - 4), (x - 2.5, y + 3.5), (x - 4, y + 3.2)], GREY[1 if k % 2 else 0])
    # the white breast with its dark streaks
    f.put([(42, 38), (47, 40), (48, 46), (44, 51), (40, 51), (43, 45)], WHITE, round_=0.8, base=0.6)
    # the neck: an S rising up and left of the body, then forward to the head
    f.put([(41, 39), (45, 38), (43, 32), (38, 27), (36, 22), (39, 18), (43, 18), (42, 21), (40, 23), (42, 27), (47, 32), (47, 39)],
          WHITE, round_=0.9, base=0.55)
    # the head, the black cap and the long plume blown back
    f.put([(37, 17), (41, 14), (46, 15), (48, 19), (44, 22), (39, 22)], WHITE, round_=0.9, base=0.62)
    f.flat([(37, 17), (41, 14), (46, 15), (45, 17), (39, 18)], INK[1])
    f.flat([(38, 16), (35, 19), (34, 25), (32, 30), (36, 26), (38, 21), (39, 18)], INK[0])     # the plume lies down the back of the neck
    # the beak: a long dagger
    f.put([(47, 17), (59, 20), (47, 21)], BEAK, round_=0.7, base=0.6)
    # the crown: a gold band and three points
    f.put([(39, 14), (45, 14.5), (45, 12.5), (39, 12)], GOLD, round_=0.6, base=0.6)
    for x in (39.5, 42, 44.5):
        f.flat([(x - 1.2, 12.4), (x, 8.5), (x + 1.2, 12.6)], GOLD[2])
    a = dark_line(f)
    a[18, 45, :3] = (250, 210, 60)                                                     # the eye
    a[18, 46, :3] = INK[0]
    for x, y in ((45, 42), (46, 44), (44, 46), (45, 48), (43, 49)):                    # streaks down the breast
        a[y, x, :3] = GREY[1]
    for x, y in ((40, 10), (42, 9), (44, 10)):                                         # jewels on the crown
        a[y, x, :3] = (220, 40, 50)
    a[21, 52, :3] = BEAK[3]
    return a


FIGS = {"glass_fox": ("The Glass Fox", glass_fox, (27, 1029)), "heron_king": ("The Heron King", heron_king, (212, 27))}


def main(which):
    for name in which or FIGS:
        title, fn, looks = FIGS[name]
        f = fn()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        Image.fromarray(f).save(OUT / name / "E_0.png")
        with contextlib.redirect_stdout(io.StringIO()):
            import construct as C
            tib = [np.array(C.tibia_look(i).frames["E"][0]) for i in looks]
        row = [("ours", f)] + [("Tibia's, for the angle", t) for t in tib]
        im = Image.new("RGBA", (3 * 400 + 30, 500), (50, 50, 54, 255))
        d = ImageDraw.Draw(im)
        d.text((16, 8), title + ", facing east, drawn again from Tibia's angle. Game size first, then enlarged.", fill="white")
        for i, (lab, fr) in enumerate(row):
            c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
            c.alpha_composite(Image.fromarray(fr), (64 - fr.shape[1], 64 - fr.shape[0]))
            im.alpha_composite(c, (16 + i * 80, 30))
            im.alpha_composite(c.resize((384, 384), Image.NEAREST), (16 + i * 400, 104))
            d.text((16 + i * 400, 490 - 2), lab, fill="white")
        im.convert("RGB").save(OUT / name / "angle.png")
        print(OUT / name / "angle.png")


if __name__ == "__main__":
    main(sys.argv[1:])
