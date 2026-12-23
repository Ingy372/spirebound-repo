"""Laying-in for lance_arrow (a missile): the long golden-green arrow, east and north-east. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write


def arrow(deg):
    c = Lay(32)
    a = math.radians(deg)
    L = 15.5 if deg == 0 else 17.0                          # half its length (the diagonal a little more: its pixels step)

    def at(u, v):                                           # u along the flight (the tip at +L), v across it
        return (15.5 + u * math.cos(a) + v * math.sin(a), 15.5 - u * math.sin(a) + v * math.cos(a))

    for u0, u1 in ((-L, -L + 2.5), (-L + 4.5, -L + 8)):      # the trail: broken strokes of green light, a dark edge
        c.line(at(u0, 0), at(u1, 0), "d", width=4)
        c.line(at(u0, 0), at(u1, 0), "n", width=3)
        c.line(at(u0 + 0.5, 0), at(u1, 0), "e", width=2)
        c.line(at(u0 + 1.5, 0), at(u1, 0), "w")
    for s in (-1, 1):                                       # the fletching: two green feathers swept back
        m = c.poly([at(-L + 6, s * 5.2), at(-L + 10, s * 5.2), at(-L + 14.5, s * 0.8), at(-L + 9, s * 0.8)], "n")
        c.g[c.mask([at(-L + 7.5, s * 4), at(-L + 10, s * 4), at(-L + 13, s * 1.2), at(-L + 10.5, s * 1.2)]) & m] = "e"
        c.edge(m, "d")
    c.line(at(-L + 8, 0), at(L - 6, 0), "o", width=4)        # the shaft: dark line, gold, a pale top
    c.line(at(-L + 9, 0), at(L - 6, 0), "g", width=2)
    c.line(at(-L + 12, -0.5), at(L - 7, -0.5), "l")
    m = c.poly([at(L - 9.5, -5), at(L, 0), at(L - 9.5, 5), at(L - 6.5, 0)], "l")      # the broad head
    c.g[c.mask([at(L - 9.5, 5), at(L, 0), at(L - 6.5, 0)]) & m] = "g"
    c.edge(m, "o")
    c.line(at(L - 5.5, 0), at(L - 2, 0), "w", width=2)
    return c


write("lance_arrow", ["# lance_arrow (a missile, one tile): the long golden arrow with green feathers and a trail of green light.",
                      "# missile e ne",
                      "# o the dark line, g gold, l pale gold, w white, d dark green, n green, e pale green."],
      {"o": "3a2808", "g": "e8a81c", "l": "ffe070", "w": "fffbe0", "d": "14441a", "n": "4cae30", "e": "b0ee5c"}, [arrow(0), arrow(45)])
