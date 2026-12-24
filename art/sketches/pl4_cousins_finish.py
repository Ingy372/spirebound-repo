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
PEN = {"1": "#33210f", "2": "#523619", "3": "#745026", "4": "#977039", "5": "#b98f52", "6": "#d8b277",
       "b": "#cdb58a", "B": "#efe1bf", "p": "#8a4a4e", "P": "#c47a80", "q": "#eaaaa8", "t": "#6a4444", "T": "#9a6868",
       "e": "#070606", "w": "#ffffff", "c": "#a86c06", "C": "#e2a81c", "Y": "#ffd648", "h": "#8a5604", "s": "#f6e08a"}
PEN = {k: H(v)[0] for k, v in PEN.items()}

PEN_RAT_E = [
    "..........o.o.............",
    ".........oPoqo.oo.........",
    ".........oPPpooo5o........",
    "........o34po5566554oo....",
    "........o34556we66555oo...",
    "........o3455666665555qPo.",
    "........o345566665555Poo..",
    ".........o345566BBoooo....",
    "........o3445s6BBpooo.....",
    ".......o344556BBqpCYCo....",
    "......o3445566BBBoCYYCo...",
    ".....o3445s566BBBpChYCo...",
    ".....o34455666BBBBoCCo....",
    "....o3445566s6BBBBBoo.....",
    "....o344556666BBBBBo......",
    "....o234455666BBBBbo......",
    "....o2344s5566BBBBbo......",
    "...o22334455566BBbbo......",
    "...o1223344555666bPPo.....",
    "oo.o112233445555oPqqPo....",
    "TTooo11223344ooo.oooo.....",
    "oTTToooooooooo............",
    ".oooo.....................",
]

PEN_RAT_S = [
    "..oo.........oo........",
    ".oPqo.......oqPo.......",
    ".oPPPo.ooo.oPPPo.......",
    "..oPP4o565o4PPo........",
    "...o45566666554o.......",
    "...o45we66we654o.......",
    "...o45566666554o.......",
    "...o44556665544o.......",
    "....o45BqPqB54o........",
    "...o34BBpPpBB43o.......",
    "..o345pCYYYCp543o......",
    "..o34BqCYhYCqB43o......",
    ".o345BBoCYCoBB543o.....",
    ".o3s5BBBoooBBB5s3o.....",
    ".o345BBBBBBBBB543o.....",
    ".o345BBBBBBBBB543o.....",
    ".o3455BBBBBBB5543o.....",
    ".o2345BBBBBBB5432o.....",
    ".o23455bBBBb55432o.....",
    ".o123455666554321o.....",
    "..oPPo3445543oPPo...oo.",
    ".oPqqPoooooooPqqPo.oTo.",
    "..oooo.......ooooToTTo.",
    "................oTTTo..",
    ".................ooo...",
]


def pen_rat(view):
    return patch(blank(), 35, 38, PEN_RAT_E, PEN) if view == "E" else patch(blank(), 36, 36, PEN_RAT_S, PEN)


# =====================================================================================================================
def ridge(img, tufts, rmp, lean=0.5, box=None):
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
                img[top - k, xl + i] = tuple(c) + (255,)
    return edge(img, box)


INDIGO = H("#0e0b22 #171233 #221b4c #2f2668 #403586 #5547a4 #6f60bf #9082d8")
DUSKC = H("#1a1c34 #272b50 #363d70 #485290 #5d6aae #7886c8 #9aa7de #c3ccf2")
MOON = H("#b9bfe6 #f2f4ff")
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
        (lambda x, y, c, h: 25 <= h[0] <= 62 and h[1] > 0.3, MOON, 0, 1),                               # the moon mark
        (lambda x, y, c, h: h[1] >= 0.25, INDIGO, 0, 6),
        (lambda x, y, c, h: True, DUSKC, 2, 7)])
    fur = (INDIGO[7], INDIGO[5], INDIGO[2])
    moon = {"M": MOON[1], "m": MOON[0]}
    if view == "E":
        ridge(a, [(27, 4), (31, 5), (35, 6), (39, 7), (43, 5)], fur, 0.5, box=(20, 20, 46, 36))
    else:
        ridge(a, [(44, 3)], fur, 0.5, box=(38, 8, 50, 18))
        stamps(a, [(44, 18, 0), (43, 21, 0), (43, 24, 0), (42, 27, 0), (42, 30, 0), (41, 33, 0)], [TUFT],
               {"L": DUSKC[6], "M": INDIGO[6], "D": LINE})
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
        stamps(a, [(35, 21, "big"), (38, 25, "small"), (36, 28, "big"), (39, 32, "small"), (37, 35, "big"), (39, 39, "small")],
               CLODS, earth)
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
FIGS = {"vault_rat": dict(title="Vault Rat", wears="rat", fn=vault_rat, idea="A: the coin biter"),
        "pen_rat": dict(title="Pen Rat", wears="rat", fn=pen_rat, idea="C: the beggar"),
        "frenzied_boar": dict(title="Frenzied Boar", wears="boar", fn=frenzied_boar, idea="B: the old king"),
        "undermother": dict(title="The Undermother", wears="mole", fn=undermother, idea="A: the digger"),
        "duskfang": dict(title="Duskfang", wears="moonhowl", fn=duskfang, idea="A: the bristling leader")}
ORDER = ["pen_rat", "vault_rat", "frenzied_boar", "undermother", "duskfang"]


def build(name):
    f = FIGS[name]
    out = {}
    for v in "ES":
        from pl4_finish import tidy
        img, note = tidy(f["fn"](v), keep_spurs=True)          # specks of background shut inside are closed with line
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


def sheet(built):
    """One sheet for the lead: each creature's look today beside its new east and south frames, 4x and game size."""
    Z, RH = 4, 64 * 4 + 44
    W = 20 + 2 * 64 * Z + 30 + 2 * 64 * Z + 30 + 170
    im = Image.new("RGBA", (W, 40 + RH * len(built)), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "PL4, sheet 1's five cousins: one direction each, finished standing frames (east, south)", fill=(0, 0, 0), font=font(18))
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
    im.convert("RGB").save(OUT / "cousins_five_finished.png")
    print(f"wrote {OUT / 'cousins_five_finished.png'}")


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
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or [n for n in ORDER if n in FIGS]
    built = {n: build(n) for n in want}
    if "--project" in sys.argv:
        for n, fr in built.items():
            project(n, fr)
    sheet(built)
    if "--check" in sys.argv:
        check(built)
