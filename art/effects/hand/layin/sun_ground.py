"""Laying-in for sun_sigil, second design (effect 407: Sanctified Ground's tile, and the Ranger's warning mark): a lumpy
bed of gold light on the ground with a half sun and its rays coming up out of it. Jay sent the drawn circle back ("another strange
one"); no circle, no lines: lumps and blocks in Tibia's manner. Writes .local/review/fx_hand/base/sun_sigil.txt."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX, GY = 15.5, 24.0


def bed(c, rx, ry, turn=0.0, core=True):
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        k = 1 + 0.16 * math.sin(5 * a + turn) + 0.08 * math.sin(9 * a + turn * 2)
        pts.append((CX + rx * k * math.cos(a), GY - ry * k * math.sin(a)))
    m = c.poly(pts, "g")
    c.poly([(CX + (x - CX) * 0.62, GY + (y - GY) * 0.55 - 0.5) for x, y in pts], "l")
    if core:
        c.poly([(CX + (x - CX) * 0.3 - 1, GY + (y - GY) * 0.25 - 0.5) for x, y in pts], "w")
    c.poly([(CX + (x - CX) * 0.9 + 1, GY + (y - GY) * 0.5 + ry * 0.55) for x, y in pts[15:27]], "d")
    c.edge(m, "o")
    return m


def shaft(c, x, h, w, pale=True):
    """A block of light standing on the bed: dark line, gold, a pale core, a cut top."""
    if h < 3:
        return
    top = GY - 2 - h
    m = c.poly([(x - w / 2, GY - 2), (x - w / 2, top + 2), (x - w / 2 + 1, top), (x + w / 2 - 1, top + 1), (x + w / 2, top + 3), (x + w / 2, GY - 2)], "g")
    c.edge(m, "o")
    if pale and w >= 3:
        c.line((x - w / 2 + 1, GY - 3), (x - w / 2 + 1, top + 2), "l")
        c.line((x, GY - 3), (x, top + 3), "w" if w >= 4 else "l")
        c.line((x + w / 2 - 1, GY - 3), (x + w / 2 - 1, top + 4), "d")


def motes(c, pts, ch="l"):
    for x, y in pts:
        c.dot(int(CX + x), int(GY + y), ch)
        c.dot(int(CX + x), int(GY + y) + 1, "g")


def rays(c, lens, dome):
    """A sun coming up out of the bed: a half disc and tapered rays of light fanned over it."""
    for a, L in zip((18, 52, 90, 128, 162), lens):
        if L < 3:
            continue
        r = math.radians(a)
        u = (math.cos(r), -math.sin(r)); q = (-u[1], u[0])
        r0 = dome + 1.5
        b0 = (CX + u[0] * r0, GY - 3 + u[1] * r0)
        tip = (CX + u[0] * (r0 + L), GY - 3 + u[1] * (r0 + L))
        w = 2.2 if L > 7 else 1.5
        m = c.poly([(b0[0] + q[0] * w, b0[1] + q[1] * w), tip, (b0[0] - q[0] * w, b0[1] - q[1] * w)], "g")
        c.edge(m, "o")
        c.line(b0, (CX + u[0] * (r0 + L * 0.55), GY - 3 + u[1] * (r0 + L * 0.55)), "l")
    if dome >= 2:
        pts = [(CX + dome * math.cos(math.radians(t)), GY - 3 - dome * math.sin(math.radians(t))) for t in range(0, 181, 15)]
        m = c.poly(pts, "l"); c.edge(m, "o")
        c.poly([(CX + (x - CX) * 0.55 - 0.5, GY - 3 + (y - GY + 3) * 0.55) for x, y in pts], "w")


R = [None, None, ((0, 3, 4, 3, 0), 3), ((4, 7, 9, 7, 4), 4.5), ((6, 11, 8, 11, 6), 5.5), ((8, 7, 13, 7, 8), 6), ((5, 11, 9, 11, 5), 5.5),
     ((3, 6, 7, 6, 3), 4), None, None]
F = []
for i in range(10):
    c = Lay(32)
    if i == 0:
        for dx in (-5, 0, 5):
            m = c.poly([(CX + dx - 2, GY), (CX + dx, GY - 2), (CX + dx + 2, GY), (CX + dx, GY + 2)], "l"); c.edge(m, "o")
    elif i == 1:
        bed(c, 8, 3.2, 0.4, core=False)
    elif i <= 7:
        bed(c, [0, 0, 11, 13, 13.5, 13.5, 13, 11][i], [0, 0, 4, 5, 5.2, 5.2, 5, 4][i], i * 0.9)
    elif i == 8:
        bed(c, 8, 2.6, 2.0, core=False)
    if R[i]:
        rays(c, *R[i])
    if 3 <= i <= 6:
        motes(c, [((-13, -14), (4, -23), (13, -12)), ((-12, -18), (5, -24), (13, -17)), ((-6, -23), (12, -20), (-14, -10)), ((-5, -24), (13, -9), (-13, -19))][i - 3])
    if i == 7:
        motes(c, [(-8, -14), (-1, -19), (6, -13), (-11, -8), (11, -9)])
    if i == 8:
        motes(c, [(-8, -17), (-1, -22), (6, -16), (3, -10), (-5, -9)])
    if i == 9:
        motes(c, [(-8, -20), (0, -24), (6, -19)], "g")
        for dx in (-6, 5):
            c.dot(int(CX + dx), int(GY), "d")
    F.append(c)
write("sun_sigil", ["# sun_sigil (effect 407, 10 frames, one tile): hallowed ground. A lumpy bed of gold light breaks out of the",
                    "# ground, a half sun comes up out of it with five tapered rays that pulse, then lifts off as motes. Second design",
                    "# (2026-12-23): Jay sent the drawn gold circle back; no circle or thin line here, lumps and blocks.",
                    "# o the dark line, d dark gold, g gold, l pale gold, w white."],
      {"o": "4e2e08", "d": "a86a10", "g": "e8a81c", "l": "ffe070", "w": "fffbe0"}, F)
