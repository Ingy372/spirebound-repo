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
    """A TRAIL: a comet's tail. A ribbon of starlight streams from behind his shoulders, widest and white where it
    leaves him, waving as it goes, thinning to a blue thread and breaking up some forty pixels back; it hangs in the
    air at shoulder height and sinks only a little. Four-armed stars ride in it and are left behind. The wave travels
    one whole length in a walk, so the loop closes."""
    st = Stage(144, 96, 68, 22, walk=True)
    sx, sy = st.chest[0] - 9, st.chest[1] - 6                      # where it leaves him: behind the shoulder
    LEN = 44
    frames, alone = [], []
    for f in range(n):
        lay = st.layer()
        ph = 2 * math.pi * f / n
        bobs = (0, -1, -1, 0, 0, -1, -1, 0)[f]                     # it rides his step
        for d in range(LEN, -1, -1):                               # from the far end to him, so the near part lies on top
            u = d / LEN                                            # 0 at him, 1 at the end
            y = sy + bobs * (1 - u) + 3.0 * u * u * 2 + math.sin(d * 2 * math.pi / 32 - ph) * (1.0 + 2.2 * u)
            x = sx - d
            half = 3.2 * (1 - u) ** 0.8 + 0.4
            if u > 0.72 and (d + f * 4) % 3 == 0:
                continue                                           # the end breaks into dashes
            for w in range(-int(half + 0.5), int(half + 0.5) + 1):
                t = abs(w) / (half + 0.01)
                c = SKY[4] if t < 0.35 and u < 0.45 else SKY[3] if t < 0.7 and u < 0.7 else SKY[2] if u < 0.85 else SKY[1]
                lay.px(x, y + w, c)
        for k in range(5):                                         # stars left behind in the ribbon, fixed to the air
            d = (k * 13 + f * STEP + 5) % 64
            if d > LEN + 6:
                continue
            u = min(1.0, d / LEN)
            y = sy + 6 * u * u + math.sin(d * 2 * math.pi / 32 - ph) * (1.0 + 2.2 * u) + (-5 if k % 2 else 5) * (0.3 + u)
            X.star(lay, sx - d, y, 3 if (k + f) % 4 == 0 and u < 0.7 else 2 if u < 0.8 else 1, SKY)
        lay.rim(SKY[0])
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


INK = pal("0a0e2a 1a2470 3a56d8 7ab4ff e6f6ff")
STROKES = [                                                        # one flourish for each foot, as points from the print's middle
    [(-7, 1), (-4, -2), (-1, -3), (2, -1), (1, 2), (-2, 2), (-3, 0), (0, -1), (4, 0), (7, -2)],
    [(-7, -1), (-5, 2), (-2, 2), (0, 0), (-1, -3), (2, -3), (4, 0), (3, 2), (6, 2), (8, 0)],
]


def trail_ink(n=8):
    """FOOTPRINTS of glowing ink that write themselves. Where each foot comes down a line of ink starts and runs out
    into a looping flourish, as if a pen were signing the ground behind him: its head is a white-blue point of light,
    the line behind it glows blue and then dries to dark ink and thins away. Each foot writes its own flourish."""
    st = Stage(144, 96, 68, 22, walk=True)
    frames, alone = [], []
    for f in range(n):
        back, front = st.layer(), st.layer()
        for (x, y, age, foot) in X3.steps(st, f, landed=X3.LANDED):
            lay = front if foot == 0 else back
            pts = STROKES[foot]
            L = len(pts) - 1
            head = min(1.0, (age + 1) / 6.0)                       # written in six frames
            dry = max(0.0, (age - 9) / 8.0)                        # dries from its start, from frame 9
            gone = max(0.0, (age - 16) / 7.0)
            for i in range(L):
                for q in range(6):
                    u = (i + q / 6.0) / L
                    if u > head or u < gone:
                        continue
                    px_ = x + pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q / 6.0
                    py_ = y + pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q / 6.0
                    near = head - u                                # how far behind the pen
                    c = INK[4] if (near < 0.12 and age < 7) else INK[3] if u > dry + 0.35 or age < 9 else INK[2] if u > dry else INK[1]
                    lay.px(px_, py_, c)
                    if u < 0.5 and u > dry * 0.8 and not gone:     # the stroke is thicker where it starts
                        lay.px(px_, py_ + 1, INK[3] if age < 8 else INK[2] if u > dry else INK[1])
            if age < 6:                                            # the pen's point of light
                i = min(L - 1, int(head * L)); t = head * L - i
                hx = x + pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t
                hy = y + pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
                X.star(lay, hx, hy, 2, INK)
        man = st.man(f)
        frames.append(over(back.rim(INK[0]).a, man, front.rim(INK[0]).a))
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
      "trail_ink": ("Footprints: glowing ink", trail_ink), "trail_ducklings": ("Walk: ducklings", trail_ducklings)}

if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        build("sh4_" + key, *FX[key])
