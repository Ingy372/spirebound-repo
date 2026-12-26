"""The five samples Jay sent back on 2026-12-26 (afternoon), drawn again by Fable. His words:

  Thornfield        "better but still weak. make it look sharper (literally more pointy)"
  Bramble Patch     "try your recommendation. im not a fan of how this looks currently."  (no tile may repeat its neighbour)
  Heart of Cinders  "let it build to the point it explodes and give it a bit more of a pop for the explosion."
  Eye of the Tempest "use tibias natural storm cloud for spells, make the lighting all match the same color from that
                    storm cloud"  (the cloud is the client's own effect, by number; only our lightning is drawn here)
  Mass Mend         "it should at least do something health related. a big green health mark pops up or something
                    along those lines."
  the rod's shot    "this can still be misread as an arrow. lets make it like a poison cloud or something that is not
                    arrow like."

  python art/effects/hand/layin/fable_redo.py [name ...]
A figure on the struck tile has its middle near (42, 40), its feet near (42, 54); the tile itself is x and y 32 to 63.
"""
import math
import random
import sys

import numpy as np

from kit import C, save
from fable_mystic import tear
from fable_ra import FIRE, coal, flame
from fable_f1 import missile

TAU = math.tau


# ------------------------------------------------------------------------------------------------ Thornfield
NEEDLE = {"o": "1a0c0a", "D": "7a1c1c", "r": "c8483c", "t": "a87a50", "p": "eadcc0", "w": "ffffff",
          "G": "1e4a1a", "g": "3c8a2c", "l": "8cd050"}


def needle(c, x, y, deg, L, w=3.4, glint=0):
    """one needle thorn out of (x, y), deg from straight up (plus leans right): dead straight, a hard point, pale on
    its lit side, red at the root, a white tip; glint 1 a small cross on the point, 2 a big one"""
    a = math.radians(deg)
    dx, dy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    tip = (x + dx * L, y + dy * L)
    left, right = (x - px * w / 2, y - py * w / 2), (x + px * w / 2, y + py * w / 2)
    m = c.poly([left, right, tip])
    c.line(m, "o")
    c.flat(m, "t")
    c.flat(c.poly([left, (x, y), tip]) & m, "p")
    root = c.oval(x, y, L * .3)
    c.flat(c.poly([left, (x, y), tip]) & m & root, "r")
    c.flat(c.poly([(x, y), right, tip]) & m & root, "D")
    for k in range(int(L * .22) + 1):                          # the last fifth is white, and the point is one pixel
        qx, qy = int(round(tip[0] - dx * k)), int(round(tip[1] - dy * k))
        if 0 <= qx < 64 and 0 <= qy < 64:
            if c.g[qy, qx] == ".":
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= qx + ex < 64 and 0 <= qy + ey < 64 and c.g[qy + ey, qx + ex] == ".":
                        c.g[qy + ey, qx + ex] = "o"
            c.g[qy, qx] = "w"
    if glint:
        tx, ty = int(round(tip[0])), int(round(tip[1]))
        for k in range(1, 2 + glint):
            for ex, ey in ((k, 0), (-k, 0), (0, k), (0, -k)):
                if 0 <= tx + ex < 64 and 0 <= ty + ey < 64:
                    c.g[ty + ey, tx + ex] = "w" if k < 1 + glint else "p"
    return m


def needle_thorns(name, seed):
    """Thornfield, on each tile: a knot of green vine breaks the ground and long needle thorns stab out of it in a fan,
    each with a barb, white at the point, red at the root. They stay right of x 22 and below y 24, so a thorn on the
    tile beside or below the Mystic never crosses the figure."""
    rng0 = random.Random(seed)
    fan = [(-30, 25), (-13, 31), (3, 27), (18, 32), (35, 22)] if seed % 2 else [(-36, 21), (-20, 30), (-4, 33), (11, 25), (27, 29)]
    fan = [(d + rng0.uniform(-3, 3), L) for d, L in fan]
    x0, y0 = (46, 58) if seed % 2 else (48, 58)
    order = [2, 0, 4, 1, 3]                                    # which needle comes up first
    F = []
    for i in range(9):
        c, rng = C(), random.Random(seed * 5)
        grow = [.3, 1.1, 1, 1, 1, 1, .62, .28, 0][i]
        for rank, k in enumerate(order[::-1]):
            d, L = fan[k]
            late = .12 * (4 - rank)
            g = max(0, grow - (late if i == 0 else 0))
            if g <= .1:
                continue
            bx = x0 + (k - 2) * 2.2
            if L * g > 12:                                     # a barb a third of the way up, on the outer side
                s = 1 if d > 0 else -1
                needle(c, bx + math.sin(math.radians(d)) * L * g * .38, y0 - math.cos(math.radians(d)) * L * g * .38, d + s * 38, 7 * g, 2.2)
            needle(c, bx, y0, d, L * g, glint=2 if i == 1 else (1 if 2 <= i <= 5 and (i + k) % 3 == 0 else 0))
        if 0 < grow:                                           # the vine knot they come out of, and two leaves
            m = c.oval(x0, y0 + 1, 7.5 * min(1, grow + .3), 3)
            c.lit(m, ["l", "g", "g", "G"], "o", light=(-.5, -1))
            if 1 <= i <= 6:
                c.lit(tear(c, x0 - 6, y0 + 1, 6, 3.2, 160), ["l", "g"], "o")
                c.lit(tear(c, x0 + 6, y0 + 1, 6, 3.2, 20), ["g", "G"], "o")
        if i <= 2 or i == 8:                                   # earth thrown where it breaks out
            for q in range(4):
                c.bit(x0 - 9 + q * 6 + rng.uniform(-1, 1), y0 - (0 if i == 8 else (3 - i) * rng.uniform(1, 3)), "t", "D", 2)
        F.append(c)
    save(name, "Thornfield on each tile: long needle thorns stab out of a knot of green vine, white points, red roots (Fable)", NEEDLE, F)


# ------------------------------------------------------------------------------------------------ Bramble Patch
BRIAR = {"o": "140c08", "k": "3c2414", "b": "6a4424", "t": "a07840", "D": "7a1018", "r": "d42c30",
         "g": "3c7a2a", "l": "84c84c", "w": "f4ecd0"}
CANES = {                                                        # three thickets; each cane a line of points, root first
    "briar_a": [[(34, 60), (38, 51), (46, 45), (54, 47), (60, 53), (62, 60)], [(47, 61), (45, 54), (40, 50)]],
    "briar_b": [[(35, 59), (42, 53), (50, 46), (58, 44)], [(62, 60), (56, 54), (47, 50), (39, 47)], [(49, 61), (51, 55)]],
    "briar_c": [[(38, 61), (36, 54), (41, 48), (49, 47), (54, 52), (51, 57), (45, 56), (44, 52)], [(58, 61), (60, 54), (57, 47)]],
}
HIPS = {"briar_a": [(42, 50), (52, 49), (59, 55)], "briar_b": [(46, 52), (56, 47), (41, 50)], "briar_c": [(39, 51), (53, 50), (59, 50)]}


def briar(name):
    """Bramble Patch, on each tile, for as long as the patch lasts: a low thicket of briar that never stops moving. A
    loop of one second (the game shows it once a second), so nothing grows or sinks in it. Three thickets, laid so
    that no tile has the same one beside it. Low: the feet tangle, the body stays in view."""
    F = []
    ph = {"briar_a": 0, "briar_b": 2.1, "briar_c": 4.2}[name]
    for i in range(10):
        c = C()
        sw = math.sin(TAU * i / 10 + ph)
        sw2 = math.sin(TAU * i / 10 + ph + 1.3)
        for q, cane in enumerate(CANES[name]):
            n = len(cane) - 1
            pts = []
            for k, (x, y) in enumerate(cane):                  # the root stands still, the far end sways most
                f = (k / n) if q or name != "briar_a" else math.sin(math.pi * k / n)
                pts.append((x + (sw if q % 2 == 0 else -sw2) * 1.6 * f, y + (sw2 if q % 2 == 0 else sw) * .8 * f))
            fine = []
            for a, b in zip(pts, pts[1:]):
                fine += [(a[0] + (b[0] - a[0]) * t / 4, a[1] + (b[1] - a[1]) * t / 4) for t in range(4)]
            fine.append(pts[-1])
            m = c.stroke(fine, 3.0, 1.6)
            c.lit(m, ["t", "b", "b", "k"], "o", light=(-.4, -1))
            for k in range(2, len(fine) - 1, 3):               # hooked thorns, alternate sides, pale points
                (px, py), (qx, qy) = fine[k], fine[k + 1]
                L = math.hypot(qx - px, qy - py) or 1
                nx, ny = -(qy - py) / L, (qx - px) / L
                s = 1 if (k // 3) % 2 else -1
                if ny * s > .3:                                # never a thorn pointing down into the ground
                    s = -s
                tx, ty = px + nx * s * 4 + (qx - px) / L * 1.5, py + ny * s * 4 + (qy - py) / L * 1.5
                th = c.poly([(px - (qx - px) / L * 1.3, py - (qy - py) / L * 1.3), (px + (qx - px) / L * 1.3, py + (qy - py) / L * 1.3), (tx, ty)])
                c.lit(th, ["w", "t"], "o")
                if 0 <= int(round(ty)) < 64 and 0 <= int(round(tx)) < 64:
                    c.g[int(round(ty)), int(round(tx))] = "w"
            ex, ey = fine[-1]                                  # a leaf pair at the growing end
            c.lit(tear(c, ex, ey, 6, 3.4, 70 + sw * 25 + q * 40), ["l", "g", "g"], "o")
            c.lit(tear(c, ex, ey, 5, 3, 150 + sw2 * 25 + q * 40), ["g", "k"], "o")
        for q, (x, y) in enumerate(HIPS[name]):                # red hips hanging, bobbing a pixel
            yy = y + (1 if (i + q * 3) % 10 < 5 else 0)
            c.lit(c.oval(x, yy + 2.5, 1.9, 2.1), ["r", "r", "D"], "o", light=(-.6, -1))
            c.g[int(yy) + 2, int(x) - 1] = "w"
            c.g[int(yy), int(x)] = "g"
        F.append(c)
    save(name, "Bramble Patch on each tile, a loop of one second: a low thicket of briar, pale hooked thorns, red hips, never still (Fable)", BRIAR, F, mark="loop")


# ------------------------------------------------------------------------------------------------ Heart of Cinders
FIRE2 = dict(FIRE, s="6e6660", S="a09890")


def cinder_heart():
    """Heart of Cinders, on the target for the two seconds of the charge. It only ever builds: an ember the size of a
    fist swells into a great coal, each beat sooner and harder than the last, the cracks widening from dull red to
    white, heat standing off it, and in the last frames it shakes and light breaks out of it."""
    F, x, y = [], 43, 38
    glow = [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4]
    beat = {3, 6, 8, 10, 11, 12, 13}                                       # the beats come closer together
    for i in range(14):
        c, rng = C(), random.Random(i)
        p = i / 13
        R = 3.6 + 8.4 * p ** .85 + (1.4 if i in beat else 0)
        jx = (1 if i % 2 else -1) if i >= 10 else 0                        # it shakes at the end
        if i >= 11:                                                        # light breaking out behind it
            m = c.star(x + jx, y, R + 4 + (i - 11) * 2.5, R * .7, 9, i * 17)
            c.lit(m, ["w", "y", "a"] if i == 13 else ["y", "a", "r"], None)
        if glow[i] >= 2:                                                   # heat standing off it
            for q in range(5 + glow[i]):
                a = TAU * q / (5 + glow[i]) + i * .7
                c.lit(tear(c, x + jx + (R + .5) * math.cos(a), y + (R + .5) * .9 * math.sin(a), 3 + glow[i] * 1.6, 3, 90 + math.degrees(-a) * .25), ["y", "a", "r"], "d")
        coal(c, x + jx, y, R, min(4, glow[i] + (1 if i in beat and i >= 8 else 0)), 1 + 2.6 * p)
        if i == 13:                                                        # the heart of it gone white
            c.core(c.oval(x + jx, y, R * .45), ["w", "w", "y"], None)
        for q in range(1 + glow[i] * 2):                                   # embers lifting off
            c.bit(x + rng.uniform(-R - 2, R + 2), y - R - 1 - rng.uniform(0, 5 + glow[i] * 2), "y" if q % 2 else "a", "r", 2)
        F.append(c)
    save("cinder_heart", "Heart of Cinders on the target while it charges: an ember swells into a coal that beats faster and hotter until light breaks out of it (Fable)", FIRE2, F, mark="part")


def cinder_burst():
    """Heart of Cinders going off: a white flash, a ball of fire as wide as the picture allows, a ring thrown out with
    the pieces of the coal on trails of fire, then standing flame, smoke and embers."""
    F, x, y = [], 43, 38
    for i in range(11):
        c, rng = C(), random.Random(4)
        if i == 0:                                                         # the flash
            c.lit(c.star(x, y, 21, 8, 10, 9), ["w", "w", "y"], "y")
            c.flat(c.oval(x, y, 12), "w")
        if i == 1:                                                         # the ball
            c.lit(c.star(x, y, 21, 15, 14, 5), ["y", "a", "r"], "d")
            c.core(c.oval(x, y, 17), ["w", "w", "y", "y", "a", "r"], None)
        if i == 2:
            c.lit(c.star(x, y, 21, 17, 16, 20), ["a", "r", "r"], "d")
            c.core(c.oval(x, y, 19.5), ["w", "y", "y", "a", "a", "r"], None)
        if i in (3, 4):                                                    # the ring thrown out, hollow now
            out, inn = c.oval(x, y, 21), c.oval(x, y, 14 + (i - 3) * 3.5)
            band = out & ~inn
            c.line(band, "d")
            c.core(band, ["y", "a", "r", "r"] if i == 3 else ["a", "r", "d"], None, at=(x, y), power=3)
            if i == 4:                                                     # and breaking up
                for q in range(8):
                    a = TAU * q / 8 + .2
                    c.flat(c.oval(x + 19 * math.cos(a), y + 19 * math.sin(a), 3.2), ".")
        if 1 <= i <= 5:                                                    # pieces of the coal on trails of fire
            for q in range(7):
                a = TAU * q / 7 + .5
                d = min(19.5, 6 + i * 4.2)
                px, py = x + d * math.cos(a), y + d * math.sin(a)
                if i >= 2:
                    tr = c.stroke([(x + (d - 7) * math.cos(a), y + (d - 7) * math.sin(a)), (px, py)], 1.2, 3)
                    c.line(tr, "d"); c.flat(tr, "a" if i < 4 else "r")
                c.lit(c.poly([(px - 2.8, py), (px, py - 2.8), (px + 2.8, py - .4), (px + .4, py + 2.6)]), ["c", "K"], "K")
        if 3 <= i <= 7:                                                    # flame standing where it was
            H = [0, 0, 0, 22, 28, 26, 18, 10][i]
            W = [0, 0, 0, 8, 10, 9, 7, 5][i]
            sway = math.sin(i * 1.9) * .12
            for dx, k, s in ((-9, .6, -1), (9, .64, 1), (0, 1, 0)):
                if i >= 7 and k < 1:
                    continue
                flame(c, x + dx, y + 14, H * k, W * (.55 + .45 * k), lean=sway + s * .12)
        if i >= 4:                                                         # smoke rolling up off it
            k = i - 4
            for q in range(4 if k < 5 else 2):
                sx, sy = x - 12 + q * 8 + rng.uniform(-2, 2), y - 6 - k * 3.2 - (q % 2) * 5
                r = [3.5, 5, 6, 6, 5, 4, 3][k] * (1 if q % 3 else .8)
                c.lit(c.oval(sx, sy, r, r * .85), ["S", "s", "s", "s", "c"], None, light=(-.6, -1))
        if i >= 2:                                                         # embers
            for q in range(max(2, 9 - abs(i - 5) * 2)):
                a, d = rng.uniform(0, TAU), rng.uniform(6, 20)
                c.bit(x + d * math.cos(a), y + d * math.sin(a) * .9 + (i - 5) * 1.2, "y" if q % 2 else "a", "r", 2)
        if i >= 8:                                                         # ash left lying
            for q in range(3):
                c.bit(x - 8 + q * 8, y + 15, "c", "K", 3 if i < 10 else 2)
        F.append(c)
    save("cinder_burst", "Heart of Cinders going off: a white flash, a ball of fire, a ring thrown out with the coal's pieces, flame and smoke (Fable)", FIRE2, F)


# ------------------------------------------------------------------------------------------------ Eye of the Tempest
# The colours are the stock storm cloud's own (client effect 41, measured from its frames with fxview): white and
# pale cyan lightning, the blues that glow inside the cloud.
SKY = {"w": "ffffff", "c": "ccffff", "t": "42a8ce", "B": "6483df", "b": "3679bc", "k": "244a86"}


def tempest_bolt():
    """Eye of the Tempest, on each tile it strikes: a bolt out of the cloud above in the cloud's own colours, thin and
    forked the way the cloud's lightning is, a white burst where it lands and small arcs crawling over the ground."""
    rng0 = random.Random(12)
    path = [(33, 0)]
    for k in range(1, 8):
        path.append((33 + (47 - 33) * k / 8 + rng0.uniform(-5, 5), 54 * k / 8))
    path.append((47, 54))
    forks = [[path[3], (path[3][0] - 7, path[3][1] + 6), (path[3][0] - 6, path[3][1] + 13)],
             [path[5], (path[5][0] + 8, path[5][1] + 5), (path[5][0] + 7, path[5][1] + 11)]]
    F = []
    for i in range(7):
        c, rng = C(), random.Random(i + 3)
        gx, gy = 47, 54
        if i == 0:                                                         # the leader: one thin pale line
            c.flat(c.stroke(path, 1, 1), "c")
        if i in (1, 2, 3):
            wide = [0, 3.2, 4.0, 2.4][i]
            m = c.stroke(path, wide, wide * .8)
            c.line(m, "b"); c.flat(m, "c")
            c.flat(c.stroke(path, wide * .5, wide * .45), "w")
            for f in forks[: 2 if i == 2 else 1]:
                fm = c.stroke(f, 1.4, 1)
                c.line(fm, "B"); c.flat(fm, "w")
            R = [0, 8, 12, 7][i]                                           # where it lands
            st = c.star(gx, gy, R, R * .3, 8, 22)
            fl = np.zeros_like(st)
            ys, xs = np.nonzero(st)
            for yy, xx in zip(ys, xs):                                     # pressed flat onto the ground
                fy = int(round(gy + (yy - gy) * .6))
                if 0 <= fy < 64:
                    fl[fy, xx] = True
            c.line(fl, "B"); c.flat(fl, "c")
            c.flat(c.oval(gx, gy, R * .45, R * .3), "w")
        if i == 4:                                                         # the bolt breaking up
            for k in range(0, 8, 2):
                m = c.stroke([path[k], path[k + 1]], 1.2, 1)
                c.flat(m, "c" if k % 4 else "B")
        if 2 <= i <= 5:                                                    # arcs crawling over the ground
            for q in range(3 if i < 5 else 2):
                a = rng.uniform(0, TAU)
                d = 5 + (i - 2) * 3
                x0, y0 = gx + d * math.cos(a), gy + d * .5 * math.sin(a)
                m = c.stroke([(x0, y0), (x0 + rng.uniform(-4, 4), y0 - rng.uniform(1, 4)), (x0 + rng.uniform(-6, 6), y0 + rng.uniform(-1, 2))], 1, 1)
                c.line(m, "b" if i < 4 else "k"); c.flat(m, "w" if i < 4 else "c")
        if i >= 4:                                                         # blue sparks left, as under the cloud
            for q in range([0, 0, 0, 0, 7, 5, 3][i]):
                c.bit(gx + rng.uniform(-13, 13), gy + rng.uniform(-9, 6), "t" if q % 2 else "B", "b", 2 if q % 3 else 1)
        F.append(c)
    # Jay, 2026-12-26: "make the lightning last a little longer and its good to go." It strikes twice down the same
    # channel before it breaks up: nine frames of 80 ms (0.72 s) where there were seven of 70 (0.49 s).
    F = [F[k] for k in (0, 1, 2, 3, 2, 3, 4, 5, 6)]
    save("tempest_bolt", "Eye of the Tempest on each tile it strikes: a forked bolt in the storm cloud's own white, cyan and blue (Fable)", SKY, F)


# ------------------------------------------------------------------------------------------------ the rod
GAS = {"o": "0e2408", "D": "2a6a1a", "g": "4ea82c", "l": "9ae048", "p": "e4ffa8"}


def spore_puff():
    """What the Reedroot Rod shoots (fourth drawing; Jay on the third: "much better!! now refine it and make it look a
    little nicer."). The same round green cloud, better made: soft lobes round a full middle, a light crown and a dark
    underside whichever way it flies, and three loose spores left behind it. Every direction is drawn, none is a
    turned copy, so the light always falls from above; the lobes sit a step further round in each direction."""
    from fable_f1 import outline
    dirs = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}
    frames = []
    for name, deg in dirs.items():
        t = math.radians(deg or 0)
        ux, uy = (math.cos(t), -math.sin(t)) if deg is not None else (0, 0)   # the way it flies, on the picture
        cx, cy = 15.5 + ux * 2.5, 15.5 + uy * 2.5
        rim = []
        for k in range(6):                                     # six soft lobes round a full middle, a step round per direction
            a2 = t * .5 + math.tau * k / 6
            rim.append((cx + 4.5 * math.cos(a2), cy - 4.5 * math.sin(a2), 2.7 + .5 * (k % 2)))
        g = np.full((32, 32), ".", dtype="<U1")
        up = {"D": "g", "g": "l", "l": "p"}
        for yy in range(32):
            for xx in range(32):
                inside = math.hypot(xx - cx, yy - cy) <= 5.4
                lobe = [(lx, ly, r) for lx, ly, r in rim if math.hypot(xx - lx, yy - ly) <= r]
                if not inside and not lobe:
                    continue
                v = (yy - cy) / 7.5 + .25 * (xx - cx) / 7.5      # the light falls from above, whichever way it flies
                tone = "l" if v < -.3 else "g" if v < .3 else "D"
                if any((yy - ly) / r < -.35 for lx, ly, r in lobe) and tone != "l":
                    tone = up[tone]                            # each lobe's own lit crown
                if math.hypot(xx - (cx - 1.5), (yy - (cy - 3.2)) * 1.4) <= 2.0:
                    tone = "p"                                 # the crown of the whole cloud
                g[yy, xx] = tone
        for k, (back, side) in enumerate(((9.5, 1.5), (12.5, -2.0), (15.0, .8))):     # loose spores behind it
            sx, sy = cx - ux * back + (-uy) * side, cy - uy * back + ux * side
            ix, iy = int(round(sx)), int(round(sy))
            if 1 <= ix < 30 and 1 <= iy < 30 and deg is not None:
                g[iy, ix] = "l"
                if k == 0:
                    g[iy + 1, ix] = "g"; g[iy, ix + 1] = "g"; g[iy + 1, ix + 1] = "D"
        c = C()
        c.g[32:, 32:] = outline(g)
        frames.append(c)
    save("spore_puff", "what the Reedroot Rod shoots: a round cloud of green marsh gas in soft lobes, light on top, dark beneath, three spores behind it (Fable)",
         GAS, frames, mark="missile " + " ".join(dirs))


def spore_burst():
    """Where the rod's puff lands: it swells into a low green cloud over the target, breaks into lumps that drift up,
    and thins away. No drops, no splash: gas."""
    F, x, y = [], 43, 42
    rng0 = random.Random(6)
    lumps = [(rng0.uniform(0, TAU), rng0.uniform(.3, 1), rng0.uniform(.75, 1.2)) for _ in range(9)]
    for i in range(8):
        c, rng = C(), random.Random(2)
        spread = [2, 5, 7, 8.5, 10, 11, 12, 12.5][i]            # a small puff (Jay: "a small puff where it lands")
        size = [3.5, 5, 5.6, 5.2, 4.4, 3.6, 2.8, 2][i]
        keep = [9, 9, 9, 9, 7, 6, 4, 2][i]
        blobs = [(x + spread * d * math.cos(a), y + spread * d * .7 * math.sin(a) - max(0, i - 3) * 2.2, size * s) for a, d, s in lumps[:keep]]
        if i <= 3:
            blobs.append((x, y, size * 1.2))
        mass = np.zeros((64, 64), bool)
        for bx, by, s in blobs:
            mass |= c.oval(bx, by, s, s * .85)
        if i < 6:
            c.line(mass, "o")
        c.flat(mass, "D")
        for bx, by, s in blobs:                                # each lump's lit crown, no line between lumps
            c.flat(c.oval(bx - s * .15, by - s * .2, s * .78, s * .62) & mass, "g")
        for k, (bx, by, s) in enumerate(blobs):
            if i < 6 and s > 3:
                c.flat(c.oval(bx - s * .3, by - s * .38, s * .42, s * .3) & mass, "l")
                if i <= 2 and k % 2 == 0:
                    c.flat(c.oval(bx - s * .35, by - s * .45, 1, 1) & mass, "p")
        for q in range([0, 3, 4, 5, 5, 4, 3, 2][i]):            # motes lifting out of it
            c.bit(x + rng.uniform(-10, 10), y - 5 - rng.uniform(0, 8) - i * 1.5, "l", "g", 1 if q % 2 else 2)
        F.append(c)
    save("spore_burst", "where the Reedroot Rod's puff lands: a low green cloud swells, breaks into lumps and thins away (Fable)", GAS, F)


# ------------------------------------------------------------------------------------------------ Mass Mend
HEALTH = {"o": "0a3410", "d": "1c8a2c", "g": "34c844", "l": "90f070", "w": "f2ffd8", "y": "ffd848"}


def mend_cross():
    """Mass Mend, on each person healed (second drawing; Jay on the gold stitches: "it should at least do something
    health related. a big green health mark pops up or something along those lines."). A bold green cross pops up at
    the chest, swells past its size and settles, lifts a little and breaks into green sparks: half a second, one
    tile, the face and the name never under it for more than a frame or two. Two gold glints are all that is left of
    the stitches."""
    F, x = [], 42
    for i in range(6):
        c, rng = C(), random.Random(3)
        s = [.55, 1.18, 1, 1, .8, 0][i]                        # how big
        y = [41, 39, 38, 35, 31, 27][i]                        # it lifts
        if s:
            a, w = 7.5 * s, 2.7 * s                            # half an arm's length, half its width
            m = c.poly([(x - w, y - a), (x + w, y - a), (x + w, y - w), (x + a, y - w), (x + a, y + w), (x + w, y + w),
                        (x + w, y + a), (x - w, y + a), (x - w, y + w), (x - a, y + w), (x - a, y - w), (x - w, y - w)])
            c.lit(m, ["l", "g", "g", "g", "d"], "o", light=(-.6, -1))
            if i in (1, 2, 3):                                 # the pale core, a cross inside the cross
                c.flat((c.poly([(x - 1, y - a + 2), (x + 1, y - a + 2), (x + 1, y + a - 2), (x - 1, y + a - 2)])
                        | c.poly([(x - a + 2, y - 1), (x + a - 2, y - 1), (x + a - 2, y + 1), (x - a + 2, y + 1)])) & m, "w")
            if i == 1:                                         # the pop: four short rays off the corners
                for q in range(4):
                    ang = math.radians(45 + q * 90)
                    r = c.stroke([(x + 9 * math.cos(ang), y - 9 * math.sin(ang)), (x + 13 * math.cos(ang), y - 13 * math.sin(ang))], 1.6, 1)
                    c.line(r, "o"); c.flat(r, "l")
            if i in (2, 3):
                c.bit(x - a - 3, y - a + (i - 2) * 2, "y", "y", 1)
                c.bit(x + a + 2, y + 2 - (i - 2) * 3, "y", "y", 1)
        if i >= 3:                                             # it goes up in green sparks
            for q in range([0, 0, 0, 4, 9, 7][i]):
                c.bit(x + rng.uniform(-9, 9), y + rng.uniform(-9, 7) - (i - 3) * 2, "l" if q % 2 else "g", "d", 2 if q % 3 else 1)
        F.append(c)
    save("mend_cross", "Mass Mend on each person healed: a bold green health cross pops up at the chest, lifts and breaks into sparks (Fable)", HEALTH, F)


# ------------------------------------------------------------------------------------------------ Scatter Shot's ranks
# Scatter Shot's look was approved on 2026-12-26; these are its rank 2 and rank 3 in the same hand (the older rank
# pictures were brown arrows leaning the other way). They play over the approved arrows on every tile.
ARROW2 = {"o": "14140c", "n": "5a3c1c", "t": "e8d8a8", "g": "2e7a2a", "l": "7cc850", "w": "f4f8ff", "d": "8a7448", "p": "d8c89c", "y": "ffd040"}


def scatter_rank(name, spots, L, gold, about):
    F = []
    for i in range(9):
        c, rng = C(), random.Random(len(spots))
        for gx, gy, lean, late in sorted(spots, key=lambda a: a[1]):
            a = i - late
            if a < 0:
                continue
            shake = [0, 1.5, -1.2, .6, 0, 0, 0, 0, 0][min(8, int(a))]
            tx, ty = gx - 5 - lean * .3 + shake, gy - L
            if a < 4.2:
                m = c.stroke([(tx, ty), (gx, gy)], 1.3, 1.3)
                c.line(m, "o"); c.flat(m, "t")
                ang = math.degrees(math.atan2(-(gy - ty), gx - tx))
                for s in (-1, 1):
                    c.lit(tear(c, tx + (gx - tx) * .1, ty + (gy - ty) * .1, 4.4 + gold, 2.2 + gold * .4, ang + 180 + s * 30), ["y", "l"] if gold else ["l", "g"], "o")
                if a < 2:
                    for q in range(3):
                        c.bit(gx - 3 + q * 3 + rng.uniform(-1, 1), gy - 1 - (2 - a) * rng.uniform(1, 3), "p", "d", 2)
                if a < 1:
                    c.lit(c.star(gx, gy, 4.2 + gold * 2, 1.6, 4, 0), ["w", "y" if gold else "p"], "o")
            elif a < 5.2:
                m = c.stroke([(gx - 9, gy - 3), (gx, gy)], 1.3, 1.3)
                c.line(m, "o"); c.flat(m, "t")
        if i == 0:                                             # the ground jumps where the first of them is about to land
            c.bit(spots[0][0] - 1, spots[0][1] - 2, "p", "d", 2)
        if i >= 7:
            c.bit(spots[0][0] - 2, spots[0][1] - 1, "t", "n", 2)
        F.append(c)
    save(name, about, ARROW2, F)


ALL = {"needle_thorns_a": lambda: needle_thorns("needle_thorns_a", 1), "needle_thorns_b": lambda: needle_thorns("needle_thorns_b", 2),
       "briar_a": lambda: briar("briar_a"), "briar_b": lambda: briar("briar_b"), "briar_c": lambda: briar("briar_c"),
       "cinder_heart": cinder_heart, "cinder_burst": cinder_burst, "tempest_bolt": tempest_bolt,
       "spore_puff": spore_puff, "spore_burst": spore_burst, "mend_cross": mend_cross,
       "scatter_more": lambda: scatter_rank("scatter_more", [(41, 51, 4, 1.0), (57, 57, -6, 1.8)], 13, 0, "Scatter Shot at rank 2, over the approved arrows on each tile: two more arrows land a beat later (Fable)"),
       "scatter_most": lambda: scatter_rank("scatter_most", [(38, 48, 6, 1.0), (48, 59, -4, 1.5), (56, 49, 2, 2.0), (61, 58, -8, 2.5)], 17, 1, "Scatter Shot at rank 3, over the approved arrows on each tile: four longer arrows with gold feathers land in a run (Fable)")}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
