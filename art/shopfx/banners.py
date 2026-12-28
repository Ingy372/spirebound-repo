"""Banners to Tibia's quality (Jay, 2026-12-28: "find banners in tibia and make our banners look of similar quality").
What Tibia's own banners have, studied side by side on this PC (art/shopfx/study.py, nothing taken): a thin near-black
outline; cloth in five or six tones that run in soft folds, darker toward the foot and the far edge; a gold border with
its own light and dark; a bold emblem; a pole with a lit side, a shaded side and metal at its head; tails or fringe.
  python art/shopfx/banners.py [lvl_banners | rally]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from kit import F, Stage, X, build_once, film, sheet, hsh, over, pal, OUT, LAST

CRIM = pal("2a060c 560a14 86121e b21c26 d83632 f26452")
GOLDS = pal("3e2804 7c5210 b8841e e8b83a ffe27e ffffff")
WOODS = pal("241406 4e3010 7c5220 aa7a38 d0a460")
STEELS = pal("222838 5a6680 98a6c0 d8e2f2 ffffff")
OUTL = (24, 10, 12, 255)
SPIRE_EMB = ["...#...", "...#...", "..###..", "..#o#..", "..###..", ".#####.", ".##o##.", ".#####.", "#######", "#######"]


def gonfalon(lay, gx, gy, side, drop=0, cloth=22, wave=0.0, fade=0.0):
    """A war banner planted at (gx, gy), upright: a pole thirty-six tall, three wide, lit on its left and banded with
    gold, a steel spearhead on a gold collar; a gold crossbar with a knob and a cord to the pole; and hanging from the
    bar on `side` a crimson cloth thirteen wide in soft folds, gold-bordered, our spire in gold on it, ending in two
    tails with gold fringe."""
    gy -= drop
    H = 36

    def put(x, y, c):
        if fade:
            up = (gy - y) / (H + 8)
            if up < fade * 1.3 - 0.15 or hsh(x, y, 7) < fade * 0.8:
                return
        lay.px(x, y, c)

    for k in range(H):                                             # the pole
        band = k % 10 == 7 and k < H - 3
        put(gx - 1, gy - k, GOLDS[4] if band else WOODS[4] if k % 5 == 0 else WOODS[3])
        put(gx, gy - k, GOLDS[3] if band else WOODS[2])
        put(gx + 1, gy - k, GOLDS[1] if band else WOODS[1])
    for dx in (-2, -1, 0, 1, 2):                                   # the collar
        put(gx + dx, gy - H, GOLDS[4] if dx < 0 else GOLDS[3] if dx < 2 else GOLDS[1])
    for k, hw in enumerate((2, 2, 1, 1, 1, 0, 0)):                 # the spearhead
        for dx in range(-hw, hw + 1):
            put(gx + dx, gy - H - 1 - k, STEELS[4] if dx < 0 and k > 1 else STEELS[3] if dx <= 0 else STEELS[1])
    by = gy - H + 5
    W = 13
    for dx in range(1, W + 4):                                     # the crossbar and its knob
        x = gx + side * dx
        put(x, by, GOLDS[2]); put(x, by - 1, GOLDS[4] if dx % 4 else GOLDS[5])
    kx = gx + side * (W + 4)
    for dy in (-2, -1, 0, 1):
        for dx in (0, 1):
            put(kx + side * dx, by + dy, GOLDS[4] if dy < 0 else GOLDS[2])
    for q in range(1, 5):                                          # the cord
        put(gx + side * (q * 3 + 1), by - 5 + q, WOODS[3])
    tails = 5
    for row in range(int(cloth)):
        u = row / 22.0
        sway = int(round(math.sin(row / 4.0 + wave) * u * 1.6))
        for col in range(W):
            if row >= 22 - tails and abs(col - 6) <= (row - (22 - tails)):
                continue                                           # the cut between the two tails
            x = gx + side * (3 + col) + sway
            y = by + 1 + row
            lit_col = col if side > 0 else W - 1 - col             # the light comes from the left whichever way it hangs
            fold = math.sin(col * 0.95 + wave * 0.8 + row * 0.18)
            t = 3 + (1 if fold > 0.55 else 0) + (1 if fold > 0.9 else 0) - (1 if fold < -0.35 else 0) - (1 if fold < -0.8 else 0)
            t += (1 if lit_col < 2 else 0) - (1 if lit_col > W - 4 else 0) - (1 if u > 0.75 else 0)
            if row == 0:
                t -= 1                                             # the bar's shadow
            t = max(0, min(5, t))
            c = CRIM[t]
            edge = col in (0, W - 1) or row == 0 or (row >= 22 - tails and abs(col - 6) == (row - (22 - tails)) + 1) or row == 21
            if edge:
                c = GOLDS[4] if fold > 0.2 and lit_col < W - 3 else GOLDS[3] if fold > -0.5 else GOLDS[2]
            elif col in (1, W - 2) or row == 1:
                c = CRIM[max(0, t - 2)]                            # a dark line inside the border
            er, ec = row - 5, col - 3
            if 0 <= er < len(SPIRE_EMB) and 0 <= ec < 7 and row < cloth - 1:
                ch = SPIRE_EMB[er][ec]
                if ch == "#":
                    c = GOLDS[5] if ec < 3 and er < 3 else GOLDS[4] if ec < 4 else GOLDS[3] if ec < 6 else GOLDS[2]
                elif ch == "o":
                    c = CRIM[0]
            put(x, y, c)
    if cloth >= 22:                                                # fringe under the tails
        sway = int(round(math.sin(22 / 4.0 + wave) * 1.6))
        for col in (0, 1, 2, 3, 9, 10, 11, 12):
            x = gx + side * (3 + col) + sway
            put(x, by + 23, GOLDS[3] if col % 2 == 0 else GOLDS[2])
            if col % 2 == 0:
                put(x, by + 24, GOLDS[2])


def lvl_banners(n=26):
    """Level-up: a ring of banners, redrawn to Tibia's quality and centred on the player himself (Jay, 2026-12-28:
    "everything needs to be centered around the player"). Five banners fall out of the air one after another and plant
    themselves in a ring whose middle is the middle of his body: three behind him, one out at each side, none in front.
    Each kicks up dust and unrolls; a round gold ring flashes on the ground through them and the spearheads flare; they
    fly a moment and dissolve from the ground upward."""
    st = Stage(144, 160, 46, 70)
    man = st.man()
    ys, xs = np.nonzero(man[..., 3])
    tx, ty = int(round((xs.min() + xs.max()) / 2)), int(ys.max()) - 5          # the middle of him, at the ground
    R = 25.0
    spots = [(-90, 1), (-35, 1), (-145, -1), (8, 1), (172, -1)]
    land = [1, 3, 5, 7, 9]
    frames, alone = [], []
    for f in range(n):
        ground, back, front = st.layer(), st.layer(), st.layer()
        flash = f - 11
        if 0 <= flash < 9:
            r = R + (0, 0, 0, 1, 1, 2, 2, 3, 3)[flash]
            for k in range(200):
                a = k * math.pi / 100
                if flash > 4 and (k + f) % 3 == 0:
                    continue
                ground.px(tx + r * math.cos(a), ty + r * math.sin(a), GOLDS[5] if flash < 2 else GOLDS[4] if flash < 5 else GOLDS[3])
                if flash < 4:
                    ground.px(tx + (r - 1) * math.cos(a), ty + (r - 1) * math.sin(a), GOLDS[4] if flash < 2 else GOLDS[2])
        fade = max(0.0, (f - 19) / 6.0)
        order = sorted(range(5), key=lambda i: math.sin(math.radians(spots[i][0])))
        for i in order:
            deg, side = spots[i]
            t = f - land[i]
            if t < -2 or fade >= 1:
                continue
            a = math.radians(deg)
            rr = R + (6 if i >= 3 else 0)                          # the two at his sides stand a little further out, clear of him
            gx, gy = int(round(tx + rr * math.cos(a))), int(round(ty + rr * math.sin(a)))
            drop = 50 if t == -2 else 20 if t == -1 else -1 if t == 0 else 0
            cloth = 0 if t < 0 else min(22, 4 + t * 5)
            lay = back if math.sin(a) < 0.05 else front
            gonfalon(lay, gx, gy, side, drop, cloth, f * 0.8 + i * 1.7, fade)
            if 0 <= t <= 2:
                for s in (-1, 1):
                    for q in range(3):
                        lay.px(gx + s * (3 + t * 2 + q), gy - q * (t + 1) // 2, (206, 190, 160, 255) if q < 2 else (156, 142, 118, 255))
            if 11 <= f < 15:
                X.star(lay, gx, gy - 46, 3 if f < 13 else 2, pal("3e2804 b8841e e8b83a ffe27e ffffff"))
        frames.append(over(ground.rim(GOLDS[0]).a, back.rim(OUTL).a, man, front.rim(OUTL).a))
        alone.append(over(ground.a, back.a, front.a))
    lvl_banners.centre = (tx, ty, int(xs.min()), int(xs.max()))
    return frames, alone, [90] * (n - 1) + [700]


# ------------------------------------------------------------------------------------------- Rally Cry's flag
def rally_new():
    """Rally Cry's flag, cloth and pole redrawn to Tibia's quality; its size, place and timing are the approved ones
    (art/effects/hand/rally_pennant.txt: the pole's foot at 55, 56 in the 64 x 64 picture, 24 tall at full height; a
    pennant about 10 long and 10 deep; twenty frames, rising in two, flying, gone in sparks on the last)."""
    up_ = [.4, .8, 1, 1, 1, 1, .8, .4]
    waves = [0, 2.5, -2, 2.5, -2, 1.5, 0, 0]
    lens = [0, 7.5, 10, 10.5, 10.5, 10, 7.5, 0]
    order = list(range(6)) + [2, 3, 4, 5] * 3 + [6, 7]
    px, py = 55, 56
    out = []
    for i in order:
        lay = F.Layer(64, 64)
        if i == 7:                                                 # the approved ending: five sparks where it flew
            for q in range(5):
                x, y = px - 4 + q * 3, py - 20 + (q % 2) * 5
                c = GOLDS[4] if q % 2 else CRIM[4]
                lay.px(x, y, c)
                if q % 2:
                    lay.px(x + 1, y, GOLDS[3]); lay.px(x, y + 1, GOLDS[3])
            out.append(lay.a)
            continue
        top = int(round(py - 24 * up_[i]))
        for y in range(top, py + 1):                               # the pole: two wide, a lit side and a shaded side, a band of gold
            band = (py - y) in (6, 7)
            lay.px(px, y, GOLDS[4] if band else WOODS[4] if (py - y) % 6 == 0 else WOODS[3]); lay.px(px + 1, y, GOLDS[2] if band else WOODS[1])
        for dy, hw in ((-1, 1), (-2, 1), (-3, 0), (-4, 0)):        # a small steel point on a gold collar
            for dx in range(-hw, hw + 2):
                lay.px(px + dx, top + dy, STEELS[4] if dx <= 0 and dy < -1 else STEELS[3] if dx <= 0 else STEELS[1])
        lay.px(px - 1, top, GOLDS[4]); lay.px(px, top, GOLDS[4]); lay.px(px + 1, top, GOLDS[3]); lay.px(px + 2, top, GOLDS[1])
        L, wv = lens[i] * 0.62, waves[i]                             # the approved pennant is cut by the picture's edge at 63; ours ends inside it
        if L:
            H = 10
            for col in range(int(round(L)) + 1):                   # the pennant: a long triangle from the pole, flying east
                u = col / max(1.0, L)
                half = (H / 2.0) * (1 - u) + 0.6
                mid = top + 1 + H / 2.0 + math.sin(u * math.pi * 1.2) * wv * 0.5 - wv * 0.15
                for r in range(int(math.floor(mid - half)), int(math.ceil(mid + half))):
                    v = (r - (mid - half)) / max(0.1, 2 * half)    # 0 at its upper edge, 1 at the lower
                    fold = math.sin(u * 5.5 + wv * 0.9 + v * 1.5)
                    t = 3 + (1 if fold > 0.5 else 0) - (1 if fold < -0.3 else 0) - (1 if fold < -0.8 else 0) + (1 if v < 0.25 else 0) - (1 if v > 0.7 else 0)
                    c = CRIM[max(0, min(5, t))]
                    if v > 0.82 or u > 0.92:
                        c = GOLDS[4] if fold > 0 else GOLDS[3]     # the gold edge along its foot and at its point
                    elif v < 0.1:
                        c = CRIM[5] if fold > 0 else CRIM[4]
                    lay.px(px + 2 + col, r, c)
            ex, ey = px + 2 + int(L * 0.3), int(round(top + 1 + H / 2.0 + math.sin(0.3 * math.pi * 1.2) * wv * 0.5 - wv * 0.15)) - 1
            if L > 6:                                              # the emblem: a small gold lozenge
                for (dx, dy, c) in ((0, -1, 5), (-1, 0, 4), (0, 0, 4), (1, 0, 3), (0, 1, 2)):
                    lay.px(ex + dx, ey + dy, GOLDS[c])
        lay.rim(OUTL)
        out.append(lay.a)
    return out


def rally():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "effects" / "hand"))
    import handfx
    _, old = handfx.load("rally_pennant")
    new = rally_new()
    st = X.Stage(64, 64, 0, 0)
    man = st.man()
    d = OUT / "sh4_rally_flag"
    d.mkdir(parents=True, exist_ok=True)
    for o in d.glob("*.png"):
        o.unlink()
    for i, a in enumerate(new):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    both = []
    for o, nw in zip(old, new):                                    # the approved flag on the left, the redraw on the right
        fr = np.zeros((64, 140, 4), np.uint8)
        fr[:, :64] = over(man, o)
        fr[:, 76:] = over(man, nw)
        both.append(fr)
    film(both, d / "film.png", 90, "Rally Cry's flag: approved (left), redrawn (right)")
    sheet(both, d / "sheet.png", "Rally Cry's flag: approved (left), redrawn (right)", z=3, pick=[0, 1, 2, 3, 4, 5, 18, 19])
    lines = [f"frames: approved {len(old)}, redrawn {len(new)}"]
    for i in (2, 3, 4):
        bo = np.nonzero(old[i][..., 3]); bn = np.nonzero(new[i][..., 3])
        lines.append(f"frame {i}: approved reaches x {bo[1].min()} to {bo[1].max()}, y {bo[0].min()} to {bo[0].max()}; redrawn x {bn[1].min()} to {bn[1].max()}, y {bn[0].min()} to {bn[0].max()}")
    cols = lambda fr: len({tuple(c) for c in fr[fr[..., 3] > 0][:, :3]})
    lines.append(f"colours in a flying frame: approved {cols(old[3])}, redrawn {cols(new[3])}")
    (d / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines))


SMALL_EMB = ["..#..", "..#..", ".###.", ".#o#.", "#####", "#####"]


def standard(lay, gx, gy, up=1.0, cloth=16, wave=0.0):
    """Rally Cry's banner (Jay, 2026-12-28: "use a banner instead of a flag like from the level up"): the level-up
    banner's own make at the size a buff may have. A pole 30 tall, two wide, lit on its left, a gold band, a steel
    point on a gold collar; a gold crossbar with a knob at each end; the crimson cloth hangs from the bar across the
    pole, eleven wide, in folds, gold-bordered, a small gold spire on it, two tails with gold fringe."""
    H = int(round(30 * up))
    top = gy - H
    for y in range(top, gy + 1):
        band = (gy - y) in (4, 5)
        lay.px(gx, y, GOLDS[4] if band else WOODS[4] if (gy - y) % 6 == 0 else WOODS[3]); lay.px(gx + 1, y, GOLDS[2] if band else WOODS[1])
    for dx in (-1, 0, 1, 2):
        lay.px(gx + dx, top, GOLDS[4] if dx < 1 else GOLDS[2])
    for k, hw in enumerate((1, 1, 0, 0)):
        for dx in range(-hw, hw + 2):
            lay.px(gx + dx, top - 1 - k, STEELS[4] if dx <= 0 and k else STEELS[3] if dx <= 0 else STEELS[1])
    if cloth <= 0:
        return
    by = top + 3
    W = 11
    x0 = gx - 5
    for x in range(x0 - 1, x0 + W + 1):                            # the crossbar and its knobs
        lay.px(x, by, GOLDS[2]); lay.px(x, by - 1, GOLDS[5] if x == x0 + 2 else GOLDS[4])
    for x in (x0 - 2, x0 + W + 1):
        lay.px(x, by - 1, GOLDS[3]); lay.px(x, by, GOLDS[2]); lay.px(x, by - 2, GOLDS[4]); lay.px(x, by + 1, GOLDS[1])
    L = 16
    for row in range(int(cloth)):
        u = row / float(L)
        sway = int(round(math.sin(row / 3.5 + wave) * u * 1.4))
        for col in range(W):
            notch = row - (L - 4)
            if notch >= 0 and abs(col - 5) <= notch:
                continue
            fold = math.sin(col * 1.05 + wave * 0.8 + row * 0.2)
            t = 3 + (1 if fold > 0.55 else 0) + (1 if fold > 0.9 else 0) - (1 if fold < -0.35 else 0) - (1 if fold < -0.8 else 0)
            t += (1 if col < 2 else 0) - (1 if col > W - 3 else 0) - (1 if u > 0.75 else 0) - (1 if row == 0 else 0)
            c = CRIM[max(0, min(5, t))]
            edge = col in (0, W - 1) or row == L - 1 or (notch >= 0 and abs(col - 5) == notch + 1)
            if edge:
                c = GOLDS[4] if fold > 0.2 and col < W - 2 else GOLDS[3] if fold > -0.5 else GOLDS[2]
            er, ec = row - 3, col - 3
            if 0 <= er < len(SMALL_EMB) and 0 <= ec < 5 and row < cloth - 1:
                ch = SMALL_EMB[er][ec]
                if ch == "#":
                    c = GOLDS[5] if ec < 2 and er < 3 else GOLDS[4] if ec < 3 else GOLDS[3]
                elif ch == "o":
                    c = CRIM[0]
            lay.px(x0 + col + sway, by + 1 + row, c)
    if cloth >= L:
        sway = int(round(math.sin(L / 3.5 + wave) * 1.4))
        for col in (0, 2, 8, 10):
            lay.px(x0 + col + sway, by + 1 + L, GOLDS[3])


def rally_banner_frames():
    """Twenty frames on the approved flag's own beat: the pole rises in two, the cloth unrolls, it flies, it sinks and
    is gone in sparks on the last. Its foot stands where the flag's stood (55, 56)."""
    out = []
    for i in range(20):
        lay = F.Layer(64, 64)
        if i == 19:
            for q in range(6):
                x, y = 50 + q * 2, 34 + (q % 3) * 6
                lay.px(x, y, GOLDS[4] if q % 2 else CRIM[4])
                if q % 2:
                    lay.px(x + 1, y, GOLDS[3]); lay.px(x, y + 1, GOLDS[3])
            out.append(lay.a)
            continue
        up = (0.4, 0.8)[i] if i < 2 else 0.8 if i == 18 else 1.0
        cloth = 0 if i == 0 else 5 if i == 1 else 11 if i == 2 else 16 if i < 18 else 9
        standard(lay, 55, 56, up, cloth, i * 0.8)
        lay.rim(OUTL)
        out.append(lay.a)
    return out


def rally_banner():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "effects" / "hand"))
    import handfx
    _, old = handfx.load("rally_pennant")
    new = rally_banner_frames()
    man = X.Stage(64, 64, 0, 0).man()
    d = OUT / "sh4_rally_banner"
    d.mkdir(parents=True, exist_ok=True)
    for o in d.glob("*.png"):
        o.unlink()
    for i, a in enumerate(new):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    both = []
    for o, nw in zip(old, new):                                    # the flag in the game today on the left, the banner on the right
        fr = np.zeros((64, 140, 4), np.uint8)
        fr[:, :64] = over(man, o)
        fr[:, 76:] = over(man, nw)
        both.append(fr)
    title = "Rally Cry: the flag in the game today (left), the banner (right)"
    film(both, d / "film.png", 90, title)
    sheet(both, d / "sheet.png", title, z=3, pick=[0, 1, 2, 3, 6, 10, 18, 19])
    mp = man[..., 3] > 0
    cov = max(int(((a[..., 3] > 0) & mp).sum()) for a in new) * 100 // int(mp.sum())
    bo = np.nonzero(old[3][..., 3]); bn = np.nonzero(new[3][..., 3])
    lines = [f"frames: the flag {len(old)}, the banner {len(new)}, 90 ms each",
             f"flying: the flag reaches x {bo[1].min()} to {bo[1].max()}, y {bo[0].min()} to {bo[0].max()}; the banner x {bn[1].min()} to {bn[1].max()}, y {bn[0].min()} to {bn[0].max()}",
             f"cover: at most {cov}% of the Vanguard's own pixels are drawn over",
             f"pixels still drawn after the last frame's sparks: {int((new[-1][..., 3] > 0).sum())} (the sparks themselves)"]
    (d / "checks.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1:] == ["rally_banner"]:
        rally_banner()
        sys.exit(0)
    for key in (sys.argv[1:] or ["lvl_banners", "rally"]):
        if key == "rally":
            rally()
        else:
            build_once("sh4_lvl_banners2", "Level-up: a ring of banners (redrawn)", lvl_banners, None)
            tx, ty, x0, x1 = lvl_banners.centre
            print(f"ring centre x {tx}; the figure spans x {x0} to {x1} (its middle {(x0 + x1) / 2:.1f})")
