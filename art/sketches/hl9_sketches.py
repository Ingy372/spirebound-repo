#!/usr/bin/env python3
"""HL9: three rough sketch directions (A, B, C) for each Floor 2 creature that has no look of its own yet.

  python art/sketches/hl9_sketches.py              # every sheet -> .local/review/hl9/sketch/
  python art/sketches/hl9_sketches.py aurochs      # one creature

Sketch stage only (CLAUDE.md "Sketch first", art/JAY_SAID.md "The order of work"): shape, colour and idea, south and
east at 3x and at game size, on plain grey. Jay picks one direction per creature through the lead; only the pick is
finished (key standing frame by a Fable session), and nothing here is installed.

How (the rules of 2026-12-20/21): a four-legged creature is built on a Tibia base's own frames as a new animal, not a
recolour, and drawn the way Tibia draws that view. So each sketch starts from the base's east standing frame: the base
is recoloured into our ramps by its own light, the parts our animal does not have are cut away, and the new parts
(heads, horns, crowns, crests, fleece) are blocked in by hand on top. South is the east sketch turned about the
diagonal, as the base's own south is (checked with `construct.py poses`). The two humanoids are sketched on our own
approved class bodies instead (Vanguard, Ranger), both views from their own frames.

Every sheet holds Tibia pixels, so it stays under .local/ and is never committed. Two sheets per creature:
  <name>_sketches.png   the three directions, east and south, 3x and 1x, each with its idea in a line
  <name>_lead.png       the same with the Tibia base and the camera block underlay beside them, for the lead
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import construct as C  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "sketch"
GREY = (128, 128, 128, 255)
INK = (20, 20, 20, 255)
LINE = (24, 16, 12)
SS = 4


# ------------------------------------------------------------------ colour
def ramp(dark, mid, light, n=8):
    pts = [np.array(dark, float), np.array(mid, float), np.array(light, float)]
    out = []
    for i in range(n):
        t = i / (n - 1) * 2
        a, b = (pts[0], pts[1]) if t <= 1 else (pts[1], pts[2])
        f = t if t <= 1 else t - 1
        out.append(tuple(int(v) for v in a * (1 - f) + b * f))
    return out


def hsv(rgb):
    return colorsys.rgb_to_hsv(*(np.array(rgb[:3]) / 255.0))


def lum(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def recolour(img, classes, keep_dark=40):
    """classes: [(name, test(rgb)->bool, ramp)]; each class's pixels mapped by their own light onto its ramp."""
    a = img.copy()
    op = a[..., 3] > 0
    ys, xs = np.nonzero(op)
    groups = {}
    for y, x in zip(ys, xs):
        p = tuple(int(v) for v in a[y, x, :3])
        if lum(p) < keep_dark:
            a[y, x, :3] = LINE
            continue
        for name, test, rmp in classes:
            if test(p):
                groups.setdefault(name, (rmp, []))[1].append((y, x, lum(p)))
                break
    for name, (rmp, px) in groups.items():
        ls = np.array([l for _, _, l in px])
        lo, hi = np.percentile(ls, 3), np.percentile(ls, 97)
        for y, x, l in px:
            t = min(max((l - lo) / max(hi - lo, 1), 0), 1)
            a[y, x, :3] = rmp[min(len(rmp) - 1, 1 + int(t * (len(rmp) - 1.01)))]
    return a


# ------------------------------------------------------------------ shapes on the 64 px grid
def mask(draw):
    im = Image.new("L", (64 * SS, 64 * SS), 0)
    draw(ImageDraw.Draw(im), SS)
    return np.asarray(im, np.float32).reshape(64, SS, 64, SS).mean(axis=(1, 3)) / 255.0 >= 0.5


def poly(pts):
    return mask(lambda d, s: d.polygon([(x * s, y * s) for x, y in pts], fill=255))


def ell(cx, cy, rx, ry):
    return mask(lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255))


def stroke(pts, w0, w1=None):
    """A tapering thick line (horns, tails): width w0 at the first point to w1 at the last."""
    w1 = w0 if w1 is None else w1

    def dr(d, s):
        n = len(pts) - 1
        for i in range(n):
            w = (w0 + (w1 - w0) * i / n) * s
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            d.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], fill=255, width=max(1, int(w)))
            d.ellipse([x1 * s - w / 2, y1 * s - w / 2, x1 * s + w / 2, y1 * s + w / 2], fill=255)
    return mask(dr)


def curve(p0, c, p1, n=12):
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]


def paint(a, m, rmp, edge=True):
    """Fill a new part: lit from the upper left, darker to the lower right, a dark seam where it overlaps the base."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return a
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    inner = ndimage.binary_erosion(m)
    for y, x in zip(ys, xs):
        t = 1 - (0.65 * (y - y0) / max(y1 - y0, 1) + 0.35 * (x - x0) / max(x1 - x0, 1))
        k = 1 + int(t * (len(rmp) - 2.01))
        if edge and not inner[y, x]:
            k = max(0, k - 2) if (y + 1 < 64 and not m[y + 1, x]) or (x + 1 < 64 and not m[y, x + 1]) else k
        a[y, x, :3] = rmp[k]
        a[y, x, 3] = 255
    return a


def erase(a, m):
    a[m] = 0
    return a


def outline(a):
    op = a[..., 3] > 0
    edge = op & ~ndimage.binary_erosion(op)
    for y, x in zip(*np.nonzero(edge)):
        if lum(a[y, x, :3]) > 60:
            a[y, x, :3] = LINE
    # lone pixels hanging off the outline go
    lab, n = ndimage.label(op, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        for k, sz in enumerate(sizes, 1):
            if sz < 4:
                a[lab == k] = 0
    return a


def south(east):
    return east.transpose(1, 0, 2).copy()


# ------------------------------------------------------------------ the creatures
def base_e(look):
    return C.load_look(f"tibia:{look}").frames["E"][0].copy()


def is_pale(p):
    h, s, v = hsv(p)
    return s < 0.22 and v > 0.62


ANY = lambda p: True  # noqa: E731


def aurochs():
    """Raid boss on Tibia's Mammoth (one pose in every direction): its shaggy humped body kept, trunk and tusks cut
    away, a bull's head with horns and a crown drawn on in their place."""
    b = base_e(199)
    head_cut = poly([(50, 18), (64, 18), (64, 56), (48, 56), (50, 44)])

    def head(a, coat_d, horn, horn_pts, crown, eye=(255, 60, 30)):
        erase(a, head_cut & ~ell(44, 38, 6, 9))
        skull = poly([(44, 28), (51, 27), (56, 31), (59, 38), (60, 45), (57, 50), (52, 50), (48, 45), (45, 38)])
        paint(a, skull, coat_d)
        paint(a, ell(56.5, 47, 3.2, 2.6), ramp((60, 40, 34), (140, 110, 96), (214, 192, 170)))   # pale muzzle
        a[47, 57, :3] = LINE
        for pts, w0, w1 in horn_pts:
            paint(a, stroke(pts, w0, w1), horn)
        if crown:
            crown(a)
        a[36, 52, :3], a[36, 53, :3] = eye, (255, 220, 160)
        return a

    gold = ramp((90, 52, 8), (214, 160, 40), (255, 244, 170))
    ivory = ramp((96, 80, 56), (214, 200, 168), (255, 252, 236))
    black_h = ramp((14, 12, 12), (70, 64, 62), (168, 160, 150))
    bone = ramp((90, 82, 70), (196, 188, 170), (250, 246, 234))

    # A: the Gilded Crown: dark umber shag, ivory horns sweeping forward, a gold crown ring at the poll
    a = recolour(b, [("coat", ANY, ramp((30, 18, 10), (96, 60, 34), (186, 140, 92)))])

    def crown_a(a):
        paint(a, poly([(45, 27), (52, 26), (52, 29), (45, 30)]), gold)
        for x in (45.5, 48.5, 51.5):
            paint(a, poly([(x - 1, 27), (x, 23), (x + 1, 27)]), gold)
    A = head(a, ramp((16, 10, 6), (64, 40, 24), (140, 100, 66)), ivory,
             [(curve((46, 29), (40, 18), (50, 14)), 3.6, 1.2), (curve((52, 30), (60, 24), (61, 18)), 3.0, 1.0)], crown_a)

    # B: the Steppe King: ash-grey coat with a pale saddle, black head, wide upswept horns, a ridge of bone spikes
    a = recolour(b, [("coat", ANY, ramp((34, 34, 36), (112, 110, 106), (214, 210, 198)))])
    paint(a, ell(26, 22, 16, 4.5) & (a[..., 3] > 0), ramp((120, 116, 104), (196, 190, 172), (244, 240, 226)), edge=False)

    def crown_b(a):
        for x in range(12, 44, 6):
            paint(a, poly([(x - 1.5, 21), (x, 13 + (x % 12 == 0) * 2), (x + 1.5, 21)]), bone)
    B = head(a, ramp((10, 10, 12), (44, 42, 44), (110, 106, 104)), black_h,
             [(curve((46, 29), (34, 22), (38, 10)), 4.2, 1.2), (curve((52, 30), (62, 26), (62, 14)), 3.4, 1.0)], crown_b,
             eye=(255, 210, 60))

    # C: the Ember Ox: red-brown coat, a cream mane along the hump, black horns with gold tips and brass bell rings
    a = recolour(b, [("coat", ANY, ramp((40, 12, 6), (130, 52, 26), (220, 130, 80)))])
    paint(a, poly([(8, 24), (16, 17), (30, 15), (42, 18), (46, 25), (34, 23), (20, 23), (10, 28)]),
          ramp((120, 96, 64), (214, 190, 140), (255, 244, 210)), edge=False)

    def crown_c(a):
        for cx, cy in ((44, 20), (58, 25)):
            paint(a, ell(cx, cy, 1.8, 1.8), gold)
        paint(a, ell(51, 52, 2.2, 2.4), gold)               # the herd bell under the jaw
    C_ = head(a, ramp((24, 8, 4), (90, 32, 16), (170, 90, 56)), black_h,
              [(curve((46, 29), (38, 24), (42, 15)), 3.8, 1.4), (curve((52, 30), (60, 28), (60, 20)), 3.0, 1.2)], crown_c)
    for s in (A, C_):
        pass
    return dict(name="crowned_aurochs", title="Crowned Aurochs (Floor 2 raid boss)", base=199, block="crowned_aurochs",
                sketches=[(A, "A  Gilded Crown: dark umber shag, ivory horns swept forward, a gold crown ring"),
                          (B, "B  Steppe King: ash-grey with a pale saddle, black head, wide horns, bone spikes"),
                          (C_, "C  Ember Ox: red-brown, cream mane on the hump, gold-tipped horns, herd bell")])


def wyrmling():
    """The Mesa Wyrmling on Tibia's Dragon Hatchling (east and west are different poses: fit each to its own frame)."""
    b = base_e(271)
    wing = lambda p: False  # noqa: E731
    yy, xx = np.mgrid[0:64, 0:64]
    wings = (xx < 37) & (yy < 41) | (xx < 34) & (yy >= 41) & (yy < 56)

    def body(rmp_body, rmp_wing, eye):
        a = b.copy()
        tmp = recolour(a, [("x", ANY, rmp_body)])
        tw = recolour(a, [("x", ANY, rmp_wing)])
        tmp[wings & (a[..., 3] > 0)] = tw[wings & (a[..., 3] > 0)]
        for y, x in zip(*np.nonzero(a[..., 3] > 0)):
            r, g, bb = a[y, x, :3]
            if r > 200 and g > 120 and bb < 80:
                tmp[y, x, :3] = eye
        return tmp
    A = body(ramp((60, 34, 10), (196, 140, 54), (252, 222, 140)), ramp((80, 20, 12), (176, 64, 34), (240, 140, 96)),
             (255, 250, 200))
    paint(A, ell(46, 44, 3, 2), ramp((150, 120, 80), (230, 210, 160), (255, 248, 220)), edge=False)      # pale belly
    B = body(ramp((70, 52, 28), (200, 170, 110), (250, 236, 190)), ramp((60, 44, 30), (150, 120, 80), (220, 196, 150)),
             (255, 90, 40))
    for x0 in (40, 44, 48, 52):
        B[(xx >= x0) & (xx < x0 + 1) & (B[..., 3] > 0) & (yy > 34), :3] = (82, 54, 28)                    # dark bands
    paint(B, poly([(41, 31), (43, 26), (45, 30), (47, 25), (49, 30), (51, 27), (52, 32)]),
          ramp((110, 100, 84), (220, 212, 190), (255, 252, 240)))                                          # bone crest
    C_ = body(ramp((60, 22, 12), (176, 82, 48), (240, 160, 110)), ramp((14, 60, 66), (40, 150, 150), (150, 230, 220)),
              (255, 240, 120))
    paint(C_, stroke(curve((53, 36), (57, 32), (58, 29)), 2.2, 0.8), ramp((90, 80, 66), (210, 200, 180), (255, 252, 240)))
    return dict(name="mesa_wyrmling", title="Mesa Wyrmling (Floor 2, the Bone Mesa)", base=271, block="mesa_wyrmling",
                sketches=[(outline(A), "A  Sand Gold: ochre scales, rust-red wings, pale belly"),
                          (outline(B), "B  Banded Mesa: pale ochre with dark bands, a bone crest, red eyes"),
                          (outline(C_), "C  Red Rock: terracotta with turquoise wings and a snout horn")])


def sunscale():
    """Sunscale, the golden wyrmling that glides over the far grounds, on Tibia's Wyvern (a flier)."""
    b = base_e(239)
    def g(rmp, accent):
        a = recolour(b, [("x", ANY, rmp)])
        for y, x in zip(*np.nonzero(b[..., 3] > 0)):
            r, gg, bb = b[y, x, :3]
            if gg > 150 and r < 120:
                a[y, x, :3] = accent
        return a
    gold = ramp((86, 50, 6), (220, 166, 40), (255, 246, 176))
    A = g(gold, (255, 250, 210))
    paint(A, stroke([(30, 33), (24, 44), (27, 50)], 1.4, 1.0), ramp((200, 160, 60), (255, 230, 120), (255, 255, 230)), edge=False)
    B = g(ramp((120, 98, 60), (236, 222, 180), (255, 255, 244)), (255, 160, 40))
    paint(B, ell(44, 26, 5, 4) & ~(b[..., 3] > 0), ramp((150, 80, 10), (240, 160, 40), (255, 230, 150)))   # sun-disc frill
    C_ = g(ramp((60, 28, 4), (190, 110, 20), (250, 200, 100)), (255, 80, 30))
    for y in range(26, 58, 4):
        C_[(np.arange(64)[:, None] == y).repeat(64, 1) & (C_[..., 3] > 0)] = (*(70, 40, 10), 255)            # black-gold bars
    return dict(name="sunscale", title="Sunscale (Floor 2 roaming boss)", base=239, block="mesa_wyrmling",
                sketches=[(outline(A), "A  Gold Leaf: gold all over, wings like beaten gold with bright edges"),
                          (outline(B), "B  White Sun: white-gold with an amber sun-disc frill behind the head"),
                          (outline(C_), "C  Amber Tiger: deep amber with black-gold bars, flame-red tips")])


def wether():
    """The Fell Wether (herd animal) on Tibia's Sheep (one pose in every direction), with curled horns."""
    b = base_e(14)
    fleece = lambda p: is_pale(p) or lum(p) > 150  # noqa: E731

    def w(rf, rface, rhorn, extra=None):
        a = recolour(b, [("fleece", fleece, rf), ("face", ANY, rface)])
        paint(a, stroke(curve((53, 44), (58, 41), (58, 47)) + curve((58, 47), (57, 50), (54, 49))[1:], 2.4, 1.2), rhorn)
        if extra:
            extra(a)
        return outline(a)
    cream = ramp((100, 90, 72), (210, 200, 176), (252, 248, 236))
    A = w(ramp((54, 48, 42), (140, 126, 110), (214, 204, 188)), ramp((14, 12, 12), (50, 42, 38), (110, 96, 86)), cream)
    B = w(cream, ramp((8, 8, 8), (34, 30, 30), (86, 80, 78)), ramp((30, 24, 20), (90, 76, 62), (170, 150, 128)))

    def shag(a):
        paint(a, poly([(33, 52), (50, 52), (49, 57), (46, 55), (43, 58), (40, 55), (37, 58), (34, 55)]),
              ramp((90, 66, 36), (180, 146, 96), (236, 214, 170)), edge=False)
        paint(a, ell(51, 51, 1.6, 1.8), ramp((90, 52, 8), (214, 160, 40), (255, 244, 170)))                 # little bell
    C_ = w(ramp((90, 66, 36), (180, 146, 96), (236, 214, 170)), ramp((40, 26, 14), (100, 70, 44), (170, 130, 90)), cream,
           shag)
    return dict(name="fell_wether", title="Fell Wether (Floor 2 herd animal)", base=14, block="fell_wether",
                sketches=[(A, "A  Hill Grey: grey-brown fleece, dark face, cream curled horns"),
                          (B, "B  Blackface: cream fleece, black face and legs, dark horns"),
                          (C_, "C  Dun Shag: long dun fleece with a ragged fringe and a small bell")])


def humanoid(src, name, title, ideas):
    """A Floor 2 humanoid on our own approved class body (both views from its own frames): recoloured, with horns."""
    out = []
    for kind, (cloth, trim, metal, horn, cap) in ideas:
        views = []
        for v in ("E", "S"):
            a = np.asarray(Image.open(ROOT / "art" / "output" / src / "frames" / f"{v}_0.png").convert("RGBA")).copy()
            blue = lambda p: hsv(p)[1] > 0.3 and 0.5 < hsv(p)[0] < 0.75 or (src == "ranger" and 0.2 < hsv(p)[0] < 0.45 and hsv(p)[1] > 0.3)  # noqa: E731
            gold = lambda p: 0.08 < hsv(p)[0] < 0.17 and hsv(p)[1] > 0.5 and hsv(p)[2] > 0.6  # noqa: E731
            silver = lambda p: hsv(p)[1] < 0.15 and hsv(p)[2] > 0.45  # noqa: E731
            a = recolour(a, [("cloth", blue, cloth), ("trim", gold, trim), ("metal", silver, metal)], keep_dark=30)
            ys, xs = np.nonzero(a[..., 3] > 0)
            top = ys.min()
            row = xs[ys <= top + 3]
            cx = (row.min() + row.max()) / 2
            if cap:
                paint(a, ell(cx, top + 3, 4.2, 2.6), cap)
            for side in (-1, 1):
                paint(a, stroke(curve((cx + side * 3, top + 4), (cx + side * 9, top + 3), (cx + side * 8, top - 4)), 3.4, 1.2),
                      horn)
            views.append(outline(a))
        out.append((views, kind))
    return dict(name=name, title=title, base=None, block=None, humanoid=True, sketches=out)


def hornguard():
    bronze = ramp((60, 34, 10), (170, 110, 40), (250, 210, 130))
    iron = ramp((26, 28, 32), (100, 104, 110), (200, 204, 210))
    bone = ramp((90, 82, 70), (196, 188, 170), (250, 246, 234))
    return humanoid("vanguard", "hornguard", "Hornguard (Floor 2 labyrinth garrison, on the approved Vanguard body)", [
        ("A  Bronze Horns: ox-red cloth, bronze trim and a bronze horned helm",
         (ramp((40, 10, 8), (130, 40, 28), (210, 110, 80)), bronze, bronze, bone, None)),
        ("B  Iron Herd-guard: black and bone, an iron helm with forward horns",
         (ramp((14, 14, 16), (54, 52, 56), (130, 126, 128)), bone, iron, bone, None)),
        ("C  Skull Cap: dun leathers, an aurochs-skull cap with its own horns",
         (ramp((50, 34, 18), (140, 104, 64), (216, 186, 140)), bronze, iron, bone, bone)),
    ])


def slinger():
    leather = ramp((40, 26, 14), (120, 84, 50), (200, 160, 110))
    bone = ramp((90, 82, 70), (196, 188, 170), (250, 246, 234))
    return humanoid("ranger", "hornguard_slinger", "Hornguard Slinger (Floor 2, on the approved Ranger body)", [
        ("A  Herd Slinger: ochre cloth, a horned leather cap",
         (ramp((60, 40, 10), (176, 130, 50), (240, 210, 130)), leather, leather, bone, leather)),
        ("B  Red Sash: dun cloth with a red sash, a bone-horn hood",
         (ramp((90, 20, 16), (176, 50, 36), (236, 130, 100)), bone, leather, bone, None)),
        ("C  Fur Hood: grey wool, a fur hood with two short horns",
         (ramp((40, 40, 42), (120, 118, 114), (206, 204, 198)), leather, leather, ramp((30, 24, 20), (90, 76, 62), (170, 150, 128)),
          ramp((70, 60, 50), (150, 136, 120), (220, 210, 196)))),
    ])


ALL = {"aurochs": aurochs, "wyrmling": wyrmling, "sunscale": sunscale, "wether": wether, "hornguard": hornguard,
       "slinger": slinger}


# ------------------------------------------------------------------ sheets
def cell(a, z):
    im = Image.fromarray(a.astype(np.uint8))
    bg = Image.new("RGBA", im.size, GREY)
    bg.alpha_composite(im)
    return bg.resize((im.width * z, im.height * z), Image.NEAREST)


def sheet(spec, lead):
    z = 3
    W = 64 * z
    cols = []
    if lead and spec.get("base"):
        e = base_e(spec["base"])
        cols.append(([e, south(e)], f"Tibia base {spec['base']} (local only)"))
    for s, idea in spec["sketches"]:
        cols.append(((s if spec.get("humanoid") else [s, south(s)]), idea))
    block = None
    if lead and spec.get("block"):
        p = OUT / f"block_{spec['block']}" / "block_E.png"
        if p.exists():
            block = Image.open(p).convert("RGBA")
            block = block.resize((block.width * 2, block.height * 2), Image.NEAREST)
    width = len(cols) * (2 * W + 20) + 20 + (block.width + 20 if block else 0)
    img = Image.new("RGBA", (max(width, 900), W + 64 + 60 + 40), GREY)
    d = ImageDraw.Draw(img)
    d.text((10, 6), spec["title"] + ": three rough directions, east and south, 3x and game size (sketch only)", fill=INK)
    for i, (views, idea) in enumerate(cols):
        x = 20 + i * (2 * W + 20)
        for j, v in enumerate(views):
            img.alpha_composite(cell(v, z), (x + j * W, 26))
            img.alpha_composite(cell(v, 1), (x + j * 70, 26 + W + 8))
        d.text((x, 26 + W + 76), idea, fill=INK)
    if block:
        bx = 20 + len(cols) * (2 * W + 20)
        img.alpha_composite(block, (bx, 26))
        d.text((bx, 26 + block.height + 4), "camera block underlay (horse camera)", fill=INK)
    return img


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    names = argv or list(ALL)
    for n in names:
        spec = ALL[n]()
        sheet(spec, False).save(OUT / f"{spec['name']}_sketches.png")
        sheet(spec, True).save(OUT / f"{spec['name']}_lead.png")
        print("wrote", OUT / f"{spec['name']}_sketches.png", "and _lead.png")


if __name__ == "__main__":
    main(sys.argv[1:])
