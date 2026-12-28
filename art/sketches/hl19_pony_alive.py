#!/usr/bin/env python3
"""HL19: the Fell Pony's EAST walk given life (Jay, 2026-12-27, fifth set: "tibias horses mane, tail, reigns, and head
are all alive looking and moving. ours is still. the crowned calf looks good on its walk and motion. approved on it").

Measured first, frame by frame (python art/sketches/hl19_pony_alive.py measure):
  * Tibia's horse (look 392): the top of its head goes 13 15 17 16 16 16 17 15 over the eight steps (4 px, twice a
    stride), its nose reaches 2 px forward and back, the tip of its tail travels 6 px, and its mane is a different
    shape in every step. From step to step about 300 pixels change above the legs.
  * Our pony: above the legs every step was the one standing picture, moved down 0, 1 or 2 px as a block. Nothing
    moved against the body: that is the stillness he sees.
  * The Crowned Calf, which he approved: its walk frames are the Aurochs' own drawn walk, so its back rises and its
    head nods on its own (1 px each, out of step with each other). Small, but nothing is rigid.

What this does, to the east walk only (the standing picture and the legs are taken as they are, from
hl10_pony_walk_east.py):
  * head: it nods 1 px further than the body in steps 3, 4, 7 and 8 and reaches 1 px forward with it, so the head
    travels 0 1 3 2 0 1 3 2 (the body 0 1 2 1 0 1 2 1). Moved in whole pixels: nothing is turned or resampled.
  * mane: five locks down the crest; each lifts 1 px off the neck and falls again, one after the other from the
    poll down, starting a beat behind the head.
  * tail: swings out from the rump and back once a stride, its tip up to 3 px, the root held.
  * reins (with a rider): tight when the head is down and forward, hanging 1 to 2 px slack when it comes back up.
The pony's frames are drawn on its own art; the film lays Tibia's horse beside it and stays under .local/.

  python art/sketches/hl19_pony_alive.py            # -> .local/review/hl19/{frames/E_k.png, alive.gif, strip.png}
  python art/sketches/hl19_pony_alive.py measure    # the numbers above
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import hl10_pony_walk_east as W  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl19"
GREY = (128, 128, 128, 255)
INK = W.INK
NOD = (0, 0, 1, 1, 0, 0, 1, 1)            # the head's own drop, on top of the body's
TAIL = (0, 1, 2, 3, 3, 2, 1, 0)           # how far the tail's tip stands out from the rump
SLACK = (1, 2, 0, 0, 1, 2, 0, 0)          # how far the rein hangs: tight while the head is down and forward
HEAD_X, CREST_Y, JAW_Y = 46, 24, 30       # the head is right of this column; the reach moves the rows above CREST_Y
TAIL_ROOT, TAIL_TIP = 36, 47


def is_mane(px):
    return px[3] and int(px[2]) > int(px[0]) + 6


def dark(px):
    return px[3] and int(px[0]) + int(px[1]) + int(px[2]) < 110


def mane_lift(a, i, bob):
    """locks of the mane lift 1 px off the neck, one after the other from the poll down"""
    out = a.copy()
    for y in range(17 + bob, 36 + bob):
        lock = (y - 17 - bob) // 4
        if (i - 1 - lock) % 4 >= 2:
            continue
        xs = [x for x in range(28, 48) if is_mane(a[y, x])]
        if not xs:
            continue
        x0 = min(xs)                                              # the lock's outer edge; its outline is at x0 - 1
        if x0 < 2 or a[y, x0 - 2, 3]:
            continue
        out[y, x0 - 2] = a[y, x0 - 1]                             # the outline steps out
        out[y, x0 - 1] = a[y, x0]                                 # and the lock is a pixel fuller
    return out


def tail_swing(a, i, bob):
    """the tail swings out from the rump: each row below the root moves left, the tip furthest"""
    s = TAIL[i]
    if not s:
        return a
    out = a.copy()
    for y in range(TAIL_ROOT + bob, TAIL_TIP + bob + 1):
        dx = int(round(s * (y - TAIL_ROOT - bob) / (TAIL_TIP - TAIL_ROOT)))
        xs = [x for x in range(0, 9) if is_mane(a[y, x])]
        if not dx or not xs:
            continue
        x0, x1 = min(xs) - 1, max(xs)                             # with its outline on the left
        if x0 - dx < 0:
            dx = x0
        strip = a[y, x0:x1 + 1].copy()
        out[y, x0:x1 + 1] = 0
        out[y, x0 - dx:x1 + 1 - dx] = strip
        out[y, x1 + 1 - dx] = (*INK, 255)                         # the tail's own edge on the rump side
        for x in range(x1 + 2 - dx, x1 + 1):                      # the gap between tail and rump is open
            out[y, x] = 0
        if a[y, x1 + 1, 3] and dx > 1:
            out[y, x1 + 1] = (*INK, 255)                          # and the rump gets its edge back
    return out


def head_nod(a, i, bob):
    """the head reaches 1 px forward and drops 1 px further than the body, in whole pixels"""
    if not NOD[i]:
        return a
    out = a.copy()
    top = CREST_Y + bob
    out[:top, 1:] = a[:top, :-1]                                  # reach: everything above the crest line, mane and all
    out[:top, 0] = 0
    b = out.copy()
    jaw = JAW_Y + bob
    out[1:jaw + 1, HEAD_X:] = b[:jaw, HEAD_X:]                    # nod: the head's columns, down to the throat
    out[0, HEAD_X:] = 0
    for x in range(HEAD_X, 64):                                   # under the jaw the old row would show twice: keep the chest
        if b[jaw, x, 3] and b[jaw + 1, x, 3]:
            out[jaw, x] = b[jaw, x]
    return out


def alive(k, stand):
    f, _ = W.frame(k, stand)
    i = k - 1
    bob = W.BOB[i]
    f = tail_swing(f, i, bob)
    f = mane_lift(f, i, bob)
    return head_nod(f, i, bob)


def reins(hand, bridle, slack, cols):
    """two straps from the hand to the bridle; slack lets them hang in the middle"""
    a = np.zeros((64, 64, 4), np.uint8)
    n = int(max(abs(bridle[0] - hand[0]), abs(bridle[1] - hand[1])))
    for dy, col in ((0, cols[1]), (1, cols[0])):
        for t in range(n + 1):
            u = t / n
            x = hand[0] + (bridle[0] - hand[0]) * u
            y = hand[1] + (bridle[1] - hand[1]) * u + dy + slack * 4 * u * (1 - u)
            if 0 <= int(round(x)) < 64 and 0 <= int(round(y)) < 64:
                a[int(round(y)), int(round(x))] = (*col, 255)
    return a


def top_of(f, x0, x1):
    return int(np.nonzero((f[:, x0:x1, 3] > 0).any(1))[0].min())


def measure(name, frames):
    """where the head's top, the nose and the tail's tip are in each walking step, and how much changes above the legs"""
    print(name)
    op0 = frames[0][..., 3] > 0
    ys, xs = np.nonzero(op0)
    bx0, bx1, belly = xs.min(), xs.max(), ys.min() + int((ys.max() - ys.min()) * 0.62)
    for k in range(1, 9):
        f = frames[k]
        op = f[..., 3] > 0
        xs = np.nonzero(op.any(0))[0]
        head = top_of(f, xs.max() - 12, xs.max() + 1)
        tail = int(np.nonzero(op[:, xs.min():xs.min() + 8].any(1))[0].max())
        prev = frames[k - 1 if k > 1 else 8]
        ch = (f.astype(int) != prev.astype(int)).any(2)[:belly]
        third = (bx1 - bx0) // 3
        print(f"  step {k}: head top {head:2d}  nose x {xs.max():2d}  tail x {xs.min():2d} down to {tail:2d}  "
              f"changed above the legs: head and neck {ch[:, bx1 - third:].sum():3d}, back {ch[:, bx0 + third:bx1 - third].sum():3d}, rump and tail {ch[:, :bx0 + third].sum():3d}")


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        import hl18_rider_fresh as R
        import hl18_rider_upright as OLD
        import hl10_crowned_calf as CALF
        import hl18_riders_walk as FILM
        tm, tr = C.tibia_look(392), S.load_rider("tibia:131")
        grey = np.zeros_like(S.ground_tile("grass"))
        grey[...] = GREY
        tib = [S.compose(tm, tr, "E", k, grey, tm.shift) for k in range(9)]
        tbare = [np.array(C._canvas([tm.frames["E"][k]], 64)[0]) for k in range(9)]
    stand = W.png(W.SRC / "E_0.png")
    old = [stand] + [W.frame(k, stand)[0] for k in range(1, 9)]
    new = [stand] + [alive(k, stand) for k in range(1, 9)]
    if sys.argv[1:] == ["measure"]:
        measure("Tibia's horse (look 392)", tbare)
        measure("our pony before", old)
        measure("our pony now", new)
        return
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    for k, f in enumerate(new):
        Image.fromarray(f).save(OUT / "frames" / f"E_{k}.png")
    assert (new[0] == stand).all()
    below = [int((new[k][W.BELLY - 6 + W.BOB[k - 1] + 8:, 10:] != old[k][W.BELLY - 6 + W.BOB[k - 1] + 8:, 10:]).any(-1).sum()) for k in range(1, 9)]
    print("standing picture unchanged: yes; leg pixels changed in each step (right of the tail):", below)
    print("pieces per step:", [W.pieces(f) for f in new[1:]])

    van = R.rider()
    aur = [np.array(Image.open(ROOT / "art" / "output" / "crowned_aurochs" / "frames" / f"E_{k}.png").convert("RGBA")) for k in range(9)]
    a_back, a_head = FILM.back_level(aur, 22, 42), FILM.head_level(aur, (48, 30, 64, 60))
    K = CALF.K
    c_back, c_head = [int(round(v * K)) for v in a_back], [int(round(v * K)) for v in a_head]
    calf = [np.roll(CALF.calf(k, lift=-a_back[k], nod=c_head[k] - c_back[k])[0], c_back[k], axis=0) for k in range(9)]
    old_at = (CALF.tx(35) - R.SEAT[0] + 2, CALF.ty(34) - R.SEAT[1] + 3)
    calf_at = (old_at[0] - 3, old_at[1] - 2)

    def seated(mount, at, bridle, slack, ring):
        c = Image.new("RGBA", (96, 96), GREY)
        c.alpha_composite(Image.fromarray(mount), (24, 24))
        rn = reins(R.HAND, (bridle[0] - at[0], bridle[1] - at[1]), slack, OLD.REIN)
        c.alpha_composite(Image.fromarray(rn), (24 + at[0], 24 + at[1]))
        if ring:
            ImageDraw.Draw(c).rectangle([24 + bridle[0] - 1, 24 + bridle[1] - 1, 24 + bridle[0], 24 + bridle[1]], fill=(*R.GOLD[2], 255))
        c.alpha_composite(Image.fromarray(van), (24 + at[0], 24 + at[1]))
        return c.crop((16, 12, 92, 88))

    x0, y0, x1, y1 = Image.fromarray((np.array(tib[0])[..., :3] != 128).any(-1).astype(np.uint8) * 255).getbbox()
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    labels = ["Fell Pony, new walk", "Crowned Calf (approved)", "Tibia's knight and horse"]
    rows, report = [], []
    for k in range(1, 9):
        i = k - 1
        bob = W.BOB[i]
        nose = (R.PONY_NOSE[0] + NOD[i], R.PONY_NOSE[1] + bob + NOD[i])
        cells = [seated(new[k], (R.ON_PONY[0], R.ON_PONY[1] + bob), nose, SLACK[i], False),
                 seated(calf[k], (calf_at[0], calf_at[1] + c_back[k]), (CALF.CALF_BRIDLE[0], CALF.CALF_BRIDLE[1] + c_head[k]), 0, True),
                 tib[k].crop((cx - 38, cy - 38, cx + 38, cy + 38))]
        rows.append(cells)
        near = new[k].astype(int)[nose[1] - 1:nose[1] + 2, nose[0] - 1:nose[0] + 2]
        red = bool(((near[..., 0] > 100) & (near[..., 1] < 60) & (near[..., 3] > 0)).any())
        sx, sy = R.ON_PONY[0] + R.SEAT[0], R.ON_PONY[1] + bob + R.SEAT[1]
        gap = int((new[k][sy:sy + 4, sx - 2:sx + 3, 3] == 0).sum())
        report.append((k, bob, bob + NOD[i], red, gap))

    def sheet(cells, z, with_labels):
        w = 76 * z
        im = Image.new("RGBA", (3 * (w + 10) + 10, w + (18 if with_labels else 6)), GREY)
        d = ImageDraw.Draw(im)
        for n, c in enumerate(cells):
            im.alpha_composite(c.resize((w, w), Image.NEAREST), (10 + n * (w + 10), 2))
            if with_labels:
                d.text((12 + n * (w + 10), w + 4), labels[n], fill=(255, 255, 255))
        return im

    film = []
    for cells in rows:
        small, big = sheet(cells, 1, False), sheet(cells, 2, True)
        fr = Image.new("RGBA", (big.width, small.height + big.height + 22), GREY)
        ImageDraw.Draw(fr).text((10, 4), "Walking east. Game size, then twice the size.", fill=(255, 255, 255))
        fr.alpha_composite(small, (0, 18))
        fr.alpha_composite(big, (0, 22 + small.height))
        film.append(fr.convert("RGB").quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(OUT / "alive.gif", save_all=True, append_images=film[1:], duration=100, loop=0, disposal=1)
    strip = Image.new("RGBA", (8 * 228 + 20, 3 * 228 + 20), GREY)
    for n in range(3):
        for k in range(8):
            strip.alpha_composite(rows[k][n].resize((228, 228), Image.NEAREST), (10 + k * 228, 10 + n * 228))
    strip.convert("RGB").save(OUT / "strip.png")
    bare = Image.new("RGBA", (8 * 256, 2 * 256), GREY)                # the bare pony, before on top and now below
    for r, fs in enumerate((old, new)):
        for k in range(1, 9):
            bare.alpha_composite(Image.fromarray(fs[k]).resize((256, 256), Image.NEAREST), ((k - 1) * 256, r * 256))
    bare.convert("RGB").save(OUT / "bare.png")
    print("step  body down  head down  rein on the red band  empty under the seat")
    for r in report:
        print("%4d %10d %10d %21s %21d" % r)
    bad = [r[0] for r in report if not r[3] or r[4]]
    print("RESULT:", "PASS: the rider keeps his seat and the rein its noseband in every step" if not bad else f"FAIL in steps {bad}")
    print(OUT / "alive.gif")


if __name__ == "__main__":
    main()
