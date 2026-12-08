"""The Ranger's addon 2 (DRAFT): the Greenwarden's Hat, drawn by hand (rule A11).

A broad-brimmed forester's hat of deep pine felt worn over the hood, with a gilt band round the crown, a gilt leaf pin
at the side, and one long slim pale feather with a darker spine, swept back along the brim from the pin. The hood still frames the face under the brim.
Unlike the Vanguard's helm and plume (a wide brim changes the outline sideways, not upward) and unlike Tibia's hunter
(a plain hood, a winged tiara).

  python art/addons/ranger_hat/draw.py        writes S.png E.png N.png W.png here and the head shifts into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

LEATHER = "greatcloak"          # the hat's felt: the pine green of the addon cloak
F = dict(key="down", tone=6, spine_key="pinion", spine_tone=4)   # one pale colour, a darker spine (the lead, round 2)


def hat(c, cx, cy, brim=(9.2, 4.6), crown=(5.0, 3.6), rise=3):
    """Brim, then the crown standing on it (rise pixels up), then the gilt band where they meet."""
    c.ellipse(cx, cy, brim[0], brim[1], LEATHER, lo=2, hi=5)
    c.arc(cx, cy, brim[0], brim[1], 20, 160, LEATHER, tones=(1,))             # the brim's shadowed front edge
    c.arc(cx, cy, brim[0], brim[1], 200, 340, LEATHER, tones=(5, 6, 7, 6, 5))  # light along its back edge
    c.ellipse(cx, cy - 1, crown[0] + 0.6, crown[1] + 0.4, LEATHER, lo=0, hi=1)   # the crown's shadow on the brim
    c.ellipse(cx, cy - rise, crown[0], crown[1], LEATHER, lo=3, hi=7)
    w = int(crown[0]) - 1                                                      # the band: a straight gilt strip, two
    x0 = int(round(cx - w))                                                     # rows deep, across the foot of the crown
    c.row(int(round(cy - rise + crown[1] - 1)), x0, "gilt", [4] + [6] * (w - 1) + [7] * 2 + [6] * (w - 2) + [4])
    c.row(int(round(cy - rise + crown[1])), x0 + 1, "gilt", [3] + [4] * (2 * w - 3) + [3])


def south():
    c = D.Canvas("ranger")
    hat(c, 33.5, 31.5)
    c.quill([(39, 30), (40, 26), (37, 23), (32, 21), (27, 21), (23, 23)], side=-1, **F)   # swept back along the brim
    c.dots("gilt", 7, [(39, 30)])
    c.dots("gilt", 5, [(40, 30), (39, 31)])
    c.outline()
    return c


def east():
    c = D.Canvas("ranger")
    hat(c, 29.5, 31.0, brim=(8.6, 4.0), crown=(4.8, 3.4))
    c.quill([(30, 31), (26, 29), (21, 29), (16, 31), (13, 33)], side=1, **F)       # from the near side, swept back past the brim
    c.dots("gilt", 7, [(29, 31)])
    c.dots("gilt", 5, [(30, 31), (29, 32)])
    c.outline()
    return c


def north():
    c = D.Canvas("ranger")
    hat(c, 33.5, 35.5)
    c.quill([(28, 34), (25, 36), (24, 40), (26, 44), (29, 46)], side=1, **F)       # the back is toward us here
    c.dots("gilt", 7, [(28, 34)])
    c.dots("gilt", 5, [(27, 34), (28, 35)])
    c.outline()
    return c


def west():
    c = D.Canvas("ranger")
    hat(c, 35.5, 31.0, brim=(8.6, 4.0), crown=(4.8, 3.4))
    c.quill([(38, 28), (42, 27), (47, 27), (51, 29), (54, 31)], side=-1, **F)      # the pin is on the far side here
    c.outline()
    return c


if __name__ == "__main__":
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        fn().save(HERE, d)
    # the Ranger's head does not move a whole pixel in any walk frame (both measures agree on the hood's top)
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for base in ("ranger", "ranger_f"):
        conf[f"{base}_n2"] = {"hand": "ranger_hat", "ramps": base, "covers_head": False, "shifts": D.anchor_shifts(base, "hood")}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
