"""Laying-in for the five effects Jay sent back on 2026-12-23 after the in-game GIFs (art/JAY_SAID.md): the clash burst
(415), the two warning marks (417, 418), Skybrand's falling fire (409) and Springtide's water (421). The common fault
was drawn circles, rings and thin lines "very foreign to tibia"; everything here is lumps, tongues, chips and drops with
a dark line round them. Writes .local/review/fx_hand/base/<name>.txt.

    python art/effects/hand/layin/redo_dec23.py [name ...]
"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lay import Lay, write


def blob_pts(cx, cy, rx, ry, turn=0.0, lob=0.16, n=28, waves=5):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + lob * math.sin(waves * a + turn) + lob * 0.5 * math.sin((waves + 4) * a + turn * 2)
        pts.append((cx + rx * k * math.cos(a), cy - ry * k * math.sin(a)))
    return pts


def blob(c, cx, cy, rx, ry, ch, **kw):
    return c.poly(blob_pts(cx, cy, rx, ry, **kw), ch)


def lump(c, cx, cy, r, chars, edge, turn=0.0, squash=1.0, lob=0.16):
    """A lump of light or fire: nested lumpy shapes, brightest inside and a little up-left, a dark line round it."""
    if r < 1.2:
        c.dot(round(cx), round(cy), chars[0])
        return None
    m = blob(c, cx, cy, r, r * squash, chars[0], turn=turn, lob=lob)
    for k, ch in enumerate(chars[1:], 1):
        f = 1 - k / len(chars) * 0.95
        if r * f >= 1:
            blob(c, cx - r * 0.12 * k, cy - r * 0.12 * k * squash, r * f, r * f * squash, ch, turn=turn + k, lob=lob)
    if edge:
        c.edge(m, edge)
    return m


def chunk(c, x, y, ch, edge=None, s=2):
    """A square spark or drop of s pixels (never a lone pixel when s >= 2)."""
    x, y = round(x), round(y)
    for dy in range(s):
        for dx in range(s):
            c.dot(x + dx, y + dy, ch)
    if edge:
        for dx in range(s):
            c.dot(x + dx, y + s, edge)


# ---------------------------------------------------------------------------------------------------------- 415 clash
def burst(c, C, lens, core, turn=0.0, w=3.4, inner=0.0, chars="gyw", edge="o"):
    """A burst of fat spikes of unequal length round a hot core (Tibia's explosion star, not a ruled one)."""
    n = len(lens)
    for k, L in enumerate(lens):
        if L <= inner + 1:
            continue
        a = turn + 2 * math.pi * k / n
        u = (math.cos(a), -math.sin(a)); q = (-u[1], u[0])
        b = (C + u[0] * inner, C + u[1] * inner)
        tip = (C + u[0] * L, C + u[1] * L)
        m = c.poly([(b[0] + q[0] * w, b[1] + q[1] * w), tip, (b[0] - q[0] * w, b[1] - q[1] * w)], chars[0])
        c.edge(m, edge)
        if L - inner > 5:
            c.line((b[0] + u[0], b[1] + u[1]), (C + u[0] * (inner + (L - inner) * 0.55), C + u[1] * (inner + (L - inner) * 0.55)), chars[1], width=2)
    if core >= 1.5:
        m = blob(c, C, C, core, core, chars[0], turn=turn * 3, lob=0.12)
        c.edge(m, edge)
        blob(c, C, C, core * 0.72, core * 0.72, chars[1], turn=turn, lob=0.1)
        if core >= 3:
            blob(c, C - 0.5, C - 0.5, core * 0.42, core * 0.42, chars[2], lob=0.05)


def clash():
    C = 15.5
    F = []
    c = Lay(32); lump(c, C, C, 4, "yw", "o", lob=0.1); F.append(c)
    c = Lay(32); burst(c, C, (10, 6, 9, 5, 11, 6, 8), 5.5, turn=0.3); F.append(c)
    c = Lay(32); burst(c, C, (15, 9, 13, 8, 15, 10, 12), 7.5, turn=0.3, w=4.2); F.append(c)
    c = Lay(32); burst(c, C, (15.5, 10, 14, 9, 15.5, 11, 13), 5, turn=0.34, w=3.6, inner=4)
    for k in range(4):
        a = 0.9 + k * 1.57
        chunk(c, C + 12.5 * math.cos(a) - 1, C - 12.5 * math.sin(a) - 1, "w", "g")
    F.append(c)
    c = Lay(32); burst(c, C, (15.5, 0, 14.5, 0, 15.5, 0, 13.5), 0, turn=0.38, w=2.4, inner=8)
    lump(c, C, C, 2.2, "gy", None)
    for k in range(5):
        a = 0.5 + k * 1.257
        chunk(c, C + 9 * math.cos(a) - 1, C - 9 * math.sin(a) - 1, "y", "g")
    F.append(c)
    c = Lay(32)
    for k in range(7):
        a = 0.38 + 2 * math.pi * k / 7
        chunk(c, C + (13.5 - k % 2 * 4) * math.cos(a) - 1, C - (13.5 - k % 2 * 4) * math.sin(a) - 1, "y" if k % 2 else "g", "o" if k % 3 == 0 else None)
    F.append(c)
    write("clash", ["# clash (effect 415, 6 frames, one tile): the hit of two elements meeting. A hot white lump bursts into fat",
                    "# unequal spikes, which tear loose and fly out as wedges, then square sparks. Second design (2026-12-23): Jay",
                    "# said the blue 'throws it off and makes it hard to tell whats happening', so no blue or steel here: white",
                    "# and gold with a dark line, so the hit reads over fire, ice or lightning.",
                    "# o the dark line, g gold, y pale yellow, w white."],
          {"o": "6a3206", "g": "f0a01c", "y": "ffe478", "w": "ffffff"}, F)


# ------------------------------------------------------------------------------------------------- 417 and 418 marks
def flame(c, x, y, h, w, lean=0.0, chars="mhp", edge="k"):
    """A tongue of flame standing on the ground: fat at the foot, a bent tip."""
    if h < 2:
        return
    pts = [(x - w / 2, y), (x - w / 2 - 0.6, y - h * 0.4), (x - w * 0.15 + lean * 0.5, y - h * 0.72), (x + lean, y - h),
           (x + w * 0.3 + lean * 0.4, y - h * 0.6), (x + w / 2 + 0.6, y - h * 0.32), (x + w / 2, y)]
    m = c.poly(pts, chars[0]); c.edge(m, edge)
    c.line((x - w / 2 + 1, y), (x + w / 2 - 1, y), chars[0])     # no line under the foot: it grows out of the patch
    if w >= 4 and h >= 5:
        c.poly([(x - w / 4, y - 1), (x - w / 4, y - h * 0.4), (x + lean * 0.5, y - h * 0.68), (x + w / 4, y - h * 0.35), (x + w / 4, y - 1)], chars[1])
        if h >= 8:
            c.line((x, y - 1), (x, y - h * 0.36), chars[2])


def chip(c, x, y, h, w, lean=0.0, chars="mhp", edge="k"):
    """A chip of ice standing in the rime: a cut crystal, lit on the left face."""
    if h < 2:
        return
    top = (x + lean, y - h)
    pts = [(x - w / 2 + 0.5, y), (x - w / 2 + lean * 0.4, y - h * 0.58), top, (x + w / 2 + lean * 0.4, y - h * 0.5), (x + w / 2 - 0.5, y)]
    m = c.poly(pts, chars[0]); c.edge(m, edge)
    c.line((x - w / 2 + 1.5, y), (x + w / 2 - 1.5, y), chars[0])
    if w >= 4 and h >= 5:
        c.poly([(x - w / 2 + 1.5, y - 1), (x - w / 2 + 1 + lean * 0.4, y - h * 0.55), (x + lean, y - h + 2), (x, y - 1)], chars[1])
        c.line((x - 1 + lean * 0.5, y - h * 0.3), (x - 1 + lean * 0.8, y - h * 0.7), chars[2])


def patch(c, rx, ry, turn, inner=True, hot=False, CX=15.5, GY=19.0):
    """The ground itself changed: a lumpy patch, dark-edged, paler toward the middle."""
    m = blob(c, CX, GY, rx, ry, "m", turn=turn, lob=0.14)
    if inner and rx >= 8:
        blob(c, CX, GY - 0.5, rx * 0.66, ry * 0.6, "h", turn=turn + 1, lob=0.12)
        if hot:
            blob(c, CX - 0.5, GY - 0.5, rx * 0.32, ry * 0.3, "p", turn=turn, lob=0.08)
    c.edge(m, "k")
    return m


def ember_mark():
    CX, GY = 15.5, 19.0
    F = []
    #          patch rx, ry   flames: (dx, dy, h, w, lean)
    plan = [
        (5, 3, []),
        (10, 5.5, [(0, 1, 4, 4, 0)]),
        (13, 8, [(-7, 0, 6, 5, -1), (1, 3, 8, 6, 1), (8, -1, 5, 4, 1)]),
        (14, 9, [(-7, 0, 10, 6, 1), (1, 3, 13, 7, -1), (8, -1, 8, 5, -1)]),
        (14, 9, [(-7, 0, 12, 6, -1), (1, 3, 10, 7, 2), (8, -1, 11, 5, 1)]),
        (13.5, 8.5, [(-7, 0, 8, 6, 1), (1, 3, 14, 7, 0), (8, -1, 8, 5, -1)]),
        (14, 9, [(-7, 0, 12, 6, 0), (1, 3, 11, 7, -2), (8, -1, 12, 5, 1)]),
        (14, 9, [(-7, 0, 9, 6, -1), (1, 3, 15, 7, 1), (8, -1, 9, 5, 0)]),
        (14.5, 9.5, [(-7, 0, 13, 7, 1), (1, 3, 16, 8, -1), (8, -1, 13, 6, -1)]),
        (6, 3.2, [(0, 1, 4, 4, 0)]),
    ]
    for i, (rx, ry, fl) in enumerate(plan):
        c = Lay(32)
        patch(c, rx, ry, i * 0.7, hot=i >= 3)
        for dx, dy, h, w, lean in sorted(fl, key=lambda f: f[1]):
            flame(c, CX + dx, GY + dy, h, w, lean)
        if i >= 3:
            for k, (ex, ey) in enumerate([(-12, -9), (11, -11), (-3, -16), (5, -14)]):
                if (i + k) % 3 == 0:
                    chunk(c, CX + ex, GY + ey - i % 2, "h", "k")
        F.append(c)
    write("ember_sigil", ["# ember_sigil (effect 417, 10 frames, one tile): the mark on ground about to be hit. Leave this tile.",
                          "# The ground itself goes red-hot in a lumpy patch that fills the tile, a crack of white heat opens through",
                          "# it and three tongues of flame stand up out of it and grow. Second design (2026-12-23): Jay did not like",
                          "# the drawn circles ('it should have a different indicator'); no circle, no line.",
                          "# k the dark edge, m orange, h bright orange, p pale (the heat)."],
          {"k": "6a1c04", "m": "e2541a", "h": "ff9a2a", "p": "ffe88a"}, F)


def frost_mark():
    CX, GY = 15.5, 19.0
    F = []
    plan = [
        (5, 3, []),
        (10, 5.5, [(0, 1, 4, 4, 0)]),
        (13, 8, [(-8, 0, 6, 5, -1), (0, 4, 7, 6, 0), (8, 0, 5, 5, 1)]),
        (14, 9, [(-8, 0, 9, 6, -3), (0, 4, 11, 7, 0), (8, 0, 8, 6, 3)]),
        (14, 9, [(-9, 0, 9, 6, -5), (0, 4, 10, 7, 0), (9, 0, 9, 6, 5)]),
        (14, 9, [(-9, 0, 10, 6, -5), (0, 4, 11, 7, 0), (9, 0, 10, 6, 5)]),
        (14.5, 9.5, [(-9, 0, 10, 6, -5), (0, 4, 11, 7, 0), (9, 0, 10, 6, 5)]),
        (14, 9, [(-9, 0, 10, 6, -5), (0, 4, 11, 7, 0), (9, 0, 10, 6, 5)]),
        (14.5, 9.5, [(-9, 0, 11, 6, -5), (0, 4, 12, 7, 0), (9, 0, 11, 6, 5)]),
        (6, 3.2, [(0, 1, 4, 4, 0)]),
    ]
    glint = {5: (-9, -9), 6: (1, -8), 7: (9, -8), 8: (-2, -12), 9: (-9, -10)}
    for i, (rx, ry, ch) in enumerate(plan):
        c = Lay(32)
        patch(c, rx, ry, 0.5 + (i % 2) * 0.25, hot=i >= 3)
        for dx, dy, h, w, lean in sorted(ch, key=lambda f: f[1]):
            chip(c, CX + dx, GY + dy, h, w, lean)
        if i in glint:                                       # a white glint running from chip to chip
            gx, gy = glint[i]
            x, y = round(CX + gx), round(GY + gy)
            for d in (-1, 0, 1):
                c.dot(x + d, y, "p"); c.dot(x, y + d, "p")
        F.append(c)
    write("frost_sigil", ["# frost_sigil (effect 418, 10 frames, one tile): the teal mark. For bosses it is the safe place (stand",
                          "# here); for Icefall it is where the ice will land. Rime spreads over the ground in a lumpy patch and four",
                          "# cut chips of ice grow up out of it, a white glint running from one to the next. Second design",
                          "# (2026-12-23): Jay did not like the drawn circles; the shape differs from 417's flames (straight cut",
                          "# chips that stand still, against bent tongues that flicker), so the two never rest on colour alone.",
                          "# k the dark edge, m teal, h bright teal, p pale."],
          {"k": "0c3e52", "m": "1e9cae", "h": "6ae2e6", "p": "e6feff"}, F)


# --------------------------------------------------------------------------------------------------------- 409 meteor
def fireball():
    T = 47.5                                                 # the tile's centre in the 64 frame
    FIRE = "rayw"
    F = []
    fall = [(15, 6, 5.0), (25, 19, 6.0), (36, 33, 7.0), (45, 44, 7.5)]
    for i, (x, y, r) in enumerate(fall):
        c = Lay(64)
        for k in (3, 2, 1):                                  # the tail: lumps of fire left behind, up and to the left
            tx, ty = x - k * 6.5 + (k % 2) * 2, y - k * 8.5
            if ty > -2:
                lump(c, tx, ty, max(1.5, r - k * 1.6), "ra" if k > 1 else "ray", "o", turn=i + k)
        lump(c, x, y, r, FIRE, "o", turn=i * 1.3)
        chunk(c, x + r + 1, y - r - 2 + i % 2 * 3, "y", "r")
        F.append(c)
    c = Lay(64); lump(c, T, T - 1, 13, "ayw", "r", turn=0.4, lob=0.2); lump(c, T - 1, T - 2, 6, "w", None); F.append(c)
    c = Lay(64); m = lump(c, T, T - 1, 15.5, "ray", "o", turn=1.1, lob=0.24)
    for dx, dy in ((-6, 4), (7, -5), (2, 7)):
        lump(c, T + dx, T + dy, 2.2, "w", None)
    F.append(c)
    # the fire breaks into lumps that fly out, with dark cinders among them
    out = [(-13, -9, 6.5), (11, -12, 6), (14, 6, 5.5), (-10, 10, 5.5), (0, -2, 5), (1, 13, 4)]
    for i, (f, shrink) in enumerate(((1.0, 0), (1.18, 1.6), (1.3, 3.2))):
        c = Lay(64)
        for k, (dx, dy, r) in enumerate(out):
            rr = r - shrink - (0.8 if k % 2 else 0)
            x, y = min(61, T + dx * f), min(61, T + dy * f - i * 1.5)
            if rr >= 1.6:
                lump(c, x, y, rr, "ray" if i < 2 else "ra", "o" if rr >= 3 else None, turn=k + i)
            else:
                chunk(c, x, y, "a", "r")
        for k, (dx, dy) in enumerate(((-17, 2), (16, -4), (-6, -16), (8, 14), (-14, -15))):
            x, y = min(61, T + dx * (0.8 + i * 0.12)), min(61, T + dy * (0.8 + i * 0.12) + i * 2)
            chunk(c, x, y, "k", "o")
            if i == 0:
                c.dot(round(x), round(y), "n")
        F.append(c)
    c = Lay(64)
    for dx, dy, ch in ((-15, -12, "a"), (13, -15, "y"), (15, 9, "a"), (-12, 12, "r"), (1, -6, "a"), (-4, 14, "k"), (8, 2, "r")):
        chunk(c, min(61, T + dx), min(61, T + dy), ch, "r" if ch == "y" else None)
    F.append(c)
    write("meteor", ["# meteor (effect 409, 10 frames, two tiles; it stands on its bottom-right tile): fire falling out of the sky.",
                     "# A fat ball of fire comes down at a slant leaving lumps of fire behind it, lands in one white-hot lump,",
                     "# swells into a ragged blast and breaks into lumps of flame and dark cinders that fly out. Second design",
                     "# (2026-12-23): Jay said the grey rocks with their cone tails looked 'out of place'; no rock now, the",
                     "# falling thing is fire, drawn in the lumps of Tibia's own fire.",
                     "# o the dark line, k a cinder, n its lit corner, r red, a orange, y yellow, w the white heat."],
          {"o": "3a1004", "k": "4a3028", "n": "907058", "r": "c62e0c", "a": "f67a16", "y": "ffc62a", "w": "fff2b4"}, F)


# ---------------------------------------------------------------------------------------------------- 421 spring ring
def gout(c, x, y, h, w, lean=0.0, foam=True):
    """A gout of water thrown up from the ground: a fat column with a rounded, foaming head."""
    if h < 2:
        chunk(c, x - 1, y - 1, "b", "o")
        return
    pts = [(x - w / 2, y), (x - w / 2 - 0.5 + lean * 0.3, y - h * 0.5), (x - w * 0.45 + lean, y - h + 1.5), (x + lean, y - h),
           (x + w * 0.45 + lean, y - h + 1.5), (x + w / 2 + 0.5 + lean * 0.3, y - h * 0.5), (x + w / 2, y)]
    m = c.poly(pts, "b"); c.edge(m, "o")
    if w >= 4:
        c.line((x - w / 2 + 1.5 + lean * 0.2, y - 1), (x - w / 2 + 1.5 + lean * 0.8, y - h + 3), "l")
        c.line((x + w / 2 - 1.5 + lean * 0.2, y - 1), (x + w / 2 - 1.5 + lean * 0.6, y - h * 0.55), "d")
    if foam and h >= 6:
        fm = blob(c, x + lean, y - h + 1.5, w * 0.5, 2.0, "w", lob=0.2, n=14)
        c.dot(round(x + lean), round(y - h - 1), "w")


def water():
    CX, CY = 40.5, 45.0                                      # round the caster's feet (the figure is drawn up-left of its tile)
    spots = [(math.cos(math.radians(a)), -math.sin(math.radians(a))) for a in (90, 40, 140, 190, 350, 235, 305)]
    W = dict(chars="blw", edge="o")
    F = []
    #        tongue height, width, how far out the tongues stand (rx, ry), how far they bend outward
    plan = [(3, 5, 8, 4, 0.5), (7, 6, 11, 5.5, 2.0), (11, 7, 14, 7, 3.5), (12, 7, 16, 8, 4.5), (6, 6, 17, 8.5, 4.0), (0, 0, 18, 9, 0)]
    for i, (h, w, RX, RY, lean) in enumerate(plan):
        c = Lay(64)
        for k, (ux, uy) in enumerate(sorted(spots, key=lambda s: s[1])):      # back ones first
            x, y = CX + ux * RX, CY + uy * RY
            hh = h * (0.85 if uy < -0.5 else 1.0) - (k % 3)
            if i < 5:
                m = blob(c, x, y + 0.5, w * 0.7, 2.0, "d", lob=0.15, n=14); c.edge(m, "o")     # its foot: water on the ground
                flame(c, x, y, hh, w, lean=ux * lean, **W)
                if i in (2, 3):                              # foam at the tip
                    chunk(c, x + ux * lean - 1, y - hh - 1, "w", "l")
            if i >= 3:                                        # the tips torn off as fat drops, thrown outward and falling
                t = i - 2
                px = x + ux * (lean + t * 2.5)
                py = y - hh - 4 + t * t * 2.2 if i < 5 else y - 1 + (k % 3)
                chunk(c, px, py, "l", "d")
                if i == 5:
                    m = blob(c, x - ux * 2, y, 2.4, 1.3, "b", n=10, lob=0.1); c.edge(m, "o")
        F.append(c)
    write("spring_ring", ["# spring_ring (effect 421, two tiles, 6 frames): spring water breaking out of the ground round the caster.",
                          "# Seven tongues of water jump out of the ground in a widening round, bend outward with foam at the tip, lose their",
                          "# tips as thrown drops and fall back. Second design (2026-12-23): Jay said the drawn ring of water 'looks",
                          "# out of place'; no ring now, tongues and drops in the manner of Tibia's own splashes.",
                          "# o the dark line, d deep water, b water, l pale water, w white foam."],
          {"o": "0c2e5a", "d": "1a5aa6", "b": "2e94e0", "l": "8ad6ff", "w": "f4fdff"}, F)


ALL = {"clash": clash, "ember_sigil": ember_mark, "frost_sigil": frost_mark, "meteor": fireball, "spring_ring": water}
if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL):
        ALL[n]()
