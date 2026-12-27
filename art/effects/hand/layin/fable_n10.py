"""Jay's answers of 2026-12-27, second set, drawn (Fable):
Arc Bolt, was Forked Arc ("tighten up the bolt and make it look more electric. it doesnt have to have an arrow
head"): the flying bolt is one tight jagged streak, white-hot down its middle with a violet edge and a stray spark or
two, no head. Pinning Shot, was Snare ("that way its just another arrow animation instead of having to draw a trap"):
its arrow is in fable_n9's family; here is the small hit, the arrow standing in the ground at the target's feet.
The falling star finisher ("i dont have words for how to tighten up the animation"; the lead: fewer flat bands of
colour, a smaller darker rock with a hot leading edge, a ragged thin tail, an impact of broken embers and dust instead
of a clean gold ring): drawn again here, 96 x 96 over four tiles as before, the strike still on frame 3 (300 ms).

  python art/effects/hand/layin/fable_n10.py [name ...]
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

from kit import C, HAND, save

TAU = math.tau
DIRS = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}

# ---------------------------------------------------------------------------------------------------- Arc Bolt
ARC = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def arc_bolt():
    """One tight streak of lightning: five hard kinks, thin at both ends, a white-hot thread down its middle, a violet
    edge, and two stray sparks thrown off its sides. No head: the front is only where it is brightest."""
    frames = []
    for k, (name, deg) in enumerate(DIRS.items()):
        c = C()
        cx, cy = 47.5, 47.5
        if deg is None:
            m = c.star(cx, cy, 5, 1.6, 4, 20)
            c.lit(m, ["l", "v"], "V")
            c.flat(c.oval(cx, cy, 1.6, 1.6), "w")
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        kinks = [P(-13, .4), P(-10.5, -1.6), P(-7, 2.8), P(-4.5, -.6), P(-.5, -3.0), P(2, 2.6), P(7.5, -1.4), P(12, 0)]
        m = c.stroke(kinks[:5], .9, 2.6) | c.stroke(kinks[4:], 2.6, 1.2)      # thin tail, thickest past the middle
        c.flat(m, "v")
        c.line(m, "V")
        c.flat(c.stroke(kinks[1:5], .5, 1.0) | c.stroke(kinks[4:], 1.1, .8), "w")   # the white-hot thread
        c.flat(c.oval(*P(11, 0), 1.5, 1.5), "w")                               # brightest at the front
        hot = (c.g == "w")
        c.g[c.grow(hot) & (c.g == "v")] = "l"
        # a short side branch off one kink, and two loose sparks
        br = c.stroke([kinks[5], P(4.5, 5.4), P(7.0, 6.8)], 1.1, .6)
        c.flat(br & (c.g == "."), "l")
        c.bit(*P(-3.5, -6.0), "l", None, 1)
        c.bit(*P(-8.5, 5.0), "v", None, 1)
        c.bit(*P(1.0, -5.4), "v", None, 1)
        frames.append(c)
    save("arc_bolt", "what Arc Bolt throws: a tight jagged streak of lightning, white-hot down its middle, violet at the edge, a side branch and stray sparks, no head (Fable)",
         ARC, frames, mark="missile " + " ".join(DIRS))


# ---------------------------------------------------------------------------------------------------- Pinning Shot
PIN = {"o": "100c08", "t": "c89858", "d": "7a5428", "e": "f2c444", "n": "a8741a", "a": "23252c", "u": "8a6a44", "U": "5a4228"}


def pin_stand():
    """Pinning Shot where it lands: the arrow stands in the ground at the target's feet, driven in to its stop bar,
    leaning. It strikes with a kick of earth, quivers twice and stands. Small: it never rises past the knee."""
    F = []
    gx, gy = 52.0, 60.0                                       # where it enters the ground, by the feet
    for i in range(9):
        c = C()
        sway = [0, 1.6, -1.2, .7, 0, 0, 0, 0, 0][i]
        top = (gx - 6.5 + sway, gy - 13.5)
        ax, ay = top[0] - gx, top[1] - gy
        L = math.hypot(ax, ay); ux, uy = ax / L, ay / L
        nx, ny = -uy, ux
        P = lambda along, side=0: (gx + ux * along + nx * side, gy + uy * along + ny * side)
        if i == 8:                                            # it goes: only the dent and a bit of earth
            c.flat(c.oval(gx, gy, 2.0, 1.0), "U")
            F.append(c); continue
        for side in (1, -1):                                  # the feathers at the top
            v = c.poly([P(L + .5, .5 * side), P(L + 2.0, 3.6 * side), P(L - 2.5, 3.4 * side), P(L - 6.5, .5 * side)])
            c.lit(v, ["e", "n"], "o", light=(-.5, -1))
            c.flat(c.oval(*P(L + 1.2, 3.0 * side), 1.3, 1.3) & v, "a")
        c.lit(c.stroke([P(1.0), P(L)], 1.5, 1.5), ["t", "d"], "o", light=(-.5, -1))
        c.lit(c.stroke([P(1.2, -3.2), P(1.2, 3.2)], 1.6, 1.6), ["a"], "o")       # the stop bar, hard against the ground
        c.flat(c.oval(gx, gy + .6, 3.4, 1.3), "U")                                # the dent it stands in
        c.flat(c.oval(gx - .6, gy + .3, 1.6, .7), "o")
        rng = random.Random(9)
        for q in range(6):                                    # the kick of earth, thrown out and settling
            a = rng.uniform(0, TAU); sp = rng.uniform(2.5, 5.5)
            if i < 4:
                d = sp * (i + 1) * .8
                c.bit(gx + d * math.cos(a), gy + d * .55 * math.sin(a) - [3, 4, 3, 0][i], "u", "U", 2 if q % 2 else 1)
            elif i < 6 and q % 2:
                d = sp * 3.4
                c.bit(gx + d * math.cos(a), gy + d * .55 * math.sin(a), "U", None, 1)
        F.append(c)
    save("pin_stand", "Pinning Shot where it lands: the arrow standing in the ground at the target's feet, driven in to its stop bar, a kick of earth, two quivers (Fable)", PIN, F)


# ---------------------------------------------------------------------------------------------------- the falling star
# 96 x 96, the monster's tile in the middle (32..63). Letters, darkest first in each run:
STAR = {
    "o": "1c0a04",                                            # the fire's and the stone's dark line
    "K": "241a16", "R": "3e2f28", "r": "5c4a3e", "g": "7a6858",   # stone
    "1": "5e1206", "2": "932408", "3": "c8440e", "4": "ee7218", "5": "ffa530", "6": "ffd666", "7": "fff6cc",   # fire
    "D": "3a2c22", "d": "5e4a38", "u": "847058", "U": "a8967a",   # dust and smoke
}
BIG = HAND / "big"
HITX, HITY = 45.0, 50.0                                       # where it strikes: the monster's middle, low


def star_fall():
    """A burning stone, not a fireball: a small dark rock, lit only along the edge it leads with, dragging a thin
    ragged tail of flame that tears into loose tongues and sparks. It strikes on frame 3: a short white-hot flash low
    on the monster, the rock broken into shards that fly, embers thrown on low arcs, and dust that rolls up in lobes,
    darkens and thins. No ring. What is left is a few embers going dark on the floor."""
    rnd = random.Random(11)
    shards = [(rnd.uniform(0, TAU), rnd.uniform(8, 14), rnd.uniform(1.4, 2.4)) for _ in range(7)]
    embers = [(rnd.uniform(0, TAU), rnd.uniform(6, 15), rnd.uniform(0, 1)) for _ in range(24)]
    lobes = [(TAU * k / 8 + rnd.uniform(-.3, .3), rnd.uniform(.45, 1.0), rnd.uniform(.75, 1.15)) for k in range(8)] + [(0, 0, 1.2)]
    F = []
    sx, sy = 13.0, -8.0                                       # it comes down steeply from the upper left
    L = math.hypot(HITX - sx, HITY - sy)
    ux, uy = (HITX - sx) / L, (HITY - sy) / L
    nx, ny = -uy, ux
    for f in range(12):
        c = C(96)
        if f < 3:
            u = (.30, .62, .93)[f]
            hx, hy = sx + (HITX - sx) * u, sy + (HITY - sy) * u
            P = lambda along, side=0: (hx + ux * along + nx * side, hy + uy * along + ny * side)
            rr = random.Random(30 + f)
            # the tail: three thin tongues of different lengths that waver, hottest by the rock
            for tl, off, w in ((30, 0.0, 4.2), (21, 2.6, 2.6), (18, -2.6, 2.4), (12, 1.0, 3.2)):
                pts = [P(-2, off * .6)]
                for k in range(1, 6):
                    pts.append(P(-2 - tl * k / 5, off + rr.uniform(-1.5, 1.5) * (k / 3)))
                m = c.stroke(pts, w, .5)
                c.core(m, ["6", "5", "4", "3", "2", "1"], None, at=P(-1, off * .5), power=.8)
            for k in range(11):                               # torn-off flecks and sparks behind
                d = rr.uniform(16, 42)
                c.bit(*P(-d, rr.uniform(-5, 5)), "4" if d < 28 else "2", "2" if d < 28 else "1", 2 if k % 3 == 0 else 1)
            # the rock: small, dark, uneven; lit only where it leads
            rock = c.poly([P(4.6, -1.2), P(3.6, 2.6), P(.4, 3.9), P(-3.2, 2.4), P(-4.0, -1.0), P(-1.6, -3.6), P(2.4, -3.4)])
            c.lit(rock, ["g", "r", "R", "K"], "o", light=(ux, uy))
            c.flat(c.stroke([P(-2.4, -1.4), P(.2, .2), P(-.6, 2.4)], .8, .8) & rock, "K")       # a crack
            lead = c.stroke([P(3.2, 3.0), P(5.0, .4), P(3.4, -2.8)], 1.7, 1.7) & c.grow(rock)
            c.flat(lead, "5")
            c.flat(c.stroke([P(4.0, 2.0), P(5.2, .2), P(4.2, -1.6)], .9, .9) & c.grow(rock), "7")
        else:
            t = f - 3
            rr = random.Random(50 + t)
            # dust: one low cloud of lobes that rolls outward along the floor and up, then is eaten away
            if t < 8:
                R = (7, 12, 16, 19, 21, 22, 23, 23)[t]
                size = (4.0, 6.0, 7.2, 7.6, 7.2, 6.4, 5.4, 4.2)[t]
                ramp = (["U", "u", "d"], ["U", "u", "d", "D"], ["U", "u", "u", "d", "D"], ["U", "u", "d", "d", "D"],
                        ["u", "d", "d", "D"], ["u", "d", "D"], ["d", "D"], ["D"])[t]
                m = None
                for j, (a, far, big) in enumerate(lobes):
                    x = HITX + R * far * math.cos(a) * 1.2
                    y = HITY + 3 + R * far * math.sin(a) * .5 - t * 1.1
                    o = c.oval(x, y, size * big, size * big * .8)
                    m = o if m is None else (m | o)
                eat = (0, 0, 0, .04, .14, .30, .50, .72)[t]
                edge = m & c.grow(~m, True)
                ys, xs = m.nonzero()
                for xx, yy in zip(xs, ys):
                    if rr.random() < (eat * 2.2 + .10 if edge[yy, xx] else eat):
                        m[yy, xx] = False
                c.lit(m, ramp, None, light=(-.5, -1))
                ys, xs = m.nonzero()                          # break the tone bands up: dust has no clean steps
                for xx, yy in zip(xs, ys):
                    k = ramp.index(c.g[yy, xx])
                    if rr.random() < .28:
                        c.g[yy, xx] = ramp[max(0, min(len(ramp) - 1, k + rr.choice((-1, 1))))]
            # fire: a ragged burst of tongues low on the monster; it swells, lets go of its middle and is gone
            if t < 4:
                FR = (12, 16.5, 19, 18)[t]
                pts = []
                for k in range(26):
                    a = TAU * k / 26
                    q = FR * (.5 + .7 * rr.random()) * (1.0 if k % 2 else .5)
                    pts.append((HITX + q * math.cos(a) * 1.1, HITY + 1 + q * math.sin(a) * .8))
                m = c.poly(pts)
                hole = (0, 0, 6, 11)[t]
                if hole:
                    m = m & ~c.oval(HITX, HITY, hole * 1.1, hole * .8)
                if t == 3:                                    # only torn tongues are left
                    ys, xs = m.nonzero()
                    for xx, yy in zip(xs, ys):
                        if rr.random() < .35:
                            m[yy, xx] = False
                c.core(m, (["7", "7", "6", "5", "4", "3", "2"], ["7", "6", "5", "5", "4", "3", "2", "1"], ["6", "5", "4", "3", "2", "1"], ["4", "3", "2", "1"])[t],
                       "o" if t < 2 else None, at=(HITX, HITY + 1), power=.85)
            # shards of the rock, thrown and landing
            for a, sp, sz in shards:
                if t > 7:
                    break
                d = sp * min(t + 1, 5) * .62
                up = [5, 9, 9, 5, 0, 0, 0, 0][t]
                x, y = HITX + d * math.cos(a) * 1.15, HITY + 3 + d * math.sin(a) * .6 - up
                m = c.poly([(x - sz, y), (x - .3, y - sz), (x + sz, y - .2), (x + .4, y + sz * .9)])
                c.lit(m, ["g", "r", "R"] if t < 6 else ["R", "K"], "o", light=(-.6, -1))
            # embers: thrown on low arcs, landing, glowing, going dark
            for a, sp, ph in embers:
                d = sp * min(t + 1, 5) * (.75 + .1 * ph)
                up = [4, 7, 7, 4, 1, 0, 0, 0, 0][t] * (.5 + ph)
                x, y = HITX + d * math.cos(a) * 1.2, HITY + 3 + d * math.sin(a) * .62 - up
                tone = ("7", "6", "5", "4", "4", "3", "2", "2", "1")[min(8, t + int(ph * 2))]
                if t >= 6 and ph < (.35, .6, .85)[t - 6]:
                    continue
                c.bit(x, y, tone, {"7": "5", "6": "4", "5": "3", "4": "2", "3": "1", "2": "1", "1": None}[tone], 2 if (ph > .5 and t < 6) else 1)
        F.append(c)
    return F


PIECES_AT = {"a": ((0, 0), (0, 0, 64, 64)), "b": ((1, 0), (64, 0, 96, 64)), "c": ((0, 1), (0, 64, 64, 96)), "d": ((1, 1), (64, 64, 96, 96))}


def star():
    """Writes the star as pictures: big/star_fall/frame_NN.png (96 x 96) and its four tile pieces big/star_fall_a..d
    (64 x 64 each, cut exactly as the shop cuts its finishers: a on the monster's tile, b east, c south, d south-east)."""
    rgb = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in STAR.items()}
    frames = star_fall()
    for sub in ["star_fall"] + [f"star_fall_{k}" for k in PIECES_AT]:
        d = BIG / sub
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("frame_*.png"):
            old.unlink()
    for i, c in enumerate(frames):
        im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        px = im.load()
        for y in range(96):
            for x in range(96):
                ch = c.g[y, x]
                if ch != ".":
                    px[x, y] = rgb[ch]
        im.save(BIG / "star_fall" / f"frame_{i:02d}.png")
        for k, ((tx, ty), box) in PIECES_AT.items():
            piece = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            piece.alpha_composite(im.crop(box), (box[0] - tx * 32, box[1] - ty * 32))
            piece.save(BIG / f"star_fall_{k}" / f"frame_{i:02d}.png")


ALL = dict(arc_bolt=arc_bolt, pin_stand=pin_stand, star=star)

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drew", n)
