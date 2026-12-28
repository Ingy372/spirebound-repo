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


SPI = pal("16244c 34508e 7092dc bcd2ff ffffff")


STONE = pal("121830 28335a 465684 6a7cab 94a6cc c2cfe8 eef4ff")
SLATE = pal("0e1638 1e3078 3854b0 6688de a4c0ff")
TW, TSTO, TROOF = 46, [(34, 22), (30, 20), (26, 20), (22, 18)], 22
TH = sum(h for _, h in TSTO) + TROOF + 8


def tower(lit, flash=-1):
    """The Spire as a picture of its own, TW x TH: a round tower of pale blue stone in four storeys, each narrower
    than the one below. The stone is lit from the left and falls into shadow on the right, laid in courses with
    staggered joints; under each storey's top runs a ledge with a bright upper edge and a shadow beneath it; arched
    windows with a lit jamb and a dark recess, gold when their storey is in `lit`; a blue slate roof in rows of tiles,
    an eave, a gold ball and a spike."""
    lay = F.Layer(TW, TH)
    cx = TW // 2
    ramp = [3, 4, 5, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1]
    y0 = TH - 1
    for i, (w, h) in enumerate(TSTO):
        x0 = cx - w // 2
        top = y0 - h + 1
        for y in range(top, y0 + 1):
            course = (y - top) // 4
            for x in range(x0, x0 + w):
                u = (x - x0) / (w - 1.0)
                t = ramp[min(13, int(u * 14))]
                if (y - top) % 4 == 3:
                    t -= 1                                         # the mortar under each course
                elif (x - x0 + (course % 2) * 3) % 6 == 0:
                    t -= 1                                         # the joints, staggered
                elif hsh(x // 6 + course * 7 + (course % 2), course, 5 + i) > 0.82:
                    t += 1                                         # a paler stone here and there
                elif hsh(x // 6 + course * 7 + (course % 2), course, 9 + i) > 0.85:
                    t -= 1
                lay.px(x, y, STONE[max(1, min(6, t))])
        for x in range(x0 - 1, x0 + w + 1):                        # the ledge
            u = (x - x0 + 1) / (w + 1.0)
            lay.px(x, top - 2, STONE[6] if u < 0.55 else STONE[4])
            lay.px(x, top - 1, STONE[4] if u < 0.55 else STONE[2])
            lay.px(x, top, STONE[1] if u > 0.15 else STONE[2])     # its shadow on the wall
        if i == 0:
            for x in range(x0 - 2, x0 + w + 2):                    # the footing
                lay.px(x, y0, STONE[2] if x < cx else STONE[1]); lay.px(x, y0 - 1, STONE[4] if x < cx else STONE[2])
        on = i in lit
        for wu in ((0.3, 0.7) if w > 28 else (0.5,)):              # the windows
            wx = int(round(x0 + wu * (w - 1)))
            wy = top + 6
            for dy in range(0, 9):
                for dx in (-2, -1, 0, 1):
                    if dy == 0 and dx in (-2, 1):
                        continue                                   # the arch
                    if dx == -2 or (dy == 0):
                        c = STONE[6] if wu < 0.6 else STONE[4]     # the lit jamb and arch
                    elif on:
                        c = GOLD[4] if (flash == i) else GOLD[3] if dx == -1 and dy < 6 else GOLD[2] if dy < 7 else GOLD[1]
                    else:
                        c = STONE[0]
                    lay.px(wx + dx, wy + dy, c)
            for dx in (-3, -2, -1, 0, 1, 2):
                lay.px(wx + dx, wy + 9, STONE[5] if dx < 0 else STONE[3])                 # the sill
            if on:
                lay.px(wx - 1, wy + 4, GOLD[1]); lay.px(wx, wy + 4, GOLD[1])              # a bar across the light
        y0 = top - 3
    rw = TSTO[-1][0] + 4                                           # the roof
    for k in range(TROOF):
        hw = (rw / 2.0) * (1 - k / float(TROOF)) ** 0.9
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            u = (x - (cx - hw)) / max(1.0, 2 * hw)
            t = 4 if u < 0.25 else 3 if u < 0.5 else 2 if u < 0.78 else 1
            if k % 3 == 2:
                t = max(0, t - 1)                                  # a row of tiles
            if k == 0:
                t = min(4, t + 1)                                  # the eave
            lay.px(x, y0 - k, SLATE[t])
    ty = y0 - TROOF
    for (dx, dy, c) in ((-1, 0, 3), (0, 0, 2), (-1, 1, 4), (0, 1, 3), (1, 1, 1), (-1, 2, 3), (0, 2, 2), (0, -1, 4), (0, -2, 4), (0, -3, 3)):
        lay.px(cx + dx, ty + dy - 1, GOLD[c])
    lay.rim(STONE[0])
    return lay.a, (cx, ty - 4)


def lvl_spire(n=30):
    """Level-up: the Spire rises, second drawing (Jay, 2026-12-28: "we can try once more. the quality of the tower
    needs to improve"). A round stone tower, properly built (see `tower`), climbs out of the ground behind the player,
    centred on him; its windows light gold storey by storey from the ground up; when the top one lights a beacon
    flares at the roof's point; then the tower lets go from the ground upward and is gone."""
    st = Stage(144, 190, 46, 100)
    man = st.man()
    ys, xs = np.nonzero(man[..., 3])
    bx, base = int(round((xs.min() + xs.max()) / 2)), int(ys.max()) - 3
    frames, alone = [], []
    for f in range(n):
        lit = [i for i in range(4) if f >= 8 + i * 3]
        flash = next((i for i in range(4) if 0 <= f - (8 + i * 3) < 2), -1)
        img, (px_, py_) = tower(lit, flash)
        rise = min(1.0, (f + 1) / 8.0)
        rise = 1 - (1 - rise) ** 2
        sunk = int(round(TH * (1 - rise)))
        fade = max(0.0, (f - 22) / 7.0)
        lay, fx_ = st.layer(), st.layer()
        ox, oy = bx - TW // 2, base - TH + 1 + sunk
        for y in range(TH - sunk):
            up = (TH - 1 - y) / float(TH)                          # 0 at the foot, 1 at the top (of the whole tower)
            for x in range(TW):
                if img[y, x, 3] == 0:
                    continue
                if fade and ((TH - sunk - 1 - y) / float(TH) < fade * 1.25 - 0.1 or hsh(x, y, 3) < fade * 0.7):
                    continue
                lay.px(ox + x, oy + y - int(fade * 6), tuple(int(v) for v in img[y, x]))
        if sunk and f < 8:                                         # dust where it breaks the ground
            for k in range(10):
                dx = (k - 4.5) * 4 + (hsh(k, f, 1) - 0.5) * 4
                fx_.px(bx + dx, base - 1 - hsh(k, f, 2) * 4, (200, 196, 190, 255)); fx_.px(bx + dx + 1, base - hsh(k, f, 2) * 3, (150, 146, 140, 255))
        b = f - 19
        if 0 <= b < 8 and not sunk:
            r = (3, 6, 9, 8, 6, 5, 3, 2)[b]
            tx_, ty_ = ox + px_, oy + py_ - int(fade * 6)
            for k in range(8):
                a_ = k * math.pi / 4
                L = r * (1.0 if k % 2 == 0 else 0.6)
                for q in range(int(L) + 1):
                    fx_.px(tx_ + q * math.cos(a_), ty_ + q * math.sin(a_), GOLD[4] if q < L * 0.6 else GOLD[3])
            if b < 4:
                for k in range(40):
                    a_ = k * math.pi / 20
                    if (k + b) % 2:
                        fx_.px(tx_ + (r + 5) * math.cos(a_), ty_ + (r + 5) * math.sin(a_), STONE[5])
        frames.append(over(lay.a, fx_.a, man))
        alone.append(over(lay.a, fx_.a))
    return frames, alone, [90] * (n - 1) + [700]


CRACKS_T = [  # cracks of light through the stone, as strokes in the tower's own picture (x, y), from the foot upward
    [(23, 108), (20, 98), (25, 90), (21, 80), (26, 70), (22, 60), (25, 50), (21, 42), (24, 34)],
    [(21, 80), (14, 74), (11, 66)], [(26, 70), (33, 64), (35, 56)], [(20, 98), (12, 94)], [(25, 90), (34, 86), (37, 80)],
    [(22, 60), (15, 54)], [(25, 50), (31, 44)], [(21, 42), (16, 36)],
]


def lvl_spire_shatter(n=42):
    """Level-up: the Spire rises, with the ending Jay asked for (2026-12-28: "much better. for the ending i would like
    it shatter i bit more dramatically"). The tower and everything up to the beacon are the second drawing's own
    frames. Then cracks of light run up through the stone from the foot; the tower holds a beat, lit from inside; it
    bursts: a flash at its base, and real blocks of masonry of several sizes are thrown outward from every storey,
    turn over as they fly, fall and are gone into dust at the ground. Everything flies behind and beside the player."""
    base_frames, base_alone, _ = lvl_spire(30)
    st = Stage(144, 190, 46, 100)
    man = st.man()
    ys, xs = np.nonzero(man[..., 3])
    bx, base = int(round((xs.min() + xs.max()) / 2)), int(ys.max()) - 3
    ox, oy = bx - TW // 2, base - TH + 1
    img, _ = tower([0, 1, 2, 3])
    frames, alone = list(base_frames[:22]), list(base_alone[:22])
    blocks = []                                                    # the masonry: cut from the tower's own picture
    k = 0
    for ty_ in range(4, TH - 8, 11):
        for tx_ in range(3 + (ty_ // 11 % 2) * 4, TW - 6, 10):
            w, h = (4, 6, 9)[(k * 7 + ty_) % 3], (3, 5, 7)[(k * 5 + tx_) % 3]
            if img[ty_:ty_ + h, tx_:tx_ + w, 3].sum() < w * h * 255 * 0.6:
                k += 1
                continue
            side = (tx_ + w / 2.0 - TW / 2.0) / (TW / 2.0)
            vx = side * 5.5 + (hsh(k, 1, 4) - 0.5) * 5.0
            vy = -1.5 - hsh(k, 2, 4) * 4.5
            blocks.append((tx_, ty_, w, h, vx, vy, k))
            k += 1
    CRACK_C = (255, 246, 190, 255)
    for f in range(22, n):
        g = f - 22
        lay, fx_ = st.layer(), st.layer()
        if g < 7:                                                  # the tower stands, cracking (three frames), then holds lit (frames 3 to 6)
            for y in range(TH):
                for x in range(TW):
                    if img[y, x, 3]:
                        c = tuple(int(v) for v in img[y, x])
                        if g >= 5:                                 # lit from inside just before it goes
                            c = tuple(min(255, int(v * 1.12) + 14) for v in c[:3]) + (255,)
                        lay.px(ox + x, oy + y, c)
            reach = min(1.0, (g + 1) / 3.0)
            for si, stroke in enumerate(CRACKS_T):
                if si and reach < 0.5:
                    continue
                pts = stroke[:max(2, int(len(stroke) * (reach if si == 0 else 1)) + (0 if si else 1))]
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    m = max(abs(x1 - x0), abs(y1 - y0))
                    for i in range(m + 1):
                        x, y = x0 + (x1 - x0) * i // m, y0 + (y1 - y0) * i // m
                        if img[min(TH - 1, y), min(TW - 1, x), 3]:
                            lay.px(ox + x, oy + y, CRACK_C if g < 5 else (255, 255, 255, 255))
                            if si == 0 or g >= 3:
                                lay.px(ox + x + 1, oy + y, GOLD[3])
            if g >= 3 and g % 2:                                   # grit shaken loose while it holds
                for q in range(6):
                    fx_.px(ox + 4 + hsh(q, g, 2) * (TW - 8), oy + TH - 2 - hsh(q, g, 3) * 30, STONE[4])
        else:
            t = g - 7                                              # the burst: 0 is the flash
            if t < 3:                                              # a flash at the base, a flat burst of light on the ground
                r = (16, 26, 34)[t]
                for q in range(120):
                    a_ = q * math.pi / 60
                    for rr in range(0 if t == 0 else r - 5, r):
                        if hsh(q, rr, t) < (0.9, 0.5, 0.22)[t]:
                            fx_.px(bx + rr * math.cos(a_), base - 2 + rr * math.sin(a_) * 0.5, (255, 255, 255, 255) if t == 0 else GOLD[4] if t < 2 else GOLD[3])
            if t == 0:                                             # the instant it goes: the whole tower white, split along its cracks
                for y in range(TH):
                    for x in range(TW):
                        if img[y, x, 3] and hsh(x // 5, y // 6, 2) > 0.12:
                            lay.px(ox + x + (1 if x > TW // 2 else -1), oy + y, (255, 255, 255, 255) if (x // 5 + y // 6) % 3 else GOLD[4])
            for (tx_, ty_, w, h, vx, vy, kk) in (blocks if 0 < t < 12 else []):
                x = ox + tx_ + vx * t
                y = oy + ty_ + vy * t + 1.05 * t * t
                ground = base + 1 + (kk % 6) - 2
                if y + h >= ground:                                # it has landed: a puff of dust for two frames, then nothing
                    tl = next(tt for tt in range(40) if oy + ty_ + vy * tt + 1.05 * tt * tt + h >= ground)
                    age = t - tl
                    if age < 3:
                        lx = ox + tx_ + vx * tl
                        for q in range(5 - age):
                            fx_.px(lx + (q - 2) * (2 + age), ground - 1 - age * 2 - (q % 2), (206, 198, 186, 255) if q % 2 else (160, 152, 142, 255))
                    continue
                turn_ = (t + kk) % 4                               # it turns over as it flies: its width and height change
                ww, hh = (w, h) if turn_ % 2 == 0 else (h, w)
                chunk = st.layer()
                for dy in range(hh):
                    for dx in range(ww):
                        if (dx in (0, ww - 1)) and (dy in (0, hh - 1)) and ww > 3 and (dx + dy + kk) % 2:
                            continue                               # a broken corner
                        sx_, sy_ = min(TW - 1, tx_ + dx % w), min(TH - 1, ty_ + dy % h)
                        c = img[sy_, sx_]
                        tone = tuple(int(v) for v in c) if c[3] else STONE[3]
                        if dy == 0 or dx == 0:
                            tone = STONE[6] if dy == 0 else STONE[5]
                        elif dy == hh - 1 or dx == ww - 1:
                            tone = STONE[2]
                        chunk.px(x + dx, y + dy, tone)
                chunk.rim(STONE[0])
                lay.a = over(lay.a, chunk.a)
                if t < 6 and kk % 3 == 0:                          # dust trailing behind it
                    fx_.px(x - vx * 1.5, y - vy + 1, (190, 184, 174, 255)); fx_.px(x - vx * 2.5, y - vy * 1.6, (150, 144, 136, 255))
            if t < 5:                                              # the dust the tower leaves where it stood
                for q in range(40 - t * 8):
                    fx_.px(bx + (hsh(q, 5, 1) - 0.5) * (TW + t * 8), base - hsh(q, 6, 1) * (TH * 0.55) * (1 - t / 6.0) - t, (200, 194, 184, 255) if q % 3 else (150, 144, 136, 255))
        frames.append(over(lay.a, fx_.a, man))
        alone.append(over(lay.a, fx_.a))
    return frames, alone, [90] * (n - 1) + [700]


HAWK = pal("4a2a06 a86a14 e8ac30 ffe48a ffffff")


def hawk(lay, cx, cy, deg, pose):
    """A hawk of gold light seen from above, flying toward deg (0 = east, 90 = down the screen). pose: dive (wings
    folded back, a dart), strike (wings thrown wide, talons out in front), climb (wings raised and back)."""
    th = math.radians(deg)
    ux, uy, vx, vy = math.cos(th), math.sin(th), -math.sin(th), math.cos(th)

    def P(pts):
        return [(cx + a * ux + b * vx, cy + a * uy + b * vy) for a, b in pts]

    wings = {"dive": [(3, 2), (-3, 3), (-14, 9), (-8, 3)],
             "strike": [(4, 2), (3, 15), (-1, 20), (-5, 18), (-4, 9), (-5, 3)],
             "climb": [(3, 2), (-1, 12), (-8, 17), (-9, 12), (-6, 6), (-5, 3)]}[pose]
    for sgn in (1, -1):
        w = [(a, b * sgn) for a, b in wings]
        lay.poly(P(w), HAWK[2])
        inner = [(a * 0.8 + 0.3, b * sgn * 0.6) for a, b in wings]
        lay.poly(P(inner), HAWK[3])
        if pose != "dive":                                         # the long feathers at the wing's end
            for k in range(4):
                a0, b0 = wings[2][0] - k * 1.6, wings[2][1] - k * 1.2
                lay.line(P([(a0 + 2, (b0 - 3) * sgn), (a0 - 1, (b0 + 1) * sgn)]), HAWK[1], 1)
    lay.poly(P([(-7, 1.5), (-14, 4), (-15, 0), (-14, -4), (-7, -1.5)]), HAWK[2])     # the tail
    lay.poly(P([(9, 0), (6, 2.5), (-3, 3.2), (-8, 1.5), (-8, -1.5), (-3, -3.2), (6, -2.5)]), HAWK[3])   # the body
    lay.poly(P([(11, 0), (8, 2), (5, 1.5), (5, -1.5), (8, -2)]), HAWK[4])            # the head
    for pt in P([(12, 0), (13, 0)]):
        lay.px(pt[0], pt[1], HAWK[1])                              # the beak
    if pose == "strike":
        for sgn in (1, -1):
            lay.line(P([(7, 2 * sgn), (13, 4 * sgn)]), HAWK[1], 1)
            lay.line(P([(13, 4 * sgn), (16, 3 * sgn)]), HAWK[4], 1)


def fin_hawk(n=13):
    """A finisher: the hawk's stoop. A hawk of gold light drops out of the sky in a folded dive, streaks behind it;
    it throws its wings wide and strikes the monster with its talons; the monster falls; the hawk beats once, climbs
    away and is gone off the picture, and a few gold feathers rock down onto the body and fade."""
    kill = 3
    tx, ty = X3.TGT
    path = [(86, 2, 135, "dive"), (74, 16, 135, "dive"), (61, 32, 135, "dive"), (52, 42, 125, "strike"),
            (48, 38, 180, "strike"), (38, 28, 215, "climb"), (22, 14, 222, "climb"), (4, -2, 225, "climb")]
    feathers = [(-12, -8, 0.0), (9, -12, 1.3), (-2, -18, 2.6), (15, -3, 0.7), (-17, 2, 2.0)]

    def draw(f):
        back, front = F.Layer(96, 96), F.Layer(96, 96)
        if f < len(path):
            x, y, deg, pose = path[f]
            if pose == "dive":                                     # streaks of its speed
                for k, off in enumerate((-5, 0, 5)):
                    for q in range(8, 22 - abs(off)):
                        if (q + k) % 4 != 3:
                            back.px(x + q * 0.7 + off * 0.7, y - q * 0.7 + off * 0.7, HAWK[3] if q < 14 else HAWK[2])
            hawk(front, x, y, deg, pose)
            front.rim(HAWK[0])
        if 3 <= f <= 5:                                            # the blow: short strokes thrown out from it
            r0 = 10 + (f - 3) * 5
            for k in range(8):
                a_ = math.pi / 8 + k * math.pi / 4
                for q in range(4 - (f - 3)):
                    back.px(tx + (r0 + q) * math.cos(a_), ty - 4 + (r0 + q) * math.sin(a_) * 0.8, HAWK[4] if q < 2 else HAWK[3])
        t = f - 4                                                  # feathers rocking down
        if 0 <= t < 8:
            fl = F.Layer(96, 96)
            for (dx, dy, ph) in feathers:
                yy = ty + dy + t * 2.2
                xx = tx + dx + math.sin(t * 0.9 + ph) * 3
                if t >= 5 and hsh(int(dx), t, 2) < (t - 4) * 0.3:
                    continue
                tilt = 1 if math.cos(t * 0.9 + ph) > 0 else -1
                for q in range(-2, 3):
                    fl.px(xx + q, yy + (q * tilt) // 2, HAWK[4] if q == 0 else HAWK[3] if abs(q) == 1 else HAWK[2])
            front.a = over(front.a, fl.rim(HAWK[0]).a)
        return over(back.a, front.a)

    return X3.kill_stage(draw, n, kill)


FX = {"lvl_banners": ("Level-up: a ring of banners", lvl_banners, None),
      "fin_scythe": ("Finisher: the reaper's scythe", fin_scythe, (4, 100)),
      "fin_anvil": ("Finisher: an anvil", fin_anvil, (3, 100)),
      "lvl_spire": ("Level-up: the Spire rises", lvl_spire, None),
      "lvl_spire_shatter": ("Level-up: the Spire rises and shatters", lvl_spire_shatter, None),
      "fin_hawk": ("Finisher: the hawk's stoop", fin_hawk, (3, 100))}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        title, fn, kill = FX[key]
        build_once("sh4_" + {"lvl_spire": "lvl_spire2", "lvl_spire_shatter": "lvl_spire3"}.get(key, key), title, fn, kill)
