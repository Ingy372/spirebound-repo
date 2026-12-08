"""The Mystic's addon 2 (DRAFT): the Moon Crown, drawn by hand (rule A11).

A gilt band on the hair carrying a tall gilt crescent, horns up, with a pearl resting in its curve, and a pale silk
veil falling from the band behind the head to the shoulders. Seen from the side the crescent is narrow and the veil
hangs down the back; from behind the veil covers the back of the hair in soft folds.
Unlike the Vanguard's helm, the Ranger's hat, the Arcanist's spired crown and Tibia's druid (a wolf pelt): a moon and
a veil.

  python art/addons/mystic_crescent/draw.py    writes S.png E.png N.png W.png here and the head shifts into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402


def crescent(c, cx, cy, squeeze=1.0):
    c.crescent(cx, cy, 5.6, "gilt", squeeze=squeeze)
    x, y = round(cx), round(cy) + 1
    c.dots("pearl", 7, [(x, y)])                                             # the pearl resting in its curve
    c.dots("pearl", 5, [(x + 1, y), (x, y + 1)])
    c.dots("pearl", 3, [(x + 1, y + 1)])


def veil(c, cols, fold=()):
    """Pale silk: for each column x, the rows it covers (top, bottom); fold columns are a tone darker."""
    for x, (a, b) in cols.items():
        for y in range(a, b + 1):
            c.put(x, y, c.col("veil", 0 if x in fold else 3 if y > b - 2 else 2))


def south():
    c = D.Canvas("mystic")
    # facing south the veil hangs behind the hair and does not show (two slivers beside the face read as a box)
    c.row(31, 28, "gilt", [3, 5, 6, 6, 7, 7, 7, 6, 6, 5, 3])
    c.dots("gilt", 5, [(33, 30), (34, 30)])                                  # the foot of the crescent
    crescent(c, 33.5, 24.5)
    c.outline()
    return c


def side(face_right):
    c = D.Canvas("mystic")
    if face_right:
        veil(c, {24: (35, 43), 25: (33, 44), 26: (32, 36)}, fold=(24,))
        c.row(32, 26, "gilt", [3, 4, 5, 6, 6, 7, 7, 6, 5])
        c.dots("gilt", 5, [(30, 31), (31, 31)])
        crescent(c, 30.5, 25.5, squeeze=0.62)
    else:
        veil(c, {42: (35, 43), 41: (33, 44), 40: (32, 36)}, fold=(42,))
        c.row(32, 31, "gilt", [5, 6, 7, 7, 6, 6, 5, 4, 3, 3])
        c.dots("gilt", 5, [(35, 31), (36, 31)])
        crescent(c, 35.5, 25.5, squeeze=0.62)
    c.outline()
    return c


def north():
    c = D.Canvas("mystic")
    cols = {x: (32, 42 - (abs(x - 31.5) > 2) - (abs(x - 31.5) > 3)) for x in range(28, 36)}
    veil(c, cols, fold=(28, 31, 35))
    c.row(31, 27, "gilt", [3, 5, 6, 6, 7, 7, 7, 6, 5, 3])
    c.dots("gilt", 5, [(31, 30), (32, 30)])
    crescent(c, 31.5, 24.5)
    c.outline()
    return c


if __name__ == "__main__":
    for d, c in (("S", south()), ("E", side(True)), ("N", north()), ("W", side(False))):
        c.save(HERE, d)
    boxes = {"S": (28, 30, 38, 36), "E": (26, 31, 33, 40), "N": (27, 30, 36, 40), "W": (29, 31, 40, 40)}
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for base in ("mystic", "mystic_m"):
        conf[f"{base}_n2"] = {"hand": "mystic_crescent", "ramps": base, "covers_head": False, "shifts": D.head_shifts(base, boxes)}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("mystic_crescent: drawn; shifts", conf["mystic_n2"]["shifts"]["S"], conf["mystic_m_n2"]["shifts"]["S"])
