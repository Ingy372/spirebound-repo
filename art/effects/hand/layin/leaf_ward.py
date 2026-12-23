"""Laying-in for leaf_ward (412): where each leaf is on its circle, frame by frame. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX, CY = 41, 44


def leaf(c, x, y, ang, size, far=False):
    """A pointed leaf along ang: dark line, a lit half, a midrib; far leaves are smaller and darker."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    v = (-u[1], u[0])

    def at(s, t):
        return (x + u[0] * s + v[0] * t, y + u[1] * s + v[1] * t)

    w = size * 0.42
    outline = [at(-size, 0), at(-size * 0.3, w), at(size * 0.35, w * 0.8), at(size, 0), at(size * 0.35, -w * 0.8), at(-size * 0.3, -w)]
    m = c.poly(outline, "d" if far else "g")
    if not far:
        up = c.mask([at(-size, 0), at(-size * 0.3, -w), at(size * 0.35, -w * 0.8), at(size, 0)]) if v[1] > 0 else \
            c.mask([at(-size, 0), at(-size * 0.3, w), at(size * 0.35, w * 0.8), at(size, 0)])
        c.g[up & m] = "l"
    c.edge(m, "o")
    if size >= 4:
        c.line(at(-size * 0.7, 0), at(size * 0.6, 0), "o" if far else "d", m & ~Lay.rim(m))


def orbit(c, n, rx, ry, turn, size, ring=None):
    places = []
    for k in range(n):
        a = math.radians(360 * k / n + turn)
        places.append((math.sin(a), CX + rx * math.cos(a), CY - ry * math.sin(a), math.degrees(a) + 90))
    if ring:
        for a in range(0, 360, 2):
            x, y = CX + rx * math.cos(math.radians(a)), CY - ry * math.sin(math.radians(a))
            c.dot(round(x), round(y), ring)
            if ring == "w":
                c.dot(round(x), round(y) + 1, "l")
    for s, x, y, ang in sorted(places, reverse=True):       # far leaves first
        far = s > 0.25
        leaf(c, x, y, ang if not far else ang + 180, size * (0.75 if far else 1.0), far)


def dots(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
c = Lay(64); orbit(c, 4, 19, 13, 20, 6.5); F.append(c)
c = Lay(64); orbit(c, 6, 19, 13, 50, 6.5); F.append(c)
c = Lay(64); orbit(c, 8, 18, 12.5, 78, 6.5); dots(c, [(24, 28, "l"), (63, 58, "l")]); F.append(c)
c = Lay(64); orbit(c, 8, 16, 11.5, 108, 6.5); dots(c, [(26, 26, "w"), (62, 30, "l")]); F.append(c)
c = Lay(64); orbit(c, 8, 14, 10, 136, 6.5, ring="l"); dots(c, [(28, 24, "l"), (60, 26, "w"), (41, 22, "l")]); F.append(c)
c = Lay(64); orbit(c, 8, 14, 10, 160, 6.5, ring="w"); dots(c, [(30, 20, "w"), (58, 22, "l"), (41, 18, "w"), (24, 44, "l"), (63, 44, "l")]); F.append(c)
c = Lay(64); orbit(c, 8, 20, 15, 185, 4.4); dots(c, [(41, 44, "l"), (40, 40, "w"), (50, 48, "l")]); F.append(c)
c = Lay(64); orbit(c, 4, 21, 17, 215, 3.4); dots(c, [(34, 30, "l"), (56, 56, "g"), (41, 24, "w")]); F.append(c)
write("leaf_ward", ["# leaf_ward (effect 412, 8 frames): leaves circling a character and closing into a ward.",
                    "# o the dark line, d deep green (far leaves), g green, l the lit half and the ward's line, w white (the ward lit)."],
      {"o": "0e200e", "d": "1c531c", "g": "3c8a28", "l": "9bdc5a", "w": "f2ffe6"}, F)
