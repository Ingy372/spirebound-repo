"""Laying-in for light_needles (406): where each needle is in each frame and where it lands. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

D = np.array([0.34, 0.94])                                  # the way they fall
STEP, LONG = 15, 13
NEEDLES = [((50, 42), 2), ((42, 52), 3), ((56, 50), 4), ((37, 60), 5), ((59, 61), 5), ((48, 61), 6), ((45, 45), 4), ((54, 58), 6)]   # where, and in which frame


def needle(c, head, length=LONG):
    head = np.array(head, float)
    tail = head - D * length
    c.line(tail, head - D * length * 0.55, "d")
    c.line(head - D * length * 0.6, head - D * 3, "g", width=2)
    c.line(head - D * length * 0.45, head - D * 2, "l")
    c.line(head - D * 3, head, "w", width=2)
    c.dot(round(head[0]), round(head[1]), "w")


def spark(c, at, age):
    x, y = at
    if age == 0:                                            # the strike: a four-pointed star
        for i in range(-4, 5):
            c.dot(x + i, y, "l" if abs(i) > 2 else "w")
            c.dot(x, y + i, "l" if abs(i) > 2 else "w")
        for i in (-1, 1):
            for j in (-1, 1):
                c.dot(x + i, y + j, "l")
                c.dot(x + 2 * i, y + 2 * j, "g")
    elif age == 1:                                          # thrown sparks
        for dx, dy, ch in ((-5, -2, "l"), (5, -3, "l"), (-3, 3, "g"), (4, 3, "g"), (0, -6, "w"), (-6, 1, "d"), (6, 1, "d"), (0, 0, "w"),
                           (1, 0, "l"), (-1, 0, "l")):
            c.dot(x + dx, y + dy, ch)
    elif age == 2:
        for dx, dy, ch in ((-7, -3, "g"), (7, -5, "g"), (0, -9, "l"), (0, 0, "d")):
            c.dot(x + dx, y + dy, ch)


F = []
for f in range(9):
    c = Lay(64)
    for land, when in NEEDLES:
        if f < when:
            head = np.array(land, float) - D * STEP * (when - f)
            if head[1] > -2:
                needle(c, head)
        elif f == when:
            needle(c, land, 8)                              # standing in the ground for one frame
            spark(c, land, 0)
        else:
            spark(c, land, f - when)
    F.append(c)
write("light_needles", ["# light_needles (effect 406, 9 frames, two tiles tall): thin golden needles falling at a slant and sparking where they land.",
                        "# w white (the point), l pale gold, g gold, d dark gold (the tail)."],
      {"w": "fffbe0", "l": "ffe070", "g": "e8a81c", "d": "a86a10"}, F)
