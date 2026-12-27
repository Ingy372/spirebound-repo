"""The rod's shot, third idea (Fable, 2026-12-26 late). Jay on the spore puff: "it looks to cartoony and not tough
enough." Not the puff refined: a barbed thorn seed, a hard dark husk with back-swept thorns and a bone point, that
splits on the target into jagged splinters and dark spores. Tibia's dirtier greens, small hard shapes, no soft
cloud, no even outline (the dark is the husk's own shadow side, never a line drawn round it).

  python art/effects/hand/layin/fable_n6.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau
DIRS = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}

SEED = {"k": "14180c", "D": "2c3414", "g": "4c5a1e", "l": "7c8a34", "h": "aab85a", "b": "5a4426", "t": "c8b88a", "w": "f0e8cc"}


def thorn_seed():
    """What the rod throws: a thorn seed the length of a bolt. A lean dark-olive husk, ridged, its shadow side nearly
    black; a bone-pale point; three thorns swept back along it, one above, two below, uneven. Every direction drawn."""
    frames = []
    for name, deg in DIRS.items():
        c = C()
        cx, cy = 47.5, 47.5
        if deg is None:                                       # end on: the point and the thorns round it
            c.lit(c.star(cx, cy, 6.5, 2.4, 5, 20, wob=(1.2, 0, .8, 0, 1.5)), ["l", "g", "D", "k"], None, light=(-.6, -1))
            c.lit(c.oval(cx, cy, 2, 2), ["w", "t"], None)
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        for along, side, L in ((-1, 3.0, 6.5), (-5, -2.8, 5.5), (2, -3.0, 4.5)):   # thorns swept back, uneven
            th = c.poly([P(along, side * .5), P(along + 1.8, side * .9), P(along - L, side * 2.1)])
            c.lit(th, ["t", "b", "k"], None, light=(-.6, -1))
        husk = c.poly([P(-10, 0), P(-6, 2.9), P(1, 3.3), P(6, 2.0), P(6, -2.0), P(1, -3.3), P(-6, -2.9)])
        c.lit(husk, ["h", "l", "g", "D", "k"], None, light=(-.6, -1), bias=.15)
        for along in (-5, -1, 3):                             # ridges across the husk
            c.flat(c.stroke([P(along, 2.6), P(along + 1.2, -2.6)], .8, .8) & husk, "D")
        point = c.poly([P(5.5, 2.0), P(11.5, 0), P(5.5, -2.0)])
        c.lit(point, ["w", "t", "b"], None, light=(-.6, -1))
        frames.append(c)
    save("thorn_seed", "what the rod throws: a barbed thorn seed, dark ridged husk, bone point, three thorns swept back (Fable)",
         SEED, frames, mark="missile " + " ".join(DIRS))


def seed_burst():
    """The seed's hit: it stops dead on the target and splits. The husk cracks open in two hard halves, seven jagged
    splinters of pale wood and thorn are driven out at uneven lengths, and a scatter of small dark spores is thrown
    wide and drops. No cloud: every piece is a hard shape."""
    F, x, y = [], 42, 40
    rng = random.Random(11)
    spl = [(TAU * k / 7 + rng.uniform(-.3, .3), rng.uniform(.7, 1.25), rng.uniform(8, 14)) for k in range(7)]
    spores = [(rng.uniform(0, TAU), rng.uniform(.6, 1.4), rng.choice("kDg")) for _ in range(22)]
    for i in range(9):
        c = C()
        if i == 0:                                            # the seed, whole, at the instant it lands
            c.lit(c.poly([(x - 9, y - 3), (x - 2, y - 6), (x + 6, y - 2), (x + 8, y + 2), (x, y + 5), (x - 7, y + 3)]), ["h", "l", "g", "D", "k"], None, light=(-.6, -1))
            c.lit(c.star(x + 4, y, 6, 2, 4, 10), ["w", "t"], None)
        if 1 <= i <= 4:                                       # two halves of husk thrown apart, turning
            d = [0, 5, 10, 14, 17][i]
            for sd in (-1, 1):
                hx, hy = x + sd * d, y - 2 + (i * i) * .5
                a = sd * (.5 + i * .5)
                pts = [(hx + 8 * math.cos(a), hy + 8 * math.sin(a)), (hx + 4.5 * math.cos(a + 1.9), hy + 4.5 * math.sin(a + 1.9)),
                       (hx + 7 * math.cos(a + 3.1), hy + 7 * math.sin(a + 3.1)), (hx + 3 * math.cos(a + 4.6), hy + 3 * math.sin(a + 4.6))]
                c.lit(c.poly(pts), ["l", "g", "D", "k"], None, light=(-.6, -1))
        if 1 <= i <= 5:                                       # the splinters
            for a, sp, L in spl:
                d = 2 + i * 3.0 * sp
                Ln = L if i < 4 else L * .55
                tipx, tipy = x + (d + Ln) * math.cos(a), y + (d + Ln) * .85 * math.sin(a)
                bx, by = x + d * math.cos(a), y + d * .85 * math.sin(a)
                m = c.poly([(tipx, tipy), (bx - 2.6 * math.sin(a), by + 2.6 * math.cos(a)), (bx + 1.6 * math.sin(a), by - 1.6 * math.cos(a))])
                c.lit(m, ["w", "t", "b"], None, light=(-.6, -1))
        if i >= 1:                                            # dark spores, thrown wide, dropping
            for q, (a, sp, ch) in enumerate(spores):
                if i >= 7 and q % 2 or i == 8 and q % 3:
                    continue
                d = 4 + i * 2.7 * sp
                c.bit(x + d * math.cos(a), y + d * .8 * math.sin(a) + max(0, i - 3) * 1.6, ch, None, 2 if (q % 2 == 0 and i < 7) else 1)
        if i == 1:
            c.lit(c.star(x, y, 13, 3.5, 7, 15, wob=(1.3, .6, .8, 1.1, .5, .9, 1.2)), ["w", "t", "h", "l"], None)
        F.append(c)
    save("seed_burst", "the thorn seed's hit: the husk cracks in two, jagged splinters driven out, dark spores thrown wide (Fable)", SEED, F)


ALL = {f.__name__: f for f in (thorn_seed, seed_burst)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
