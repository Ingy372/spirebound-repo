"""What Jay sent back on 2026-12-26 late evening, drawn again (Fable):
Shield Bash ("there should be a shield that pops up that surges forward or something along those lines"): a shield
that flies from the Vanguard into the target the way he faces (a missile), and a hit that starts with the shield
slammed flat on the target. Recoil Shot's bolt ("it looks like thors hammer flying through the air"): a plain thin
crossbow bolt. Forked Arc ("the lightning looks ok, but the initial launch is a little weird"): our own small
lightning dart in place of the stock energy ball; the lightning itself is untouched.

  python art/effects/hand/layin/fable_n3.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau
DIRS = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}

SHIELD = {"o": "101820", "k": "3c4c5c", "s": "8a9cb0", "h": "d8e4f0", "w": "ffffff", "B": "1c3c8a", "b": "3a6ad0",
          "y": "ffd84a", "a": "c88a1c"}


def shield(c, x, y, s=1.0):
    """A heater shield seen face on: steel rim, blue field, gold boss and a gold bar."""
    def shape(k):
        w, h = 7.5 * s * k, 9.5 * s * k
        return c.poly([(x - w, y - h), (x + w, y - h), (x + w, y + h * .15), (x + w * .55, y + h * .7), (x, y + h),
                       (x - w * .55, y + h * .7), (x - w, y + h * .15)])
    rim, field = shape(1.0), shape(.72)
    c.lit(rim, ["h", "s", "k"], "o", light=(-.6, -1))
    c.lit(field, ["b", "b", "B"], None, light=(-.6, -1))
    c.flat(c.stroke([(x, y - 6 * s), (x, y + 6.5 * s)], 1.3 * s, 1.0 * s) & field, "a")
    c.lit(c.oval(x, y - 1 * s, 2.6 * s, 2.6 * s), ["y", "a"], "o", light=(-.6, -1))
    c.flat(c.oval(x - .8 * s, y - 1.8 * s, .8, .8), "w")


def shield_rush():
    """Shield Bash's shot: the shield itself, thrown forward off the Vanguard's arm into the target, with three
    streaks of pale air trailing behind it. Every direction drawn."""
    frames = []
    for name, deg in DIRS.items():
        c = C()
        cx, cy = 47.5, 47.5
        if deg is not None:
            t = math.radians(deg)
            ux, uy = math.cos(t), -math.sin(t)
            nx, ny = -uy, ux
            for side, L in ((0, 13), (5, 9), (-5, 9)):        # the air it leaves behind
                a = (cx - ux * 6 + nx * side, cy - uy * 6 + ny * side)
                b = (cx - ux * (6 + L) + nx * side, cy - uy * (6 + L) + ny * side)
                c.lit(c.stroke([a, b], 1.8, .5), ["h", "s"], None)
            cx, cy = cx + ux * 2, cy + uy * 2
        shield(c, cx, cy, .82)
        frames.append(c)
    save("shield_rush", "what Shield Bash throws: the shield itself driven forward, pale streaks of air behind it (Fable)",
         SHIELD, frames, mark="missile " + " ".join(DIRS))


def shield_slam():
    """Shield Bash's hit: the shield lands flat on the target, big, on a white burst; it shudders and is gone as a
    thick ring of steel light is thrown out and breaks, then three daze stars wheel round the head."""
    F, x, y = [], 42, 40
    for i in range(-1, 9):
        c = C()
        if i == -1:                                           # it arrives: the shield alone, not yet at full size
            shield(c, x, y, .85)
        if i == 0:
            c.lit(c.star(x, y, 15, 6, 8, 22), ["w", "h"], "s")
            shield(c, x, y, 1.25)
        if i == 1:
            c.lit(c.star(x, y, 12, 5, 8, 0), ["w", "h"], "s")
            shield(c, x + 1, y - 1, 1.1)
        if i in (2, 3, 4):
            R = [0, 0, 10, 15, 19][i]
            wide = [0, 0, 4.5, 3.2, 1.8][i]
            band = c.oval(x, y, R, R * .8) & ~c.oval(x, y, R - wide, (R - wide) * .8)
            if i == 4:                                        # the ring breaks
                for q in range(6):
                    a = TAU * q / 6 + .4
                    band &= ~c.oval(x + R * math.cos(a), y + R * .8 * math.sin(a), 3.4)
            c.lit(band, ["w", "h", "s", "k"], "o", light=(-.5, -1))
            if i == 2:
                shield(c, x, y, .7)                           # the shield, already drawing back
            for q in range(4):                                # rivets knocked loose
                a = TAU * q / 4 + .8
                d = R + 3
                c.bit(x + d * math.cos(a), y + d * .8 * math.sin(a), "h", "k", 2)
        if i >= 3:                                            # daze stars wheel round the head
            n = 3 if i < 8 else 1
            for q in range(n):
                a = TAU * q / 3 + (i - 3) * 1.05
                sx, sy = x + 9 * math.cos(a), 25 + 3 * math.sin(a)
                c.lit(c.star(sx, sy, 3.6 if i < 7 else 2.6, 1.3, 4, 0), ["y", "a"], "o")
        F.append(c)
    save("shield_slam", "Shield Bash: the shield slammed flat on the target, a ring of steel light thrown out and breaking, daze stars round the head (Fable)", SHIELD, F)


BOLT = {"o": "141210", "d": "5a3c22", "t": "b07c44", "k": "56606c", "s": "b4c0cc", "w": "f8fbff", "m": "3c8a4c", "l": "8ed89c"}


def recoil_bolt():
    """What Recoil Shot fires, second drawing (Jay: "it looks like thors hammer flying through the air lol"): a plain
    crossbow bolt the size Tibia's own fills its tile: a thin wooden shaft, a small pointed steel head, two short
    grey vanes at the back. No block at the front, nothing beside it."""
    frames = []
    for name, deg in DIRS.items():
        c = C()
        cx, cy = 47.5, 47.5
        if deg is None:                                       # seen end on: the point and the vanes round it
            for a in (45, 135, 225, 315):
                r = math.radians(a)
                c.flat(c.stroke([(cx, cy), (cx + 3.2 * math.cos(r), cy + 3.2 * math.sin(r))], 1.2, .8), "k")
            c.lit(c.oval(cx, cy, 1.8, 1.8), ["w", "s"], "o")
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        for side in (2.6, -2.6):                              # two short vanes
            v = c.poly([P(-10, 0), P(-11, side), P(-7, side * .9), P(-5, 0)])
            c.lit(v, ["s", "k"], "o", light=(-.5, -1))            # grey goose vanes, as Tibia's own bolt wears
        shaft = c.stroke([P(-10), P(6)], 1.5, 1.5)            # thin wood
        c.lit(shaft, ["t", "d"], "o", light=(-.5, -1))
        head = c.poly([P(4, 2.6), P(12, 0), P(4, -2.6)])      # a small sharp point
        c.lit(head, ["w", "s", "k"], "o", light=(-.5, -1))
        frames.append(c)
    save("recoil_bolt", "what Recoil Shot fires: a plain crossbow bolt, thin shaft, small steel point, two short grey vanes (Fable)",
         BOLT, frames, mark="missile " + " ".join(DIRS))


ARC = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def arc_dart():
    """Forked Arc's launch (Jay: "the initial launch is a little weird"; it was the stock energy ball): a short jagged
    dart of the same violet lightning, white at the core, with a broad bright barb for a point. Every direction drawn."""
    frames = []
    for k, (name, deg) in enumerate(DIRS.items()):
        c, rng = C(), random.Random(70 + k)
        cx, cy = 47.5, 47.5
        if deg is None:
            c.lit(c.star(cx, cy, 6, 2, 6, 15), ["w", "l", "v"], "V")
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        tail = [P(-12, 0), P(-8, 3), P(-4, -3), P(1, 0)]      # two hard kinks of lightning behind the point
        m = c.stroke(tail, 1.4, 3.2)
        head = c.poly([P(0, 4.2), P(11, 0), P(0, -4.2), P(2.5, 0)])   # a broad bright barb: the front is plain
        m = m | head
        c.lit(m, ["l", "v", "V"], "o", light=(0, -1))
        c.flat((c.stroke(tail, .5, 1.4) | c.poly([P(2.5, 2), P(9, 0), P(2.5, -2)])) & m, "w")
        frames.append(c)
    save("arc_dart", "Forked Arc's launch: a short jagged dart of violet lightning, white at the core (Fable)",
         ARC, frames, mark="missile " + " ".join(DIRS))


FOLD = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def blink_fold():
    """Blink (a move, small): the air folds. A thin upright seam of violet light opens into a narrow lens the height
    of a person, white down its middle, snaps shut to a point and leaves three motes. The same picture plays where
    the Arcanist left and where they arrive."""
    F, x, y = [], 42, 40
    for i in range(7):
        c = C()
        wide = [.8, 3.2, 5.2, 4, 2, .7, 0][i]
        tall = [9, 13, 15, 15, 12, 6, 0][i]
        if wide:
            m = c.oval(x, y, wide, tall)
            c.lit(m, ["l", "v", "V"], "o", light=(0, -1))
            c.flat(c.oval(x, y, max(.6, wide * .35), tall * .8) & m, "w")
            if i in (2, 3):                                   # the seam's two bright ends
                for sy in (-1, 1):
                    c.flat(c.star(x, y + sy * tall, 3.2, 1, 4, 0), "l")
        if i >= 4:
            n = [0, 0, 0, 0, 3, 4, 3][i]
            for q in range(n):
                a = TAU * q / n + i
                d = 4 + (i - 4) * 3.5
                c.bit(x + d * math.cos(a), y + d * 1.2 * math.sin(a), "l" if q % 2 else "v", "V", 2 if i < 6 else 1)
        F.append(c)
    save("blink_fold", "Blink: a thin upright seam of violet light opens into a narrow lens, snaps shut and leaves three motes (Fable)", FOLD, F)


HAWK = {"o": "20140c", "D": "5a3a1e", "t": "9a6a38", "p": "d8b88a", "w": "fff8ea", "k": "3a2a1c"}


def feather(c, x, y, a, L, wide, bars=True, edge="o"):
    """One hawk feather: a pointed leaf of pale brown round a white quill, two dark bars across it."""
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    P = lambda along, side=0: (x + ux * along + nx * side, y + uy * along + ny * side)
    m = c.poly([P(-L), P(-L * .3, wide), P(L * .5, wide * .8), P(L), P(L * .5, -wide * .8), P(-L * .3, -wide)])
    c.lit(m, ["p", "t", "D"], edge, light=(-.4, -1))
    if bars:
        for k in (-.1, .45):
            c.flat(c.stroke([P(L * k, wide), P(L * k, -wide)], .9, .9) & m, "k")
    c.flat(c.stroke([P(-L - 1.5), P(L * .8)], .7, .7), "w")   # the quill, its bare end past the vane


def hawk_feathers():
    """Hawk's Path (a move, small): the Ranger is gone in a burst of hawk feathers. Four barred feathers fly out from
    the chest, hang turning, and drift down thinning to nothing. The same picture plays where they left and where
    they land."""
    F, x, y = [], 42, 40
    spots = [(-10, -7, 200), (9, -9, -35), (-7, 5, 150), (11, 4, 30)]
    for i in range(8):
        c = C()
        out = [.25, .7, 1, 1, 1, 1, 1, 1][i]
        fall = max(0, i - 2) * 2.0
        L = [3.5, 5, 5.5, 5.5, 5.5, 5, 4, 2.5][i]
        if i == 0:                                            # the puff they leave from
            c.lit(c.star(x, y, 7, 3, 6, 10), ["w", "p"], None)
        for q, (dx, dy, rot) in enumerate(spots):
            if i == 7 and q % 2:
                continue
            a = math.radians(rot + max(0, i - 1) * (16 if q % 2 else -13))
            fx_ = x + dx * out + (math.sin(i * .9 + q) * 1.6 if i > 2 else 0)
            fy = y + dy * out + fall
            feather(c, fx_, fy, a, L, 2.4 if i < 6 else 1.5, bars=i < 6, edge="o" if i < 6 else None)
        F.append(c)
    save("hawk_feathers", "Hawk's Path: a burst of four barred hawk feathers that hang turning and drift down (Fable)", HAWK, F)


ALL = {f.__name__: f for f in (shield_rush, shield_slam, recoil_bolt, arc_dart, blink_fold, hawk_feathers)}

if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
        print("drawn:", n)
