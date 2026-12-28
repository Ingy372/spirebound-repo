#!/usr/bin/env python3
"""Wings redrawn after Jay's answers of 28 December 2026 (art/JAY_SAID.md): one east standing loop each, on the same
wearer, at the one size (Aurora's: 45 to 49 wide, 40 to 46 high). Every pixel is ours.

His words for all four came to one fault: the pair read as ONE shape ("clumped together", "a fan", "the peaking of
the second wing throws off the shape"). So each pair is tested in plain black FIRST: the far wing is set apart from
the near one as on the approved Aurora pair (raised, smaller, dimmer, open air between the two), and the builder
prints how much of the far wing shows clear of the near one and how deep the gap between them is.

  python art/shop/wings5.py magma | leaves | wraith | moth
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import fx as F            # noqa: E402
import wings2 as A        # noqa: E402
import wings4 as W4       # noqa: E402

at, rgba, mix, NEAR, FAR = W4.at, W4.rgba, W4.mix, W4.NEAR, W4.FAR


def two(name, pairs):
    """The black test: how much of the far wing stands clear of the near one, and whether open air parts them."""
    out = []
    for a, b in pairs:
        fa, ne = a[..., 3] > 0, b[..., 3] > 0
        clear = fa & ~ne
        both = fa | ne
        ys, xs = np.nonzero(both)
        gap = 0                                                        # empty pixels shut between the two wings' outer reach:
        for x in range(xs.min(), xs.max() + 1):                        # in a column, air that has far wing above it and near wing below
            col_f, col_n = np.nonzero(fa[:, x])[0], np.nonzero(ne[:, x])[0]
            if len(col_f) and len(col_n) and col_f.max() < col_n.min():
                gap += int((~both[col_f.max():col_n.min(), x]).sum())
        out.append((int(clear.sum()), int(fa.sum()), gap))
    print(f"{name}, in black: far wing pixels clear of the near wing {min(o[0] for o in out)} to {max(o[0] for o in out)} "
          f"of about {int(np.mean([o[1] for o in out]))}; open air between the two wings {min(o[2] for o in out)} to {max(o[2] for o in out)} px a frame")


# ------------------------------------------------------------------------------------------------ Magma Vein
OBS = [(14, 10, 14), (28, 22, 28), (44, 36, 44), (70, 58, 66)]               # dark wing skin: obsidian, dark to light
HOT = [(92, 16, 8), (170, 40, 10), (250, 112, 20), (255, 188, 60), (255, 244, 190)]
RIM = (8, 6, 8, 255)


def heat(u, f, n):
    """How hot the channel is at u (0 at the shoulder, 1 at the edge) in frame f: two crests of light travel outward."""
    best = 0.0
    for lead, strength in ((0.0, 1.0), (0.5, 0.6)):
        d = (u - (f / n + lead)) % 1.0
        d = min(d, 1 - d)
        best = max(best, strength * max(0.0, 1 - d / 0.16))
    return best


def vein_wing(lay, root, f, n, far=False):
    """Jay: "with it called magma vein wings you can do a lot better. lets go for a darks wing color with channels of
    glowing "Magma veins" through it". A drake's wing of dark obsidian skin (the bent arm, wrist and four fingers of
    the last drawing), cracked by channels of magma: one down the arm and each finger, branching into the skin between.
    Light travels along the channels from the shoulder to the edge, twice a loop; behind the crest they cool to a dull
    red, and the skin beside a bright channel is lit by it."""
    beat = math.sin(2 * math.pi * f / n)
    k = 0.58 if far else 0.76
    turn = (22 if far else -17) + (2.5 if far else 3) * beat
    dim = 0.7 if far else 1.0
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    sh, elbow, wrist = P(1, 0), P(-11, -8), P(-20, -23)
    spread = 1.0 + 0.05 * beat
    tips = [P(-50, -14 - 2 * beat), P(-46 * spread, 0), P(-38 * spread, 11), P(-27, 18 * spread)]
    hip = P(-2, 9)

    def sag(p, q, d):
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        return (mid[0] + (wrist[0] - mid[0]) * d, mid[1] + (wrist[1] - mid[1]) * d)

    edge = [wrist]
    for i, t in enumerate(tips):
        edge.append(t)
        nxt = tips[i + 1] if i + 1 < len(tips) else hip
        edge.append(sag(t, nxt, 0.22 if i + 1 < len(tips) else 0.3))
    edge.append(hip)
    lay.poly([sh, elbow] + edge, rgba(OBS[1], dim))
    for i in range(len(tips) - 1):                                    # each panel: a lighter plane under its upper finger
        lay.poly([wrist, tips[i], sag(tips[i], tips[i + 1], 0.7)], rgba(OBS[2], dim))
    lay.poly([sh, sag(tips[-1], hip, 0.55), hip], rgba(OBS[0], dim))
    lay.line([sh, elbow, wrist], rgba(OBS[0]), 5 if not far else 4)   # the arm: a thick dark limb with a light upper edge
    lay.line([sh, elbow, wrist], rgba(OBS[3], dim), 3 if not far else 2)
    lay.line([(sh[0], sh[1] + 1), (elbow[0], elbow[1] + 1), (wrist[0] + 1, wrist[1] + 1)], rgba(OBS[1], dim), 1)
    hot = {}

    def channel(pts, u0, u1, jag=0.0):
        """A channel of magma along pts, its heat read at u0..u1; jag bends it into a crack."""
        segs = []
        for (p, q) in zip(pts, pts[1:]):
            L_ = max(1.0, math.hypot(q[0] - p[0], q[1] - p[1]))
            nx, ny = -(q[1] - p[1]) / L_, (q[0] - p[0]) / L_
            steps = max(2, int(L_ / 4))
            for s_ in range(steps):
                a_ = s_ / steps
                o = jag * (1 if s_ % 2 else -1) * (0 if s_ == 0 else 1)
                segs.append((p[0] + (q[0] - p[0]) * a_ + nx * o, p[1] + (q[1] - p[1]) * a_ + ny * o))
        segs.append(pts[-1])
        m = len(segs) - 1
        for i in range(m):
            u = u0 + (u1 - u0) * i / m
            h = heat(u, f, n)
            col = HOT[min(4, int(round(1 + 3 * h)))] if h > 0.05 else HOT[0 if (i + f) % 5 else 1]
            before = lay.a[..., 3].copy()
            lay.line([segs[i], segs[i + 1]], rgba(col, 0.85 if far else 1.0), 1)
            for y, x in zip(*np.nonzero(lay.a[..., :3].astype(int).sum(-1) * 0 + (np.abs(lay.a[..., :3].astype(int) - np.array(rgba(col, 0.85 if far else 1.0)[:3])).sum(-1) == 0))):
                hot[(x, y)] = max(hot.get((x, y), 0.0), h)

    channel([sh, elbow, wrist], 0.0, 0.3, jag=0.6)
    for i, t in enumerate(tips):
        channel([wrist, t], 0.3, 0.95, jag=0.9)
        if i + 1 < len(tips):                                         # cracks branching into the skin between two fingers
            nxt = tips[i + 1]
            for frac, reach in ((0.45, 0.42), (0.75, 0.5)):
                p = (wrist[0] + (t[0] - wrist[0]) * frac, wrist[1] + (t[1] - wrist[1]) * frac)
                q = (wrist[0] + (nxt[0] - wrist[0]) * (frac + 0.1), wrist[1] + (nxt[1] - wrist[1]) * (frac + 0.1))
                e = (p[0] + (q[0] - p[0]) * reach, p[1] + (q[1] - p[1]) * reach)
                channel([p, e], 0.3 + 0.65 * frac, 0.3 + 0.65 * frac + 0.14, jag=0.7)
    for (x, y), h in list(hot.items()):                               # the skin beside a bright channel is lit by it
        if h > 0.6:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < A.W_ and 0 <= yy < A.H_ and lay.a[yy, xx, 3] and (xx, yy) not in hot:
                    lay.a[yy, xx] = mix(tuple(int(v) for v in lay.a[yy, xx, :3]), (150, 40, 14), 0.12 + 0.3 * h)
    for t in tips:
        lay.px(int(round(t[0])), int(round(t[1])), rgba(OBS[3], dim))
    cl = at(wrist, -3, -4, turn)                                      # the thumb claw on the wrist
    lay.line([wrist, cl], rgba(OBS[3], dim), 1)


def magma():
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        vein_wing(a, (FAR[0] - 3, FAR[1] - 2), f, n, far=True)
        vein_wing(b, NEAR, f, n)
        pairs.append((a.rim(RIM).a, b.rim(RIM).a))
    two("magma", pairs)
    return W4.finish("magmavein2", "Magma Vein wings", pairs, 110)


ALL = {"magma": magma}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(ALL[k]())
