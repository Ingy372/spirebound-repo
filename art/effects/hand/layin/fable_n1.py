"""The next samples (Fable, 2026-12-26 evening), one each, for low spells that still wear a stock or shared look:
Vanguard Shield Bash 5 and Second Wind 3, Ranger Field Dressing 4, Arcanist Cinder Burst 6 and Mending Spark 4,
Mystic Thorn Strike 8 and Dewfall 2. Attacks are big; heals are small, on the person, and each carries the health
sign Jay asked for on Mass Mend ("it should at least do something health related. a big green health mark"), in its
own version so healing reads as one family: a green cross or green rising light.

  python art/effects/hand/layin/fable_n1.py [name ...]
A figure on the struck tile has its middle near (42, 40), its feet near (42, 54); the tile itself is x and y 32 to 63.
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear
from fable_ra import FIRE, coal

TAU = math.tau


def plus(c, x, y, a, w):
    """a health cross: half an arm's length a, half its width w"""
    return c.poly([(x - w, y - a), (x + w, y - a), (x + w, y - w), (x + a, y - w), (x + a, y + w), (x + w, y + w),
                   (x + w, y + a), (x - w, y + a), (x - w, y + w), (x - a, y + w), (x - a, y - w), (x - w, y - w)])


# ------------------------------------------------------------------------------------------------ Vanguard
STEEL = {"o": "101820", "k": "3c4c5c", "s": "8a9cb0", "h": "d8e4f0", "w": "ffffff", "y": "ffd84a", "a": "c88a1c"}


def shield_slam():
    """Shield Bash: the flat of the shield lands. A white clang at the chest, a thick ring of steel light thrown out
    and breaking, rivets flying, then three daze stars wheeling round the head. Nothing falls on the target."""
    F, x, y = [], 42, 40
    for i in range(8):
        c = C()
        if i == 0:
            c.lit(c.star(x, y, 9, 4, 8, 22), ["w", "h"], "s")
        if i in (1, 2, 3):
            R = [0, 10, 15, 19][i]
            wide = [0, 4.5, 3.2, 1.8][i]
            band = c.oval(x, y, R, R * .8) & ~c.oval(x, y, R - wide, (R - wide) * .8)
            if i == 3:                                        # the ring breaks
                for q in range(6):
                    a = TAU * q / 6 + .4
                    band &= ~c.oval(x + R * math.cos(a), y + R * .8 * math.sin(a), 3.4)
            c.lit(band, ["w", "h", "s", "k"], "o", light=(-.5, -1))
            if i == 1:
                c.flat(c.oval(x, y, 4.5, 3.6), "w")
            for q in range(4):                                # rivets knocked loose
                a = TAU * q / 4 + .8
                d = R + 3
                c.bit(x + d * math.cos(a), y + d * .8 * math.sin(a), "h", "k", 2)
        if i >= 2:                                            # daze stars wheel round the head
            n = 3 if i < 7 else 1
            for q in range(n):
                a = TAU * q / 3 + (i - 2) * 1.05
                sx, sy = x + 9 * math.cos(a), 25 + 3 * math.sin(a)
                c.lit(c.star(sx, sy, 3.6 if i < 6 else 2.6, 1.3, 4, 0), ["y", "a"], "o")
        F.append(c)
    save("shield_slam", "Shield Bash: a white clang, a ring of steel light thrown out and breaking, daze stars round the head (Fable)", STEEL, F)


BREATH = {"o": "0a3410", "d": "1c8a2c", "g": "34c844", "l": "90f070", "w": "f2ffd8"}


def second_breath():
    """Second Wind (a heal, small): the health sign as rising light. Three green chevrons climb the body one after
    another, feet to chest, and a small pale cross winks out above them."""
    F, x = [], 42
    for i in range(7):
        c = C()
        for q in range(3):
            a = i - q * 1.0
            if 0 <= a < 4:
                yy = 54 - q * 7 - a * 3
                s = [.6, 1, 1, .7][int(a)]
                m = c.stroke([(x - 7 * s, yy + 3.5 * s), (x, yy - 2 * s), (x + 7 * s, yy + 3.5 * s)], 2.6 * s, 2.6 * s)
                c.lit(m, ["w", "l", "g", "d"] if a < 3 else ["l", "g", "d"], "o", light=(0, -1))
        if 3 <= i <= 5:
            s = [1, 1.25, .8][i - 3]
            m = plus(c, x, 27 - (i - 3) * 2, 4.2 * s, 1.5 * s)
            c.lit(m, ["w", "l", "g"], "o", light=(-.6, -1))
        if i == 6:
            for q in range(4):
                c.bit(x - 6 + q * 4, 24 - (q % 2) * 4, "l", "g", 1 + q % 2)
        F.append(c)
    save("second_breath", "Second Wind: three green chevrons of light climb the body and a small pale cross winks out above (Fable)", BREATH, F)


# ------------------------------------------------------------------------------------------------ Ranger
BAND = {"o": "1c1c18", "k": "8a8474", "t": "d8d2c0", "w": "fffcf0", "d": "1c8a2c", "g": "34c844", "l": "90f070"}


def field_bandage():
    """Field Dressing (a heal, small): a strip of clean linen whips once round the body and is pulled tight, and the
    health sign is stamped on it in green; then it is gone in a few green sparks."""
    F, x, y = [], 42, 42
    for i in range(7):
        c = C()
        turn = [.35, .75, 1, 1, 1, .6, 0][i]
        if turn:
            n = max(3, int(22 * turn))
            for half, ramp in ((0, ["k", "k"]), (1, ["w", "t", "k"])):          # the far side of the loop first
                pts = []
                for k in range(n + 1):
                    a = -math.pi * .9 + TAU * k / 22
                    if (math.sin(a) > 0) == bool(half):
                        pts.append((x + 9 * math.cos(a), y + 3.4 * math.sin(a) - (2 if i == 2 else 0)))
                    elif len(pts) > 1:
                        m = c.stroke(pts, 3.2, 3.2); c.lit(m, ramp, "o", light=(0, -1)); pts = []
                if len(pts) > 1:
                    m = c.stroke(pts, 3.2, 3.2); c.lit(m, ramp, "o", light=(0, -1))
            if i <= 1:                                        # the loose end still flying
                a = -math.pi * .9 + TAU * n / 22
                ex, ey = x + 9 * math.cos(a), y + 3.4 * math.sin(a)
                m = c.stroke([(ex, ey), (ex + 5, ey - 5), (ex + 11, ey - 6)], 3, 1.6)
                c.lit(m, ["w", "t"], "o")
        if 2 <= i <= 5:                                       # the health sign on the front of it
            s = [1.3, 1, 1, .8][i - 2]
            m = plus(c, x, y + 3.4 - (i - 2) * 1.2, 4.6 * s, 1.6 * s)
            c.lit(m, ["l", "g", "g", "d"], "o", light=(-.6, -1))
            if i == 2:
                c.flat(plus(c, x, y + 3.4, 3.4, .7) & m, "w")
        if i >= 5:
            for q in range(5 if i == 5 else 3):
                c.bit(x - 8 + q * 4, y - 2 - (q % 2) * 4 - (i - 5) * 3, "l", "g", 1 + q % 2)
        F.append(c)
    save("field_bandage", "Field Dressing: a strip of linen whips round the body, pulled tight, a green health cross stamped on it (Fable)", BAND, F)


# ------------------------------------------------------------------------------------------------ Arcanist
def cinder_pop():
    """Cinder Burst, on each tile: a clutch of live coals bursts out of the ground like chestnuts off a fire, each on
    a short tail of flame, hangs, and drops back as dull cinders."""
    F, x, y = [], 47, 55
    rng0 = random.Random(5)
    bits = [(rng0.uniform(-1, 1), rng0.uniform(.7, 1.2), rng0.uniform(2.2, 3.4)) for _ in range(6)]
    for i in range(9):
        c, rng = C(), random.Random(i)
        if i <= 2:                                            # the ground splits and glows
            m = c.oval(x, y + 2, 6 + i * 3, 2.5 + i)
            c.core(m, ["w", "y", "a", "r"] if i < 2 else ["a", "r", "d"], "d")
        t = i / 8
        for dx, up, r in bits:
            h = 4 * up * 26 * t * (1 - t)                     # up and back down
            px, py = x + dx * 21 * t ** .7 - 3, y - h
            hot = i <= 5
            if 1 <= i <= 7:
                if hot and i >= 1:                            # its tail of flame, pointing back the way it came
                    c.lit(tear(c, px, py, 7 if i < 4 else 4, 3.2, 270 if i < 4 else 90), ["y", "a", "r"], "d")
                m = c.oval(px, py, r, r * .9)
                c.lit(m, ["y", "a", "r"] if i <= 3 else ["a", "r", "c"] if hot else ["c", "K"], "d" if hot else "K", light=(-.5, -1))
        for q in range([0, 6, 8, 6, 5, 4, 3, 2, 0][i]):
            c.bit(x + rng.uniform(-16, 14), y - rng.uniform(4, 30), "y" if q % 2 else "a", "r", 2 if q % 3 else 1)
        if i == 8:
            for dx, up, r in bits[:4]:
                c.bit(x + dx * 21 - 3, y + 1, "c", "K", 2)
        F.append(c)
    save("cinder_pop", "Cinder Burst on each tile: live coals burst out of the ground on tails of flame, hang and drop back as cinders (Fable)", FIRE, F)


SPARK = {"o": "0a3410", "d": "1c8a2c", "g": "34c844", "l": "90f070", "w": "ffffff", "v": "b89cff", "V": "6a48c8"}


def mend_spark():
    """Mending Spark (a heal, small): the health sign drawn by a spark. A white spark runs down and then across,
    leaving a thin green cross of light at the chest; violet motes snap off its four ends and it is gone."""
    F, x, y = [], 42, 38
    for i in range(7):
        c = C()
        down = min(1, [.5, 1, 1, 1, 1, 1, 0][i])
        across = [0, .5, 1, 1, 1, 0, 0][i]
        thin = 1.0 if i < 5 else .6
        if down and i < 6:
            m = c.stroke([(x, y - 7), (x, y - 7 + 14 * down)], 2.2 * thin, 2.2 * thin)
            c.lit(m, ["l", "g"], "o" if i < 5 else None)
            c.flat(c.stroke([(x, y - 6), (x, y - 7 + 14 * down - 1)], .9, .9) & m, "w") if i < 4 else None
        if across:
            m = c.stroke([(x - 7, y), (x - 7 + 14 * across, y)], 2.2 * thin, 2.2 * thin)
            c.lit(m, ["l", "g"], "o")
            c.flat(c.stroke([(x - 6, y), (x - 7 + 14 * across - 1, y)], .9, .9) & m, "w") if i < 4 else None
        if i <= 1:                                            # the running spark itself
            hx, hy = (x, y - 7 + 14 * down) if i == 0 else (x - 7 + 14 * across, y)
            c.lit(c.star(hx, hy, 3.6, 1.2, 4, 0), ["w", "v"], "V")
        if 2 <= i <= 5:                                       # violet motes off the four ends
            d = 8 + (i - 2) * 2.5
            for ex, ey in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                c.bit(x + ex * d, y + ey * d, "v", "V", 2 if i < 4 else 1)
        if i == 6:
            for q in range(4):
                c.bit(x - 5 + q * 3, y - 3 + (q % 2) * 5, "l", "g", 1)
        F.append(c)
    save("mend_spark", "Mending Spark: a white spark draws a thin green cross of light at the chest, violet motes snap off its ends (Fable)", SPARK, F)


# ------------------------------------------------------------------------------------------------ Mystic
THORN = {"o": "160c08", "D": "5a1414", "r": "b03a30", "t": "a87a50", "p": "eadcc0", "w": "ffffff", "G": "1e4a1a", "g": "3c8a2c", "l": "8cd050"}


def thorn_jab():
    """Thorn Strike: one great thorn drives up out of the ground at a slant, clean through where the target stands,
    on a coil of green vine; it quivers, splinters fly, and it draws back. One thorn, where Thornfield is a field."""
    F = []
    x0, y0, x1, y1 = 31, 60, 55, 22                           # root and point at full reach
    for i in range(8):
        c, rng = C(), random.Random(7)
        g = [.35, 1.08, 1, 1, 1, .7, .35, 0][i]
        shake = [0, 0, 1, -1, 0, 0, 0, 0][i]
        if g:
            tx, ty = x0 + (x1 - x0) * g + shake, y0 + (y1 - y0) * g
            L = math.hypot(tx - x0, ty - y0)
            nx, ny = -(ty - y0) / L, (tx - x0) / L
            w = 3.6
            body = c.poly([(x0 - nx * w, y0 - ny * w), (x0 + nx * w, y0 + ny * w), (tx, ty)])
            c.line(body, "o"); c.flat(body, "t")
            c.flat(c.poly([(x0 - nx * w, y0 - ny * w), (x0, y0), (tx, ty)]) & body, "p")
            root = c.oval(x0, y0, L * .3)
            c.flat(c.poly([(x0 - nx * w, y0 - ny * w), (x0, y0), (tx, ty)]) & body & root, "r")
            c.flat(c.poly([(x0, y0), (x0 + nx * w, y0 + ny * w), (tx, ty)]) & body & root, "D")
            c.flat(c.oval(tx, ty, L * .2) & body, "w")
            if 1 <= i <= 4:                                   # the point glints
                ix, iy = int(round(tx)), int(round(ty))
                for k in (1, 2):
                    for ex, ey in ((k, 0), (-k, 0), (0, k), (0, -k)):
                        if 0 <= ix + ex < 64 and 0 <= iy + ey < 64:
                            c.g[iy + ey, ix + ex] = "w" if k == 1 else "p"
            coil = [(x0 - 6 + 4 * math.cos(a) + a * 1.6, y0 + 1 + 2.5 * math.sin(a)) for a in [k * .5 for k in range(int(14 * min(1, g + .2)))]]
            if len(coil) > 2:                                 # the vine it rides on
                m = c.stroke(coil, 2.4, 1.6)
                c.lit(m, ["l", "g", "G"], "o", light=(-.4, -1))
            if i <= 5:
                c.lit(tear(c, x0 + 6, y0 - 1, 6, 3.2, 30), ["l", "g"], "o")
        if 1 <= i <= 4:                                       # splinters where it went through
            for q in range(5):
                a = rng.uniform(0, TAU)
                d = 5 + (i - 1) * 3.5
                c.bit(42 + d * math.cos(a), 40 + d * .8 * math.sin(a), "p", "t", 2 if q % 2 else 1)
        if i == 7:
            for q in range(3):
                c.bit(x0 - 2 + q * 4, y0 - 1 - q % 2 * 2, "t", "D", 2)
        F.append(c)
    save("thorn_jab", "Thorn Strike: one great thorn drives up at a slant through where the target stands, on a coil of vine (Fable)", THORN, F)


DEW = {"o": "0a3410", "d": "1c8a2c", "g": "34c844", "l": "90f070", "w": "ffffff", "b": "8ad8f0", "B": "3a8ab8"}


def dew_cross():
    """Dewfall (a heal, small): two drops of dew slide down onto the shoulders, and where they meet at the chest the
    health sign opens as a small green cross with a wet white glint, then beads away."""
    F, x, y = [], 42, 39
    for i in range(7):
        c = C()
        if i <= 2:                                            # the two drops coming in
            for s in (-1, 1):
                dx, dy = s * (9 - i * 4.5), -12 + i * 6
                m = tear(c, x + dx, y + dy - 4, 6, 3.6, 270)
                c.lit(m, ["w", "b", "B"], "o", light=(-.6, -1))
        if i >= 2 and i <= 5:
            s = [.6, 1.2, 1, .8][i - 2]
            m = plus(c, x, y - (i - 2) * 1.2, 5.4 * s, 1.9 * s)
            c.lit(m, ["l", "g", "g", "d"], "o", light=(-.6, -1))
            if i in (3, 4):
                c.flat(c.oval(x - 1.5, y - 2.5 - (i - 2) * 1.2, 1.2, 1.2) & m, "w")
        if 3 <= i:                                            # beads of dew thrown off and falling
            for q in range(4 if i < 6 else 2):
                a = TAU * q / 4 + .6
                d = 7 + (i - 3) * 2.5
                c.bit(x + d * math.cos(a), y + d * .7 * math.sin(a) + (i - 3) * 1.5, "b", "B", 2 if i < 5 else 1)
        F.append(c)
    save("dew_cross", "Dewfall: two drops of dew slide onto the shoulders and open as a small green health cross with a wet glint (Fable)", DEW, F)


ICE = {"o": "0c2440", "k": "2a5a9a", "b": "5aa0e0", "l": "a8dcff", "w": "ffffff"}


def hail_shards():
    """Hailshards: three long shards of ice stab down into the target from three sides, one after another, each
    standing a moment and bursting into chips as the next lands."""
    F, x, y = [], 42, 44
    shards = [(-38, 0), (30, 1.4), (-4, 2.8)]                  # the slant it comes in at, and when
    for i in range(10):
        c, rng = C(), random.Random(11)
        for deg, late in shards:
            a = i - late
            if a < 0:
                continue
            ang = math.radians(deg)
            ux, uy = math.sin(ang), -math.cos(ang)            # from the point back up the shard
            if a < 3:
                L = [20, 17, 17][int(a)]
                back = [6, 0, 0][int(a)]                      # still arriving in its first frame
                px, py = x + ux * back, y + uy * back
                bx, by = px + ux * L, py + uy * L
                nx, ny = -uy, ux
                m = c.poly([(px, py), (bx + nx * 3, by + ny * 3), (bx + ux * 3, by + uy * 3), (bx - nx * 3, by - ny * 3)])
                c.line(m, "o"); c.flat(m, "b")
                c.flat(c.poly([(px, py), (bx - nx * 3, by - ny * 3), (bx + ux * 3, by + uy * 3), (bx, by)]) & m, "l")
                c.flat(c.stroke([(px + ux * 2, py + uy * 2), (bx, by)], 1, 1) & m, "w")
                if int(a) == 1:                               # the strike: a white burst at the point
                    c.lit(c.star(px, py, 6, 2, 6, 15), ["w", "l"], "k")
            elif a < 5.5 and i < 9:                           # it bursts into chips
                d = 5 + (a - 3) * 5
                for q in range(6):
                    t = TAU * q / 6 + deg
                    cx2, cy2 = x + ux * 8 + d * math.cos(t), y + uy * 8 + d * .8 * math.sin(t) + (a - 3) * 2
                    c.lit(c.poly([(cx2 - 2, cy2), (cx2, cy2 - 2.6), (cx2 + 2, cy2 + .4), (cx2, cy2 + 2)]), ["w", "l", "b"], "o")
        if i == 9:
            for q in range(4):
                c.bit(x - 8 + q * 5, y + 8 + q % 2 * 2, "l", "b", 2)
        F.append(c)
    save("hail_shards", "Hailshards: three long shards of ice stab into the target from three sides, one after another, and burst into chips (Fable)", ICE, F)


KNOCK = {"o": "101418", "d": "5a3c22", "t": "a8743c", "k": "56606c", "s": "a4b0bc", "w": "f4f8fc", "m": "6cc47c", "l": "b8f0c0"}


def recoil_bolt():
    """What Recoil Shot fires (Jay on the first sample: "looks like its using a flaming arrow that already exists in
    tibia ... if the red arrow is the recoil shot then it needs to be swapped to something else"; it was the stock
    burst arrow). Our own: a short heavy knocking bolt with a blunt steel head like a hammer's face, thick wood, and
    two streaks of the same driven green air its hit throws. Every direction drawn, none a turned copy."""
    dirs = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}
    frames = []
    for name, deg in dirs.items():
        c = C()
        cx, cy = 47.5, 47.5
        if deg is None:                                       # seen end on: the hammer face alone
            c.lit(c.oval(cx, cy, 4.2, 4.2), ["w", "s", "k"], "o", light=(-.6, -1))
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        for side, back, L in ((4.2, -2, 9), (-4.2, -4, 8)):   # the driven air beside it
            m = c.stroke([P(back, side), P(back - L, side)], 1.6, .6)
            c.lit(m, ["l", "m"], None)
        shaft = c.stroke([P(-11), P(4)], 2.6, 2.6)            # thick wood
        c.lit(shaft, ["t", "d"], "o", light=(-.5, -1))
        fl = c.poly([P(-12, 0), P(-9, 3.4), P(-6, 0), P(-9, -3.4)])   # stub fletching
        c.lit(fl, ["l", "m"], "o", light=(-.5, -1))
        head = c.poly([P(3, 3.6), P(9, 4.4), P(10.5, 0), P(9, -4.4), P(3, -3.6)])   # the blunt steel head
        c.lit(head, ["w", "s", "k"], "o", light=(-.5, -1))
        c.flat(c.stroke([P(9.6, 2.6), P(9.6, -2.6)], .8, .8) & head, "w")           # its bright face
        frames.append(c)
    save("recoil_bolt", "what Recoil Shot fires: a short heavy knocking bolt with a blunt steel head, two streaks of driven air beside it (Fable)",
         KNOCK, frames, mark="missile " + " ".join(dirs))


ALL = {f.__name__: f for f in (shield_slam, second_breath, field_bandage, cinder_pop, mend_spark, hail_shards, dew_cross, recoil_bolt)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
