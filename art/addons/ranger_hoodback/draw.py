"""The Ranger's addon 2 (DRAFT, round 3): the hood thrown back, drawn by hand (rule A11).

Jay turned the hat down ("too much headwear. it looks weird"): a big thing stacked on a head that already wore a
hood. This piece adds nothing on top. The hood lies back on the shoulders and the Ranger's own hair shows, held by a
slim gilt circlet with a leaf on the brow, and one small pale feather is tucked behind the left ear. The head keeps
the hood's outline to the pixel; only what fills it changes.
Unlike the Vanguard's helm (which covers the head), the Arcanist's crown and Tibia's hunter (hood up, or a winged
tiara).

  python art/addons/ranger_hoodback/draw.py   writes <look>/S.png E.png N.png W.png here and the settings into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

# hair in four tone steps, gilt in three, the hood's own green for the roll of cloth at the neck
T = {"1": ("hair", 1), "2": ("hair", 2), "3": ("hair", 4), "4": ("hair", 6),
     "g": ("gilt", 3), "G": ("gilt", 5), "Y": ("gilt", 7),
     "a": ("hood", 1), "b": ("hood", 3), "c": ("hood", 5), "d": ("hood", 7)}
VANE, SPINE = ("fletch", 7), ("down", 3)      # a white vane, a tan spine: two pixels wide


def feather(c, vane, spine):
    c.dots(*VANE, vane)
    c.dots(*SPINE, spine)


def south(c):
    c.grid(27, 27, [
        "....o",
        "...ooo",
        "..o34432",
        "..3443232",
        "..34423221",
        "o34332322211",
        "o33423232211",
        "o32332222111",
        "ogGGGYYYGGgg",
        "o2323Y322211",
        ".o32......21",
        ".o31......21",
        ".o21.......1",
        "..cb",
        "...c",
        "...bc"], T)
    c.dots("gilt", 7, [(32, 34)])                                   # the leaf's tip on the brow
    c.grid(40, 37, ["bc", ".dc", ".cb"], T)                          # the hood lying on the far shoulder
    feather(c, [(39, 36), (40, 35), (41, 34), (42, 33)], [(40, 36), (41, 35), (42, 34)])


def east(c):
    """Hair over the skull only; the emptied hood hangs behind the head and stays the hood's own green."""
    c.grid(24, 30, [
        ".....oooo",
        "....o344332322o",
        "..o344323322211",
        ".o3gGGGGGGGGYYY",
        "..33232221",
        "..a3322211",
        "...a232211",
        "....a22111",
        "....bccdcb"], T)
    c.dots("gilt", 7, [(38, 32)])
    c.dots("hood", 5, [(25, 35), (26, 36), (27, 38)])
    c.dots("hood", 7, [(26, 37)])


def west(c):
    c.grid(27, 30, [
        ".....oo",
        "....443332",
        "....4432322",
        "...343332221",
        "...33323222",
        "YYYGGGGGGGgg",
        "...33232211",
        "....332211",
        "....32211",
        "....2211",
        ".....bccdccb"], T)
    c.dots("gilt", 7, [(27, 34)])
    c.dots("hood", 5, [(39, 36), (40, 37), (38, 38), (37, 39)])
    c.dots("hood", 7, [(39, 37)])
    feather(c, [(33, 37), (34, 37), (35, 36), (36, 36), (37, 35)], [(34, 38), (35, 37), (36, 37), (37, 36)])


def north(c):
    c.grid(27, 30, [
        "...34433",
        "..3443332",
        ".344323322",
        ".gGGGYGGGgg",
        ".3332232221",
        ".3323322211",
        ".3232222111",
        ".2332221111",
        ".222212111",
        "bccddcccbba",
        ".bcccbbba"], T)
    feather(c, [(27, 35), (27, 36), (26, 37)], [(28, 36), (27, 37)])


FACE = ["skin", "eye", "brow", "nose"]
# where the hood must not show beside the hair in any walk frame: the skull's top, and the strip beside the face
BOX = {"S": [[26, 26, 39, 36], [28, 37, 31, 39], [36, 37, 38, 39]], "E": [[27, 29, 39, 33], [32, 34, 34, 38]],
       "W": [[29, 29, 40, 34], [29, 35, 32, 40]], "N": [27, 29, 38, 34]}

if __name__ == "__main__":
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for base in ("ranger", "ranger_f"):
        out = HERE / base
        out.mkdir(exist_ok=True)
        for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
            c = D.Canvas(base)
            fn(c)
            c.outline(keep_inside=D.empty_of(base, d))
            c.save(out, d)
        conf[f"{base}_n2"] = {"hand": f"ranger_hoodback/{base}", "ramps": base, "covers_head": False, "shifts": D.STILL,
                              "reveals": FACE, "reveal_views": "SEW", "closes": "hood", "close_box": BOX,
                              "close_fill": D.ramps(base)["hair"][2][:3]}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
