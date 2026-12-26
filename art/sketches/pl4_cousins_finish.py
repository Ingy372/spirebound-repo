#!/usr/bin/env python3
"""PL4, Floor 1's cousins as FINISHED standing frames (east and south, game size), one direction each (the lead's
picks, 2026-12-24, after Jay sent the three-way sketch sheets back: art/JAY_SAID.md).

  python art/sketches/pl4_cousins_finish.py [name ...]     # frames, 12x grids and the sheet -> .local/review/pl4/cousins/

How each is made (nothing is a recolour with parts laid on top):
- the two rats are new drawings, pixel by pixel (the letter grids below); the Vault Rat's south is its east turned
  about the diagonal, the way our rat's own south is; the Pen Rat sits up, so its south is its own drawing;
- the boar, the mole and the wolf start from our own approved frames of the look each wears today, re-toned into
  whole tone steps of their own ramps, and the new feature is drawn into the body by hand in both views.
Each becomes a studio project (art/studio/pl4c_<name>/: the body and the new work as layers). Our own drawing only.
"""
from __future__ import annotations

import colorsys
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from gridview import gridview  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "cousins"
LINE = (18, 12, 12)


def H(s):
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in s.split()]


def blank():
    return np.zeros((64, 64, 4), np.uint8)


def base(name, view):
    return np.array(Image.open(ROOT / "art" / "output" / name / "frames" / f"{view}_0.png").convert("RGBA"))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def shift(img, dx, dy):
    out = blank()
    h, w = img.shape[:2]
    src = img[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    out[max(0, dy):max(0, dy) + src.shape[0], max(0, dx):max(0, dx) + src.shape[1]] = src
    return out


def patch(img, x0, y0, rows, pal):
    """Hand pixels: one letter a pixel. '.' leaves the pixel alone, '_' clears it, 'o' is the dark line."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = x0 + i, y0 + j
            if not (0 <= x < 64 and 0 <= y < 64):
                raise SystemExit(f"patch leaves the canvas at {x},{y}")
            img[y, x] = (0, 0, 0, 0) if ch == "_" else (LINE + (255,) if ch == "o" else tuple(pal[ch]) + (255,))
    return img


def retone(img, rules, keep_dark=40):
    """Our own frame re-toned: each pixel goes to the first rule whose test it passes and takes a whole tone step of
    that rule's ramp by its own light (darkest and lightest 3% of the class set the ends). rules: (test, ramp[, lo, hi]);
    test(x, y, rgb, hsv). The dark line stays the dark line."""
    a = img.copy()
    groups = {}
    for y, x in zip(*np.nonzero(a[..., 3])):
        c = tuple(int(v) for v in a[y, x, :3])
        if lum(c) < keep_dark:
            a[y, x, :3] = LINE
            continue
        if not keep_dark and lum(c) < 30 and max(c) - min(c) < 14:     # keep_dark=0: the figure's own darks stay as drawn
            continue
        hsv = colorsys.rgb_to_hsv(*(v / 255 for v in c))
        hsv = (hsv[0] * 360, hsv[1], hsv[2])
        for k, rule in enumerate(rules):
            if rule[0](x, y, c, hsv):
                groups.setdefault(k, []).append((y, x, lum(c)))
                break
    for k, px in groups.items():
        rmp = rules[k][1]
        lo, hi = (rules[k][2], rules[k][3]) if len(rules[k]) > 2 else (0, len(rmp) - 1)
        ls = np.array([p[2] for p in px])
        l0, l1 = np.percentile(ls, 3), np.percentile(ls, 97)
        for y, x, l in px:
            t = min(max((l - l0) / max(l1 - l0, 1), 0), 1)
            a[y, x, :3] = rmp[int(round(lo + t * (hi - lo)))]
    return a


def edge(img, box=None, colour=LINE):
    """The dark line all round: every clear pixel that touches a drawn one (inside box) becomes line."""
    a = img[..., 3] > 0
    pd = np.pad(a, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    m = near & ~a
    if box:
        k = np.zeros_like(m)
        k[box[1]:box[3], box[0]:box[2]] = True
        m &= k
    img[m] = tuple(colour) + (255,)
    return img


def turned(img, dx=0, dy=0):
    """The east drawing turned about the diagonal (the south view of a four-legged animal), then moved."""
    return shift(img.transpose(1, 0, 2).copy(), dx, dy)


def faults(img):
    from pl4_finish import faults as f
    return f(img)


# =====================================================================================================================
# The Vault Rat (A): lean and soot-grey, a gold coin in its teeth, a rusted ring round its tail. A new drawing, half
# again the size of the field rat (600 health: the big rat of the Underkeep).
SOOT = {"1": "#211f26", "2": "#34323a", "3": "#4b4952", "4": "#65636d", "5": "#85838d", "6": "#a9a7b0",
        "p": "#7c4046", "P": "#b96c74", "q": "#e3a3a4", "t": "#5c3c40", "T": "#8a5c5e", "e": "#070606", "w": "#ffffff",
        "g": "#7a4c06", "G": "#cf9618", "Y": "#ffd23e", "W": "#fff4a8", "r": "#5e2710", "R": "#a8521f", "k": "#dc8440"}
SOOT = {k: H(v)[0] for k, v in SOOT.items()}

VAULT_RAT_E = [
    "..........................ooo.............",
    ".........................oPqPo............",
    "..............oooooo.....oPPpo............",
    "...........ooo455554oooooooPoooo..........",
    "..........o44556655544433oo344554o........",
    ".........o3455666555444332344555554o.oooo.",
    "oo.......o34556655544443323445we5554oGYYGo",
    "oTo.....o23455555544443322344555555PoYWYGo",
    ".oTo....o2344555444433322223445555oooYYGgo",
    ".oTTo...o2334444443333222112344444o.oGGggo",
    "..oTRkTTo223333333322221111o23333oo..oooo.",
    "...orRTTTo1222222221111oo1o.o1222o........",
    "....oooooo.o11111oooo12o.....oo12o........",
    "...........o1PPo....oPPo......oPPo........",
    "...........oPPPo....oqPo......oqPo........",
    "............ooo......oo........oo.........",
]


def vault_rat(view):
    e = patch(blank(), 21, 43, VAULT_RAT_E, SOOT)
    return e if view == "E" else turned(e, 2, -2)


# =====================================================================================================================
# The Pen Rat (C): the yard's fat rat sitting up on its haunches with a stolen cheese rind in both paws; one ear
# chewed, straw in its coat. A new drawing; it sits up, so the south view is its own drawing, facing the camera.
PEN = {"1": "#2b2219", "2": "#443628", "3": "#5f4d3a", "4": "#7c6850", "5": "#9a856a", "6": "#b8a488",
       "b": "#a89880", "B": "#cdbfa6", "p": "#8a4a4e", "P": "#c47a80", "q": "#eaaaa8", "t": "#7a5050", "T": "#b48484",
       "e": "#070606", "w": "#ffffff", "c": "#a86c06", "C": "#e2a81c", "Y": "#ffd648", "h": "#8a5604", "s": "#f2dc84"}
PEN = {k: H(v)[0] for k, v in PEN.items()}

PEN_RAT_E = [
    "............o.o.............",
    "...........oPoqo..ooo.......",
    "...........oPPpoo45554oo....",
    "............oo3455e65554oo..",
    ".............o345566555554qo",
    ".............o34556655544oo.",
    "..............o3455BBooo....",
    ".............o3445BBpoCYCo..",
    "............o34455BqpCYYCo..",
    "............o3445BBBoChCo...",
    "...........o34455BBBooo.....",
    "...........o3445sBBBo.......",
    "..........o334455BBBo.......",
    "..........o3344s5BBbo.......",
    "..........o23445556bo.......",
    ".........o223445556bo.......",
    ".........o2233445566o.......",
    ".........o12334455PPoo......",
    ".oooo....o1123344oPqqPo.....",
    "oTTTToo..oo112233ooooo......",
    "oTooTTToooTToooooo..........",
    ".oT..oTTTTTo................",
    "..oo..ooooo.................",
]

PEN_RAT_S = [
    "....oo.....oo.............",
    "...oPqo...oPoo............",
    "...oPp4ooo4pPo............",
    "....o45566554o............",
    "....o4e5665e4o............",
    ".....o456654o.............",
    ".....o345543o.............",
    "......o4qq4o..............",
    "....o34BoooB43o...........",
    "...o345pCYYCp543o.........",
    "...o34BqCYhCqB43o.........",
    "...o345BoCCoB543o.........",
    "...o3s5BBooBB5s3o.........",
    "...o345BBBBBB543o.........",
    "...o3455BBBB5543o.........",
    "...o2345BBBB5432o.........",
    "...o23455BB55432o.........",
    "..o12345566554321o........",
    "..oPPo34455443oPPo...ooo..",
    ".oPqqPooooooooPqqPo.oTTTo.",
    "..oooo........ooooToTTooTo",
    "..................oTTo.oTo",
    "...................oo..oo.",
]


def pen_rat(view):
    return patch(blank(), 34, 38, PEN_RAT_E, PEN) if view == "E" else patch(blank(), 34, 38, PEN_RAT_S, PEN)


# =====================================================================================================================
def ridge(img, tufts, rmp, lean=0.5, box=None, tip=None):
    """Raised bristle built into the back: each tuft rises from the top pixel of its column (the old line pixel
    becomes bristle), three wide at the root and one at the tip, leaning back; light on its left, dark on its right."""
    light, mid, dark = rmp
    for x, h in tufts:
        col = np.nonzero(img[:, x, 3])[0]
        if not len(col):
            continue
        top = col[0]
        for k in range(h + 1):
            w = 3 if k < h * 0.5 else 2 if k < h else 1
            xl = x - 1 - int(round(lean * k))
            for i in range(w):
                c = light if i == 0 else dark if i == w - 1 else mid
                if w == 1:
                    c = mid
                if tip is not None and k >= h - 1 and i == 0:
                    c = tip
                img[top - k, xl + i] = tuple(c) + (255,)
    return edge(img, box)


INDIGO = H("#0e0b22 #171233 #221b4c #2f2668 #403586 #5547a4 #6f60bf #9082d8")
DUSKC = H("#1a1c34 #272b50 #363d70 #485290 #5d6aae #7886c8 #9aa7de #c3ccf2")
MOON = H("#b9bfe6 #f2f4ff")
PALE = H("#3a4270 #5661a0 #7c88c4 #a4aee0 #c9d0f2 #eef0ff")
UMBER = H("#1c1218 #2b1c22 #3d2a30 #523a40 #6b4e52 #87686a #a58686 #c4a8a6")
BELLY = H("#5a4640 #7c6458 #9e8472 #bea48e #d8c2aa #ecdcc6")
EARTH = H("#2a180c #4a2c14 #6e4420 #8e5e30 #b07e48")
FLAME = H("#3c0a06 #6e1408 #a0260e #cc4612 #e86e20 #f6983e")
IVORY = H("#5e5240 #96886a #c8bc9a #eee6cc #fffdf0")


def inside(poly):
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.asarray(m) > 0
    return lambda x, y, c, hsv: bool(m[y, x])


def spike(img, pts, w0, w1, rmp, box=None):
    """A tapering horn, claw or tusk drawn into the figure: a curve through pts, w0 wide at the root and w1 at the
    tip, light on its upper left, dark on its lower right, then the dark line round what stands clear."""
    light, mid, dark = rmp
    m = np.zeros((64, 64), bool)
    seg = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in seg)
    done = 0.0
    for a, b in seg:
        ln = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        for k in range(int(ln * 4) + 1):
            u = k / max(1, int(ln * 4))
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            r = (w0 + (w1 - w0) * (done + ln * u) / total) / 2
            m[int(round(y)), int(round(x))] = True
            for yy in range(int(y - r) - 1, int(y + r) + 2):
                for xx in range(int(x - r) - 1, int(x + r) + 2):
                    if 0 <= xx < 64 and 0 <= yy < 64 and (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                        m[yy, xx] = True
        done += ln
    pd = np.pad(m, 1)
    up, left, down, right = pd[:-2, 1:-1], pd[1:-1, :-2], pd[2:, 1:-1], pd[1:-1, 2:]
    for y, x in zip(*np.nonzero(m)):
        lit = not up[y, x] or not left[y, x]
        shade = not down[y, x] or not right[y, x]
        img[y, x] = tuple(light if lit and not shade else dark if shade and not lit else mid if not lit else light) + (255,)
    return edge(img, box) if box else img


def stamps(img, places, shapes, pal):
    for x, y, k in places:
        patch(img, x, y, shapes[k], pal)
    return img


TUFT = ["L..", "LMD", ".DD"]                                   # a raised lock of fur seen from above
CLODS = {"big": [".LL.", "LMMD", "MMDD", ".DD."], "small": ["LM.", "MMD", ".D."]}
IV = (IVORY[4], IVORY[3], IVORY[1])
CRESCENT = [".MM.", "Mm..", "M...", "Mm..", ".MM."]


def duskfang(view):
    a = retone(base("moonhowl", view), [
        (lambda x, y, c, h: 170 <= h[0] <= 205 and h[1] > 0.35 and h[2] > 0.7, [(200, 160, 255)]),      # the eye
        (lambda x, y, c, h: 25 <= h[0] <= 62 and h[1] > 0.3, PALE, 4, 5),                               # the old gold mark: pale fur
        (lambda x, y, c, h: h[1] >= 0.25, INDIGO, 0, 6),
        (lambda x, y, c, h: h[2] > 0.72, PALE, 2, 5),                                                   # the moonhowl's light underside, kept light
        (lambda x, y, c, h: True, DUSKC, 1, 6)])
    fur = (INDIGO[7], INDIGO[5], INDIGO[2])
    moon = {"M": MOON[1], "m": MOON[0]}
    if view == "E":
        ridge(a, [(27, 4), (31, 5), (35, 6), (39, 7), (43, 5)], fur, 0.5, box=(20, 20, 46, 36), tip=PALE[4])
        patch(a, 39, 36, CRESCENT, moon)
    else:
        ridge(a, [(44, 3)], fur, 0.5, box=(38, 8, 50, 18))
        stamps(a, [(46, 15, 0), (46, 19, 0), (45, 23, 0), (45, 27, 0), (44, 31, 0)], [[".T.", "LT.", "LMD", ".MD"]],
               {"T": PALE[4], "L": INDIGO[7], "M": INDIGO[5], "D": LINE})
        patch(a, 48, 27, CRESCENT, moon)
        patch(a, 38, 45, ["..o...ooo", ".oV...oWV", ".oo....Vo"], {"V": (200, 150, 255), "W": (240, 225, 255)})   # both eyes, lit
        patch(a, 41, 45, ["B", "B", "B", "B", "b"], {"B": PALE[5], "b": PALE[4]})                               # the bridge of the muzzle
    return a


def undermother(view):
    poly = [(24, 44), (46, 43), (50, 47), (44, 50), (28, 50)]
    belly = inside(poly) if view == "E" else (lambda *k: False)
    b = base("mole", view)
    a = retone(b, [
        (lambda x, y, c, h: (h[0] >= 320 or h[0] <= 12) and h[1] > 0.2, [(0, 0, 0)]),                   # pink: put back below
        (lambda x, y, c, h: 18 <= h[0] <= 48 and h[1] > 0.38 and h[2] < 0.62, EARTH, 1, 3),
        (lambda x, y, c, h: 30 <= h[0] <= 70 and h[2] > 0.5 and (h[1] > 0.12 or h[2] > 0.85), [(1, 1, 1)]),   # claws: put back
        (lambda x, y, c, h: belly(x, y, c, h), UMBER, 4, 7),                                            # the paler underside
        (lambda x, y, c, h: True, UMBER, 1, 6)])
    for mark in ((0, 0, 0), (1, 1, 1)):
        m = (a[..., :3] == mark).all(axis=2) & (a[..., 3] > 0)
        a[m] = b[m]
    earth = {"L": EARTH[4], "M": EARTH[3], "D": EARTH[1]}
    if view == "E":
        a = shift(a, -4, -2)
        for pts in ([(47, 23), (48, 18), (50, 14)], [(50, 23), (54, 19), (57, 17)], [(51, 26), (56, 25), (60, 25)],
                    [(51, 52), (56, 50), (60, 49)], [(51, 55), (56, 56), (60, 58)], [(49, 57), (52, 60), (54, 62)]):
            spike(a, pts, 3.6, 1.4, IV)
        edge(a, box=(42, 10, 64, 64))
        stamps(a, [(39, 32, "small"), (37, 35, "big"), (39, 39, "small")], CLODS, earth)
        stamps(a, [(35, 21, "big"), (38, 25, "small"), (36, 28, "big")], CLODS, {"L": (222, 176, 112), "M": EARTH[4], "D": EARTH[2]})
        edge(a, box=(32, 18, 42, 24))
    else:
        a = shift(a, -3, 0)
        for pts in ([(22, 43), (17, 42), (13, 43)], [(22, 46), (18, 49), (15, 52)], [(25, 48), (24, 53), (24, 57)],
                    [(53, 53), (52, 57), (51, 61)], [(56, 54), (57, 58), (58, 62)], [(58, 52), (61, 55), (62, 58)]):
            spike(a, pts, 3.6, 1.4, IV)
        edge(a, box=(8, 36, 64, 64))
        stamps(a, [(30, 37, "big"), (34, 36, "small"), (37, 35, "big"), (41, 36, "small"), (44, 37, "big"), (48, 39, "small")],
               CLODS, earth)
    return a


def frenzied_boar(view):
    a = base("boar", view)
    fire = (FLAME[5], FLAME[3], FLAME[1])
    if view == "E":
        a = shift(a, -2, 0)
        ridge(a, [(13, 5), (17, 6), (21, 6), (25, 7), (29, 6), (33, 7), (37, 6), (41, 5), (45, 4)], fire, 0.5, box=(4, 10, 50, 36))
        spike(a, [(57, 36), (58, 30), (56, 25), (53, 22)], 4.0, 1.4, IV)
        spike(a, [(56, 49), (60, 48), (62, 44)], 3.4, 1.4, IV)
        edge(a, box=(48, 16, 64, 54))
    else:
        ridge(a, [(45, 4)], fire, 0.5, box=(38, 0, 50, 9))
        stamps(a, [(39, y, 0) for y in (11, 15, 19, 23, 27, 31, 35, 39)], [TUFT], {"L": FLAME[5], "M": FLAME[4], "D": FLAME[0]})
        spike(a, [(32, 57), (27, 54), (26, 48), (28, 44)], 4.0, 1.4, IV)
        spike(a, [(45, 60), (50, 58), (51, 52), (49, 48)], 4.0, 1.4, IV)
        edge(a, box=(20, 38, 58, 64))
    return a


# =====================================================================================================================
# Sheet 2's four (the Dusk bosses), each on our own approved frames of the look it wears today.
GLOW = H("#2a0a4a #4a1680 #7430b4 #a050dc #c884f8 #e8c0ff")
PLUM = H("#1a0a1c #2c1230 #441c48 #5e2a62 #7c3e80 #9a589c")
SILT = H("#2e2820 #453c30 #5f5444 #7c705c #9a8e78 #b8ad98 #d4cbb8")
REEDHEAD = H("#3a1e0c #5e3416 #86502a #a87444")
REED = H("#2c3a16 #4a5e24 #6e8838 #98b458")
SMOKE = H("#0c0c14 #1a1a26 #2a2a3c #3e3e56 #585874 #787896")
DIMCORE = H("#14141e #24243a #383858 #505078 #6c6c9a")
LIGHTR = H("#3a6a9a #6aa6d6 #a8d8f6 #dcf2ff #ffffff")
IRONR = H("#26262c #3c3c46 #585864 #787886 #9c9cac")
WOODR = H("#3a2412 #6a4422 #9a6c3a")
STONEP = {"L": (196, 196, 188), "S": (142, 142, 136), "s": (106, 106, 100), "D": (85, 85, 79), "I": IRONR[1], "i": IRONR[3]}
PODP = {"D": (58, 30, 102), "P": (106, 68, 168), "L": (154, 120, 216), "v": GLOW[5], "V": (244, 224, 255)}
POD = ["..oo..", ".oLLo.", "oPLvLo", "oPPvLo", "oDPvPo", "oDDPPo", ".oDDo.", "..oo..", "...v..", "...V.."]
HEAD = [".o.", "oHo", "oHo", "oho", ".o."]
ROCK = [".LL.", "LSSD", "SSDD", ".DD."]
MAUL = ["..ooooooo..", ".oSSLLLLSo.", "oIiSSSLLSIo", "oIiSSSSSSIo", "oIisSSSSsIo", ".osssssso..", "..ooooooo.."]


def under(img, draw):
    """Something carried behind the figure: drawn and lined by itself, then the figure laid back over it."""
    back = blank()
    draw(back)
    edge(back)
    m = img[..., 3] > 0
    back[m] = img[m]
    return back


def gloamthorn(view):
    a = retone(base("blackthorn", view), [
        (lambda x, y, c, h: 60 <= h[0] <= 160 and h[1] > 0.3, GLOW, 1, 5),
        (lambda x, y, c, h: (h[0] >= 300 or h[0] <= 15) and h[1] > 0.3, PLUM, 0, 5)])
    places = [(13, 39), (26, 29), (33, 51), (45, 48), (54, 45)] if view == "E" else [(23, 40), (43, 21), (57, 37), (52, 46), (34, 29)]
    for x, y in places:
        patch(a, x, y, POD, PODP)
    return edge(a)


def reeds(a, stalks):
    for pts in stalks:
        spike(a, pts, 1.8, 1.0, (REED[3], REED[2], REED[1]))
    edge(a, box=(0, 0, 64, 30))
    for pts in stalks:
        patch(a, pts[-1][0] - 1, pts[-1][1] - 4, HEAD, {"H": REEDHEAD[3], "h": REEDHEAD[1]})
    return a


def old_siltjaw(view):
    a = retone(base("mossback", view), [
        (lambda x, y, c, h: h[0] <= 12 and h[1] > 0.6 and h[2] > 0.7, [(255, 70, 40)]),               # the eyes
        (lambda x, y, c, h: 10 <= h[0] <= 40 and h[1] > 0.5 and h[2] > 0.55, REEDHEAD, 1, 3),         # the flowers: seed heads
        (lambda x, y, c, h: 40 <= h[0] <= 160 and h[1] > 0.2, SILT, 0, 6)])
    beak = {"B": SILT[6], "b": SILT[4]}
    if view == "E":
        a = shift(a, -2, 0)
        reeds(a, [[(20, 27), (17, 17), (13, 10)], [(26, 25), (24, 15), (21, 7)], [(32, 26), (31, 15), (29, 7)], [(38, 28), (38, 19), (37, 12)]])
        patch(a, 56, 37, [".ooo..", "oBBBo.", "oBBbbo", ".obbbo", "..obbo", "...obo", "....o."], beak)
    else:
        a = shift(a, 0, -1)
        reeds(a, [[(30, 16), (27, 11), (24, 7)], [(36, 14), (35, 9), (33, 6)], [(42, 15), (43, 10), (42, 6)], [(25, 21), (21, 15), (18, 11)]])
        patch(a, 35, 56, ["oBBbo", "oBbbo", ".obbo", ".obo.", "..o.."], beak)
    return a


def dimming_prism(view):
    bright = (54, 20, 64, 42) if view == "E" else (38, 43, 49, 58)
    inbox = lambda x, y: bright[0] <= x < bright[2] and bright[1] <= y < bright[3]      # noqa: E731
    a = retone(base("prism_shardling", view), [
        (lambda x, y, c, h: inbox(x, y) and h[1] > 0.3, LIGHTR, 0, 4),                               # the one bright facet
        (lambda x, y, c, h: h[1] > 0.3, SMOKE, 1, 5),
        (lambda x, y, c, h: h[2] > 0.9 and h[1] < 0.08, [(120, 120, 146)]),                          # the white ring pieces
        (lambda x, y, c, h: True, DIMCORE, 0, 4)])
    cx, cy = (44, 37) if view == "E" else (42, 39)
    patch(a, cx - 1, cy - 1, [".W.", "WWw", ".w."], {"W": LIGHTR[4], "w": LIGHTR[2]})                # the light, drawn inward
    return a


def chain(a, x, y0, y1):
    for y in range(y0, y1):
        a[y, x] = tuple(IRONR[3] if (y - y0) % 2 == 0 else IRONR[1]) + (255,)


RUSTR = H("#3a1a0c #5e2c12 #86441e #a8602e #c88448")
FIST = [".ooo.", "oFFFo", "oFFfo", "offfo", ".ooo."]
LAMP = [".ooo.", "oIYIo", "oYWYo", "oIYIo", ".ooo."]
ROCKO = [".oooo.", "ooLLoo", "oLSSDo", "oSSDDo", "ooDDoo", ".oooo."]
FISTP = {"F": (201, 189, 176), "f": (148, 136, 124)}
LAMPP = {"I": IRONR[2], "Y": (255, 176, 48), "W": (255, 242, 160)}


def rod(a, p0, p1, w=2.0):
    """A haft laid over the figure: the dark line first, the wood on it."""
    spike(a, [p0, p1], w + 2.0, w + 2.0, (LINE, LINE, LINE))
    spike(a, [p0, p1], w, w, (WOODR[2], WOODR[1], WOODR[0]))


def dust(a, box):
    """Stone dust lying on what faces up: the top two pixels of each column in the box go pale."""
    for x in range(box[0], box[2]):
        n = 0
        for y in range(box[1], box[3]):
            if a[y, x, 3] and tuple(a[y, x, :3]) != LINE and lum(a[y, x]) > 44:
                a[y, x, :3] = ((214, 210, 198), (176, 172, 160))[n]
                n += 1
                if n == 2:
                    break


def veins(a, lines):
    for pts in lines:
        for q0, q1 in zip(pts, pts[1:]):
            n = max(abs(q1[0] - q0[0]), abs(q1[1] - q0[1]))
            for k in range(n + 1):
                x, y = round(q0[0] + (q1[0] - q0[0]) * k / n), round(q0[1] + (q1[1] - q0[1]) * k / n)
                if a[y, x, 3] and tuple(a[y, x, :3]) != LINE:
                    a[y, x, :3] = (212, 200, 170)


def grey_foreman(view):
    hb = (22, 26, 36, 36) if view == "E" else (26, 26, 37, 41)               # the head: its gold becomes the iron helmet
    a = retone(base("granite_warden", view), [
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4 and hb[0] <= x < hb[2] and hb[1] <= y < hb[3], IRONR, 1, 4),
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4, RUSTR, 1, 4)], keep_dark=0)     # rust-brown banding where the gold was
    stone = dict(STONEP)
    if view == "E":
        dust(a, (37, 26, 54, 34))
        veins(a, [[(44, 42), (46, 45), (45, 48)], [(52, 50), (54, 54), (53, 58)], [(40, 36), (42, 38)], [(57, 56), (58, 60)]])
        rod(a, (37, 26), (44, 51))
        patch(a, 30, 19, MAUL, stone)
        patch(a, 41, 46, FIST, FISTP)
        chain(a, 46, 52, 62)
        patch(a, 44, 54, ROCKO, stone)
        patch(a, 44, 59, ROCKO[:5], stone)
        patch(a, 23, 31, LAMP, LAMPP)
    else:
        dust(a, (36, 32, 52, 38))
        veins(a, [[(40, 45), (43, 47), (42, 50)], [(50, 52), (53, 55)], [(56, 56), (58, 59)]])
        rod(a, (18, 39), (32, 46))
        patch(a, 7, 31, MAUL, stone)
        patch(a, 32, 44, FIST, FISTP)
        chain(a, 22, 43, 58)
        patch(a, 20, 46, ROCKO, stone)
        patch(a, 20, 52, ROCKO, stone)
        patch(a, 25, 31, LAMP, LAMPP)
    return edge(a)


# =====================================================================================================================
# Sheet 3's four (the people), each on our own approved frames of the look it wears today.
BLACKC = H("#14141c #22222e #343444 #4a4a5e #66667c #8686a0")
WINE = H("#2a0a10 #48121a #6a1c26 #8c2c34 #aa4448")
SORREL = H("#2c0c08 #541a10 #7c2a16 #9e3e20 #b6522c")
BANNER = H("#141a3c #1e2a5c #2e3e80 #4458a4 #6478c0 #8c9cd8")
ASH = H("#2a2826 #45423e #625e58 #827d75 #a39d93 #c2bcb0")
STEELR = (H("#e8eef6")[0], H("#a4aebc")[0], H("#5a6472")[0])
LANTERN = [".ooo.", "ooioo", "oIwIo", "oIkIo", "oIkwo", "oIiIo", ".ooo."]
LANTP = {"I": IRONR[2], "i": IRONR[4], "k": (8, 8, 12), "w": (178, 186, 200)}
COLDLAMP = ["..w..", ".wCw.", ".cCc.", ".ooo.", "oIcIo", "oIWoo", "oIoWo", "oIcIo", ".ooo."]
COLDP = {"w": (232, 251, 255), "C": (154, 216, 255), "c": (74, 138, 216), "W": (255, 255, 255), "I": IRONR[2]}
PAGEP = {"W": (246, 240, 220), "w": (204, 194, 168), "l": (120, 104, 76), "e": (240, 128, 32)}
PAGES_E = ["..oo.....", ".oWWo.oo.", "oWlWWoWWo", "oWWlWoWlo", ".oWWeoWWo", "..oooWleo", ".....ooo."]
PAGES_S = [".oo...oo.", "oWWo.oWWo", "oWlWoWlWo", "oWWlWWWlo", "oeWWWlWeo", ".ooWWWoo.", "...ooo..."]
EMBER = ["..y..", ".yYy.", "yYWYy", "rYWYr", ".rYr.", "..r.."]
EMBERP = {"y": (255, 192, 64), "Y": (255, 240, 160), "W": (255, 255, 255), "r": (232, 104, 24)}
SPARK = [".r.", "rYr", ".r."]
EMBLEM = [".P.", "PPP", "PpP", ".P."]


def clear(a, box):
    a[box[1]:box[3], box[0]:box[2]] = 0


def cloth(b, poly, rmp, fold=4, lining=False):
    """Hanging cloth in whole tone steps: lit on the left of each row and darker to the right, a fold line every few
    pixels following the cloth's own left edge, the bottom row a step darker."""
    m = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    m = np.asarray(m) > 0
    top = len(rmp) - 1
    for y in range(64):
        xs = np.nonzero(m[y])[0]
        if not len(xs):
            continue
        x0, x1 = xs[0], xs[-1]
        for x in xs:
            u = (x - x0) / max(x1 - x0, 1)
            t = top - 1 - int(round(u * 2))
            if (x - x0) % fold == fold - 1:
                t -= 1
            if x == x0:
                t += 1
            if lining:
                t = 3 if x - x0 < 2 else (1 if u > 0.72 else 2)
                if (x - x0) % fold == fold - 1 and x - x0 > 2:
                    t = max(1, t - 1)
                if x == x1:
                    t = 0                                          # the darker lining shows along the far edge
            if y == 63 or not m[y + 1, x]:
                t -= 1
            b[y, x] = tuple(rmp[max(0, min(top, t))]) + (255,)


def lanternless_kett(view):
    hb = (18, 22, 36, 40) if view == "E" else (22, 22, 40, 38)                      # the hat: retoned into the black hood
    inb = lambda x, y: hb[0] <= x < hb[2] and hb[1] <= y < hb[3]                    # noqa: E731
    red = lambda h: (h[0] >= 345 or h[0] <= 20) and h[1] > 0.55 and h[2] > 0.3      # noqa: E731
    gold = lambda h: 35 <= h[0] <= 62 and h[1] > 0.4                                # noqa: E731
    a = retone(base("captain", view), [
        (lambda x, y, c, h: inb(x, y) and gold(h), BLACKC, 3, 5),                   # the hat's trim: the hood's lit rim
        (lambda x, y, c, h: inb(x, y) and red(h), BLACKC, 2, 4),                    # the feather: the hood's tail
        (lambda x, y, c, h: inb(x, y) and h[1] < 0.25, BLACKC, 1, 3),               # the hat itself
        (lambda x, y, c, h: red(h), WINE, 0, 4),                                    # the sash: a dull wine, not black
        (lambda x, y, c, h: gold(h), IRONR, 1, 4)], keep_dark=0)
    if view == "E":
        patch(a, 32, 35, ["o2..", "o32.", ".o32", ".o22"], {str(i): c for i, c in enumerate(BLACKC)})   # the hood's edge over the brow
        spike(a, [(49, 57), (51, 61), (55, 59)], 2.2, 1.0, STEELR)
        spike(a, [(38, 49), (34, 54), (30, 51)], 2.4, 1.0, STEELR)
        patch(a, 42, 50, LANTERN, LANTP)
    else:
        patch(a, 33, 36, ["222o", "o32o", ".o2o"], {str(i): c for i, c in enumerate(BLACKC)})
        clear(a, (10, 50, 28, 57))
        spike(a, [(29, 53), (24, 56), (20, 52)], 2.6, 1.0, STEELR)
        spike(a, [(56, 53), (60, 57), (63, 53)], 2.6, 1.0, STEELR)
        patch(a, 45, 51, LANTERN, LANTP)
    return edge(a)


def vigil_captain_ossery(view):
    a = base("stairwarden", view)
    pale = {"P": (216, 226, 250), "p": BANNER[1], "G": (226, 190, 80)}
    if view == "E":
        def back(b):
            cloth(b, [(40, 7), (52, 9), (53, 20), (51, 29), (48, 26), (46, 31), (43, 27), (41, 30)], BANNER)
            patch(b, 45, 14, EMBLEM, pale)
            spike(b, [(44, 46), (39, 5)], 1.8, 1.8, (WOODR[2], WOODR[1], WOODR[0]))
            patch(b, 37, 2, [".o.", "oGo", ".o."], pale)
        a = under(a, back)
        patch(a, 49, 36, COLDLAMP, COLDP)
    else:
        def back(b):
            cloth(b, [(46, 6), (58, 8), (59, 19), (57, 30), (54, 26), (52, 32), (49, 27), (47, 31)], BANNER)
            patch(b, 51, 14, EMBLEM, pale)
            spike(b, [(47, 46), (45, 4)], 1.8, 1.8, (WOODR[2], WOODR[1], WOODR[0]))
            patch(b, 43, 1, [".o.", "oGo", ".o."], pale)
        a = under(a, back)
        patch(a, 51, 41, COLDLAMP, COLDP)
    return edge(a)


SHEAF = ["..oooooo.", ".oWWWWWWo", "oWlllWWwo", "oWWWWllwo", "oWllWWWwo", "oWWWlllo.", ".owwwwo..", "..oooo..."]
LEAF = ["..oooo.", ".oWWWWo", "oWWllWo", "oWllWwo", "oWWWwo.", "owwwo..", ".ooo..."]
LEAF2 = [".oooo..", "oWWWWo.", "oWllWWo", "owWWllo", ".owWWwo", "..owwo.", "...oo.."]
HANDP = {"F": (226, 176, 144), "f": (170, 116, 90)}
SINGE = ["kk.", "krk", ".kk"]
SINGEP = {"k": (30, 26, 24), "r": (150, 52, 20)}


def page_thief(view):
    a = base("hexer", view)
    if view == "S":
        clear(a, (14, 36, 28, 48))                                                 # no staff: his hands are for the pages
    for y, x in zip(*np.nonzero(a[..., 3])):
        h = colorsys.rgb_to_hsv(*(int(v) / 255 for v in a[y, x, :3]))
        if 80 <= h[0] * 360 <= 150 and h[1] > 0.5:
            a[y, x] = 0                                                            # the green light: drawn again as an ember
    a = retone(a, [
        (lambda x, y, c, h: 262 <= h[0] <= 334 and h[1] > 0.15, WINE, 0, 4),                        # the scarf
        (lambda x, y, c, h: 20 <= h[0] <= 50 and 0.2 < h[1] < 0.62 and h[2] > 0.4 and y < 44 and x < 36, ASH, 1, 5)],  # the hood: ash grey
        keep_dark=0)
    if view == "E":
        patch(a, 44, 28, EMBER, EMBERP)                                            # the ember at the raised fingertips
        patch(a, 26, 30, SINGE, SINGEP)                                            # the hood is singed, not lit
        patch(a, 19, 51, LEAF2, PAGEP)                                             # loose sheets trailing behind him
        patch(a, 25, 47, LEAF, PAGEP)
        patch(a, 36, 43, SHEAF, PAGEP)                                             # the stolen sheaf held to the chest
        patch(a, 42, 48, FIST, HANDP)
    else:
        patch(a, 25, 44, EMBER, EMBERP)
        patch(a, 31, 29, SINGE, SINGEP)
        patch(a, 54, 37, LEAF, PAGEP)
        patch(a, 48, 34, LEAF2, PAGEP)
        patch(a, 36, 43, SHEAF, PAGEP)
        patch(a, 42, 48, FIST, HANDP)
    return edge(a)


def shade_face(a, box, k=0.72):
    """The face under a hood: its skin a step darker."""
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            c = a[y, x]
            h = colorsys.rgb_to_hsv(*(int(v) / 255 for v in c[:3]))
            if c[3] and 10 <= h[0] * 360 <= 35 and h[2] > 0.5 and 0.2 < h[1] < 0.6:
                a[y, x, :3] = [int(v * k) for v in c[:3]]


def deadeye_sorrel(view):
    a = retone(base("crossbowman", view), [(lambda x, y, c, h: 56 <= h[0] <= 150 and h[1] > 0.15, SORREL, 0, 4)], keep_dark=0)
    brass = {"G": (240, 200, 80), "g": (160, 116, 24), "k": (10, 8, 8)}
    if view == "E":
        a = under(a, lambda b: cloth(b, [(29, 42), (38, 46), (44, 55), (45, 60), (43, 58), (41, 61), (39, 58), (37, 60), (35, 56), (32, 56), (28, 50)],
                                     SORREL[:4], fold=3, lining=True))
        shade_face(a, (32, 32, 39, 37))
        rod(a, (45, 45), (62, 45), 1.6)
        spike(a, [(54, 34), (57, 45), (54, 55)], 2.0, 1.2, STEELR)
        patch(a, 48, 42, ["Gg", "gg"], brass)
        patch(a, 34, 35, ["kkk", "kkk", "kkk"], brass)
        dots(a, [(28, 31), (29, 32), (30, 32), (31, 33), (32, 33), (33, 34), (37, 37), (38, 38)])
    else:
        a = under(a, lambda b: cloth(b, [(40, 37), (52, 42), (59, 53), (60, 60), (58, 57), (56, 61), (54, 57), (52, 60), (50, 56), (47, 53), (42, 46)],
                                     SORREL[:4], fold=3, lining=True))
        shade_face(a, (26, 37, 37, 40))
        rod(a, (40, 50), (40, 62), 1.6)
        spike(a, [(30, 58), (40, 55), (50, 58)], 2.0, 1.2, STEELR)
        patch(a, 39, 51, ["Gg", "gg"], brass)
        patch(a, 30, 38, ["kkk", "kkk"], brass)
        dots(a, [(26, 36), (27, 37), (28, 37), (29, 37), (33, 37), (34, 37), (35, 36), (36, 36)])
    return edge(a)


def dots(a, pts):
    for x, y in pts:
        if a[y, x, 3]:
            a[y, x] = (10, 8, 8, 255)


# =====================================================================================================================
FIGS = {"vault_rat": dict(title="Vault Rat", wears="rat", fn=vault_rat, idea="A: the coin biter"),
        "pen_rat": dict(title="Pen Rat", wears="rat", fn=pen_rat, idea="C: the beggar"),
        "frenzied_boar": dict(title="Frenzied Boar", wears="boar", fn=frenzied_boar, idea="B: the old king"),
        "undermother": dict(title="The Undermother", wears="mole", fn=undermother, idea="A: the digger"),
        "duskfang": dict(title="Duskfang", wears="moonhowl", fn=duskfang, idea="A: the bristling leader"),
        "gloamthorn": dict(title="Gloamthorn", wears="blackthorn", fn=gloamthorn, idea="A: heavy with seed pods"),
        "old_siltjaw": dict(title="Old Siltjaw", wears="mossback", fn=old_siltjaw, idea="A: the reed-back"),
        "dimming_prism": dict(title="The Dimming Prism", wears="prism_shardling", fn=dimming_prism, idea="A: gone dark", open=True),
        "grey_foreman": dict(title="The Grey Foreman", wears="granite_warden", fn=grey_foreman, idea="A: the maul")}
FIGS.update({
    "lanternless_kett": dict(title="Lanternless Kett", wears="captain", fn=lanternless_kett, idea="A: the ambusher"),
    "vigil_captain_ossery": dict(title="Vigil-Captain Ossery", wears="stairwarden", fn=vigil_captain_ossery, idea="A: the standard"),
    "page_thief": dict(title="The Page-Thief", wears="hexer", fn=page_thief, idea="A: the fumbler"),
    "deadeye_sorrel": dict(title="Deadeye Sorrel", wears="crossbowman", fn=deadeye_sorrel, idea="A: the long shot")})
SHEET2 = ["gloamthorn", "old_siltjaw", "dimming_prism", "grey_foreman"]
SHEET3 = ["lanternless_kett", "vigil_captain_ossery", "page_thief", "deadeye_sorrel"]
ORDER = ["pen_rat", "vault_rat", "frenzied_boar", "undermother", "duskfang"]


def build(name):
    f = FIGS[name]
    out = {}
    for v in "ES":
        from pl4_finish import tidy
        img = f["fn"](v)
        note = "left open (floating shards)"
        if not f.get("open"):
            img, note = tidy(img, keep_spurs=True)             # specks of background shut inside are closed with line
        print(f"  {name} {v}: {note}")
        sp, ho = faults(img)
        print(f"  {name} {v}: lone pixels {sp or 'none'}; shut-in background {ho or 'none'}")
        Image.fromarray(img).save(OUT / "frames" / f"{name}_{v}.png")
        ys, xs = np.nonzero(img[..., 3])
        gridview(Image.fromarray(img), 14, (max(0, xs.min() - 2), max(0, ys.min() - 2), min(64, xs.max() + 3), min(64, ys.max() + 3))) \
            .save(OUT / "work" / f"{name}_{v}_grid.png")
        out[v] = img
    return out


def project(name, frames):
    """The studio project: the body as it stands in the look worn today (where a pixel is unchanged) and the new work."""
    import studio
    d = studio.STUDIO / f"pl4c_{name}"
    if (d / "locks").exists():
        print(f"  {name}: its studio project is locked, left as it is")
        return
    if d.exists():
        shutil.rmtree(d)
    pr = studio.new_project(f"pl4c_{name}", 64, ("E", "S"), False)
    for z, layer in enumerate(("body", "outline")):
        pr.data["layers"].append({"name": layer, "tag": layer, "pivot": None, "z": z, "locked": False})
    for v in "ES":
        img = frames[v]
        dark = (img[..., :3] == LINE).all(axis=2) & (img[..., 3] > 0)
        for layer, m in (("body", ~dark), ("outline", dark)):
            lay = np.zeros_like(img)
            lay[m] = img[m]
            pr.save_image(v, layer, lay)
    pr.save()
    for v in "ES":
        assert (studio.compose(pr, v, 0) == frames[v]).all(), (name, v)


def font(size):
    for n in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(built, out="cousins_five_finished.png", title="PL4, sheet 1's five cousins: one direction each, finished standing frames (east, south)"):
    """One sheet for the lead: each creature's look today beside its new east and south frames, 4x and game size."""
    if not built:
        return
    Z, RH = 4, 64 * 4 + 44
    W = 20 + 2 * 64 * Z + 30 + 2 * 64 * Z + 30 + 170
    im = Image.new("RGBA", (W, 40 + RH * len(built)), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), title, fill=(0, 0, 0), font=font(18))
    for i, (name, fr) in enumerate(built.items()):
        y0 = 40 + i * RH
        f = FIGS[name]
        d.text((16, y0), f"{f['title']} ({f['idea']})", fill=(0, 0, 0), font=font(17))
        d.text((20, y0 + 24), f"today: our {f['wears']} (east, south)", fill=(40, 40, 40), font=font(12))
        x1 = 20 + 2 * 64 * Z + 30
        d.text((x1, y0 + 24), "new (east, south), 4x", fill=(40, 40, 40), font=font(12))
        for k, v in enumerate("ES"):
            im.alpha_composite(Image.fromarray(base(f["wears"], v)).resize((256, 256), Image.Resampling.NEAREST), (20 + k * 256, y0 + 40))
            im.alpha_composite(Image.fromarray(fr[v]).resize((256, 256), Image.Resampling.NEAREST), (x1 + k * 256, y0 + 40))
        x2 = x1 + 2 * 64 * Z + 30
        d.text((x2, y0 + 24), "game size: today, new", fill=(40, 40, 40), font=font(12))
        for k, v in enumerate("ES"):
            im.alpha_composite(Image.fromarray(base(f["wears"], v)), (x2 + k * 70, y0 + 50))
            im.alpha_composite(Image.fromarray(fr[v]), (x2 + k * 70, y0 + 130))
        d.line([(10, y0 + RH - 6), (W - 10, y0 + RH - 6)], fill=(110, 110, 110))
    im.convert("RGB").save(OUT / out)
    print(f"wrote {OUT / out}")


def check(built):
    """The construction study, each new look beside the look it wears today (text and pictures under .local/)."""
    import contextlib
    import functools
    import io
    import construct as C
    looks = OUT / "looks"
    for n, fr in built.items():
        for who, get in ((n, lambda v: fr[v]), (FIGS[n]["wears"], lambda v: base(FIGS[n]["wears"], v))):
            d = looks / "art" / "output" / who / "frames"
            d.mkdir(parents=True, exist_ok=True)
            for v, w in (("E", "W"), ("S", "N")):               # the study wants four views: only east and south are
                Image.fromarray(get(v)).save(d / f"{v}_0.png")     # drawn, so each stands in for its opposite on
                Image.fromarray(get(v)).save(d / f"{w}_0.png")     # both sides; read the east and south lines only
    C.ours_look = functools.partial(C.ours_look, root=looks)
    (OUT / "checks").mkdir(exist_ok=True)
    for n in built:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                C.main(["compare", f"ours:{n}", f"ours:{FIGS[n]['wears']}", "--out-dir", str(OUT / "checks" / n)])
        except SystemExit as e:
            buf.write(f"\n(exit {e.code})\n")
        except Exception as e:
            buf.write(f"\nCOULD NOT RUN: {type(e).__name__}: {e}\n")
        (OUT / "checks" / f"{n}_compare.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"--- compare {n}: {len(buf.getvalue())} characters")


if __name__ == "__main__":
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    (OUT / "work").mkdir(parents=True, exist_ok=True)
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or [n for n in ORDER + SHEET2 + SHEET3 if n in FIGS]
    built = {n: build(n) for n in want}
    if "--project" in sys.argv:
        for n, fr in built.items():
            project(n, fr)
    sheet({n: f for n, f in built.items() if n in ORDER})
    sheet({n: f for n, f in built.items() if n in SHEET2}, "cousins_dusk_four_finished.png",
          "PL4, sheet 2's four cousins (the Dusk bosses): one direction each, finished standing frames (east, south)")
    sheet({n: f for n, f in built.items() if n in SHEET3}, "cousins_people_four_finished.png",
          "PL4, sheet 3's four cousins (the people): one direction each, finished standing frames (east, south)")
    if "--check" in sys.argv:
        check(built)
