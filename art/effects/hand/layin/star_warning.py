"""Laying-in for star_warning (450): the Ranger's warning on tiles where light is about to fall (Falling Star, Constellation).
The lead's ruling (2026-12-23): the one-tile sun (407) is the heal ground only, so these two get a gold warning of their own.
Up to 49 play at once and it must be over inside 0.8 s: one tile, six frames. A spot of gold light on the ground and a
four-pointed star coming down onto it. Writes .local/review/fx_hand/base/star_warning.txt."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write
from redo_dec23 import blob, chunk

CX, GY = 15.5, 22.0


def star(c, y, s):
    if s < 1.5:
        chunk(c, CX - 1, y - 1, "w", "g")
        return
    pts = [(CX, y - s * 1.7), (CX + s * 0.4, y - s * 0.4), (CX + s * 1.1, y), (CX + s * 0.4, y + s * 0.4),
           (CX, y + s * 1.7), (CX - s * 0.4, y + s * 0.4), (CX - s * 1.1, y), (CX - s * 0.4, y - s * 0.4)]
    m = c.poly(pts, "l"); c.edge(m, "o")
    c.poly([(CX, y - s * 0.8), (CX + s * 0.45, y), (CX, y + s * 0.8), (CX - s * 0.45, y)], "w")


def spot(c, rx, ry, turn, core=False):
    m = blob(c, CX, GY, rx, ry, "g", turn=turn, lob=0.12, n=20)
    if rx >= 6:
        blob(c, CX, GY - 0.3, rx * 0.6, ry * 0.55, "l", turn=turn, lob=0.08, n=16)
    if core:
        blob(c, CX, GY - 0.3, rx * 0.3, ry * 0.3, "w", lob=0.05, n=12)
    c.edge(m, "o")


F = []
#       spot rx, ry      star y, size
plan = [(4, 2.2, 4, 1), (6.5, 3.4, 7, 2.6), (8.5, 4.4, 10.5, 3.8), (10.5, 5.4, 14, 5), (12, 6.2, 17.5, 6), (3, 1.6, None, 0)]
for i, (rx, ry, sy, s) in enumerate(plan):
    c = Lay(32)
    spot(c, rx, ry, i * 0.8, core=i == 5)
    if sy is not None:
        star(c, sy, s)
    else:
        for dx, dy in ((-9, -9), (8, -11), (-2, -15), (4, -6)):
            chunk(c, CX + dx, GY + dy, "l", "g")
    F.append(c)
write("star_warning", ["# star_warning (effect 450, 6 frames, one tile): light is about to fall on this tile (the Ranger's Falling",
                       "# Star and Constellation). A spot of gold light spreads on the ground while a four-pointed star comes down",
                       "# onto it, growing; the last frame is the spot alone, white-hot, with sparks, as the needles land.",
                       "# o the dark line, g gold, l pale gold, w white."],
      {"o": "5a3406", "g": "eaa41c", "l": "ffe478", "w": "ffffff"}, F)
