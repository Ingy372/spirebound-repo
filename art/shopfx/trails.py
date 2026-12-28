"""Walk effects for the Spire Shop (Fable, night of 2026-12-27). One picture a design: our Vanguard walking east.
A TRAIL falls through the air behind the walker; FOOTPRINTS lie on the ground where each foot came down.
  python art/shopfx/trails.py [name ...]"""
from __future__ import annotations

import math
import sys

from kit import F, Stage, X, X3, build, disc, hsh, over, pal, seg

STEP = 4.0                                                         # the ground passes under him four pixels a frame; a walk is 8 frames

SKY = pal("1e2a5e 3c54a4 6c8ce0 a4c0ff ffffff")


def trail_comet(n=8):
    """A TRAIL: a comet's tail. Light streams back from behind his shoulders: white and widest where it leaves him,
    narrowing fast, and from a third of the way back no longer a ribbon at all but separate stars and a dust of
    sparks that spread, sink a little and thin to nothing some sixty pixels behind. No outline anywhere: it is light,
    not cloth. The stars are fixed in the air and fall behind as he walks."""
    st = Stage(160, 96, 84, 22, walk=True)
    sx, sy = st.chest[0] - 9, st.chest[1] - 6
    LEN = 60
    frames, alone = [], []
    for f in range(n):
        lay = st.layer()
        bob = (0, -1, -1, 0, 0, -1, -1, 0)[f]
        for d in range(0, 34):                                     # the head of the tail: a tapering tongue of light
            u = d / 34.0
            half = 5.0 * (1 - u) ** 1.6
            y = sy + bob * (1 - u) + math.sin((d + f * 4) * 2 * math.pi / 32) * 0.8 * u
            for w in range(-int(half + 0.5), int(half + 0.5) + 1):
                t = abs(w) / (half + 0.3)
                if u > 0.4 and hsh(d + f * 4, w, 2) < (u - 0.4) * 1.7:
                    continue                                       # it breaks up
                lay.px(sx - d, y + w, SKY[4] if t < 0.45 and u < 0.5 else SKY[3] if t < 0.8 and u < 0.75 else SKY[2])
        for j in range(72):                                        # stars and dust, fixed in the air; the pattern repeats every 32 px (one walk)
            i = j // 2
            d = (i * 37 % 32 + f * 4 + (j % 2) * 32) % 64          # distance behind him now
            if d < 6 or d > LEN:
                continue
            u = d / LEN
            spread = 2 + 9 * u
            y = sy + (hsh(i, 9) - 0.5) * 2 * spread + 5 * u * u
            x = sx - d
            big = hsh(i, 4)
            if u > 0.8 and hsh(i, d, 6) < (u - 0.8) * 4:
                continue                                           # the last of it winks out
            if big > 0.62 and u < 0.85:
                X.star(lay, x, y, 3 if u < 0.5 else 2, SKY)
            elif big > 0.4:
                lay.px(x, y, SKY[4] if u < 0.5 else SKY[3]); lay.px(x - 1, y, SKY[3] if u < 0.5 else SKY[2])
            else:
                lay.px(x, y, SKY[3] if u < 0.6 else SKY[2] if u < 0.85 else SKY[1])
        frames.append(over(lay.a, st.man(f)))
        alone.append(lay.a)
    return frames, alone, 110


LEAF = pal("1c4a1c 3a8a2c 6cc44a b0ec80 e8ffc0")
PETALS = [pal("7a2a56 d85a96 ff94c0 ffc8e0 ffffff"), pal("7a5a10 e0a820 ffd84a fff0a0 ffffff"), pal("4a4a8a 8a8ae0 b8b8ff e0e0ff ffffff")]


def flower(lay, x, y, open_, p):
    """A small flower seen from above: open_ 0 = a green shoot, 1 = a bud, 2 = half open, 3 = wide open."""
    x, y = int(round(x)), int(round(y))
    if open_ == 0:
        lay.px(x, y, LEAF[2]); lay.px(x, y - 1, LEAF[3]); lay.px(x + 1, y - 2, LEAF[3])
        return
    for d in ((-2, 1), (2, 1), (-1, 2), (1, 2)):                   # two leaves under it
        lay.px(x + d[0], y + d[1], LEAF[2] if abs(d[0]) == 2 else LEAF[1])
    if open_ == 1:
        lay.px(x, y, p[2]); lay.px(x, y - 1, p[3]); lay.px(x - 1, y, p[1]); lay.px(x + 1, y, p[1])
        return
    r = 2 if open_ == 2 else 4
    for k in range(5):                                             # five petals, each a small round lobe
        a = -math.pi / 2 + k * 2 * math.pi / 5
        cxp, cyp = x + (r - 1) * math.cos(a), y - 1 + (r - 1) * math.sin(a)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if open_ == 2 and (dx or dy):
                    continue
                if abs(dx) + abs(dy) == 2:
                    continue
                lay.px(cxp + dx, cyp + dy, p[4] if dy < 0 or (dx == 0 and dy == 0 and math.sin(a) < 0) else p[3] if dy == 0 else p[2])
    lay.px(x, y - 1, PETALS[1][2] if p is not PETALS[1] else PETALS[0][2])
    if open_ == 3:
        lay.px(x + 1, y - 1, PETALS[1][3] if p is not PETALS[1] else PETALS[0][3])


def trail_flowers(n=8):
    """FOOTPRINTS that flower. Where each foot comes down a green shoot breaks the ground, a bud stands on it within
    two steps, and it opens into a five-petalled flower lying open to the sky (pink from one foot, gold and violet
    from the other); the flowers stay open behind him a while, then close to buds again and draw back into the ground.
    Three small flowers to a print, never a clump: they stand apart."""
    st = Stage(144, 96, 68, 22, walk=True)
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in X3.steps(st, f, landed=X3.LANDED):
            lay = front if foot == 0 else back
            a = age                                                # one flower a footfall, so they stand apart
            if a > 22:
                continue
            open_ = 0 if a < 2 else 1 if a < 4 else 2 if a < 6 else 3 if a < 16 else 2 if a < 19 else 1 if a < 21 else 0
            k = int(round((x + f * 4) / 8.0))                      # which footfall this is along the road: fixes its colour
            flower(lay, x, y - 1, open_, PETALS[(k + foot) % 3])
            if 6 <= a < 16 and (a + foot * 2) % 5 == 0:            # a glint as it stands open
                lay.px(x + 4, y - 5, (255, 255, 255, 255))
        man = st.man(f)
        frames.append(over(back.rim(LEAF[0]).a, man, front.rim(LEAF[0]).a))
        alone.append(over(back.a, front.a))
    return frames, alone, 110


LAVA = pal("0c0a0a 2a1410 7a1c08 d8480c ff9a1c ffe26a ffffff")


CRACKS = [  # cracks as strokes from the print's middle
    [(-6, 0, -2, -1), (-2, -1, 1, 1), (1, 1, 5, 0), (-2, -1, -3, -3), (1, 1, 2, 3), (5, 0, 7, -2)],
    [(-6, 1, -3, 0), (-3, 0, 0, -2), (0, -2, 3, 0), (3, 0, 6, 1), (0, -2, 0, -4), (-3, 0, -4, 3), (3, 0, 4, 3)],
]


def molten_print(lay, x, y, age, foot, sparks=True):
    """One molten print at (x, y), `age` frames after the foot came down (the drawing Jay approved, as a piece of its
    own so the game's tile effects are made from the same pixels)."""
    CR = CRACKS
    x, y = int(round(x)), int(round(y))
    cells = []
    for (x0, y0, x1, y1) in CR[foot]:
        m = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(m + 1):
            cells.append((x + round(x0 + (x1 - x0) * i / m), y + round(y0 + (y1 - y0) * i / m), i / m, CR[foot].index((x0, y0, x1, y1))))
    grow = min(1.0, (age + 1) / 3.0)                       # the cracks run out from the middle in three frames
    shown = [(cx_, cy_) for (cx_, cy_, t, si) in cells if (si < 3 or t <= grow) and (si >= 3 or grow > 0.3 or abs(cx_ - x) < 3)]
    if age < 18:                                           # the crust: a ragged patch of dark rock the cracks lie in
        for dy in range(-5, 6):
            for dx in range(-9, 10):
                e = (dx / 8.5) ** 2 + (dy / 4.2) ** 2 + (hsh(dx, dy, 11 + foot) - 0.5) * 0.5
                if e > 1.0 * min(1.0, 0.5 + age * 0.25):
                    continue
                if age >= 13 and hsh(dx, dy, 3) < (age - 12) * 0.18:
                    continue
                lay.px(x + dx, y + dy, LAVA[1] if e < 0.45 and age < 9 else LAVA[0])
    if age < 7:                                            # the glow beside the cracks
        for (cx_, cy_) in shown:
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                lay.px(cx_ + d[0], cy_ + d[1], LAVA[4] if age < 2 else LAVA[3] if age < 5 else LAVA[2])
    for (cx_, cy_) in shown:                               # the cracks themselves
        if age < 3:
            c = LAVA[6] if age < 2 else LAVA[5]
        elif age < 6:
            c = LAVA[5] if hsh(cx_, cy_, 1) > 0.5 else LAVA[4]
        elif age < 10:
            c = LAVA[4] if hsh(cx_, cy_, 1) > 0.6 else LAVA[3]
        elif age < 14:
            c = LAVA[3] if hsh(cx_, cy_, 1) > 0.7 else LAVA[2]
        elif age < 18:
            if hsh(cx_, cy_, 1) > 0.35:
                continue
            c = LAVA[2]
        else:
            if hsh(cx_, cy_, 8) < (age - 17) * 0.2:
                continue
            c = LAVA[0]
        lay.px(cx_, cy_, c)
    if age < 2 and sparks:                                 # sparks thrown up as it opens
        for k in range(3):
            lay.px(x - 4 + k * 4, y - 4 - age * 2 - (k % 2), LAVA[5])


def trail_molten(n=8):
    """FOOTPRINTS of molten rock. Where each foot comes down the ground cracks open: a small jagged patch split by
    white-hot cracks with an orange glow round them; behind him the cracks narrow and redden, the glow goes out, and
    the patch cools to a black crust that breaks up and is gone. Two crack patterns, one for each foot."""
    st = Stage(144, 96, 68, 22, walk=True)
    CR = [  # cracks as strokes from the print's middle
        [(-6, 0, -2, -1), (-2, -1, 1, 1), (1, 1, 5, 0), (-2, -1, -3, -3), (1, 1, 2, 3), (5, 0, 7, -2)],
        [(-6, 1, -3, 0), (-3, 0, 0, -2), (0, -2, 3, 0), (3, 0, 6, 1), (0, -2, 0, -4), (-3, 0, -4, 3), (3, 0, 4, 3)],
    ]
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in X3.steps(st, f, landed=X3.LANDED):
            if age > 22:
                continue
            lay = front if foot == 0 else back
            molten_print(lay, x, y, age, foot)
        man = st.man(f)
        frames.append(over(back.a, man, front.a))
        alone.append(over(back.a, front.a))
    return frames, alone, 110


DUCK = pal("7a5a08 d8a418 ffd83a fff08a ffffff")
BILL = pal("8a3a08 e87818 ffa838")


def duckling(lay, x, y, step):
    """A duckling seen from its side, walking east: a round yellow body, a round head held up in front, an orange
    bill, a dark eye, a stub of a wing and tail, two orange feet. step 0..3: it rocks left and right and its feet
    change."""
    x, y = int(round(x)), int(round(y))
    rock = (0, 1, 0, -1)[step]
    bob = (0, -1, 0, -1)[step]
    for dy in range(-3, 3):                                        # the body: an oval five tall, seven long
        for dx in range(-4, 4):
            if (dx / 3.9) ** 2 + ((dy + 0.5) / 2.9) ** 2 <= 1:
                t = dx * 0.3 + dy
                lay.px(x + dx, y + dy + bob, DUCK[3] if t < -1.2 else DUCK[2] if t < 1.0 else DUCK[1])
    lay.px(x - 4, y - 2 + bob, DUCK[2]); lay.px(x - 5, y - 3 + bob + (1 if step % 2 else 0), DUCK[3])     # the tail, which wags
    for d in ((-2, -1), (-1, 0), (0, 0), (-1, -1)):                # the wing
        lay.px(x + d[0], y + d[1] + bob, DUCK[1])
    hx, hy = x + 3 + rock, y - 5 + bob
    for dy in range(-2, 3):                                        # the head
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                lay.px(hx + dx, hy + dy, DUCK[4] if dx + dy < -2 else DUCK[3] if dx + dy < 1 else DUCK[2])
    lay.px(hx + 1, hy - 1, (20, 16, 12, 255))                      # the eye
    lay.px(hx + 3, hy, BILL[2]); lay.px(hx + 4, hy, BILL[1]); lay.px(hx + 3, hy + 1, BILL[1])
    for foot, (fx_, lift) in enumerate((((-1, 0, -1, -2)[step], step == 1), ((1, 2, 1, 0)[step], step == 3))):
        lay.px(x + fx_, y + 3 - (1 if lift else 0), BILL[1]); lay.px(x + fx_ + 1, y + 3 - (1 if lift else 0), BILL[2])


def trail_ducklings(n=8):
    """The joke: three ducklings waddle after you in a line, as after their mother. Each rocks from side to side, its
    feet paddling and its tail wagging, a beat behind the one in front, and the last one hurries to keep up (it falls a
    step behind and catches up once a walk). They walk on the ground behind him and never under his feet."""
    st = Stage(144, 96, 68, 22, walk=True)
    fx_, fy = st.feet
    frames, alone = [], []
    for f in range(n):
        lay = st.layer()
        for k in (2, 1, 0):
            lag = (0, 0, (0, 1, 2, 3, 3, 2, 1, 0)[f])[k]           # the last one drops back and catches up
            x = fx_ - 22 - k * 14 - lag
            y = fy + (3, -1, 4)[k]
            duckling(lay, x, y, (f // 1 + k * 1) % 4 if k < 2 else (f * 1 + 2) % 4)
        lay.rim(DUCK[0])
        frames.append(over(lay.a, st.man(f)))
        alone.append(lay.a)
    return frames, alone, 110


FX = {"trail_comet": ("Trail: a comet's tail", trail_comet), "trail_flowers": ("Footprints: flowers", trail_flowers),
      "trail_molten": ("Footprints: molten rock", trail_molten), "trail_ducklings": ("Walk: ducklings", trail_ducklings)}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        build("sh4_" + key, *FX[key])
