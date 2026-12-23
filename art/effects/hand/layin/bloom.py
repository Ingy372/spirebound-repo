"""Laying-in for bloom (414): where each petal lies, frame by frame. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX, CY = 44, 44


def petal(c, ang, r0, r1, wide, body="l", rim="g", core="w", centre=(CX, CY)):
    """A pointed petal from r0 to r1 along ang (degrees): rim, body, a core down its middle."""
    a = math.radians(ang)
    u = (math.cos(a), -math.sin(a))
    v = (-u[1], u[0])
    cx, cy = centre

    def at(r, s):
        return (cx + u[0] * r + v[0] * s, cy + u[1] * r + v[1] * s)

    ln = r1 - r0
    m = c.poly([at(r0, 0), at(r0 + ln * 0.3, wide * 0.8), at(r0 + ln * 0.55, wide), at(r0 + ln * 0.8, wide * 0.6), at(r1, 0),
                at(r0 + ln * 0.8, -wide * 0.6), at(r0 + ln * 0.55, -wide), at(r0 + ln * 0.3, -wide * 0.8)], body)
    c.edge(m, rim)
    if core and wide >= 2.5:
        c.line(at(r0 + ln * 0.25, 0), at(r0 + ln * 0.78, 0), core, m & ~Lay.rim(m), width=2 if wide >= 4 else 1)
    return m


def heart(c, r, spark=False):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                c.dot(CX + dx, CY + dy, "y" if dx * dx + dy * dy < r * r - 1 or r < 2 else "o")
    if spark:
        for i in range(-r - 2, r + 3):
            c.dot(CX + i, CY, "w")
            c.dot(CX, CY + i, "w")
    else:
        c.dot(CX, CY, "w")


def flower(r_front, r_back=0, wide=5.0, turn=0.0, gap=0.0, spark=False, heart_r=3):
    c = Lay(64)
    if r_back:
        for k in range(6):
            petal(c, 30 + 60 * k + turn, 2 + gap, r_back + gap, wide * 0.9, body="g", rim="d", core="l")
    for k in range(6):
        petal(c, 60 * k + turn, 1 + gap, r_front + gap, wide)
    if heart_r:
        heart(c, heart_r, spark)
    return c


def motes(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


F = []
c = Lay(64)                                                 # 0: the bud
for ang, r in ((90, 7), (60, 5), (120, 5)):
    petal(c, ang, 0, r, 2.4, core=None)
heart(c, 1)
F.append(c)
F.append(flower(9, 0, 3.2, heart_r=2))                      # 1: opening
c = flower(14, 15, 4.4)                                     # 2
motes(c, [(28, 30, "w"), (62, 34, "l"), (34, 60, "w")])
F.append(c)
c = flower(18, 19, 5.4)                                     # 3: full
motes(c, [(24, 26, "w"), (63, 28, "l"), (30, 62, "w"), (62, 60, "l")])
F.append(c)
c = flower(18, 19, 5.4, spark=True)                         # 4: the heart flares
motes(c, [(22, 22, "l"), (63, 24, "w"), (27, 63, "l"), (63, 62, "w"), (46, 20, "w")])
F.append(c)
c = flower(15, 16, 5.0, turn=8, gap=3)                      # 5: the petals let go
motes(c, [(20, 30, "w"), (62, 20, "l"), (46, 16, "w")])
F.append(c)
c = Lay(64)                                                 # 6: drifting out, turning
for k in range(6):
    a = math.radians(60 * k + 20)
    petal(c, 60 * k + 50, -5, 5, 3.6, centre=(CX + 16 * math.cos(a), CY - 15 * math.sin(a)))
for k in range(3):
    a = math.radians(120 * k + 80)
    petal(c, 120 * k + 130, -3, 4, 2.6, body="g", rim="d", core="l", centre=(CX + 9 * math.cos(a), CY - 9 * math.sin(a)))
heart(c, 2)
F.append(c)
c = Lay(64)                                                 # 7: small and far
for k in range(6):
    a = math.radians(60 * k + 35)
    petal(c, 60 * k + 95, -3, 4, 2.6, centre=(CX + 18 * math.cos(a) * (0.9 if k % 2 else 1), CY - 17 * math.sin(a) + (3 if k in (3, 4, 5) else 0)),
          core=None)
motes(c, [(46, 44, "y"), (45, 44, "w"), (40, 36, "l"), (54, 50, "l"), (36, 52, "w")])
F.append(c)
c = Lay(64)                                                 # 8: the last petals
for x, y, ang in ((30, 34, 20), (60, 40, 140), (40, 60, 80), (56, 24, 250)):
    petal(c, ang, -2, 3, 1.8, core=None, centre=(x, y))
motes(c, [(46, 44, "w"), (26, 50, "l"), (62, 56, "w"), (44, 22, "l"), (34, 44, "g")])
F.append(c)
write("bloom", ["# bloom (effect 414, 9 frames): a flower of green-white light opening and letting go its petals.",
                "# w white, l pale green, g green, d deep green (the back petals' rim), y the yellow heart, o its ring."],
      {"w": "f6fff2", "l": "aeeb96", "g": "4fb848", "d": "2a7d36", "y": "ffe45c", "o": "c98a1a"}, F)
