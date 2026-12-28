"""Auras for the Spire Shop (Fable, night of 2026-12-27). One picture a design: our Vanguard standing, facing east.
  python art/shopfx/auras.py [name ...]"""
from __future__ import annotations

import math
import sys

from kit import F, Stage, X, build, disc, hsh, over, pal, seg

ICE = pal("3a5c96 6e9ad8 a8ccf4 dcecff ffffff")


def crystal(lay, x, y, R, pose, p):
    """A six-armed snow crystal of radius R. pose 0: an arm lies level; pose 1: an arm stands upright (the same
    crystal a twelfth of a turn on). Thin arms, one pair of barbs on the large ones, a bright heart."""
    x, y = int(round(x)), int(round(y))
    put = (lambda dx, dy, c: lay.px(x + round(dy), y + round(dx), c)) if pose else (lambda dx, dy, c: lay.px(x + round(dx), y + round(dy), c))
    for k in range(6):
        a = k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        for q in range(1, R + 1):
            put(ca * q, sa * q, p[4] if q < R else p[3])
        if R >= 5:
            for s in (1, -1):
                b = a + s * math.pi / 3
                put(ca * 3 + math.cos(b) * 1.5, sa * 3 + math.sin(b) * 1.5, p[3])
    lay.px(x, y, p[4])


def aura_crystals(n=24):
    """Snow crystals turning slowly, close round the body (Jay on the snow aura: "make it look more like snow flakes or
    snow crystals"; "to big and needs to be condensed more around the player"). Four six-armed crystals, two large and
    two small, ride one ring round his middle: they pass behind his back and across in front of him, each turning on
    itself as it goes, and the one nearest glints. Nothing falls and nothing lies on the ground. The loop is half a
    turn of the ring (a large crystal takes the next large one's place), so it never jumps."""
    st = Stage(96, 96, 16, 16)
    cx, cy = st.chest[0] - 2, st.chest[1] + 1
    RX, RY = 18.0, 7.0
    sizes = (5, 3, 5, 3)
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        turn = math.pi * f / n
        for k in range(4):
            a = k * math.pi / 2 + turn
            near = math.sin(a)                                     # +1 in front of him, -1 behind
            x = cx + RX * math.cos(a)
            y = cy + RY * near - 3 * math.cos(a) + (1 if (f + k * 6) % 12 < 6 else 0)   # tilted a little, and bobbing
            R = sizes[k] - (1 if near < -0.5 else 0)               # a little smaller at the far side
            pose = ((f + k * 3) // 6) % 2
            lay = front if near > 0 else back
            crystal(lay, x, y, R, pose, ICE)
            if near > 0.8 and R >= 5:                              # the glint as it comes nearest
                for dx, dy in ((R + 1, 0), (-R - 1, 0), (0, R + 1), (0, -R - 1)):
                    lay.px(x + dx, y + dy, ICE[4])
        back.rim(ICE[0]); front.rim(ICE[0])
        frames.append(over(back.a, st.man(), front.a))
        alone.append(over(back.a, front.a))
    return frames, alone, 110


RUNE = pal("0e2a4a 1c5a8c 3aa0d0 8ae0f4 f2ffff")
RUNE_DIM = pal("0e2a4a 153e66 1f5c8c 2f7cae 4a9cc8")
GLYPHS = [                                                         # eight signs of our own, five wide, seven tall
    ("x...x", ".x.x.", "..x..", "..x..", "..x..", ".x.x.", "x...x"),
    ("xxxxx", "x....", "x.xx.", "x..x.", "x..x.", "x....", "x...."),
    ("..x..", ".xxx.", "x.x.x", "..x..", "..x..", "..x..", "xxxxx"),
    ("x...x", "x...x", "xx.xx", "x.x.x", "x...x", "x...x", "x...x"),
    ("xxxxx", "....x", "...x.", "..x..", ".x...", "x....", "xxxxx"),
    (".xxx.", "x...x", "x....", ".xxx.", "....x", "x...x", ".xxx."),
    ("x....", "x..x.", "x.x..", "xx...", "x.x..", "x..x.", "x...x"),
    ("..x..", ".x.x.", "x...x", "x.x.x", "x...x", ".x.x.", "..x.."),
]


def aura_runes(n=24):
    """Runes in a ring underfoot, lighting one after another. Eight signs of our own lie on the ground round his tile
    (the ring is round: the floor is seen from straight above), dim blue; a light goes round them, each sign flaring
    white as it is reached and cooling behind it over the next three, and a short spark of the same light springs up
    from the lit sign. Between the signs lie small studs, so the ring reads as a ring without a thin line. Nothing is
    drawn over the body or the name."""
    st = Stage(112, 112, 18, 24)
    cx, cy = 18 + 56, 24 + 56
    R = 18.0
    frames, alone = [], []
    for f in range(n):
        lay = st.layer()
        lit = f // 3                                               # which sign the light is on
        step = f % 3
        for k in range(8):
            a = -math.pi / 2 + k * math.pi / 4
            gx, gy = cx + R * math.cos(a), cy + R * math.sin(a)
            sx, sy = cx + R * math.cos(a + math.pi / 8), cy + R * math.sin(a + math.pi / 8)
            age = (lit - k) % 8                                    # 0 = lit now, 1..3 cooling, more = dim
            tone = 4 if age == 0 else 3 if age <= 2 else 2
            cells = [(gx - 2 + i, gy - 3 + j) for j, row in enumerate(GLYPHS[k]) for i, ch in enumerate(row) if ch == "x"]
            if age == 0:                                           # the lit sign wears a halo of its own light
                for (x, y) in cells:
                    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        lay.px(x + d[0], y + d[1], RUNE[2])
            for (x, y) in cells:
                lay.px(x, y, RUNE[tone])
            stud = RUNE[4] if age == 0 and step == 2 else RUNE[2]
            lay.px(sx, sy, stud); lay.px(sx + 1, sy, stud); lay.px(sx, sy + 1, RUNE[1]); lay.px(sx + 1, sy + 1, RUNE[1])
        lay.rim(RUNE[0])
        glow = st.layer()                                          # the lit sign: a soft halo and a spark springing up
        a = -math.pi / 2 + (lit % 8) * math.pi / 4
        gx, gy = int(round(cx + R * math.cos(a))), int(round(cy + R * math.sin(a)))
        for d in ((-4, 0), (4, 0), (0, -5), (0, 5)):
            glow.px(gx + d[0], gy + d[1], RUNE[3] if step else RUNE[2])
        for q in range((3, 6, 8)[step]):
            if step == 2 and q < 4:
                continue
            glow.px(gx, gy - 6 - q, RUNE[4] if q % 2 == 0 else RUNE[3])
        frames.append(over(lay.a, glow.a, st.man()))
        alone.append(over(lay.a, glow.a))
    return frames, alone, 120


CLOUD = pal("2c3040 4a5068 6c7490 949cb4 c0c6d6")
RAIN = pal("2a4a8c 4a7ad0 7cb0f4 b8dcff ffffff")
ZAP = pal("8a6a10 e0b82a ffe66a fffbd0 ffffff")


def aura_raincloud(n=16):
    """The joke: a small storm cloud of your own, hanging over your head, raining on you and on nobody else. The cloud
    bobs and its three lobes swell in turn; rain streaks fall from it past the shoulders and stop at the knee (nothing
    reaches the ground, which is a trail's); twice a loop a tiny fork of lightning flicks inside it and the cloud
    flashes pale; a drop bounces off the helmet."""
    st = Stage(96, 112, 16, 36)
    hx, hy = st.head[0] + 4, st.head[1] - 15                       # the cloud's middle: just over the head
    drops = [(-9, 0), (-5, 5), (-1, 2), (3, 7), (7, 3), (-7, 9), (1, 11), (5, 13), (-3, 14), (-11, 6), (9, 10), (-1, 8), (11, 1), (-8, 13)]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        bob = (0, 0, 1, 1, 1, 1, 0, 0)[(f // 2) % 8]
        flash = f in (5, 13)
        p = [CLOUD[1], CLOUD[2], CLOUD[3], CLOUD[4], CLOUD[4]] if flash else CLOUD
        # rain first (behind the cloud): streaks three long, falling four a frame, sixteen apart, so the loop closes
        for i, (dx, ph) in enumerate(drops):
            fall = (f * 4 + ph * 2) % 32
            if fall > 26:
                continue
            x, y = hx + dx, hy + 6 + bob + fall
            lay = front if i % 3 else back
            lay.px(x, y, RAIN[4]); lay.px(x, y - 1, RAIN[3]); lay.px(x, y - 2, RAIN[3]); lay.px(x, y - 3, RAIN[2])
            if fall > 22:                                          # it ends in a small splash on him
                lay.px(x - 1, y, RAIN[3]); lay.px(x + 1, y, RAIN[3])
        if f % 8 in (2, 3):                                        # a drop bounces off the helmet
            sx, sy = st.head[0] + 2, st.head[1] - 6
            for d in ((-2, -1), (2, -1)) if f % 8 == 2 else ((-3, -2), (3, -2), (0, -3)):
                front.px(sx + d[0], sy + d[1], RAIN[4])
        cl = st.layer()
        swell = (f // 4) % 3
        for i, (dx, dy, r) in enumerate(((-7, 1, 4.6), (0, -2, 6.0), (7, 1, 4.8), (-3, 3, 4.2), (4, 3, 4.2))):
            rr = r + (0.9 if i == swell else 0)
            for yy in range(-8, 9):
                for xx in range(-8, 9):
                    if xx * xx + yy * yy * 1.5 <= rr * rr:
                        t = (xx * 0.5 + yy) / rr                   # lit from above
                        cl.px(hx + dx + xx, hy + dy + bob + yy, p[4] if t < -0.75 else p[3] if t < -0.25 else p[2] if t < 0.35 else p[1])
        cl.rim(CLOUD[0])
        if f in (4, 5, 12, 13):                                    # the little fork inside it
            zx = hx + (-4 if f < 8 else 3)
            pts = [(zx, hy - 1 + bob), (zx + 2, hy + 1 + bob), (zx, hy + 2 + bob), (zx + 2, hy + 5 + bob), (zx + 1, hy + 7 + bob)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                seg(cl, x0, y0, x1, y1, ZAP[3] if f in (4, 12) else ZAP[4])
        frames.append(over(back.a, st.man(), front.a, cl.a))
        alone.append(over(back.a, front.a, cl.a))
    return frames, alone, 110


BLOOM = pal("7a3a5a c86a98 f4a6c8 ffd8e8 ffffff")
TWIG = pal("5a4a1a a88a3a e0c468 fff0b0 ffffff")


def aura_branches(n=24):
    """Blossom branches of light growing up round the feet. Three slender branches of pale gold light grow out of the
    ground beside his feet, one after another, curl up past the knee to the hip, and open pink blossoms of light along
    themselves, the largest at the tip; each holds in flower and then thins away from the root upward while the next is
    already growing, so one is always growing, one in flower and one going. The roots stay inside his own tile and
    nothing is shed on the ground."""
    st = Stage(96, 96, 16, 16)
    fx_, fy = st.feet[0] + 4, st.feet[1] + 3
    B = [                                                          # root, the branch's line, blossoms as (index along it, dx, dy, largest size)
        ((fx_ - 14, fy + 1), [(0, 0), (-2, -4), (-3, -8), (-2, -12), (1, -16), (2, -20), (0, -24)], [(6, 0, -2, 3), (3, -4, -1, 2), (5, 4, 0, 2)]),
        ((fx_ + 9, fy - 2), [(0, 0), (2, -4), (4, -8), (4, -12), (2, -16), (3, -20)], [(5, 0, -2, 3), (2, 4, -1, 2), (4, -4, -1, 2)]),
        ((fx_ - 3, fy + 4), [(0, 0), (2, -3), (5, -5), (8, -6), (10, -9), (10, -13)], [(5, 0, -2, 3), (3, 2, 4, 2)]),
    ]
    frames, alone = [], []

    def blossom(lay, x, y, size):
        x, y = int(round(x)), int(round(y))
        if size == 1:                                              # a bud
            lay.px(x, y, BLOOM[3]); lay.px(x, y - 1, BLOOM[4]); lay.px(x + 1, y, BLOOM[2])
            return
        r = (0, 0, 1, 2, 3)[size]
        for k in range(5):                                         # five round petals of pink light
            a = -math.pi / 2 + k * 2 * math.pi / 5
            px_, py_ = x + r * math.cos(a), y + r * math.sin(a)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dx) + abs(dy) == 2 or (size == 2 and (dx or dy)):
                        continue
                    lay.px(px_ + dx, py_ + dy, BLOOM[4] if dy < 0 else BLOOM[3] if dy == 0 else BLOOM[2])
        lay.px(x, y, TWIG[2])

    for f in range(n):
        back, front = st.layer(), st.layer()
        for bi, (root, line, flowers) in enumerate(B):
            t = (f - bi * (n // 3)) % n
            L = len(line) - 1
            grown = min(1.0, t / 8.0)
            gone = max(0.0, (t - 18) / 6.0)
            lay = front if bi == 2 else back
            pts = [(root[0] + dx, root[1] + dy) for dx, dy in line]
            for i in range(L):
                u0, u1 = i / L, (i + 1) / L
                if u0 >= grown or u1 <= gone:
                    continue
                (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                seg(lay, x0 + 1, y0, x1 + 1, y1, TWIG[2])          # two pixels thick: a lit side and a shaded side
                seg(lay, x0, y0, x1, y1, TWIG[4] if u1 > grown - 0.2 and t < 9 else TWIG[3])
            for (i, dx, dy, big) in flowers:
                if i / L > grown - 0.01 or i / L < gone:
                    continue
                since = t - 8 * i / L                              # frames since the branch reached this place
                size = 1 if since < 2 else 2 if since < 4 else 3 if since < 6 else 4
                size = min(size, big + 1)
                if t >= 20:
                    size = min(size, 2)
                x0, y0 = pts[i]
                if dx or (i < L):
                    seg(lay, x0, y0, x0 + dx, y0 + dy, TWIG[3])
                blossom(lay, x0 + dx + (2 if dx > 0 else -2 if dx < 0 else 0), y0 + dy + (-3 if dy < 0 else 2 if dy > 0 else 0), size)
            if 12 <= t < 18 and (t + bi) % 3 == 0:                 # a glint off the open tip
                tx, ty = pts[-1]
                for d in ((0, -8), (-5, -4), (5, -5)):
                    lay.px(tx + d[0], ty + d[1], BLOOM[4])
        back.rim(BLOOM[0]); front.rim(BLOOM[0])
        frames.append(over(back.a, st.man(), front.a))
        alone.append(over(back.a, front.a))
    return frames, alone, 130


FX = {"aura_crystals": ("Aura: snow crystals", aura_crystals), "aura_runes": ("Aura: a ring of runes", aura_runes),
      "aura_raincloud": ("Aura: your own rain cloud", aura_raincloud), "aura_branches": ("Aura: blossom branches of light", aura_branches)}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        build("sh4_" + key, *FX[key])
