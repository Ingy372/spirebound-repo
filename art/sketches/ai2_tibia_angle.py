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


def glass_fox():
    """Third drawing (lead, 2026-12-26: "flat blue polygons with straight outlines and still comes from another
    game"). Now made as the Heron King was: round forms shaded over many small tone steps with a fur-sized pixel
    texture, in the crouched stance and at the size of Tibia's wolf (back hunched, head carried low and forward,
    near legs lower than the far ones). The glass is said with little: a few sharp white glints, and a see-through
    pale edge on the brush and the ears. The neck is a dark step so the head stands clear of it."""
    f = R.Fig()
    f.seam = 0.5
    fur = lambda k, amp=0.1: (lambda x, y: amp * np.sin(x * k + y * 1.3) * np.cos(y * k * 0.9 - x * 0.45)
                              + 0.05 * (((x.astype(int) * 7 + y.astype(int) * 13) % 5) == 0))
    # the brush, low behind
    f.put([(24, 47), (17, 45), (10, 47), (5, 52), (4, 57), (9, 58), (16, 55), (24, 53)], ICE, round_=1.3, base=0.5, tex=fur(1.7))
    # far legs, in shadow
    f.put([(33, 52), (37, 52), (38, 57), (41, 60), (36, 60), (34, 57)], ICE, round_=0.8, base=0.2)
    f.put([(47, 51), (51, 51), (52, 57), (55, 59), (50, 60), (48, 56)], ICE, round_=0.8, base=0.2)
    # the body: hunched, the back seen from above
    f.put([(22, 44), (27, 39), (36, 37), (43, 39), (47, 43), (47, 50), (43, 54), (33, 55), (25, 53), (21, 49)],
          ICE, round_=1.5, base=0.46, tex=fur(1.9))
    f.put([(22, 45), (27, 42), (31, 45), (33, 51), (30, 55), (25, 54), (21, 50)], ICE, round_=1.2, base=0.4, tex=fur(2.3))   # the haunch
    # near legs
    f.put([(25, 53), (30, 53), (30, 58), (33, 61), (33, 63), (26, 63), (25, 59)], ICE, round_=1.1, base=0.42, tex=fur(2.1, 0.06))
    f.put([(42, 52), (47, 52), (47, 59), (50, 61), (50, 63), (43, 63)], ICE, round_=1.1, base=0.46, tex=fur(2.1, 0.06))
    # the neck: a dark step
    f.put([(45, 43), (52, 44.5), (53, 48), (49, 50), (45, 49)], ICE, round_=0.8, base=0.12)
    # the head, carried low and forward: skull, muzzle, two ears
    f.put([(51, 41), (57, 40), (61, 44), (61, 49), (56, 52), (51, 49)], ICE, round_=1.4, base=0.6, tex=fur(2.4, 0.06))
    f.put([(58, 45), (63, 48), (63, 51), (58, 52)], ICE, round_=1.0, base=0.72)
    f.put([(51, 42), (51, 35), (55, 40)], ICE, round_=0.8, base=0.6)
    f.put([(55, 41), (57, 35), (59, 42)], ICE, round_=0.8, base=0.46)
    a = dark_line(f)
    op = (f.part > 0)
    pd = np.pad(op, 1)
    edge = op & ~(pd[:-2, 1:-1] & pd[1:-1, :-2])                                       # the upper and left rim of a part
    for part in (1, 11, 12):                                                           # brush and ears: a see-through edge
        m = edge & (f.part == part)
        a[m, :3] = ICE[6]
    for x, y in ((5, 53), (6, 52), (7, 51), (4, 55)):                                  # the brush's white tip
        a[y, x, :3] = (255, 255, 255)
    for (x0, y0, n) in ((28, 40, 5), (37, 38, 6), (41, 41, 3), (26, 47, 3), (53, 42, 3)):   # a few sharp glints
        for i in range(n):
            a[y0 + i // 3, x0 + i, :3] = (255, 255, 255)
    a[46, 58, :3] = (255, 226, 130)                                                    # the eye, lit from inside
    a[46, 57, :3] = INK[0]
    for x, y in ((62, 48), (63, 48), (63, 49)):                                        # the nose
        a[y, x] = (*INK[0], 255)
    for x, y in ((38, 46), (39, 45), (40, 45), (41, 44), (39, 46), (40, 46)):          # the light inside, through the flank
        a[y, x, :3] = (255, 214, 130)
    a[45, 40, :3] = (255, 250, 226)
    return a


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
