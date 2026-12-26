"""The next samples for the Ranger and the Arcanist (Fable, 2026-12-26), after Jay approved Double Nock and Sundering
Bolt: the Ranger's next four by level that need a look of their own (Recoil Shot 11, Snare 14, Scatter Shot 16,
Tracker's Mark 22) and the Arcanist's two named ones (Heart of Cinders, Eye of the Tempest).

  python art/effects/hand/layin/fable_ra.py [name ...]
A figure on the struck tile has its middle near (42, 40), its feet near (42, 54); the tile's own middle is (48, 46).
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear

TAU = math.tau
WIND = {"o": "12301c", "k": "2e7a44", "m": "6cc47c", "l": "b8f0c0", "w": "ffffff"}


def recoil_blast():
    """Recoil Shot: the arrow lands like a hammer. A hard white knock, then tongues of driven air thrown outward
    with grit, the way the monster is thrown."""
    F, x, y = [], 43, 42
    for i in range(7):
        c, rng = C(), random.Random(3)
        if i == 0:
            c.lit(c.star(x, y, 7, 2.6, 4, 0), ["w", "w", "l"], "k")
        if i == 1:
            c.lit(c.star(x, y, 12, 4, 8, 22, wob=(0, .35, 0, .3, 0, .4, 0, .3)), ["w", "w", "l", "m"], "k")
        if 1 <= i <= 5:
            d = [0, 8, 13, 17, 20, 22][i]
            for q in range(6):                               # six tongues of air, each a comma leaning the way it goes
                a = 30 + q * 60 + rng.uniform(-10, 10)
                px, py = x + d * math.cos(math.radians(a)), y - d * .85 * math.sin(math.radians(a))
                L = [0, 9, 11, 10, 8, 5][i]
                if i == 5 and q % 2:
                    continue
                m = tear(c, px, py, L, L * .5, a + 180 + 35)
                c.lit(m, ["w", "l", "l", "m"], "k", light=(-.6, -1))
            for q in range(5):                               # grit
                a = rng.uniform(0, TAU)
                c.bit(x + (d + 3) * math.cos(a), y + (d + 3) * .8 * math.sin(a), "l", "m", 2)
        if i == 6:
            for q in range(4):
                a = TAU * q / 4 + .5
                c.bit(x + 23 * math.cos(a), y + 19 * math.sin(a), "m", "k", 2)
        F.append(c)
    save("recoil_blast", "Recoil Shot: a hard white knock and tongues of driven air thrown outward (Fable)", WIND, F)


ROPE = {"o": "2a1c0c", "d": "6a4a22", "t": "b08a4a", "p": "e8d090", "k": "50545c", "h": "a0a8b4"}


def loop(c, x, y, rx, ry, w=2.2):
    """a rope ring seen from above and in front: an outlined band with a lit top edge and twist marks"""
    outer, inner = c.oval(x, y, rx, ry), c.oval(x, y, max(.5, rx - w), max(.5, ry - w))
    m = outer & ~inner
    c.line(m, "o"); c.flat(m, "t")
    up = np.zeros_like(m); up[1:] = m[:-1]
    c.flat(m & ~up, "p")
    ys, xs = m.nonzero()
    for x_, y_ in zip(xs, ys):
        if (x_ + y_) % 4 == 0 and c.g[y_, x_] == "t":
            c.g[y_, x_] = "d"
    return m


def snare_noose():
    """Snare: a rope noose lying on the ground jerks shut round the legs, pulled by a line to a stake, holds, frays."""
    F, x, y = [], 43, 53
    for i in range(10):
        c, rng = C(), random.Random(7)
        shut = [0, .45, 1, 1.15, 1, 1, 1, 1, .9, 0][i]
        rx, ry = 15 - 9 * min(1, shut), 7 - 4 * min(1, shut)
        if i <= 8:
            sx, sy = 58, 58                                  # the stake, and the line from it to the knot
            if i:
                m = c.stroke([(sx, sy - 2), (x + rx - 1, y + 1)], 1.6, 1.6)
                c.line(m, "o"); c.flat(m, "t")
                c.lit(c.poly([(sx - 2, sy - 8), (sx + 2, sy - 8), (sx + 1.5, sy + 2), (sx - .5, sy + 4)]), ["h", "k"], "o")
            loop(c, x, y - (2 if shut > 1 else 0), rx * (1 if i else .6), ry * (1 if i else .6))
            c.lit(c.oval(x + rx - 1, y + 1, 2.4, 2.2), ["p", "t", "d"], "o")      # the knot
            if i in (2, 3):                                  # it bites: dust jumps at the feet
                for q in range(5):
                    c.bit(x - 9 + q * 4.5 + rng.uniform(-1, 1), y - 6 - rng.uniform(0, 4) * (4 - i), "p", "t", 2)
            if i == 2:
                c.lit(c.star(x + rx - 1, y + 1, 5, 1.8, 4, 0), ["p", "p"], "o")
        if i == 8:                                           # strands spring loose
            for q in range(3):
                a = [200, 250, 310][q]
                m = c.stroke([(x, y), (x + 8 * math.cos(math.radians(a)), y - 6 * math.sin(math.radians(a)))], 1.4, 1.2)
                c.line(m, "o"); c.flat(m, "p")
        if i == 9:
            for q in range(5):
                c.bit(x - 8 + q * 4, y + rng.uniform(-3, 3), "t", "d", 2)
        F.append(c)
    save("snare_noose", "Snare: a rope noose jerks shut round the legs on a line to a stake, holds, and frays (Fable)", ROPE, F)


ARROW = {"o": "14140c", "n": "5a3c1c", "t": "e8d8a8", "g": "2e7a2a", "l": "7cc850", "w": "f4f8ff", "d": "8a7448", "p": "d8c89c"}


def scatter_stick(name, seed):
    """Scatter Shot, on each tile: short arrows come down at a slant and stand in the ground, shivering, a spit of
    earth where each lands. Two arrangements so neighbouring tiles differ."""
    rng0 = random.Random(seed)
    arrows = [(rng0.uniform(37, 58), rng0.uniform(44, 58), rng0.uniform(-10, 14), k * .9) for k in range(3 if seed % 2 else 2)]
    F = []
    for i in range(8):
        c, rng = C(), random.Random(seed + 5)
        for gx, gy, lean, late in sorted(arrows, key=lambda a: a[1]):
            a = i - late
            if a < 0:
                continue
            L = 13
            shake = [0, 1.5, -1.2, .6, 0, 0, 0, 0][min(7, int(a))]
            tx, ty = gx - 5 - lean * .3 + shake, gy - L                    # the tail, up and a little back
            if a < 4.2:
                m = c.stroke([(tx, ty), (gx, gy)], 1.3, 1.3)
                c.line(m, "o"); c.flat(m, "t")
                ang = math.degrees(math.atan2(-(gy - ty), gx - tx))
                for s in (-1, 1):
                    c.lit(tear(c, tx + (gx - tx) * .1, ty + (gy - ty) * .1, 4.4, 2.2, ang + 180 + s * 30), ["l", "g"], "o")
                if a < 2:                                                  # the spit of earth
                    for q in range(3):
                        c.bit(gx - 3 + q * 3 + rng.uniform(-1, 1), gy - 1 - (2 - a) * rng.uniform(1, 3), "p", "d", 2)
                if a < 1:
                    c.lit(c.star(gx, gy, 4.2, 1.6, 4, 0), ["w", "p"], "o")
            elif a < 5.2:                                                  # it falls over and is gone
                m = c.stroke([(gx - 9, gy - 3), (gx, gy)], 1.3, 1.3)
                c.line(m, "o"); c.flat(m, "t")
            elif late == 0:
                c.bit(gx - 2, gy - 1, "t", "n", 2)
        F.append(c)
    save(name, "Scatter Shot on each tile: short arrows stand in the ground and shiver (Fable)", ARROW, F)


MARK = {"o": "14140c", "t": "e8d8a8", "h": "8a94a8", "D": "6a0c14", "r": "d0242c", "p": "ff7a5c", "w": "fff0e0"}


def mark_ribbon():
    """Tracker's Mark: a marking arrow with a long red ribbon drops in above the quarry; the ribbon streams and snaps
    in the wind so the pack can see it, then tears away."""
    F, x, y = [], 31, 44                                                   # the arrow stands in the ground beside the quarry
    for i in range(9):
        c, rng = C(), random.Random(2)
        drop = [-10, -3, 0, 0, 0, 0, 0, 0, 0][i]
        if i <= 6:
            m = c.stroke([(x + 4, y - 11 + drop), (x, y + 4 + drop)], 1.3, 1.3)        # the shaft
            c.line(m, "o"); c.flat(m, "t")
            c.lit(c.poly([(x - 2, y + 3 + drop), (x + 2, y + 3 + drop), (x - .5, y + 8 + drop)]), ["w", "h"], "o")
        if 1 <= i <= 7:                                                    # the ribbon: a wave running along it
            n = [0, 3, 6, 8, 9, 9, 9, 7][i]
            ph = i * 1.3
            top = [(x + 3.5 - k * 2.6, y - 9 + drop + 1.8 * math.sin(ph + k * .9) - k * .3 + (0 if i < 7 else -4 - k)) for k in range(n)]
            if len(top) >= 2:
                m = c.stroke(top, 2.6, 1.6)
                c.line(m, "D"); c.flat(m, "r")
                up = np.zeros_like(m); up[1:] = m[:-1]
                c.flat(m & ~up, "p")
        if i == 2:                                                         # it bites in: a small red knock
            c.lit(c.star(x, y + 6, 5, 1.8, 4, 45), ["w", "p", "r"], "D")
        if i == 8:
            for k in range(4):
                c.bit(x - 2 - k * 5 + rng.uniform(-1, 1), y - 14 - k * 1.5, "r", "D", 2)
        F.append(c)
    save("mark_ribbon", "Tracker's Mark: a marking arrow with a long red ribbon that streams over the quarry (Fable)", MARK, F)


# ------------------------------------------------------------------------------------------------ Heart of Cinders
FIRE = {"K": "1a0c08", "c": "3c2018", "d": "7a1408", "r": "d83410", "a": "f88a18", "y": "ffd848", "w": "fff8d0"}


def coal(c, x, y, R, glow, crack):
    """a lump of black coal: angular, a dull top light, red-hot cracks that widen as it beats"""
    pts = [(x + R * (.85 + .2 * math.sin(q * 2.4)) * math.cos(TAU * q / 9), y + R * .9 * (.85 + .2 * math.cos(q * 1.7)) * math.sin(TAU * q / 9)) for q in range(9)]
    m = c.poly(pts)
    c.lit(m, ["c", "c", "K", "K"], "K", light=(-.6, -1))
    for pts2 in ([(-.6, -.5), (-.1, -.1), (-.3, .5)], [(-.1, -.1), (.5, .1), (.3, .7)], [(.1, -.7), (.2, -.2)], [(.5, .1), (.8, -.3)]):
        cr = c.stroke([(x + R * px, y + R * py) for px, py in pts2], crack, max(1, crack * .7)) & m
        c.flat(cr, ["d", "r", "a", "y"][min(3, glow)])
        if glow >= 2:
            c.flat(c.stroke([(x + R * px, y + R * py) for px, py in pts2], 1, 1) & m, ["a", "y", "w"][min(2, glow - 2)])
    return m


def cinder_heart():
    """Heart of Cinders, over the target for the two seconds it takes: a black coal that beats, each beat hotter,
    cracks spreading, embers lifting off it."""
    F, x, y = [], 43, 36
    beat = [0, 1, 0, 0, 1, 2, 1, 0, 2, 3, 2, 1, 3, 4]                      # how hard it is glowing, frame by frame
    for i in range(14):
        c, rng = C(), random.Random(i // 2)
        b = beat[i]
        R = 8.5 + i * .25 + (1.6 if b >= 2 and beat[i - 1] < b else 0)
        if b >= 3:                                                         # the heat round it: short tongues
            for q in range(7):
                a = TAU * q / 7 + i
                c.lit(tear(c, x + (R + 1) * math.cos(a), y + (R + 1) * .9 * math.sin(a) - 1, 5 + b, 3.4, 90 + math.degrees(-a) * .3), ["y", "a", "r"], "d")
        coal(c, x, y, R, b, 1.2 + b * .5)
        for q in range(1 + b):                                             # embers lifting
            c.bit(x + rng.uniform(-R, R), y - R - 2 - rng.uniform(0, 7), "y" if q % 2 else "a", "r", 2)
        F.append(c)
    save("cinder_heart", "Heart of Cinders over the target while it charges: a black coal that beats, hotter each time (Fable)", FIRE, F, mark="part")


def flame(c, x, y, h, w, lean=0.0, ramp=("w", "y", "y", "a", "a", "r")):
    """one tongue of fire the way Tibia paints it: a fat base, a licking tip, pale inside, red at the edge"""
    pts = [(x - w, y), (x - w * .9, y - h * .35), (x - w * .35 + lean * h * .5, y - h * .7), (x + lean * h, y - h),
           (x + w * .5 + lean * h * .5, y - h * .62), (x + w, y - h * .3), (x + w * .8, y)]
    m = c.poly(pts)
    c.line(m, "d"); c.flat(m, "r")
    for k, (s, ch) in enumerate(((.78, "a"), (.55, "y"), (.3, "w"))):
        inner = c.poly([(x + (px - x) * s, y - 1 + (py - y) * s) for px, py in pts])
        c.flat(inner & m, ch)
    return m


def cinder_burst():
    """Heart of Cinders when it goes off: the coal splits and fire stands up out of it in fat tongues, then falls
    to embers and a little ash."""
    F, x, y = [], 43, 50
    for i in range(10):
        c, rng = C(), random.Random(9)
        if i == 0:
            coal(c, x, y - 14, 12, 4, 3.4)
            c.lit(c.star(x, y - 14, 9, 3.4, 6, 10), ["w", "y", "a"], None)
        if 1 <= i <= 6:
            H = [0, 22, 34, 40, 36, 26, 14][i]
            W = [0, 9, 11, 12, 11, 9, 6][i]
            sway = math.sin(i * 1.9) * .12
            for dx, k, s in sorted(((-13, .62, -1), (13, .58, 1), (-6, .85, -1), (7, .8, 1), (0, 1, 0)), key=lambda t: t[1]):
                if i >= 6 and k < .8:
                    continue
                flame(c, x + dx, y + (2 if k < 1 else 4), H * k, W * (.55 + .45 * k), lean=sway + s * .1)
            if i <= 2:                                                     # pieces of the coal thrown out
                for q in range(5):
                    a = TAU * q / 5 + .6
                    d = 10 + i * 6
                    px, py = x + d * math.cos(a), y - 14 + d * .8 * math.sin(a)
                    c.lit(c.poly([(px - 2.6, py), (px, py - 2.6), (px + 2.6, py - .4), (px + .4, py + 2.4)]), ["c", "K"], "K")
            for q in range(4):
                c.bit(x + rng.uniform(-16, 16), y - H - rng.uniform(0, 6), "y", "a", 2)
        if i >= 6:                                                         # embers drifting up, ash lying
            k = i - 6
            for q in range(7 - k * 2):
                c.bit(x + rng.uniform(-15, 15), y - 6 - rng.uniform(0, 24) - k * 4, "a" if q % 2 else "y", "r", 2)
            for q in range(3 - min(2, k)):
                c.bit(x - 8 + q * 8, y + 5, "c", "K", 3 if k < 2 else 2)
        F.append(c)
    save("cinder_burst", "Heart of Cinders going off: the coal splits and fire stands up in fat tongues (Fable)", FIRE, F)


# ------------------------------------------------------------------------------------------------ Eye of the Tempest
STORM = {"o": "120a26", "k": "32205c", "m": "5c44a0", "l": "9a86d8", "p": "d8ccff", "w": "ffffff", "y": "fff0a0"}


def eye_frame(i):
    """128 x 128; the target tile is the second across and down, its middle at (48, 48); the storm covers the 3 x 3
    round it."""
    c, rng = C(128), random.Random(31)
    cx, cy = 48, 46
    grow = [.35, .6, .85, 1, 1, 1, 1, 1, .8, .45][i]
    turn = i * 26
    clouds = []
    for q in range(16):                                                    # one wheeling wall of cloud round the eye
        a = math.radians(turn + q * 360 / 16 + rng.uniform(-6, 6))
        r = (29 + rng.uniform(-4, 5)) * (.55 + .45 * grow)
        clouds.append((cx + r * math.cos(a), cy + r * .8 * math.sin(a), rng.uniform(8, 12) * grow))
    wall = np.zeros((128, 128), bool)
    for x, y, s in clouds:
        wall |= c.oval(x, y, s * 1.25, s * .8)
    c.line(wall, "o"); c.flat(wall, "k")
    for x, y, s in sorted(clouds, key=lambda t: t[1]):                     # each lump's lit crown, no outline between them
        c.flat(c.oval(x - s * .15, y - s * .25, s * .95, s * .5) & wall, "m")
    for k, (x, y, s) in enumerate(sorted(clouds, key=lambda t: t[1])):
        if k % 2 == 0:
            c.flat(c.oval(x - s * .3, y - s * .42, s * .5, s * .22) & wall, "l")
    if i >= 2:                                                             # the eye: a pale lens with a slit, opening
        op = [0, 0, .3, .6, .9, 1, 1, 1, .7, .3][i]
        m = c.poly([(cx - 13, cy), (cx - 6, cy - 6 * op), (cx + 6, cy - 6 * op), (cx + 13, cy), (cx + 6, cy + 6 * op), (cx - 6, cy + 6 * op)])
        c.lit(m, ["w", "p", "p", "l"], "k", light=(0, -1))
        if op > .5:
            c.flat(c.oval(cx, cy, 2.2, 5 * op) & m, "k")
            c.flat(c.oval(cx - .5, cy - 1.5, 1, 1.4) & m, "w")
    if i in (4, 6, 7):                                                     # charge crawling between the clouds
        for q in range(3):
            (x0, y0, _), (x1, y1, _) = clouds[(q * 4 + i) % 11], clouds[(q * 4 + i + 2) % 11]
            mx, my = (x0 + x1) / 2 + rng.uniform(-5, 5), (y0 + y1) / 2 + rng.uniform(-5, 5)
            m = c.stroke([(x0, y0), (mx, my), (x1, y1)], 1.6, 1.4)
            c.line(m, "m"); c.flat(m, "y" if q == 0 else "w")
    return c


def tempest_eye():
    frames = [eye_frame(i) for i in range(10)]
    for r in range(2):
        for q in range(2):
            F = []
            for f in frames:
                a = C()
                a.g[:, :] = f.g[r * 64:(r + 1) * 64, q * 64:(q + 1) * 64]
                if not (a.g != ".").any():
                    a.bit(8, 8, "l", "m", 2)
                F.append(a)
            save(f"tempest_eye_{r}{q}", f"Eye of the Tempest, the storm's eye over the target area, cut in four: row {r}, column {q} (Fable)", STORM, F, mark="part")


ALL = {"recoil_blast": recoil_blast, "snare_noose": snare_noose, "scatter_stick_a": lambda: scatter_stick("scatter_stick_a", 1),
       "scatter_stick_b": lambda: scatter_stick("scatter_stick_b", 2), "mark_ribbon": mark_ribbon, "cinder_heart": cinder_heart,
       "cinder_burst": cinder_burst, "tempest_eye": tempest_eye}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
