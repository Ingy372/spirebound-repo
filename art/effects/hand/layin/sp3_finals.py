"""SP3: the Vanguard's and Mystic's level 300 looks (Mountainbreaker, Worldroot)."""
import math
from kit import C, ring, rot, save

X, Y = 42, 40


def peak_split():
    """Mountainbreaker: a mountain bursts up under the target; a golden blade of light comes down and splits it in two."""
    P = {"o": "17120e", "k": "443a34", "n": "746658", "h": "ab9c88", "w": "ffffff", "y": "ffd84a", "g": "e8960c", "r": "c23a0c"}
    F = []
    left = [(-27, 24), (-22, 8), (-16, 4), (-12, -10), (-6, -16), (-2, -30), (1, -33)]
    right = [(1, -33), (5, -24), (10, -18), (13, -6), (19, 1), (22, 12), (27, 24)]
    seam = [(1, -33), (-2, -20), (3, -8), (-2, 4), (2, 14), (0, 24)]
    ox, oy = 36, 38
    for i in range(12):
        c = C()
        k = [.3, .68, .95, 1, 1, 1, 1, 1, .92, .74, 0, 0][i]
        gap = [0, 0, 0, 0, 0, 0, 3, 7, 11, 15, 0, 0][i]
        tip = [0, 0, 0, 0, 0, 0, 3, 9, 17, 27, 0, 0][i]
        if k:
            for s, side in ((-1, left), (1, right)):
                pts = (side + seam[1:]) if s < 0 else (seam[::-1][:-1] + side)
                pts = [(px * (.7 + .3 * k), 24 - (24 - py) * k) for px, py in pts]
                pts = [(px + s * gap + ox, py + oy) for px, py in rot(pts, s * tip, 0, 0)] if not tip else [(q[0] + s * gap + ox, q[1] + oy) for q in rot([(px, py - 24) for px, py in pts], s * tip, 0, 24)]
                m = c.poly(pts)
                c.line(m, "o")
                c.flat(m, "n" if s < 0 else "k")
                # faces: a lit ridge on the left of each half, a cap of snow on top
                q = [((a + b) / 2, (d + e) / 2) for (a, d), (b, e) in zip(pts, pts[1:])]
                cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                if s < 0:
                    c.flat(c.poly([pts[1], pts[3], pts[5], (cx, cy)]) & m, "h")
                    c.flat(c.poly([pts[0], pts[2], (cx - 2, cy + 7)]) & m, "h")
                    c.flat(c.poly([pts[4], pts[5], pts[6], pts[7], (cx + 1, cy - 8)]) & m, "w")
                else:
                    n0 = len(seam) - 1
                    c.flat(c.poly([pts[n0], pts[n0 + 1], pts[n0 + 2], (cx - 2, cy - 7), pts[n0 - 1]]) & m, "w")
                    c.flat(c.poly([pts[1], pts[3], (cx + 4, cy)]) & m, "n")
                if i >= 6:                                  # the cut face still hot
                    cut = pts[7:] if s < 0 else pts[:len(seam) - 1]
                    if len(cut) > 1:
                        c.flat(c.stroke(cut, 3.4) & m, "y" if i < 8 else "g")
        if 4 <= i <= 6:                                     # the blade
            y1 = [16, 62, 62][i - 4]
            w = [8, 9, 5][i - 4]
            m = c.poly([(ox + 1 - w / 2, 0), (ox + 1 + w / 2, 0), (ox + 1 + w / 2, y1 - 8), (ox + 1, y1), (ox + 1 - w / 2, y1 - 8)])
            c.line(m, "g"); c.flat(m, "y"); c.flat(c.stroke([(ox + 1, 0), (ox + 1, y1 - 5)], w * .4), "w")
        if i in (5, 6):
            c.core(c.star(ox + 1, 55, 22 if i == 5 else 17, 6, 8, i * 11, (1, .7)), ["w", "w", "y", "g"], "r")
        if i >= 1:
            for q in range(9):
                t = (q - 4) / 4
                h = [0, 9, 15, 10, 4, 2, 20, 30, 33, 27, 14, 4][i] * (1 - t * t * .55)
                if i in (4, 5) or (i == 11 and q % 2):
                    continue
                x, y = ox + t * (24 + max(0, i - 5) * 1.4), 58 - h
                r = 3.6 if q % 3 == 0 else 2.6
                if i < 10:
                    c.lit(c.poly(rot([(-r, 0), (0, -r), (r, .6), (.4, r)], q * 40 + i * 30, x, y)), ["h", "n", "k"], "o")
                else:
                    c.bit(x, y, "h", "k", 3 if i == 10 else 2)
        F.append(c)
    save("peak_split", "Mountainbreaker, a mountain bursts up and a golden blade splits it in two", P, F)


def world_tree():
    """Worldroot, the cast: a tree of light grows over the caster, comes into leaf and flower, and gives its leaves away."""
    P = {"o": "12300e", "k": "6a4018", "n": "a86c2c", "d": "237a28", "g": "46c040", "l": "b0f470", "w": "ffffff", "p": "ff9cc8", "y": "ffe45c"}
    F = []
    limbs = [[(41, 40), (33, 32), (24, 28)], [(42, 38), (50, 30), (58, 27)], [(42, 34), (40, 24), (37, 15)], [(42, 32), (48, 22), (51, 14)]]
    crowns = [(24, 25, 9.5), (57, 24, 9), (36, 13, 10), (50, 12, 9.5), (43, 21, 11)]
    for i in range(13):
        c = C()
        up = [.35, .75, 1, 1, 1, 1, 1, 1, 1, 1, .8, 0, 0][i]
        leaf = [0, 0, .3, .7, 1, 1.05, 1, 1.04, 1, .8, .45, 0, 0][i]
        if up and i < 11:
            for k, (dx, dy) in enumerate(((-20, 2), (-11, 5), (12, 5), (21, 1))):     # roots
                r = min(1, up * 1.2)
                c.lit(c.stroke([(42 + dx * .15, 55), (42 + dx * .6 * r, 57 + dy * .3), (42 + dx * r, min(62, 58 + dy))], 5, 1.8), ["n", "k"], "o")
            c.lit(c.poly([(36, 60), (39, 60 - 14 * up), (39.4, 60 - 30 * up), (45, 60 - 30 * up), (45, 60 - 14 * up), (49, 60)]), ["y", "n", "n", "k"], "o", light=(-1, 0))
        if i >= 2 and i < 11:
            for L in limbs:
                c.lit(c.stroke(L[:2 if i == 2 else 3], 4, 2), ["n", "k"], "o")
        if leaf:
            full = None
            for x, y, r in crowns:
                m = c.star(x, y + (1 if i % 2 else 0), r * leaf, r * leaf * .82, 7, x * 7)
                full = m if full is None else full | m
            c.line(full, "o"); c.flat(full, "d")
            for x, y, r in crowns:
                c.flat(c.star(x - 1.2, y - 1.4, r * leaf * .76, r * leaf * .6, 6, y * 5) & full, "g")
                c.flat(c.star(x - 2.6, y - 3.2, r * leaf * .42, r * leaf * .3, 5, y * 9) & full, "l")
            if i >= 5:                                      # flowers
                for k, (x, y) in enumerate(((21, 22), (30, 13), (41, 8), (53, 9), (59, 23), (45, 23), (34, 21), (27, 30))):
                    if (i == 5 and k % 2) or (i >= 9 and k % 2 == 0):
                        continue
                    m = c.star(x, y, 3.6, 1.8, 5, k * 20) & full
                    c.flat(m, "p" if k % 3 else "w"); c.bit(x - 1, y - 1, "y", "y", 2)
        if i >= 6:                                          # leaves and petals coming down
            for k in range(9):
                t = (i - 6) * 7 + (k * 13) % 17
                x = 16 + (k * 17) % 46 + 3 * math.sin(i + k)
                y = 26 + t if i < 11 else 40 + (i - 11) * 8 + (k * 5) % 14
                if y < 61 and not (i == 12 and k % 2):
                    if i < 11:
                        c.lit(c.poly(rot([(-3.4, 0), (0, -2.2), (3.4, 0), (0, 2.2)], 30 * math.sin(i + k), x, y)), ["l", "g"] if k % 3 else ["w", "p"], "o")
                    else:
                        c.bit(x, y, "l" if k % 3 else "p", "g" if k % 3 else "p", 3 if i == 11 else 2)
        F.append(c)
    save("world_tree", "Worldroot, the cast: a tree of light grows, comes into leaf and flower, and gives its leaves away", P, F)


def root_flower():
    """Worldroot, the ground round the tree: a root breaks the ground, puts up a stem, flowers, and drops its petals."""
    P = {"o": "12300e", "k": "6a4018", "n": "a86c2c", "d": "237a28", "g": "46c040", "l": "b0f470", "w": "ffffff", "p": "ff9cc8", "y": "ffe45c"}
    F = []
    for i in range(9):
        c = C()
        r = [.4, .8, 1, 1, 1, 1, .8, 0, 0][i]
        h = [0, 5, 13, 21, 24, 24, 23, 0, 0][i]
        if r:
            c.lit(c.stroke([(47 - 14 * r, 60), (43, 55), (50, 58), (47 + 13 * r, 54)], 4.6, 2), ["n", "k"], "o")
        if h:
            c.lit(c.stroke([(47, 57), (45, 57 - h * .5), (47, 57 - h)], 2.8, 2), ["l", "d"], "o")
            if i >= 2:
                for s in (-1, 1):
                    c.lit(c.poly([(46, 57 - h * .4), (46 + s * 5, 52 - h * .5), (46 + s * 10, 55 - h * .5), (46 + s * 5, 57 - h * .35)]), ["l", "g", "d"], "o")
            R = [0, 0, 3, 7, 10.5, 10, 8, 0, 0][i]
            if R:
                m = c.star(47, 57 - h, R, R * .52, 5, 90 + i * 6)
                c.lit(m, ["w", "p", "p"] if i > 3 else ["p", "p"], "o")
                c.lit(c.oval(47, 57 - h, R * .28), ["y"], None)
        if i >= 5:
            for k in range(6 if i < 8 else 3):
                x, y = 33 + k * 5.6 + math.sin(i + k) * 2, 34 + ((k * 7) % 12) + (i - 5) * 5
                c.bit(x, y, "p" if k % 2 else "l", "p" if k % 2 else "g", 3 if i < 8 else 2)
        F.append(c)
    save("root_flower", "Worldroot, the ground round the tree: a root breaks up, flowers and drops its petals", P, F)


ALL = [peak_split, world_tree, root_flower]
if __name__ == "__main__":
    import sys
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
