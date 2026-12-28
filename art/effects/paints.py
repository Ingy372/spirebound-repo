"""The painted (2D) part of every spell effect, and the list of effects.

Each painter is f(back, front, t, i, n): `back` is drawn under the solid 3D part (if the effect has one), `front`
over it. t runs 0..1 across the effect, i is the frame number, n the number of frames.
EFFECTS lists every effect: its id in the game (SpireFx in lib/spirebound/spells.lua), frames, milliseconds per
frame, and whether it has a solid part in solids.py.

House style (keep to it for new effects):
  - banded shapes (Canvas.orb / flame / band / bolt), not soft fog: three or four hard steps of one palette;
  - one palette per vocation, plus white-hot cores; nothing pastel;
  - big and readable at 1x: the main shape is at least a third of the tile;
  - tall things rise up-left along fx2d.UP; ground marks are true circles;
  - a clear beginning (anticipation), a peak, and a quick fade.
"""
from __future__ import annotations

import math

from fx2d import (CRIMSON, DAY, EMBER, FROST, GOLD, LEAF, ROSE, STEEL, STONE, TILE, VIOLET, bump, ease_in,
                  ease_out, jitter, up)

CX, CY = TILE
WHITE = (255, 255, 255)
DIRT = [(150, 116, 78), (116, 84, 54), (86, 60, 40), (58, 40, 30), (38, 28, 24)]


LOOPS = ("war_banner",)        # effects that repeat seamlessly; must match solids.LOOPS


def frame_time(name, i, n):
    """t for frame i: loops run 0..1 evenly; one-shot effects start a little in, so the first frame shows something"""
    return i / n if name in LOOPS else (i + 0.7) / n


def fade(t, a=0.15, b=0.75):
    """1 in the middle, rising before a and falling after b"""
    if t < a:
        return t / a
    if t > b:
        return max(0.0, (1.0 - t) / (1.0 - b))
    return 1.0


# ------------------------------------------------------------------------------------------------ Vanguard
def steel_arc(back, front, t, i, n):
    """a crescent of steel sweeping round, crimson on its trailing edge"""
    k = min(1.0, (1.0 - t) * 2.2)
    head = 210.0 - 300.0 * ease_out(t)
    tail = 170.0 * (1.0 - 0.4 * t)
    r = 11.5 + 2.0 * t
    front.band(CX, CY, r - 2.2, 4.5, CRIMSON, 0.9 * k, a0=head + 12, a1=head + tail)
    front.band(CX, CY, r, 5.6, STEEL, k, a0=head, a1=head + tail * 0.82)
    front._ring_paint(CX, CY, r + 1.2, 1.6, WHITE, k, 1.0, head, head + tail * 0.4)
    hx, hy = CX + r * math.cos(math.radians(head)), CY - r * math.sin(math.radians(head))
    front.sparkle(hx, hy, 6.0 * k + 1.0, WHITE, k)
    rnd = jitter(3)
    for j in range(4):
        a = math.radians(head + tail * rnd.uniform(0.2, 1.0))
        d = r + rnd.uniform(2.0, 5.0)
        front.dot(CX + d * math.cos(a), CY - d * math.sin(a), 0.9, CRIMSON[1], k)


def skyrend(back, front, t, i, n):
    """light behind the falling sword, then the blow: a white-gold flash and a crimson shock ring"""
    if t < 0.36:
        p = t / 0.36
        h = 61.0 * (1.0 - p * p) + 8.0
        x0, y0 = up(CX, CY, h + 44.0)
        x1, y1 = up(CX, CY, h + 90.0)
        back.flame(x0, y0, x1, y1, 12.0, GOLD, 0.9, taper=0.85)
        back.band(CX, CY, 12.0 - 6.0 * p, 1.4, GOLD, 0.8 * p)
    else:
        p = (t - 0.36) / 0.64
        k = min(1.0, (1.0 - p) * 1.8)
        r = 5.0 + 15.0 * ease_out(p)
        back.orb(CX, CY, 9.0 + 9.0 * ease_out(p), [GOLD[0], GOLD[1], GOLD[2], CRIMSON[2]], 0.85 * k)
        back.band(CX, CY, r, 2.6, CRIMSON, k)
        x1, y1 = up(CX, CY, 62.0)
        back.flame(CX, CY, x1, y1, 20.0 * k + 3.0, [GOLD[1], GOLD[1], GOLD[2], CRIMSON[2]], 0.75 * k, taper=0.35)
        front.orb(CX, CY, 6.0 * k + 1.5, GOLD, k)
        if p < 0.2:
            front.disc(CX, CY, 8.0, WHITE, 0.95, paint=True)
        rnd = jitter(21)
        for _ in range(9):
            a = rnd.uniform(0, 6.28)
            d = 6.0 + 15.0 * ease_out(p) * rnd.uniform(0.6, 1.0)
            x, y = up(CX + math.cos(a) * d, CY + math.sin(a) * d * 0.8, 9.0 * math.sin(p * 3.14))
            front.dot(x, y, 1.3, GOLD[0] if rnd.rand() < 0.5 else CRIMSON[1], k, paint=True)


def oath_halo(back, front, t, i, n):
    """a golden ring turning around a character, with motes of light rising"""
    k = fade(t, 0.12, 0.72)
    x, y = up(CX, CY + 3.0, 15.0)
    R = 15.5
    back.disc(CX - 1.0, CY + 2.0, 12.0, GOLD[3], 0.34 * k, sy=0.6, paint=True)                              # light on the ground
    back.band(x, y, R, 2.2, [GOLD[2], GOLD[3], GOLD[3], GOLD[4]], 0.9 * k, sy=0.42, a0=0, a1=180)          # far side
    front.band(x, y, R, 3.6, GOLD, k, sy=0.42, a0=180, a1=360)
    for j in range(4):
        a = math.radians(360.0 * t + j * 90.0)
        px, py = x + R * math.cos(a), y - R * 0.42 * math.sin(a)
        if math.sin(a) > 0:
            back.dot(px, py, 1.6, GOLD[1], k, paint=True)
        else:
            front.orb(px, py, 3.6, GOLD, k)
            front.sparkle(px, py, 5.0, WHITE, k)
    rnd = jitter(4)
    for j in range(9):
        ph = (t + rnd.rand()) % 1.0
        bx = x + rnd.uniform(-14, 14)
        mx, my = up(bx, y + 12.0, 38.0 * ph)
        front.dot(mx, my, 1.2, GOLD[0] if j % 2 else GOLD[1], k * (1.0 - ph * 0.7), paint=True)


def ground_crack(back, front, t, i, n):
    """cracks in the ground and dust around the rising rock"""
    k = fade(t, 0.06, 0.62)
    rnd = jitter(9)
    for j in range(7):
        a = j * 0.9 + rnd.uniform(-0.2, 0.2)
        L = (10.0 + rnd.uniform(0, 6.0)) * min(1.0, t * 5.0)
        mx, my = CX + math.cos(a) * L * 0.5 + rnd.uniform(-1.5, 1.5), CY + math.sin(a) * L * 0.5 + rnd.uniform(-1.5, 1.5)
        ex, ey = CX + math.cos(a) * L, CY + math.sin(a) * L
        back.line(CX, CY, mx, my, 2.2, DIRT[4], 0.9 * k, paint=True)
        back.line(mx, my, ex, ey, 1.6, DIRT[4], 0.9 * k, taper=0.8, paint=True)
    p = min(1.0, t / 0.75)
    for j in range(9):
        a = rnd.uniform(0, 6.28)
        d = 6.0 + 14.0 * ease_out(p)
        x, y = up(CX + math.cos(a) * d, CY + math.sin(a) * d, 6.0 * p)
        front.orb(x, y, 3.2 + 2.6 * p, [STONE[0], STONE[0], STONE[1], STONE[2]], 0.7 * (1.0 - p))


def war_banner(back, front, t, i, n):
    """a warm ring on the ground around the banner's foot"""
    pulse = 0.8 + 0.2 * math.sin(2 * math.pi * t)
    back.band(CX, CY, 13.0, 1.8, [GOLD[0], GOLD[1], GOLD[2], CRIMSON[3]], 0.9 * pulse)
    for j in range(6):
        a = math.radians(j * 60.0 + 360.0 * t / 6.0)
        back.dot(CX + 13.0 * math.cos(a), CY - 13.0 * math.sin(a), 1.6, CRIMSON[1], pulse, paint=True)


# ------------------------------------------------------------------------------------------------ Ranger
def light_needles(back, front, t, i, n):
    """needles of daylight fall onto the tile; each lands with a flash"""
    rnd = jitter(17)
    for j in range(6):
        gx, gy = CX + rnd.uniform(-11, 11), CY + rnd.uniform(-10, 11)
        start = j * 0.10
        p = (t - start) / 0.36
        if p < 0:
            continue
        if p < 1.0:
            h = 64.0 * (1.0 - p)
            x0, y0 = up(gx, gy, h)
            x1, y1 = up(gx, gy, h + 30.0)
            front.flame(x0, y0, x1, y1, 6.0, DAY, 1.0, taper=0.9)
        else:
            q = min(1.0, (p - 1.0) / 1.0)
            kk = min(1.0, (1.0 - q) * 1.6)
            back.band(gx, gy, 2.0 + 6.0 * ease_out(q), 1.3, DAY, kk)
            front.orb(gx, gy, 4.6 * (1.0 - 0.5 * q), DAY, kk)
            front.sparkle(gx, gy, 6.0 * (1.0 - q) + 0.5, WHITE, kk)


def _sigil(back, front, t, pal, motif):
    """a magic circle on the ground: appears, turns, fades"""
    k = fade(t, 0.2, 0.78)
    rot = 90.0 * t
    r = 15.0 - 5.0 * ease_out(min(1.0, t * 1.4)) if motif == "ember" else 13.0   # the ember one closes in
    back.disc(CX, CY, r, pal[4], 0.42 * k, paint=True)
    back.band(CX, CY, r, 2.0, pal, k)
    back.band(CX, CY, r * 0.6, 1.2, pal, 0.9 * k)
    if motif == "sun":
        for j in range(8):
            a = math.radians(rot + j * 45.0)
            back.line(CX + math.cos(a) * r * 0.66, CY - math.sin(a) * r * 0.66, CX + math.cos(a) * r * 0.95,
                      CY - math.sin(a) * r * 0.95, 1.6, pal[1], k, paint=True)
        back.star(CX, CY, r * 0.56, r * 0.2, 4, pal[2], k, rot=rot * 2)
        back.star(CX, CY, r * 0.36, r * 0.12, 4, pal[0], k, rot=rot * 2)
    elif motif == "ember":
        for j in range(4):
            a = math.radians(rot * 2 + j * 90.0)
            back.line(CX + math.cos(a) * (r - 4.0), CY - math.sin(a) * (r - 4.0), CX + math.cos(a) * (r + 4.0),
                      CY - math.sin(a) * (r + 4.0), 2.0, pal[0], k, paint=True)
        back.star(CX, CY, r * 0.56, r * 0.26, 3, pal[2], k, rot=-rot * 3 + 90)
        back.orb(CX, CY, 2.5 + 3.0 * t, pal, k * (0.5 + 0.5 * t))
    else:  # frost
        for j in range(6):
            a = math.radians(rot + j * 60.0)
            ex, ey = CX + math.cos(a) * r * 0.92, CY - math.sin(a) * r * 0.92
            back.line(CX, CY, ex, ey, 1.5, pal[1], k, paint=True)
            for s in (-1, 1):
                b = a + s * 0.75
                mx, my = CX + math.cos(a) * r * 0.55, CY - math.sin(a) * r * 0.55
                back.line(mx, my, mx + math.cos(b) * 3.8, my - math.sin(b) * 3.8, 1.2, pal[0], k, paint=True)
        back.orb(CX, CY, 3.2, pal, k)


def sun_sigil(back, front, t, i, n):
    _sigil(back, front, t, DAY, "sun")


def ember_sigil(back, front, t, i, n):
    _sigil(back, front, t, EMBER, "ember")


def frost_sigil(back, front, t, i, n):
    _sigil(back, front, t, FROST, "frost")


# ------------------------------------------------------------------------------------------------ Arcanist
def _bolt_path(rnd, x0, y0, x1, y1, steps, wobble):
    pts = [(x0, y0)]
    nx, ny = -(y1 - y0), (x1 - x0)
    L = math.hypot(nx, ny) or 1.0
    for s in range(1, steps):
        f = s / steps
        off = rnd.uniform(-wobble, wobble) * (1.0 - abs(f - 0.5))
        pts.append((x0 + (x1 - x0) * f + nx / L * off, y0 + (y1 - y0) * f + ny / L * off))
    pts.append((x1, y1))
    return pts


def violet_bolt(back, front, t, i, n):
    """lightning strikes the tile from above: two flickers, then the glow dies"""
    stage = min(2, i * 3 // n)                      # 0: first strike, 1: second strike, 2: afterglow
    rnd = jitter(31 + stage)
    sx, sy = up(CX + rnd.uniform(-6, 6), CY, 66.0)
    k = [1.0, 0.85, 0.0][stage]
    glow = [1.0, 0.85, 0.5][stage] * (1.0 - 0.3 * (i % 2))
    back.orb(CX, CY, 15.0 * glow + 2.0, [VIOLET[1], VIOLET[2], VIOLET[3], VIOLET[4]], 0.8 * glow)
    back.band(CX, CY, 5.0 + 11.0 * t, 1.6, VIOLET, min(1.0, (1.0 - t) * 1.5))
    if k > 0:
        pts = _bolt_path(rnd, sx, sy, CX, CY, 7, 10.0)
        w = 2.4 if i % 2 == 0 else 1.7
        front.bolt(pts, w, VIOLET, k)
        mid = pts[3]
        bx, by = mid[0] + rnd.uniform(7, 14), mid[1] + rnd.uniform(5, 13)
        front.bolt(_bolt_path(rnd, mid[0], mid[1], bx, by, 3, 4.0), 1.2, VIOLET, k)
        mid = pts[5]
        bx, by = mid[0] - rnd.uniform(6, 11), mid[1] + rnd.uniform(3, 9)
        front.bolt(_bolt_path(rnd, mid[0], mid[1], bx, by, 3, 3.0), 1.0, VIOLET, k)
    front.orb(CX, CY, 7.0 * glow + 1.0, VIOLET, glow)
    for _ in range(6):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(6, 15)
        x, y = CX + math.cos(a) * d, CY + math.sin(a) * d * 0.8
        front.bolt(_bolt_path(rnd, CX, CY, x, y, 3, 3.5), 0.9, VIOLET, 0.9 * glow)


def meteor(back, front, t, i, n):
    """the meteor's tail of fire, then the blast"""
    if t < 0.44:
        p = t / 0.44
        h = 56.0 * (1.0 - p) + 4.0
        x0, y0 = up(CX, CY, h)
        x1, y1 = up(CX, CY, h + 40.0)
        back.flame(x0, y0, x1, y1, 17.0, EMBER, 1.0, taper=0.85)
        back.orb(x0, y0, 10.0, [EMBER[1], EMBER[2], EMBER[3], EMBER[4]], 0.9)
        back.band(CX, CY, 13.0 - 6.0 * p, 1.5, EMBER, 0.9 * p)                # where it will land
    else:
        p = (t - 0.44) / 0.56
        k = min(1.0, (1.0 - p) * 1.7)
        back.orb(CX, CY, 12.0 + 10.0 * ease_out(p), [EMBER[1], EMBER[2], EMBER[3], EMBER[4]], 0.9 * k)
        back.band(CX, CY, 5.0 + 17.0 * ease_out(p), 3.0, EMBER, k)
        rnd = jitter(13)
        for j in range(8):                                                    # flames leaping up from the crater
            bx = CX + rnd.uniform(-11, 11)
            by = CY + rnd.uniform(-7, 8)
            hh = (14.0 + rnd.uniform(0, 14.0)) * bump(p, 0.25)
            x1, y1 = up(bx, by, hh)
            front.flame(bx, by, x1, y1, 7.5, EMBER, k, taper=0.9)
        front.orb(CX, CY, 12.0 * (1.0 - 0.6 * p), EMBER, k)
        if p < 0.25:
            front.disc(CX, CY, 9.0, WHITE, 0.9, paint=True)


def ember_pillar(back, front, t, i, n):
    """a column of flame roaring up out of the tile"""
    k = fade(t, 0.08, 0.7)
    grow = ease_out(min(1.0, t / 0.3))
    height = 40.0 * grow * (1.0 if t < 0.65 else 1.0 - 0.6 * (t - 0.65) / 0.35)
    rnd = jitter(40 + i)
    back.orb(CX, CY, 14.0, [EMBER[2], EMBER[3], EMBER[4], EMBER[4]], 0.8 * k, sy=0.85)
    back.band(CX, CY, 10.0 + 3.0 * t, 1.5, EMBER, 0.9 * k)
    outer = [EMBER[2], EMBER[2], EMBER[3], EMBER[4]]
    for j in range(3):                                                        # the body: wide at the foot, swaying
        bx = CX + (j - 1) * 4.0 + rnd.uniform(-1.5, 1.5)
        x1, y1 = up(bx + rnd.uniform(-4, 4), CY + 1.0, height * rnd.uniform(0.75, 0.95))
        front.line(bx, CY + 1.0, x1, y1, 17.0, EMBER[4], 0.75 * k, taper=0.8, paint=True)
        front.line(bx, CY + 1.0, x1, y1, 14.0, EMBER[3], k, taper=0.8, paint=True)
    for j in range(7):                                                        # tongues licking out of it
        f = rnd.uniform(0.15, 0.8)
        bx, by = up(CX + rnd.uniform(-6, 6), CY + 1.0, height * f * 0.8)
        side = rnd.choice([-1.0, 1.0])
        x1, y1 = up(bx + side * rnd.uniform(3, 8), by, rnd.uniform(8, 15) * grow)
        front.flame(bx, by, x1, y1, 6.5, outer, k, taper=0.95)
    for j in range(2):                                                        # the bright heart
        bx = CX + (j - 0.5) * 3.0
        x1, y1 = up(bx + rnd.uniform(-3, 3), CY + 2.0, height * rnd.uniform(0.55, 0.7))
        front.line(bx, CY + 2.0, x1, y1, 11.0, EMBER[2], k, taper=0.85, paint=True)
        front.line(bx, CY + 2.0, x1, y1, 7.0, EMBER[1], k, taper=0.9, paint=True)
    x1, y1 = up(CX + rnd.uniform(-2, 2), CY + 2.0, height * 0.36)
    front.line(CX, CY + 2.5, x1, y1, 4.0, EMBER[0], k, taper=0.9, paint=True)
    tx, ty = up(CX, CY, height * 0.8)
    x1, y1 = up(CX + rnd.uniform(-3, 3), CY, height * 1.12)
    front.flame(tx, ty, x1, y1, 7.0, EMBER, k, taper=0.95)                    # the tip
    for j in range(8):                                                        # sparks above
        ph = (t * 1.5 + rnd.rand()) % 1.0
        x, y = up(CX + rnd.uniform(-11, 11), CY, height * 0.5 + 30.0 * ph)
        front.dot(x, y, 1.2, EMBER[1], k * (1.0 - ph), paint=True)


def void_pull(back, front, t, i, n):
    """violet arms spiralling inward to a point"""
    k = fade(t, 0.1, 0.8)
    shrink = 1.0 - 0.5 * ease_in(t)
    x, y = up(CX, CY, 6.0)
    back.disc(x, y, 17.0 * shrink, VIOLET[4], 0.6 * k, paint=True)
    back.band(x, y, 17.0 * shrink, 1.4, [VIOLET[1], VIOLET[2], VIOLET[3], VIOLET[4]], 0.9 * k)
    for arm in range(3):
        base = arm * 120.0 + 420.0 * t
        prev = None
        for s in range(14):
            f = s / 13.0
            a = math.radians(base + f * 230.0)
            r = (2.0 + 15.0 * f) * shrink
            px, py = x + r * math.cos(a), y - r * math.sin(a) * 0.9
            if prev:
                front.line(prev[0], prev[1], px, py, 4.4 * (1.0 - 0.6 * f), VIOLET[3], 0.85 * k, paint=True)
                front.line(prev[0], prev[1], px, py, 2.6 * (1.0 - 0.6 * f), VIOLET[1], k, paint=True)
                if f < 0.55:
                    front.line(prev[0], prev[1], px, py, 1.1, VIOLET[0], k, paint=True)
            prev = (px, py)
    front.orb(x, y, 4.0 + 3.0 * t, VIOLET, k)
    front.sparkle(x, y, 6.0 * t + 1.0, WHITE, k * t)


# ------------------------------------------------------------------------------------------------ Mystic
def thorn_burst(back, front, t, i, n):
    """torn earth under the thorns and green sparks at their height"""
    k = fade(t, 0.08, 0.68)
    back.disc(CX, CY, 13.0, DIRT[3], 0.6 * k, paint=True)
    back.band(CX, CY, 9.0 + 4.0 * ease_out(min(1.0, t * 2.5)), 2.0, DIRT, 0.9 * k)
    rnd = jitter(8)
    for j in range(8):
        a = rnd.uniform(0, 6.28)
        d = 5.0 + 12.0 * ease_out(min(1.0, t * 2.0))
        x, y = up(CX + math.cos(a) * d, CY + math.sin(a) * d, 10.0 * bump(min(1.0, t * 1.6), 0.4))
        back.dot(x, y, 1.4, DIRT[1 + j % 2], k, paint=True)
    g = bump(t, 0.35)
    for j in range(5):
        x, y = up(CX + rnd.uniform(-10, 10), CY + rnd.uniform(-6, 6), 14.0 + rnd.uniform(0, 14.0))
        front.sparkle(x, y, 3.4 * g + 0.3, LEAF[0], g)


def leaf_ward(back, front, t, i, n):
    """a leaf-green bubble around a character, with leaves circling it"""
    k = fade(t, 0.18, 0.7)
    x, y = up(CX, CY + 3.0, 13.0)
    back.disc(x, y, 15.0, LEAF[3], 0.34 * k, sy=1.15, paint=True)
    front.band(x, y, 15.0, 1.8, LEAF, 0.95 * k, sy=1.15)
    front._ring_paint(x, y, 11.5, 2.4, LEAF[0], 0.95 * k, 1.15, 105, 165)                 # highlight
    front.dot(x - 6.5, y - 9.5, 1.6, WHITE, k, paint=True)
    for j in range(5):
        a = math.radians(360.0 * t + j * 72.0)
        px, py = x + 17.5 * math.cos(a), y + 2.0 - 7.0 * math.sin(a) + (j - 2) * 3.0
        layer = back if math.sin(a) > 0 else front
        tilt = a + 1.2
        dx, dy = math.cos(tilt) * 4.2, math.sin(tilt) * 4.2
        nx, ny = -dy * 0.45, dx * 0.45
        layer.poly([(px - dx, py - dy), (px + nx, py + ny), (px + dx, py + dy), (px - nx, py - ny)],
                   LEAF[1] if math.sin(a) <= 0 else LEAF[3], k)
        layer.line(px - dx, py - dy, px + dx, py + dy, 0.8, LEAF[4], 0.9 * k, paint=True)


def ice_spires(back, front, t, i, n):
    """frost spreading on the ground, glints on the crystals, a cold burst as they break"""
    k = fade(t, 0.06, 0.78)
    back.disc(CX, CY, 14.0, FROST[4], 0.5 * k, paint=True)
    back.band(CX, CY, 6.0 + 9.0 * ease_out(min(1.0, t * 2.2)), 1.8, FROST, 0.9 * k)
    rnd = jitter(6)
    g = bump(t, 0.4)
    for j in range(4):
        x, y = up(CX + rnd.uniform(-9, 9), CY + rnd.uniform(-5, 5), 12.0 + rnd.uniform(0, 16.0))
        if (i + j) % 2 == 0:
            front.sparkle(x, y, 5.0 * g + 0.3, WHITE, g)
    if t > 0.66:
        p = (t - 0.66) / 0.34
        for j in range(7):
            a = rnd.uniform(0, 6.28)
            d = 4.0 + 13.0 * p
            x, y = up(CX + math.cos(a) * d, CY + math.sin(a) * d, 8.0)
            front.orb(x, y, 3.6, [WHITE, FROST[0], FROST[1], FROST[2]], 0.8 * (1.0 - p))


def bloom(back, front, t, i, n):
    """a flower of light opens on the tile and lets its sparks go"""
    k = fade(t, 0.1, 0.72)
    open_ = ease_out(min(1.0, t / 0.42))
    x, y = up(CX, CY, 5.0)
    back.disc(x, y, 6.0 + 9.0 * open_, LEAF[4], 0.45 * k, paint=True)
    back.band(x, y, 5.0 + 10.0 * open_, 1.4, LEAF, 0.9 * k)
    rings = ((6, 14.5, [LEAF[0], LEAF[1], LEAF[2], LEAF[3]], 0.0), (6, 10.0, [WHITE, ROSE[1], ROSE[2], (190, 70, 120)], 30.0),
             (5, 5.8, [WHITE, ROSE[0], ROSE[1], ROSE[2]], 12.0))
    for ringn, (count, length, pal, rot0) in enumerate(rings):
        L = length * open_
        for j in range(count):
            a = math.radians(rot0 + j * 360.0 / count + 40.0 * t)
            side = 0.46 - 0.05 * ringn
            for scale, col in ((1.0, pal[3]), (0.86, pal[1]), (0.5, pal[0])):
                LL = L * scale
                tip = (x + math.cos(a) * LL, y - math.sin(a) * LL * 0.88)
                p1 = (x + math.cos(a - side) * LL * 0.58, y - math.sin(a - side) * LL * 0.58 * 0.88)
                p2 = (x + math.cos(a + side) * LL * 0.58, y - math.sin(a + side) * LL * 0.58 * 0.88)
                front.poly([(x, y), p1, tip, p2], col, k)
    front.orb(x, y, 3.4, GOLD, k)
    rnd = jitter(12)
    for j in range(9):
        ph = (t * 1.2 + rnd.rand()) % 1.0
        mx, my = up(x + rnd.uniform(-14, 14), y + rnd.uniform(-4, 6), 32.0 * ph)
        front.dot(mx, my, 1.2, LEAF[0] if j % 2 else ROSE[0], k * (1.0 - 0.6 * ph), paint=True)


# ------------------------------------------------------------------------------------------------ everyone
def clash(back, front, t, i, n):
    """two elements meeting: a white star that bursts into three colours"""
    k = min(1.0, (1.0 - t) * 2.0)
    x, y = up(CX, CY, 10.0)
    r = 6.0 + 16.0 * ease_out(t)
    back.band(x, y, 3.0 + 15.0 * ease_out(t), 2.0, VIOLET, 0.9 * k)
    front.star(x, y, r, r * 0.2, 4, GOLD[2], k, rot=45.0 + 50.0 * t)
    front.star(x, y, r * 0.92, r * 0.2, 4, FROST[2], k, rot=0.0 - 30.0 * t)
    front.star(x, y, r * 0.66, r * 0.22, 8, VIOLET[1], k, rot=22.0)
    front.star(x, y, r * 0.5, r * 0.14, 4, WHITE, k, rot=45.0 * t)
    front.star(x, y, r * 0.5, r * 0.14, 4, WHITE, k, rot=45.0 + 45.0 * t)
    front.disc(x, y, 3.4 * k + 1.0, WHITE, k, paint=True)
    rnd = jitter(2)
    for j in range(9):
        a = rnd.uniform(0, 6.28)
        d = r * rnd.uniform(0.75, 1.25)
        front.dot(x + math.cos(a) * d, y + math.sin(a) * d, 1.2, [GOLD[1], FROST[1], VIOLET[1]][j % 3], k, paint=True)


#        name            id  frames  ms   solid part?
EFFECTS = [
    ("steel_arc", 401, 6, 60, False),
    ("skyrend", 402, 9, 65, True),
    ("oath_halo", 403, 8, 90, False),
    ("ground_crack", 404, 8, 70, True),
    ("war_banner", 405, 8, 125, True),
    ("light_needles", 406, 9, 60, False),
    ("sun_sigil", 407, 10, 110, False),
    ("violet_bolt", 408, 6, 60, False),
    ("meteor", 409, 10, 65, True),
    ("ember_pillar", 410, 8, 75, False),
    ("thorn_burst", 411, 8, 80, True),
    ("leaf_ward", 412, 8, 95, False),
    ("ice_spires", 413, 9, 75, True),
    ("bloom", 414, 9, 85, False),
    ("clash", 415, 6, 60, False),
    ("void_pull", 416, 8, 70, False),
    ("ember_sigil", 417, 10, 110, False),
    ("frost_sigil", 418, 10, 100, False),
]
# Effects that exist only as hand-drawn letters (art/effects/hand/<name>.txt): no painter and no Blender part. Their
# rows are kept apart so nothing here tries to paint them; make_fx.py packs one only once art/effects/hand/handfx.py
# install has put its frames in output/ and listed it in art/effects/hand/installed.json. Ids from the spell session
# (2026-12-23); missile 101 (the long arrow) is packed apart by art/effects/pack_missiles.py.
# Effects from this number up carry the client's "draw on top" flag (tools/install_effects.py): without it the client
# lays a new effect under the engine's own hit mark. Jay approved these looks from films of a build that had it
# (2026-12-26); the older ones stay as he has seen them in play.
TOP_FROM = 455
HAND_ONLY = [
    ("hew_finish", 419, 6, 60, False),
    ("static_ground", 420, 8, 125, False),
    ("spring_ring", 421, 6, 90, False),
    ("banner_plant", 422, 8, 125, False),
    ("banner_fall", 423, 6, 125, False),
    # the signature spells' rank looks (PL7): rank 2 one tile, rank 3 two tiles; 424 to 435 Vanguard and Arcanist,
    # 436 to 447 Ranger and Mystic
    ("heavy_fall", 424, 6, 80, False),
    ("heavy_fall3", 425, 6, 80, False),
    ("whirl_ring", 426, 6, 80, False),
    ("whirl_ring3", 427, 6, 80, False),
    ("split_teeth", 428, 6, 80, False),
    ("split_teeth3", 429, 6, 80, False),
    ("ember_burst", 430, 6, 80, False),
    ("ember_burst3", 431, 6, 80, False),
    ("fire_lick", 432, 6, 80, False),
    ("fire_lick3", 433, 6, 80, False),
    ("arc_node", 434, 6, 80, False),
    ("arc_node3", 435, 6, 80, False),
    ("pierce_burst", 436, 6, 80, False),
    ("pierce_burst3", 437, 6, 80, False),
    ("scatter_rain", 438, 6, 80, False),
    ("scatter_rain3", 439, 6, 80, False),
    ("glance_spark", 440, 6, 80, False),
    ("glance_spark3", 441, 6, 80, False),
    ("frost_burst", 442, 6, 80, False),
    ("frost_burst3", 443, 6, 80, False),
    ("mend_rise", 444, 6, 80, False),
    ("mend_rise3", 445, 6, 80, False),
    ("rime_teeth", 446, 6, 80, False),
    ("rime_teeth3", 447, 6, 80, False),
    ("boss_danger", 448, 10, 100, False),
    ("boss_safe", 449, 10, 100, False),
    ("star_warning", 450, 6, 120, False),
    # Volt Strike's and Piercing Shot's hits (Jay, 2026-12-25: "approve sp1-film-volt-strike", "approve
    # sp1-film-piercing-shot"); 451 and 453, the Ember and Frost hits, still wait for his answer
    ("violet_hit", 452, 6, 80, False),
    ("arrow_hit", 454, 6, 80, False),
    # Fable's first approved batch (Jay, 2026-12-26): Floor 1's weapon hits, Double Nock and Sundering Bolt
    ("hearth_pop", 455, 5, 70, False),
    ("bolt_punch", 456, 5, 70, False),
    ("spear_dust", 457, 6, 80, False),
    ("twin_thunk", 458, 7, 80, False),
    ("sunder_break", 459, 10, 80, False),
    ("sunder_gather", 460, 5, 70, False),
    # and the Mystic's four (the same day): Bloomburst, Rejuvenate, Worldroot, Winter's Breath (one storm in nine pieces)
    ("green_bloom", 461, 8, 80, False),
    ("red_burst_a", 462, 11, 80, False),
    ("red_burst_b", 463, 11, 80, False),
    ("red_burst_c", 464, 11, 80, False),
    ("leafwings", 465, 11, 100, False),
    ("root_clasp", 466, 9, 80, False),
    ("winter_storm_00", 467, 14, 90, False),
    ("winter_storm_01", 468, 14, 90, False),
    ("winter_storm_02", 469, 14, 90, False),
    ("winter_storm_10", 470, 14, 90, False),
    ("winter_storm_11", 471, 14, 90, False),
    ("winter_storm_12", 472, 14, 90, False),
    ("winter_storm_20", 473, 14, 90, False),
    ("winter_storm_21", 474, 14, 90, False),
    ("winter_storm_22", 475, 14, 90, False),
    # Fable's second approved batch (Jay, 2026-12-26, 18:05): Scatter Shot and its ranks, Vinewall, Thornfield, Mass Mend,
    # Bramble Patch (three thickets), Heart of Cinders (the charge and the burst) and Eye of the Tempest's lightning
    ("scatter_stick_a", 476, 8, 80, False),
    ("scatter_stick_b", 477, 8, 80, False),
    ("scatter_more", 478, 9, 80, False),
    ("scatter_most", 479, 9, 80, False),
    ("vine_shoots", 480, 10, 90, False),
    ("needle_thorns_a", 481, 9, 90, False),
    ("needle_thorns_b", 482, 9, 90, False),
    ("mend_cross", 483, 6, 90, False),
    ("briar_a", 484, 10, 100, False),
    ("briar_b", 485, 10, 100, False),
    ("briar_c", 486, 10, 100, False),
    ("cinder_heart", 487, 14, 155, False),
    ("cinder_burst", 488, 11, 80, False),
    ("tempest_bolt", 489, 9, 80, False),
    # 490 to 496: drawn by Fable, Jay's plain "approve" on each (2026-12-26)
    ("rending_tear", 490, 11, 70, False),
    ("snare_noose", 491, 10, 90, False),
    ("mark_ribbon", 492, 9, 100, False),
    ("sap_draw", 493, 10, 80, False),
    ("spring_lap", 494, 8, 90, False),
    ("bark_plates", 495, 9, 100, False),
    ("fern_curl", 496, 9, 100, False),
    # 497 to 505: drawn by Fable, Jay's plain "approve" on each (2026-12-26, late evening)
    ("second_breath", 497, 7, 80, False),
    ("crescent_edge", 498, 8, 70, False),
    ("keen_eye", 499, 8, 90, False),
    ("field_bandage", 500, 7, 90, False),
    ("purify_wash", 501, 8, 90, False),
    ("hail_shards", 502, 10, 80, False),
    ("dew_cross", 503, 7, 90, False),
    ("mend_spark", 504, 7, 80, False),
    ("cinder_pop", 505, 9, 80, False),
    # 506 to 522: drawn by Fable, Jay's plain "approve" on each (2026-12-27): the rod's burst, Shield Bash, Blink, Hawk's Path,
    # Truesight Arrow, Repulse (a ring and three shard pictures), Caltrops (three layouts), Intimidate, Tailwind, Lance Shot,
    # Battle Hymn, Arcane Empower
    ("seed_burst", 506, 9, 70, False),
    ("shield_slam", 507, 10, 80, False),
    ("blink_fold", 508, 7, 70, False),
    ("hawk_feathers", 509, 8, 90, False),
    ("truesight_pierce", 510, 9, 70, False),
    ("force_pop", 511, 7, 70, False),
    ("force_shards_a", 512, 6, 70, False),
    ("force_shards_b", 513, 6, 70, False),
    ("force_shards_c", 514, 6, 70, False),
    ("caltrops_a", 515, 10, 100, False),
    ("caltrops_b", 516, 10, 100, False),
    ("caltrops_c", 517, 10, 100, False),
    ("war_shout", 518, 9, 80, False),
    ("tail_gust", 519, 16, 90, False),
    ("lance_wake", 520, 8, 70, False),
    ("hymn_notes", 521, 16, 100, False),
    ("empower_flare", 522, 16, 90, False),
    # 523 to 538: Jay's "approve" of 2026-12-27, second set: Rally Cry's larger flag, Hawk's Retreat's wing-beat (one drawing
    # for each of the eight ways), the hits of Recoil Shot, Mercy Shot and Rapid Volley, and the shop's lightning bolt
    # finisher (four tile pieces)
    ("rally_pennant", 523, 20, 90, False),
    ("hawk_shove_e", 524, 8, 90, False),
    ("hawk_shove_ne", 525, 8, 90, False),
    ("hawk_shove_n", 526, 8, 90, False),
    ("hawk_shove_nw", 527, 8, 90, False),
    ("hawk_shove_w", 528, 8, 90, False),
    ("hawk_shove_sw", 529, 8, 90, False),
    ("hawk_shove_s", 530, 8, 90, False),
    ("hawk_shove_se", 531, 8, 90, False),
    ("recoil_blast", 532, 7, 70, False),
    ("mercy_seal", 533, 9, 80, False),
    ("volley_pins", 534, 12, 70, False),
    ("fin_bolt_a", 535, 11, 100, False),
    ("fin_bolt_b", 536, 11, 100, False),
    ("fin_bolt_c", 537, 11, 100, False),
    ("fin_bolt_d", 538, 11, 100, False),
    # 539 to 552: Jay's "approve" of 2026-12-27, third set: Pinning Shot's arrow standing at the feet, Arc Bolt's strike and
    # its eight forks, and the falling star finisher drawn again (four tile pieces)
    ("pin_stand", 539, 9, 100, False),
    ("fork_strike", 540, 8, 70, False),
    ("fork_tine_e", 541, 7, 70, False),
    ("fork_tine_ne", 542, 7, 70, False),
    ("fork_tine_n", 543, 7, 70, False),
    ("fork_tine_nw", 544, 7, 70, False),
    ("fork_tine_w", 545, 7, 70, False),
    ("fork_tine_sw", 546, 7, 70, False),
    ("fork_tine_s", 547, 7, 70, False),
    ("fork_tine_se", 548, 7, 70, False),
    ("fin_star_a", 549, 12, 100, False),
    ("fin_star_b", 550, 12, 100, False),
    ("fin_star_c", 551, 12, 100, False),
    ("fin_star_d", 552, 12, 100, False),
    # 553 to 573: the shop pieces Jay approved on 2026-12-28, in the game's form (art/shopfx/stage.py): the scythe and anvil
    # finishers (four tile pieces each), the aura of snow crystals, and the flower prints, molten prints and comet's tail
    # for a walk east, west, south and north. The shop is off: nothing plays them yet but the two finishers' looks.
    ("fin_scythe_a", 553, 13, 100, False),
    ("fin_scythe_b", 554, 13, 100, False),
    ("fin_scythe_c", 555, 13, 100, False),
    ("fin_scythe_d", 556, 13, 100, False),
    ("fin_anvil_a", 557, 13, 100, False),
    ("fin_anvil_b", 558, 13, 100, False),
    ("fin_anvil_c", 559, 13, 100, False),
    ("fin_anvil_d", 560, 13, 100, False),
    ("aura_crystals", 561, 24, 110, False),
    ("trail_flowers_e", 562, 23, 110, False),
    ("trail_flowers_w", 563, 23, 110, False),
    ("trail_flowers_s", 564, 23, 110, False),
    ("trail_flowers_n", 565, 23, 110, False),
    ("trail_molten_e", 566, 23, 110, False),
    ("trail_molten_w", 567, 23, 110, False),
    ("trail_molten_s", 568, 23, 110, False),
    ("trail_molten_n", 569, 23, 110, False),
    ("trail_comet_e", 570, 16, 110, False),
    ("trail_comet_w", 571, 16, 110, False),
    ("trail_comet_s", 572, 16, 110, False),
    ("trail_comet_n", 573, 16, 110, False),
    # 574 to 591: the level-up ring of banners (Jay, 2026-12-28: "approve"), cut tile by tile (art/shopfx/stage.py by_tile):
    # each piece holds its own tile only, so what stands north or west of the player is drawn behind him
    ("lvl_banners_00", 574, 26, 90, False),  # tile -2, -3
    ("lvl_banners_01", 575, 26, 90, False),  # tile -1, -3
    ("lvl_banners_02", 576, 26, 90, False),  # tile 0, -3
    ("lvl_banners_03", 577, 26, 90, False),  # tile 1, -3
    ("lvl_banners_04", 578, 26, 90, False),  # tile -2, -2
    ("lvl_banners_05", 579, 26, 90, False),  # tile -1, -2
    ("lvl_banners_06", 580, 26, 90, False),  # tile 0, -2
    ("lvl_banners_07", 581, 26, 90, False),  # tile 1, -2
    ("lvl_banners_08", 582, 26, 90, False),  # tile -2, -1
    ("lvl_banners_09", 583, 26, 90, False),  # tile -1, -1
    ("lvl_banners_10", 584, 26, 90, False),  # tile 0, -1
    ("lvl_banners_11", 585, 26, 90, False),  # tile 1, -1
    ("lvl_banners_12", 586, 26, 90, False),  # tile -2, 0
    ("lvl_banners_13", 587, 26, 90, False),  # tile -1, 0
    ("lvl_banners_14", 588, 26, 90, False),  # tile 0, 0
    ("lvl_banners_15", 589, 26, 90, False),  # tile 1, 0
    ("lvl_banners_16", 590, 26, 90, False),  # tile -1, 1
    ("lvl_banners_17", 591, 26, 90, False),  # tile 0, 1
]

PAINTERS = {name: globals()[name] for name, *_ in EFFECTS}
