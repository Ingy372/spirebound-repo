"""The Mystic's addon 2 (DRAFT, round 3): the Moonflower Wreath, drawn by hand (rule A11).

Jay turned the crescent crown down ("look kinda weird, im not a fan"): a tall thing stacked on a head that already
wore a leaf band. This piece adds nothing on top. It grows out of the band the Mystic already wears: the plain leaf
band becomes a wreath of leaves with pale moonflowers (four pearl petals round a gilt heart), a small moonstone set
in gilt hangs on the brow, and a short jade ribbon trails behind the ear. It follows the base band pixel for pixel
in every view, so the head's outline changes by one pixel at most.
Unlike the Vanguard's helm, the Arcanist's crown, the Ranger's bare head and Tibia's druid (a wolf pelt).

  python art/addons/mystic_wreath/draw.py     writes S.png E.png N.png W.png here and the settings into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"w": ("pearl", 7), "v": ("pearl", 4), "g": ("gilt", 3), "G": ("gilt", 5), "Y": ("gilt", 7),
     "a": ("leaf", 1), "b": ("leaf", 3), "c": ("leaf", 5), "d": ("leaf", 7),
     "K": ("bud", 7), "k": ("bud", 3), "L": ("stole", 7), "J": ("stole", 4), "j": ("stole", 2)}


def flower(c, x, y):
    """A moonflower: three lit petals, one shaded below, a gilt heart."""
    c.dots("pearl", 7, [(x, y - 1), (x - 1, y), (x + 1, y)])
    c.dots("pearl", 4, [(x, y + 1)])
    c.dots("gilt", 7, [(x, y)])


def ribbon(c, pts):
    for i, p in enumerate(pts):
        c.dots("stole", (7, 4)[i % 2], [p])


def south(c):
    c.grid(27, 35, [
        "....cd.dc",
        "bc.bdGGdb.c.cb",
        ".bcdGwKGdcb",
        ".....Kv"], T)
    flower(c, 29, 35)
    flower(c, 37, 35)
    ribbon(c, [(38, 38), (38, 39)])


def east(c):
    c.dots("leaf", 5, [(34, 33), (34, 35), (33, 38)])
    c.dots("leaf", 7, [(33, 34)])
    c.dots("leaf", 3, [(34, 34), (34, 37)])
    flower(c, 33, 32)
    flower(c, 33, 36)
    c.dots("gilt", 5, [(35, 33), (36, 33)])                # a fine gilt chain to the stone on the brow
    c.dots("gilt", 7, [(37, 33)])
    c.dots("bud", 7, [(37, 34)])
    ribbon(c, [(32, 38), (31, 39), (31, 40), (30, 41)])


def west(c):
    c.dots("leaf", 5, [(30, 30), (31, 31), (28, 37), (31, 39)])
    c.dots("leaf", 7, [(31, 30), (27, 36), (32, 40)])
    c.dots("leaf", 3, [(28, 36), (33, 40)])
    c.dots("pearl", 7, [(30, 31)])
    flower(c, 27, 34)
    flower(c, 30, 38)
    ribbon(c, [(34, 41), (34, 42), (35, 43), (35, 44)])


def north(c):
    c.dots("leaf", 5, [(33, 30), (35, 32), (29, 31), (37, 35)])
    c.dots("leaf", 7, [(34, 31), (28, 32), (37, 36)])
    c.dots("leaf", 3, [(33, 31), (29, 30)])
    flower(c, 31, 30)
    flower(c, 36, 34)
    flower(c, 28, 34)
    ribbon(c, [(37, 37), (37, 38), (38, 39)])
    ribbon(c, [(28, 36), (28, 37), (27, 38)])


if __name__ == "__main__":
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        c = D.Canvas("mystic")
        fn(c)
        c.outline(keep_inside=D.empty_of("mystic", d) & D.empty_of("mystic_m", d))
        c.save(HERE, d)
    # the Mystic walks on the Arcanist's rig with the same bob and sway, and her braid swings, which fools a measure
    # taken from her own hair facing north and west: the Arcanist's head positions are used for her. He stays still.
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    conf["mystic_n2"] = {"hand": "mystic_wreath", "ramps": "mystic", "covers_head": False, "shifts": D.anchor_shifts("arcanist", "hair")}
    conf["mystic_m_n2"] = {"hand": "mystic_wreath", "ramps": "mystic_m", "covers_head": False, "shifts": D.STILL}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
