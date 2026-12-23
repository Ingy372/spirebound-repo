"""The Arcanist's addon 2 (Jay's pick from the sketches, 2026-12-22: "A for the arcanist."; approved the same day:
"gauntlets are good, install them"): the Ember Gauntlets, drawn by hand.

Plated gauntlets of blackened steel with a thin gilt cuff rim, from the elbow to the knuckles on both arms: a flared cuff at the elbow that stands a pixel
proud of the sleeve, two plates, and between the plates seams that glow (a red-orange seam with a hot core). The
casting hand's flame is the big change to the figure's shape (rule A15): it stands three times as tall as the base
flame, a red rim, orange and yellow inside and a white-hot core, rising from the palm. Nothing floats (A10, A19): the
flame sits in the hand. Nothing is worn on the head (A14).

The flame has no dark outline (the base flame has none); the gauntlets get one where they leave the figure.

In the walk (and standing north and west) the pieces follow the body: the casting arm's drawing and the flame move
with the base's own small flame, found by its colours in every frame; the swinging arm, which no single drawing can
follow, is plated by rule along the arm the render's id pass names (parts.py): fist, plate, glowing seam, plate, gilt
rim, counted from the fist, lit on the upper left. The flame flickers through the eight walk frames (FLICKER) and
stands straight up and down in every view (Jay, 2026-12-22: "it should be up and down in the hand").

  python art/addons/arcanist_gauntlets/draw.py      writes frames/<look>/<view>_<frame>.png (what the overlay
                                                    pipeline reads), S E N W.png (standing) and local previews
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import drawlib as D  # noqa: E402
import parts as P  # noqa: E402

T = {"Y": ("gilt", 7), "g": ("gilt", 5), "G": ("gilt", 3), "h": ("gilt", 1), "d": ("gilt", 0),
     # blackened steel: a cool lit edge, a mid plate, two shades (the lead, 2026-12-22: gold gauntlets were "gold lumps
     # that fight the mantle's gold"; the plates are steel, only the cuff rim is gilt, the seams ember red)
     "I": ("iron", 7), "i": ("iron", 5), "k": ("iron", 3), "K": ("iron", 1),
     "t": ("torso", 2), "u": ("torso", 1),            # robe, where the base's own small flame is painted out
     "e": ("blaze", 0), "E": ("blaze", 2), "X": ("blaze", 5),
     **{str(i): ("blaze", i) for i in range(8)}}


def rows(c, spec):
    """spec: (y, x0, letters) per row, absolute pixels."""
    for y, x0, s in spec:
        c.grid(x0, y, [s], T)


# The flame, upright: a red rim, orange, amber, pale yellow, and a small white-hot core low in its body. Each view
# leans it (the top rows moved sideways) so its edge is never a straight line and it clears the mantle.
FLAME = ["....0....",
         "....0....",
         "....20...",
         "...0420..",
         "..02442..",
         "..04640..",
         ".0246420.",
         ".02467420",
         "024677420",
         "024677640",
         "046776420",
         "024664420",
         ".0244420.",
         "..00200.."]

# The flicker: eight walk frames that loop (frame 8 leads back into frame 1). Per frame: how far the tip sways
# (added to the lean of the top rows, fading to nothing at the foot), how many rows the tip loses (the flame dips),
# and a spark (dx, dy from the tip, tone) that leaves the tip, rises and dies. Standing uses frame 0: no sway.
FLICKER = [dict(sway=0, dip=0, spark=None),                  # 0 standing
           dict(sway=0, dip=0, spark=None),                  # 1
           dict(sway=1, dip=0, spark=(1, -1, 4)),            # 2 the tip leans, a spark leaves it
           dict(sway=1, dip=1, spark=(2, -3, 2)),            # 3 the flame dips, the spark rises
           dict(sway=0, dip=2, spark=(2, -5, 0)),            # 4 lowest; the spark dies red
           dict(sway=-1, dip=1, spark=None),                 # 5 it climbs back, leaning the other way
           dict(sway=-1, dip=0, spark=(-1, -1, 4)),          # 6 full height, a second spark
           dict(sway=0, dip=0, spark=(-2, -3, 2)),           # 7
           dict(sway=0, dip=0, spark=(-2, -5, 0))]           # 8 back to the shape of frame 1


def flame(c, x0, y0, lean, mirror=False, frame=0):
    """lean: how far each row is moved sideways, top row first (the last value repeats). frame picks the flicker."""
    f = FLICKER[frame]
    rows_ = FLAME[f["dip"]:]
    top = y0 + f["dip"]
    n = len(rows_)
    tip = None
    for j, r in enumerate(rows_):
        if mirror:
            r = r[::-1]
        sway = round(f["sway"] * max(0.0, 1 - j / (n * 0.55)))
        x = x0 + lean[min(j + f["dip"], len(lean) - 1)] + sway
        c.grid(x, top + j, [r], T)
        if tip is None:
            tip = (x + r.index("0"), top)
    if f["spark"]:
        dx, dy, tone = f["spark"]
        c.put(tip[0] + dx, tip[1] + dy, c.col("blaze", tone))


# ---- south ----------------------------------------------------------------------------------------------------
CAST_S = [(44, 29, "YYgGho"),          # the flared elbow cuff's gilt rim, two pixels proud of the sleeve
          (45, 30, "IiikKo"),          # the cuff itself, steel
          (46, 31, "KKKKo"),           # its shadow on the plate below
          (47, 32, "IikKo"),           # upper plate
          (48, 32, "eXEeo"),           # the glowing seam, a hot core in it
          (49, 33, "IikKo"),           # lower plate
          (50, 30, "KkiIikK"),         # the open hand under the flame: the knuckle plate and the fingers cupping it
          (51, 29, "okkikKK"),
          (52, 30, "ooooo")]
OFF_S = [(44, 48, "oYYgGo"),
         (45, 48, "oIiikKo"),
         (46, 49, "oKKKKo"),
         (47, 49, "oIikKo"),
         (48, 50, "oeXEeo"),
         (49, 51, "oIikKo"),
         (50, 52, "oIkK"),
         (51, 53, "ooo")]
LEAN_S = [-6, -5, -4, -4, -3, -3, -2, -1, 0]

# ---- east -----------------------------------------------------------------------------------------------------
CAST_E = [(48, 38, "oYIo"),            # the flared cuff stands a pixel above the forearm: a gilt rim, then steel
          (49, 38, "oYiKIo"),
          (50, 38, "ogkKIieo"),
          (51, 38, "oGKKikXIiIo"),
          (52, 39, "oKKkKEikIikIio"),  # the fist is held three pixels forward of the base hand, so the upright
          (53, 40, "ooKKekKikKiko"),   # flame clears the chest (Jay: "it should be up and down in the hand")
          (54, 42, "oooKKKKKKoo")]
# Riding, the fist is held in at the chest (three pixels back), so the flame stands over the saddle's front and not in
# the mount's neck (checked on the mount stage with the Fell Pony and the three playtest mounts).
CAST_E_RIDE = [(48, 38, "oYIo"),
               (49, 38, "oYiKIo"),
               (50, 38, "ogkKIieo"),
               (51, 38, "oGKKikXIio"),
               (52, 39, "oKKkKEikIio"),
               (53, 40, "ooKKekKiko"),
               (54, 42, "oooKKKo")]
RIDE_FLAME_X = {"E": 44, "W": 20}
COVER_E = [(47, 44, "utu"), (48, 44, "tut"), (49, 44, "utu"), (50, 46, "uu")]     # the base flame, painted out
OFF_E = [(36, 45, "Yg"),
         (37, 44, "IikK"),
         (38, 45, "eEe"),
         (39, 45, "ikK"),
         (40, 46, "KK")]
LEAN_E = [0]                           # straight up and down (Jay, 2026-12-22)


# ---- north and west --------------------------------------------------------------------------------------------
# North: the casting arm is raised past the shoulder and is plated by rule; the flame stands from its fist.
# West: the casting hand is on the far side, held forward at the height of the brow: only its fist and the flame show.
FIST_W = [(30, 24, "oooo"),
          (31, 23, "oIiko"),
          (32, 23, "oikKo"),
          (33, 24, "oKo")]

# Where the flame stands in the standing frame (x0, y0 of its 9 x 14 box), its lean, and whether it is mirrored.
FLAME_AT = {"S": (21, 38, LEAN_S, True), "E": (47, 38, LEAN_E, False),
            "N": (44, 21, [0], False), "W": (20, 17, [0], True)}
COVER = {"S": ("torso", 1), "E": ("torso", 1), "N": ("torso", 1), "W": None}      # W: the outline colour (the hood's edge)


def centroid(m):
    ys, xs = np.nonzero(m)
    return (xs.mean(), ys.mean()) if len(xs) else None


def near(m, target, r):
    """The pixels of m within r of any pixel of target."""
    out = np.zeros_like(m)
    ty, tx = np.nonzero(target)
    if not len(tx):
        return out
    for y, x in zip(*np.nonzero(m)):
        if ((tx - x) ** 2 + (ty - y) ** 2).min() <= r * r:
            out[y, x] = True
    return out


def plate_arm(c, pm, arm, length=7.5):
    """Plate one arm by rule: the pixels the id pass names as this arm, its sleeve trim and its hand, counted from the
    fist: fist, plate, glowing seam (a hot core at its middle), plate, gilt rim. Lit on the upper left."""
    A = pm == arm
    if A.sum() < 3:
        return
    C = near(pm == "cuff", A, 2.0) | near(pm == "rune", A, 1.5)      # the sleeve's trim and its rune mark
    H = near(pm == "hand", A | C, 2.5)
    F = centroid(H) or centroid(C)
    if F is None:                                   # no hand or trim in sight: count from the end away from the head
        hc = centroid(np.isin(pm, ["skin", "hair"]))
        ys, xs = np.nonzero(A)
        k = ((xs - hc[0]) ** 2 + (ys - hc[1]) ** 2).argmax()
        F = (xs[k], ys[k])
    G = np.zeros_like(A)
    r = np.full(A.shape, 99.0)
    for y, x in zip(*np.nonzero(A | C | H)):
        r[y, x] = float(np.hypot(x - F[0], y - F[1]))
        G[y, x] = H[y, x] or r[y, x] <= length
    if G.sum() < 4:                                 # a sliver of arm behind the body: nothing to plate
        return
    inside = lambda x, y: 0 <= x < 64 and 0 <= y < 64 and G[y, x]  # noqa: E731

    def run(x, y, dx, dy):                          # how many of the gauntlet's pixels lie that way, this one included
        n = 0
        while inside(x, y):
            n, x, y = n + 1, x + dx, y + dy
        return n

    seam = [(x, y) for y, x in zip(*np.nonzero(G)) if 3.2 <= r[y, x] < 4.3 and not H[y, x]] if G.sum() >= 10 else []
    core = min(seam, key=lambda q: (q[0] - np.mean([s[0] for s in seam])) ** 2 + (q[1] - np.mean([s[1] for s in seam])) ** 2) if seam else None
    rim = [(x, y) for y, x in zip(*np.nonzero(G)) if r[y, x] >= 6.5 and not H[y, x]]
    if len(rim) < 2:
        rim = []
    for y, x in zip(*np.nonzero(G)):
        lit = min(run(x, y, -1, 0), run(x, y, 0, -1))          # 1 = on the lit edge (upper left), 2 = next to it
        shade = min(run(x, y, 1, 0), run(x, y, 0, 1))          # 1 = on the shaded edge
        if (x, y) in seam:
            t = "X" if (x, y) == core else "e" if shade == 1 and lit > 1 else "E"
        elif (x, y) in rim:
            t = "Y" if lit == 1 else "G" if shade == 1 else "g"
        else:                                       # the standing drawing's own order across a plate: I i k K
            t = "I" if lit == 1 and shade > 1 else "K" if shade == 1 and lit > 1 else "i" if lit <= 2 else "k"
        c.put(x, y, c.col(*T[t]))


def shift_of(base, d, i):
    """How far the casting hand has moved from the standing frame (the base's own small flame, by its colours)."""
    if i == 0:
        return 0, 0
    a, b = centroid(P.ember_mask(base, f"{d}_0")), centroid(P.ember_mask(base, f"{d}_{i}"))
    return (round(b[0] - a[0]), round(b[1] - a[1])) if a and b else (0, 0)


def moved(spec, dx, dy):
    return [(y + dy, x + dx, s) for y, x, s in spec]


def draw(d, frame=0, base="arcanist", with_flame=True, riding=False):
    key = f"{d}_{frame}"
    c = D.Canvas(base)
    pm = P.parts(base, key)
    body = np.array(Image.open(D.ART / "output" / base / "frames" / f"{key}.png").convert("RGBA"))[..., 3] > 0
    dx, dy = shift_of(base, d, frame)
    # the swinging arm
    if frame == 0 and d == "S":
        rows(c, OFF_S)
    elif frame == 0 and d == "E":
        rows(c, OFF_E)
    else:
        plate_arm(c, pm, "arm_a")
    # the casting arm
    if d == "S":
        rows(c, moved(CAST_S[:6], dx, dy))
    elif d == "E":
        rows(c, CAST_E_RIDE if riding else moved(CAST_E, dx, dy))
    elif d == "N":
        plate_arm(c, pm, "arm_b")
    else:                                           # the far fist, behind the head
        fist = D.Canvas(base)
        rows(fist, moved(FIST_W, dx, dy))
        fist.px[body] = 0
        on = fist.px[..., 3] > 0
        c.px[on] = fist.px[on]
    c.outline(keep_inside=~body)
    if not with_flame:                              # the plates alone (the riding frames place their own flame)
        if d == "S":
            rows(c, moved(CAST_S[6:], dx, dy))
        return c
    x0, y0, lean, mirror = FLAME_AT[d]
    fl = D.Canvas(base)
    if d == "E":
        rows(fl, moved(COVER_E, dx, dy))
    flame(fl, x0 + dx, y0 + dy, lean, mirror=mirror, frame=frame)
    if d == "S":
        rows(fl, moved([(47, 31, "0"), (48, 30, "42"), (49, 30, "42"), (50, 29, "2")], dx, dy))
        rows(fl, moved(CAST_S[6:], dx, dy))          # the hand lies over the flame's foot
    ember = P.ember_mask(base, key)
    if d == "W":                                    # the far flame stands behind the figure
        fl.px[body & ~ember] = 0
    on = fl.px[..., 3] > 0
    c.px[on] = fl.px[on]
    cover(c, ember, COVER[d])
    return c


def cover(c, ember, tone):
    """Whatever is left of the base's own small flame: into the new flame where it touches it, else painted out."""
    have = c.px[..., 3] > 0
    blaze = {tuple(v[:3]) for v in c.r["blaze"]}
    for y, x in zip(*np.nonzero(ember & ~have)):
        touch = any(0 <= y + j < 64 and 0 <= x + k < 64 and tuple(int(v) for v in c.px[y + j, x + k, :3]) in blaze and c.px[y + j, x + k, 3]
                    for j in (-1, 0, 1) for k in (-1, 0, 1))
        c.put(x, y, D.OUTLINE if not tone else c.col("blaze", 2) if touch else c.col(*tone))


def ride_export(base, R, allf, dst):
    """The riding overlays (called by art/studio/vanguard_ride/ride.py --export, R is that module set to this look).
    The plates ride as every addon does: the standing east and west drawings moved onto the saddle, south and north
    those turned about the diagonal. The flame is never turned with the figure: it is drawn again, straight up and
    down from the fist, in every view and every frame, and flickers as it does on foot."""
    ramp = {tuple(v[:3]) for v in D.ramps(base)["ember"]}
    for d in "EW":
        r = R.load(R.OUT / f"{base}_ride" / "frames" / f"{d}_0.png")
        b0 = R.pushed(R.load(R.OUT / base / "bench_base" / f"{d}_0.png"))
        pl = R.pushed(draw(d, 0, base, with_flame=False, riding=True).px)
        pl[(r != b0).any(-1)] = 0                   # where the pose moved the figure the standing drawing no longer fits
        bob = R.back_bob(d)
        _x0, y0, _lean, mirror = FLAME_AT[d]
        x0 = RIDE_FLAME_X[d]
        for k in range(9):
            dx, dy = R.SEAT[d]
            dy += bob[k]
            plates, _ = R.moved(pl, dx, dy)
            fx, fy = x0 - R.PUSH + dx + 4, y0 - R.PUSH + dy + 14          # the pixel under the flame's foot: the fist
            for view, turn in ((d, False), ("S" if d == "E" else "N", True)):
                fig = allf[view][k]
                body = fig[..., 3] > 0
                ember = body & np.isin(fig[..., 0].astype(int) * 65536 + fig[..., 1].astype(int) * 256 + fig[..., 2],
                                       [a * 65536 + b * 256 + c_ for a, b, c_ in ramp])
                c = D.Canvas(base)
                c.px[:] = np.ascontiguousarray(plates.transpose(1, 0, 2)) if turn else plates
                px, py = (fy, fx) if turn else (fx, fy)
                fl = D.Canvas(base)
                flame(fl, px - 4, py - 14, [0], mirror=mirror, frame=k)
                if d == "W":                        # the far hand's flame stands behind the rider
                    fl.px[body & ~ember] = 0
                on = fl.px[..., 3] > 0
                c.px[on] = fl.px[on]
                cover(c, ember, COVER[view])
                Image.fromarray(c.px).save(dst / f"{view}_{k}.png")


def composite(base, d, frame=0, a1=True):
    im = Image.fromarray(P.dressed(base, f"{d}_{frame}", a1=a1))
    im.alpha_composite(Image.open(HERE / "frames" / base / f"{d}_{frame}.png"))
    return im


if __name__ == "__main__":
    loc = D.ART.parent / ".local" / "review" / "addons" / "gauntlets"
    loc.mkdir(parents=True, exist_ok=True)
    for base in ("arcanist", "arcanist_m"):
        (HERE / "frames" / base).mkdir(parents=True, exist_ok=True)
        for d in "SENW":
            for i in range(9):
                c = draw(d, i, base)
                Image.fromarray(c.px).save(HERE / "frames" / base / f"{d}_{i}.png")
                if base == "arcanist" and i == 0:
                    c.save(HERE, d)
            composite(base, d).save(loc / f"g_{base}_{d}.png")
            composite(base, d, a1=False).save(loc / f"g_{base}_{d}_noa1.png")
    for d in "SENW":                                 # the flicker on the standing figure, as first shown to Jay
        strip = Image.new("RGBA", (8 * 64, 64), (128, 128, 128, 255))
        for k in range(1, 9):
            im = Image.fromarray(P.dressed("arcanist", f"{d}_{k}"))
            im.alpha_composite(Image.open(HERE / "frames" / "arcanist" / f"{d}_{k}.png"))
            strip.alpha_composite(im, ((k - 1) * 64, 0))
        strip.save(loc / f"flicker_{d}.png")
    print("drawn")
