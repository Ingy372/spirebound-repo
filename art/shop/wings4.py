#!/usr/bin/env python3
"""More wings for the Spire Shop (Jay, 2026-12-27: "i would like a few more wings to be worked on over night"; brief:
docs/design/shop-art-night-brief-2026-12-27.md). One pair a design, facing east, standing, alive, on the same player
as the Aurora pair and at its size (wings3.ONE_SIZE: 47 wide, 43 high). Every pixel is ours: nothing here starts from
a Tibia picture.

  python art/shop/wings4.py magma | moth | wraith | clock | chicken
      -> art/shop/out/wings_<name>/{f_NN.png, E_still.png, film.png, sheet.png, black.png}
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import motion as M  # noqa: E402
import wings2 as A  # noqa: E402
import holes  # noqa: E402

NEAR, FAR = (A.OX + 35, A.OY + 45), (A.OX + 35, A.OY + 43)      # where the Aurora pair joins his back, facing east
GREY, DARK = (128, 128, 128, 255), (34, 40, 34, 255)


def rgba(c, k=1.0):
    return tuple(int(max(0, min(255, v * k))) for v in c[:3]) + (255,)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def at(root, dx, dy, turn=0.0, k=1.0):
    """A point of a wing given from its root: back is -x, up is -y; turned by `turn` degrees (up positive), scaled k."""
    g = math.radians(turn)
    x, y = dx * k, dy * k
    return (root[0] + x * math.cos(g) - y * math.sin(g), root[1] + x * math.sin(g) + y * math.cos(g))


def man():
    m = np.zeros((A.H_, A.W_, 4), np.uint8)
    m[A.OY:A.OY + 64, A.OX:A.OX + 64] = np.array(Image.open(X.VAN / "E_0.png").convert("RGBA"))
    return m


def finish(name, title, pairs, ms, extra=None):
    """pairs: for each frame (far layer array, near layer array), rims already drawn. Writes the folder and prints
    the size of the pair, what shows of it, and the hole check."""
    d = M.OUT / f"wings_{name}"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    m = man()
    frames, wings = [], []
    for f, (a, b) in enumerate(pairs):
        w = F.over(a, b)
        for patch in holes.enclosed(w):                             # no lone empty pixel shut inside a wing
            if len(patch) <= 8:
                for x, y in sorted(patch):
                    w[y, x] = w[y, x - 1]
        st = F.over(w, m)
        if extra:
            st = F.over(st, extra[f])
        Image.fromarray(w[:, :118]).save(d / f"f_{f:02d}.png")
        wings.append(w)
        frames.append(np.ascontiguousarray(st[14:, :118]))
    Image.fromarray(frames[0]).save(d / "E_still.png")
    film = []
    h, wd = frames[0].shape[:2]
    for a in frames:
        im = Image.new("RGBA", (12 + 2 * (wd + 8) + 2 * (wd * 3 + 8) + 4, 26 + h * 3 + 12), (60, 60, 66, 255))
        ImageDraw.Draw(im).text((12, 6), title + ":  game size on grey and on dark ground  |  then three times the size", fill=(235, 235, 235, 255))
        x = 12
        for z in (1, 3):
            for bg in (GREY, DARK):
                t = Image.new("RGBA", (wd, h), bg)
                t.alpha_composite(Image.fromarray(a))
                im.alpha_composite(t.resize((wd * z, h * z), Image.NEAREST), (x, 26))
                x += wd * z + 8
        film.append(im)
    film[0].save(d / "film.png", save_all=True, append_images=film[1:], duration=ms, loop=0)
    n = len(frames)
    per = min(n, 6)
    sh = Image.new("RGBA", (12 + per * (wd * 2 + 6), 12 + math.ceil(n / per) * (h * 2 + 6)), GREY)
    bl = Image.new("RGBA", (12 + n * (wd // 2 + 6), 12 + 60), GREY)
    for f, a in enumerate(frames):
        t = Image.new("RGBA", (wd, h), DARK if (f // per) % 2 else GREY)
        t.alpha_composite(Image.fromarray(a))
        sh.alpha_composite(t.resize((wd * 2, h * 2), Image.NEAREST), (12 + (f % per) * (wd * 2 + 6), 12 + (f // per) * (h * 2 + 6)))
        k = np.zeros((A.H_, A.W_, 4), np.uint8)
        k[..., 3] = (wings[f][..., 3] > 0) * 255                    # the pair alone, in plain black, at game size
        bl.alpha_composite(Image.fromarray(k).crop((32, 40, 32 + wd // 2 + 6, 100)), (12 + f * (wd // 2 + 6), 12))
    sh.save(d / "sheet.png")
    bl.save(d / "black.png")
    sizes = []
    for w in wings:
        ys, xs = np.nonzero(w[..., 3])
        sizes.append((int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)))
    w0 = wings[0]
    shows = (w0[..., 3] > 0) & ~(m[..., 3] > 0)
    ys, xs = np.nonzero(shows)
    print(f"{name}: the pair is {min(s[0] for s in sizes)} to {max(s[0] for s in sizes)} wide and {min(s[1] for s in sizes)} to {max(s[1] for s in sizes)} high over its {n} frames"
          f" (Aurora: 45 to 49 wide, 40 to 46 high); standing {sizes[0][0]} x {sizes[0][1]}, {int((w0[..., 3] > 0).sum())} px; what shows beside him {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1}")
    print("  pixels that differ from the frame before:", [int((frames[f] != frames[f - 1]).any(-1).sum()) for f in range(n)])
    print("  enclosed empty pixels in each frame:", [sum(len(p) for p in holes.enclosed(w)) for w in wings], "; touches the picture's edge:", any(w[0].any() or w[:, 0].any() for w in wings))
    return d


# ------------------------------------------------------------------------------------------ 1. Magmavein wings
SKIN = [(34, 12, 16), (58, 16, 20), (84, 24, 24), (112, 34, 28)]            # a drake's wing skin, dark to light
HOT = [(150, 30, 10), (226, 84, 16), (255, 150, 30), (255, 220, 96), (255, 250, 214)]
BONE = (26, 10, 14, 255)


def glow(u, f, n):
    """Molten light: a bright pulse runs out from the root along the veins once a loop; u is how far out a point is."""
    p = (u - f / n) % 1.0
    k = max(0.0, 1.0 - min(p, 1.0 - p) * 3.4)                        # 1 at the pulse, falling to 0 a third of the way either side
    return rgba(HOT[min(4, int(0.99 + k * 4.0))])                    # never darker than a dull red-orange


def magma_wing(lay, root, f, n, far=False):
    """A drake's wing in the Gravecloth's gesture (the lead, 2026-12-27: the first "reads as a ball or a leaf, not a
    wing"): one strong arm bone rising from the shoulder to a clawed wrist, four long finger bones sweeping back and
    down from it, dark skin scalloped between their tips. The molten light runs from the shoulder out along arm and
    fingers once a loop; between pulses the bones still glow dull red."""
    beat = math.sin(2 * math.pi * f / n)
    k = 0.76 if far else 0.84
    turn = (17 if far else 0) + 3 * beat
    dim = 0.62 if far else 1.0
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    # third drawing (the lead: "still a fan, because every bone starts from one point ... a clear bent limb: shoulder, up to an
    # elbow, on to a wrist at the top, and the finger bones start from the WRIST"): the upper arm goes back and up to the elbow,
    # the forearm climbs steeply to the wrist, the highest point, and the four fingers leave the wrist backward and downward only.
    sh, elbow, wrist = P(1, 0), P(-11, -8), P(-20, -23)
    spread = 1.0 + 0.06 * beat
    tips = [P(-50, -14 - 2 * beat), P(-46 * spread, 0), P(-38 * spread, 11), P(-27, 18 * spread)]
    hip = P(-2, 9)

    def sag(p, q, d):
        mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        return (mid[0] + (wrist[0] - mid[0]) * d, mid[1] + (wrist[1] - mid[1]) * d)

    edge = [wrist]
    for i, t in enumerate(tips):
        edge.append(t)
        nxt = tips[i + 1] if i + 1 < len(tips) else hip
        edge.append(sag(t, nxt, 0.2 if i + 1 < len(tips) else 0.3))   # the skin hangs in a scallop between two finger tips, no loose spikes
    edge.append(hip)
    lay.poly([sh, elbow] + edge, rgba(SKIN[1], dim))
    for i in range(len(tips) - 1):                                    # each panel: lit along its upper bone, dark under it
        lay.poly([wrist, tips[i], sag(tips[i], tips[i + 1], 0.62)], rgba(SKIN[2], dim))
    lay.poly([sh, elbow, wrist, sag(tips[-1], hip, 0.55)], rgba(SKIN[1], dim))   # the skin between the arm and his body
    lay.poly([sh, sag(tips[-1], hip, 0.55), hip], rgba(SKIN[0], dim))            # the shadow by his back

    def bone(p, q, u0, u1, w=1):
        steps = 9
        for s_ in range(steps):
            a_, b_ = s_ / steps, (s_ + 1) / steps
            lay.line([(p[0] + (q[0] - p[0]) * a_, p[1] + (q[1] - p[1]) * a_), (p[0] + (q[0] - p[0]) * b_, p[1] + (q[1] - p[1]) * b_)],
                     rgba(glow(u0 + (u1 - u0) * a_, f, n), 0.8 if far else 1.0), w)

    for i in range(len(tips) - 1):                                    # a fine vein down the middle of each panel, lit after the bones
        e = sag(tips[i], tips[i + 1], 0.5)
        m = ((wrist[0] + e[0]) / 2, (wrist[1] + e[1]) / 2)
        bone(m, e, 0.72, 0.95)
    lay.line([sh, elbow, wrist], rgba(BONE, 1.0), 6 if not far else 5)   # the arm: thick, dark, with the fire in its marrow
    lay.line([sh, elbow, wrist], rgba(SKIN[3], dim), 4 if not far else 3)
    for j in (elbow, wrist):                                          # a knuckle at the elbow and the wrist
        lay.poly([(j[0] - 2.4, j[1]), (j[0], j[1] - 2.4), (j[0] + 2.4, j[1]), (j[0], j[1] + 2.4)], rgba(SKIN[3], dim))
    bone(sh, elbow, 0.0, 0.14)
    bone(elbow, wrist, 0.14, 0.3)
    for t in tips:                                                    # the fingers
        bone(wrist, t, 0.3, 0.9)
        lay.px(int(round(t[0])), int(round(t[1])), rgba((238, 226, 200), dim))   # a pale claw on each tip
    cl = at(wrist, -3, -4, turn)                                      # the thumb claw on the wrist
    lay.line([wrist, cl], rgba((238, 226, 200), dim), 1)
    lay.px(int(round(wrist[0])), int(round(wrist[1])), rgba(HOT[4] if f % n in (2, 3) else HOT[2], dim))


def magma():
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        magma_wing(a, (FAR[0] - 2, FAR[1] - 1), f, n, far=True)     # the far wing stands higher and further back, so it shows
        magma_wing(b, NEAR, f, n)
        pairs.append((a.rim(BONE).a, b.rim(BONE).a))
    return finish("magma", "Magmavein wings", pairs, 110)


# ------------------------------------------------------------------------------------------ 2. Glasswing (moth) wings
LEAD = (38, 26, 58, 255)                                                     # the leading between the panes
# the glass by ring, from his back outward: amber, then rose and violet, then sapphire and teal; two shades a ring
JEWEL = [[(255, 184, 52), (242, 128, 40)], [(228, 62, 112), (164, 82, 216)], [(60, 122, 238), (44, 192, 206)]]
FORE = [(1, 0), (-7, -15), (-19, -24), (-36, -26), (-41, -21), (-37, -10), (-30, -4), (-18, -1), (-9, 2)]
HIND = [(1, 1), (-10, 3), (-22, 3), (-30, 6), (-32, 13), (-26, 16), (-23, 23), (-17, 15), (-6, 9)]
EYE = (-30, -16)


def moth_wing(lay, root, f, n, far=False, k=None, turn0=None, fdim=0.6):
    """A great moth's wing as a leaded window: panes cut by veins that fan from the root and by two arcs across them,
    an eye of pale glass near the tip, and a band of daylight that crosses the panes once a loop."""
    beat = math.sin(2 * math.pi * f / n)
    k = k or (0.8 if far else 0.9)                                  # the extra arguments are for art/shop/wings5.py (Jay, 2026-12-28);
    turn = ((9 if far else 0) if turn0 is None else turn0) + 2.5 * beat   # left out, the wing is drawn exactly as before
    close = 1.0 - 0.05 * (1 - beat) / 2                              # the wings draw together a little and open again
    g = math.radians(turn)
    for shape, lo, hi, bands in ((FORE, -150.0, 10.0, (13.0, 25.0)), (HIND, -200.0, -20.0, (11.0, 21.0))):
        im = Image.new("L", (A.W_, A.H_), 0)
        ImageDraw.Draw(im).polygon([at(root, x * close, y, turn, k) for x, y in shape], fill=255)
        mask = np.array(im) > 0
        ys, xs = np.nonzero(mask)
        pane = {}
        for y, x in zip(ys, xs):
            dx, dy = (x - root[0]) / k, (y - root[1]) / k             # back into the wing's own measure
            ux, uy = (dx * math.cos(-g) - dy * math.sin(-g)) / close, dx * math.sin(-g) + dy * math.cos(-g)
            r = math.hypot(ux, uy)
            a_ = math.degrees(math.atan2(-uy, -ux))                   # 0 straight back, 90 straight up
            e = math.hypot(ux - EYE[0], uy - EYE[1]) if shape is FORE else 99
            if e < 1.6:
                pane[(y, x)] = ("eye", 0)
            elif e < 4.2:
                pane[(y, x)] = ("ring", 0)
            else:
                pane[(y, x)] = (int((a_ + 200) // 17), sum(r > b for b in bands))
        for (y, x), p in pane.items():
            lead = any(pane.get(q, p) != p for q in ((y, x + 1), (y + 1, x)))
            if lead and p[0] != "eye":
                lay.a[y, x] = rgba(LEAD, 0.7 if far else 1.0)
                continue
            if p[0] == "eye":
                c = (255, 244, 190)
            elif p[0] == "ring":
                c = (30, 40, 110)
            else:
                c = JEWEL[p[1]][p[0] % 2]
            u = ((x - root[0]) * 0.75 - (y - root[1]) * 0.66) / 46.0   # 0 at his back, about -1 at the far tips
            d = (u + f / n) % 1.0
            d = min(d, 1.0 - d)
            lit = max(0.0, 1.0 - d * 5.0)                             # the band of light
            c = mix(rgba(c, 0.78), (255, 255, 244), 0.62 * lit)
            lay.a[y, x] = rgba(c, fdim) if far else c
    lay.line([at(root, 1, 0, turn, k), at(root, -7, -1, turn, k)], rgba((70, 52, 46), 0.7 if far else 1.0), 2)   # the stalk it hangs on


def moth():
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        moth_wing(a, FAR, f, n, far=True)
        moth_wing(b, NEAR, f, n)
        pairs.append((a.rim(LEAD).a, b.rim(LEAD).a))
    return finish("moth", "Glasswing wings", pairs, 120)


# ------------------------------------------------------------------------------------------ 3. Gravecloth (wraith) wings
SHADE = [(14, 12, 26), (30, 26, 52), (52, 46, 86)]                           # torn shadow, darkest first
COLD = [(44, 84, 150), (92, 178, 250), (196, 236, 255)]                      # its cold edge


# The one size (Aurora's widest is 49). Measured, the pair ran to 55 wide in ten frames of twelve, and not at the trailing end, as
# first said: the rags nearest his back swayed forward under his body, where they are hidden. No rag is drawn past these two columns.
EDGE, INNER = 43.6, 90.4


def wraith_wing(lay, root, f, n, far=False, k=None, turn0=None, dim=None, shade=None, phase=0.0):
    """A wing of torn shadow: a thin spectral bone, and hanging from it one dark cloth whose lower edge is torn into
    seven long rags. The rags sway like smoke, each in its own time, and each burns away at its end in cold blue,
    a curl of it trailing off the tip. Two slits in the cloth let the cold light through."""
    beat = math.sin(2 * math.pi * f / n)
    k = k or (0.84 if far else 0.94)                                # the four extra arguments are for art/shop/wings5.py (Jay, 2026-12-28);
    turn = ((10 if far else 0) if turn0 is None else turn0) + 2.5 * beat   # left out, the wing is drawn exactly as before
    dim = dim or (0.7 if far else 1.0)
    SHADE = shade or globals()["SHADE"]
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    arm = [P(1, 0), P(-7, -13), P(-17, -20), P(-28, -21), P(-35, -16)]

    def on_arm(u):
        seg = u * (len(arm) - 1.001)
        j = int(seg)
        return (arm[j][0] + (arm[j + 1][0] - arm[j][0]) * (seg - j), arm[j][1] + (arm[j + 1][1] - arm[j][1]) * (seg - j))

    def hang(u, depth, sway):
        a_ = math.radians(turn + 100 - 64 * u)                        # by his back the cloth hangs down, at the tip it trails back
        dx, dy = -math.cos(a_), math.sin(a_)
        L = (15 + 12 * math.sin(math.pi * (0.2 + 0.62 * u))) * (1 - 0.42 * u) * k * depth
        b0 = on_arm(u)
        q = (b0[0] + dx * L - dy * sway, b0[1] + dy * L + dx * sway)
        while (q[0] < EDGE or q[0] > INNER) and L > 1:                                  # the one size: a rag that would sway past Aurora's width is
            L -= 0.5                                                  # drawn shorter by as much as it takes, and nothing else moves
            q = (b0[0] + dx * L - dy * sway, b0[1] + dy * L + dx * sway)
        return q

    rags, edge, tips = 7, [], []
    for i in range(rags):
        sw = 2.6 * math.sin(2 * math.pi * (-f / n) + i * 1.9 + phase)
        u0, u1, u2 = i / rags, (i + 0.5) / rags, (i + 1) / rags
        edge += [hang(u0, 0.5, 0), hang(u1 - 0.2 / rags, 0.86, sw * 0.6), hang(u1, 1.0, sw), hang(u1 + 0.2 / rags, 0.84, sw * 0.6)]
        tips.append((u1, sw))
    edge.append(hang(1.0, 0.5, 0))
    lay.poly(arm + edge[::-1], rgba(SHADE[0], dim))
    lay.poly(arm + [hang(u / 10, 0.42, 0) for u in range(10, -1, -1)], rgba(SHADE[1], dim))       # the cloth is paler under the bone
    for i, (u1, sw) in enumerate(tips):
        top, mid, end = on_arm(u1), hang(u1, 0.55, sw * 0.3), hang(u1, 1.0, sw)
        lay.line([(top[0] + (mid[0] - top[0]) * 0.25, top[1] + (mid[1] - top[1]) * 0.25), mid], rgba(SHADE[2], dim), 1)   # a fold down each rag
        lay.line([hang(u1, 0.84, sw * 0.7), end], rgba(COLD[0], dim), 1)                                                 # its end burns cold
        curl = hang(u1, 1.16, sw * 1.9)
        lay.line([end, curl], rgba(COLD[0], dim), 1)
        lay.px(int(round(end[0])), int(round(end[1])), rgba(COLD[2 if (i + f) % 3 == 0 else 1], dim))
    for u in (0.36, 0.66):                                            # two slits the cold light comes through
        lay.line([hang(u, 0.2, 0), hang(u + 0.02, 0.42, 0)], rgba(COLD[1], dim), 1)
    lay.line(arm, rgba((150, 190, 236), 0.6 if far else 1.0), 1)      # the bone
    for q in arm[1:]:
        lay.px(int(round(q[0])), int(round(q[1])), rgba((226, 244, 255), dim))


def wraith():
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        wraith_wing(a, FAR, f, n, far=True)
        wraith_wing(b, NEAR, f, n)
        pairs.append((a.rim(rgba(COLD[0])).a, b.rim(rgba(COLD[1])).a))
    return finish("wraith", "Gravecloth wings", pairs, 120)


# ------------------------------------------------------------------------------------------ 4. Brasswork (clockwork) wings
BRASS = [(70, 44, 16), (128, 86, 28), (190, 142, 48), (238, 200, 96), (255, 244, 196)]
STEEL = [(52, 58, 70), (104, 114, 130), (176, 188, 204)]


def gear(lay, c, r, teeth, turn_deg, dim=1.0):
    """A cog seen flat: a brass disc with square teeth, a dark hub and spokes, turned by turn_deg."""
    cx, cy = c
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            d = math.hypot(x - cx, y - cy)
            a_ = (math.degrees(math.atan2(y - cy, x - cx)) - turn_deg) % (360 / teeth)
            tooth = a_ < (360 / teeth) * 0.5
            if d <= r - 0.3 or (d <= r + 1.2 and tooth):
                if d < 1.3:
                    col = BRASS[4]                                                      # the axle's bright cap
                elif d <= r - 1.9:
                    sp = (math.degrees(math.atan2(y - cy, x - cx)) - turn_deg) % 90     # four spokes, dark between them
                    col = BRASS[3] if (sp < 20 or sp > 70) else BRASS[0]
                elif d <= r - 0.3:
                    col = BRASS[3] if (x - cx) + (y - cy) < 0 else BRASS[2]            # the rim, lit from the upper left
                else:
                    col = BRASS[4] if (x - cx) + (y - cy) < 0 else BRASS[1]            # the teeth
                lay.px(x, y, rgba(col, dim))


def clock_wing(lay, root, f, n, far=False):
    """A wing a clockmaker built (second drawing; the lead, 2026-12-27: "never shut it below half open, and spread it
    up and back as a wing. Smaller cog at the root, one or two only. The blades ripple open one after another"):
    seven riveted blades, brass and steel by turns, fan from one small turning cog behind his shoulder, the lowest
    hanging back and down, the highest standing up and back. Each blade opens and half closes in its turn, a beat
    after the one below it, so a ripple climbs the wing; none is ever less than half open."""
    k = 0.84 if far else 0.94
    dim = 0.62 if far else 1.0
    turn = (10 if far else 0)
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    hub = P(-11, -7)                                                 # clear of his head, so the cog is seen turning
    blades = 7
    for i in range(blades):                                          # the lowest first, so each higher blade laps the one below it
        t = i / (blades - 1)
        o = 0.75 + 0.25 * math.sin(2 * math.pi * f / n - i * 0.75)   # how far open this blade is: 0.5 to 1, each a beat behind the last
        ang = math.radians(turn + 8 + (0.5 - t) * 118 * o)            # degrees below "straight back": fully open, 67 down to 51 up
        dx, dy = -math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        L = (21 + 9 * t) * k
        w = 3.0 * k
        q = lambda u, v: (hub[0] + dx * L * u + px * w * v, hub[1] + dy * L * u + py * w * v)   # noqa: E731
        steel = i % 2 == 1
        lo, hi, edge = (STEEL[0], STEEL[1], STEEL[2]) if steel else (BRASS[1], BRASS[2], BRASS[3])
        lay.poly([q(0, 0), q(0.3, 1), q(0.84, 1), q(1, 0.1), q(0.9, -1), q(0.3, -1)], rgba(BRASS[0], dim))          # its dark edge
        lay.poly([q(0.04, 0), q(0.32, 0.7), q(0.82, 0.7), q(0.95, 0.05), q(0.86, -0.7), q(0.32, -0.7)], rgba(lo, dim))
        lay.poly([q(0.04, 0), q(0.32, -0.7), q(0.86, -0.7), q(0.95, 0.05)], rgba(hi, dim))                           # the lit upper half
        lay.line([q(0.34, 0.0), q(0.8, 0.0)], rgba(edge, dim), 1)                                                     # the ridge down it
        r_ = q(0.2, 0)
        lay.px(int(round(r_[0])), int(round(r_[1])), rgba(BRASS[4], dim))                                             # a rivet
        if o > 0.97 and not far:
            g_ = q(0.9, -0.2)
            lay.px(int(round(g_[0])), int(round(g_[1])), (255, 255, 255, 255))                                       # a glint as it locks open
    lay.line([P(1, 0), hub], rgba(BRASS[0], dim), 3)                 # the bracket that carries it on his back
    if far:                                                          # the far wing shows its blades only
        return
    gear(lay, hub, 4.2 * k, 8, 90.0 * f / n, dim)                    # an eighth of a turn every three frames: the loop closes on a tooth


def clock():
    n, pairs = 12, []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        clock_wing(a, FAR, f, n, far=True)
        clock_wing(b, NEAR, f, n)
        pairs.append((a.rim(rgba(BRASS[0], 0.7)).a, b.rim(rgba(BRASS[0], 0.7)).a))
    return finish("clock", "Brasswork wings", pairs, 130)


# ------------------------------------------------------------------------------------------ 5. Hen's wings (the joke)
HEN = [(88, 58, 30), (214, 190, 150), (250, 240, 214), (255, 255, 250)]
FLAP = [60, 48, 24, 10, 26, 50]                                              # degrees above "straight back", frame by frame: six frames a flap


def hen_wing(lay, root, f, far=False):
    """A hen's wing, far too small for a man, beating as hard as it can (second drawing; the lead, 2026-12-27: the
    first "read as a drumstick ... both little wings stick up clear of the shoulder blades, each with three plain
    feather tips, flapping out of step"): a short plump arm standing up and back from his shoulder blade with three
    separate feathers at its end, thrown up and down about its root, and a streak where the tip has just been."""
    turn = FLAP[f % 6]
    dim = 0.74 if far else 1.0
    Q = lambda x, y: at(root, x, y, turn)                            # noqa: E731
    top = [(1, -2.4), (-4, -4.6), (-9, -4.6), (-13.5, -2.6)]          # a round upper edge out to the first feather's tip
    low = [(-10.6, -0.4), (-12, 2.2), (-8.2, 1.6), (-8.4, 4.8), (-4.2, 2.8), (1, 2.6)]   # then three feather tips down the trailing edge
    lay.poly([Q(x, y) for x, y in top + low], rgba(HEN[2], dim))
    lay.poly([Q(x, y) for x, y in [(1, 0.6), (-7.6, 0.2), (-8.2, 1.6), (-8.4, 4.8), (-4.2, 2.8), (1, 2.6)]], rgba(HEN[1], dim))   # the shaded under half
    lay.line([Q(-2, -2.6), Q(-9, -3.0)], rgba(HEN[3], dim), 1)
    for (x0, y0, x1, y1) in ((-10.6, -0.4, -7.4, -1.2), (-8.2, 1.6, -5.4, 0.6)):                       # the line that parts each feather from the next
        lay.line([Q(x0, y0), Q(x1, y1)], rgba(HEN[0], dim), 1)
    if not far:
        was = FLAP[(f - 1) % 6]
        if abs(turn - was) > 30:                                      # the streak: an arc where the tips were a frame ago
            a0, a1 = sorted((was, turn))
            lay.line([at(root, -16, 0, a0 + (a1 - a0) * j / 4) for j in range(1, 4)], (255, 255, 255, 255), 1)


def chicken():
    n, pairs, extra = 12, [], []
    near_root, far_root = (A.OX + 30, A.OY + 46), (A.OX + 29, A.OY + 42)   # on the edge of his back, one a little above the other
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        hen_wing(a, far_root, f + 3, far=True)                        # the far wing is half a flap out of step
        hen_wing(b, near_root, f)
        streak = (b.a[..., :3] == 255).all(-1) & (b.a[..., 3] > 0)
        near = b.rim(rgba(HEN[0])).a
        for y, x in zip(*np.nonzero(near[..., 3] > 0)):               # the streak is bare light: no outline round it
            box = (slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2))
            if (near[y, x, :3] == HEN[0]).all() and streak[box].any() and not ((b.a[box][..., 3] > 0) & ~streak[box]).any():
                near[y, x] = 0
        e = F.Layer(A.W_, A.H_)
        age = f - 2                                                   # once a loop a feather pops off the near wing and tumbles away
        if 0 <= age <= 5:
            fx_, fy_ = near_root[0] - 12 - 2.2 * age, near_root[1] - 12 - 1.6 * age + 0.35 * age * age
            d = 1 if age % 2 else -1                                  # it turns over as it goes
            for j in (-1, 0, 1):
                e.px(int(round(fx_ + j)), int(round(fy_ + j * d)), rgba(HEN[2] if j else HEN[3]))
            e.rim(rgba(HEN[0]))
        extra.append(e.a)
        pairs.append((a.rim(rgba(HEN[0])).a, near))
    return finish("chicken", "Hen's wings", pairs, 60, extra=extra)


# ------------------------------------------------------------------------------------------ 6. Leaf-fall wings
LEAF = [(64, 142, 50), (150, 178, 48), (234, 196, 48), (238, 134, 40), (204, 54, 40)]             # green at the shoulder to red at the tip
BARK = (74, 44, 22)


def leaf_col(u):
    u = max(0.0, min(0.999, u)) * (len(LEAF) - 1)
    i = int(u)
    return mix(LEAF[i], LEAF[i + 1], u - i)


def one_leaf(lay, cx, cy, ang, col, dim=1.0, size=1.0):
    """A leaf: a pointed oval five pixels long lying along ang (radians), lit on its upper half, a dark vein."""
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    L_, W_ = 3.0 * size, 1.5 * size
    tip, base = (cx + dx * L_, cy + dy * L_), (cx - dx * L_ * 0.8, cy - dy * L_ * 0.8)
    lay.poly([base, (cx + px * W_, cy + py * W_), tip, (cx - px * W_, cy - py * W_)], rgba(col, dim))
    lay.poly([base, (cx + px * W_, cy + py * W_), tip] if py > 0 else [base, (cx - px * W_, cy - py * W_), tip], rgba(col, dim * 0.72))
    lay.line([base, (cx + dx * L_ * 0.5, cy + dy * L_ * 0.5)], rgba(col, dim * 0.5), 1)


def leaf_wing(lay, root, f, n, far=False):
    """A wing of autumn leaves in the Gravecloth's gesture: a bough arches from the shoulder, and from it hang four
    layers of leaves, lapping like shingles, green by his back and turning through yellow and orange to red at the
    tip. A gust runs through them from the shoulder outward once a loop, lifting each leaf as it passes."""
    beat = math.sin(2 * math.pi * f / n)
    k = 0.8 if far else 0.9
    turn = (10 if far else 0) + 2.0 * beat
    dim = 0.66 if far else 1.0
    P = lambda dx, dy: at(root, dx, dy, turn, k)                     # noqa: E731
    arm = [P(1, 0), P(-7, -13), P(-17, -20), P(-28, -21), P(-35, -16)]

    def on_arm(u):
        seg = u * (len(arm) - 1.001)
        j = int(seg)
        return (arm[j][0] + (arm[j + 1][0] - arm[j][0]) * (seg - j), arm[j][1] + (arm[j + 1][1] - arm[j][1]) * (seg - j))

    cols = 11
    for depth in (1.0, 0.76, 0.52, 0.28):                             # the lowest layer first, so each layer above laps it
        for i in range(cols):
            u = (i + (0.5 if int(depth * 100) % 2 else 0.0)) / (cols - 1)
            if u > 1:
                continue
            a_ = math.radians(turn + 100 - 64 * u)                    # by his back the leaves hang down, at the tip they trail back
            dx, dy = -math.cos(a_), math.sin(a_)
            gust = max(0.0, math.sin(2 * math.pi * (u * 0.9 - f / n)))   # the gust: a wave from the shoulder to the tip
            length = (13 + 11 * math.sin(math.pi * (0.2 + 0.62 * u))) * (1 - 0.42 * u) * k * depth
            lift = 2.4 * gust * depth
            b0 = on_arm(u)
            cx, cy = b0[0] + dx * length + dy * lift, b0[1] + dy * length - dx * lift
            cx = max(EDGE + 4.0, min(INNER - 2.5, cx))                # inside the one size
            one_leaf(lay, cx, cy, a_ - math.pi + 0.5 * gust + math.pi, leaf_col(u + 0.06 * depth), dim, 1.0 + 0.25 * depth) if False else \
                one_leaf(lay, cx, cy, math.atan2(dy, dx) - 0.45 * gust, leaf_col(u + 0.08 * (depth - 0.5)), dim, 0.95 + 0.3 * depth)
    lay.line(arm, rgba(BARK, 1.0), 2)                                 # the bough
    lay.line(arm, rgba((126, 84, 46), dim), 1)


def leaves():
    n, pairs, extra = 12, [], []
    for f in range(n):
        a, b = F.Layer(A.W_, A.H_), F.Layer(A.W_, A.H_)
        leaf_wing(a, FAR, f, n, far=True)
        leaf_wing(b, NEAR, f, n)
        e = F.Layer(A.W_, A.H_)
        for j, (born, sx, sy, colu) in enumerate(((1, NEAR[0] - 31, NEAR[1] - 9, 0.95), (5, NEAR[0] - 27, NEAR[1] + 4, 0.7), (9, NEAR[0] - 17, NEAR[1] + 12, 0.45))):   # three leaves let go in the gust and are gone in the air
            age = (f - born) % n
            if age <= 5:
                x = sx - 1.6 * age
                y = sy + 0.5 * age + 0.45 * age * age * 0.5 + 1.5 * math.sin(age * 1.3 + j)
                if x > EDGE + 1:
                    one_leaf(e, x, y, age * 1.1 + j, leaf_col(colu), 1.0, 0.9)
        e.rim(rgba(BARK))
        extra.append(e.a)
        pairs.append((a.rim(rgba(BARK)).a, b.rim(rgba(BARK)).a))
    return finish("leaves", "Leaf-fall wings", pairs, 120, extra=extra)


ALL = {"magma": magma, "moth": moth, "wraith": wraith, "clock": clock, "chicken": chicken, "leaves": leaves}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(ALL[k]())
