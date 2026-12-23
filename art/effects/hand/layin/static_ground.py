"""Laying-in for static_ground (a loop, one tile): small violet-white forks dancing on the ground. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write


def fork(c, pts, branch=None):
    """A small fork standing on the ground: the last point is where it touches."""
    for ch, w in (("d", 4), ("v", 2), ("w", 1)):
        c.path(pts, ch, w)
        if branch:
            c.path(branch, ch if ch != "w" else "l", {4: 3, 2: 1, 1: 1}[w])
    x, y = pts[-1]                                           # where it bites the ground: a small flat spark
    for dx in range(-5, 6):
        c.dot(x + dx, y + 1, "d")
        if abs(dx) < 5:
            c.dot(x + dx, y, "v")
    for dx in (-1, 0, 1):
        c.dot(x + dx, y, "w")
    c.dot(x - 4, y - 1, "l"); c.dot(x + 4, y - 1, "l")


def scorch(c, pts):
    for x, y in pts:
        c.dot(x, y, "d"); c.dot(x + 1, y, "v")


FORKS = [   # per frame: (stem points, branch points)
    [([(6, 6), (9, 11), (6, 15), (9, 21)], [(9, 11), (13, 13)]), ([(22, 12), (25, 17), (22, 21), (24, 27)], [(22, 21), (18, 23)])],
    [([(15, 3), (12, 9), (16, 13), (13, 18)], [(16, 13), (20, 15)]), ([(26, 14), (23, 19), (26, 24), (24, 29)], None), ([(5, 19), (7, 23), (5, 27)], None)],
    [([(24, 3), (21, 8), (25, 12), (22, 17)], [(21, 8), (17, 10)]), ([(8, 13), (11, 18), (8, 22), (10, 28)], [(11, 18), (15, 20)])],
    [([(10, 2), (13, 7), (10, 11), (12, 16)], [(10, 11), (6, 13)]), ([(18, 14), (21, 19), (18, 24), (20, 29)], [(21, 19), (25, 21)]), ([(27, 5), (25, 9), (27, 13)], None)],
    [([(19, 5), (16, 10), (20, 14), (17, 20)], [(20, 14), (24, 16)]), ([(6, 15), (9, 20), (6, 24), (8, 29)], None), ([(27, 18), (25, 23), (27, 28)], None)],
    [([(13, 8), (16, 13), (13, 17), (15, 23)], [(13, 17), (9, 19)]), ([(25, 9), (22, 14), (25, 18), (23, 24)], [(22, 14), (18, 15)]), ([(4, 4), (6, 8), (4, 12)], None)],
    [([(21, 2), (18, 7), (22, 11), (19, 16)], [(18, 7), (14, 8)]), ([(10, 14), (13, 19), (10, 23), (12, 29)], [(13, 19), (17, 21)])],
    [([(5, 5), (8, 10), (5, 14), (7, 19)], [(8, 10), (12, 11)]), ([(16, 16), (19, 21), (16, 25), (18, 30)], None), ([(27, 10), (25, 15), (27, 20)], [(25, 15), (22, 17)])],
]
F = []
for i, fs in enumerate(FORKS):
    c = Lay(32)
    for stem, _ in FORKS[i - 1]:                             # where the last frame's forks bit: a mark left behind
        scorch(c, [stem[-1]])
    for stem, br in fs:
        fork(c, stem, br)
    F.append(c)
write("static_ground", ["# static_ground (a loop of 8 at 125 ms: one second, one tile): small violet-white forks dancing on charged ground.",
                        "# loop",
                        "# d deep violet (the dark edge), v violet, l pale violet, w white."],
      {"d": "34146e", "v": "8a4ee0", "l": "cdb4ff", "w": "ffffff"}, F)
