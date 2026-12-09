"""The Arcanist's addon 2 (DRAFT, round 3): the Ember Circlet, drawn by hand (rule A11).

Jay turned the Ember Crown down with the other stacked headpieces (rule A14). This piece adds nothing on top: a slim
gilt band lies on the dark hair, one pixel thick, and holds a single ember stone on the brow, the brightest thing on
the figure. The hair, the collar behind the head and the head's outline are untouched.
Unlike the Vanguard's helm, the Ranger's bare head and Tibia's mage (a curled hat, a feathered tiara).

  python art/addons/arcanist_circlet/draw.py   writes S.png E.png N.png W.png here and the settings into addons.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"g": ("gilt", 3), "G": ("gilt", 5), "Y": ("gilt", 7),
     "e": ("emberstone", 1), "E": ("emberstone", 4), "W": ("emberstone", 7)}


def south(c):
    c.grid(28, 35, [
        "g.........g",
        "GGGGYYYGGGG",
        "....YWEY",
        ".....Ee"], T)


def east(c):
    c.grid(27, 33, [
        "g",
        "GGGGGGGGGYWE",
        "..........Ee"], T)


def west(c):
    c.grid(27, 34, [
        "...........g",
        ".YYGGGGGGGGG",
        "EWY",
        "eE"], T)


def north(c):
    c.grid(28, 34, [
        "g........g",
        "GG......GG",
        "..GGYYGG"], T)


if __name__ == "__main__":
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=D.empty_of("arcanist", d) & D.empty_of("arcanist_m", d))
        c.save(HERE, d)
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    conf["arcanist_n2"] = {"hand": "arcanist_circlet", "ramps": "arcanist", "covers_head": False, "shifts": D.anchor_shifts("arcanist", "hair")}
    conf["arcanist_m_n2"] = {"hand": "arcanist_circlet", "ramps": "arcanist_m", "covers_head": False, "shifts": D.STILL}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    print("drawn")
