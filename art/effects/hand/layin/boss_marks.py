"""Laying-in for the two boss marks (2026-12-23, the lead's decision: boss warnings get their own effects, apart from
any spell's): boss_danger (448, leave this tile) and boss_safe (449, stand here). Up to twenty and more play at once,
on grass, stone and cave floor, and they must differ in shape as well as colour (colour-blind players): danger is four
dark-edged red fangs closing on the middle of the tile, all points; safe is one round lump of pale light lying still,
no points at all. Writes .local/review/fx_hand/base/<name>.txt.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from redo_dec23 import blob, chunk

C = 15.5


def fangs(c, r_in, half=6.5, base=17.0, bright=False):
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        u = (math.cos(r), -math.sin(r)); q = (-u[1], u[0])
        b = (C + u[0] * base, C + u[1] * base)
        tip = (C + u[0] * r_in, C + u[1] * r_in)
        m = c.poly([(b[0] + q[0] * half, b[1] + q[1] * half), tip, (b[0] - q[0] * half, b[1] - q[1] * half)], "r")
        c.edge(m, "k")
        mid = (C + u[0] * (r_in + 3), C + u[1] * (r_in + 3))
        c.poly([(b[0] + q[0] * half * 0.45, b[1] + q[1] * half * 0.45), mid, (b[0] - q[0] * half * 0.45, b[1] - q[1] * half * 0.45)], "a")
        if bright:
            c.line((C + u[0] * (r_in + 5), C + u[1] * (r_in + 5)), (C + u[0] * (base - 5), C + u[1] * (base - 5)), "y", width=2)


def danger():
    F = []
    #        how far the points stop from the middle, bright, the flash in the middle
    plan = [(9, False, 0), (5, False, 0), (2.5, True, 3.2), (4, True, 2.2), (6, False, 0), (5, False, 0), (2.5, True, 3.2), (4, True, 2.2),
            (6, False, 0), (13, False, 0)]
    for i, (r_in, bright, flash) in enumerate(plan):
        c = Lay(32)
        fangs(c, r_in, half=6.5 if i < 9 else 3.0, bright=bright)
        if flash:
            m = blob(c, C, C, flash, flash, "y", lob=0.1, n=16); c.edge(m, "a")
            if flash > 3:
                chunk(c, C - 1, C - 1, "w")
        F.append(c)
    write("boss_danger", ["# boss_danger (effect 448, 10 frames, one tile): a boss's mark on a tile about to be hit. Leave this tile.",
                          "# Four dark-edged red fangs reach in from the corners and snap shut on the middle twice a second, a yellow",
                          "# flash where they meet. All points and corners, so it differs from boss_safe by shape as well as colour.",
                          "# k the dark edge, r red, a orange, y yellow, w white."],
          {"k": "3c0806", "r": "cc1e10", "a": "f6701a", "y": "ffd23a", "w": "ffffff"}, F)


def safe():
    GY = 17.0
    F = []
    plan = [(8, 5.5), (11.5, 8), (13, 9.2), (13.5, 9.6), (13.5, 9.6), (13, 9.2), (13, 9.2), (13.5, 9.6), (13.5, 9.6), (5, 3.2)]
    motes = {3: [(-7, -8)], 4: [(-7, -11), (6, -7)], 5: [(-7, -14), (6, -10)], 6: [(6, -13), (0, -9)], 7: [(0, -12)], 8: [(0, -15)]}
    for i, (rx, ry) in enumerate(plan):
        c = Lay(32)
        m = blob(c, C, GY, rx, ry, "g", lob=0.04, n=32)
        blob(c, C, GY - 0.5, rx * 0.74, ry * 0.72, "l", lob=0.04, n=28)
        if rx >= 11:
            blob(c, C - 0.5, GY - 1, rx * 0.42, ry * 0.4, "w", lob=0.03, n=20)
        c.edge(m, "k")
        for mx, my in motes.get(i, []):
            chunk(c, C + mx, GY + my, "w", "g")
        F.append(c)
    write("boss_safe", ["# boss_safe (effect 449, 10 frames, one tile): a boss's mark on the safe place. Stand here.",
                        "# One round lump of pale light lying on the tile, white in the middle, breathing very slightly, two motes",
                        "# drifting up. Round and still, with no point anywhere, so it differs from boss_danger by shape as well",
                        "# as colour; pale and bright so it shows on grass, stone and cave floor.",
                        "# k the edge, g mint, l pale mint, w white."],
          {"k": "0e5c48", "g": "3fcf9a", "l": "bdfce0", "w": "ffffff"}, F)


if __name__ == "__main__":
    danger(); safe()
