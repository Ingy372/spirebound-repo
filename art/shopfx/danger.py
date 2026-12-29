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
    return ["".join(r) for r in g]


# =============================================================================================================
# Second drawing (the lead, 2026-12-29): the mark is attached to the TILE, so it lies above the ground and below people,
# monsters and names, and may fill the tile. Solid slabs of scorched ground in clean tones, real fissures two to four
# wide with a white-hot core, three tile drawings whose cracks meet at the shared edges, and a ragged crumbling border
# on every side that has no marked neighbour.
PAL2 = {"k": "1c0806", "d": "3c150c", "s": "5a2410", "h": "93441c", "m": "9c1608", "r": "dc2a0e", "a": "ff7c18", "y": "ffd23c", "w": "fff8d4"}
# every drawing's cracks cross the left and right edges at y 9-10 and the top and bottom edges at x 21-22
EDGE = {"l": (-1.0, 9.5), "r": (32.0, 9.5), "t": (21.5, -1.0), "b": (21.5, 32.0)}
VARIANTS = [
    {"runs": [("l", [(6, 13), (13, 16), (16, 23), (20, 28)], "b"), ("t", [(20, 4), (23, 7), (26, 12)], "r")],
     "side": [[(13, 16), (17, 14), (19, 17)], [(16, 23), (11, 25), (8, 29)], [(6, 13), (4, 18), (6, 22)]]},
    {"runs": [("l", [(7, 7), (14, 12)], None), ("r", [(25, 8), (19, 9), (14, 12)], None), ("t", [(20, 5), (17, 8), (14, 12)], None),
              ("b", [(23, 26), (19, 21), (16, 17), (14, 12)], None)],
     "side": [[(19, 21), (25, 20), (28, 23)], [(7, 7), (9, 3)], [(16, 17), (10, 19), (7, 24)]]},
    {"runs": [("l", [(5, 6), (11, 4), (17, 5)], "t"), ("b", [(24, 27), (27, 20), (25, 14)], "r")],
     "side": [[(8, 16), (13, 20), (12, 26)], [(13, 20), (18, 21)], [(27, 20), (22, 17), (18, 14)], [(11, 4), (13, 9)]]},
]


def hs(x, y, s=0):
    v = (int(x) * 374761393 + int(y) * 668265263 + s * 2246822519) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF) / 65535.0


def _segs(variant, mask):
    """The cracks of one drawing as (x0, y0, r0, x1, y1, r1): r is half the crack's width. A crack that would leave by
    a side with no marked neighbour stops short of the border and thins to nothing."""
    V = VARIANTS[variant]
    out = []
    for (e0, mid, e1) in V["runs"]:
        pts = [(float(x), float(y), 1.35) for (x, y) in mid]
        for end, at in ((e0, 0), (e1, len(pts) if e0 else len(pts))):
            if end is None:
                continue
            if end in mask:                                        # it runs straight across the join for three pixels, so any two drawings meet
                ex, ey = EDGE[end]
                inner = (ex + (3.5 if end == "l" else -3.5 if end == "r" else 0), ey + (3.5 if end == "t" else -3.5 if end == "b" else 0), 1.0)
                if end == e0:
                    pts.insert(0, inner)
                else:
                    pts.append(inner)
                p = (ex, ey, 1.0)
            else:                                                  # no neighbour: it dies a few pixels inside the border
                ex, ey = EDGE[end]
                nx, ny = (pts[0] if end == e0 else pts[-1])[:2]
                p = (ex + (nx - ex) * 0.42, ey + (ny - ey) * 0.42, 0.0)
            if end == e0:
                pts.insert(0, p)
            else:
                pts.append(p)
        for a_, b_ in zip(pts, pts[1:]):
            out.append((*a_, *b_))
    for sd in V["side"]:
        n = len(sd) - 1
        for i, (a_, b_) in enumerate(zip(sd, sd[1:])):
            out.append((a_[0], a_[1], 0.9 * (1 - i / n), b_[0], b_[1], 0.9 * (1 - (i + 1) / n) - 0.25))
    return out


def piece(variant, mask, f):
    """One tile of the mark: `variant` 0..2, `mask` the sides that have a marked neighbour (letters of "lrtb"), frame f.
    Returns 32 rows of letters."""
    lv = LEVEL[f]
    segs = _segs(variant, mask)
    g = [["."] * 32 for _ in range(32)]
    inside = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            ok = True
            dl, dr, dt, db = x, 31 - x, y, 31 - y
            for side, dist, along in (("l", dl, y), ("r", dr, y), ("t", dt, x), ("b", db, x)):
                if side not in mask:                               # a crumbling border: it steps in and out by one to four pixels
                    inset = 1 + int(hs(along // 3, ord(side), 7 + variant) * 3.4) + (1 if hs(along, ord(side), 3) > 0.8 else 0)
                    if dist < inset:
                        ok = False
            for (sa, da), (sb, db_) in ((("l", dl), ("t", dt)), (("r", dr), ("t", dt)), (("l", dl), ("b", db)), (("r", dr), ("b", db))):
                if sa not in mask and sb not in mask and da + db_ < 7 + int(hs(da, db_, 5) * 2):
                    ok = False                                     # an outer corner is broken off
            inside[y][x] = ok
    for y in range(32):
        for x in range(32):
            if not inside[y][x]:
                continue
            best, side_ = 99.0, 0.0
            for (x0, y0, r0, x1, y1, r1) in segs:
                vx, vy = x1 - x0, y1 - y0
                L2 = vx * vx + vy * vy or 1.0
                t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / L2))
                px_, py_ = x0 + vx * t, y0 + vy * t
                r = r0 + (r1 - r0) * t
                if r <= 0.05:
                    continue
                d = ((x - px_) ** 2 + (y - py_) ** 2) ** 0.5 - r
                if d < best:
                    best, side_ = d, (x - px_) + (y - py_)
            edge_d = min(x, 31 - x, y, 31 - y)
            blot = hs(x // 5 + variant * 9, y // 4, 21) > 0.55 and edge_d >= 4      # a paler plate here and there, never at a join
            c = "s" if blot else "d"
            if best <= -0.75:
                c = "yyww"[lv - 1]                                 # the white-hot core, where the crack is widest
            elif best <= 0.0:
                c = "aaay"[lv - 1]
            elif best <= 0.9:
                c = "mrra"[lv - 1]                                 # the crack's glowing wall
            elif best <= 1.9:
                c = "h" if side_ > 0 else "k"                      # the slab's broken edge: lit on the crack's far bank, dark on the near one
            elif best <= 2.8 and lv == 4:
                c = "m"                                            # at the height of the swell the glow reaches onto the slab
            g[y][x] = c
    for y in range(32):                                            # the outer border has thickness: a lit rim above and left, a dark one below and right
        for x in range(32):
            if not inside[y][x] or g[y][x] not in "ds":
                continue
            out_ul = (y == 0 or not inside[y - 1][x]) and "t" not in mask or (x == 0 or not inside[y][x - 1]) and "l" not in mask
            out_dr = (y == 31 or not inside[y + 1][x]) and "b" not in mask or (x == 31 or not inside[y][x + 1]) and "r" not in mask
            if out_dr:
                g[y][x] = "k"
            elif out_ul:
                g[y][x] = "h"
    return ["".join(r) for r in g]


def arr(rows, pal):
    a = np.zeros((32, 32, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                v = pal[ch]
                a[y, x] = (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)
    return a


def patch(cells, f):
    """The mark over a set of tiles {(tx, ty)}: each tile picks its drawing by where it is and its piece by which
    neighbours are marked, as the client will."""
    out = {}
    for (tx, ty) in cells:
        mask = "".join(k for k, (dx, dy) in (("l", (-1, 0)), ("r", (1, 0)), ("t", (0, -1)), ("b", (0, 1))) if (tx + dx, ty + dy) in cells)
        out[(tx, ty)] = arr(piece((tx * 2 + ty * 3 + (tx * ty) % 2) % 3, mask, f), PAL2)
    return out


def write():
    out = ["# boss_danger2 (the FALLBACK for a client without the tile-attached mark; 10 frames, one tile, an ordinary effect):",
           "# a boss's mark on a tile about to be hit. Leave this tile. Glowing fissures with red banks run across the tile and",
           "# on into the tiles beside it, swelling from red to white-hot twice a second. Thin lines only and no grain, because an",
           "# ordinary effect is drawn over whoever stands there. The full mark (slabs, wide fissures, ragged border) is drawn by",
           "# art/shopfx/danger.py piece(); it lies under the figures and needs the client to attach it to the tile.",
           "# k the dark lip, m deep red, r red, a orange, y yellow, w white-hot.", "# loop",
           "# palette " + " ".join(f"{k}={v}" for k, v in PAL.items())]
    for f in range(10):
        out.append(f"# frame {f}")
        out += frame(f)
    (ROOT / "art" / "effects" / "hand" / "boss_danger2.txt").write_bytes(("\n".join(out) + "\n").encode("utf8"))


def tiles(name):
    import handfx
    return [a[32:, 32:] for a in handfx.load(name)[1]]


def scene(ground, cells, f, old=None, safe=None, size=(5, 5), over=False):
    """Bramblejaw and a player on a real floor. `cells`: the tiles marked. old: today's mark (an ordinary effect, laid
    over everything, as the game draws it). Otherwise the new mark, attached to the tile: above the ground, below the
    figures and their names (over=True lays it over them instead: the fallback's case)."""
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
    figs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if size[1] >= 5:
        figs.alpha_composite(boss, (2 * 32 + 32 - 72, 2 * 32 + 32 - 72))
        figs.alpha_composite(man, (3 * 32 + 32 - 72, 3 * 32 + 32 - 72))
    else:
        figs.alpha_composite(man, (1 * 32 + 32 - 72, (size[1] - 1) * 32 + 32 - 72))
    fx_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if old is not None:
        for (tx, ty) in cells:
            fx_.alpha_composite(Image.fromarray(old[f % len(old)]), (tx * 32, ty * 32))
    else:
        for (tx, ty), a in patch(set(cells), f).items():
            fx_.alpha_composite(Image.fromarray(a), (tx * 32, ty * 32))
    if safe is not None:
        fx_.alpha_composite(Image.fromarray(safe[f % len(safe)]), ((size[0] - 1) * 32, 0))
    if old is not None or over:
        im.alpha_composite(figs); im.alpha_composite(fx_)
    else:
        im.alpha_composite(fx_); im.alpha_composite(figs)
    d = ImageDraw.Draw(im)
    if size[1] >= 5:
        for (nm, tx, ty) in (("Bramblejaw", 2, 2), ("Ingy", 3, 3)):
            cx, top = tx * 32 + 8, ty * 32 - 30 if nm == "Bramblejaw" else ty * 32 - 22
            w = d.textlength(nm)
            d.text((cx - w / 2 + 1, top + 1), nm, fill=(0, 0, 0, 255)); d.text((cx - w / 2, top), nm, fill=(0, 192, 0, 255))
            d.rectangle((cx - 14, top + 12, cx + 13, top + 15), fill=(0, 0, 0, 255)); d.rectangle((cx - 13, top + 13, cx + 12, top + 14), fill=(0, 192, 0, 255))
    return im


SQUARE = [(x, y) for y in range(1, 4) for x in range(1, 4)]


def main():
    write()
    out = ROOT / ".local" / "review" / "sp3_danger"
    out.mkdir(parents=True, exist_ok=True)
    old, safe = tiles("boss_danger"), tiles("boss_safe")
    GRASS, EARTH, CAVE = 4526, 351, 839
    a = scene(GRASS, SQUARE, 3, old=old)
    b = scene(GRASS, SQUARE, 3)
    Z = 3
    sheet = Image.new("RGBA", (a.width * Z * 2 + 36, 54 + a.height * Z + 16 + a.height + 12), (44, 44, 50, 255))
    d = ImageDraw.Draw(sheet)
    d.text((12, 8), "The bosses' danger mark on a 3 by 3 under Bramblejaw. Left: today's. Right: the new one. Three times game size; game size below.", fill=(240, 240, 240, 255))
    d.text((12, 24), "The new mark lies on the ground: Bramblejaw, the player and their names are drawn over it. Today's is drawn over them.", fill=(200, 200, 200, 255))
    sheet.alpha_composite(a.resize((a.width * Z, a.height * Z), Image.NEAREST), (12, 46))
    sheet.alpha_composite(b.resize((b.width * Z, b.height * Z), Image.NEAREST), (24 + a.width * Z, 46))
    sheet.alpha_composite(a, (12, 56 + a.height * Z)); sheet.alpha_composite(b, (24 + a.width * Z, 56 + a.height * Z))
    sheet.save(out / "danger_for_jay.png")
    # my own check: three floors, the four levels of the swell, 449 beside it; then one tile alone and a line of tiles
    chk = Image.new("RGBA", (4 * 328 + 8, 3 * 328 + 8 + 2 * 138), (44, 44, 50, 255))
    for r, gr in enumerate((GRASS, EARTH, CAVE)):
        for c, f in enumerate((0, 1, 2, 3)):
            chk.alpha_composite(scene(gr, SQUARE, f, safe=safe).resize((320, 320), Image.NEAREST), (8 + c * 328, 8 + r * 328))
    for r, gr in enumerate((EARTH, CAVE)):
        y = 3 * 328 + 8 + r * 138
        one = scene(gr, [(1, 1)], 0, size=(3, 2), safe=safe)
        ln = scene(gr, [(x, 1) for x in range(1, 6)], 0, size=(7, 2), safe=safe)
        col = scene(gr, [(1, 0), (1, 1)], 3, size=(3, 2))
        chk.alpha_composite(one.resize((one.width * 2, 128), Image.NEAREST), (8, y))
        chk.alpha_composite(ln.resize((ln.width * 2, 128), Image.NEAREST), (8 + 200, y))
        chk.alpha_composite(col.resize((col.width * 2, 128), Image.NEAREST), (8 + 200 + 456, y))
    chk.save(out / "own_check.png")
    # the numbers
    full = [arr(piece(0, "lrtb", f), PAL2) for f in range(10)]
    seams = 0
    for v in range(3):                                             # every drawing's edge must meet every other's: the crack pixels on the shared edge
        for w_ in range(3):
            A, B = piece(v, "lrtb", 3), piece(w_, "lrtb", 3)
            hot = "aywr"
            seams += sum((A[y][31] in hot) != (B[y][0] in hot) for y in range(32)) + sum((A[31][x] in hot) != (B[0][x] in hot) for x in range(32))
    widths = []
    for v in range(3):
        rows = piece(v, "lrtb", 3)
        hot = [[c in "ayw" for c in row] for row in rows]
        best = 0
        for y in range(32):
            for x in range(32):
                if hot[y][x]:
                    hx = sum(1 for d in range(-6, 7) if 0 <= x + d < 32 and all(hot[y][min(x, x + d):max(x, x + d) + 1])) 
                    vy = sum(1 for d in range(-6, 7) if 0 <= y + d < 32 and all(hot[yy][x] for yy in range(min(y, y + d), max(y, y + d) + 1)))
                    best = max(best, min(hx, vy))
        widths.append(best)
    lone = min(int((arr(piece(v, "", 0), PAL2)[..., 3] > 0).sum()) for v in range(3))
    print(f"crack pixels that fail to meet at a shared edge, all nine pairings of the three drawings: {seams}")
    print(f"the hot part of a crack at its widest, in each drawing (pixels): {widths}; colours: {len(PAL2)}; a tile alone fills at least {lone * 100 // 1024}% of its tile")
    print(out / "danger_for_jay.png")
    print(out / "own_check.png")


if __name__ == "__main__":
    main()
