"""Auras for the Spire Shop (Fable, night of 2026-12-27). One picture a design: our Vanguard standing, facing east.
  python art/shopfx/auras.py [name ...]"""
from __future__ import annotations

import math
import sys

from kit import F, Stage, X, build, disc, hsh, over, pal, seg

ICE = pal("3a5c96 6e9ad8 a8ccf4 dcecff ffffff")


def crystal(lay, x, y, R, pose, p):
    """A six-armed snow crystal of radius R in one of four poses, each a twenty-fourth of a turn on from the last (a
    crystal looks the same every sixth of a turn, so four poses carry it round). Thin arms, barbs on the large ones."""
    x, y = int(round(x)), int(round(y))
    rot = math.radians(15 * (pose % 4))
    for k in range(6):
        a = rot + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        for q in range(1, R + 1):
            lay.px(x + round(ca * q), y + round(sa * q), p[4] if q < R else p[3])
        if R >= 5 and pose % 2 == 0:                               # barbs only where they fall on clean pixels
            for s in (1, -1):
                b = a + s * math.pi / 3
                lay.px(x + round(ca * 3 + math.cos(b) * 1.5), y + round(sa * 3 + math.sin(b) * 1.5), p[3])
    lay.px(x, y, p[4])


def aura_crystals(n=24):
    """Snow crystals turning slowly, close round the body (Jay on the snow aura: "make it look more like snow flakes or
    snow crystals"; "to big and needs to be condensed more around the player"). Four six-armed crystals, two large and
    two small, ride one ring round his middle, each turning on itself through four poses, the nearest glinting; and a
    fine powder of snow drifts round the same ring between them, close to the body, so the whole is one swirl. Nothing
    falls and nothing lies on the ground. The loop is half a turn of the ring, so it never jumps."""
    st = Stage(96, 96, 16, 16)
    cx, cy = st.chest[0] - 2, st.chest[1] + 1
    RX, RY = 18.0, 7.0
    sizes = (5, 3, 5, 3)
    dust = [(hsh(i, 1) * math.pi, 0.72 + hsh(i, 2) * 0.5, hsh(i, 3) * 9 - 5, 0.6 + hsh(i, 4) * 0.9, int(hsh(i, 5) * 3)) for i in range(26)]
    frames, alone = [], []
    for f in range(n):
        back, front, pb, pf = st.layer(), st.layer(), st.layer(), st.layer()
        turn = math.pi * f / n
        for (a0, rr, lift, speed, tone) in dust:                   # the powder: each grain twice, half a turn apart
            for half in (0, math.pi):
                sp = 1 if speed < 1.05 else 2                      # whole turns of the loop only, so it closes
                a = a0 + half + turn * sp
                near = math.sin(a)
                x = cx + RX * rr * math.cos(a)
                y = cy + RY * rr * near - 3 * math.cos(a) + lift + math.sin(a * 2 + a0 * 7) * 1.5
                lay = pf if near > 0 else pb
                lay.px(x, y, ICE[4] if tone == 2 else ICE[3] if tone == 1 else ICE[2])
                if tone == 2 and near > 0.3:
                    lay.px(x + 1, y, ICE[3])
        for k in range(4):
            a = k * math.pi / 2 + turn
            near = math.sin(a)
            x = cx + RX * math.cos(a)
            y = cy + RY * near - 3 * math.cos(a) + (1 if (f + k * 6) % 12 < 6 else 0)
            R = sizes[k] - (1 if near < -0.5 else 0)
            pose = (f + k * 3) // 3 * (1 if k % 2 == 0 else -1)
            lay = front if near > 0 else back
            crystal(lay, x, y, R, pose, ICE)
            if near > 0.8 and R >= 5:
                for dx, dy in ((R + 1, 0), (-R - 1, 0), (0, R + 1), (0, -R - 1)):
                    lay.px(x + dx, y + dy, ICE[4])
        back.rim(ICE[0]); front.rim(ICE[0])
        frames.append(over(pb.a, back.a, st.man(), pf.a, front.a))
        alone.append(over(pb.a, back.a, pf.a, front.a))
    return frames, alone, 110


RUNE = pal("0e2a4a 1c5a8c 3aa0d0 8ae0f4 f2ffff")
RUNE_DIM = pal("0e2a4a 153e66 1f5c8c 2f7cae 4a9cc8")
SIGNS = [                                                          # eight angular signs of our own, as strokes in a box 7 wide, 9 tall; none is a letter
    [(3, 0, 3, 8), (3, 2, 6, 5), (3, 5, 0, 8)],
    [(3, 0, 3, 8), (0, 3, 3, 0), (6, 3, 3, 0), (1, 6, 5, 6)],
    [(0, 4, 3, 0), (3, 0, 6, 4), (6, 4, 3, 8), (3, 8, 0, 4), (3, 3, 3, 5)],
    [(0, 0, 6, 8), (6, 0, 0, 8), (0, 0, 6, 0), (0, 8, 6, 8)],
    [(3, 0, 3, 8), (0, 2, 3, 5), (6, 2, 3, 5), (1, 8, 5, 8)],
    [(0, 2, 3, 0), (3, 0, 6, 2), (0, 6, 3, 4), (3, 4, 6, 6), (3, 4, 3, 8)],
    [(1, 0, 5, 0), (1, 0, 1, 3), (5, 0, 5, 3), (1, 3, 5, 3), (3, 3, 3, 8), (0, 8, 6, 8)],
    [(0, 4, 6, 4), (3, 0, 3, 8), (0, 0, 1, 1), (6, 8, 5, 7), (6, 0, 5, 1), (0, 8, 1, 7)],
]


def aura_runes(n=32):
    """Runes in a ring underfoot, lighting one after another. Eight angular signs of our own lie dim on the ground in
    a round ring round his tile (the floor is seen from straight above). A light takes the first; a thin line of light
    runs on along the ring to the next, which takes light in its turn, and so round, each sign staying lit; when the
    line comes home the circle is whole and flashes white once, then all of it cools back to dim and it begins again.
    Nothing is drawn over the body or the name."""
    st = Stage(128, 128, 26, 30)
    cx, cy = 26 + 56, 30 + 56
    R = 21.0
    frames, alone = [], []

    def ang(k):
        return -math.pi / 2 + k * math.pi / 4

    for f in range(n):
        lay, line = st.layer(), st.layer()
        run = f / 3.0                                              # how many signs the light has reached, and how far on
        flash = f - 24                                             # 0, 1, 2: the whole circle flashes; then it cools
        cool = max(0, f - 27)                                      # 1..4
        for k in range(8):
            gx, gy = int(round(cx + R * math.cos(ang(k)))), int(round(cy + R * math.sin(ang(k))))
            lit = run >= k
            fresh = lit and run - k < 1
            if flash >= 0:
                tone = 4 if flash < 3 else (3, 3, 2, 2, 1)[min(cool, 4)]
            else:
                tone = 4 if fresh else 3 if lit else 1
            halo = fresh or 0 <= flash < 3
            cells = set()
            for (x0, y0, x1, y1) in SIGNS[k]:
                m = max(abs(x1 - x0), abs(y1 - y0)) or 1
                for i in range(m + 1):
                    cells.add((gx - 3 + round(x0 + (x1 - x0) * i / m), gy - 4 + round(y0 + (y1 - y0) * i / m)))
            if halo:
                for (x, y) in cells:
                    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        lay.px(x + d[0], y + d[1], RUNE[2])
            for (x, y) in cells:
                lay.px(x, y, RUNE[tone])
        reach = min(8.0, run) if flash < 0 else 8.0                # the line of light along the ring, between the signs
        if cool < 4:
            for i in range(int(reach * 40)):
                u = i / 40.0
                k, part = int(u), u - int(u)
                if part < 0.17 or part > 0.83:
                    continue                                       # it stops short of each sign
                a = ang(0) + u * math.pi / 4
                head = flash < 0 and reach - u < 0.25
                c = RUNE[4] if head or 0 <= flash < 3 else RUNE[3] if cool < 2 else RUNE[2]
                line.px(cx + R * math.cos(a), cy + R * math.sin(a), c)
        lay.rim(RUNE[0]); line.rim(RUNE[0])
        frames.append(over(line.a, lay.a, st.man()))
        alone.append(over(line.a, lay.a))
    return frames, alone, 110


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


BLADE = pal("1c2a5a 4c6cc0 94b8f4 d8e8ff ffffff")
HILT = pal("5a3c08 a87818 e8b83a ffe27a ffffff")


def light_blade(lay, x, y, glint):
    """A short sword of light hanging point down: a gold pommel and guard, a pale blade fifteen long."""
    x, y = int(round(x)), int(round(y))
    lay.px(x, y - 10, HILT[3]); lay.px(x, y - 9, HILT[2]); lay.px(x, y - 8, HILT[2])
    for dx in (-2, -1, 0, 1, 2):
        lay.px(x + dx, y - 7, HILT[3] if dx < 1 else HILT[2])
    for k in range(13):                                            # the blade
        yy = y - 6 + k
        if k < 10:
            lay.px(x - 1, yy, BLADE[3]); lay.px(x, yy, BLADE[4]); lay.px(x + 1, yy, BLADE[2])
        elif k < 12:
            lay.px(x, yy, BLADE[4]); lay.px(x + 1, yy, BLADE[2] if k == 10 else BLADE[3])
        else:
            lay.px(x, yy, BLADE[3])
    if glint:
        lay.px(x - 2, y - 2, BLADE[4]); lay.px(x + 2, y - 2, BLADE[4]); lay.px(x, y - 12, BLADE[4])


def aura_blades(n=20):
    """A slow ring of floating blades of light. Five short swords of pale light, gold at the hilt, hang point down and
    circle the player at the waist, passing behind the back and across in front, each rising and sinking a little out
    of step with the next; the one coming nearest glints. A guard of honour that never leaves. The loop is a fifth of
    a turn, so it never jumps; nothing touches the ground."""
    st = Stage(96, 96, 16, 16)
    cx, cy = st.chest[0] - 2, st.chest[1] + 4
    RX, RY = 20.0, 8.0
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        turn = (2 * math.pi / 5) * f / n
        order = sorted(range(5), key=lambda k: math.sin(k * 2 * math.pi / 5 + turn))
        for k in order:
            a = k * 2 * math.pi / 5 + turn
            near = math.sin(a)
            x = cx + RX * math.cos(a)
            y = cy + RY * near - 3 * math.cos(a) + round(math.sin(a * 2) * 1.5)      # it rides the ring's own wave, so the loop closes
            lay = front if near > 0 else back
            light_blade(lay, x, y, near > 0.85)
        back.rim(BLADE[0]); front.rim(BLADE[0])
        frames.append(over(back.a, st.man(), front.a))
        alone.append(over(back.a, front.a))
    return frames, alone, 120


FX = {"aura_crystals": ("Aura: snow crystals", aura_crystals), "aura_runes": ("Aura: a ring of runes", aura_runes),
      "aura_raincloud": ("Aura: your own rain cloud", aura_raincloud), "aura_blades": ("Aura: a ring of blades of light", aura_blades)}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        build("sh4_" + key, *FX[key])
