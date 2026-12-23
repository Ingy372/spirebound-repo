"""Laying-in for the three ground circles: sun_sigil (407), ember_sigil (417), frost_sigil (418). One tile each, flat on
the ground. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

C = 15.5


def arc(c, r, ch, a0=0, a1=360, thick=1, dashes=0):
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - C, y - C)
            if not (r - thick < d <= r):
                continue
            a = math.degrees(math.atan2(C - y, x - C)) % 360
            if not (a0 <= a <= a1):
                continue
            if dashes and int(a // dashes) % 2:
                continue
            c.dot(x, y, ch)


def ray(c, ang, r0, r1, ch, width=1):
    a = math.radians(ang)
    c.line((C + r0 * math.cos(a), C - r0 * math.sin(a)), (C + r1 * math.cos(a), C - r1 * math.sin(a)), ch, width=width)


def tick(c, ang, r0, r1, wide, ch, rim=None):
    """A wedge pointing inward from the ring: the warning circles' teeth."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    v = (-u[1], u[0])
    m = c.poly([(C + u[0] * r0 + v[0] * wide, C + u[1] * r0 + v[1] * wide), (C + u[0] * r0 - v[0] * wide, C + u[1] * r0 - v[1] * wide),
                (C + u[0] * r1, C + u[1] * r1)], ch)
    if rim:
        c.edge(m, rim)


def disc(c, r, ch):
    for y in range(32):
        for x in range(32):
            if math.hypot(x - C, y - C) <= r:
                c.dot(x, y, ch)


def dots(c, n, r, ch, turn=0):
    for k in range(n):
        a = math.radians(360 * k / n + turn)
        c.dot(round(C + r * math.cos(a)), round(C - r * math.sin(a)), ch)


# ---- the sun circle: drawn line by line, then lit
def sun(step):
    c = Lay(32)
    if step == 0:
        arc(c, 14.5, "g", 20, 130)
    elif step == 1:
        arc(c, 14.5, "g", 20, 250)
    elif step == 2:
        arc(c, 14.5, "g")
        arc(c, 6.5, "g", 0, 200)
    elif step == 3:
        arc(c, 14.5, "g"); arc(c, 6.5, "g")
        for k in range(8):
            ray(c, 45 * k, 8, 12, "g")
    elif step in (4, 5, 6):
        hot = step >= 5
        arc(c, 14.5, "d"); arc(c, 13.5, "l" if hot else "g", thick=1.6)
        arc(c, 6.5, "l" if hot else "g", thick=1.4)
        for k in range(8):
            ray(c, 45 * k + (22.5 if step == 6 else 0), 8, 12, "w" if hot and k % 2 == 0 else "l", width=2 if hot and k % 2 == 0 and step == 5 else 1)
        disc(c, 3.2, "l" if hot else "g")
        if hot:
            disc(c, 1.2, "w")
        if step == 6:
            dots(c, 4, 10, "w", 45)
    elif step == 7:
        arc(c, 14.5, "g", dashes=0); arc(c, 6.5, "g", dashes=45)
        for k in range(0, 8, 2):
            ray(c, 45 * k + 22.5, 9, 11, "g")
        c.dot(15, 15, "l"); c.dot(16, 16, "l")
    elif step == 8:
        arc(c, 14.5, "d", dashes=20); dots(c, 4, 6, "g", 30); c.dot(15, 16, "g")
    else:
        dots(c, 6, 14, "d", 15); dots(c, 3, 7, "g", 50)
    return c


write("sun_sigil", ["# sun_sigil (effect 407, 10 frames, one tile): a golden circle drawn on the ground, lines first, then lit.",
                    "# d dark gold, g gold, l pale gold, w white."],
      {"d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, [sun(i) for i in range(10)])


# ---- the warning circles: plain, flat, readable under feet; they pulse
def warn(step, teeth):
    c = Lay(32)
    if step == 0:
        arc(c, 5, "m", thick=1.5)
    elif step == 1:
        arc(c, 10, "m", thick=2)
        for k in range(teeth):
            tick(c, 360 * k / teeth + 90, 8, 5, 1.5, "m")
    elif 2 <= step <= 7:
        bright = step % 2 == 1
        arc(c, 15, "k"); arc(c, 14, "h" if bright else "m", thick=2.2); arc(c, 11.8, "k")
        for k in range(teeth):
            tick(c, 360 * k / teeth + 90, 11.5, 5 if bright else 6.5, 2.6, "h" if bright else "m", rim="k")
        if bright:
            arc(c, 13.2, "p", thick=1, dashes=30)
            disc(c, 1.5, "p")
        else:
            disc(c, 1.0, "m")
    elif step == 8:
        arc(c, 15, "k", dashes=24); arc(c, 14, "m", thick=1.5, dashes=24)
        dots(c, teeth, 8, "m", 90)
    else:
        dots(c, 8, 14, "k", 10); dots(c, teeth, 9, "m", 60)
    return c


write("ember_sigil", ["# ember_sigil (effect 417, 10 frames, one tile): an orange circle on the ground that says move. Plain and flat; it pulses.",
                      "# k the dark edge, m orange, h bright orange, p pale (the pulse)."],
      {"k": "7a2a08", "m": "e8641e", "h": "ff9a2a", "p": "ffe07a"}, [warn(i, 4) for i in range(10)])
write("frost_sigil", ["# frost_sigil (effect 418, 10 frames, one tile): the warning circle in teal, six teeth for a snow star.",
                      "# k the dark edge, m teal, h bright teal, p pale (the pulse)."],
      {"k": "0e4a5a", "m": "22a8b4", "h": "5ee0e0", "p": "dafcff"}, [warn(i, 6) for i in range(10)])
