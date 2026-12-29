"""The bosses' danger mark, redrawn (Jay, 2026-12-28, on Bramblejaw's stomp: "i do not like this artwork for his attacks
at all. i dont know what this is"). One tile of 32 x 32 that joins its neighbours on every side: the ground itself
cracks and glows, so nine side by side are one patch of breaking ground, seen from straight above.
  python art/shopfx/danger.py   -> art/effects/hand/boss_danger2.txt (NOT installed: 448 stays as it is until Jay's yes)
                                   and .local/review/sp3_danger/ (pictures with Tibia's ground: local only)"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "art" / "effects" / "hand"))
sys.path.insert(0, str(ROOT / "art" / "shop"))

PAL = {"k": "2a0604", "m": "6e0c08", "r": "d21c10", "a": "ff6a14", "y": "ffc832", "w": "fff6c8"}
# The fissures, as points in the tile (0..31). Each leaves the tile where another enters the next tile, so they run on:
#   A comes in by the left edge at y 9 and goes out by the foot at x 21; B comes in by the top at x 21 and goes out by
#   the right edge at y 9. Side cracks split off and die inside the tile.
MAIN = [[(-1, 9), (3, 10), (6, 13), (10, 12), (13, 16), (12, 20), (16, 23), (19, 27), (21, 32)],
        [(21, -1), (20, 3), (23, 6), (22, 10), (26, 12), (29, 10), (32, 9)]]
SIDE = [[(10, 12), (11, 8), (14, 5), (13, 2)], [(13, 16), (17, 15), (19, 17)], [(16, 23), (12, 25), (9, 29), (6, 30)],
        [(26, 12), (27, 16), (25, 20), (27, 24)], [(6, 13), (4, 17), (5, 21)]]
EMBERS = [(3, 3), (27, 3), (8, 22), (22, 20), (17, 9), (29, 28), (2, 27), (24, 29), (9, 17), (30, 17), (17, 30), (6, 6)]
LEVEL = [1, 2, 3, 4, 2, 1, 2, 3, 4, 2]                             # two swells a second, each ending white-hot


def line(pts):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            out.append((x0 + round((x1 - x0) * i / n), y0 + round((y1 - y0) * i / n)))
    return out


def frame(f):
    lv = LEVEL[f]
    g = [["."] * 32 for _ in range(32)]

    def put(x, y, ch, weak=False):
        x, y = x % 32, y % 32                                      # what leaves one edge comes in by the other: the tiles join
        if weak and g[y][x] != ".":
            return
        g[y][x] = ch

    main = [p for s in MAIN for p in line(s)]
    side = [p for s in SIDE[:3] for p in line(s)]
    for (x, y) in main:                                            # a fissure is three wide: a hot core between two red banks
        for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            put(x + d[0], y + d[1], "k" if lv == 1 else "m" if lv < 4 else "r", True)
    for (x, y) in side:
        put(x + 1, y, "k", True)
    for (x, y) in side:
        put(x, y, {1: "m", 2: "r", 3: "r", 4: "a"}[lv])
    for (x, y) in main:
        put(x, y, {1: "r", 2: "a", 3: "y", 4: "w" if (x + y) % 3 == 0 else "y"}[lv])
    for y in range(32):                                            # the whole tile reddens: about one grain in six, so what stands on it shows through
        for x in range(32):
            if (x + 3 * y) % 8 == 0 or (x + 3 * y) % 8 == 5 and (x * 5 + y) % 3 == 0:
                put(x, y, "r" if lv < 3 else "a", True)
    return ["".join(r) for r in g]


def write():
    out = ["# boss_danger2 (to take effect 448's place on Jay's yes; 10 frames, one tile): a boss's mark on a tile about to be hit.",
           "# Leave this tile. The ground itself breaks: glowing fissures with a dark broken lip run across the tile and on into",
           "# the tiles beside it, swelling from red to white-hot twice a second, and the whole tile reddens in a fine grain (about",
           "# one pixel in six),",
           "# so whoever stands on it stays in plain sight and nine tiles are one red patch. Jagged and red where boss_safe is round and pale.",
           "# k the dark lip, m deep red, r red, a orange, y yellow, w white-hot.", "# loop",
           "# palette " + " ".join(f"{k}={v}" for k, v in PAL.items())]
    for f in range(10):
        out.append(f"# frame {f}")
        out += frame(f)
    (ROOT / "art" / "effects" / "hand" / "boss_danger2.txt").write_bytes(("\n".join(out) + "\n").encode("utf8"))


def tiles(name):
    import handfx
    return [a[32:, 32:] for a in handfx.load(name)[1]]


def scene(ground, mark, f, safe=None, size=(5, 5)):
    """A 3 by 3 of the mark under Bramblejaw, a player on its corner, on a real floor; the mark is laid over everything,
    the worst the game can do."""
    from spriteview import Sprites, load_items
    import fx2
    items, spr = load_items(), Sprites()
    W, H = size[0] * 32, size[1] * 32
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    g = spr.get(items[ground]["sprites"][0]).convert("RGBA")
    for ty in range(size[1]):
        for tx in range(size[0]):
            im.alpha_composite(g.crop((g.width - 32, g.height - 32, g.width, g.height)), (tx * 32, ty * 32))
    boss = Image.open(ROOT / "art" / "output" / "bramblejaw" / "frames" / "S_0.png").convert("RGBA")
    man = Image.fromarray(fx2.Stage(64, 64, 0, 0).man())
    def stand(pic, tx, ty):                                        # a creature is drawn 8 px up and left of its tile
        im.alpha_composite(pic, (tx * 32 + 32 - 64 - 8 + 0, ty * 32 + 32 - 64 - 8))
    figs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    figs.alpha_composite(boss, (2 * 32 + 32 - 72, 2 * 32 + 32 - 72))
    figs.alpha_composite(man, (3 * 32 + 32 - 72, 3 * 32 + 32 - 72))
    im.alpha_composite(figs)
    fx_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if mark is not None:
        for ty in range(1, 4):
            for tx in range(1, 4):
                fx_.alpha_composite(Image.fromarray(mark[f % len(mark)]), (tx * 32, ty * 32))
    if safe is not None:
        fx_.alpha_composite(Image.fromarray(safe[f % len(safe)]), (4 * 32, 0))
    im.alpha_composite(fx_)
    d = ImageDraw.Draw(im)
    for (nm, tx, ty, col) in (("Bramblejaw", 2, 2, (0, 192, 0, 255)), ("Ingy", 3, 3, (0, 192, 0, 255))):
        cx, top = tx * 32 + 8, ty * 32 - 30 if nm == "Bramblejaw" else ty * 32 - 22
        w = d.textlength(nm)
        d.text((cx - w / 2 + 1, top + 1), nm, fill=(0, 0, 0, 255)); d.text((cx - w / 2, top), nm, fill=col)
        d.rectangle((cx - 14, top + 12, cx + 13, top + 15), fill=(0, 0, 0, 255)); d.rectangle((cx - 13, top + 13, cx + 12, top + 14), fill=col)
    cover = int(((np.array(fx_)[..., 3] > 0) & (np.array(figs)[..., 3] > 0)).sum()) * 100 // max(1, int((np.array(figs)[..., 3] > 0).sum()))
    return im, cover


def main():
    write()
    out = ROOT / ".local" / "review" / "sp3_danger"
    out.mkdir(parents=True, exist_ok=True)
    new, old, safe = tiles("boss_danger2"), tiles("boss_danger"), tiles("boss_safe")
    LIGHT, DARK = int(sys.argv[1]) if len(sys.argv) > 1 else 4526, int(sys.argv[2]) if len(sys.argv) > 2 else 351
    PK = 9                                                         # the frame shown: a swell near its height
    a, ca = scene(LIGHT, old, 3)
    b, cb = scene(LIGHT, new, 3)
    Z = 3
    W = a.width * Z * 2 + 36
    sheet = Image.new("RGBA", (W, 40 + a.height * Z + 30 + a.height + 20), (44, 44, 50, 255))
    d = ImageDraw.Draw(sheet)
    d.text((12, 10), "The bosses' danger mark on a 3 by 3 under Bramblejaw. Left: today's. Right: the new one. Three times game size; game size below.", fill=(240, 240, 240, 255))
    sheet.alpha_composite(a.resize((a.width * Z, a.height * Z), Image.NEAREST), (12, 34))
    sheet.alpha_composite(b.resize((b.width * Z, b.height * Z), Image.NEAREST), (24 + a.width * Z, 34))
    sheet.alpha_composite(a, (12, 44 + a.height * Z)); sheet.alpha_composite(b, (24 + a.width * Z, 44 + a.height * Z))
    sheet.save(out / "danger_for_jay.png")
    rows = []                                                      # my own check: light and dark floor, every level of the swell, 449 beside it
    for gr in (LIGHT, DARK):
        row = [scene(gr, old, 3, safe)[0]] + [scene(gr, new, f, safe)[0] for f in (0, 1, 2, 3)]
        rows.append(row)
    chk = Image.new("RGBA", (5 * (160 * 2 + 8) + 8, 2 * (160 * 2 + 8) + 8), (44, 44, 50, 255))
    for r, row in enumerate(rows):
        for c, p in enumerate(row):
            chk.alpha_composite(p.resize((320, 320), Image.NEAREST), (8 + c * 328, 8 + r * 328))
    chk.save(out / "own_check.png")
    px = [int((t[..., 3] > 0).sum()) for t in new]
    print(f"new mark: pixels drawn per frame {px} of 1024; of the figures, covered at most: today's {max(scene(LIGHT, old, f)[1] for f in range(10))}%, new {max(scene(LIGHT, new, f)[1] for f in range(10))}%")
    seam = all((np.array(t)[:, 0, 3] > 0).sum() <= 4 for t in new)
    print(out / "danger_for_jay.png")


if __name__ == "__main__":
    main()
