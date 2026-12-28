"""Lays the pieces Jay approved on 28 December out in the game's own form, ready to be packed: nothing is installed,
no client is opened and the shop stays switched off.  python art/shopfx/stage.py  ->  art/shopfx/stage/<name>/frame_NN.png,
stage/manifest.json, stage/proof.png

The game's effect is a picture of 64 x 64 whose own tile is its bottom-right quarter (x 32..63, y 32..63).
  finishers (scythe, anvil): 96 x 96, the monster's tile in the middle: four pieces a b c d, as the falling star is.
  the snow crystals: one effect on the wearer's tile (a player is drawn 8 px up and left of his tile).
  footprints (flowers, molten rock): one effect on the tile he has just left, holding that tile's two footfalls, in
    each of the four ways he can walk. The ground is seen from straight above, so a print walking north or south is the
    same print a quarter turn round.
  the comet's tail: one effect on the tile he has just left, holding only that tile's 32 px of the tail, so the tiles
    join into one tail behind him; four ways.
  the ducklings: followers, not an effect: a small creature look, four ways, four walk frames each."""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import trails
from kit import F, X, OUT, PANEL, GREY, hsh, over

HERE = Path(__file__).resolve().parent
STAGE = HERE / "stage"
PIECES_AT = {"a": ((0, 0), (0, 0, 64, 64)), "b": ((1, 0), (64, 0, 96, 64)), "c": ((0, 1), (0, 64, 64, 96)), "d": ((1, 1), (64, 64, 96, 96))}
MAN = []
NEXT = [720]                                                       # staging numbers 720 and up (700 to 712 are the shop session's)


def save(name, frames, ms, where):
    d = STAGE / name
    d.mkdir(parents=True)
    for i, a in enumerate(frames):
        assert a.shape[:2] == (64, 64), name
        Image.fromarray(a).save(d / f"frame_{i:02d}.png")
    MAN.append({"name": name, "staging_id": NEXT[0], "frames": len(frames), "ms": ms, "where": where})
    NEXT[0] += 1


def finisher(name, src, land):
    big = [np.array(Image.open(f).convert("RGBA")) for f in sorted((OUT / src).glob("f_*.png"))]
    for k, ((tx, ty), box) in PIECES_AT.items():
        fr = []
        for a in big:
            piece = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            piece.alpha_composite(Image.fromarray(a).crop(box), (box[0] - tx * 32, box[1] - ty * 32))
            fr.append(np.array(piece))
        save(f"{name}_{k}", fr, 100, f"piece {k}: on the tile {tx} east and {ty} south of the dying monster's; the blow lands {land} ms in")
    for i, a in enumerate(big):                                    # proof: the four laid back give the picture again
        whole = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        for k, ((tx, ty), _) in PIECES_AT.items():
            whole.alpha_composite(Image.open(STAGE / f"{name}_{k}" / f"frame_{i:02d}.png"), (tx * 32, ty * 32))
        assert (np.array(whole) == a).all(), f"{name}: the four pieces do not give frame {i} back"


def crystals():
    fr = []
    for f in sorted((OUT / "sh4_aura_crystals").glob("f_*.png")):
        im = Image.open(f).convert("RGBA")                         # the wearer's 64 x 64 frame sits at (16, 16) of 96 x 96
        bb = im.getbbox()
        assert bb[0] >= 24 and bb[1] >= 24 and bb[2] <= 88 and bb[3] <= 88, "crystals outside the wearer's cell"
        fr.append(np.array(im.crop((24, 24, 88, 88))))
    save("aura_crystals", fr, 110, "worn: one effect on the wearer's own tile, played again as it ends (24 frames, a closed loop)")


def by_tile(name, src, ox, oy, ms, what):
    """A picture larger than three tiles (a level-up effect round the player), cut tile by tile: each piece holds only
    its own tile's 32 x 32 (the bottom-right quarter of its 64 x 64), so the game draws what stands north or west of
    the player behind him and what stands south or east in front, as it does with real things. The player's 64 x 64
    frame sits at (ox, oy) of the picture, so his own tile is at (ox + 40, oy + 40)."""
    big = [np.array(Image.open(f).convert("RGBA")) for f in sorted((OUT / src).glob("f_*.png"))]
    H, W = big[0].shape[:2]
    tx0, ty0 = ox + 40, oy + 40
    pieces = []
    for dy in range(-((ty0 + 31) // 32), (H - ty0 + 31) // 32):
        for dx in range(-((tx0 + 31) // 32), (W - tx0 + 31) // 32):
            x0, y0 = tx0 + dx * 32, ty0 + dy * 32
            fr = []
            for a in big:
                cell = np.zeros((64, 64, 4), np.uint8)
                xa, xb, ya, yb = max(0, x0), min(W, x0 + 32), max(0, y0), min(H, y0 + 32)
                if xa < xb and ya < yb:
                    cell[32 + ya - y0:32 + yb - y0, 32 + xa - x0:32 + xb - x0] = a[ya:yb, xa:xb]
                fr.append(cell)
            if not any(c[..., 3].any() for c in fr):
                continue
            nm = f"{name}_{len(pieces):02d}"
            save(nm, fr, ms, f"{what}: the tile {dx} east and {dy} south of the player's (minus is west, north); all pieces start together")
            MAN[-1]["tile"] = [dx, dy]
            pieces.append((nm, dx, dy))
    for i, a in enumerate(big):                                    # proof: the pieces laid back on their tiles give the picture again
        whole = np.zeros_like(a)
        for nm, dx, dy in pieces:
            c = np.array(Image.open(STAGE / nm / f"frame_{i:02d}.png"))[32:, 32:]
            x0, y0 = tx0 + dx * 32, ty0 + dy * 32
            xa, xb, ya, yb = max(0, x0), min(W, x0 + 32), max(0, y0), min(H, y0 + 32)
            whole[ya:yb, xa:xb] = c[ya - y0:yb - y0, xa - x0:xb - x0]
        assert (whole == a).all(), f"{name}: the pieces do not give frame {i} back"
    return pieces


# ------------------------------------------------------------------------------------------------- footprints
WAYS = ("e", "w", "s", "n")


def place(way, along, side):
    """A point of the tile he has just left, in the effect's picture: `along` 0..31 from the edge he came in by to the
    edge he left by, `side` in pixels to his right-hand... to the south (walking east or west) or east (north or south)."""
    if way == "e":
        return 32 + along, 50 + side
    if way == "w":
        return 63 - along, 50 + side
    if way == "s":
        return 48 + side, 32 + along
    return 48 + side, 63 - along


def turn(a, way):
    """A print drawn walking east, turned to the way he walks (the ground is seen from straight above)."""
    return {"e": a, "w": a[:, ::-1], "s": np.rot90(a, -1), "n": np.rot90(a, 1)}[way]


def prints(kind, way):
    """The two footfalls of one tile. The first came down half a step (four frames) before the second; the effect
    starts as he leaves the tile, so the first is already four frames old."""
    frames = []
    for t in range(23):
        lay = np.zeros((64, 64, 4), np.uint8)
        for (along, side, foot, age) in ((8, 4, 0, t + 4), (24, -2, 1, t)):
            if age > 22:
                continue
            one = F.Layer(32, 32)
            if kind == "flowers":
                op = 0 if age < 2 else 1 if age < 4 else 2 if age < 6 else 3 if age < 16 else 2 if age < 19 else 1 if age < 21 else 0
                trails.flower(one, 16, 15, op, trails.PETALS[(foot + WAYS.index(way)) % 3])
                if 6 <= age < 16 and (age + foot * 2) % 5 == 0:
                    one.px(20, 11, (255, 255, 255, 255))
                a = one.rim(trails.LEAF[0]).a                      # a flower stands the same whichever way he walks
            else:
                trails.molten_print(one, 16, 16, age, foot, sparks=False)
                a = turn(one.a, way)
            x, y = place(way, along, side)
            big = np.zeros((64, 64, 4), np.uint8)
            big[y - 16:y + 16, x - 16:x + 16] = a[max(0, 16 - y):, max(0, 16 - x):][:min(32, 64 - (y - 16)), :min(32, 64 - (x - 16))]
            lay = over(lay, big)
            if kind == "molten" and age < 2:                       # sparks always fly up the screen
                for k in range(3):
                    lay[y - 4 - age * 2 - (k % 2), x - 4 + k * 4] = trails.LAVA[5]
        frames.append(lay)
    return frames


def comet(way):
    """The tile's own 32 px of the comet's tail (the approved drawing's own numbers). He walks 4 px a frame; the tail
    leaves his shoulders 5 px behind the tile's leading edge and reaches 60 px back."""
    SKY, LEN = trails.SKY, 60
    frames = []
    for t in range(2, 18):
        lay = F.Layer(64, 64)
        sx, sy = 27 + 4 * t, 32                                    # his shoulders, in the picture as if he walks east
        f = t % 8
        for x in range(32, 64):
            d = sx - x
            if 0 <= d < 34:
                u = d / 34.0
                half = 5.0 * (1 - u) ** 1.6
                y = sy + math.sin((d + f * 4) * 2 * math.pi / 32) * 0.8 * u
                for w in range(-int(half + 0.5), int(half + 0.5) + 1):
                    tt = abs(w) / (half + 0.3)
                    if u > 0.4 and hsh(d + f * 4, w, 2) < (u - 0.4) * 1.7:
                        continue
                    lay.px(x, y + w, SKY[4] if tt < 0.45 and u < 0.5 else SKY[3] if tt < 0.8 and u < 0.75 else SKY[2])
        for i in range(36):                                        # the stars and dust: fixed in the air, the same in every tile
            x = 32 + i * 37 % 32
            d = sx - x
            if d < 6 or d > LEN:
                continue
            u = d / LEN
            y = sy + (hsh(i, 9) - 0.5) * 2 * (2 + 9 * u) + (5 * u * u if way in "ew" else 0)
            big = hsh(i, 4)
            if u > 0.8 and hsh(i, d, 6) < (u - 0.8) * 4:
                continue
            if big > 0.62 and u < 0.85:
                if 34 <= x <= 61:
                    X.star(lay, x, y, 3 if u < 0.5 else 2, SKY)
                else:
                    lay.px(x, y, SKY[4])                           # a star on the join is a point, so nothing is cut at a tile's edge
            elif big > 0.4:
                lay.px(x, y, SKY[4] if u < 0.5 else SKY[3])
                if x > 32:
                    lay.px(x - 1, y, SKY[3] if u < 0.5 else SKY[2])
            else:
                lay.px(x, y, SKY[3] if u < 0.6 else SKY[2] if u < 0.85 else SKY[1])
        a = lay.a
        if way == "w":
            out = np.zeros_like(a); out[:, 32:] = a[:, 32:][:, ::-1]
        elif way in "sn":                                          # the tail runs up or down the screen, over the middle of the tile, at shoulder height
            out = np.zeros_like(a)
            tile = a[16:48, 32:64]                                 # along x 32..63, across y 16..47 (the shoulders' line in its middle)
            col = np.transpose(tile, (1, 0, 2))
            if way == "n":
                col = col[::-1]
            out[22:54, 24:56] = col
        else:
            out = a
        frames.append(out)
    return frames


# -------------------------------------------------------------------------------------------------- ducklings
DUCK, BILL = trails.DUCK, trails.BILL


def duck_side(lay, x, y, step, s):
    """The approved duckling (s = 1, walking east) and the same bird walking west (s = -1): the shape is turned round,
    the light still falls from the upper left."""
    rock = (0, 1, 0, -1)[step]
    bob = (0, -1, 0, -1)[step]
    for dy in range(-3, 3):
        for dx in range(-4, 4):
            if (dx / 3.9) ** 2 + ((dy + 0.5) / 2.9) ** 2 <= 1:
                lx = dx if s > 0 else -dx - 1
                t = lx * 0.3 + dy
                lay.px(x + s * dx, y + dy + bob, DUCK[3] if t < -1.2 else DUCK[2] if t < 1.0 else DUCK[1])
    lay.px(x - s * 4, y - 2 + bob, DUCK[2]); lay.px(x - s * 5, y - 3 + bob + (1 if step % 2 else 0), DUCK[3])
    for d in ((-2, -1), (-1, 0), (0, 0), (-1, -1)):
        lay.px(x + s * d[0], y + d[1] + bob, DUCK[1])
    hx, hy = x + s * (3 + rock), y - 5 + bob
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                lay.px(hx + dx, hy + dy, DUCK[4] if dx + dy < -2 else DUCK[3] if dx + dy < 1 else DUCK[2])
    lay.px(hx + s, hy - 1, (20, 16, 12, 255))
    lay.px(hx + s * 3, hy, BILL[2]); lay.px(hx + s * 4, hy, BILL[1]); lay.px(hx + s * 3, hy + 1, BILL[1])
    for foot, (fx_, lift) in enumerate((((-1, 0, -1, -2)[step], step == 1), ((1, 2, 1, 0)[step], step == 3))):
        xa, xb = x + s * fx_, x + s * (fx_ + 1)
        lay.px(xa, y + 3 - (1 if lift else 0), BILL[1]); lay.px(xb, y + 3 - (1 if lift else 0), BILL[2])


def duck_front(lay, x, y, step, back):
    """The duckling walking south (seen from in front: two eyes, the bill below them) or north (from behind: no face,
    the tail's tip below). It rocks from foot to foot."""
    rock = (0, 1, 0, -1)[step]
    bob = (0, -1, 0, -1)[step]
    for dy in range(-3, 3):                                        # the body: round, seven wide
        for dx in range(-3, 4):
            if (dx / 3.4) ** 2 + ((dy + 0.5) / 2.9) ** 2 <= 1:
                t = dx * 0.6 + dy
                lay.px(x + dx + rock, y + dy + bob, DUCK[3] if t < -1.6 else DUCK[2] if t < 1.2 else DUCK[1])
    hx, hy = x + rock, y - (5 if back else 4) + bob
    if back:
        lay.px(x + rock, y + 2 + bob, DUCK[3]); lay.px(x + rock, y + 3 + bob, DUCK[2])        # the tail
        for d in (-2, 2):
            lay.px(x + d + rock, y + bob, DUCK[1]); lay.px(x + d + rock, y - 1 + bob, DUCK[1])   # the wings' edges
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                lay.px(hx + dx, hy + dy, DUCK[4] if dx + dy < -2 else DUCK[3] if dx + dy < 1 else DUCK[2])
    if not back:
        lay.px(hx - 1, hy - 1, (20, 16, 12, 255)); lay.px(hx + 1, hy - 1, (20, 16, 12, 255))
        lay.px(hx - 1, hy + 1, BILL[2]); lay.px(hx, hy + 1, BILL[2]); lay.px(hx + 1, hy + 1, BILL[1]); lay.px(hx, hy + 2, BILL[1])
    for foot, dx in enumerate((-2, 1)):
        lift = (step == 1 and foot == 0) or (step == 3 and foot == 1)
        if not (back and lift):
            lay.px(x + dx, y + 3 - (1 if lift else 0), BILL[1]); lay.px(x + dx + 1, y + 3 - (1 if lift else 0), BILL[2])


def ducklings():
    d = STAGE / "duckling"
    d.mkdir(parents=True)
    out = {}
    for way in WAYS:
        for step in range(4):
            lay = F.Layer(32, 32)
            if way in "ew":
                duck_side(lay, 16, 22, step, 1 if way == "e" else -1)
            else:
                duck_front(lay, 16, 22, step, way == "n")
            a = lay.rim(DUCK[0]).a
            Image.fromarray(a).save(d / f"{way}_{step}.png")
            out[(way, step)] = a
    ref = F.Layer(32, 32)                                          # proof: the east one is the approved duckling, pixel for pixel
    trails.duckling(ref, 16, 22, 2)
    assert (ref.rim(DUCK[0]).a == out[("e", 2)]).all(), "the east duckling is not the approved one"
    MAN.append({"name": "duckling", "frames": 16, "ms": 110, "where": "a follower, not an effect: a creature look of 32 x 32, four ways (e, w, s, n) by four walk frames; three of them walk in a line behind the wearer, the last a step late"})
    return out


def proof(sets, ducks):
    """What a walker leaves behind in each way he can walk: four tiles in a line, each tile's effect started 8 frames
    (one tile's walk) after the one before, seen at one moment; twice game size."""
    rows = [(k, w) for k in ("trail_flowers", "trail_molten", "trail_comet") for w in WAYS]
    Z, CW, CH = 2, 200, 200
    im = Image.new("RGBA", (40 + 4 * CW * Z // 2 * 2, 30 + 4 * (CH * Z // 2 + 24)), PANEL)
    dr = ImageDraw.Draw(im)
    dr.text((8, 6), "Game form: four tiles walked in a line, each tile's own effect, at one moment (twice game size). Rows: flowers, molten rock, comet, ducklings. Columns: east, west, south, north.", fill=(235, 235, 235, 255))
    for r, kind in enumerate(("trail_flowers", "trail_molten", "trail_comet", "duckling")):
        for c, way in enumerate(WAYS):
            cell = np.zeros((CH, CW, 4), np.uint8); cell[...] = GREY
            dx, dy = {"e": (1, 0), "w": (-1, 0), "s": (0, 1), "n": (0, -1)}[way]
            x0, y0 = 84 - dx * 48, 84 - dy * 48
            if kind == "duckling":
                for k in range(3):
                    a = ducks[(way, (k + 1) % 4)]
                    px_, py_ = 84 - dx * (k * 14 - 14), 84 - dy * (k * 14 - 14)
                    cell[py_:py_ + 32, px_:px_ + 32] = over(cell[py_:py_ + 32, px_:px_ + 32], a)
            else:
                fr = sets[f"{kind}_{way}"]
                for k in range(4):                                 # tile k was left 8 * (3 - k) frames before the newest
                    t = 2 + 8 * (3 - k)
                    if t < len(fr):
                        px_, py_ = x0 + dx * 32 * k - 32, y0 + dy * 32 * k - 32
                        cell[py_:py_ + 64, px_:px_ + 64] = over(cell[py_:py_ + 64, px_:px_ + 64], fr[t])
            im.alpha_composite(Image.fromarray(cell).resize((CW, CH), Image.NEAREST), (8 + c * (CW + 6), 28 + r * (CH + 6)))
    im = im.crop((0, 0, 8 + 4 * (CW + 6), 28 + 4 * (CH + 6)))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(STAGE / "proof.png")


def main():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir()
    finisher("fin_scythe", "sh4_fin_scythe", 400)
    finisher("fin_anvil", "sh4_fin_anvil", 300)
    crystals()
    sets = {}
    for kind, fn, note in (("trail_flowers", lambda w: prints("flowers", w), "footprints"), ("trail_molten", lambda w: prints("molten", w), "footprints"),
                           ("trail_comet", comet, "a trail in the air")):
        for way in WAYS:
            sets[f"{kind}_{way}"] = fn(way)
            save(f"{kind}_{way}", sets[f"{kind}_{way}"], 110, f"{note}: once, on the tile the wearer has just left, when he steps {dict(e='east', w='west', s='south', n='north')[way]}")
    pcs = by_tile("lvl_banners", "sh4_lvl_banners2", 46, 70, 90, "the level-up ring of banners (Jay, 2026-12-28: approve)")
    own = [n for n, dx, dy in pcs if (dx, dy) == (0, 0)]
    print("lvl_banners:", len(pcs), "tile pieces; on the player's own tile:", own)
    ducks = ducklings()
    proof(sets, ducks)
    (STAGE / "manifest.json").write_text(json.dumps({"about": "Approved shop pieces in the game's form (Jay, 2026-12-28); nothing here is installed and the shop is off", "pieces": MAN}, indent=1), encoding="utf8")
    for m in MAN:
        print(m["name"], m.get("staging_id", "-"), m["frames"], "frames")


if __name__ == "__main__":
    main()
