"""Laying-in for war_banner (405): the pole, and the cloth's wave in each frame. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

PX = 38                                                     # the pole's column


def pole(c, foot, top=5):
    for y in range(max(0, top), min(64, foot + 1)):
        c.dot(PX - 1, y, "o"); c.dot(PX, y, "n"); c.dot(PX + 1, y, "k"); c.dot(PX + 2, y, "o")
    if top >= 3:                                            # the gold point
        m = c.poly([(PX + 0.5, top - 6), (PX + 3, top - 1), (PX + 0.5, top + 1), (PX - 2, top - 1)], "y")
        c.edge(m, "o")
        c.dot(PX, top - 2, "w")


def cloth(c, top, length, amp, phase, lift=0.0, drop=22, tatter=0):
    """Columns of cloth out from the pole: each column's top follows a wave; lift sweeps the free end upward."""
    tops = []
    for i in range(length):
        s = i / max(1, length - 1)
        y = top + amp * s * math.sin(s * 5.5 + phase) - lift * s * s * 22
        tops.append(y)
    m = np.zeros((64, 64), bool)
    for i, y in enumerate(tops):
        s = i / max(1, length - 1)
        h = drop * (1 - 0.18 * s)
        y0, y1 = y, y + h
        if i > length - 7:                                  # the swallow tail
            notch = (i - (length - 7)) * 1.6
            mid = (y0 + y1) / 2
            for yy in range(int(round(y0)), int(round(y1)) + 1):
                if abs(yy - mid) >= notch - 1 and 0 <= yy < 64 and PX + 3 + i < 64:
                    m[yy, PX + 3 + i] = True
        else:
            for yy in range(int(round(y0)), int(round(y1)) + 1):
                if 0 <= yy < 64 and PX + 3 + i < 64:
                    m[yy, PX + 3 + i] = True
    if tatter:                                              # torn into strips along the weave, some already gone
        rs = np.random.RandomState(tatter)
        ys_, xs_ = np.mgrid[0:64, 0:64]
        strips = ((xs_ + ys_ * 2) // 4) % 2 == 0
        gone = np.kron(rs.rand(8, 8) < 0.35, np.ones((8, 8), bool))
        m &= strips & ~gone
    for i, y in enumerate(tops):
        x = PX + 3 + i
        if x >= 64:
            break
        s = i / max(1, length - 1)
        slope = amp * (math.sin(s * 5.5 + phase) + s * 5.5 * math.cos(s * 5.5 + phase)) / max(1, length - 1) - lift * 2 * s * 22 / max(1, length - 1)
        ch = "h" if slope < -0.12 else ("c" if slope > 0.12 else "r")
        col = m[:, x]
        c.g[:, x][col] = ch
        ys = np.nonzero(col)[0]
        if len(ys) > 8 and not tatter:
            c.g[ys[-3], x] = "y"                            # the gold band near the hem
            if 0.3 < s < 0.62:                              # the emblem: a gold diamond
                mid = (ys[0] + ys[-1]) // 2 - 1
                half = 4 - abs(int((s - 0.46) * (length - 1)))
                for yy in range(mid - max(0, half), mid + max(0, half) + 1):
                    c.g[yy, x] = "y"
    if not tatter:
        c.g[Lay.rim(m)] = "o"
    return m


def dust(c, r):
    for a in range(0, 180, 30):
        x, y = PX + r * math.cos(math.radians(a)) * 1.6, 62 - r * 0.5 * math.sin(math.radians(a))
        m = c.poly([(x - 2, y), (x, y - 2), (x + 2, y), (x, y + 1)], "n")
        c.edge(m, "o")


def dots(c, pts):
    for x, y, ch in pts:
        c.dot(x, y, ch)


PAL = {"o": "30080a", "c": "98101a", "r": "cc2622", "h": "f06648", "y": "f0c040", "w": "fffbe0", "k": "4a3220", "n": "8a6a48"}
KEY = "# o the dark line, c deep crimson (folds away), r crimson, h the lit fold, y gold, w white, k dark wood, n wood."
TURN = 2 * math.pi / 8


def wave(i, **kw):
    """One of the eight frames of the standing banner's wave: frame 8 would be frame 0 again."""
    c = Lay(64)
    cloth(c, 10, 22, 3.2, -i * TURN, **kw)                  # the wave runs out from the pole to the free end
    pole(c, 62, top=8)
    return c


# The game shows the banner once a second for as long as it stands (the spell session, 2026-12-23), so 405 is a wave
# that closes on itself; the planting and the tearing away are effects of their own for the first and last second.
write("war_banner", ["# war_banner (effect 405, a loop of 8, two tiles tall): the crimson banner standing, its cloth waving.",
                     "# loop", KEY], PAL, [wave(i) for i in range(8)])

F = []
c = Lay(64); cloth(c, 2, 20, 2, 0.5, lift=0.8); pole(c, 40, top=-4); F.append(c)                 # 0: coming down, cloth streaming up
c = Lay(64); cloth(c, 8, 20, 2, 1.0, lift=0.6); pole(c, 54, top=2); F.append(c)                   # 1: nearly down
c = Lay(64); cloth(c, 12, 21, 2, 1.5, lift=0.45); pole(c, 62, top=8); dust(c, 5); F.append(c)     # 2: driven in
c = Lay(64); cloth(c, 10, 23, 1.2, 0.0); pole(c, 62, top=8); dust(c, 9)                           # 3: the cloth snaps out
dots(c, [(30, 56, "n"), (50, 58, "k")]); F.append(c)
c = wave(4); dots(c, [(26, 60, "n"), (54, 61, "k")]); F.append(c)                                 # 4 to 7: into the wave, so 405 follows on
F += [wave(5), wave(6), wave(7)]
write("banner_plant", ["# banner_plant (8 frames, two tiles tall): the banner driven into the ground and snapping out; it ends in the",
                       "# standing banner's wave, so war_banner (405) follows it without a jump.", "# part", KEY], PAL, F)

F = [wave(0), wave(1, lift=-0.12)]                                                                  # 0, 1: still waving
c = Lay(64); cloth(c, 10, 21, 2.6, -2 * TURN, lift=-0.16, tatter=3); pole(c, 62, top=8); F.append(c)   # 2: the cloth goes in tatters
c = Lay(64); cloth(c, 12, 20, 2.6, -3 * TURN, lift=-0.3, tatter=5)                                  # 3: the pole goes too
for y in range(8, 63, 3):
    c.dot(PX, y, "n"); c.dot(PX + 1, y + 1, "k")
dots(c, [(48, 40, "r"), (56, 36, "c"), (44, 46, "h")]); F.append(c)
c = Lay(64)                                                                                          # 4: scraps
dots(c, [(46, 14, "r"), (52, 20, "c"), (58, 16, "r"), (44, 26, "h"), (50, 30, "c"), (56, 34, "r"), (48, 40, "c"), (PX, 20, "n"),
         (PX, 34, "k"), (PX, 48, "n"), (PX + 1, 58, "k"), (60, 28, "y"), (42, 18, "y")])
m = c.poly([(50, 24), (54, 23), (55, 27), (51, 28)], "r"); c.edge(m, "o")
m = c.poly([(44, 34), (47, 33), (48, 37), (45, 38)], "c"); c.edge(m, "o")
F.append(c)
c = Lay(64); dots(c, [(48, 30, "r"), (55, 40, "c"), (44, 44, "h"), (58, 26, "y"), (PX, 52, "n"), (50, 50, "c")]); F.append(c)   # 5: the last of it
write("banner_fall", ["# banner_fall (6 frames, two tiles tall): the standing banner torn away when its time is up; it starts in",
                      "# war_banner's first frames.", "# part", KEY], PAL, F)
