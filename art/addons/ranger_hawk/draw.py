"""The Ranger's addon 2 (Jay's pick from the sketches, 2026-12-08: "Ranger C"): the Hawk Cowl, drawn by hand.

The hood stays up and becomes a hawk's head: a pale beak plate with a gilt cere comes to a dark point over the brow
(a hooked beak over the forehead from the side), a gilt eye under a dark brow ridge sits on each side of the hood,
a few raised crest feathers break the hood's flat green, and a collar of brown feathers with pale tips hangs where
the hood meets the shoulders. Nothing stands above the hood: its outline changes only at the beak's hook (2 px).
With the Greenwarden's Cloak the feather collar lies on the cloak's pine shoulder cape and its gilt leaf clasp.
Unlike the Vanguard's helm, Tibia's hunter (a plain hood, a winged tiara) and the hat Jay turned down (rule A14).

  python art/addons/ranger_hawk/draw.py       writes S.png E.png N.png W.png here and the settings into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"f": ("down", 6), "F": ("down", 4), "p": ("pinion", 1), "P": ("pinion", 4), "Q": ("pinion", 6),
     "g": ("gilt", 3), "G": ("gilt", 5), "Y": ("gilt", 7),
     "a": ("hood", 0), "c": ("hood", 5), "d": ("hood", 7), "k": ("barring", 0)}


def crest(c, pts):
    """Raised hood feathers: a lit tip with its shadow under it."""
    for x, y in pts:
        c.dots("hood", 6, [(x, y)])
        c.dots("hood", 1, [(x, y + 1)])


def south(c):
    c.grid(31, 34, [
        ".GYYG",
        "ffffff",
        ".fFFf",
        "..pp"], T)
    c.grid(28, 32, ["aaa", "GY", ".k"], T)                       # the eye under its brow ridge, each side
    c.grid(36, 32, ["aaa", ".YG", ".k"], T)
    crest(c, [(31, 30), (34, 30), (32, 32)])
    c.grid(28, 39, ["PQ", "fPQ", ".fPQ", "..ff"], T)             # the feather collar
    c.grid(37, 39, ["QP", "fQP", ".ff"], T)


def east(c):
    c.grid(33, 31, [
        "GG",
        "Yffff",
        "gFFfffp",
        ".....pp",
        "......p"], T)
    c.grid(29, 32, ["aaaa", ".GYa", "..k"], T)
    crest(c, [(27, 32), (26, 34), (28, 35), (26, 36)])
    c.grid(26, 38, ["PQPQPQPQ", "FfFfFfFf"], T)


def west(c):
    c.grid(26, 31, [
        "....ffGG",
        ".pfffFFg",
        "pp",
        "p"], T)
    c.grid(33, 32, ["aaaa", "aYG", ".k"], T)
    crest(c, [(37, 33), (38, 35), (36, 36), (38, 37)])
    c.grid(32, 40, ["QPQPQPQP", "fFfFfFfF"], T)


def north(c):
    crest(c, [(32, 34), (30, 36), (34, 36), (32, 38), (29, 39), (35, 39)])
    c.grid(28, 42, ["PQPQPQPQP", "FfFfFfFfF"], T)


if __name__ == "__main__":
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        c = D.Canvas("ranger")
        fn(c)
        c.outline(keep_inside=D.empty_of("ranger", d) & D.empty_of("ranger_f", d))
        c.save(HERE, d)
    for base in ("ranger", "ranger_f"):      # the Ranger's hood does not move a whole pixel in the walk
        conf[f"{base}_a2"] = {"hand": "ranger_hawk", "ramps": base, "covers_head": False, "shifts": D.STILL}
        conf.pop(f"{base}_n2", None)         # approved by Jay 2026-12-22: addon 2 in the game, no longer a draft
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
