"""Jay's answers of 2026-12-27, drawn (Fable):
The Ranger's arrows ("the rangers spells should be either a full arrow set or full bolt set"; Rapid Volley: "arrow is
to basic, there are no tail feathers on it either"): one family of our own arrows, each with a head, a shaft and tail
feathers that read at game size, and its own accent. Hawk's Retreat ("use a similar animation as hawks path, just have
the feathers pushing the character backwards instead"): a wing-beat of barred feathers that shoves the way the Ranger
goes, one drawing per direction. Rally Cry ("make the flag a little bigger, not a lot. and there are two rectangles
flashing under the vanguards left foot"): the pennant a fifth larger, the two gold strokes at the heels gone.
Forked Arc ("strike an area around the dart"): one strike on the target, a short fork thrown outward on each tile
round it, one drawing per direction.

  python art/effects/hand/layin/fable_n9.py [name ...]
"""
import math
import random
import sys

from kit import C, save

TAU = math.tau
DIRS = {"e": 0, "ne": 45, "n": 90, "nw": 135, "w": 180, "sw": 225, "s": 270, "se": 315, "c": None}
EIGHT = [k for k in DIRS if k != "c"]

# ---------------------------------------------------------------------------------------------------- the arrows
# letters every arrow shares: o line, t/d shaft (light, dark), w/s head (light, dark), e/n feathers (light, dark);
# a/b are the arrow's own accent
FAMILY = {
    "recoil_arrow": dict(
        about="what Recoil Shot fires: a heavy arrow: a dark shaft of the family's width, a long broad wedge of iron for a head, big rust-red feathers",
        pal={"o": "141008", "t": "a06a34", "d": "5e3a1c", "w": "e4e8ee", "s": "7c8692", "e": "e0603c", "n": "8e2a1c", "a": "3c424c"},
        shaft=1.5, head="wedge", fl=8.5, fw=4.2, band="a"),
    "volley_arrow": dict(
        about="what Rapid Volley fires, five in a row: a light quick arrow, thin pale shaft, a needle head, short grey-blue feathers tipped white",
        pal={"o": "141008", "t": "ecd8a4", "d": "a8884c", "w": "ffffff", "s": "a8b4c4", "e": "e8f0fa", "n": "6c8cb8"},
        shaft=1.2, head="needle", fl=6.5, fw=3.2, tips=True),
    "mercy_arrow": dict(
        about="what Mercy Shot fires: a pale arrow, bone-white shaft, a pale gold leaf head, white feathers edged gold",
        pal={"o": "2a2418", "t": "fbf6e6", "d": "c8bc9c", "w": "fff4c0", "s": "e0b040", "e": "ffffff", "n": "d0d4dc", "a": "ffd84a"},
        shaft=1.4, head="leaf", fl=8.0, fw=3.6, edge="a"),
    "pin_arrow": dict(
        about="what Pinning Shot fires: a stake of an arrow: a long black-iron spike for a head with a stop bar behind it, ochre feathers tipped black",
        pal={"o": "100c08", "t": "c89858", "d": "7a5428", "w": "c8ced8", "s": "4a505c", "e": "f2c444", "n": "a8741a", "a": "23252c"},
        shaft=1.5, head="spike", fl=8.0, fw=3.8, bar="a", dark_tips="a"),
    "mark_arrow": dict(
        about="what Tracker's Mark fires: a plain arrow with red feathers and a red ribbon tied behind the head",
        pal={"o": "141008", "t": "d8b070", "d": "a87a40", "w": "f4f6fa", "s": "aab0bc", "e": "f0584a", "n": "a81c20", "a": "e02c30"},
        shaft=1.4, head="point", fl=8.0, fw=3.8, ribbon="a"),
    "ricochet_arrow": dict(
        about="what Ricochet fires: a steel-shafted arrow, a long bright faceted head, sky-blue feathers",
        pal={"o": "0c1018", "t": "c4ccd8", "d": "70798a", "w": "ffffff", "s": "9cc0e8", "e": "8cd0ff", "n": "2c6cc0"},
        shaft=1.4, head="long", fl=8.0, fw=3.6),
    "ricochet_arrow3": dict(
        about="Ricochet's third rank: the steel arrow with a gold-banded shaft and white feathers edged gold",
        pal={"o": "0c1018", "t": "c4ccd8", "d": "70798a", "w": "ffffff", "s": "9cc0e8", "e": "ffffff", "n": "b8c8e0", "a": "ffd040"},
        shaft=1.4, head="long", fl=8.5, fw=4.0, band="a", edge="a"),
    "pierce_arrow2": dict(
        about="Piercing Shot's second rank: the plain green-feathered arrow grown a long steel bodkin head and an iron band",
        pal={"o": "141008", "t": "d8b070", "d": "a87a40", "w": "f4f6fa", "s": "aab0bc", "e": "9ee058", "n": "46a830", "a": "5a626e"},
        shaft=1.5, head="long", fl=8.0, fw=3.6, band="a"),
    "pierce_arrow3": dict(
        about="Piercing Shot's third rank: the green-feathered arrow with a gold bodkin head and two gold bands",
        pal={"o": "141008", "t": "d8b070", "d": "a87a40", "w": "fff0a8", "s": "e0a020", "e": "b8f070", "n": "46a830", "a": "ffd040"},
        shaft=1.5, head="long", fl=8.5, fw=4.0, band="a", band2=True),
}


def arrow(name):
    """One arrow of the family in nine directions: tail feathers swept back from a nock, a shaft, a head."""
    A = FAMILY[name]
    frames = []
    for d, deg in DIRS.items():
        c = C()
        cx, cy = 47.5, 47.5
        if deg is None:                                       # seen end on: the point with the feathers round it
            for a in (30, 150, 270):
                r = math.radians(a)
                c.lit(c.stroke([(cx, cy), (cx + 4.4 * math.cos(r), cy + 4.4 * math.sin(r))], 1.6, 1.0), ["e", "n"], "o")
            c.lit(c.oval(cx, cy, 2.0, 2.0), ["w", "s"], "o")
            frames.append(c); continue
        t = math.radians(deg)
        ux, uy = math.cos(t), -math.sin(t)
        nx, ny = -uy, ux
        P = lambda along, side=0: (cx + ux * along + nx * side, cy + uy * along + ny * side)
        fl, fw, sw = A["fl"], A["fw"], A["shaft"]
        back = -13.0
        # the tail feathers: two vanes swept back, a notch between them at the nock
        for side in (1, -1):
            v = c.poly([P(back + 1.6, .5 * side), P(back - 1.4, fw * side), P(back + fl * .45, fw * .9 * side), P(back + fl, .5 * side)])
            c.lit(v, ["e", "n"], "o", light=(-.5, -1))
            if A.get("edge"):                                 # the outer edge of each vane in the accent
                c.flat(c.stroke([P(back - 1.4, fw * side), P(back + fl * .45, fw * .9 * side)], 1.0, 1.0) & v, A["edge"])
            if A.get("dark_tips"):                            # black tips at the back
                c.flat(c.oval(*P(back - .4, fw * .8 * side), 1.5, 1.5) & v, A["dark_tips"])
            if A.get("tips"):                                 # white tips at the back
                c.flat(c.oval(*P(back, fw * .8 * side), 1.3, 1.3) & v, "w")
        hb = {"wedge": 3.5, "blunt": 4.5, "needle": 5.0, "leaf": 4.0, "barbed": 4.5, "broad": 4.0, "point": 5.5, "long": 2.5, "spike": 3.0}[A["head"]]
        shaft = c.stroke([P(back + 1), P(hb + 1)], sw, sw)
        c.lit(shaft, ["t", "d"], "o", light=(-.5, -1))
        if A.get("wound"):                                    # a vine wound round the shaft
            for k in range(4):
                u = back + fl + 1.5 + k * 3.0
                c.flat(c.stroke([P(u, -sw), P(u + 1.6, sw)], 1.1, 1.1) & c.grow(shaft), A["wound"])
        if A.get("band"):
            for u in ([hb - 1.2, hb - 4.2] if A.get("band2") else [hb - 1.0]):
                c.flat(c.stroke([P(u, -sw), P(u, sw)], 1.4, 1.4) & c.grow(shaft), A["band"])
        h = A["head"]
        if h == "wedge":                                      # heavy but pointed: a long broad wedge, an arrow at first glance
            head = c.poly([P(hb, 3.9), P(14, 0), P(hb, -3.9), P(hb + 1.5, 0)])
        elif h == "blunt":                                      # broad and short, its point cut off square
            head = c.poly([P(hb, 4.4), P(11, 2.0), P(12.5, 0), P(11, -2.0), P(hb, -4.4), P(hb + 1.2, 0)])
        elif h == "spike":                                    # a long square nail, widest just ahead of its stop bar
            head = c.poly([P(hb, 1.3), P(hb + 2, 2.1), P(15.5, 0), P(hb + 2, -2.1), P(hb, -1.3)])
        elif h == "needle":
            head = c.poly([P(hb, 2.0), P(13.5, 0), P(hb, -2.0)])
        elif h == "leaf":
            head = c.poly([P(hb, 0), P(hb + 3, 3.2), P(13.5, 0), P(hb + 3, -3.2)])
        elif h == "barbed":                                   # two hooks swept back
            head = c.poly([P(hb + 2, 1.0), P(hb - 1.5, 4.4), P(13, 0), P(hb - 1.5, -4.4), P(hb + 2, -1.0)])
        elif h == "broad":
            head = c.poly([P(hb, 4.2), P(13, 0), P(hb, -4.2), P(hb + 2, 0)])
        elif h == "long":                                     # a long faceted bodkin
            head = c.poly([P(hb, 1.0), P(hb + 2.5, 2.3), P(15, 0), P(hb + 2.5, -2.3), P(hb, -1.0)])
        else:
            head = c.poly([P(hb, 3.2), P(13, 0), P(hb, -3.2)])
        c.lit(head, ["w", "s", "s"] if h != "broad" else ["w", "s", "s", "s", "s"], "o", light=(-.5, -1))
        if A.get("bar"):                                      # the stop bar across the shaft behind the head
            c.lit(c.stroke([P(hb - .6, -2.9), P(hb - .6, 2.9)], 1.6, 1.6), [A["bar"]], "o")
            c.flat(c.stroke([P(hb - .9, -2.4), P(hb - .9, -.8)], .9, .9), "s")
        if A.get("glint"):
            gx, gy = P(hb + 4, 0)
            c.flat(c.oval(gx - .8, gy - .8, 1.2, 1.2) & head, "w")
        if A.get("ribbon"):                                   # a ribbon tied behind the head, streaming back
            r1 = c.stroke([P(hb - 1, 1.2), P(hb - 3.5, 4.2), P(hb - 7, 3.4), P(hb - 10, 5.2)], 2.0, 1.2)
            c.lit(r1, [A["ribbon"], "n"], "o", light=(-.5, -1))
            c.flat(c.stroke([P(hb - .8, -1.6), P(hb - .8, 1.6)], 1.6, 1.6), A["ribbon"])   # the knot
        frames.append(c)
    save(name, A["about"] + " (Fable)", A["pal"], frames, mark="missile " + " ".join(DIRS))


# ---------------------------------------------------------------------------------------------------- Hawk's Retreat
HAWK = {"o": "20140c", "D": "5a3a1e", "t": "9a6a38", "p": "d8b88a", "w": "fff8ea", "k": "3a2a1c"}


def feather(c, x, y, a, L, wide, bars=True, edge="o"):
    """One hawk feather, as Hawk's Path draws it: a pointed leaf of pale brown round a white quill, two dark bars."""
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    P = lambda along, side=0: (x + ux * along + nx * side, y + uy * along + ny * side)
    m = c.poly([P(-L), P(-L * .3, wide), P(L * .5, wide * .8), P(L), P(L * .5, -wide * .8), P(-L * .3, -wide)])
    c.lit(m, ["p", "t", "D"], edge, light=(-.4, -1))
    if bars:
        for k in (-.1, .45):
            c.flat(c.stroke([P(L * k, wide), P(L * k, -wide)], .9, .9) & m, "k")
    c.flat(c.stroke([P(-L - 1.5), P(L * .8)], .7, .7), "w")


def hawk_shove(d):
    """Hawk's Retreat, where the Ranger stood (a move, small): a wing-beat. Five barred hawk feathers open as a wing on
    the side he is leaving and sweep across the tile the way he goes, shoving him; then they break apart, turn and
    thin out. One drawing for each of the eight ways he can go; `d` is the way he goes."""
    deg = DIRS[d]
    t = math.radians(deg)
    ux, uy = math.cos(t), -math.sin(t)
    nx, ny = -uy, ux
    x, y = 42, 42
    F = []
    spread = [-56, -28, 0, 28, 56]
    for i in range(8):
        c = C()
        along = [-11, -6, 0, 5, 8, 10, 11, 12][i]            # the wing's root travels across the tile
        opened = [.6, .85, 1, 1, 1, 1, 1, 1][i]
        L = [5, 6, 6.5, 6.5, 6, 5, 4, 2.6][i]
        loose = max(0, i - 3)                                 # from here the feathers are their own
        rx, ry = x + ux * along, y + uy * along
        for q, s in enumerate(spread):
            if i == 7 and q % 2 == 0:
                continue
            a = math.atan2(uy, ux) + math.radians(s * opened) + math.radians(loose * (17 if q % 2 else -14))
            reach = 7 + loose * (1.2 + .5 * (q % 3))
            fx_ = rx + math.cos(a) * reach + nx * loose * (q - 2) * .6
            fy = ry + math.sin(a) * reach + ny * loose * (q - 2) * .6 + loose * 1.2
            feather(c, fx_, fy, a, L, 2.4 if i < 6 else 1.5, bars=i < 6, edge="o" if i < 6 else None)
        F.append(c)
    save(f"hawk_shove_{d}", f"Hawk's Retreat going {d}: a wing-beat of five barred hawk feathers sweeps across the tile the way the Ranger goes, breaks apart and thins out (Fable)", HAWK, F)


# ---------------------------------------------------------------------------------------------------- Rally Cry
FLAG = {"o": "1c0c0c", "D": "7a1418", "r": "c8282c", "p": "f06a5a", "y": "ffd84a", "a": "c88a1c", "t": "8a6a44"}


def rally_pennant():
    """Rally Cry (a help, small), third drawing (Jay, 2026-12-27: "make the flag a little bigger, not a lot. and there
    are two rectangles flashing under the vanguards left foot"): the same red pennant with a gold edge beside the hip,
    its cloth a fifth longer and deeper and its pole two pixels taller. The two gold strokes at the heels were the
    rectangles: they are gone, nothing is drawn but the pennant."""
    F, px, py = [], 55, 56
    for i in range(8):
        c = C()
        up = [.4, .8, 1, 1, 1, 1, .8, .4][i]
        top = py - 24 * up
        if i == 7:
            for q in range(5):
                c.bit(px - 4 + q * 3, py - 20 + (q % 2) * 5, "y" if q % 2 else "r", "a" if q % 2 else "D", 1 + q % 2)
            F.append(c)
            continue
        pole = c.stroke([(px, py), (px, top)], 1.4, 1.4)
        c.lit(pole, ["t"], "o")
        if 1 <= i <= 6:
            wave = [0, 2.5, -2, 2.5, -2, 1.5, 0][i]
            L = [0, 7.5, 10, 10.5, 10.5, 10, 7.5][i]
            H = 10
            pts = [(px, top + 1), (px + L * .5, top + 2 + wave), (px + L, top + H * .5 - wave), (px + L * .5, top + H - 1 + wave * .5), (px, top + H)]
            m = c.poly(pts)
            c.lit(m, ["p", "r", "r", "D"], "o", light=(-.3, -1))
            c.flat(c.stroke([(px, top + H), (px + L * .5, top + H - 1 + wave * .5), (px + L, top + H * .5 - wave)], 1.2, 1.2) & m, "y")
        c.flat(c.oval(px, top - 1, 1.6, 1.6), "y")
        F.append(c)
    F = F[:6] + F[2:6] * 3 + F[6:]                            # it flies about two seconds, as Jay asked on 2026-12-26
    save("rally_pennant", "Rally Cry: a small red pennant with a gold edge snaps out beside the hip and flies for about two seconds (Fable)", FLAG, F)


# ---------------------------------------------------------------------------------------------------- Forked Arc
ARC = {"o": "1a0c3a", "V": "5a34c0", "v": "9a78f4", "l": "d4c4ff", "w": "ffffff"}


def bolt(c, pts, w, rng, jag=3.0):
    out = [pts[0]]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(2, int(math.dist((ax, ay), (bx, by)) / 5))
        for k in range(1, n + 1):
            t = k / n
            j = 0 if k == n else jag
            out.append((ax + (bx - ax) * t + rng.uniform(-j, j), ay + (by - ay) * t + rng.uniform(-j, j)))
    return c.stroke(out, w, w * .6)


def paint_bolt(c, m, core=True):
    c.lit(m, ["l", "v", "V"], "o", light=(0, -1))
    if core:
        c.flat(m & ~c.grow(~m), "w")


FORK_X, FORK_Y = 42, 43                                       # the strike's middle on the target's own picture
FORK_AIM = (46, 46)                                           # where a fork splits on its own tile
DXY = {"e": (1, 0), "ne": (1, -1), "n": (0, -1), "nw": (-1, -1), "w": (-1, 0), "sw": (-1, 1), "s": (0, 1), "se": (1, 1)}


def fork_ray(d):
    """A fork's line on its own tile's picture: where the strike's middle lies from there (often off the picture),
    the way the fork runs, and how far along that line the picture begins."""
    dx, dy = DXY[d]
    ox, oy = FORK_X - 32 * dx, FORK_Y - 32 * dy
    vx, vy = FORK_AIM[0] - ox, FORK_AIM[1] - oy
    L = math.hypot(vx, vy)
    ux, uy = vx / L, vy / L
    t = 9.0                                                   # clear of the strike's white knot
    while not (1 <= ox + ux * t <= 62 and 1 <= oy + uy * t <= 62):
        t += .5
    return ox, oy, ux, uy, t, L


def tip(c, x, y, ux, uy, rng):
    """A tine's end: it thins to a thread and breaks into two specks of light (no star)."""
    c.flat(c.stroke([(x, y), (x + ux * 3.5, y + uy * 3.5)], 1.0, .5), "l")
    for k in (5.5, 8):
        c.bit(x + ux * k + rng.uniform(-1, 1), y + uy * k + rng.uniform(-1, 1), "l" if k < 7 else "v", None, 1)


def fork_strike():
    """Forked Arc where the dart lands: the dart bursts into one hard strike, a white knot of lightning on the target
    with eight arms, each running out to where the fork of the tile beside it begins, so all eight forks grow out of
    this one strike. It holds for three frames, thins and goes, and leaves sparks: one timeline with the forks, no second flicker. Nothing comes down from the sky."""
    F, x, y = [], FORK_X, FORK_Y
    for i in range(8):
        c, rng = C(), random.Random(40 + i // 2)
        on = [1, 1, 1, 1, 0, 0, 0, 0][i]
        big = [.6, 1, 1, .8, 0, 0, 0, 0][i]
        if on:
            m = c.star(x, y, 6.5 * big, 2.6 * big, 8, 22 + i * 9, wob=(1, .8, 1.1, .85))
            for d in DXY:                                     # each arm reaches the edge its fork starts from
                ox, oy, ux, uy, t, L = fork_ray(d)
                reach = min(t + 2, 24) * big
                m = m | bolt(c, [(x + ux * 3, y + uy * 3), (x + ux * reach, y + uy * reach)], 2.2 if i < 3 else 1.6, rng, 1.4)
            paint_bolt(c, m)
            c.flat(c.oval(x, y, 3.0 * big, 3.0 * big), "w")
        else:
            c.flat(c.star(x, y, [0, 0, 0, 0, 4.5, 3.6, 2.6, 1.6][i], 1, 4, i * 30), "l")
        if i >= 3:
            for q in range([0, 0, 0, 6, 6, 7, 5, 3][i]):
                a = rng.uniform(0, TAU)
                dd = 5 + (i - 3) * 2.4 + rng.uniform(0, 4)
                c.bit(x + dd * math.cos(a), y + dd * math.sin(a), "l" if q % 2 else "v", "V", 2 if q % 3 else 1)
        F.append(c)
    save("fork_strike", "Forked Arc on the target: a white knot of lightning with eight arms running out to the forks round it, one steady strike that thins and goes, sparks after (Fable)", ARC, F)


def fork_tine(d):
    """Forked Arc on a tile beside the target: a fork of lightning that grows out of the strike. It enters the picture
    on the line from the strike's middle (at the edge or corner nearest the target), runs outward, splits in two and
    each tine thins to a thread of light and breaks. It holds as long as the strike does, then leaves a few sparks (no second flicker, so all eight show and go together).
    `d` is where the tile lies from the target."""
    ox, oy, ux, uy, t0, L = fork_ray(d)
    nx, ny = -uy, ux
    P = lambda along, side=0: (ox + ux * along + nx * side, oy + uy * along + ny * side)
    F = []
    for i in range(7):
        c = C()
        rng = random.Random(sum(map(ord, d)) * 7 + ((i + 1) // 2) * 13)
        if i == 0:                                            # the leader: a thin thread from the strike's side
            c.lit(bolt(c, [P(t0), P((t0 + L) / 2, 2), P(L - 2, -1)], 1.3, rng, 1.4), ["l", "v"], None)
            F.append(c); continue
        on = [0, 1, 1, 1, 0, 0, 0][i]
        flip = 1
        split = P(L - 3, 2 * flip)
        e1, e2 = P(L + 7, 7 * flip), P(L + 8, -5 * flip)
        if on:
            w = 2.6 if i < 3 else 1.9
            m = bolt(c, [P(t0), P((t0 + L) / 2, -3 * flip), split], w, rng, 2.0)
            for e in (e1, e2):
                m = m | c.stroke([split, ((split[0] + e[0]) / 2 + rng.uniform(-1.5, 1.5), (split[1] + e[1]) / 2 + rng.uniform(-1.5, 1.5)), e], w * .8, .8)
            paint_bolt(c, m)
            for (ex, ey) in (e1, e2):
                dx_, dy_ = ex - split[0], ey - split[1]
                n_ = math.hypot(dx_, dy_)
                tip(c, ex, ey, dx_ / n_, dy_ / n_, rng)
        else:
            for (ex, ey) in (e1, e2):
                c.bit(ex, ey, "l", None, 2 if i == 4 else 1)
        if i >= 3:
            for q in range([0, 0, 0, 4, 4, 4, 3][i]):
                a = rng.uniform(0, TAU)
                dd = 2 + (i - 3) * 2 + rng.uniform(0, 4)
                bx, by = P(L + 3)
                c.bit(bx + dd * math.cos(a), by + dd * math.sin(a), "l" if q % 2 else "v", "V", 2 if q % 3 == 0 else 1)
        F.append(c)
    save(f"fork_tine_{d}", f"Forked Arc on the tile to the {d} of the target: a fork of lightning growing out of the strike, splitting in two, each tine thinning to a broken thread (Fable)", ARC, F)


ALL = {n: (lambda n=n: arrow(n)) for n in FAMILY}
ALL.update({f"hawk_shove_{d}": (lambda d=d: hawk_shove(d)) for d in EIGHT})
ALL.update({f"fork_tine_{d}": (lambda d=d: fork_tine(d)) for d in EIGHT})
ALL.update(rally_pennant=rally_pennant, fork_strike=fork_strike)

if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL):
        ALL[n]()
        print("drawn", n)
