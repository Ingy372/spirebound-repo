"""The Arcanist's addon 2 (DRAFT, Jay's pick from the sketches, 2026-12-22: "i would lean towards B for the
arcanist"): the Magister's Sash, drawn by hand.

A broad sash of ivory silk with a gilt border down both sides lies from the left shoulder across the chest to the
right hip. Two wax seals in ember red, each stamped with a gilt dot and trailing a short ivory ribbon, are pinned on
its outer border, so the band itself runs unbroken. Where it ends at the hip hangs a clasped tome: a slate cover with gilt corners and a pale rune, its pages showing
along the fore edge and the foot. Nothing is worn on the head (rule A14); the tome hangs outside the robe's outline,
so the figure's shape changes from the front and the side. With the Magister's Mantle the sash lies over the yoke and
its chain. Ivory silk and sealing wax are the materials the base and the mantle do not have.

In the walk the piece moves with the chest; the tome swings a pixel at the hip and the ribbon tails trail a pixel
(`SWAY` below, read by art/pipeline/addon_overlay.py).

  python art/addons/arcanist_sash/draw.py       writes S.png E.png N.png W.png here, the settings into addons.json, and a local preview
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"g": ("gilt", 6), "G": ("gilt", 4), "h": ("gilt", 2), "Y": ("gilt", 7),
     "p": ("page", 7), "q": ("page", 5), "r": ("page", 3),
     "w": ("torso", 5), "x": ("torso", 3), "z": ("torso", 1),
     # the tome's cover: a deep ink blue the class did not have (key "ink" in outfit_palettes.py)
     "I": ("ink", 6), "i": ("ink", 3), "d": ("ink", 1),
     # the same band one tone down, for the back view (the figure's own shadow, as Tibia shades a back)
     "1": ("gilt", 5), "2": ("page", 6), "3": ("page", 4), "4": ("gilt", 3), "5": ("gilt", 1)}

TOME = ["gIIIgp",
        "Iiiiip",
        "Iiiiip",
        "GGGGYp",          # the clasp band across the cover, its clasp bright at the fore edge
        "Iiiiip",
        "gdddgq",
        ".qppq."]          # the pages along the foot
SEAL = ["wwx",             # a dark wax rim, lit on its upper left, round one bright stamp pixel
        "wYz",
        "xzz"]


def grid(c, x0, y0, rows, only=None):
    """Canvas.grid; `only` is a mask of the pixels that may be painted."""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            x, y = x0 + i, y0 + j
            if ch in ". " or (only is not None and not only[y, x]):
                continue
            c.put(x, y, c.col(*T[ch]))


def seal(c, x, y):
    """A seal with its two ribbon tails hanging three and two pixels below it."""
    grid(c, x, y, SEAL)
    grid(c, x + 1, y + 3, ["qq", "qr", "r"])


def sash(c, top, rows, slope):
    """The band, four pixels wide all the way: lit gilt border, two of silk, shaded gilt border. top = (x of its
    right border, y) at the shoulder; it leans left by `slope` a row. Returns the right border's x per row."""
    xs = {}
    for i in range(rows):
        y = top[1] + i
        x = round(top[0] - i * slope)
        xs[y] = x
        grid(c, x - 3, y, ["gpqG" if i % 5 else "gpqh"])         # a darker stitch on the border every fifth row
    return xs


def south(c):
    xs = sash(c, (47, 36), 15, 0.47)
    seal(c, xs[41] - 1, 40)                                       # pinned on the sash's outer border
    seal(c, xs[47] - 1, 45)
    grid(c, 38, 51, TOME)                                         # the tome on the right hip, hung from the sash's end
    grid(c, 38, 50, ["hGGGh"])                                    # its hanging strap closes the sash's end


def east(c):
    xs = sash(c, (44, 41), 14, 0.45)
    grid(c, xs[45] - 5, 44, SEAL)                                 # on the border away from the flame hand
    grid(c, xs[45] - 5, 47, ["qq", "qr", "r"])
    grid(c, xs[50] - 5, 49, ["xxz", "xYz", "zzz"])                # a darker rim: this one lies on the mantle's gilt edge
    grid(c, xs[50] - 5, 52, ["qq", "qr", "r"])
    grid(c, 33, 56, TOME)
    grid(c, 34, 55, ["hGGh"])


def west(c):
    """Her left side: the sash comes down from the near shoulder across the chest and goes round to the far hip,
    where the tome hangs half hidden behind her."""
    xs = sash(c, (42, 42), 12, 0.45)
    seal(c, xs[45] - 1, 44)
    seal(c, xs[50] - 1, 49)
    grid(c, 31, 52, TOME, only=EMPTY["W"])


def north(c):
    """From behind: the sash crosses the back from the left shoulder to the right hip, over the mantle; the seals
    are on the chest and do not show; the tome hangs at the right hip."""
    for i, x in enumerate(range(33, 52)):
        y = round(47 - i * 0.24)
        grid(c, x, y, ["1", "2", "3", "4" if i % 5 else "5"])
    grid(c, 52, 40, TOME)


EMPTY = {d: D.empty_of("arcanist", d) & D.empty_of("arcanist_m", d)
         & D.empty_of("arcanist_a1", d) & D.empty_of("arcanist_m_a1", d) for d in "SENW"}


def composite(base, d):
    out = np.array(Image.open(D.ART / "output" / base / "frames" / f"{d}_0.png").convert("RGBA"))
    for layer in (D.ART / "output" / f"{base}_a1" / "frames" / f"{d}_0.png", HERE / f"{d}.png"):
        a = np.array(Image.open(layer).convert("RGBA"))
        m = a[..., 3] > 0
        out[m] = a[m]
    return out


STEP = [0, 0, 1, 1, 0, 0, 1, 1, 0]                 # the walk frames in which a hanging thing lags (frame 0 stands)
SWING = [0, 0, -1, -1, 0, 0, 1, 1, 0]              # ... or swings from side to side


def box(x0, y0, x1, y1, shift):
    return {"xmin": x0, "ymin": y0, "xmax": x1, "ymax": y1, "shift": shift}


# The tome swings a pixel at the hip and the ribbon tails trail a pixel; boxes are in the standing frame's pixels.
SWAY = {
    "S": [box(37, 50, 44, 59, [[k, 0] for k in SWING]), box(45, 43, 46, 45, [[k, 0] for k in SWING]),
          box(42, 48, 43, 50, [[k, 0] for k in SWING])],
    "N": [box(51, 39, 58, 47, [[-k, 0] for k in SWING])],
    "E": [box(32, 55, 39, 63, [[-k, 0] for k in STEP]), box(37, 47, 38, 49, [[-k, 0] for k in STEP]),
          box(35, 52, 36, 54, [[-k, 0] for k in STEP])],
    "W": [box(30, 51, 37, 59, [[k, 0] for k in STEP]), box(41, 47, 42, 49, [[k, 0] for k in STEP]),
          box(38, 52, 39, 54, [[k, 0] for k in STEP])],
}
CHEST = {"S": (38, 40, 50, 50), "E": (36, 42, 46, 54), "N": (34, 42, 52, 50), "W": (33, 42, 44, 54)}


def body_shifts(base):
    """How far the chest has moved in every walk frame (a patch of the standing chest matched in each frame); a
    jump of more than a pixel is a bad match and is held to one."""
    sh = D.head_shifts(base, CHEST)
    return {d: [[max(-1, min(1, x)), max(-1, min(1, y))] for x, y in row] for d, row in sh.items()}


if __name__ == "__main__":
    import json
    for d, fn in (("S", south), ("E", east), ("N", north), ("W", west)):
        c = D.Canvas("arcanist")
        fn(c)
        c.outline(keep_inside=EMPTY[d])
        c.save(HERE, d)
    conf_p = HERE.parent / "addons.json"
    conf = json.loads(conf_p.read_text(encoding="utf-8"))
    for base in ("arcanist", "arcanist_m"):
        conf[f"{base}_n2"] = {"hand": "arcanist_sash", "ramps": base, "covers_head": False,
                              "shifts": body_shifts(base), "sway": SWAY}
    conf_p.write_bytes(json.dumps(conf, indent=1).encode())
    loc = D.ART.parent / ".local" / "review" / "addons" / "sash"
    loc.mkdir(parents=True, exist_ok=True)
    grey = (128, 128, 128, 255)
    sheet = Image.new("RGBA", (4 * 266 + 10, 2 * (64 * 4 + 64 + 30)), grey)
    for j, base in enumerate(("arcanist", "arcanist_m")):
        for i, d in enumerate("SENW"):
            im = Image.fromarray(composite(base, d))
            im.save(loc / f"{base}_{d}.png")
            sheet.alpha_composite(im.resize((256, 256), Image.NEAREST), (10 + i * 266, 10 + j * 350))
            sheet.alpha_composite(im, (10 + i * 266 + 96, 276 + j * 350))
    sheet.save(loc / "sash_views.png")
    print("drawn", loc / "sash_views.png")
