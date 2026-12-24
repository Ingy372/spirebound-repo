"""Second drawing of the two single-target rank looks that could not be seen in the game (2026-12-24): Frost Strike
(442, 443) and Ember Strike (430, 431). Filmed, both sat inside the stock ice block and the stock fire pillar in the
same colours. These stand above the stock effect instead: tall, a dark line round them, a white-hot face. All four
are two-tile frames now (rank 2 reaches about a tile above the target, rank 3 a tile and a half).

  frost_burst / frost_burst3   ice spikes shoot up through the block: three at rank 2, five and taller at rank 3
  ember_burst / ember_burst3   white-hot tongues of flame leap above the pillar: three at rank 2, five at rank 3
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from ranks_va import P, tooth
from redo_dec23 import chunk, flame

ICE = {"o": "0a1a44", "d": "2452c8", "m": "5aa0ee", "l": "d8f2ff", "w": "ffffff"}
FIRE = {"o": "5a0c04", "r": "e03a0c", "a": "ff9a1e", "y": "ffe45a", "w": "ffffff"}
RISE = [0.35, 0.8, 1, 1, 0.7, 0]


def frost(big):
    cx, cy, o = P(64)
    bx, by = cx - 3, cy + 9
    sp = [(0, 40, 11, -2), (-10, 28, 8, -7), (10, 26, 8, 7)]
    if big:
        sp = [(0, 50, 13, -2), (-11, 40, 10, -8), (11, 38, 10, 8), (-17, 24, 8, -9), (15, 22, 8, 7)]
    F = []
    for i in range(6):
        c = Lay(64)
        for dx, h, w, lean in sorted(sp, key=lambda s: -abs(s[0])):       # outer ones first, the tall one in front
            hh = h * RISE[i]
            if hh >= 3:
                tooth(c, bx + dx, by, hh, w, lean * RISE[i], lit="d", top="d", dark="d", edge="o")
                if hh >= 8:                                                # the lit face: a white blade inside, two pixels or more
                    c.poly([(bx + dx - w * 0.32, by - 1), (bx + dx + lean * RISE[i] * 0.8, by - hh * 0.8), (bx + dx + w * 0.05, by - 1)], "w")
                    c.poly([(bx + dx - w * 0.32, by - 1), (bx + dx - w * 0.12, by - hh * 0.4), (bx + dx - w * 0.1, by - 1)], "l")
        if i in (2, 3):                                                    # glints off the tips
            for dx, h, w, lean in sp[:3]:
                chunk(c, bx + dx + lean - 4, max(1, by - h - 3 - (i - 2) * 2), "w", "d")
        if i == 4:
            for dx, h, w, lean in sp:
                chunk(c, bx + dx + lean - 1, by - h - 3, "l", "d")
        if i == 5:
            for dx, h, w, lean in sp:
                chunk(c, bx + dx + lean * 1.3 - 1, by - h * 0.8, "m", "o")
                chunk(c, bx + dx * 1.2 - 1, by - h * 0.35, "l", "d")
        F.append(c)
    return F


def ember(big):
    cx, cy, o = P(64)
    bx, by = cx - 3, cy + 10
    tg = [(0, 40, 12, -2), (-10, 27, 9, -5), (10, 25, 9, 5)]
    if big:
        tg = [(0, 50, 15, -3), (-11, 40, 11, -6), (11, 37, 11, 6), (-18, 24, 8, -7), (15, 22, 8, 5)]
    F = []
    for i in range(6):
        c = Lay(64)
        for k, (dx, h, w, lean) in enumerate(sorted(tg, key=lambda s: -abs(s[0]))):
            hh = h * RISE[i]
            if hh >= 3:
                ln = lean + (1.5 if (i + k) % 2 else -1.5)
                flame(c, bx + dx, by, hh, w, ln, chars="ayy", edge="o")
                if hh >= 12:                                               # a white-hot heart, never a hairline
                    flame(c, bx + dx, by - 1, hh * 0.5, max(3.5, w * 0.42), ln * 0.5, chars="www", edge="w")
        if i in (2, 3, 4):                                                 # embers thrown above the tips
            for dx, h, w, lean in tg[:3]:
                chunk(c, bx + dx * 1.3 + lean - 1, max(1, by - h - 3 - (i - 2) * 3), "y", "r")
        if i == 5:
            for dx, h, w, lean in tg:
                chunk(c, bx + dx * 1.2 - 1, by - h * 0.85, "a", "o")
                chunk(c, bx + dx - 1, by - h * 0.4, "y", "r")
        F.append(c)
    return F


SETS = [
    ("frost_burst", 442, frost, ICE, False, "Frost Strike rank 2: three ice spikes shoot up through the hit and stand above it."),
    ("frost_burst3", 443, frost, ICE, True, "Frost Strike rank 3: five ice spikes, the middle one a tile and a half tall."),
    ("ember_burst", 430, ember, FIRE, False, "Ember Strike rank 2: three white-hot tongues of flame leap above the hit."),
    ("ember_burst3", 431, ember, FIRE, True, "Ember Strike rank 3: five tongues, the middle one a tile and a half tall."),
]

if __name__ == "__main__":
    for name, eid, fn, pal, big, what in SETS:
        write(name, [f"# {name} (effect {eid}, 6 frames, two tiles). {what}"], pal, fn(big))
