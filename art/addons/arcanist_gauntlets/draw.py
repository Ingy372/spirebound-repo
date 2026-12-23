"""The Arcanist's addon 2 (DRAFT; Jay's pick from the sketches, 2026-12-22: "A for the arcanist."): the Ember
Gauntlets, drawn by hand.

Plated gauntlets of blackened steel with a thin gilt cuff rim, from the elbow to the knuckles on both arms: a flared cuff at the elbow that stands a pixel
proud of the sleeve, two plates, and between the plates seams that glow (a red-orange seam with a hot core). The
casting hand's flame is the big change to the figure's shape (rule A15): it stands three times as tall as the base
flame, a red rim, orange and yellow inside and a white-hot core, rising from the palm. Nothing floats (A10, A19): the
flame sits in the hand. Nothing is worn on the head (A14).

The flame has no dark outline (the base flame has none); the gauntlets get one where they leave the figure.

  python art/addons/arcanist_gauntlets/draw.py      writes S.png and E.png here and local previews
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402

T = {"Y": ("gilt", 7), "g": ("gilt", 5), "G": ("gilt", 3), "h": ("gilt", 1), "d": ("gilt", 0),
     # blackened steel: a cool lit edge, a mid plate, two shades (the lead, 2026-12-22: gold gauntlets were "gold lumps
     # that fight the mantle's gold"; the plates are steel, only the cuff rim is gilt, the seams ember red)
     "I": ("iron", 7), "i": ("iron", 5), "k": ("iron", 3), "K": ("iron", 1),
     "t": ("torso", 2), "u": ("torso", 1),            # robe, where the base's own small flame is painted out
     "e": ("blaze", 0), "E": ("blaze", 2), "X": ("blaze", 5),
     **{str(i): ("blaze", i) for i in range(8)}}
EMPTY = {d: D.empty_of("arcanist", d) for d in "SE"}


def rows(c, spec):
    """spec: (y, x0, letters) per row, absolute pixels."""
    for y, x0, s in spec:
        c.grid(x0, y, [s], T)


# The flame, upright: a red rim, orange, amber, pale yellow, and a small white-hot core low in its body. Each view
# leans it (the top rows moved sideways) so its edge is never a straight line and it clears the mantle.
FLAME = ["....0....",
         "....0....",
         "....20...",
         "...0420..",
         "..02442..",
         "..04640..",
         ".0246420.",
         ".02467420",
         "024677420",
         "024677640",
         "046776420",
         "024664420",
         ".0244420.",
         "..00200.."]

# The flicker: eight walk frames that loop (frame 8 leads back into frame 1). Per frame: how far the tip sways
# (added to the lean of the top rows, fading to nothing at the foot), how many rows the tip loses (the flame dips),
# and a spark (dx, dy from the tip, tone) that leaves the tip, rises and dies. Standing uses frame 0: no sway.
FLICKER = [dict(sway=0, dip=0, spark=None),                  # 0 standing
           dict(sway=0, dip=0, spark=None),                  # 1
           dict(sway=1, dip=0, spark=(1, -1, 4)),            # 2 the tip leans, a spark leaves it
           dict(sway=1, dip=1, spark=(2, -3, 2)),            # 3 the flame dips, the spark rises
           dict(sway=0, dip=2, spark=(2, -5, 0)),            # 4 lowest; the spark dies red
           dict(sway=-1, dip=1, spark=None),                 # 5 it climbs back, leaning the other way
           dict(sway=-1, dip=0, spark=(-1, -1, 4)),          # 6 full height, a second spark
           dict(sway=0, dip=0, spark=(-2, -3, 2)),           # 7
           dict(sway=0, dip=0, spark=(-2, -5, 0))]           # 8 back to the shape of frame 1


def flame(c, x0, y0, lean, mirror=False, frame=0):
    """lean: how far each row is moved sideways, top row first (the last value repeats). frame picks the flicker."""
    f = FLICKER[frame]
    rows_ = FLAME[f["dip"]:]
    top = y0 + f["dip"]
    n = len(rows_)
    tip = None
    for j, r in enumerate(rows_):
        if mirror:
            r = r[::-1]
        sway = round(f["sway"] * max(0.0, 1 - j / (n * 0.55)))
        x = x0 + lean[min(j + f["dip"], len(lean) - 1)] + sway
        c.grid(x, top + j, [r], T)
        if tip is None:
            tip = (x + r.index("0"), top)
    if f["spark"]:
        dx, dy, tone = f["spark"]
        c.put(tip[0] + dx, tip[1] + dy, c.col("blaze", tone))


# ---- south ----------------------------------------------------------------------------------------------------
CAST_S = [(44, 29, "YYgGho"),          # the flared elbow cuff's gilt rim, two pixels proud of the sleeve
          (45, 30, "IiikKo"),          # the cuff itself, steel
          (46, 31, "KKKKo"),           # its shadow on the plate below
          (47, 32, "IikKo"),           # upper plate
          (48, 32, "eXEeo"),           # the glowing seam, a hot core in it
          (49, 33, "IikKo"),           # lower plate
          (50, 30, "KkiIikK"),         # the open hand under the flame: the knuckle plate and the fingers cupping it
          (51, 29, "okkikKK"),
          (52, 30, "ooooo")]
OFF_S = [(44, 48, "oYYgGo"),
         (45, 48, "oIiikKo"),
         (46, 49, "oKKKKo"),
         (47, 49, "oIikKo"),
         (48, 50, "oeXEeo"),
         (49, 51, "oIikKo"),
         (50, 52, "oIkK"),
         (51, 53, "ooo")]
LEAN_S = [-6, -5, -4, -4, -3, -3, -2, -1, 0]

# ---- east -----------------------------------------------------------------------------------------------------
CAST_E = [(48, 38, "oYIo"),            # the flared cuff stands a pixel above the forearm: a gilt rim, then steel
          (49, 38, "oYiKIo"),
          (50, 38, "ogkKIieo"),
          (51, 38, "oGKKikXIiIo"),
          (52, 39, "oKKkKEikIikIio"),  # the fist is held three pixels forward of the base hand, so the upright
          (53, 40, "ooKKekKikKiko"),   # flame clears the chest (Jay: "it should be up and down in the hand")
          (54, 42, "oooKKKKKKoo")]
COVER_E = [(47, 44, "utu"), (48, 44, "tut"), (49, 44, "utu"), (50, 46, "uu")]     # the base flame, painted out
OFF_E = [(36, 45, "Yg"),
         (37, 44, "IikK"),
         (38, 45, "eEe"),
         (39, 45, "ikK"),
         (40, 46, "KK")]
LEAN_E = [0]                           # straight up and down (Jay, 2026-12-22)


def south(c):
    rows(c, CAST_S[:6])
    rows(c, OFF_S)


def east(c):
    rows(c, OFF_E)
    rows(c, CAST_E)


def draw(d, frame=0):
    c = D.Canvas("arcanist")
    {"S": south, "E": east}[d](c)
    c.outline(keep_inside=EMPTY[d])
    if d == "S":
        flame(c, 21, 38, LEAN_S, mirror=True, frame=frame)
        rows(c, [(47, 31, "0"), (48, 30, "42"), (49, 30, "42"), (50, 29, "2")])     # over the base flame's last pixels
        rows(c, CAST_S[6:])                       # the hand lies over the flame's foot
    else:
        rows(c, COVER_E)
        flame(c, 47, 38, LEAN_E, frame=frame)
    return c


def composite(base, d, a1=True):
    im = Image.open(D.ART / "output" / base / "frames" / f"{d}_0.png").convert("RGBA")
    if a1:
        im.alpha_composite(Image.open(D.ART / "output" / f"{base}_a1" / "overlay" / f"{d}_0.png").convert("RGBA"))
    im.alpha_composite(Image.open(HERE / f"{d}.png"))
    return im


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "gauntlets"
    loc.mkdir(parents=True, exist_ok=True)
    for d in "SE":
        draw(d).save(HERE, d)
        for base in ("arcanist", "arcanist_m"):
            composite(base, d).save(loc / f"g_{base}_{d}.png")
            composite(base, d, a1=False).save(loc / f"g_{base}_{d}_noa1.png")
        # the flicker, on the standing figure (the walk poses come after the lead passes these two views)
        strip = Image.new("RGBA", (8 * 64, 64), (128, 128, 128, 255))
        frames = []
        for k in range(1, 9):
            im = Image.open(D.ART / "output" / "arcanist" / "frames" / f"{d}_0.png").convert("RGBA")
            im.alpha_composite(Image.open(D.ART / "output" / "arcanist_a1" / "overlay" / f"{d}_0.png").convert("RGBA"))
            im.alpha_composite(Image.fromarray(draw(d, k).px))
            strip.alpha_composite(im, ((k - 1) * 64, 0))
            fr = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
            fr.alpha_composite(im)
            frames.append(fr.resize((256, 256), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
        strip.save(loc / f"flicker_{d}.png")
        frames[0].save(loc / f"flicker_{d}_4x.gif", save_all=True, append_images=frames[1:], duration=100, loop=0)
    print("drawn")
