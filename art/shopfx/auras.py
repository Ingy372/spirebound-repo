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


RUNE2 = {"rim": (22, 70, 118, 255), "dim_e": (30, 92, 142, 255), "dim_c": (70, 146, 196, 255), "lit_e": (60, 170, 224, 255),
         "lit_c": (150, 222, 255, 255), "hot_e": (96, 196, 248, 255), "hot_c": (196, 240, 255, 255), "teal": (70, 224, 196, 255)}


def aura_runes(n=32):
    """Runes in a ring underfoot, lighting one after another, redrawn in the manner of Tibia's own drawings of light
    on a floor (its astral glyphs and its glowing rune, studied beside ours): every stroke two to three pixels thick,
    a bright core with an edge of the same colour one step darker, and an outline that is a deep blue, not black; small
    teal studs between the signs. Eight angular signs of our own lie dim in a round ring round his tile; a light takes
    the first, a line of light runs on along the ring to the next, and so round, each staying lit; when the line comes
    home the circle is whole and flashes white once, then cools and begins again. Nothing is drawn over the body."""
    st = Stage(136, 136, 30, 34)
    import numpy as _np
    _ys, _xs = _np.nonzero(st.man()[..., 3])
    cx, cy = int(round((_xs.min() + _xs.max()) / 2)), int(_ys.max()) - 5      # centred on his feet, as the banner ring is (the lead, 2026-12-28)
    R = 24.0
    frames, alone = [], []

    def ang(k):
        return -math.pi / 2 + k * math.pi / 4

    for f in range(n):
        lay, line = st.layer(), st.layer()
        run = f / 3.0
        flash = f - 24
        cool = max(0, f - 27)
        for k in range(8):
            gx, gy = int(round(cx + R * math.cos(ang(k)))), int(round(cy + R * math.sin(ang(k))))
            lit = run >= k
            fresh = lit and run - k < 1
            if 0 <= flash < 3 or fresh:
                core, edge = RUNE2["hot_c"], RUNE2["hot_e"]
            elif (flash >= 3 and cool < 3) or (flash < 0 and lit):
                core, edge = RUNE2["lit_c"], RUNE2["lit_e"]
            else:
                core, edge = RUNE2["dim_c"], RUNE2["dim_e"]
            cells = set()
            for (x0, y0, x1, y1) in SIGNS[k]:
                x0, x1, y0, y1 = x0 * 8 / 6.0, x1 * 8 / 6.0, y0 * 10 / 8.0, y1 * 10 / 8.0
                m = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) or 1
                for i in range(m + 1):
                    cells.add((gx - 4 + round(x0 + (x1 - x0) * i / m), gy - 5 + round(y0 + (y1 - y0) * i / m)))
            for (x, y) in cells:                                   # the edge: one step darker, right and below, so a stroke is two thick
                for d in ((1, 0), (0, 1)):
                    lay.px(x + d[0], y + d[1], edge)
            for (x, y) in cells:
                lay.px(x, y, core)
            sa = ang(k) + math.pi / 8                              # a teal stud between this sign and the next
            sx, sy = int(round(cx + R * math.cos(sa))), int(round(cy + R * math.sin(sa)))
            on = (flash >= 0 and cool < 3) or (flash < 0 and run >= k + 0.5)
            for (dx, dy) in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                lay.px(sx + dx, sy + dy, RUNE2["hot_c"] if on and dx == 0 and dy == 0 else RUNE2["teal"] if on else RUNE2["dim_e"])
        reach = min(8.0, run) if flash < 0 else 8.0
        if cool < 4:
            for i in range(int(reach * 60)):
                u = i / 60.0
                part = u - int(u)
                if part < 0.2 or part > 0.8 or 0.42 < part < 0.58:
                    continue                                       # it stops short of each sign and each stud
                a = ang(0) + u * math.pi / 4
                head = flash < 0 and reach - u < 0.25
                hot = head or 0 <= flash < 3
                line.px(cx + (R + 1) * math.cos(a), cy + (R + 1) * math.sin(a), RUNE2["hot_e"] if hot else RUNE2["lit_e"] if cool < 2 else RUNE2["dim_e"])
                line.px(cx + R * math.cos(a), cy + R * math.sin(a), RUNE2["hot_c"] if hot else RUNE2["lit_c"] if cool < 2 else RUNE2["dim_c"])
        lay.rim(RUNE2["rim"]); line.rim(RUNE2["rim"])
        frames.append(over(line.a, lay.a, st.man()))
        alone.append(over(line.a, lay.a))
    return frames, alone, 110


CLOUD = pal("2c3040 4a5068 6c7490 949cb4 c0c6d6")
RAIN = pal("2a4a8c 4a7ad0 7cb0f4 b8dcff ffffff")
ZAP = pal("8a6a10 e0b82a ffe66a fffbd0 ffffff")


def aura_raincloud(n=16):
    """The joke: a small storm cloud of your own, hanging over your head, raining on you and on nobody else. The cloud
    sits over the middle of him, bobs, and its lobes swell in turn; the rain falls all the way to his feet; twice a loop a tiny fork of lightning flicks inside it and the cloud
    flashes pale; a drop bounces off the helmet."""
    st = Stage(96, 112, 16, 36)
    import numpy as _np
    _ys, _xs = _np.nonzero(st.man()[..., 3])
    hx, hy = int(round((_xs.min() + _xs.max()) / 2)) + 1, int(_ys.min()) - 9      # over the middle of him (Jay, 2026-12-28: "shift it to the right")
    feet_y = int(_ys.max())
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
            x, y = hx + int(dx * 1.25), hy + 7 + bob + fall * (feet_y - hy - 7) / 31.0
            lay = front if i % 3 else back
            lay.px(x, y, RAIN[4]); lay.px(x, y - 1, RAIN[3]); lay.px(x, y - 2, RAIN[3]); lay.px(x, y - 3, RAIN[2])
            if fall > 28:                                          # it ends in a small splash at his feet
                lay.px(x - 1, y, RAIN[3]); lay.px(x + 1, y, RAIN[3])
        if f % 8 in (2, 3):                                        # a drop bounces off the helmet
            sx, sy = hx - 6, st.head[1] - 6
            for d in ((-2, -1), (2, -1)) if f % 8 == 2 else ((-3, -2), (3, -2), (0, -3)):
                front.px(sx + d[0], sy + d[1], RAIN[4])
        cl = st.layer()
        swell = (f // 4) % 3
        for i, (dx, dy, r) in enumerate(((-10, 1, 5.6), (-1, -3, 7.4), (9, 1, 6.0), (-5, 4, 5.2), (4, 4, 5.4))):
            rr = r + (0.9 if i == swell else 0)
            for yy in range(-10, 11):
                for xx in range(-10, 11):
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


STEELB = pal("1a2030 465068 7c8aa4 b4c2d8 e6eefa ffffff")
GOLDB = pal("3e2804 8a5c10 c89024 f0c040 ffe888")
GRIP = pal("2a1408 5a3018 8a5028")


def sword(lay, x, y, turn):
    """A sword hanging point down, its guard at (x, y). turn 0 = seen flat on (the blade five wide), 1 = turned three
    quarters (three wide), 2 = seen edge on (two wide). Steel with a lit edge, a shaded edge and a dark fuller; a gold
    guard with down-turned ends; a wrapped leather grip; a round gold pommel."""
    x, y = int(round(x)), int(round(y))
    hw = (2, 1, 0)[turn]
    for k in range(13):                                            # the blade
        yy = y + 1 + k
        w = hw if k < 9 else max(0, hw - (k - 8) // 2 - (1 if k > 10 else 0))
        if turn == 2:
            lay.px(x, yy, STEELB[4] if k < 11 else STEELB[3]); lay.px(x + 1, yy, STEELB[2]) if k < 10 else None
            continue
        for dx in range(-w, w + 1):
            if dx == -w:
                c = STEELB[5] if k % 6 < 4 else STEELB[4]          # the lit edge
            elif dx == w:
                c = STEELB[1]                                      # the shaded edge
            elif dx == 0 and k < 8:
                c = STEELB[2]                                      # the fuller
            else:
                c = STEELB[4] if dx < 0 else STEELB[3]
            lay.px(x + dx, yy, c)
    gw = (4, 3, 1)[turn]
    for dx in range(-gw, gw + 1 + (1 if turn == 2 else 0)):        # the guard
        lay.px(x + dx, y, GOLDB[4] if dx < 0 else GOLDB[3] if dx < gw else GOLDB[2])
        lay.px(x + dx, y - 1, GOLDB[3] if dx < 1 else GOLDB[2]) if abs(dx) < gw else None
    if turn < 2:
        lay.px(x - gw, y + 1, GOLDB[3]); lay.px(x + gw, y + 1, GOLDB[1])
    for k in range(2, 5):                                          # the grip
        lay.px(x, y - k, GRIP[2] if k % 2 else GRIP[1])
        if turn < 2:
            lay.px(x - 1, y - k, GRIP[2] if k % 2 == 0 else GRIP[1]); lay.px(x + 1, y - k, GRIP[0])
        else:
            lay.px(x + 1, y - k, GRIP[0])
    for dy in (-7, -6, -5):                                        # the pommel
        for dx in ((-1, 0, 1) if dy == -6 and turn < 2 else (0, 1) if turn == 2 else (0,)):
            lay.px(x + dx, y + dy, GOLDB[4] if dx <= 0 and dy < -5 else GOLDB[2])
    if turn < 2:
        lay.px(x - 1, y - 7, GOLDB[3]); lay.px(x + 1, y - 7, GOLDB[2]); lay.px(x - 1, y - 5, GOLDB[2]); lay.px(x + 1, y - 5, GOLDB[1])


def aura_blades(n=20):
    """A ring of blades (Jay, 2026-12-28: "this should look like tibia quality blades floating around him"). Five real
    swords, steel with a lit and a shaded edge and a fuller, gold guards, wrapped grips, hang point down and circle
    him at the waist, and each turns as it goes: seen flat on as it crosses in front of him or behind, three quarters
    on the way round, edge on as it passes his side. Each rises and sinks a little; the one nearest catches the light.
    The loop is a fifth of a turn, so it never jumps; nothing touches the ground."""
    st = Stage(104, 104, 22, 22)
    import numpy as _np
    _ys, _xs = _np.nonzero(st.man()[..., 3])
    cx, cy = (_xs.min() + _xs.max()) / 2.0, (_ys.min() + _ys.max()) / 2.0 - 2      # the ring is centred on the middle of him
    RX, RY = 24.0, 9.0
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        turn = (2 * math.pi / 5) * f / n
        order = sorted(range(5), key=lambda k: math.sin(k * 2 * math.pi / 5 + turn))
        for k in order:
            a = k * 2 * math.pi / 5 + turn
            near = math.sin(a)
            x = cx + RX * math.cos(a)
            y = cy + RY * near + round(math.sin(a * 2) * 1.5) - 4
            side = abs(math.cos(a))                                # 1 at his sides, 0 in front and behind
            tn = 2 if side > 0.88 else 1 if side > 0.5 else 0
            lay = st.layer()
            sword(lay, x, y, tn)
            lay.rim((14, 16, 26, 255))
            if near > 0.9:                                         # it catches the light as it comes nearest
                lay.px(x - 3, y + 4, STEELB[5]); lay.px(x - 4, y + 4, STEELB[5]); lay.px(x - 3, y + 3, STEELB[5]); lay.px(x - 3, y + 5, STEELB[5])
            if near > 0:
                front.a = over(front.a, lay.a)
            else:
                back.a = over(back.a, lay.a)
        frames.append(over(back.a, st.man(), front.a))
        alone.append(over(back.a, front.a))
    return frames, alone, 120


FX = {"aura_crystals": ("Aura: snow crystals", aura_crystals), "aura_runes": ("Aura: a ring of runes", aura_runes),
      "aura_raincloud": ("Aura: your own rain cloud", aura_raincloud), "aura_blades": ("Aura: a ring of blades of light", aura_blades)}

REDRAWN = {"aura_raincloud": "aura_raincloud2", "aura_blades": "aura_blades2", "aura_runes": "aura_runes2"}   # answered items keep their pictures

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        build("sh4_" + REDRAWN.get(key, key), *FX[key])
