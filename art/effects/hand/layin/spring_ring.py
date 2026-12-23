"""Laying-in for spring_ring (two tiles, 6 frames): a ring of water rising round the party, drops thrown. Writes .local/review/fx_hand/base/."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

CX = 40


def ring(c, cy, rx, ry, h, wave=0.0, phase=0.0, dashes=0, foam=True):
    """A wall of water standing h high with a wavy crest: the far half first (deep), then the near half."""
    for near in (False, True):
        cols = {}
        for a10 in range(0, 3600, 3):
            a = a10 / 10
            if (math.sin(math.radians(a)) < 0) != near:
                continue
            if dashes and int(a // dashes) % 2:
                continue
            x = int(round(CX + rx * math.cos(math.radians(a))))
            y = cy - ry * math.sin(math.radians(a))
            hh = h + wave * math.sin(math.radians(a * 5 + phase))
            cols.setdefault(x, []).append((y, hh))
        for x, v in cols.items():
            y1 = int(round(max(y for y, _ in v)))
            y0 = int(round(min(y - hh for y, hh in v)))
            for y in range(y0, y1 + 1):
                if near:
                    ch = "o" if y in (y0, y1) else ("w" if (y == y0 + 1 and foam) else ("l" if y <= y0 + 3 else ("b" if y < y1 - 1 else "d")))
                else:
                    ch = "o" if y in (y0, y1) else ("b" if (y == y0 + 1 or (x % 6 < 2 and y < y1 - 2)) else "d")
                if 0 <= x < 64 and 0 <= y < 64:
                    c.dot(x, y, ch)
            if near and h >= 6 and x % 5 == 0 and y1 - y0 > 6:       # runs of light down the face
                for y in range(y0 + 3, y1 - 2):
                    c.dot(x, y, "l")


def drop(c, x, y, big=True):
    if big:
        for dx, dy, ch in ((0, -2, "o"), (-1, -1, "o"), (0, -1, "l"), (1, -1, "o"), (-2, 0, "o"), (-1, 0, "w"), (0, 0, "l"), (1, 0, "b"), (2, 0, "o"),
                           (-2, 1, "o"), (-1, 1, "l"), (0, 1, "b"), (1, 1, "b"), (2, 1, "o"), (-1, 2, "o"), (0, 2, "o"), (1, 2, "o")):
            c.dot(x + dx, y + dy, ch)
    else:
        c.dot(x, y - 1, "l"); c.dot(x, y, "w"); c.dot(x + 1, y, "b"); c.dot(x, y + 1, "b")


def splash(c, x, y):
    for dx in (-3, -2, 2, 3):
        c.dot(x + dx, y, "b")
    for dx in (-1, 0, 1):
        c.dot(x + dx, y, "l")
    c.dot(x - 2, y - 1, "l"); c.dot(x + 2, y - 1, "l"); c.dot(x, y - 2, "w")


F = []
c = Lay(64); ring(c, 48, 21, 11, 2, foam=False); F.append(c)
c = Lay(64); ring(c, 48, 21, 11, 6, wave=1.5, phase=0); drop(c, 20, 30, False); drop(c, 58, 28, False); F.append(c)
c = Lay(64); ring(c, 48, 21, 11, 11, wave=2.5, phase=70); drop(c, 18, 22); drop(c, 60, 20); drop(c, 40, 14, False); drop(c, 30, 18, False); F.append(c)
c = Lay(64); ring(c, 48, 21, 11, 14, wave=3.0, phase=150); drop(c, 16, 14); drop(c, 60, 12); drop(c, 40, 6); drop(c, 28, 10, False); drop(c, 52, 9, False); F.append(c)
c = Lay(64); ring(c, 48, 21, 11, 4, wave=2.0, phase=230); splash(c, 30, 60); splash(c, 52, 61); drop(c, 16, 20); drop(c, 61, 22); drop(c, 40, 12); drop(c, 27, 8, False); drop(c, 53, 14, False); drop(c, 34, 30, False); F.append(c)
c = Lay(64)
for x, y in ((20, 50), (60, 48), (40, 58), (30, 40), (52, 40)):
    splash(c, x, y)
drop(c, 40, 34, False); drop(c, 22, 36, False); drop(c, 58, 34, False)
F.append(c)
write("spring_ring", ["# spring_ring (two tiles, 6 frames): a ring of spring water rising round the party and falling as thrown drops.",
                      "# o the dark line, d deep water, b water, l pale water, w white foam."],
      {"o": "0c2e5a", "d": "1a5aa6", "b": "2e94e0", "l": "8ad6ff", "w": "f4fdff"}, F)
