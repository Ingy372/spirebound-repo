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


# ------------------------------------------------------------------------------------------------ Leaf-fall
BARK = W4.BARK


def cluster(x, y):
    """A number from -1 to 1 that is the same for leaves growing near each other: a cluster shares its colour."""
    h = (int(x // 5) * 73856093) ^ (int(y // 5) * 19349663)
    return ((h % 1000) / 500.0) - 1.0


def leafwing(lay, root, f, n, far=False):
    """Jay: "it looks more like a banded fan rather than wings. can we use a bunch of clustered leaves to build the wings
    ... they need to be modeled more like wings". The old one was an arc of bough with leaves radiating from it: a fan.
    This is a bird's wing: an arm up from the shoulder to a bend, a long straight leading edge from the bend out to a
    point, and a lower edge that tapers from his hip to that point. It is built of leaves lying like feathers, all
    pointing back along the wing, small ones over the arm, longer rows under them, the longest at the tip; leaves that
    grow together share a colour, so the green-to-red runs in clusters and not in bands."""
    beat = math.sin(2 * math.pi * f / n)
    k = 0.5 if far else 0.66
    turn = (36 if far else -12) + 2.0 * beat
    dim = 0.84 if far else 1.0
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    arm = [P(1, 0), P(-8, -15), P(-22, -19), P(-34, -15)]            # shoulder, bend, along the leading edge, the last joint

    def on_arm(u):
        seg = u * (len(arm) - 1.001)
        j = int(seg)
        return (arm[j][0] + (arm[j + 1][0] - arm[j][0]) * (seg - j), arm[j][1] + (arm[j + 1][1] - arm[j][1]) * (seg - j))

    lay.line(arm[:2], rgba(BARK, 1.0), 2)                             # the bough shows only at the shoulder
    cols = 7
    for depth in (1.0, 0.72, 0.44, 0.16):                  # the trailing row first; each row above laps the one below
        for i in range(cols + 1):
            u = (i + (0.5 if int(round(depth * 50)) % 2 else 0.0)) / cols
            if u > 1:
                continue
            a_ = math.radians(turn + 96 - 78 * u)                     # by his back the leaves hang down; toward the tip they lie back
            dx, dy = -math.cos(a_), math.sin(a_)
            gust = max(0.0, math.sin(2 * math.pi * (u * 0.9 - f / n)))
            length = (19.0 - 7.0 * u) * k * depth
            lift = 2.2 * gust * depth
            b0 = on_arm(u)
            cx, cy = b0[0] + dx * length + dy * lift, b0[1] + dy * length - dx * lift
            tone = u * 0.85 + 0.1 * depth + 0.16 * cluster(cx - root[0], cy - root[1])
            col = W4.leaf_col(tone)
            one = F.Layer(A.W_, A.H_)                                 # each leaf is its own shape with its own dark edge, so the
            W4.one_leaf(one, cx, cy, math.atan2(dy, dx) - 0.45 * gust, col, dim, ((1.0 if depth < 0.2 else 1.2) + 0.2 * depth) * (0.85 if far else 1.0))   # wing reads as leaves, not fur
            one.rim(mix(tuple(int(v * dim) for v in col[:3]), BARK, 0.38))
            lay.a[:] = F.over(lay.a, one.a)


def leaves():
    n, pairs, extra = 12, [], []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        leafwing(a, (FAR[0] - 3, FAR[1] - 2), f, n, far=True)
        leafwing(b, NEAR, f, n)
        e = F.Layer(A.W_, A.H_)                                       # the three falling leaves, exactly as he saw them
        for j, (born, sx, sy, colu) in enumerate(((1, NEAR[0] - 31, NEAR[1] - 9, 0.95), (5, NEAR[0] - 27, NEAR[1] + 4, 0.7), (9, NEAR[0] - 17, NEAR[1] + 12, 0.45))):
            age = (f - born) % n
            if age <= 5:
                x = sx - 1.6 * age
                y = sy + 0.5 * age + 0.45 * age * age * 0.5 + 1.5 * math.sin(age * 1.3 + j)
                if x > W4.EDGE + 1:
                    W4.one_leaf(e, x, y, age * 1.1 + j, W4.leaf_col(colu), 1.0, 0.9)
        e.rim(rgba(BARK))
        extra.append(e.a)
        pairs.append((a.rim(rgba(BARK)).a, b.rim(rgba(BARK)).a))
    two("leaves", pairs)
    return W4.finish("leaffall2", "Leaf-fall wings", pairs, 120, extra=extra)


# ------------------------------------------------------------------------------------------------ Gravecloth
MIST = [(46, 52, 92), (70, 78, 126), (104, 114, 168)]                        # the far wing: the same torn shadow seen through mist, paler


def wraith():
    """Jay: "they look clumped together. i cant see much from the second wing ... i love the color scheme and concept".
    The near wing is the one he saw, drawn by the same code, a little smaller and dropped back to make room. The far
    wing is no longer a copy tucked behind it: it is raised, smaller, a paler misty value of the same shadow under a
    darker rim, and its rags sway out of step with the near wing's, with open air between the two."""
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        W4.wraith_wing(a, (FAR[0] - 2, FAR[1] - 1), f, n, far=True, k=0.72, turn0=27, dim=1.0, shade=MIST, phase=2.4)
        W4.wraith_wing(b, NEAR, f, n, k=0.78, turn0=-16)
        pairs.append((a.rim(rgba(W4.COLD[0])).a, b.rim(rgba(W4.COLD[1])).a))
    two("gravecloth", pairs)
    return W4.finish("gravecloth2", "Gravecloth wings", pairs, 120)


# ------------------------------------------------------------------------------------------------ Glasswing
def moth():
    """Jay: "this one looks kinda like a fan too. i see the moth shape on the first wing, but i think the peaking of the
    second wing throws off the shape and disfigures the wings some". The far wing was the same wing nine degrees
    higher, so slivers of it peeped out all round the near wing's edge and blurred its shape. Now it is a whole,
    smaller moth wing of its own, lifted clear behind the near one, so the near wing keeps the clean moth outline he
    liked and the pair reads as one moth with its wings half raised."""
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        # Jay's second set, 2026-12-28 (the lead): "the far wing still pokes up as a lobe over the near one". The far
        # wing is now the near wing's own shape, the same size and turn, set three pixels further off and up and much
        # darker: a dim edge that follows the near wing's outline, so the pair has one moth outline.
        W4.moth_wing(a, (NEAR[0] - 3, NEAR[1] - 2), f, n, far=True, k=0.92, turn0=-16, fdim=0.42)
        W4.moth_wing(b, NEAR, f, n, k=0.92, turn0=-16)
        pairs.append((a.rim(W4.LEAD).a, b.rim(W4.LEAD).a))
    two("glasswing", pairs)
    return W4.finish("glasswing2", "Glasswing wings", pairs, 120)


ALL = {"magma": magma, "leaves": leaves, "wraith": wraith, "moth": moth}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(ALL[k]())
