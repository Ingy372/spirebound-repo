"""Laying-in for light_needles (406): where each needle is in each frame and where it lands. Writes .local/review/fx_hand/base/.
Round 2 (the lead: nearly invisible at game size): thick shafts with a dark edge, big landing stars."""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

D = np.array([0.34, 0.94])                                  # the way they fall
STEP, LONG = 15, 17
NEEDLES = [((48, 40), 2), ((38, 52), 3), ((56, 50), 4), ((34, 60), 5), ((58, 61), 5), ((46, 60), 6), ((44, 46), 4)]


def needle(c, head, length=LONG):
    head = np.array(head, float)
    tail = head - D * length
    c.line(tail, head, "o", width=4)                        # the dark edge
    c.line(tail + D * 1, head - D * 1, "g", width=3)
    c.line(tail + D * 5, head - D * 1, "l", width=2)
    c.line(head - D * 6, head - D * 1, "w", width=2)
    c.line(tail - D * 4, tail, "d")                         # a thin tail of dark gold behind it


def star(c, at, r, turn=0.0):
    x, y = at
    for ch, k in (("o", 1.0), ("g", 0.86), ("l", 0.66), ("w", 0.4)):
        pts = []
        for i in range(16):
            a = turn + math.pi * i / 8
            rr = (r if (i // 2) % 2 == 0 else r * 0.62) * k if i % 2 == 0 else r * k * 0.3
            pts.append((x + rr * math.cos(a), y - rr * math.sin(a)))
        c.poly(pts, ch)


def spark(c, at, age):
    x, y = at
    if age == 0:
        star(c, at, 9)
    elif age == 1:
        star(c, at, 6, 0.39)
        for a in range(0, 360, 60):
            px, py = x + 10 * math.cos(math.radians(a + 20)), y - 8 * math.sin(math.radians(a + 20))
            c.dot(round(px), round(py), "l"); c.dot(round(px) + 1, round(py), "g")
    elif age == 2:
        for a in range(0, 360, 72):
            px, py = x + 12 * math.cos(math.radians(a + 50)), y - 10 * math.sin(math.radians(a + 50))
            c.dot(round(px), round(py), "g"); c.dot(round(px), round(py) + 1, "d")
        c.dot(x, y, "l"); c.dot(x + 1, y, "g")


F = []
for f in range(9):
    c = Lay(64)
    order = sorted(NEEDLES, key=lambda n: n[0][1])
    for land, when in order:
        if f > when:
            spark(c, land, f - when)
    for land, when in order:
        if f < when:
            head = np.array(land, float) - D * STEP * (when - f)
            if head[1] > -2:
                needle(c, head)
        elif f == when:
            spark(c, land, 0)
            needle(c, np.array(land, float) - D * 3, 10)    # standing in the ground for one frame
    F.append(c)
write("light_needles", ["# light_needles (effect 406, 9 frames, two tiles tall): golden needles falling at a slant and sparking where they land.",
                        "# o the dark edge, d dark gold, g gold, l pale gold, w white."],
      {"o": "5a3408", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, F)
