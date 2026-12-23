"""Laying-in for ember_pillar (410). The outline of every frame is written by hand below, row by row (the columns
each row of flame covers); this only fills the bands of heat inside it. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write


SX, SY, CX = 1.4, 1.8, 46          # the outlines below were written on a 32 grid; the effect is two tiles tall as today


def place(x, y):
    return int(round(CX + (x - 15.5) * SX)), int(round(63 - (31 - y) * SY))


def flame(rows, bands, cinders=(), open_foot=True):
    from PIL import Image
    c = Lay(64)
    m = np.zeros((34, 32), np.uint8)                        # two spare rows below so the foot stays full width
    for y, spans in rows.items():
        for s in str(spans).split(","):
            a, _, b = s.strip().partition("-")
            m[y, int(a):int(b or a) + 1] = 255
    if open_foot:
        m[32:] = m[31]
    big = Image.fromarray(m).resize((round(32 * SX), round(34 * SY)), Image.BILINEAR)
    big = np.array(big) >= 128
    full = np.zeros((64, 64), bool)
    x0, y0 = int(round(CX - 15.5 * SX)), 63 - int(round(31 * SY))
    for y, x in zip(*np.nonzero(big)):
        if 0 <= y + y0 < 64 and 0 <= x + x0 < 64:
            full[y + y0, x + x0] = True
    left, depth = full.copy(), 0
    while left.any():
        p = np.pad(left, 1)
        if open_foot:
            p[-1, :] = p[-2, :]                             # the flame comes out of the ground: no rim along its foot
        inside = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        rim = left & ~inside
        if not rim.any():
            rim = left
        c.g[rim] = bands[min(depth, len(bands) - 1)]
        left &= ~rim
        depth += 1
    for x, y, ch in cinders:
        c.dot(*place(x, y), ch)
    return c


F0 = {23: "16", 24: "15-16", 25: "14-17,10,22", 26: "13-18,10-11,21-22", 27: "9-19,21-22", 28: "9-22", 29: "8-23",
      30: "7-24", 31: "7-24"}
F1 = {14: "17", 15: "16-17", 16: "15-18", 17: "15-18", 18: "14-19", 19: "13-19,10", 20: "12-20,10", 21: "10-20",
      22: "10-21", 23: "10-21", 24: "9-21", 25: "9-22,24", 26: "9-24", 27: "8-24", 28: "7-24", 29: "7-24", 30: "6-25",
      31: "6-25"}
F2 = {1: "18", 2: "17-19", 3: "17-19", 4: "16-19", 5: "16-20,11", 6: "15-20,11-12", 7: "14-20,11-12", 8: "11-20",
      9: "10-20", 10: "10-21", 11: "10-21", 12: "11-21", 13: "11-22", 14: "11-22", 15: "10-22,25", 16: "10-21,24-25",
      17: "9-21,24-25", 18: "9-21,23-25", 19: "9-24", 20: "10-24", 21: "10-23", 22: "6,10-23", 23: "6-7,9-23",
      24: "6-7,9-22", 25: "6-22", 26: "7-23", 27: "7-24", 28: "6-24", 29: "6-25", 30: "5-25", 31: "5-26"}
F3 = {1: "13", 2: "13-14", 3: "12-14", 4: "12-15", 5: "12-15,19", 6: "11-16,19-20", 7: "11-16,18-20", 8: "11-20",
      9: "10-21", 10: "10-21", 11: "9-21", 12: "9-20", 13: "9-20", 14: "10-20,6", 15: "10-21,6-7", 16: "10-21,6-7",
      17: "10-22,7-8", 18: "7-22", 19: "8-22", 20: "9-22", 21: "9-23", 22: "9-23,26", 23: "8-23,25-26", 24: "8-22,25-26",
      25: "8-26", 26: "7-25", 27: "7-25", 28: "6-24", 29: "6-25", 30: "5-26", 31: "5-26"}
F4 = {0: "20", 1: "20-21", 2: "20", 4: "17", 5: "16-17", 6: "16-18", 7: "15-18", 8: "15-19,10", 9: "14-19,10-11",
      10: "13-20,10-11", 11: "10-20", 12: "10-21", 13: "11-21", 14: "11-21", 15: "11-22", 16: "10-22", 17: "10-22",
      18: "9-21,25", 19: "9-21,24-25", 20: "9-22,24-25", 21: "10-25", 22: "10-24", 23: "10-24", 24: "9-23,5",
      25: "9-23,5-6", 26: "8-23,5-6", 27: "5-24", 28: "6-24", 29: "6-25", 30: "5-25", 31: "5-26"}
F5 = {1: "15", 2: "15-16", 3: "14-16", 4: "14-17", 5: "13-17", 6: "13-18", 7: "12-18", 8: "12-19", 9: "12-19",
      10: "13-19", 11: "13-18", 12: "14-18", 13: "15-17", 15: "20-21", 16: "21", 17: "16", 18: "15-16", 19: "15-17,11",
      20: "14-18,11", 21: "11-18", 22: "11-19", 23: "11-20", 24: "10-20", 25: "10-21", 26: "9-21", 27: "9-22",
      28: "8-22", 29: "8-23", 30: "7-23", 31: "7-24"}
F6 = {2: "19", 3: "19-20", 4: "18-20", 5: "18-21", 6: "18-21", 7: "19-20", 10: "12", 11: "12-13", 12: "11-13",
      13: "11-14", 14: "11-14", 15: "11-14", 16: "12-13", 17: "20", 18: "20-21", 19: "20-21", 20: "20", 26: "16",
      27: "15-17", 28: "14-17", 29: "13-18", 30: "12-19", 31: "12-20"}
F7 = {5: "14", 6: "14-15", 7: "14", 13: "21", 14: "20-21", 15: "21"}
BIG = "orraaayyyyyw"
F = [
    flame(F0, "orraayyw"),
    flame(F1, "orraaayyyw", [(8, 15, "a"), (25, 13, "r")]),
    flame(F2, BIG, [(5, 12, "a"), (26, 6, "y"), (28, 21, "r"), (8, 3, "r")]),
    flame(F3, BIG, [(4, 8, "r"), (25, 12, "a"), (24, 2, "y"), (28, 17, "r")]),
    flame(F4, BIG, [(6, 4, "a"), (26, 3, "r"), (3, 17, "y"), (28, 13, "a")]),
    flame(F5, "orraayyyw", [(8, 7, "a"), (25, 8, "r"), (23, 2, "y"), (6, 21, "r"), (26, 22, "a")]),
    flame(F6, "oraay", [(25, 12, "r"), (23, 0, "y"), (7, 21, "r"), (26, 24, "a"), (14, 4, "r"), (8, 8, "a")], open_foot=True),
    flame(F7, "ora", [(11, 2, "r"), (22, 4, "a"), (8, 14, "r"), (25, 10, "a"), (13, 19, "r"), (19, 21, "o"), (17, 26, "a"),
                     (10, 24, "o"), (23, 25, "r"), (17, 0, "a"), (27, 7, "o"), (6, 9, "y"), (16, 11, "y")], open_foot=False),
]
# licks of orange inside the yellow, placed by hand
LICKS = {1: [(14, 26), (14, 25), (15, 24)], 2: [(13, 22), (13, 21), (14, 20), (14, 19), (15, 18), (19, 25), (19, 24), (18, 23), (18, 22), (16, 13), (16, 12)], 3: [(17, 20), (17, 21), (16, 22), (16, 23), (13, 15), (13, 16), (14, 17), (19, 26), (19, 27)], 4: [(14, 18), (14, 19), (15, 20), (15, 21), (19, 24), (19, 25), (18, 26), (17, 13), (17, 14)], 5: [(14, 26), (14, 27), (15, 6), (15, 7)]}
for i, pts in LICKS.items():
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if abs(xa - xb) > 2 or abs(ya - yb) > 2:
            continue                                        # the next lick starts here
        tmp = Lay(64)
        tmp.line(place(xa, ya), place(xb, yb), "a")
        F[i].g[(tmp.g == "a") & ((F[i].g == "y") | (F[i].g == "w"))] = "a"
write("ember_pillar", ["# ember_pillar (effect 410, 8 frames, two tiles tall): a column of flame standing up from the tile and breaking into cinders.",
                       "# o the dark red line, r red, a orange, y yellow, w the pale heart."],
      {"o": "701408", "r": "d2300c", "a": "f67a16", "y": "ffc62a", "w": "fff2b4"}, F)
