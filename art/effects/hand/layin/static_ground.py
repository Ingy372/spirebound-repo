"""Laying-in for static_ground (a loop of 8, one tile): forks of violet-white charge crawling over the ground, seen from
above. Round 2 (the lead, 2026-12-23: the standing forks read as little figures on stands, small and thin): four
crawling forks, each living four frames, two alive at a time. Writes .local/review/fx_hand/base/."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write

# each fork: its stem across the tile, then its side branches (each leaves the stem at its first point)
FORKS = [
    ([(1, 6), (7, 10), (12, 6), (18, 12), (24, 10), (30, 15)], [[(12, 6), (15, 1)], [(18, 12), (16, 18), (20, 22)]]),
    ([(15, 1), (12, 7), (17, 12), (12, 18), (17, 24), (14, 30)], [[(17, 12), (23, 10), (26, 5)], [(12, 18), (6, 20)]]),
    ([(2, 28), (8, 23), (13, 26), (19, 20), (24, 23), (30, 19)], [[(8, 23), (5, 17)], [(19, 20), (22, 14), (27, 13)]]),
    ([(29, 3), (25, 9), (28, 15), (22, 20), (25, 26), (20, 30)], [[(25, 9), (19, 7)], [(22, 20), (15, 22), (12, 27)]]),
]


def node(c, at):
    """Where a branch leaves the stem: a bright knot."""
    x, y = at
    for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0)):
        c.dot(x + dx, y + dy, "l")
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            c.dot(x + dx, y + dy, "w")


def fork(c, stem, branches, stage):
    if stage == 0:                                          # it starts: two thirds of the stem, the first branch
        parts, nodes = [stem[:4], branches[0]], [branches[0][0]]
    else:
        parts, nodes = [stem] + branches, [b[0] for b in branches]
    if stage in (0, 1):                                     # alive: deep violet edge, violet, a white core
        for ch, w in (("d", 4), ("v", 3), ("l", 2), ("w", 1)):
            for p in parts:
                if p is parts[0] or ch != "w":               # the white core runs along the stem only
                    c.path(p, ch, w if p is parts[0] else max(1, w - 1))
        for n in nodes:
            node(c, n)
        tip = parts[0][-1]
        c.dot(tip[0], tip[1], "w")
    elif stage == 2:                                        # spent: a thin violet line where it ran
        for ch, w in (("d", 4), ("v", 2), ("l", 1)):
            for p in parts:
                if p is parts[0] or ch != "l":
                    c.path(p, ch, w if p is parts[0] else max(1, w - 1))
        for n in nodes:
            c.dot(n[0], n[1], "l")
    else:                                                   # going: beads of it left along the stem
        for p in parts:
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                mx, my = (x0 + x1) // 2, (y0 + y1) // 2
                c.dot(mx, my, "v"); c.dot(mx + 1, my, "d"); c.dot(mx, my + 1, "d")
        for n in nodes:
            c.dot(n[0], n[1], "l")


F = []
for f in range(8):
    c = Lay(32)
    order = sorted(range(4), key=lambda k: -((f - 2 * k) % 8))   # the oldest first, the newest drawn over it
    for k in order:
        stage = (f - 2 * k) % 8
        if stage < 4:
            fork(c, *FORKS[k], stage)
    F.append(c)
write("static_ground", ["# static_ground (a loop of 8 at 125 ms: one second, one tile): forks of charge crawling over the ground, seen from above.",
                        "# loop",
                        "# d deep violet (the dark edge), v violet, l pale violet, w white."],
      {"d": "34146e", "v": "8a4ee0", "l": "cdb4ff", "w": "ffffff"}, F)
