#!/usr/bin/env python3
"""PL4, Duskfang drawn from nothing (Jay, 2026-12-24, on the frame built over the moonhowl: "it needs a total rework.
the legs, body, head, all of it are off."; art/JAY_SAID.md).

  python art/sketches/pl4_duskfang.py [--project]     # frames, grids and the sheet -> .local/review/pl4/duskfang/

How it is built, after Tibia's own wolf and war wolf (looked at, never copied: no pixel of theirs is used):
- seen from above and in front: a long level back lit along the top, the flank darker below it, the head level with
  the back and turned so BOTH eyes show, the muzzle running out to the right;
- four legs under the body, the near pair slanting down and forward to big pale paws, the far pair short and darker
  behind them;
- the south view is the east view turned about the diagonal, pixel for pixel, as Tibia's is.
Its own: a dusk-blue coat in whole tone steps, raised hackles with pale tips from neck to loin, a pale crescent moon
on the shoulder, a pale chest and jaw. Layers are drawn back to front, each with its own dark line.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from gridview import gridview  # noqa: E402
from pl4_cousins_finish import H, LINE, blank, edge, patch  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "duskfang"
#          0        1        2        3        4        5        6        7        8
COAT = H("#161a36 #20264e #2c3670 #3c4a92 #5264b0 #7084cc #96a8e2 #c4cef4 #eef1ff")
PAL = {str(i): c for i, c in enumerate(COAT)}
PAL.update({"e": (255, 226, 96), "E": (255, 255, 220), "n": (12, 10, 18), "p": (214, 150, 190)})
FUR = [0, 0, 1, 0, 0, -1, 0, 1, 1, 0, -1, 0]            # how a tone edge steps along the body: tufts, not a ruled line


def mass(img, poly, bands, lean=0.0):
    """A filled part in whole tone steps: each column runs from its top to its bottom through `bands`
    ((share of the height, tone) from the top), the edges between tones stepped like fur."""
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.asarray(m) > 0
    for x in range(64):
        ys = np.nonzero(m[:, x])[0]
        if not len(ys):
            continue
        y0, y1 = ys[0], ys[-1]
        for y in ys:
            u = (y - y0 + FUR[(x + y // 3) % len(FUR)] * 0.6) / max(y1 - y0, 1) + lean * (x - 32) / 64
            acc = 0.0
            tone = bands[-1][1]
            for share, t in bands:
                acc += share
                if u < acc:
                    tone = t
                    break
            img[y, x] = tuple(COAT[tone]) + (255,)
    return img


def limb(img, pts, w0, w1, tones):
    """A leg or tail: a curve through pts, w0 wide at the root and w1 at the end, lit on its upper left."""
    light, mid, dark = (COAT[t] for t in tones)
    m = np.zeros((64, 64), bool)
    seg = list(zip(pts, pts[1:]))
    total = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in seg)
    done = 0.0
    for a, b in seg:
        ln = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        n = int(ln * 4) + 1
        for k in range(n + 1):
            u = k / n
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            r = (w0 + (w1 - w0) * (done + ln * u) / total) / 2
            for yy in range(int(y - r) - 1, int(y + r) + 2):
                for xx in range(int(x - r) - 1, int(x + r) + 2):
                    if 0 <= xx < 64 and 0 <= yy < 64 and (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.3:
                        m[yy, xx] = True
        done += ln
    pd = np.pad(m, 1)
    up, left, down, right = pd[:-2, 1:-1], pd[1:-1, :-2], pd[2:, 1:-1], pd[1:-1, 2:]
    for y, x in zip(*np.nonzero(m)):
        lit = not up[y, x] or not left[y, x]
        shade = not down[y, x] or not right[y, x]
        img[y, x] = tuple(dark if shade and not lit else light if lit and not shade else mid) + (255,)
    return img


OUTLINE = (4, 4, 8)                                      # Tibia draws its wolves' outline at full black weight
INNER = (1, 2, 3)                                        # a marker: a part's own line, settled by finish()


def over(a, layer, line=True):
    """A nearer part laid over what is behind it, with its own line (the marker colour until finish())."""
    if line:
        edge(layer, colour=INNER)
    m = layer[..., 3] > 0
    a[m] = layer[m]
    return a


def finish(a):
    """The lines settled: a part's line that meets the air is the dark outline, one inside the figure is the coat's
    deepest tone (a soft line, as Tibia separates a leg from the flank); then the outline round everything else."""
    solid = a[..., 3] > 0
    mark = solid & (a[..., :3] == INNER).all(-1)
    pd = np.pad(solid, 1)
    air = ~(pd[:-2, 1:-1] & pd[2:, 1:-1] & pd[1:-1, :-2] & pd[1:-1, 2:])
    a[mark & air, :3] = OUTLINE
    a[mark & ~air, :3] = COAT[0]
    coat = solid & ~mark
    pc = np.pad(coat, 1)
    near = pc[:-2, 1:-1] | pc[2:, 1:-1] | pc[1:-1, :-2] | pc[1:-1, 2:]
    ring = ~solid & near
    a[ring] = OUTLINE + (255,)
    return a


# ---- the hand-drawn pieces (one letter a pixel; digits are coat tones, dark to light) --------------------------------
PAW = [".5677.", "567787", "o67878", ".oo7oo"]                  # a near paw: pale, toes cut by the dark line
PAW_FAR = [".345.", "34556", ".o5o5"]
HEAD = [                                                         # 24 x 20: long and low, seen from above; no line where it joins the neck
    "....oo..................",
    "...o67o.oo..............",
    "...o6p7o45o.............",
    "..o56p7o4p5o............",
    "..o56p77o4p5o...........",
    ".o5566777o455oo.........",
    "545566677765555oo.......",
    "44455666677666655neoo...",
    "4344555666677666555666oo",
    "43445556666nnn6655666777oo",
    "4344555666nEe6655666777788",
    "43344555666n66655666777nnn",
    "4334455566666555666777nnn",
    "33344555555556677777888o",
    "3333445555566778ooooooo",
    "333344555667777777776o",
    "23333445667777776ooo",
    ".2333445667777oo",
    "..23344566666o",
    "...ooooooooo",
]
MOON = ["...1881.", "..18811.", ".1881...", "18881...", "18881...", ".1881...", "..18811.", "...1881."]
TUFTS = {3: ["7..", "32.", "232"], 4: ["8...", "73..", "232.", "2321"], 5: ["8....", "73...", "373..", "2332.", "23321"],
         6: [".8....", "77....", "373...", "2332..", "23321.", "233211"]}
TOP = str.maketrans("7654", "4321")                          # the skull and ears: the spine's dark carried forward
MID = str.maketrans("6543", "5432")


def strokes(img, marks):
    """Short fur strokes on the coat, each (x, y, length, tone), running down and back."""
    for x, y, n, tone in marks:
        for k in range(n):
            xx, yy = x - k, y + (k + 1) // 2
            if img[yy, xx, 3]:
                img[yy, xx, :3] = COAT[tone]


X0 = -3                                                      # the whole figure's place on the canvas


def east():
    a = blank()
    P = lambda pts: [(x + X0, y) for x, y in pts]            # noqa: E731
    # the far legs and the tail, behind everything
    back = blank()
    limb(back, P([(11, 40), (8, 44), (7, 50)]), 6.0, 3.0, (3, 2, 1))               # the tail: bushy, hanging
    patch(back, 5 + X0, 49, [".77.", "787.", ".7.."], PAL)                          # its pale tip
    limb(back, P([(22, 47), (24, 52), (26, 55)]), 4.0, 3.0, (3, 2, 1))             # far hind leg, ahead of the near one
    patch(back, 25 + X0, 55, PAW_FAR, PAL)
    limb(back, P([(46, 48), (49, 53), (52, 56)]), 4.0, 3.0, (3, 2, 1))             # far fore leg
    patch(back, 51 + X0, 56, PAW_FAR, PAL)
    over(a, back)
    # the body and the head as one piece: lean, the back lit along the top, the flank dark, tucked up at the loin
    body = blank()
    mass(body, P([(8, 42), (11, 38), (18, 37), (30, 37), (40, 36), (45, 38), (47, 44), (46, 50), (42, 52), (34, 50),
                  (24, 48), (16, 49), (10, 48), (7, 45)]),
         [(0.13, 1), (0.14, 2), (0.20, 3), (0.22, 4), (0.15, 5), (0.16, 7)])
    fur = [(x, 38 + (i % 2), 3, 3) for i, x in enumerate(range(13, 44, 4))]                 # pale locks along the back
    fur += [(x, 41 + (i % 3), 3, 4 if i % 2 else 2) for i, x in enumerate(range(11, 46, 3))]  # streaks down the flank
    fur += [(x, 44 + (i % 2), 3, 5) for i, x in enumerate(range(12, 46, 4))]
    fur += [(x, 47, 2, 6) for x in range(20, 44, 5)]
    fur += [(x, 40 + (i % 2) * 3, 2, 1) for i, x in enumerate(range(15, 44, 6))]              # dark partings between the locks
    strokes(body, [(x + X0, y, n, t) for x, y, n, t in fur])
    mass(body, P([(42, 47), (48, 46), (48, 50), (45, 53), (42, 52)]), [(0.5, 7), (0.5, 6)])  # the pale chest
    patch(body, 40 + X0, 30, [r.replace("o", "X") for r in HEAD_E], dict(PAL, X=INNER))
    # the hackles: raised locks from the neck to the loin, tallest at the withers, pale at the tips, leaning back
    for x, h in ((11, 3), (14, 5), (18, 3), (21, 6), (25, 4), (28, 6), (32, 3), (34, 5), (37, 4)):
        x += X0
        top = min(y for y in range(64) if body[y, x + 1, 3])
        patch(body, x, top - h, TUFTS[h], PAL)
    NEAR = (([(13, 45), (17, 52), (15, 57), (20, 60)], (19, 60)),                  # hind: stifle forward, hock back
            ([(41, 47), (43, 54), (42, 58), (46, 60)], (45, 60)))                   # fore: the knee forward, the pastern sloping
    for pts, _ in NEAR:                                                             # the haunch and the shoulder: part of the body
        pts = P(pts)
        limb(body, [pts[0], pts[1]], 8.0, 5.0, (4, 3, 2))
    patch(body, 31 + X0, 39, MOON, PAL)                                             # the moon on the shoulder
    over(a, body)
    # the near legs: thigh or shoulder, the lower leg, the foot reaching forward to a pale paw
    for pts, paw in NEAR:                                                           # the lower legs, each with its own line
        pts = P(pts)
        leg = blank()
        limb(leg, [pts[1], pts[2]], 4.4, 3.4, (7, 6, 4))
        limb(leg, [pts[2], pts[3]], 3.4, 3.2, (8, 7, 5))
        patch(leg, paw[0] + X0, paw[1], PAW, PAL)
        over(a, leg)
        m = np.zeros((64, 64), bool)                                                # no line across the top of the leg
        m[pts[1][1] - 3:pts[1][1] + 1, pts[1][0] - 3:pts[1][0] + 4] = True
        k = m & (a[..., :3] == INNER).all(-1) & (a[..., 3] > 0)
        a[k, :3] = COAT[3]
    return finish(a)


HEAD_E = [                                                       # 26 x 20, east: brow, lidded eye, cheek ruff, muzzle, jaw
    "....oo",
    "...o56o..oo",
    "...o516o.o33o",
    "..o5p156o3023o",
    "..o4pp1563012o",
    ".o34p11552333oo",
    "3233445554433322oo",
    "22334455544433320eoo",
    "223344555544443332356ooo",
    "2233445500004443345667777o",
    "22334450Ee0544334567788888",
    "23344556005544334556778nnn",
    "33445667755443344556677nnn",
    "34457788765544445556677780",
    "4578788776554400000000000",
    "5788788777666677w8w8877o",
    ".8788877776667777776oo",
    "..87887776666777oooo",
    "...o8778766666oo",
    "....ooooooooo",
]
HEAD_S = [                                                       # 18 x 22, south: both ears up, both eyes, the muzzle toward us
    "..oo..........oo..",
    ".o78o........o67o.",
    ".o716o......o516o.",
    "o7p167oooooo61p16o",
    "o7pp164433446pp16o",
    "o64p154332235p146o",
    ".o55443322223344o.",
    ".o54433222222334o.",
    "o5540000330000433o",
    "o540Ee043340eE033o",
    "o7540045665400337o",
    "o8765456776545678o",
    "o7876567887656787o",
    ".o87656788765678o.",
    ".o78765788756787o.",
    "..o876678876678o..",
    "...o7667887667o...",
    "...o6677887766o...",
    "....o67nnnn76o....",
    "....o6onnnno6o....",
    ".....o7oooo7o.....",
    "......oooooo......",
]
LOCK = ["8...", "73..", "373.", "2332"]                                      # a hackle lock seen from in front: raised, pale at the tip
PAL["w"] = (255, 255, 255)


def massx(img, poly, bands):
    """mass(), shaded across the part (left to right) instead of down it: a back seen from above."""
    t = np.ascontiguousarray(img.transpose(1, 0, 2))
    mass(t, [(y, x) for x, y in poly], bands)
    img[:] = t.transpose(1, 0, 2)
    return img


def south():
    """Its own drawing (Jay, 2026-12-24: the turned east "is honestly reminding me of a fish"): the wolf coming toward
    us seen from above, shoulders wider than the hips, a neck, both ears up, the four legs outside the body."""
    a = blank()
    back = blank()
    limb(back, [(40, 17), (42, 12), (41, 7)], 5.0, 2.6, (3, 2, 1))                  # the tail, behind
    patch(back, 40, 5, [".7.", "787", ".7."], PAL)
    over(a, back)
    for sx, paw in ((-1, 24), (1, 49)):                                             # the hind legs, out from the hips
        leg = blank()
        limb(leg, [(40 + sx * 7, 19), (40 + sx * 10, 23)], 6.0, 4.4, (4, 3, 2))
        limb(leg, [(40 + sx * 10, 23), (40 + sx * 12, 27)], 4.2, 3.4, (7, 6, 4))
        patch(leg, paw + (1 if sx < 0 else 0), 27, PAW, PAL)
        over(a, leg)
    body = blank()
    massx(body, [(34, 14), (46, 14), (48, 20), (46, 27), (50, 33), (50, 41), (45, 46), (35, 46), (30, 41), (30, 33),
                 (34, 27), (32, 20)],
          [(0.10, 6), (0.14, 4), (0.16, 3), (0.22, 1), (0.14, 2), (0.14, 3), (0.10, 2)])
    for x, y, n, t in ((35, 18, 3, 5), (36, 24, 3, 4), (34, 31, 3, 5), (33, 37, 3, 5), (46, 19, 3, 2), (45, 25, 3, 2),
                       (48, 32, 3, 2), (48, 38, 3, 2), (43, 22, 2, 3), (44, 30, 2, 3), (44, 37, 2, 3)):
        strokes(body, [(x, y, n, t)])
    for x, y in ((40, 13), (38, 16), (41, 19), (39, 22), (41, 25), (38, 28), (41, 31), (39, 34), (41, 37)):   # the hackles, down the spine
        patch(body, x - 1, y, LOCK, PAL)
    patch(body, 32, 33, MOON, PAL)                                                   # the moon on its right shoulder
    over(a, body)
    for sx, paw in ((-1, 23), (1, 50)):                                             # the fore legs, out from the shoulders
        leg = blank()
        limb(leg, [(40 + sx * 9, 38), (40 + sx * 12, 43)], 6.0, 4.6, (4, 3, 2))
        limb(leg, [(40 + sx * 12, 43), (40 + sx * 13, 48)], 4.4, 3.4, (7, 6, 4))
        patch(leg, paw + (1 if sx < 0 else 0), 48, PAW, PAL)
        over(a, leg)
    head = blank()
    patch(head, 31, 42, [r.replace("o", "X") for r in HEAD_S], dict(PAL, X=INNER))
    over(a, head, line=False)
    a = finish(a)
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    for n, ys, xs in C.components(a[..., 3] == 0, eight=False):                     # specks of air shut in between a leg and
        if n <= 6:                                                                  # the body: closed with the outline
            a[ys, xs] = OUTLINE + (255,)
    return a


def east_matched():
    """The east frame built to the war wolf's construction, mass by mass (Jay, 2026-12-24: "examine it to tibias war
    wolf"). Measured on Tibia's frame and drawn as our own masses: body x 5..44 with the back at y 35..37 and the belly
    at y 49..52; a low head x 40..60, one small ear at x 42..44, the eyes at (53,40) and (52,44), the muzzle tip at
    x 60; the hind leg straight down from x 10..16 then forward to a paw at x 17..21; the fore leg down from x 31..39
    then forward to x 39..45; short far legs at x 19..21 and x 41..46; the tail hanging at x 3..8. Ours differs only
    in the coat, the hackle ridge and the moon."""
    a = blank()
    back = blank()
    limb(back, [(6, 42), (5, 47), (5, 52)], 4.4, 3.6, (3, 2, 1))                    # the tail, hanging behind the rump
    patch(back, 4, 51, ["77", "87", "7."], PAL)
    limb(back, [(20, 49), (20, 52)], 3.4, 3.0, (4, 3, 2))                           # far hind leg: a short stub
    limb(back, [(43, 50), (44, 54)], 4.4, 3.4, (4, 3, 2))                           # far fore leg
    over(a, back)
    body = blank()
    mass(body, [(5, 38), (8, 35), (16, 34), (20, 37), (30, 37), (34, 35), (40, 35), (44, 37), (46, 44), (45, 50),
                (40, 52), (32, 52), (27, 50), (19, 50), (17, 49), (8, 49), (5, 44)],
         [(0.16, 1), (0.16, 2), (0.22, 3), (0.24, 4), (0.22, 5)])
    fur = [(x, 38 + (i % 2), 3, 3) for i, x in enumerate(range(10, 42, 4))]
    fur += [(x, 41 + (i % 3), 3, 4 if i % 2 else 2) for i, x in enumerate(range(9, 44, 3))]
    fur += [(x, 45 + (i % 2), 3, 5) for i, x in enumerate(range(10, 44, 4))]
    fur += [(x, 40 + (i % 2) * 3, 2, 1) for i, x in enumerate(range(12, 42, 6))]
    strokes(body, fur)
    # the head: low, level with the back, the muzzle running out to x 60
    mass(body, [(40, 37), (42, 37), (42, 34), (44, 33), (45, 36), (46, 37), (50, 37), (54, 40), (57, 42), (60, 43),
                (60, 45), (57, 47), (52, 47), (50, 48), (40, 48)],
         [(0.22, 2), (0.26, 3), (0.26, 4), (0.26, 6)])
    patch(body, 42, 34, ["..5", ".51", "451"], PAL)                                  # the ear: lit edge, dark inside
    patch(body, 52, 40, ["0e"], PAL)                                                # the far eye, on the skull's edge
    patch(body, 50, 43, ["000", "0eE", ".0."], PAL)                                 # the near eye under its brow
    patch(body, 54, 42, ["67", "778", ".788", "..78"], PAL)                         # the bridge of the muzzle, lit
    patch(body, 59, 44, ["nn", "nn"], PAL)                                          # the nose
    for x in range(53, 59):
        body[46, x, :3] = COAT[0]                                                   # the mouth line
    for x, y in ((47, 46), (46, 47), (48, 47), (45, 45)):                           # the cheek ruff: pale locks behind the jaw
        body[y, x, :3] = COAT[7]
    # the haunch and the shoulder, part of the body, straight down as the war wolf's are
    limb(body, [(13, 46), (13, 51)], 7.0, 6.0, (4, 3, 2))
    limb(body, [(35, 47), (35, 52)], 8.0, 6.6, (4, 3, 2))
    for x, h in ((9, 3), (12, 4), (16, 3), (19, 4), (23, 3), (26, 4), (30, 3), (33, 4)):    # the hackle ridge
        top = min(y for y in range(64) if body[y, x + 1, 3])
        patch(body, x, top - h, TUFTS[h], PAL)
    patch(body, 26, 39, MOON, PAL)
    over(a, body)
    for pts, w in (([(13, 51), (13, 56), (18, 61)], (5.6, 4.6, 4.0)), ([(35, 52), (35, 56), (41, 61)], (6.2, 5.0, 4.4))):
        leg = blank()
        limb(leg, [pts[0], pts[1]], w[0], w[1], (6, 5, 3))
        limb(leg, [pts[1], pts[2]], w[1], w[2], (8, 7, 5))
        patch(leg, pts[2][0] - 1, pts[2][1] + 1, ["7887"], PAL)                       # the paw, flat on the ground
        over(a, leg)
        m = np.zeros((64, 64), bool)
        m[pts[0][1] - 4:pts[0][1] + 1, pts[0][0] - 4:pts[0][0] + 5] = True           # no line across the top of the leg
        k = m & (a[..., :3] == INNER).all(-1) & (a[..., 3] > 0)
        a[k, :3] = COAT[3]
    return finish(a)


def sheet_east(e):
    """The east alone beside Tibia's war wolf, game size first and large (Jay: one view until it is approved)."""
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    from pl4_cousins_finish import font
    ref = C.tibia_look(3).frames["E"][0]

    def grey(f, z):
        bg = Image.new("RGBA", (64, 64), (150, 150, 150, 255))
        bg.alpha_composite(Image.fromarray(f))
        return bg.resize((64 * z, 64 * z), Image.NEAREST)
    im = Image.new("RGBA", (900, 600), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "PL4: Duskfang, east only, built to the construction of Tibia's war wolf", fill=(0, 0, 0), font=font(18))
    d.text((16, 40), "GAME SIZE: Tibia's war wolf, then Duskfang", fill=(0, 0, 0), font=font(14))
    im.alpha_composite(grey(ref, 1), (40, 66))
    im.alpha_composite(grey(e, 1), (150, 66))
    d.text((420, 40), "twice game size: war wolf, Duskfang", fill=(0, 0, 0), font=font(14))
    im.alpha_composite(grey(ref, 2), (420, 62))
    im.alpha_composite(grey(e, 2), (600, 62))
    d.line([(10, 200), (890, 200)], fill=(110, 110, 110))
    d.text((16, 210), "enlarged five times: Tibia's war wolf", fill=(0, 0, 0), font=font(13))
    d.text((460, 210), "enlarged five times: Duskfang", fill=(0, 0, 0), font=font(13))
    im.alpha_composite(grey(ref, 5), (16, 232))
    im.alpha_composite(grey(e, 5), (460, 232))
    im.convert("RGB").save(OUT / "duskfang_east_beside_war_wolf.png")
    print(f"wrote {OUT / 'duskfang_east_beside_war_wolf.png'}")


def sheet(e, s):
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    from pl4_cousins_finish import font
    cells = [("Tibia's wolf", C.tibia_look(27)), ("Tibia's war wolf", C.tibia_look(3))]
    old = [np.array(Image.open(ROOT / "art" / "output" / "moonhowl" / "frames" / f"{v}_0.png").convert("RGBA")) for v in "ES"]
    rows = [(n, [L.frames["E"][0], L.frames["S"][0]]) for n, L in cells] + [("our moonhowl (the look worn today)", old),
                                                                            ("Duskfang, new", [e, s])]
    z = 4
    im = Image.new("RGBA", (40 + 2 * (64 * z + 20) + 330, 40 + len(rows) * (64 * z + 30)), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "PL4, Duskfang drawn from nothing: east and south, 4x and game size, beside Tibia's wolves and the moonhowl",
           fill=(0, 0, 0), font=font(16))
    for r, (name, fr) in enumerate(rows):
        y = 40 + r * (64 * z + 30)
        d.text((16, y), name, fill=(0, 0, 0), font=font(13))
        for k, f in enumerate(fr):
            f = Image.fromarray(f)
            im.alpha_composite(f.resize((64 * z, 64 * z), Image.NEAREST), (20 + k * (64 * z + 20), y + 18))
            im.alpha_composite(f, (40 + 2 * (64 * z + 20) + k * 80, y + 100))
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(OUT / "duskfang_head_and_south.png")
    print(f"wrote {OUT / 'duskfang_head_and_south.png'}")


def check(e, s):
    """The construction study, the leg count and the angle check beside Tibia's war wolf and winter wolf (text under
    .local/). Only east and south are drawn, so each stands in for its opposite: read the east and south lines."""
    import contextlib
    import functools
    import io
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    d = OUT / "looks" / "art" / "output" / "duskfang_new" / "frames"
    d.mkdir(parents=True, exist_ok=True)
    for v, w, f in (("E", "W", e), ("S", "N", s)):
        Image.fromarray(f).save(d / f"{v}_0.png")
        Image.fromarray(f).save(d / f"{w}_0.png")
    C.ours_look = functools.partial(C.ours_look, root=OUT / "looks")
    (OUT / "checks").mkdir(exist_ok=True)
    for name, args in (("compare", ["compare", "ours:duskfang_new", "tibia:3", "tibia:52"]),
                       ("legs", ["legs", "ours:duskfang_new", "tibia:3", "tibia:52"]),
                       ("angle", ["angle", "ours:duskfang_new", "tibia:3"])):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                C.main(args)
        except SystemExit as x:
            buf.write(f"\n(exit {x.code})\n")
        except Exception as x:
            buf.write(f"\nCOULD NOT RUN: {type(x).__name__}: {x}\n")
        (OUT / "checks" / f"duskfang_{name}.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"--- {name}: {len(buf.getvalue())} characters")


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    (OUT / "work").mkdir(parents=True, exist_ok=True)
    if "--matched" in sys.argv:                              # the east alone, until Jay approves it; south is its turn
        e = east_matched()
        Image.fromarray(e).save(OUT / "frames" / "duskfang_matched_E.png")
        sheet_east(e)
        if "--check" in sys.argv:
            check(e, e.transpose(1, 0, 2).copy())
        return
    e = east()
    s = south()
    for v, f in (("E", e), ("S", s)):
        Image.fromarray(f).save(OUT / "frames" / f"duskfang_{v}.png")
    gridview(Image.fromarray(e), 14, (0, 20, 64, 64)).save(OUT / "work" / "_east_grid.png")
    gridview(Image.fromarray(s), 12, (16, 0, 64, 64)).save(OUT / "work" / "_south_grid.png")
    if "--sheet" in sys.argv:
        sheet(e, s)
    if "--check" in sys.argv:
        check(e, s)


if __name__ == "__main__":
    main()
