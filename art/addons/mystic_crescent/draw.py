"""The Mystic's addon 2 (DRAFT): the Moon Crown, drawn by hand (rule A11).

A gilt circlet on the hair carrying a tall gilt crescent, horns up, eleven pixels across, with a pearl held between
its horns, and strands of pearls, gilt beads and leaves hanging from the circlet: one each side of the face, three
down the back over the hair, so the braid still shows. Seen from the side the crescent is narrower.
Unlike the Vanguard's helm, the Ranger's hat, the Arcanist's spired crown and Tibia's druid (a wolf pelt): a moon.
Round 2 (the lead): the first crescent was too small to change the outline and its veil was a blank panel.

  python art/addons/mystic_crescent/draw.py    writes S.png E.png N.png W.png here and the head shifts into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402


STRAND = [("pearl", 7), None, ("gilt", 6), None, ("leaf", 5), None]      # pearl, gilt bead, leaf, with gaps between


def crescent(c, cx, cy, squeeze=1.0):
    """The tall crescent, horns up (11 px across facing us), and the pearl held between its horns."""
    c.crescent(cx, cy, 5.5, "gilt", bite=0.80, lift=0.40, squeeze=squeeze, tall=1.2)
    if squeeze == 1.0:                                   # the horn tips lean in toward each other, as a moon's do
        import numpy as np
        ys, xs = np.nonzero(c.px[..., 3])
        for half, inward in ((xs < cx, 1), (xs > cx, -1)):
            top = ys[half].min()
            tx = xs[half][ys[half] == top]
            tipx = tx.max() if inward == 1 else tx.min()
            c.put(tipx + inward, top - 1, c.col("gilt", 7))
            c.put(tipx + inward, top, c.col("gilt", 6))
    x, y = int(cx), round(cy) + 1
    for dx, dy, t in ((0, 0, 7), (1, 0, 7), (-1, 0, 5) if squeeze == 1.0 else (0, 0, 7), (0, -1, 6), (1, -1, 5), (0, 1, 5), (1, 1, 4)):
        c.put(x + dx, y + dy, c.col("pearl", t))


def south():
    c = D.Canvas("mystic")
    c.row(31, 28, "gilt", [3, 5, 6, 6, 7, 7, 7, 6, 6, 5, 3])                 # the circlet
    c.row(32, 29, "gilt", [3, 4, 4, 5, 5, 5, 4, 4, 3])
    crescent(c, 33.5, 23.5)
    c.outline()
    c.beads(27, 33, 40, STRAND)                                              # a strand each side of the face
    c.beads(39, 33, 40, STRAND[2:] + STRAND[:2])
    return c


def side(face_right):
    c = D.Canvas("mystic")
    if face_right:
        c.row(32, 26, "gilt", [3, 4, 5, 6, 6, 7, 7, 6, 5])
        c.row(33, 26, "gilt", [3, 3, 4, 4, 5, 5, 4])
        crescent(c, 30.5, 24.5, squeeze=0.62)
        c.outline()
        c.beads(25, 34, 43, STRAND)                                          # two strands down the back of the head
        c.beads(27, 35, 42, STRAND[2:] + STRAND[:2])
    else:
        c.row(32, 31, "gilt", [5, 6, 7, 7, 6, 6, 5, 4, 3, 3])
        c.row(33, 33, "gilt", [4, 5, 5, 4, 4, 3, 3])
        crescent(c, 35.5, 24.5, squeeze=0.62)
        c.outline()
        c.beads(41, 34, 43, STRAND)
        c.beads(39, 35, 42, STRAND[2:] + STRAND[:2])
    return c


def north():
    c = D.Canvas("mystic")
    c.row(31, 27, "gilt", [3, 5, 6, 6, 7, 7, 7, 6, 5, 3])
    c.row(32, 28, "gilt", [3, 4, 5, 5, 5, 4, 4, 3])
    crescent(c, 31.5, 23.5)
    c.outline()
    c.beads(28, 33, 41, STRAND)                                              # three strands over the back hair; the
    c.beads(31, 33, 43, STRAND[2:] + STRAND[:2])                             # braid shows between them
    c.beads(35, 33, 41, STRAND[4:] + STRAND[:4])
    return c


if __name__ == "__main__":
    for d, c in (("S", south()), ("E", side(True)), ("N", north()), ("W", side(False))):
        c.save(HERE, d)
    # the Mystic walks on the Arcanist's rig with the same bob and sway, and her braid swings, which fools a measure
    # taken from her own hair facing north and west: the Arcanist's head positions are used for her. He stays still.
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    conf["mystic_n2"] = {"hand": "mystic_crescent", "ramps": "mystic", "covers_head": False, "shifts": D.anchor_shifts("arcanist", "hair")}
    conf["mystic_m_n2"] = {"hand": "mystic_crescent", "ramps": "mystic_m", "covers_head": False, "shifts": D.STILL}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
