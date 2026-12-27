"""Third drawings of Repulse and Caltrops (Fable, 2026-12-27), after the lead's look at the films.
Repulse: the ring lay as a flattened ellipse (the ground is seen from straight above: round, centred on the tile) and
one shard picture was stamped on every tile, a visible grid. Caltrops read as candles or pins.

  python art/effects/hand/layin/fable_n8.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau
FORCE = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def force_pop():
    """Repulse, once, on the Arcanist's own tile: a round disc of force slaps the ground white, is thrown out as a
    thick round ring centred on the tile, and tears into five uneven arcs that fly apart."""
    F, x, y = [], 47.5, 47.5
    for i in range(7):
        c = C()
        if i == 0:
            c.lit(c.oval(x, y, 5, 5), ["w", "l"], "V")
        if i == 1:
            c.lit(c.oval(x, y, 9, 9), ["w", "l", "v"], "o", light=(-.5, -1))
            c.flat(c.oval(x, y, 4.5, 4.5), "w")
        if 2 <= i <= 4:
            R = [0, 0, 11.5, 14, 15.5][i]
            w = [0, 0, 4.6, 3.4, 2.2][i]
            band = c.oval(x, y, R, R) & ~c.oval(x, y, R - w, R - w)
            if i >= 3:
                for q, a in enumerate((.4, 1.5, 2.9, 4.0, 5.3)):
                    band &= ~c.oval(x + R * math.cos(a), y + R * math.sin(a), 2.2 + (i - 3) * 1.8 + q % 2)
            c.lit(band, ["w", "l", "v", "V"], "o", light=(-.5, -1))
        if i >= 4:
            for q, a in enumerate((.1, 1.2, 2.2, 3.4, 4.6, 5.6)):
                if i == 6 and q % 2:
                    continue
                d = 14.5 + (i - 4) * .6
                c.bit(x + d * math.cos(a), y + d * math.sin(a), "l" if q % 2 else "v", "V" if i < 6 else None, 2 if i < 6 else 1)
        F.append(c)
    save("force_pop", "Repulse, on the Arcanist: a round disc of force slaps white, is thrown out as a thick round ring and tears into arcs (Fable)", FORCE, F)


def _shards(name, seed, n, lean0):
    """One of three shard pictures laid round the Arcanist, so no tile has its own picture beside or below it."""
    F, x, y = [], 47, 50
    rng = random.Random(seed)
    sh = [(rng.uniform(-12, 12), rng.uniform(-9, 9), rng.uniform(4, 10), lean0 + rng.uniform(-.5, .5), rng.uniform(.5, 1.2)) for _ in range(n)]
    for i in range(6):
        c = C()
        h = [0, 5, 9, 10, 7, 2][i]
        for q, (dx, dy, L, lean, hop) in enumerate(sh):
            if i == 5 and q % 2:
                continue
            Ln = L * [.3, .8, 1, 1, .7, .4][i]
            bx, by = x + dx * (1 + i * .1), y + dy - h * hop
            wd = 1.0 + L * .08
            m = c.poly([(bx - wd, by), (bx + wd, by), (bx + lean * Ln, by - Ln)])
            c.lit(m, ["w", "l", "v", "V"], "o" if i < 4 else None, light=(-.5, -1))
        if i == 0:
            c.flat(c.oval(x + sh[0][0] * .5, y + sh[0][1] * .5, 3, 3), "l")
        if i >= 3:
            for q in range(n - 1):
                c.bit(x + sh[q][0] * 1.2, y + sh[q][1] + 4 - (5 - i), "v", None, 1)
        F.append(c)
    save(name, "Repulse, the tiles round the Arcanist (one of three): hard violet shards jump off the slapped ground and drop back (Fable)", FORCE, F)


def force_shards_a(): _shards("force_shards_a", 5, 5, -.3)
def force_shards_b(): _shards("force_shards_b", 21, 3, .5)
def force_shards_c(): _shards("force_shards_c", 34, 4, 0)


IRON = {"o": "0c0e12", "k": "2a3038", "s": "5a6470", "h": "98a4b0", "w": "f4f8fc", "D": "33301f"}


def caltrop(c, x, y, rot, glint=False):
    """One iron caltrop seen from above: three short spikes splayed on the ground from one middle, and the fourth
    standing straight up at the camera, which from above is only a short stub and a point."""
    for a in (90, 210, 330):
        r = math.radians(a + rot)
        c.lit(c.stroke([(x, y), (x + 5.4 * math.cos(r), y + 5.4 * math.sin(r))], 2.0, .6), ["s", "k"], "o", light=(-.5, -1))
    c.lit(c.stroke([(x, y), (x - 1.2, y - 3.2)], 2.0, .8), ["h", "s"], "o", light=(-.5, -1))
    c.flat(c.oval(x, y, 1.1, 1.1), "s")
    if glint:
        c.flat(c.star(x - 1.2, y - 3.2, 2.6, .7, 4, 0), "w")


def _caltrops(name, spots):
    """A loop of one second for one tile of the patch: two dark iron caltrops lying where they fell, one glint
    each in the second, nothing else moving."""
    F = []
    for i in range(10):
        c = C()
        for q, (sx, sy, rot, g) in enumerate(spots):
            c.flat(c.oval(sx + 1, sy + 2, 5, 2), "D")
            caltrop(c, sx, sy, rot, glint=(i == g))
        F.append(c)
    save(name, "Caltrops, one tile of the patch (one of three), a loop of one second: two dark iron caltrops lying on the ground, one glint each (Fable)", IRON, F, mark="loop")


def caltrops_a(): _caltrops("caltrops_a", [(40, 43, 10, 2), (55, 55, 70, 7)])
def caltrops_b(): _caltrops("caltrops_b", [(54, 41, 45, 5), (41, 56, 100, 8)])
def caltrops_c(): _caltrops("caltrops_c", [(47, 39, 80, 1), (50, 57, 25, 6)])


ALL = {f.__name__: f for f in (force_pop, force_shards_a, force_shards_b, force_shards_c, caltrops_a, caltrops_b, caltrops_c)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
