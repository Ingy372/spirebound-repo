#!/usr/bin/env python3
"""HL9 (Floor 2's six creatures still in Tibia looks): three sketches of each picked idea, south and east, drawn
through Tibia's camera with the beast kit (art/sketches/beastkit.py); the two soldiers on our own figures with the
figure kit. Sketch stage only: Jay picks through the lead, and only his pick is finished.

  python art/sketches/hl9_fable.py [name ...]      # sheets -> .local/review/hl9/fable/<name>.png (local only)

Ideas, parts and colour ramps come from the briefs (side-session notes hl9-brief-*.md). The sheets show the Tibia base
each is compared with, so they stay under .local/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beastkit as B  # noqa: E402
import figkit as F  # noqa: E402
import pl4_sketches as P  # noqa: E402
from beastkit import Beast, bez  # noqa: E402
from figkit import Fig, anything, grey, hue  # noqa: E402

P.MONSTERS.clear()
P.OUT = F.ROOT / ".local" / "review" / "hl9" / "fable"
monster, idea = P.monster, P.idea


def H(s):
    return [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in s.split()]


ASH = H("#1e1e20 #353435 #4c4b4a #64625f #7f7d78 #9e9b94 #bdb9b0 #dcd8cc")
ASH_D = H("#101012 #1d1d1e #2b2a2b #393737 #494746 #5c5957 #6f6b68 #827e7a")
SADDLE = H("#787468 #8d897b #a39e8e #b9b3a2 #cbc5b4 #d9d4c4 #e7e3d4 #f6f2e4")
BLACKH = H("#0a0a0c #141315 #1f1d1e #2a2727 #3a3534 #4e4946 #635c58 #78706a")
BONE = H("#585042 #766e5f #958d7c #b4ac99 #cbc4b1 #dbd4c3 #eae5d5 #faf6e8")
MUZZLE = H("#3c2822 #543d34 #6d5246 #856758 #9c7d6d #b19583 #c6ac99 #dcc4b0")
HOOF = H("#0a0808 #120f0e #1b1614 #231e1a #2f2823 #3d352f #4b423a #5a5046")
FLEECE = H("#3c3630 #554e45 #6f665a #897e6f #a09484 #b4aa9a #c9c0b0 #ded6c6")
FACE_T = H("#28180e #3e2919 #553a24 #6c4b30 #825e3f #987452 #ae8a65 #c4a078")
CREAM = H("#6e5e42 #8b7a5a #a99772 #c7b38a #dbc9a0 #e7d9b4 #f3e8c9 #fff8de")
RED = H("#50100c #6b1811 #862017 #a2281d #b83629 #c94c3b #da624d #ec7860")
GOLD = H("#563006 #7b500f #a06f18 #c59021 #ddac39 #e8c45f #f3dd85 #fff6ac")
SAND = H("#462c0e #6a4a1e #8f682e #b3863e #cda051 #ddb668 #eccc7f #fce296")
SAND_D = H("#281808 #3e2910 #553a18 #6c4b1f #825c2a #966e36 #aa8043 #be9250")
RUST = H("#46120a #621f10 #7f2d17 #9b3b1e #b44c2a #c8613c #dc764e #f08c60")
PALE = H("#826846 #9d855f #b8a279 #d4bf93 #e6d4a8 #eee0ba #f6eccc #fff8de")
SUNGOLD = H("#5a3406 #80560f #a77819 #ce9a23 #e6b73d #eecd68 #f6e393 #fffabe")
SUNGOLD_D = H("#321c04 #4e3008 #6b440d #875811 #a06b18 #b47e20 #c79129 #dca432")
AMBER = H("#461e04 #6e3708 #96510d #be6b11 #d88420 #e59e3a #f2b854 #ffd26e")
WHITEGOLD = H("#826c3c #a08c5b #bead7a #dccd9a #eee2b4 #f4ecc9 #f9f5de #fffff4")
BRONZE = H("#381e08 #583411 #794b1a #996223 #b57c35 #cc9a51 #e3b86c #fad688")
OXRED = H("#280806 #41100b #5a1811 #731f17 #8b2d21 #a3412f #ba543d #d2684c")
IRON = H("#16181c #2b2d32 #404349 #555960 #6e727a #8a8e96 #a7abb3 #c4c8d0")
WOOD = H("#24160a #382412 #4c321b #5f4023 #73502e #85603a #977147 #aa8254")
LEATHER = H("#22140a #372313 #4d321c #634225 #795432 #906942 #a77e53 #be9464")
SKIN = H("#502c1c #6b412c #86563c #a26b4c #b8805d #c99470 #daa983 #ecbe96")

CAM = dict(elevation=48, azimuth=12, shear=-0.2)


# =====================================================================================================================
# 1. Crowned Aurochs (raid boss): the Steppe King
monster("crowned_aurochs", title="Crowned Aurochs (Floor 2 raid boss)",
        where="The picked idea, the Steppe King: ash grey, a low black head, wide horns, bone spikes, a crown of bone tines. "
              "Three ways to wear the crown.",
        now=15, alikes=[(199, "Mammoth (base)"), (523, "Water Buffalo")], ours="horn_brute",
        pick="A. The crown reads as a crown from both sides and the wide horns stay the widest thing on the screen; "
             "B is the wilder animal if a crown of tines looks too tidy.")


def aurochs(horns="wide", crown="tines", spikes=4, mask=False, mane=False, scale=1.0):
    b = Beast(scale=scale, **CAM)
    sh = B.strands(1.0, width=1.2, length=7)
    sad = [(lambda Q: (Q[:, 0] > -5) & (Q[:, 0] < 4) & (Q[:, 2] > 20), SADDLE)]
    for x, y, rmp in ((13, -7, ASH_D), (-12, -7, ASH_D), (13, 7, ASH), (-12, 7, ASH)):
        g = f"leg{x}{y}"
        b.limb([(x, y, 19), (x + 1.5, y, 10), (x, y, 3)], (4.8, 3.0), rmp, grp=g, tex=sh, hi=5)
        b.limb([(x + 0.3, y, 2.4), (x + 1.8, y, 1.6)], 3.1, HOOF, grp=g, hi=4)
    b.limb([(-17, 0, 26), (-21, 0, 18), (-21, 0, 10)], (1.6, 1.0), ASH_D, grp="tail")
    b.ball((-21, 0, 8), 2.4, BLACKH, grp="tail")
    b.ell((-9, 0, 23), (10.5, 9.5, 10), ASH, grp="rump", tex=sh, lo=0, hi=6)
    b.ell((1, 0, 25), (14, 10.5, 11), ASH, grp="body", tex=sh, paint=sad, lo=0, hi=7)
    b.ell((8, 0, 32), (9.5, 9.5, 12), ASH, grp="body", tex=sh, paint=sad, lo=0, hi=7)
    ridge = [(-13, 33, 5), (-7, 35, 6), (-1, 37.5, 8), (4, 41.5, 11), (8, 43.5, 14), (12, 41.5, 10)][6 - spikes:]
    for x, z, h in ridge:
        b.limb([(x, 0, z - 3), (x - 1.5, 0, z + h)], (2.1, 0.4), BONE, grp=f"spike{x}", lo=3, hi=7)
    b.ell((14, 0, 26), (5.5, 10.5, 12.5), SADDLE if mane else BLACKH, grp="mane", tex=sh, lo=1, hi=6)
    b.ell((21, 0, 20), (8.5, 7, 7.5), BLACKH, pitch=-35, grp="head", hi=6, tex=sh)
    b.ell((28, 0, 13), (5.6, 4.7, 4.3), BLACKH, pitch=-35, grp="head", hi=6)
    b.ell((31.5, 0, 9.5), (2.8, 3.5, 2.9), MUZZLE, grp="head", lo=2, hi=6)
    b.limb([(23, 0, 11), (22, 0, 2.5)], (2.9, 0.8), BLACKH, grp="beard", hi=5, tex=sh)
    if mask:
        b.ell((25.5, 0, 18.5), (7, 4.9, 3.8), BONE, pitch=-35, grp="mask", lo=3, hi=7)
    for s in (1, -1):
        if horns == "wide":
            c = [(19, s * 5, 23), (10, s * 17, 21), (12, s * 28, 24), (27, s * 28, 36)]
        elif horns == "lyre":
            c = [(20, s * 5, 25), (21, s * 22, 25), (24, s * 22, 44), (20, s * 6, 52)]
        else:
            c = [(20, s * 5, 25), (21, s * 16, 21), (31, s * 18, 21), (38, s * 10, 29)]
        pts = bez(c, 16)
        b.limb(pts, (3.0, 0.5), BONE, grp=f"horn{s}", lo=2, hi=7)
        if horns == "lyre":
            for k in (6, 9, 12):
                q = pts[k]
                b.limb([q, q + (-3.5, s * 3.0, 6)], (1.3, 0.3), BONE, grp=f"horn{s}", lo=3, hi=7)
    if crown == "tines":
        for y, h in ((-5.5, 14), (-1.8, 21), (1.8, 21), (5.5, 14)):
            b.limb([(25.5, y, 22), (25.5, y * 1.35, 25 + h)], (2.5, 0.5), BONE, grp=f"crown{y}", lo=3, hi=7)
    elif crown == "fan":
        for a in (-65, -39, -13, 13, 39, 65):
            h = 18 - abs(a) / 8
            b.limb([(24, 0, 23), (22, math.sin(math.radians(a)) * h, 23 + math.cos(math.radians(a)) * h)], (1.8, 0.4),
                   BONE, grp=f"crown{a}", lo=3, hi=7)
    b.dot((26.5, 5.0, 18.5), (255, 210, 60))
    b.dot((27.2, 4.8, 18.1), (255, 210, 60))
    return b


@idea("crowned_aurochs", "A", "The crown of tines: four bone tines stand between the horn roots, the middle pair tallest; horns "
      "spread wider than the body is deep; four spikes on the hump, a pale saddle")
def _():
    return aurochs(scale=0.9)


@idea("crowned_aurochs", "B", "The horns are the crown: lyre horns sweep up and close over the head, each with three tines; a "
      "pale mane round the neck; spikes all down the spine")
def _():
    return aurochs(horns="lyre", crown=None, spikes=6, mane=True)


@idea("crowned_aurochs", "C", "The bone mask: a plate of bone over the black face with a fan of six tines rising from it; "
      "horns hook forward to charge; three spikes")
def _():
    return aurochs(horns="forward", crown="fan", spikes=3, mask=True, scale=0.93)


# =====================================================================================================================
# 2. Fell Wether (herd animal): the bell ram
monster("fell_wether", title="Fell Wether (Floor 2 herd animal)",
        where="The picked idea, the bell ram: stocky, deep curly grey fleece, a tan face, cream horns that read at game "
              "size, a red collar and gold bell. Three horns and three fleeces.",
        now=607, alikes=[(14, "Sheep (base)")], ours="grazer",
        pick="A. The curled horns read at game size and the bell shows; C is the one to take if the herd should look "
             "wilder than a farm animal.")


def wether(horns="spiral", fleece="deep"):
    b = Beast(**CAM)
    skirt = fleece == "ground"
    for x, y, far in ((6.5, -4.2, 1), (-6.5, -4.2, 1), (6.5, 4.2, 0), (-6.5, 4.2, 0)):
        g = f"leg{x}{y}"
        b.limb([(x, y, 11), (x + 0.4, y, 2)], (2.1, 1.4), FACE_T, grp=g, lo=1, hi=4 if far else 6)
        b.ball((x + 0.7, y, 1.3), 1.7, HOOF, grp=g, hi=4)
    if fleece == "mantle":
        b.ell((-5, 0, 14.5), (8, 6.6, 6.3), FACE_T, grp="hind", lo=1, hi=6)
        b.limb([(-12.5, 0, 16), (-14.5, 0, 13)], (1.4, 0.8), FACE_T, grp="hind")
    cx, rx = (3.5, 8) if fleece == "mantle" else (0, 11.5)
    cz, rz = (11.5, 10) if skirt else (15, 7.6)
    b.ell((cx, 0, cz), (rx, 7.8, rz), FLEECE, grp="fleece", lo=0, hi=4)
    n = 0
    for i in range(140):                                  # the curls: clumps over the fleece, each lit on its own
        h1, h2, h3 = (float(B._hash(i * 7 + k)) for k in (1, 2, 3))
        th, ph = h1 * 2 * math.pi, (h2 * 1.5 - (0.75 if skirt else 0.45)) * math.pi / 2
        px, py, pz = cx + rx * math.cos(ph) * math.cos(th), 7.8 * math.cos(ph) * math.sin(th), cz + rz * math.sin(ph)
        if pz < (1.5 if skirt else 9):
            continue
        n += 1
        b.ball((px * 0.97, py * 0.97, pz), 2.3 + h3 * 1.0, FLEECE, grp=f"curl{i % 5}", lo=2, hi=7)
    b.limb([(10, 0, 16), (14, 0, 17)], 3.6, FACE_T, grp="head", lo=1, hi=5)
    b.ell((16, 0, 17), (5.6, 3.9, 4.1), FACE_T, pitch=-32, grp="head", lo=1, hi=6)
    b.ell((20.3, 0, 13.6), (3.1, 2.6, 2.6), FACE_T, pitch=-32, grp="head", lo=2, hi=7)
    if skirt:
        b.limb([(18.5, 0, 12), (18, 0, 4)], (1.9, 0.5), FLEECE, grp="beard", lo=2, hi=6)
    ring = [(9.3, 6.0 * math.cos(math.radians(a)), 15.5 + 6.0 * math.sin(math.radians(a))) for a in range(0, 361, 20)]
    b.limb(ring, 1.3, RED, grp="collar", lo=3, hi=7)
    b.ball((10.2, 3.5, 8.4), 2.3, GOLD, grp="bell", lo=4, hi=7)
    rdg = B.bands((0.7, 0.2, 0.7), 2.4, 1.2, 0.34)
    for s in (1, -1):
        if horns == "spiral":
            pts = []
            for k in range(25):
                t = k / 24
                a = math.radians(55 + 390 * t)
                rho = 7.2 - 3.2 * t
                pts.append((13.5 + rho * math.cos(a), s * (4.6 + 4.0 * t), 18 + rho * math.sin(a)))
            b.limb(pts, (2.1, 0.8), CREAM, grp=f"horn{s}", lo=3, hi=7)
        elif horns == "wide":
            pts = []
            for k in range(29):
                t = k / 28
                a = math.radians(90 + 540 * t)
                rho = 3.6 - 1.6 * t
                pts.append((14 + rho * math.cos(a), s * (3.6 + 13 * t), 20 + rho * math.sin(a)))
            b.limb(pts, (1.9, 0.5), CREAM, grp=f"horn{s}", lo=3, hi=7)
        else:
            b.limb(bez([(15, s * 3, 20.5), (12, s * 6, 32), (-1, s * 9, 33), (-9, s * 8.5, 22)], 16), (2.6, 0.5), CREAM,
                   grp=f"horn{s}", lo=3, hi=7, tex=B.bands((1, 0, 0.3), 2.6, 1.2, 0.34))
    b.dot((18.4, 3.5, 17.6), (20, 14, 12))
    b.dot((19.0, 3.4, 17.2), (20, 14, 12))
    return b


@idea("fell_wether", "A", "The bell ram: a heavy spiral horn curled round each side of the head, deep curly fleece over "
      "short legs, the red collar and gold bell")
def _():
    return wether()


@idea("fell_wether", "B", "The shag ram: fleece hanging to the ground so only the hooves show, a long beard, corkscrew "
      "horns standing straight out to the sides")
def _():
    return wether(horns="wide", fleece="ground")


@idea("fell_wether", "C", "The crag ram: long ridged horns swept back over the shoulders, fleece only as a mantle over "
      "the front, the tan hindquarters shorn")
def _():
    return wether(horns="back", fleece="mantle")


# =====================================================================================================================
# 3. Mesa Wyrmling: the low basker
FRILL_IN = H("#7a3a10 #9c5a1c #bd7a2a #d89a3c #e8b452 #f2c96c #f8dc8c #fff0b0")
monster("mesa_wyrmling", title="Mesa Wyrmling (Floor 2, the Bone Mesa)",
        where="The picked idea, the low basker: long and low on all fours, a ribbed red neck frill, stubby folded wings, a "
              "bone club tail. Three attitudes.",
        now=129, alikes=[(271, "Dragon Hatchling (base)")], ours="goldback_toad",
        pick="A for the everyday monster (the frill and the club both read, and it stays low); B is the better picture "
             "and could be its angry pose or an elite.")


def wyrmling(frill="fan", tail="drag", flat=False):
    b = Beast(scale=0.92 if tail == "drag" else 1.0, **CAM)
    wb, hb = (8.0, 4.0) if flat else (5.8, 5.0)
    belly = [(lambda Q: Q[:, 2] < 4.0, PALE)]
    for x in (7, -7):
        for s in (-1, 1):
            g = f"leg{x}{s}"
            rmp = SAND if s > 0 else SAND_D
            b.limb([(x, s * 4, 5.5), (x + 1, s * (wb + 4), 7), (x + 3.5, s * (wb + 5.5), 1.4)], (2.5, 1.5), rmp, grp=g, hi=6)
            for d in (-1.2, 0, 1.2):
                b.limb([(x + 3.5, s * (wb + 5.5) + d, 1.2), (x + 6, s * (wb + 5.5) + d * 1.6, 0.8)], (0.8, 0.4), BONE, grp=g, lo=4, hi=7)
    tb = B.bands((1, 0, 0), 4.0, 1.0, 0.3)
    if tail == "drag":
        tp = bez([(-9, 0, 6), (-18, 1, 4.5), (-25, 5, 3.5), (-31, 4, 4)], 16)
    else:
        tp = bez([(-9, 0, 6), (-22, 0, 3), (-27, 0, 20), (-13, 0, 25)], 18)
    b.limb(tp, (4.4, 1.7), SAND, grp="tail", tex=tb)
    c = tp[-1]
    b.ball(c + (-1.5, 0, 0.5) if tail == "drag" else c + (1.5, 0, 0.5), 3.4, BONE, grp="club", lo=2, hi=7)
    for d in ((-1, 0.2, 1), (-1, 0.9, -0.1), (-0.6, -0.9, 0.3)) if tail == "drag" else ((0.6, 0.2, 1), (1, 0.8, 0), (1, -0.8, 0.2)):
        cc = c + (-1.5, 0, 0.5) if tail == "drag" else c + (1.5, 0, 0.5)
        b.limb([cc, cc + 6.0 * B._unit(d)], (1.4, 0.3), BONE, grp="club", lo=3, hi=7)
    b.ell((0, 0, 6.5), (12.5, wb, hb), SAND, grp="body", paint=belly, tex=B.bands((1, 0, 0), 3.0, 0.7, 0.3))
    if flat:
        for x in range(-9, 10, 3):                         # a fringe of side spines on the flat body
            for s in (-1, 1):
                b.limb([(x, s * 7, 6), (x - 1, s * 10.5, 6.5)], (1.1, 0.3), BONE, grp="fringe", lo=3, hi=7)
    for s in (-1, 1):
        b.ell((-2, s * 3.0, 6.5 + hb), (7, 2.7, 1.5), RUST, yaw=s * -10, grp=f"wing{s}", lo=1, hi=6)
    b.limb([(9, 0, 7.5), (15, 0, 10.5)], (4.0, 3.3), SAND, grp="neck")
    hub = (14.5, 0, 9.5)
    e1, e2 = (0, 1, 0), (-0.72, 0, 0.7)
    nrm = (0.7, 0, 0.72)
    if frill == "fan":
        b.fan(hub, e1, e2, 12, -25, 205, RUST, n=7, scallop=0.2, grp="frill", lo=2, hi=7, tex=B.ribs(hub, nrm, 230 / 7, 1.8, 25))
    elif frill == "double":
        b.fan(hub, e1, e2, 16, -35, 215, RUST, n=9, scallop=0.22, grp="frill", lo=2, hi=7, tex=B.ribs(hub, nrm, 250 / 9, 1.8, 35))
        b.fan((15.2, 0, 10.2), e1, e2, 8.5, -35, 215, FRILL_IN, n=9, scallop=0.15, grp="frill2", lo=3, hi=7)
    else:
        for a in range(-20, 201, 22):
            d = math.cos(math.radians(a)) * B.np.array(e1) + math.sin(math.radians(a)) * B.np.array(e2) + B.np.array((-0.5, 0, 0))
            b.limb([hub, B.np.array(hub) + 15 * B._unit(d)], (1.5, 0.3), RUST, grp=f"quill{a}", lo=2, hi=7)
    b.ell((20, 0, 11.5), (5.6, 3.4, 2.9), SAND, pitch=12, grp="head", paint=[(lambda Q: Q[:, 2] < 10.3, PALE)])
    b.ell((24, 0, 11.8), (2.6, 2.6, 2.0), SAND, pitch=12, grp="head", lo=2, hi=7)
    b.dot((21.5, 3.1, 12.6), (255, 244, 200))
    b.dot((22.3, 3.0, 12.5), (30, 16, 8))
    return b


@idea("mesa_wyrmling", "A", "Basking: belly down, legs splayed, the ribbed red frill fanned up behind the head, the club "
      "tail dragging in a curve")
def _():
    return wyrmling()


@idea("mesa_wyrmling", "B", "The threat: a double frill, red outside and gold inside, flared as wide as the body is long, "
      "and the club tail arched up over its back to strike")
def _():
    return wyrmling(frill="double", tail="high")


@idea("mesa_wyrmling", "C", "The sand-flat: pressed wide and flat like a horned lizard, a fringe of bone spines down both "
      "sides, the frill a fan of loose red quills")
def _():
    return wyrmling(frill="quills", flat=True)


# =====================================================================================================================
# 4. Sunscale (roaming boss)
FLAME = H("#5a1404 #86260a #b03c10 #d4561a #ea742a #f69644 #fcb866 #ffdc92")
monster("sunscale", title="Sunscale (Floor 2 roaming boss)",
        where="The Wyrmling's great golden relative, a ground-walking boss that fills the canvas. The sun-sail (picked), the "
              "sun-disc frill (allowed), and both.",
        now=129, alikes=[(239, "Wyvern (base)"), (271, "Dragon Hatchling")], ours="azhrakkar",
        pick="A. The sail is one shape nobody will mistake at game size and it keeps the boss a walker; B is showier but "
             "its raised wings say it flies.")


def sunscale(sail="full", disc=False, wings="folded", tailfan=False):
    b = Beast(scale=0.9, **CAM)
    belly = [(lambda Q: Q[:, 2] < 10.5, WHITEGOLD)]
    for x in (9, -9):
        for s in (-1, 1):
            g = f"leg{x}{s}"
            rmp = SUNGOLD if s > 0 else SUNGOLD_D
            b.limb([(x, s * 5.5, 12), (x + 2.5, s * 8.5, 7), (x + 1.5, s * 8.5, 1.8)], (3.8, 2.3), rmp, grp=g)
            for d in (-1.4, 0, 1.4):
                b.limb([(x + 1.5, s * 8.5 + d, 1.4), (x + 4.5, s * 8.5 + d * 1.6, 0.9)], (0.9, 0.4), WHITEGOLD, grp=g, lo=4, hi=7)
    tp = bez([(-12, 0, 13), (-22, 0, 7), (-33, 2, 7), (-34, 4, 20), (-27, 5, 24)], 20)
    b.limb(tp, (4.4, 0.8), SUNGOLD, grp="tail", tex=B.bands((1, 0, 0.4), 4, 0.8, 0.3))
    if tailfan:
        b.fan(tp[-1], (1, 0, 0), (0, 0, 1), 9, 20, 200, AMBER, n=5, scallop=0.2, grp="tailfan", lo=4, hi=7,
              tex=B.ribs(tp[-1], (0, 1, 0), 36, 1.8))
    hubS = (-1, 0, 17)
    rb = B.ribs(hubS, (0, 1, 0), 18, 2.0, 0)
    glow = lambda Q: rb(Q) + B.np.clip((B.np.linalg.norm(Q - B.np.array(hubS), axis=1) - 12) / 6, -1.2, 1.5)  # noqa: E731
    if sail == "full":
        b.fan(hubS, (1, 0, 0), (0, 0, 1), 27, 18, 162, AMBER, n=8, scallop=0.18, grp="sail", lo=4, hi=6, tex=glow)
    elif sail == "lobes":
        for hx, rr in ((7, 15), (-3, 19), (-12, 13)):
            hb_ = (hx, 0, 18)
            rl = B.ribs(hb_, (0, 1, 0), 30, 2.0, 0)
            b.fan(hb_, (1, 0, 0), (0, 0, 1), rr, 35, 145, AMBER, n=4, scallop=0.3, grp=f"sail{hx}", lo=5, hi=6, tex=rl)
    b.ell((0, 0, 14), (15, 7.6, 7.6), SUNGOLD, grp="body", paint=belly, tex=B.bands((1, 0, 0), 3.0, 0.7, 0.3), lo=1, hi=7)
    if wings == "folded":
        for s in (-1, 1):
            b.ell((-1, s * 6.8, 15.5), (11, 2.2, 4.6), SUNGOLD_D, pitch=-8, grp=f"wing{s}", lo=1, hi=6,
                  tex=B.bands((1, 0, 0.5), 4.5, 1.0, 0.25))
    else:
        for s in (-1, 1):
            hw = (5, s * 5, 19)
            e1w, e2w = (-0.75, s * 0.6, 0.25), (-0.1, s * 0.45, 0.9)
            b.fan(hw, e1w, e2w, 27, -8, 82, FLAME, n=5, scallop=0.28, grp=f"wing{s}", lo=3, hi=7,
                  tex=B.ribs(hw, B.np.cross(e1w, e2w), 18, 1.8, 8))
            b.limb([hw, B.np.array(hw) + 27 * B._unit(e2w)], (1.8, 0.6), SUNGOLD_D, grp=f"wing{s}")
    b.limb(bez([(11, 0, 16), (17, 0, 19), (20, 0, 27)], 10), (5.2, 3.7), SUNGOLD, grp="neck", paint=[(lambda Q: (Q[:, 0] > 17.5) & (Q[:, 2] < 22), WHITEGOLD)])
    if disc:
        hd = (18.5, 0, 25)
        e1, e2, nrm = (0, 1, 0), (-0.62, 0, 0.78), (0.78, 0, 0.62)
        b.fan(hd, e1, e2, 14, -50, 230, AMBER, n=10, scallop=0.2, grp="disc", lo=4, hi=7, tex=B.ribs(hd, nrm, 28, 2.0, 50))
        b.fan((19.2, 0, 25.6), e1, e2, 7, -50, 230, WHITEGOLD, n=10, scallop=0.0, grp="disc2", lo=5, hi=7)
    b.ell((24.5, 0, 28.5), (5.8, 3.8, 3.5), SUNGOLD, pitch=-8, grp="head", paint=[(lambda Q: Q[:, 2] < 26.8, WHITEGOLD)], lo=2, hi=7)
    for s in (-1, 1):
        b.limb(bez([(22, s * 2.6, 30.5), (17, s * 4.5, 35), (11, s * 5.5, 36)], 10), (1.7, 0.4), WHITEGOLD, grp=f"hn{s}", lo=4, hi=7)
    b.dot((26.5, 3.5, 29.4), (255, 80, 20))
    b.dot((27.3, 3.4, 29.3), (255, 80, 20))
    return b


@idea("sunscale", "A", "The sun-sail: a tall ribbed half-disc of amber membrane along the back, wings folded tight, a whip "
      "tail curled up, a blunt horned head")
def _():
    return sunscale()


@idea("sunscale", "B", "The sun-disc: a round rayed frill behind the head like a rising sun, broad scalloped flame wings "
      "raised, no sail")
def _():
    return sunscale(sail=None, disc=True, wings="raised")


@idea("sunscale", "C", "Three suns: the sail broken into three flame-shaped lobes down the back, a small disc behind the "
      "head and a fan on the tail tip, wings folded")
def _():
    return sunscale(sail="lobes", disc=True, tailfan=True)


# =====================================================================================================================
# 5 and 6. The Hornguard and its Slinger: soldiers of the Aurochs herd, on our own figures
class Two:
    """A soldier who carries his shield or banner toward whoever is looking: one figure for the south, one for the east."""
    def __init__(self, s, e):
        self.f = {"S": s, "E": e}

    def render(self, view):
        return self.f[view].render(view)


def guard(metal=BRONZE, cloth=OXRED):
    f = Fig("oathkeeper", body="big")
    f.tint(hue(200, 260), cloth)
    f.tint(grey(0.2, 0.3), metal, lo=1, hi=7)
    f.tint(hue(25, 60), BONE, lo=2, hi=7)
    f.cut("S", [(46, 28), (64, 28), (64, 50), (52, 50), (46, 44)])
    f.cut("E", [(46, 4), (64, 4), (64, 32), (56, 32), (46, 12)])
    return f


def helm_horns(f, forward=False, big=1.0):
    for s in (-1, 1):
        if forward:
            f.curve([(s * 5, 2, 49), (s * 9, 6, 50), (s * 8, 13, 53), (s * 6, 15, 58)], (2.6, 0.8), BONE, front=True, lo=3, hi=7)
        else:
            f.curve([(s * 5, 0, 50), (s * 12 * big, 0, 51), (s * 15 * big, 1, 56), (s * 13 * big, 2, 62)], (2.6, 0.8), BONE,
                    front=True, lo=3, hi=7)
        f.rod((s * 11, 0, 38), (s * 16, 0, 45), (2.4, 0.7), BONE, front=True, lo=3, hi=7)          # the pauldron spike


def tower(f, view, horned=False):
    """The tower shield with the herd's skull: facing us in the south view, on the near side in the east view."""
    def q(a, h, d=0.0):
        return (-7 + a * 0.8, 7 + d, h) if view == "S" else (8 + d, -1 + a * 0.8, h)
    f.plate([q(-8, 37), q(8, 37), q(8, 6), q(0, 1), q(-8, 6)], IRON, front=True, lo=2, hi=5)
    for a0, h0, a1, h1 in ((-8, 37, 8, 37), (-8, 37, -8, 6), (8, 37, 8, 6), (-8, 6, 0, 1), (8, 6, 0, 1)):
        f.rod(q(a0, h0, 0.2), q(a1, h1, 0.2), 1.5, BRONZE, front=True, lo=3, hi=7)
    f.ball(q(0, 22, 0.4), 3.6, BONE, front=True, lo=3, hi=7)                                      # the skull
    f.plate([q(-2, 20, 0.5), q(2, 20, 0.5), q(1.4, 13, 0.5), q(-1.4, 13, 0.5)], BONE, front=True, lo=3, hi=6)
    f.dots([q(-1.5, 22, 0.6), q(1.5, 22, 0.6)], IRON, tone=0)
    for s in (-1, 1):
        f.curve([q(s * 3, 24, 0.5), q(s * 6.5, 25, 0.5), q(s * 7, 30, 0.5)], (1.6, 0.6), BONE, front=True, lo=4, hi=7)
        if horned:
            f.curve([q(s * 6, 37, 0.3), q(s * 11, 39, 0.3), q(s * 12, 47, 0.3)], (2.6, 0.7), BONE, front=True, lo=3, hi=7)


def spear(f, x=13):
    f.rod((x, 4, 0), (x + 2, 10, 58), 1.7, WOOD, front=True)
    f.plate([(x + 2, 10, 57), (x + 4.5, 11, 61), (x + 2.3, 11, 67), (x, 9, 61)], IRON, front=True, lo=4, hi=7)


monster("hornguard", title="Hornguard and its officer (Floor 2, the labyrinth garrison)",
        where="The picked soldier is the shield-wall (A); the banner variant is its officer (B). C is a second soldier to "
              "choose against A. No face shows on any of them.",
        now=131, alikes=[(131, "Knight outfit")], ours="vanguard",
        pick="A for the soldier and B for the officer, as picked: the skull shield and the banner give each an outline "
             "no player has. C only if the garrison should look more beast than army.")


@idea("hornguard", "A", "The shield-wall: a bronze great helm with bone horns, spiked pauldrons, an ox-red tabard, a tower "
      "shield carrying the herd's skull, a spear")
def _():
    out = {}
    for v in "SE":
        f = guard()
        helm_horns(f)
        tower(f, v)
        spear(f)
        out[v] = f
    return Two(out["S"], out["E"])


@idea("hornguard", "B", "The officer: iron and black, a masked helm whose horns curve forward, the herd banner on a pole "
      "at his back, a halberd in both hands, no shield")
def _():
    out = {}
    for v in "SE":
        f = guard(metal=IRON, cloth=BLACKH)
        helm_horns(f, forward=True)
        f.rod((0, -7, 22), (0, -8, 66), 1.6, WOOD, front=False)
        if v == "S":
            pts = [(0, -8, 65), (-16, -8, 64), (-14, -8, 56), (-17, -8, 47), (0, -8, 49)]
            sk = (-8, -7.8, 57)
        else:
            pts = [(0, -8, 65), (0, -24, 64), (0, -22, 56), (0, -25, 47), (0, -8, 49)]
            sk = (0.2, -16, 57)
        f.plate(pts, OXRED, front=False if v == "S" else True, lo=3, hi=7)
        f.ball(sk, 2.8, BONE, front=True if v == "E" else False, lo=4, hi=7)
        f.rod((14, 4, 0), (17, 14, 56), 1.8, WOOD, front=True)
        f.plate([(17, 14, 56), (23, 14, 53), (25, 14, 44), (19, 14, 47), (17, 14, 44)], IRON, front=True, lo=4, hi=7)
        f.plate([(17, 13, 56), (16, 22, 53), (15, 24, 45), (16, 17, 48)], IRON, front=True, lo=4, hi=7)
        f.plate([(16, 13, 56), (18.5, 15, 63), (19, 15, 56)], IRON, front=True, lo=4, hi=7)
        out[v] = f
    return Two(out["S"], out["E"])


@idea("hornguard", "C", "The horn wall: the shield itself carries a pair of aurochs horns above its rim, the helm's horns "
      "spread twice as wide, a flanged mace instead of the spear")
def _():
    out = {}
    for v in "SE":
        f = guard()
        helm_horns(f, big=1.35)
        tower(f, v, horned=True)
        f.rod((13, 5, 14), (17, 12, 36), 2.0, WOOD, front=True)
        f.ball((17.5, 13, 39), 4.2, IRON, front=True, lo=3, hi=7)
        f.dots([(17.5, 13, 44), (21.5, 13, 39), (14, 13, 40), (17.5, 16, 37)], BONE, tone=7)
        out[v] = f
    return Two(out["S"], out["E"])


def skirmisher():
    f = Fig("cutthroat")
    f.tint(anything, RED, lo=1, hi=6)
    f.tint(hue(10, 45), LEATHER, lo=1, hi=6)
    return f


def leather_helm(f, wide=1.0, forward=False):
    f.ball((0, 0, 33), 5.8, LEATHER, front=True, lo=2, hi=6)
    f.ball((0.5, 6, 30.5), 3.3, SKIN, front=True, lo=3, hi=6)
    for s in (-1, 1):
        if forward:
            f.curve([(s * 5, 1, 35), (s * 8, 5, 36), (s * 7, 12, 38), (s * 5, 14, 43)], (2.2, 0.6), BONE, front=True, lo=3, hi=7)
        else:
            f.curve([(s * 5, 0, 35), (s * 11 * wide, 0, 36), (s * 13 * wide, 1, 40), (s * 11 * wide, 2, 46)], (2.2, 0.6), BONE,
                    front=True, lo=3, hi=7)


def javelin(f, a, b, w=1.4):
    f.rod(a, b, w, WOOD, front=True)
    d = [b[k] - a[k] for k in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    tip = tuple(b[k] + d[k] / n * 5 for k in range(3))
    f.rod(b, tip, (2.0, 0.5), IRON, front=True, lo=4, hi=7)


def bundle(f, n=3):
    for k in range(n):
        x = (k - (n - 1) / 2) * 3.2
        f.rod((x, -6, 12), (x * 1.6, -9, 43), 1.3, WOOD, front=False)
        f.rod((x * 1.6, -9, 43), (x * 1.7, -9.5, 49), (2.0, 0.5), IRON, front=False, lo=4, hi=7)
    f.plate([(-5, -5.5, 26), (5, -5.5, 26), (5, -5.5, 21), (-5, -5.5, 21)], LEATHER, front=False, lo=2, hi=5)


def sash(f):
    f.plate([(-6, 5.5, 25), (-2.5, 6, 25.5), (6, 6, 15), (3, 5.5, 13.5)], BONE, front=True, lo=4, hi=7)


monster("hornguard_slinger", title="Hornguard Slinger (Floor 2, the herd's skirmisher)",
        where="The picked idea, the javelin-man: a horned leather helm, javelins whose points stand above his head, a "
              "bronze buckler, a red tunic with a bone sash. Three ways to carry them.",
        now=137, alikes=[(137, "outfit 137"), (129, "Hunter outfit")], ours="ranger",
        pick="A, as picked: the bundle above the head and the buckler are the outline. B throws harder and reads less "
             "like a Ranger still; C is the closest to the Hornguard beside him.")


@idea("hornguard_slinger", "A", "The javelin-man: three javelins slung on his back, points up past the head; a round bronze "
      "buckler on one arm, one javelin raised to throw")
def _():
    f = skirmisher()
    bundle(f)
    sash(f)
    leather_helm(f)
    f.ball((-10, 5, 19), 5.4, BRONZE, front=True, lo=2, hi=7)
    f.ball((-10, 6, 19), 1.8, IRON, front=True, lo=4, hi=7)
    javelin(f, (10, -12, 33), (12, 12, 39))
    return f


@idea("hornguard_slinger", "B", "The spear-thrower: a hooked throwing stick cocked back over the shoulder with a long dart "
      "on it, horns curving forward, a hide cape, no buckler")
def _():
    f = skirmisher()
    f.plate([(-10, -4, 27), (10, -4, 27), (12, -10, 12), (4, -9, 8), (-3, -11, 12), (-11, -9, 9)], LEATHER, front=False, lo=1, hi=5)
    f.rod((0, -5, 26), (0, -10, 10), 3.0, LEATHER, front=False, lo=1, hi=5)
    sash(f)
    leather_helm(f, forward=True)
    f.rod((10, 2, 26), (11, -12, 38), 1.8, BONE, front=True, lo=3, hi=7)                # the throwing stick
    javelin(f, (11, -13, 39), (13, 16, 44), w=1.2)                                      # the dart lying on it
    f.rod((-9, 4, 16), (-9, 8, 6), 2.6, LEATHER, front=True, lo=2, hi=5)                # a dart case at the hip
    for d in (-1, 0.5):
        f.rod((-9 + d, 5, 17), (-9 + d * 1.5, 4, 23), 1.0, WOOD, front=True)
    return f


@idea("hornguard_slinger", "C", "The shield-runner: a tall oval hide shield with a horn rim held forward, the spare "
      "javelins gripped behind it, the widest horns of the three")
def _():
    out = {}
    for v in "SE":
        f = skirmisher()
        sash(f)
        leather_helm(f, wide=1.3)
        q = (lambda a, h, d=0.0: (-10 + a, 7 + d, h)) if v == "S" else (lambda a, h, d=0.0: (7 + d, 2 + a, h))
        for k in (-2.5, 0, 2.5):
            f.rod(q(k, 6, -1), q(k * 1.5, 40, -1), 1.2, WOOD, front=True)
            f.rod(q(k * 1.5, 40, -1), q(k * 1.6, 45, -1), (1.8, 0.5), IRON, front=True, lo=4, hi=7)
        oval = [q(6.5 * math.cos(math.radians(a)), 20 + 13 * math.sin(math.radians(a))) for a in range(0, 360, 20)]
        f.plate(oval, LEATHER, front=True, lo=2, hi=6)
        f.ball(q(0, 20, 0.3), 2.2, BRONZE, front=True, lo=4, hi=7)
        for s in (-1, 1):
            f.curve([q(s * 2, 32, 0.3), q(s * 6, 33, 0.3), q(s * 7.5, 28, 0.3)], (1.6, 0.6), BONE, front=True, lo=4, hi=7)
        javelin(f, (11, -10, 31), (12, 12, 37))
        out[v] = f
    return Two(out["S"], out["E"])


SHEET_ORDER = ["crowned_aurochs", "fell_wether", "mesa_wyrmling", "sunscale", "hornguard", "hornguard_slinger"]

if __name__ == "__main__":
    for key in (sys.argv[1:] or SHEET_ORDER):
        P.sheet(key)
        for letter, (fn, _t) in sorted(P.MONSTERS[key]["ideas"].items()):
            f = fn()
            if isinstance(f, Beast):
                f.render("E")
                print(f"  {key} {letter}: {f.size[0]}x{f.size[1]} px" + ("  CLIPPED" if f.clipped else ""))
