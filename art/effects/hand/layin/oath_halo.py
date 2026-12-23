"""Laying-in for oath_halo (403): the gold ring's size and height, frame by frame. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX = 46


def ring(c, cy, rx, ry, thick, dashes=0, studs=False, glint=None):
    for y in range(64):
        for x in range(64):
            dx, dy = x + 0.5 - CX - 0.5, y + 0.5 - cy - 0.5
            v = math.hypot(dx / rx, dy / ry)
            tin = max(1.0, thick * 0.8)                      # nearly as thick at the front and back as at the sides
            vin = math.hypot(dx / max(0.5, rx - thick), dy / max(0.5, ry - tin))
            if not (v <= 1.0 and vin >= 1.0):
                continue
            band = 1 - thick / rx
            a = math.degrees(math.atan2(-dy, dx)) % 360
            if dashes and int(a // dashes) % 2:
                continue
            back = dy < 0                                    # the far side of the ring, behind the fighter
            f = min(1.0, max(0.0, (v - band) / (1 - band)))
            if back:
                ch = "d" if (f > 0.6 or thick < 2) else "g"
            else:
                ch = "d" if f > 0.7 and thick >= 3 else ("l" if f < 0.4 and thick >= 2 else "g")
            c.dot(x, y, ch)
    if studs:
        for a in (200, 250, 290, 340):                       # four studs on the near side: the guard taken up
            x, y = CX + (rx - thick / 2) * math.cos(math.radians(a)), cy - (ry - thick / 2 * ry / rx) * math.sin(math.radians(a))
            m = c.poly([(x, y - 3.4), (x + 3.4, y), (x, y + 3.4), (x - 3.4, y)], "l")      # a stud set on the band
            c.edge(m, "o")
            c.dot(round(x), round(y), "w")
            c.dot(round(x) + 1, round(y) + 1, "g")
    if glint:
        gx, gy = glint
        for i in range(-3, 4):
            c.dot(gx + i, gy, "w")
            c.dot(gx, gy + i, "w")


def dots(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
c = Lay(64); ring(c, 49, 17.5, 9.5, 1.6, dashes=24); F.append(c)
c = Lay(64); ring(c, 49, 17, 9, 3.0); dots(c, [(24, 42, "l"), (62, 60, "l")]); F.append(c)
c = Lay(64); ring(c, 48, 15.5, 8.2, 4.4); dots(c, [(26, 36, "w"), (63, 38, "l"), (32, 60, "g")]); F.append(c)
c = Lay(64); ring(c, 47, 14, 7.4, 5.4, studs=True); dots(c, [(28, 32, "l"), (62, 34, "w")]); F.append(c)
c = Lay(64); ring(c, 47, 14, 7.4, 5.4, studs=True, glint=(35, 49)); dots(c, [(30, 28, "w"), (60, 30, "l"), (46, 26, "l")]); F.append(c)
c = Lay(64); ring(c, 41, 13.5, 7, 4.0, glint=(59, 42)); dots(c, [(32, 24, "l"), (58, 24, "w"), (40, 56, "g"), (52, 57, "g")]); F.append(c)
c = Lay(64); ring(c, 34, 13, 6.6, 2.0, dashes=30); dots(c, [(34, 20, "w"), (56, 18, "l"), (44, 46, "g"), (48, 24, "l")]); F.append(c)
c = Lay(64); dots(c, [(34, 30, "l"), (58, 28, "l"), (46, 22, "w"), (40, 34, "g"), (52, 34, "g"), (32, 22, "d"), (60, 20, "d"), (46, 16, "l")]); F.append(c)
write("oath_halo", ["# oath_halo (effect 403, 8 frames): a gold ring closing round the fighter, a guard taken up.",
                    "# o the dark line (studs), d dark gold, g gold, l pale gold, w white."],
      {"o": "4e2e08", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, F)
