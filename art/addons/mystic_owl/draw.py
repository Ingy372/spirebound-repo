"""The Mystic's addon 2, the Owl Companion: a hand-drawn TIDY of the owl Jay kept (DRAFT, not in the game).

Jay, 2026-12-08: "the cloak on the mystic and the owl": the owl stays as her addon 2, the one pet among the class
addons. The owl in the game is the November render: beside the new stole it reads as a white lump, with no face from
the south or east. This is the same owl in the same place, size and colours, drawn by hand (rule A11) so it has ear
tufts, a pale face with two amber eyes and a beak, a barred chest and a folded dark wing. From behind it looks back
over its shoulder, as owls do. It sits still on the shoulder in the walk, as the rendered one does (its box moves a
pixel at most). Nothing is installed from here until the lead and Jay have seen before and after.

  python art/addons/mystic_owl/draw.py        writes S.png E.png N.png W.png here and the settings into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"W": ("disc", 7), "w": ("owl", 4), "g": ("owl", 1), "D": ("wing", 4), "d": ("wing", 1),
     "Y": ("owl_eye", 4), "b": ("beak", 2), "t": ("talon", 4)}


def south(c):
    c.grid(37, 31, [
        ".d....d",
        ".DwwwwD",
        "DWYWWYWD",
        "DWWbbWWD",
        ".wWWWwgdd",
        ".wWgWgdDd",
        ".gWWgwddDd",
        "..wgwgddd",
        "...t.tdd"], T)


def east(c):
    c.grid(28, 21, [
        "...dDDd",
        "..DwwWWd",
        ".dDwWYWWb",
        ".dDDwWWW",
        ".ddDwWgW",
        ".ddDDwWg",
        "..ddDwgw",
        "..dddgw",
        "...ddtt",
        "....d"], T)


def north(c):
    c.grid(18, 30, [
        "..d....d",
        "..DwwwwD",
        ".DWYWWYWD",
        ".DWWbbWWD",
        "..DDwwDDd",
        "..dDdDdDd",
        "..ddDdDddd",
        "...ddDddd",
        "....dddd",
        ".....dd"], T)


def west(c):
    c.grid(27, 41, [
        "...dDDd",
        "..dWWwwD",
        ".bWWYWwDd",
        "..WWWwDDd",
        "..WgWwDdd",
        "..gWwDDddd",
        "...wgwDddd",
        "...ttdddd",
        "......ddd",
        ".......d"], T)


if __name__ == "__main__":
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        c = D.Canvas("mystic")
        fn(c)
        c.outline()
        c.save(HERE, d)
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for base in ("mystic", "mystic_m"):
        conf[f"{base}_n2"] = {"hand": "mystic_owl", "ramps": base, "covers_head": False, "shifts": D.STILL}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
