#!/usr/bin/env python3
"""PL4, the Grey Foreman's pick held upright (Jay, 2026-12-25: "the pick should be held straight up and down, like the
spear in the original picture it was modeled after").

He stands on our granite warden, whose spear is upright in the world: through that look's camera it runs along the
body's slant. So "straight up and down" can mean two things, and both are drawn for Jay to pick:
  A  at the spear's own angle and in the spear's hand (upright the way the warden's spear is upright)
  B  plumb vertical on the screen

  python art/sketches/pl4_foreman_pick.py      # frames and the sheet -> .local/review/pl4/foreman_pick/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pl4_three_back as T  # noqa: E402
from pl4_cousins_finish import FIST, FISTP, IRONR, LAMP, LAMPP, RUSTR, base, dust, edge, font, patch, retone, veins  # noqa: E402

OUT = T.ROOT / ".local" / "review" / "pl4" / "foreman_pick"


def pick(a, foot, eye, reach=8.5):
    """The haft from its foot to the eye of the head, and the head across its top: two arms that droop a little."""
    T.haft(a, eye, foot)
    ux, uy = foot[0] - eye[0], foot[1] - eye[1]
    n = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / n, uy / n                                # down the haft
    px, py = uy, -ux                                       # across it
    arm = lambda s, k, d: (eye[0] + s * px * k + ux * d, eye[1] + s * py * k + uy * d)   # noqa: E731
    T.pick_head(a, eye, arm(1, reach, 2.4), arm(-1, reach, 2.4), (arm(1, reach * .5, .2), arm(-1, reach * .5, .2)))


def stone(view):
    hb = (22, 26, 36, 36) if view == "E" else (26, 26, 37, 41)
    return retone(base("granite_warden", view), [
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4 and hb[0] <= x < hb[2] and hb[1] <= y < hb[3], IRONR, 1, 4),
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4, RUSTR, 1, 4)], keep_dark=0)


def foreman(view, how):
    a = stone(view)
    if view == "E":
        dust(a, (37, 26, 54, 34))
        veins(a, [[(44, 42), (46, 45), (45, 48)], [(52, 50), (54, 54), (53, 58)], [(57, 56), (58, 60)]])
        if how == "A":                                     # the warden's spear in this view runs (37,44) -> (58,62)
            pick(a, (39, 61), (17, 42))
            patch(a, 26, 50, FIST, FISTP)
        else:
            T.spike(a, [(34, 46), (29, 50), (23, 50)], 5.0, 3.6, ((150, 138, 126), (112, 102, 94), (72, 64, 60)))      # the forearm reaching out to it
            pick(a, (20, 60), (20, 27))
            patch(a, 18, 48, FIST, FISTP)
        patch(a, 23, 31, LAMP, LAMPP)
    else:
        dust(a, (36, 32, 52, 38))
        veins(a, [[(40, 45), (43, 47), (42, 50)], [(50, 52), (53, 55)], [(56, 56), (58, 59)]])
        for y in range(28, 46):                            # the spear's head and the shaft left of the body go
            for x in range(6, 24 - max(0, (y - 36))):
                a[y, x] = 0
        if how == "A":                                     # on the spear's own line, (15,36) -> (52,58)
            pick(a, (36, 49), (14, 36))
            patch(a, 25, 41, FIST, FISTP)
        else:
            pick(a, (19, 58), (19, 25))
            patch(a, 17, 42, FIST, FISTP)
        patch(a, 25, 31, LAMP, LAMPP)
    return edge(a)


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [("A: at his spear's angle", [foreman(v, "A") for v in "ES"]), ("B: straight up on the screen", [foreman(v, "B") for v in "ES"]),
            ("the one you sent back", [T.grey_foreman(v) for v in "ES"]), ("the granite warden he stands on, with its spear", [base("granite_warden", v) for v in "ES"])]
    for (t, fs), tag in zip(rows[:2], "AB"):
        for v, f in zip("ES", fs):
            Image.fromarray(f).save(OUT / f"{tag}_{v}.png")
    im = Image.new("RGBA", (1180, 150 + 2 * 290), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), "The Grey Foreman: the pick held upright (east, south)", fill="white", font=font(19))
    for k, (t, fs) in enumerate(rows):
        x = 20 + k * 290
        d.text((x, 40), t, fill="white", font=font(12))
        for j, f in enumerate(fs):
            im.alpha_composite(cell(f, 1), (x + j * 70, 60))
    d.text((20, 128), "game size above; enlarged below", fill=(200, 200, 200), font=font(12))
    for k, (t, fs) in enumerate(rows[:2]):
        y = 150 + k * 290
        d.text((20, y), t, fill="white", font=font(14))
        for j, f in enumerate(fs):
            im.alpha_composite(cell(f, 4), (20 + j * 270, y + 22))
    for j, f in enumerate(rows[2][1]):
        d.text((580 + j * 270, 150), "sent back", fill="white", font=font(14))
        im.alpha_composite(cell(f, 4), (580 + j * 270, 172))
    for j, f in enumerate(rows[3][1]):
        d.text((580 + j * 270, 440), "the granite warden", fill="white", font=font(14))
        im.alpha_composite(cell(f, 4), (580 + j * 270, 462))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


if __name__ == "__main__":
    main()
