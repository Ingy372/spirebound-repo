#!/usr/bin/env python3
"""HL9 (Floor 2's six creatures still in Tibia looks): three sketches of each picked idea, south and east. The four
creatures are drawn as pixel art (art/sketches/hl9_pix.py on pixkit.py); the two soldiers on our own figures with the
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
import figkit as F  # noqa: E402
import hl9_pix as X  # noqa: E402
import pl4_sketches as P  # noqa: E402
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


# =====================================================================================================================
# The four creatures: drawn as pixel art (art/sketches/hl9_pix.py on pixkit.py), east once, south turned about the
# diagonal as Tibia builds them.
monster("crowned_aurochs", title="Crowned Aurochs (Floor 2 raid boss)",
        where="The picked idea, the Steppe King: ash grey, a low black head, wide horns, bone spikes, a crown of bone tines. "
              "Three ways to wear the crown.",
        now=15, alikes=[(199, "Mammoth (base)"), (523, "Water Buffalo")], ours="horn_brute",
        pick="A. The wide horns and the four spikes on the hump read at game size from both sides, and the pale saddle "
             "sets it apart from every Tibia ox; C has the clearest crown if the tines matter most.")
idea("crowned_aurochs", "A", "The crown of tines: four bone tines spray back from the poll between the horn roots; horns "
     "spread wide, one up and one down the screen; four spikes on the hump, a pale saddle, a black mane and beard")(
    lambda: X.aurochs())
idea("crowned_aurochs", "B", "The horns are the crown: tall lyre horns rise over the head, each with two tines; no saddle, "
     "a row of spikes all down the spine")(lambda: X.aurochs(horns="lyre", crown=None, spikes=5, saddle=False))
idea("crowned_aurochs", "C", "The bone mask: a plate of bone over the black face with a fan of six tines behind it; short "
     "horns hooked forward to charge; three spikes")(lambda: X.aurochs(horns="forward", crown="fan", spikes=3, mask=True))

monster("fell_wether", title="Fell Wether (Floor 2 herd animal)",
        where="The picked idea, the bell ram: stocky, deep curly grey fleece, a tan face, cream horns that read at game "
              "size, a red collar and gold bell. Three horns and three fleeces.",
        now=607, alikes=[(14, "Sheep (base)")], ours="grazer",
        pick="A. The curled horns read at game size and the bell shows; C is the one to take if the herd should look "
             "wilder than a farm animal.")
idea("fell_wether", "A", "The bell ram: a heavy ridged horn curled round each side of the head, deep fleece in clumps, a "
     "red collar and a gold bell under the throat")(lambda: X.wether())
idea("fell_wether", "B", "The shag ram: fleece hanging to the ground so only the hooves show, a beard, thick horns "
     "standing straight out to the sides")(lambda: X.wether("wide", "ground"))
idea("fell_wether", "C", "The crag ram: horns swept back over the shoulders, fleece only as a mantle over the front, "
     "the hindquarters shorn to tan hide")(lambda: X.wether("back", "mantle"))

monster("mesa_wyrmling", title="Mesa Wyrmling (Floor 2, the Bone Mesa)",
        where="The picked idea, the low basker: long and low on four splayed legs, a ribbed red neck frill, stubby folded "
              "wings, a bone club on the tail. Three ways to carry frill and tail.",
        now=271, alikes=[(271, "Dragon Hatchling (base)")], ours=None,
        pick="A for the everyday monster (the frill and the club both read, and it stays low); B is the better picture "
             "and would suit its angry pose or an elite.")
idea("mesa_wyrmling", "A", "Basking: belly down, legs splayed, the ribbed red frill fanned behind the head, the club "
     "tail trailing behind on the ground")(lambda: X.wyrmling())
idea("mesa_wyrmling", "B", "The threat: a double frill, red outside and gold inside, the tail arched over the back with "
     "the club held high")(lambda: X.wyrmling("double", "high"))
idea("mesa_wyrmling", "C", "The sand-flat: pressed wide and flat like a horned lizard, bone spines down both flanks, a "
     "frill of loose red and bone quills")(lambda: X.wyrmling("quills", "drag", flat=True))

monster("sunscale", title="Sunscale (Floor 2 roaming boss)",
        where="The Wyrmling's great golden relative, filling the canvas. The lead left the choice between the sun-sail and "
              "the sun-disc open: both are here.",
        now=239, alikes=[(239, "Wyvern (base)"), (271, "Dragon Hatchling")], ours=None,
        pick="A. The sail is one shape nobody will mistake at game size and it keeps the boss a walker; B is showier but "
             "its raised wings crowd the canvas.")
idea("sunscale", "A", "The sun-sail: a tall ribbed sail of amber membrane along the back, wings folded on the flanks, a "
     "whip tail curled up, two pale horns swept back")(lambda: X.sunscale())
idea("sunscale", "B", "The sun-disc: a round rayed frill behind the head like a rising sun, broad scalloped flame wings "
     "raised, no sail")(lambda: X.sunscale(None, disc=11, wings="raised"))
idea("sunscale", "C", "Three suns: the sail broken into three flame-shaped lobes down the back, a small disc behind the "
     "head, a fan on the tail tip")(lambda: X.sunscale("lobes", disc=7, tailfan=True))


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
    if metal is not IRON:
        f.tint(lambda h, s_, v: True, IRON, lo=1, hi=6, rows=(42, 64), keep=cloth)      # iron legs under bronze plate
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
        f.rod((0, -7, 22), (0, -8, 57), 1.6, WOOD, front=False)        # the pole top stays inside the canvas
        if v == "S":
            pts = [(0, -8, 56), (-16, -8, 55), (-14, -8, 48), (-17, -8, 40), (0, -8, 42)]
            sk = (-8, -7.8, 49)
        else:
            pts = [(0, -8, 56), (0, -24, 55), (0, -22, 48), (0, -25, 40), (0, -8, 42)]
            sk = (0.2, -16, 49)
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
    f = Fig("bandit")                    # a standing figure (the Cutthroat lunges, which muddled the east view)
    f.tint(lambda h, s_, v: s_ < 0.32 and v < 0.5, RED, lo=1, hi=6)          # the dark tunic becomes the herd's red
    f.tint(lambda h, s_, v: s_ < 0.3 and v >= 0.5, WOOD, lo=2, hi=6)         # the blade in his hand: a javelin shaft
    f.tint(hue(340, 9), BONE, lo=3, hi=7)                                    # the scarf: a bone-white sash at the neck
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
        f.rod((x, -6, 12), (x * 2.2, -9 - k * 2.5, 43), 1.0, WOOD, front=False)
        f.rod((x * 2.2, -9 - k * 2.5, 43), (x * 2.3, -9.5 - k * 2.7, 49), (2.0, 0.5), IRON, front=False, lo=4, hi=7)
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
            if isinstance(f, X.Pix):
                f.render("E")
                x0, y0, x1, y1 = f.box
                print(f"  {key} {letter}: {x1 - x0 + 1}x{y1 - y0 + 1} px" + ("  CLIPPED" if f.clipped else ""))
