"""The Arcanist's addon 2 (DRAFT): the Ember Crown, drawn by hand (rule A11).

A gilt crown worn on the hair: a band with four short spires and one tall middle spire whose two prongs hold a
glowing ember stone, over a cap of crimson velvet. From the side the tall spire stands over the brow with the shorter ones behind it.
Unlike the Vanguard's helm, the Ranger's hat and Tibia's mage (a curled black hat, a feathered tiara): a spired crown
with a burning stone.

  python art/addons/arcanist_crown/draw.py     writes S.png E.png N.png W.png here and the head shifts into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402


def spire(c, x, y0, h, tone=6):
    """A one-pixel gilt spire rising h pixels from the band row y0 (lighter toward the top)."""
    for i in range(1, h + 1):
        c.put(x, y0 - i, c.col("gilt", min(7, tone - 1 + (i * 2) // max(1, h))))


def cap(c, x0, x1, y0, rows=2):
    """The crimson velvet cap inside the crown: fills what is empty between the spires, rows above the band."""
    for y in range(y0 - rows, y0):
        for x in range(x0, x1 + 1):
            if c.px[y, x, 3] == 0:
                c.put(x, y, c.col("robe", 4 if y == y0 - rows else 3))


def stone(c, x, y):
    """The ember stone, 3 by 3 with a hot middle, held between two gilt prongs; (x, y) is its middle."""
    for dx, dy, t in ((0, -1, 7), (-1, 0, 6), (0, 0, 7), (1, 0, 6), (0, 1, 5), (-1, -1, 6), (1, -1, 5), (-1, 1, 3), (1, 1, 3)):
        c.put(x + dx, y + dy, c.col("emberstone", t))
    c.dots("gilt", 6, [(x - 2, y + 1), (x + 2, y + 1), (x - 2, y), (x + 2, y)])     # the prongs


def south():
    c = D.Canvas("arcanist")
    c.row(33, 29, "gilt", [3, 5, 6, 6, 7, 7, 6, 6, 5, 3])                 # the band, two rows deep
    c.row(34, 29, "gilt", [2, 3, 4, 4, 5, 5, 4, 4, 3, 2])
    for x, h in ((29, 2), (31, 3), (36, 3), (38, 2)):
        spire(c, x, 33, h)
    for x in (33, 34):
        spire(c, x, 33, 4)
    stone(c, 33, 26)
    c.put(34, 26, c.col("emberstone", 6))
    c.dots("gilt", 6, [(36, 27), (36, 26)])
    c.dots("gilt", 3, [(35, 28), (32, 28)])
    cap(c, 30, 37, 33)
    c.outline()
    return c


def side(x_front, step, x_band0):
    """East (step -1: spires run back to the left) or west (step +1)."""
    c = D.Canvas("arcanist")
    xs = [x_front + step * i for i in range(9)]
    for i, x in enumerate(xs):
        c.put(x, 33 if i < 5 else 34, c.col("gilt", [7, 7, 6, 6, 5, 5, 4, 4, 3][i]))
        c.put(x, 34 if i < 5 else 35, c.col("gilt", [5, 4, 4, 4, 3, 3, 3, 2, 2][i]))
    spire(c, x_front, 33, 5)
    spire(c, x_front + step, 33, 4)
    spire(c, x_front + step * 3, 33, 3)
    spire(c, x_front + step * 5, 34, 3)
    spire(c, x_front + step * 7, 34, 2)
    stone(c, x_front, 25)
    cap(c, min(x_front + step, x_front + step * 4), max(x_front + step, x_front + step * 4), 33)
    cap(c, min(x_front + step * 5, x_front + step * 7), max(x_front + step * 5, x_front + step * 7), 34)
    c.outline()
    return c


def north():
    c = D.Canvas("arcanist")
    c.row(33, 27, "gilt", [3, 5, 6, 6, 7, 7, 6, 5, 3])
    c.row(34, 27, "gilt", [2, 3, 4, 4, 5, 5, 4, 3, 2])
    for x, h in ((27, 2), (29, 3), (33, 3), (35, 2)):
        spire(c, x, 33, h)
    spire(c, 31, 33, 5)
    stone(c, 31, 25)
    cap(c, 28, 34, 33)
    c.outline()
    return c


SEAT = 2          # the whole crown sits this many pixels lower than first drawn: on the hair, not on top of it


def seated(c):
    import numpy as np
    c.px = np.roll(c.px, SEAT, axis=0)
    return c


if __name__ == "__main__":
    for d, c in (("S", south()), ("E", side(36, -1, 0)), ("N", north()), ("W", side(28, 1, 0))):
        seated(c).save(HERE, d)
    # she bobs a pixel with the step; he does not move a whole pixel (bob 0.012). Placed as the approved faces are.
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    conf["arcanist_n2"] = {"hand": "arcanist_crown", "ramps": "arcanist", "covers_head": False, "shifts": D.anchor_shifts("arcanist", "hair")}
    conf["arcanist_m_n2"] = {"hand": "arcanist_crown", "ramps": "arcanist_m", "covers_head": False, "shifts": D.STILL}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
