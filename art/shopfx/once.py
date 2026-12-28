"""Effects that play once, for the Spire Shop (Fable, night of 2026-12-27): the level-up ring of banners, and two
finishers in place of the shattering glass and the petals Jay dropped (a finisher strikes the monster dead and its body
stays).  python art/shopfx/once.py [name ...]"""
from __future__ import annotations

import math
import sys

import numpy as np

from kit import F, Stage, X, X3, build_once, disc, hsh, over, pal, seg

CLOTH = pal("3a0a14 7a1420 b8242c e4484a ff8a7a")
GOLD = pal("5a3c08 a87818 e8b83a ffe27a ffffff")
WOOD = pal("2a1a0c 5a3a1a 8a6230")


def banner(lay, gx, gy, side, drop, cloth, wave, fade=0, f=0):
    """A war banner planted at (gx, gy): a pole thirty pixels tall with a gold spearhead, a short crossbar, and a
    crimson swallow-tailed cloth hanging from it on `side` (+1 east, -1 west). drop lifts it into the air; cloth is how
    much of the cloth has unrolled (0..16); fade 0..1 dissolves it from the ground upward."""
    gy = gy - drop
    H = 30

    def put(x, y, c):
        if fade:
            up = (gy - y) / H                                      # 0 at the foot, 1 at the top
            if up < fade * 1.3 - 0.15 or hsh(x, y, 7) < fade * 0.8:
                return
        lay.px(x, y, c)

    for k in range(H):                                             # the pole
        put(gx, gy - k, WOOD[2]); put(gx + 1, gy - k, WOOD[1])
    for k, hw in enumerate((1, 1, 0, 0)):                          # the spearhead
        for dx in range(-hw, hw + 2):
            put(gx + dx, gy - H - k, GOLD[3] if dx <= 0 else GOLD[2])
    put(gx, gy - H - 4, GOLD[4])
    by = gy - H + 3
    for dx in range(0, 11):                                        # the crossbar
        put(gx + side * dx + (0 if side > 0 else 1), by, GOLD[2]); put(gx + side * dx + (0 if side > 0 else 1), by - 1, GOLD[3])
    for row in range(int(cloth)):                                  # the cloth, nine wide, its foot cut to two tails
        sway = int(round(math.sin(row / 3.0 + wave) * (row / 16.0) * 1.6))
        for col in range(9):
            if row >= 12 and abs(col - 4) < (row - 11):
                continue                                           # the swallow tail
            x = gx + side * (1 + col) + (0 if side > 0 else 1) + sway
            y = by + 1 + row
            fold = math.sin(col * 1.1 + wave + row * 0.25)
            c = CLOTH[3] if fold > 0.35 else CLOTH[2] if fold > -0.5 else CLOTH[1]
            if col in (0, 8) or row == 0:
                c = GOLD[2] if col in (0, 8) else GOLD[3]         # the gold border
            if 3 <= row <= 9 and abs(col - 4) + abs(row - 6) <= 2:
                c = GOLD[3] if abs(col - 4) + abs(row - 6) < 2 else GOLD[2]   # the emblem: a gold diamond
            put(x, y, c)


def lvl_banners(n=26):
    """Level-up: a ring of banners. Five crimson and gold war banners fall out of the air one after another and plant
    themselves upright in a ring round the player (three behind, one out at each side and a little forward, clear of the face; none in front), each
    kicking up dust as it lands and unrolling its cloth; when the last stands, a round gold ring flashes on the ground
    through all five and their spearheads flare; they fly a moment and then dissolve from the ground upward."""
    st = Stage(128, 152, 30, 58)
    tx, ty = 30 + 56, 58 + 56
    R = 22.0
    spots = [(-90, 1), (-38, 1), (-142, -1), (12, 1), (168, -1)]   # angle round the tile, and which way the cloth hangs
    land = [1, 3, 5, 7, 9]
    frames, alone = [], []
    for f in range(n):
        ground, back, front = st.layer(), st.layer(), st.layer()
        flash = f - 11                                             # the ring on the ground, from the last landing
        if 0 <= flash < 9:
            r = R + (0, 0, 0, 1, 1, 2, 2, 3, 3)[flash]
            for k in range(160):
                a = k * math.pi / 80
                if flash > 4 and (k + f) % 3 == 0:
                    continue
                ground.px(tx + r * math.cos(a), ty + r * math.sin(a), GOLD[4] if flash < 2 else GOLD[3] if flash < 5 else GOLD[2])
                if flash < 4:
                    ground.px(tx + (r - 1) * math.cos(a), ty + (r - 1) * math.sin(a), GOLD[3] if flash < 2 else GOLD[2])
        fade = max(0.0, (f - 19) / 6.0)
        for i, (deg, side) in enumerate(spots):
            t = f - land[i]
            if t < -2 or fade >= 1:
                continue
            a = math.radians(deg)
            gx, gy = int(round(tx + R * math.cos(a))), int(round(ty + R * math.sin(a)))
            if i >= 3:                                             # the two at his sides stand out past him and lower, so his face is clear
                gx, gy = (tx + 27, ty + 9) if side > 0 else (st.feet[0] - 34, ty + 9)
            drop = 46 if t == -2 else 18 if t == -1 else -1 if t == 0 else 0     # it lands a pixel deep, then stands
            cloth = 0 if t < 0 else min(16, 3 + t * 4)
            lay = back if math.sin(a) < 0.1 else front
            banner(lay, gx, gy, side, drop, cloth, f * 0.9 + i, fade, f)
            if 0 <= t <= 2:                                        # dust where it lands
                for s in (-1, 1):
                    for q in range(3):
                        lay.px(gx + s * (2 + t * 2 + q), gy - q * (t + 1) // 2, (196, 180, 150, 255) if q < 2 else (150, 136, 112, 255))
            if 11 <= f < 15:                                       # the spearhead flares
                X.star(lay, gx, gy - 34, 3 if f < 13 else 2, GOLD)
        frames.append(over(ground.rim(GOLD[0]).a, back.rim(CLOTH[0]).a, st.man(), front.rim(CLOTH[0]).a))
        alone.append(over(ground.a, back.a, front.a))
    return frames, alone, [90] * (n - 1) + [700]


SPEC = pal("0a2422 1a6456 48c09c a4f2d6 ffffff")
SHAFT = pal("120c1c 34264a 62507e")


def scythe(lay, px, py, deg, thin=0):
    """A spectral scythe: a dark shaft thirty-eight long held at (px, py) a quarter of the way up it, and at its head
    a long pale crescent blade. deg turns it (0 = upright, blade pointing west; negative swings the head west and down)."""
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)

    def put(lx, ly, col):
        if thin and hsh(int(lx * 2), int(ly * 2), thin) < thin * 0.3:
            return
        lay.px(px + lx * c - ly * s, py + lx * s + ly * c, col)

    for k in range(0, 77):                                         # the shaft, from ten below the hand to twenty-eight above
        y = 10 - k * 0.5
        put(0, y, SHAFT[2]); put(1, y, SHAFT[1])
    for k in range(0, 61):                                         # the blade: an arc from the head, widest at its root
        t = k / 60.0
        bx = -1 - 25 * t
        by = -28 + 13 * t * t                                      # it curves down toward its point
        w = 6.0 * (1 - t) ** 0.7
        for q in range(0, int(w * 2) + 1):
            d = q / 2.0
            put(bx, by + d, SPEC[4] if d < 0.6 else SPEC[3] if d < w * 0.45 else SPEC[2] if d < w * 0.8 else SPEC[1])
    for dx in (-1, 0, 1, 2):
        put(dx, -29, SHAFT[2])


def fin_scythe(n=13):
    """A finisher: the reaper's scythe. A pale spectral scythe comes out of the air over the monster, is drawn back,
    and sweeps down through it in one stroke that leaves a crescent of light; the monster falls; the scythe passes on
    and thins to nothing, and a thin pale wisp rises from the body and is gone."""
    kill = 4
    angles = [38, 46, 8, -48, -98, -116, -122, -124]
    hx, hy = 68, 40                                                # the unseen hands

    def draw(f):
        back, front = F.Layer(96, 96), F.Layer(96, 96)
        if f < len(angles):
            thin = (2 if f == 0 else 0) if f < 5 else (f - 4)
            scythe(front, hx, hy, angles[f], thin)
        for age in (0, 1, 2):                                      # the crescent the point has cut: fresh, then fading
            g = f - age
            if 2 <= g <= 5:
                a0, a1 = angles[g - 1], angles[g]
                for k in range(40):
                    th = math.radians(a0 + (a1 - a0) * k / 39.0)
                    for rr, col in ((37.0, SPEC[4]), (36.0, SPEC[3]), (35.0, SPEC[2]), (34.0, SPEC[2])):
                        if age and (hsh(k, int(rr), g) < 0.33 * age or rr < 35 + age):
                            continue
                        lx, ly = -26, -15                          # the blade's point, from the hands
                        s_ = rr / 30.0
                        back.px(hx + (lx * math.cos(th) - ly * math.sin(th)) * s_, hy + (lx * math.sin(th) + ly * math.cos(th)) * s_, col if not age else SPEC[2] if age == 1 else SPEC[1])
        t = f - 5                                                  # the wisp that leaves the body
        if 0 <= t < 7:
            for k in range(14):
                y = 50 - t * 4 - k
                x = 46 + math.sin(k / 2.5 + t * 0.9) * (1.5 + k * 0.12)
                if t > 4 and hsh(k, t, 3) < (t - 4) * 0.25:
                    continue
                w = 2 if k < 4 else 1 if k < 10 else 0
                for dx in range(-w, w + 1):
                    front.px(x + dx, y, SPEC[4] if dx == 0 and k < 6 else SPEC[3] if abs(dx) < 2 else SPEC[2])
        return over(back.a, front.rim(SPEC[0]).a)

    return X3.kill_stage(draw, n, kill)


IRON = pal("101218 2a2e3a 4e5466 808898 bcc4d2 ffffff")


def anvil(lay, cx, by, squash=0, thin=0):
    """A blacksmith's anvil, its foot's middle at (cx, by): the horn to the west, the square heel to the east, a narrow
    waist and a wide foot. 36 wide, 19 tall."""
    def row(y, x0, x1, tone):
        for x in range(x0, x1 + 1):
            if thin and hsh(x, y, 5) < thin:
                continue
            c = tone if x < x1 - 2 else max(1, tone - 1)
            if x == x0 and tone > 2:
                c = tone + 1 if tone < 5 else tone
            lay.px(cx - 18 + x, by - 18 + y + (squash if y < 10 else 0), IRON[c])
    for y, (x0, x1, tone) in enumerate(((10, 35, 5), (0, 35, 4), (1, 35, 4), (3, 35, 3), (6, 35, 3), (10, 35, 2), (13, 34, 2),
                                        (15, 30, 2), (16, 29, 3), (16, 29, 3), (16, 29, 3), (15, 30, 2), (12, 33, 4), (11, 34, 3),
                                        (11, 34, 2), (8, 35, 4), (7, 35, 3), (7, 35, 3), (7, 35, 2))):
        row(y, x0, x1, tone)


def fin_anvil(n=13):
    """A finisher, and a joke: an anvil. A shadow gathers under the monster, an anvil drops out of the sky and lands
    on it with a clang (stars, a ring of short strokes, dust to both sides), bounces once, sits, and thins to nothing,
    leaving the body flat on the floor."""
    kill = 3
    tx, ty = X3.TGT

    def draw(f):
        back, front = F.Layer(96, 96), F.Layer(96, 96)
        if f < 3:                                                  # the shadow that warns of it
            rx = (5, 9, 13)[f]
            for dy in range(-4, 5):
                for dx in range(-rx, rx + 1):
                    if (dx / rx) ** 2 + (dy / (rx * 0.32 + 0.5)) ** 2 <= 1 and (dx + dy) % 2 == 0:
                        back.px(tx + dx, ty + 9 + dy, (20, 20, 28, 255))
        y = {1: ty - 40, 2: ty - 16, 3: ty + 9, 4: ty + 5, 5: ty + 7, 6: ty + 9}.get(f, ty + 9)
        if 1 <= f <= 10:
            if f in (1, 2):                                        # speed lines over it as it falls
                for dx in (-12, -4, 5, 13):
                    for q in range(10):
                        front.px(tx + dx, y - 21 - q, IRON[4] if q < 5 else IRON[3])
            anvil(front, tx, y, squash=1 if f == 3 else 0, thin=0 if f < 8 else (f - 7) * 0.28)
        if 3 <= f <= 5:                                            # the clang: strokes and stars
            r0 = 17 + (f - 3) * 5
            for k in range(10):
                a = math.pi + k * math.pi / 9                      # the upper half only
                for q in range(4 - (f - 3)):
                    front.px(tx + (r0 + q) * math.cos(a) * 1.15, ty - 2 + (r0 + q) * math.sin(a) * 0.9, GOLD[4] if q < 2 else GOLD[3])
            for dx, dy in ((-19, -14), (20, -12), (2, -24)):
                X.star(front, tx + dx * (1 + (f - 3) * 0.15), ty + dy - (f - 3) * 2, 4 - (f - 3), GOLD)
        if 3 <= f <= 7:                                            # dust rolling out to both sides
            t = f - 3
            for s in (-1, 1):
                for k in range(3):
                    r = 3.5 - t * 0.5 + (k == 1)
                    if r > 0.8:
                        cx_, cy_ = tx + s * (15 + t * 4 + k * 4), ty + 8 - k * (1 + t * 0.6)
                        for dy in range(-4, 5):
                            for dx in range(-4, 5):
                                if dx * dx + dy * dy <= r * r and (t < 3 or (dx + dy + k) % 2 == 0):
                                    back.px(cx_ + dx, cy_ + dy, (206, 192, 164, 255) if dy < 0 else (160, 146, 120, 255))
        return over(back.a, front.rim(IRON[0]).a)

    return X3.kill_stage(draw, n, kill)


FX = {"lvl_banners": ("Level-up: a ring of banners", lvl_banners, None),
      "fin_scythe": ("Finisher: the reaper's scythe", fin_scythe, (4, 100)),
      "fin_anvil": ("Finisher: an anvil", fin_anvil, (3, 100))}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        title, fn, kill = FX[key]
        build_once("sh4_" + key, title, fn, kill)
