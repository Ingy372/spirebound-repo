"""The fourth round of samples (Fable, 2026-12-26 late), one each, for the spells of ours a player learns by level 60
that still wore only stock pictures: Truesight Arrow 10, Repulse 21, Disengage 25, Caltrops 27, Intimidate 34,
Mercy Shot 36. Attacks big, movers small and short. (Tibia's own spells under a new name are never drawn: README.)

  python art/effects/hand/layin/fable_n4.py [name ...]
A figure on the struck tile has its middle near (42, 40), its feet near (42, 54); the tile itself is x and y 32 to 63.
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau

SIGHT = {"o": "2a1c08", "a": "b8862c", "y": "ffd84a", "p": "fff2b0", "w": "ffffff", "k": "40546e", "s": "a8b8c8", "r": "c8282c"}


def truesight_pierce():
    """Truesight Arrow's hit: a gold sighting ring with four ticks snaps shut on the target, the arrow goes through
    its exact middle as a white needle, and the ring breaks into four gold arcs and a drop of red."""
    F, x, y = [], 42, 40
    for i in range(9):
        c = C()
        R = [17, 12, 9, 9, 10, 12, 15, 18, 0][i]
        if i <= 6:
            wd = [1.0, 1.6, 2.4, 2.4, 2.2, 1.4, 1.4][i]
            band = c.oval(x, y, R, R) & ~c.oval(x, y, R - wd, R - wd)
            if i >= 4:                                        # it breaks into four arcs
                for q in range(4):
                    a = TAU * q / 4 + TAU / 8
                    band &= ~c.oval(x + R * math.cos(a), y + R * math.sin(a), 2.5 + (i - 4) * 1.6)
            c.lit(band, ["p", "y", "a"], "o" if i < 5 else None, light=(-.5, -1))
            for q in range(4):                                # the four ticks
                a = TAU * q / 4
                c.flat(c.stroke([(x + (R + 1) * math.cos(a), y + (R + 1) * math.sin(a)), (x + (R + 5) * math.cos(a), y + (R + 5) * math.sin(a))], 1.5, 1.0), "y")
        if i in (2, 3):                                       # the needle through the middle
            c.lit(c.stroke([(x - 20, y + 7), (x + 20, y - 7)], .8, 2.2 if i == 2 else 1.4), ["w", "s"], "k" if i == 2 else None)
            c.lit(c.star(x, y, 7 if i == 2 else 5, 2, 4, 20), ["w", "p"], "a")
        if i == 3:
            c.bit(x + 3, y + 3, "r", "o", 2)
        if 4 <= i <= 7:
            c.bit(x + 2, y + 3 + (i - 4) * 3, "r", None, 2 if i < 6 else 1)
        if i == 8:
            for q in range(4):
                a = TAU * q / 4 + .6
                c.bit(x + 18 * math.cos(a), y + 18 * math.sin(a), "y", "a", 1)
        F.append(c)
    save("truesight_pierce", "Truesight Arrow: a gold sighting ring snaps shut on the target, a white needle goes through its middle, the ring breaks (Fable)", SIGHT, F)


FORCE = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def force_pop():
    """Repulse, on each tile round the Arcanist: a flat violet disc of force slaps up white, is thrown wider as a
    thick ring, and tears into four wedges that fly apart."""
    F, x, y = [], 42, 50
    for i in range(7):
        c = C()
        if i == 0:
            c.lit(c.oval(x, y, 6, 4), ["w", "l"], "V")
        if i == 1:
            c.lit(c.oval(x, y, 11, 7.5), ["w", "l", "v"], "o", light=(0, -1))
            c.flat(c.oval(x, y, 5, 3.4), "w")
        if 2 <= i <= 4:
            R = [0, 0, 13, 15.5, 17.5][i]
            w = [0, 0, 5, 3.6, 2.4][i]
            band = c.oval(x, y, R, R * .68) & ~c.oval(x, y, R - w, (R - w) * .68)
            if i >= 3:
                for q in range(4):
                    a = TAU * q / 4 + .5
                    band &= ~c.oval(x + R * math.cos(a), y + R * .68 * math.sin(a), 2.6 + (i - 3) * 2)
            c.lit(band, ["w", "l", "v", "V"], "o", light=(0, -1))
        if i >= 3:
            n = [0, 0, 0, 6, 6, 6, 5][i]
            for q in range(n):
                a = TAU * q / 6 + .2
                d = 15 + (i - 3) * 2.6
                c.bit(x + d * math.cos(a), y + d * .68 * math.sin(a), "l" if q % 2 else "v", "V", 2 if i < 6 else 1)
        F.append(c)
    save("force_pop", "Repulse: a flat violet disc of force slaps up white, is thrown wider as a ring and tears into wedges (Fable)", FORCE, F)


DUST = {"o": "3a2c1c", "D": "6a5236", "t": "a88a5c", "p": "d8c49a", "w": "f6ecd4", "G": "2a5a1e", "g": "5a9a34"}


def dust_kick():
    """Disengage (a move, small), second drawing (the first was a round pale puff: no soft clouds). The Ranger kicks
    off: a low hard fan of dirt thrown back from the heels, clods of earth and torn grass blades at uneven lengths,
    which drop and lie for a moment. On the tile they leave."""
    F, x, y = [], 42, 56
    rng = random.Random(9)
    bits = [(math.radians(rng.uniform(195, 345)), rng.uniform(.6, 1.3), rng.choice("DDtog")) for _ in range(13)]
    for i in range(8):
        c = C()
        for q, (a, sp, ch) in enumerate(bits):
            if i >= 6 and q % 2 or i == 7 and q % 3:
                continue
            d = (3 + min(i, 4) * 3.6) * sp
            lift = [2, 6, 8, 7, 4, 1, 0, 0][i] * sp
            px, py = x + d * math.cos(a), y + d * .45 * math.sin(a) - lift
            if ch == "g":                                     # a torn blade of grass
                c.lit(c.stroke([(px, py), (px + 2.2 * math.cos(a + i), py - 3.2)], 1.5, .5), ["g", "G"], "o" if i < 5 else None)
            else:                                             # a clod
                r = (2.6 if q % 3 == 0 else 1.7) * (1 if i < 5 else .7)
                c.lit(c.poly([(px - r, py), (px - r * .3, py - r), (px + r, py - r * .4), (px + r * .6, py + r * .7)]), ["t", "D", "o"], "o" if i < 5 else None, light=(-.5, -1))
        if i <= 2:                                            # the scuff where the heels dug in
            c.flat(c.stroke([(x - 7, y + 1), (x + 7, y + 1)], 1.6, 1.0), "D")
            c.flat(c.stroke([(x - 4 - i * 3, y - 1 - i), (x + 4 + i * 3, y - 1 - i)], .8, .8), "p")
        F.append(c)
    save("dust_kick", "Disengage: a low hard fan of dirt from the heels, clods and torn grass blades that drop and lie a moment (Fable)", DUST, F)


IRON = {"o": "101418", "k": "3c4650", "s": "8a96a4", "h": "d0dae4", "w": "ffffff", "D": "4a3a22"}


def caltrop(c, x, y, s=1.0, rot=0):
    """One iron caltrop: three spikes on the ground and one straight up."""
    for a in (90, 210, 330):
        r = math.radians(a + rot)
        c.lit(c.stroke([(x, y), (x + 4.6 * s * math.cos(r), y + 3 * s * math.sin(r))], 1.5 * s, .6), ["s", "k"], "o", light=(-.5, -1))
    c.lit(c.stroke([(x, y), (x, y - 5 * s)], 1.5 * s, .6), ["h", "s"], "o", light=(-.5, -1))
    c.flat(c.oval(x, y - 5 * s, .7, .7), "w")


def caltrop_toss():
    """Caltrops, on each tile of the patch: three iron caltrops drop out of the air, bounce once and sit, and their
    up-turned points glint one after another; they stay for the whole picture so the ground reads as dangerous."""
    F = []
    spots = [(40, 42, 0), (56, 47, 40), (46, 57, 80)]            # three to a tile: nine tiles of four hid the ground and the Ranger
    for i in range(13):
        c = C()
        if i == 12:                                           # gone: a last wink off each point
            for q, (sx, sy, rot) in enumerate(spots):
                c.bit(sx, sy - 4, "h", None, 1)
            F.append(c)
            continue
        for q, (sx, sy, rot) in enumerate(spots):
            if i == 11 and q % 2:
                continue
            t = i - q * .5
            drop = max(0, 2 - t) * 9 if t < 2 else (2 if 2 <= t < 3 else 0)   # falls, bounces once, sits
            if t < 0:
                continue
            if drop == 0 and t >= 2:
                c.flat(c.oval(sx, sy + 2, 4.4, 1.5), "D")     # its shadow on the ground
            caltrop(c, sx, sy - drop, .8 if i < 11 else .6, rot)
            if i in (5 + q, 9 + q % 2):                       # the points glint
                c.flat(c.star(sx, sy - 4, 2.6, .8, 4, 0), "w")
        F.append(c)
    save("caltrop_toss", "Caltrops: three iron caltrops drop, bounce once and sit, their up-turned points glinting (Fable)", IRON, F)


SHOUT = {"o": "2a0c08", "D": "7a1418", "r": "d0302c", "p": "ff7a5a", "y": "ffd84a", "w": "fff4d8"}


def war_shout():
    """Intimidate, at the Vanguard: the shout made visible. Three red arcs of sound thrown out of the mouth one
    after another, each wider and thinner, gold at the leading edge, with hard spit-lines between them."""
    F, x, y = [], 42, 47
    for i in range(9):
        c = C()
        for k in range(3):
            t = i - k * 1.6
            if t < 0 or t > 5:
                continue
            R = 7 + t * 4.6
            w = max(1.2, 4.6 - t * .75)
            for s in (-1, 1):                                 # one arc each side of the head
                a0, a1 = (-38, 38) if s > 0 else (142, 218)
                m = c.crescent(x, y, R, a0, a1, w, squash=.8)
                c.lit(m, ["p", "r", "D"], "o" if t < 3.5 else None, light=(s * 1.0, 0))
                edge = c.crescent(x, y, R + w * .35, a0 + 6, a1 - 6, 1.1, squash=.8)
                c.flat(edge & m, "y" if t < 3 else "p")
        if i in (0, 1, 2):                                    # the bark itself
            c.lit(c.star(x, y, [5, 7, 5][i], 2.2, 8, i * 12), ["w", "y"], "r")
        if 1 <= i <= 5:
            for q in range(4):
                a = math.radians([-20, 20, 160, 200][q])
                d0, d1 = 9 + i * 3, 13 + i * 3
                c.flat(c.stroke([(x + d0 * math.cos(a), y + d0 * .8 * math.sin(a)), (x + d1 * math.cos(a), y + d1 * .8 * math.sin(a))], 1.2, .5), "y")
        if i == 8:
            for q in range(5):
                c.bit(x - 22 + q * 11, y - 2 + q % 2 * 5, "p", "D", 1)
        F.append(c)
    save("war_shout", "Intimidate: three red arcs of sound thrown out from the Vanguard's mouth, gold at the leading edge (Fable)", SHOUT, F)


MERCY = {"o": "14141c", "k": "40465a", "s": "a0a8c0", "w": "ffffff", "y": "ffe9a0", "a": "c8a040", "r": "b02830"}


def mercy_seal():
    """Mercy Shot's hit: the finishing shot. One thin needle of pale light comes straight down through the target,
    a small gold four-point flash opens at the heart with a level glint each side, and the needle sinks into the
    ground leaving a single drop of red."""
    F, x, y = [], 42, 40
    for i in range(9):
        c = C()
        top = [2, 6, 12, 18, 26, 34, 42, 50, 0][i]
        bot = [22, 38, 52, 56, 58, 58, 58, 58, 0][i]
        if i < 8:
            m = c.stroke([(x, top), (x, bot)], .9, 2.0 if i < 5 else 1.3)
            c.lit(m, ["w", "s", "k"], "o" if i < 5 else None, light=(-.5, -1))
            c.flat(c.stroke([(x, top), (x, bot)], .4, .8) & m, "w")
        if 1 <= i <= 4:
            c.lit(c.star(x, y, [0, 6, 10, 9, 5][i], 2.2, 4, 0), ["w", "y"], "a")
            for sd in (-1, 1):
                c.flat(c.stroke([(x + sd * 5, y), (x + sd * (9 + i * 2.5), y)], 1.3, .5), "y")
        if i >= 3:
            c.bit(x + 3, y + 5 + (i - 3) * 3, "r", "o" if i < 7 else None, 2 if i < 7 else 1)
        if i == 8:
            c.bit(x - 4, y + 17, "s", None, 1); c.bit(x + 5, y + 13, "y", None, 1); c.bit(x, y + 19, "s", None, 1)
        F.append(c)
    save("mercy_seal", "Mercy Shot: one thin needle of pale light straight down through the target, a small gold flash at the heart, a drop of red (Fable)", MERCY, F)


ALL = {f.__name__: f for f in (force_pop, dust_kick, caltrop_toss, war_shout)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
