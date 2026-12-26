#!/usr/bin/env python3
"""PL4: the other directions of the figures Jay approved facing east (the three wardens and the Ember Sprite, 2026-12-23).

  python art/sketches/pl4_views.py [vault_warden_east ember_sprite_east]

THE RULE HERE WAS WRONG for these standing figures, and Jay sent them back (2026-12-25: "a heavy lean back on the east and
west frames"): west was the east drawing mirrored and leaned the other way, north and south were drawn upright. Tibia's
slant is its camera: the top goes to the upper left in ALL four views. The wardens and the Hornguard are now drawn under
one camera in pl4_onecam.py (kit: onecam.py). This file stays for the old frames; do not copy its lean.
Sheet -> .local/review/pl4/views/<name>_views.png. Nothing is installed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import pixkit as K  # noqa: E402
import pl4_finish as P  # noqa: E402
import pl4_east  # noqa: E402,F401  (registers the east figures)

OUT = ROOT / ".local" / "review" / "pl4" / "views"


def east(name):
    import studio
    return studio.compose(studio.Project(f"pl4_{name}"), "E", 0)


def west(name):
    K.FLIP = True
    try:
        p = P.FIGS[name][0]()
        if name in P.FIX:
            p = P.FIX[name](p) or p
        if name in P.LEAN:
            P.lean(p, -P.LEAN[name], P.RIGID.get(name, ()))
        img = np.array(p.render("E"))
    finally:
        K.FLIP = False
    img, _ = P.tidy(img, keep_spurs=name.replace("_east", "") in ("ember_sprite", "iron_shade", "deep_sentinel"))
    return img


# ---------------------------------------------------------------------------------------------------------------------
# (The old rule, wrong: see the top of the file.) South and north: a standing figure's front and back are their own drawings, upright (no lean), in the east frame's
# colours, sizes and details.
from pl4_finish import BRASS, COAL, CRIMSON, GLOW, GOLD, IRON, STEEL, Pix, about, box, line, ring  # noqa: E402

MIR = lambda pts: [(62 - x, y) for x, y in pts]                                   # noqa: E731  (the figure's middle is x 31)


def _vault_body(p, back):
    """Legs, body and helm seen square on; the same plate front and back."""
    for nm, x in (("l", 26.0), ("r", 36.0)):
        p.part(f"leg_{nm}", Pix.m_tube([(x + (0.5 if nm == "l" else -0.5), 44), (x, 51), (x, 57)], (9, 7.5)), IRON, lo=0.8 if nm == "l" else 0.4, hi=5 if nm == "l" else 4)
        if not back:
            p.part(f"knee_{nm}", Pix.m_ell(x, 50.5, 3.0, 2.6), IRON, lo=2.5, hi=7 if nm == "l" else 5.6, r=2)
        p.part(f"boot_{nm}", Pix.m_blob([(x - 4.6, 56), (x + 4.4, 56), (x + 4.8, 61.6), (x - 5, 61.6)] if not back else
                                        [(x - 4.2, 55), (x + 4, 55), (x + 4.2, 59.6), (x - 4.4, 59.6)]), IRON, lo=1, hi=5.4, r=2)
    p.part("torso", Pix.m_blob([(22, 20), (31, 17.6), (40, 20), (41.4, 30), (39, 41), (31, 44), (23, 41), (20.6, 30)]), IRON, lo=0.5, hi=4.6, r=4)
    p.part("fauld", Pix.m_blob([(22, 41), (31, 44), (40, 41), (41.4, 47), (31, 50), (20.6, 47)]), IRON, lo=0.8, hi=4.6, r=2)
    p.part("gorget", Pix.m_ell(31, 19.6, 6.4, 2.2), IRON, lo=2, hi=5, r=2)
    p.part("helm", Pix.m_blob([(23, 6.6), (27, 3.8), (35, 3.8), (39, 6.6), (40.2, 13), (38, 18.6), (31, 20.4), (24, 18.6), (21.8, 13)]), IRON, lo=1.2, hi=6.4, r=3)
    p.part("helm_top", Pix.m_ell(31, 5.2, 6.8, 1.7), IRON, lo=4.5, hi=7, r=2)


def _vault_trim(p, back):
    band = [(x, 7) for x in range(23, 40)]
    p.paint(Pix.m_px(band), GOLD, on=["helm"])
    p.stroke(band, 0, on=["helm"], absolute=5)
    p.set([(24, 7), (25, 7), (26, 7), (27, 7)], GOLD, 7)
    for pts, on, t in (([(22, 46), (27, 48), (31, 49), (35, 48), (40, 46)], ["fauld"], 4.5),
                       ([(26, 20.6), (31, 21.6), (36, 20.6)], ["gorget", "torso"], 4.5)):
        line(p, pts, GOLD, t, on=on)
    p.stroke([(23, 43), (31, 46), (39, 43)], -1.4, on=["fauld"])
    p.shade(box(36, 20, 42, 50), -0.8, on=["torso", "fauld"])


def vault_warden_south():
    """Facing us: the keyhole visor in the middle of the helm, the round door on his left arm (our right) seen whole,
    the key sword upright in his right hand, the cape showing either side of his legs."""
    p = Pix()
    p.part("cape", Pix.m_blob([(21, 19), (15, 30), (13.6, 50), (16, 57), (19, 53), (22, 57), (40, 57), (43, 53), (46, 57), (48.4, 50), (47, 30), (41, 19)]), CRIMSON, lo=1, hi=5, r=4)
    _vault_body(p, False)
    p.part("pauldron_r", Pix.m_blob(MIR([(15, 22), (19, 18), (25, 18.4), (27, 23), (25, 28), (19, 29), (15, 26)])), IRON, lo=1.4, hi=5.4, r=3)
    p.part("pauldron", Pix.m_blob([(15, 22), (19, 18), (25, 18.4), (27, 23), (25, 28), (19, 29), (15, 26)]), IRON, lo=2, hi=7, r=3)
    # the door, face on, held before his left side
    p.part("door_rim", Pix.m_ell(46.4, 37, 10.6, 11.6), BRASS, lo=2, hi=6.6, r=3)
    p.part("door_face", Pix.m_ell(46.4, 37, 8.4, 9.4), STEEL, lo=3, hi=6.4, r=3, sep="all")
    p.part("door_hub", Pix.m_ell(46.4, 37, 2.4, 2.6), GOLD, lo=3, hi=7, r=1)
    # the key sword, upright in the right hand: bow below the fist, bit at the top turned outward
    p.part("key_shaft", Pix.m_tube([(17.6, 41), (17.6, 9)], (2.6, 2.6), smooth=False), GOLD, lo=3, hi=7, r=1)
    p.part("key_bit", Pix.m_poly([(17, 15.6), (10.6, 15.6), (10.6, 13.4), (13.6, 13.4), (13.6, 11.6), (10.6, 11.6), (10.6, 8.6), (17, 8.6)]), GOLD, lo=2, hi=6.4, r=2)
    p.part("arm_near", Pix.m_tube([(19, 26), (16.6, 32), (17.6, 36.6)], (7, 6)), IRON, lo=1.2, hi=5.6)
    p.part("hand_near", Pix.m_ell(17.6, 37.6, 3.2, 3.2), IRON, lo=2.5, hi=7, r=2)
    p.part("key_bow", ring(17.6, 45.6, 4.2, 4.2, 1.7), GOLD, lo=2, hi=7, r=2)
    return p


def vault_warden_south_fix(p):
    _vault_trim(p, False)
    # the keyhole visor, lit from inside, as on the east face but seen whole
    p.set([(30, 9), (31, 9), (32, 9), (29, 10), (33, 10), (29, 11), (33, 11), (30, 12), (32, 12), (30, 13), (32, 13), (30, 14), (32, 14), (30, 15), (32, 15), (31, 16)], IRON, 0)
    p.set([(30, 10), (31, 10), (32, 10), (30, 11), (31, 11), (32, 11), (31, 12), (31, 13), (31, 14), (31, 15)], GLOW, 4)
    p.set([(31, 10), (31, 11)], GLOW, 7)
    p.set([(30, 10), (31, 13)], GLOW, 6)
    p.set([(29, 18), (31, 19), (33, 18)], IRON, 0)                                   # breathing holes
    p.set([(25, 11), (25, 15), (37, 11), (37, 15)], GOLD, 6)                         # studs
    p.stroke([(31, 22), (31, 41)], 1.0, on=["torso"])                                # the breast's middle ridge
    for nm, t in (("pauldron", 5), ("pauldron_r", 4)):
        q = [(15, 26), (17, 28), (20, 29), (24, 29), (26, 28)]
        line(p, q if nm == "pauldron" else MIR(q), GOLD, t, on=[nm])
    p.set([(18, 20), (22, 19), (19, 25)], IRON, 7)
    for x in (26, 36):
        line(p, [(x - 3, 56), (x, 55), (x + 3, 56)], GOLD, 5 if x == 26 else 4, on=[f"boot_{'l' if x == 26 else 'r'}", f"leg_{'l' if x == 26 else 'r'}"])
        p.stroke([(x - 4, 59), (x + 4, 59)], 1.2, on=[f"boot_{'l' if x == 26 else 'r'}"])
    # the door: a handwheel of four spokes on a hub, rivets round the rim
    import math
    for a in range(0, 360, 45):
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        if a % 90 == 0:
            p.stroke([(46.4 + dx * 2.6, 37 + dy * 2.8), (46.4 + dx * 7, 37 + dy * 8)], 0, on=["door_face"], absolute=1.4)
        p.set([(round(46.4 + dx * 9.6), round(37 + dy * 10.6))], BRASS, 0.6)
    p.stroke([(39, 31), (42, 28.6), (46, 27.6)], 1.2, on=["door_face"])
    p.stroke([(17.6, 34), (17.6, 17)], -2, on=["key_shaft"])
    p.stroke([(11, 9.2), (17, 9.2)], 0, on=["key_bit"], absolute=7)
    for pts in ([(17, 32), (15.6, 44), (16, 54)], [(45, 49), (46, 54)]):
        p.stroke(pts, -1.4, on=["cape"])
    return p


def vault_warden_north():
    """His back: the cape hangs from the shoulders over the whole back, the helm shows no visor, the door is on our
    left now and we see its plain inner side, the key sword upright in the hand on our right."""
    p = Pix()
    _vault_body(p, True)
    p.part("door_rim", Pix.m_ell(15.6, 37, 10.6, 11.6), BRASS, lo=1.5, hi=5.6, r=3)
    p.part("door_face", Pix.m_ell(15.6, 37, 8.8, 9.8), IRON, lo=1, hi=4.6, r=3, sep="all")
    p.part("key_shaft", Pix.m_tube([(44.4, 41), (44.4, 9)], (2.6, 2.6), smooth=False), GOLD, lo=3, hi=7, r=1)
    p.part("key_bit", Pix.m_poly(MIR([(17, 15.6), (10.6, 15.6), (10.6, 13.4), (13.6, 13.4), (13.6, 11.6), (10.6, 11.6), (10.6, 8.6), (17, 8.6)])), GOLD, lo=2, hi=6.4, r=2)
    p.part("pauldron_r", Pix.m_blob(MIR([(15, 22), (19, 18), (25, 18.4), (27, 23), (25, 28), (19, 29), (15, 26)])), IRON, lo=1.4, hi=5.4, r=3)
    p.part("pauldron", Pix.m_blob([(15, 22), (19, 18), (25, 18.4), (27, 23), (25, 28), (19, 29), (15, 26)]), IRON, lo=2, hi=7, r=3)
    p.part("cape", Pix.m_blob([(23, 19.6), (31, 21), (39, 19.6), (43, 32), (45.6, 48), (44, 56), (40.6, 52.6), (37, 57), (33.6, 53), (30, 57.4), (26.4, 53), (23, 57), (19.6, 52.6), (17, 56), (16.4, 48), (19, 32)]),
           CRIMSON, lo=1, hi=5.4, r=5)
    p.part("arm_near", Pix.m_tube([(43, 26), (45.4, 32), (44.4, 36.6)], (7, 6)), IRON, lo=1.0, hi=4.8)
    p.part("hand_near", Pix.m_ell(44.4, 37.6, 3.2, 3.2), IRON, lo=2, hi=6, r=2)
    p.part("key_bow", ring(44.4, 45.6, 4.2, 4.2, 1.7), GOLD, lo=2, hi=7, r=2)
    return p


def vault_warden_north_fix(p):
    band = [(x, 7) for x in range(23, 40)]
    p.paint(Pix.m_px(band), GOLD, on=["helm"])
    p.stroke(band, 0, on=["helm"], absolute=5)
    p.set([(24, 7), (25, 7), (26, 7), (27, 7)], GOLD, 7)
    p.stroke([(31, 9), (31, 18)], -1.4, on=["helm"])                                 # the seam down the back of the helm
    p.set([(27, 12), (27, 16), (35, 12), (35, 16)], GOLD, 6)
    line(p, [(24, 21), (31, 22.4), (38, 21)], GOLD, 5, on=["cape"])                  # the cape's clasp chain across the shoulders
    for pts in ([(25, 24), (23, 38), (21, 52)], [(31, 24), (31, 40), (30, 54)], [(37, 24), (39, 38), (40, 51)]):
        p.stroke(pts, -1.4, on=["cape"])
    p.stroke([(27.6, 24), (26.6, 40), (25.6, 53)], 1.0, on=["cape"])
    for nm in ("pauldron", "pauldron_r"):
        q = [(15, 26), (17, 28), (20, 29), (24, 29), (26, 28)]
        line(p, q if nm == "pauldron" else MIR(q), GOLD, 5 if nm == "pauldron" else 4, on=[nm])
    p.stroke([(9, 31), (15.6, 37), (22, 43)], 0, on=["door_face"], absolute=2.6)     # the bracing bar on the door's inner side
    p.stroke([(9, 43), (22, 31)], 0, on=["door_face"], absolute=2.6)
    p.stroke([(44.4, 34), (44.4, 17)], -2, on=["key_shaft"])
    p.stroke([(45, 9.2), (51, 9.2)], 0, on=["key_bit"], absolute=7)
    return p


def _lantern(p, U, eye):
    p.part("shadow", Pix.m_ell(32, 60, 5.4, 1.8), COAL, flat=0, sep=None)
    p.part("handle", ring(32, 36.2, 3.2, 3.4, 1.3) & box(0, 0, 63, 36), IRON, lo=3, hi=7, r=1)
    # the flame stands straight up when it faces us or goes from us: three tongues, the middle one tallest
    p.part("flame_out", Pix.m_blob(U((26, 46), (24, 38), (25, 30), (21, 22), (19, 12), (25, 19), (27, 9), (31, 15), (33, 3), (36, 15), (40, 9), (40, 20), (45, 13),
                                      (41, 26), (40, 38), (38, 46), (32, 48))), GLOW, lo=1.5, hi=3.4, r=2)
    p.part("flame_mid", Pix.m_blob(U((28, 46), (27, 38), (28, 30), (25, 22), (29, 24), (30, 15), (33, 21), (35, 14), (36, 24), (38, 30), (37, 39), (35, 46))), GLOW, flat=4.6, sep=None)
    p.part("flame_core", Pix.m_blob(U((30, 46), (30, 40), (31, 34), (32, 27), (34, 34), (34.6, 41), (34, 46))), GLOW, flat=7, sep=None)
    p.part("cap", Pix.m_blob(U((24, 31), (32, 27.6), (40, 31), (40.6, 33), (23.4, 33))), IRON, lo=3, hi=7, r=2, sep=None)
    p.part("base", Pix.m_blob(U((23.4, 46), (40.6, 46), (39, 50.4), (32, 52), (25, 50.4))), IRON, lo=2, hi=6, r=2, sep=None)
    bars = (("bar_a", 24.6), ("bar_c", 39.4)) if eye else (("bar_a", 24.6), ("bar_b", 29.6), ("bar_d", 34.4), ("bar_c", 39.4))
    for nm, x in bars:                                                              # the open side faces the way it looks
        p.part(nm, Pix.m_tube(U((x, 32), (x, 47)), (1.2, 1.2)), IRON, flat=5 if nm == "bar_a" else 3.4, sep=None)


def ember_sprite_south():
    """Facing us: the cage's open side toward us, the coal eye in the middle of the fire, an ember hand either side."""
    p = Pix()
    U = about(0.74, 32)
    _lantern(p, U, True)
    p.part("hand_a", Pix.m_ell(*U((19, 44)), 2.7, 2.7), GLOW, lo=2.4, hi=7, r=1)
    p.part("hand_b", Pix.m_ell(*U((45, 44)), 2.7, 2.7), GLOW, lo=2, hi=6, r=1)
    return p


def ember_sprite_north():
    """Going from us: the cage's barred back, no eye, the hands held out ahead and half hidden by the cage."""
    p = Pix()
    U = about(0.74, 32)
    p.part("hand_a", Pix.m_ell(*U((20, 40)), 2.2, 2.2), GLOW, lo=2, hi=6, r=1)
    p.part("hand_b", Pix.m_ell(*U((44, 40)), 2.2, 2.2), GLOW, lo=1.5, hi=5, r=1)
    _lantern(p, U, False)
    return p


def _ember_fix(eye):
    def fix(p):
        U = about(0.74, 32)
        R = lambda q: tuple(round(v) for v in U(q))                                  # noqa: E731
        if eye:
            ex, ey = R((32, 40))
            p.set([(ex, ey), (ex, ey - 1)], COAL, 0)
            p.set([(ex - 1, ey - 2), (ex, ey - 2)], GLOW, 7)
        p.stroke(U((25, 32), (39, 32)), -1.8, on=["cap"])
        p.stroke(U((26, 30), (31, 28.4)), 1.0, on=["cap"])
        p.set(U((32, 51), (32, 52)), IRON, 2)
        p.colour(U((32, 53), (32, 54)), IRON[4])
        for x, y, c in ((16, 20, 5), (47, 18, 4), (22, 4, 6), (43, 3, 5), (14, 31, 3), (49, 29, 4)):   # sparks rising either side
            p.colour([R((x, y))], GLOW[c])
        return p
    return fix


# ---------------------------------------------------------------------------------------------------------------------
# The Keep Warden and the Drowned Warden (2026-12-25): the same square-on body as the Vault Warden's at their own sizes.
from pl4_finish import CRYSTAL, DROWN, LINEN, ROYAL, RUST, WEED, spl, tr  # noqa: E402

PAULD = [(15, 22), (19, 18), (25, 18.4), (27, 23), (25, 28), (19, 29), (15, 26)]


def _square_body(p, T, s, plate, back, lo, hi):
    """Legs, boots, body: the light from the upper left, so the leg and shoulder on our right are a tone down."""
    for nm, x, d in (("l", 26.0, 0.0), ("r", 36.0, 0.7)):
        p.part(f"leg_{nm}", Pix.m_tube(T((x, 44), (x, 51), (x, 57)), (9 * s, 7.5 * s)), plate, lo=lo - d, hi=hi - d)
        if not back:
            p.part(f"knee_{nm}", Pix.m_ell(*T((x, 50.5)), 3.0 * s, 2.6 * s), plate, lo=lo + 1.7, hi=min(7, hi + 1.5) - d, r=2)
        p.part(f"boot_{nm}", Pix.m_blob(T((x - 4.6, 56), (x + 4.4, 56), (x + 4.8, 61.6), (x - 5, 61.6)) if not back else
                                        T((x - 4.2, 55), (x + 4, 55), (x + 4.2, 60), (x - 4.4, 60))), plate, lo=lo + 0.2, hi=hi + 0.4 - d, r=2)
    p.part("torso", Pix.m_blob(T((22, 20), (31, 17.6), (40, 20), (41.4, 30), (39, 41), (31, 44), (23, 41), (20.6, 30))), plate, lo=lo - 0.3, hi=hi - 0.4, r=3)
    p.part("fauld", Pix.m_blob(T((22, 41), (31, 44), (40, 41), (41.4, 47), (31, 50), (20.6, 47))), plate, lo=lo, hi=hi - 0.4, r=2)


def _pauldrons(p, T, plate, lo):
    p.part("pauldron_r", Pix.m_blob(T(*MIR(PAULD))), plate, lo=lo - 0.6, hi=5.6, r=3)
    p.part("pauldron", Pix.m_blob(T(*PAULD)), plate, lo=lo, hi=7, r=3)


def _pauldron_trim(p, T, col, t):
    q = [(15, 26), (17, 28), (20, 29), (24, 29), (26, 28)]
    line(p, T(*q), col, t, on=["pauldron"])
    line(p, T(*MIR(q)), col, t - 1, on=["pauldron_r"])
    for g, on in ((lambda a: a, "pauldron"), (MIR, "pauldron_r")):
        p.stroke(T(*g([(16, 22), (21, 20), (26, 21)])), -1.6, on=[on])


def _mace(p, x):
    """The mace, upright beside him exactly as it stands in the east frame: foot, shaft, head and tip on the same rows."""
    p.part("mace_shaft", Pix.m_tube([(x, 41), (x, 20)], (2.6, 2.6), smooth=False), IRON, lo=3, hi=7, r=1)
    p.part("mace_bit", Pix.m_ell(x, 16.6, 4.6, 5.2), IRON, lo=2, hi=6.6, r=2)
    p.part("mace_tip", Pix.m_tube([(x, 11.6), (x, 9)], (2.2, 0.8), smooth=False), IRON, lo=3, hi=7, r=1)


def _mace_fix(p, x):
    for k in (-2.4, 0, 2.4):
        p.stroke([(x - 4, 16.6 + k), (x + 4, 16.6 + k)], -2.4, on=["mace_bit"])
    p.stroke([(x - 1, 12.6), (x - 1, 20.6)], 1.2, on=["mace_bit"])
    p.stroke([(x + 0.6, 39), (x + 0.6, 22)], -1.6, on=["mace_shaft"])


GX = (36, 39, 42, 45, 48, 51)                 # the portcullis's upright bars, facing us


def _gate_shape(g):
    return [g(q) for q in ((35, 27), (52.4, 27), (52.4, 50), (51, 55), (49.4, 50.4), (48, 55), (46.4, 50.4), (45, 55), (43.4, 50.4), (42, 55),
                           (40.4, 50.4), (39, 55), (37.4, 50.4), (36, 55), (35, 50))]


def _gate_fix(p, g, back):
    m = p.of("gate")
    for i, x0 in enumerate(GX):
        x = g((x0, 0))[0]
        for y in range(26, 56):
            if m[y, x]:
                p.tone[y, x] = (5.2 if x0 < 44 else 4.4) - (1.2 if back else 0)
                p.fixed[y, x] = True
    lo_, hi_ = min(g((35, 0))[0], g((52, 0))[0]), max(g((35, 0))[0], g((52, 0))[0])
    bars = [g((x0, 0))[0] for x0 in GX]
    for y in (30, 38, 46):
        for x in range(lo_, hi_ + 1):
            if m[y, x]:
                p.tone[y, x] = 5.4 - (1.2 if back else 0)
                p.fixed[y, x] = True
                if m[y + 1, x] and x not in bars:
                    p.tone[y + 1, x] = 0.4
        if not back:
            for x in bars:
                if m[y, x]:
                    p.set([(x, y)], STEEL, 7)


def _great_helm(p, T, plate, crest):
    p.part("helm", Pix.m_blob(T((24, 6), (31, 2.4), (38, 6), (39.4, 12), (37.6, 18), (31, 20), (24.4, 18), (22.6, 12))), plate, lo=2, hi=7, r=3)
    p.part("crest", Pix.m_blob(T(*crest)), ROYAL, lo=2, hi=6, r=1)


def keep_warden_south():
    """Facing us: the cross visor in the middle of the great helm, the length of portcullis on his left arm (our right)
    seen whole, the mace upright in his right hand, the key on the breast of the blue tabard."""
    p = Pix()
    s = 0.86
    T = tr(s, 29, 61)
    _square_body(p, T, s, STEEL, False, 1.6, 6)
    p.part("tabard", Pix.m_blob(T((25, 20), (31, 21.6), (37, 20), (38.4, 32), (38, 46), (31, 48.6), (24, 46), (23.6, 32))), ROYAL, lo=1.5, hi=5.4, r=3, sep=None)
    _pauldrons(p, T, STEEL, 2.8)
    _great_helm(p, T, STEEL, ((26.4, 4.4), (28, -0.6), (31, -2), (34, -0.6), (35.6, 4.4), (31, 5.6)))
    p.part("gate", Pix.m_poly(_gate_shape(lambda q: q)), IRON, lo=1, hi=3, r=2)
    _mace(p, 13)
    p.part("arm_near", Pix.m_tube([T((19, 26)), T((15, 31)), (13.6, 33.6)], (7 * s, 6 * s)), STEEL, lo=1.6, hi=6)
    p.part("hand_near", Pix.m_ell(13.2, 34.6, 2.8, 2.8), STEEL, lo=3, hi=7, r=1)
    return p


def _keep_trim(p, T, back):
    _pauldron_trim(p, T, GOLD, 5)
    p.stroke(T((25, 8), (24, 13), (25.6, 18)), 1.0, on=["helm"])
    line(p, T((23.6, 17), (31, 19.4), (38.4, 17)), GOLD, 5, on=["helm"])
    line(p, T((24, 46), (31, 48.6), (38, 46)), GOLD, 4.6, on=["tabard"])
    for x, t, nm in ((26, 5, "l"), (36, 4, "r")):
        line(p, T((x - 3, 56), (x, 55), (x + 3, 56)), GOLD, t, on=[f"boot_{nm}", f"leg_{nm}"])
        if not back:
            p.stroke(T((x - 4, 59), (x + 4, 59)), -1.4, on=[f"boot_{nm}"])


def keep_warden_south_fix(p):
    T = tr(0.86, 29, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    _keep_trim(p, T, False)
    hx, hy = R((31, 11))
    f = p.of("helm") & box(hx - 4, hy - 4, hx + 4, hy + 7)
    p.tone[f] = np.clip(p.tone[f], 3.8, 5.6)
    p.set([(hx + d, hy) for d in (-3, -2, -1, 0, 1, 2, 3)] + [(hx, hy + d) for d in (-1, 1, 2, 3, 4)], IRON, 0)       # the cross visor, whole
    p.set([(hx - 2, hy + 3), (hx + 2, hy + 3), (hx - 2, hy + 5), (hx + 2, hy + 5)], IRON, 0)                          # breathing holes
    # the gold key down the breast: bow, stem, two teeth
    kx, ky = R((30, 26))
    p.set([(kx - 1, ky - 1), (kx + 1, ky - 1), (kx, ky - 2), (kx, ky)], GOLD, 6)
    for d in range(1, 11):
        p.set([(kx, ky + d)], GOLD, 6 if d < 6 else 5)
    p.set([(kx + 1, ky + 8), (kx + 1, ky + 10), (kx + 2, ky + 10)], GOLD, 6)
    for pts in ([(26, 34), (25.6, 46)], [(35, 34), (35.4, 46)]):
        p.stroke(T(*pts), -1.4, on=["tabard"])
    _gate_fix(p, lambda q: q, False)
    _mace_fix(p, 13)
    return p


def keep_warden_north():
    """His back: the blue tabard's back panel with its gold hem, a belt with the gaoler's keys, the crest running down
    the back of the helm; the gate is held ahead of him on our left, half hidden, the mace upright on our right."""
    p = Pix()
    s = 0.86
    T = tr(s, 33, 61)
    G = lambda q: (62 - q[0], q[1])                                                # noqa: E731
    p.part("gate", Pix.m_poly(_gate_shape(G)), IRON, lo=0.8, hi=2.6, r=2)
    _mace(p, 49)
    p.part("arm_near", Pix.m_tube([T((43, 26)), T((47, 31)), (48.4, 33.6)], (7 * s, 6 * s)), STEEL, lo=1.0, hi=4.8)
    p.part("hand_near", Pix.m_ell(48.8, 34.6, 2.8, 2.8), STEEL, lo=2.4, hi=6.4, r=1)
    _square_body(p, T, s, STEEL, True, 1.6, 6)
    p.part("tabard", Pix.m_blob(T((24, 20), (31, 21), (38, 20), (39.4, 32), (39, 47), (31, 50), (23, 47), (22.6, 32))), ROYAL, lo=1.5, hi=5.4, r=3, sep=None)
    _pauldrons(p, T, STEEL, 2.8)
    _great_helm(p, T, STEEL, ((27, 4), (28.4, -0.8), (31, -2), (33.6, -0.8), (35, 4), (34, 10), (31, 14), (28, 10)))
    return p


def keep_warden_north_fix(p):
    T = tr(0.86, 33, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    _keep_trim(p, T, True)
    p.stroke(T((31, 0), (31, 12)), -1.4, on=["crest"])
    p.stroke(T((23, 39), (31, 41.4), (39, 39)), 0, on=["tabard"], absolute=0.6)     # the belt
    p.stroke(T((31, 23), (31, 38)), -1.4, on=["tabard"])
    for pts in ([(27, 24), (26, 38)], [(35, 24), (36, 38)], [(28, 43), (27, 48)], [(34, 43), (35, 48)]):
        p.stroke(T(*pts), -1.2, on=["tabard"])
    p.stroke(T((25, 23), (24.4, 37)), 1.0, on=["tabard"])
    kx, ky = R((34.8, 40.0))                                                          # the gaoler's keys at his belt
    for x, y, t in ((kx, ky, 6), (kx + 1, ky - 1, 6), (kx + 2, ky, 6), (kx + 1, ky + 1, 6), (kx, ky + 2, 5), (kx, ky + 3, 4), (kx + 2, ky + 2, 6), (kx + 2, ky + 3, 5)):
        p.set([(x, y)], GOLD, t)
    _gate_fix(p, lambda q: (62 - q[0], q[1]), True)
    _mace_fix(p, 49)
    return p


def _anchor(p, ax):
    """The anchor stood on its crown beside him, square to us: ring, stock, shaft, two flukes; the east frame's height."""
    p.part("fluke", Pix.m_tube(spl([(ax - 8.6, 48), (ax - 6.6, 54), (ax, 57.4), (ax + 6.6, 54), (ax + 8.6, 48)]), (3.4, 3.4)), RUST, lo=1, hi=5, r=2)
    p.part("fluke_a", Pix.m_poly([(ax - 11.6, 49.6), (ax - 8.8, 41.4), (ax - 5.2, 48.8)]), RUST, lo=1.5, hi=5.6, r=1)
    p.part("fluke_b", Pix.m_poly([(ax + 11.6, 49.6), (ax + 8.8, 41.4), (ax + 5.2, 48.8)]), RUST, lo=1.5, hi=5.2, r=1)
    p.part("anchor_shaft", Pix.m_tube([(ax, 18), (ax, 57)], (3.0, 3.0), smooth=False), RUST, lo=1.5, hi=5.6, r=1)
    p.part("stock", Pix.m_tube([(ax - 6, 21), (ax + 6, 21)], (2.6, 2.6), smooth=False), RUST, lo=2, hi=6.4, r=1)
    p.part("anchor_ring", ring(ax, 13.6, 3.3, 3.3, 1.5), RUST, lo=2, hi=6, r=1)
    p.part("weed_c", Pix.m_tube([(ax - 4.6, 22), (ax - 5.6, 26), (ax - 3.8, 30), (ax - 5.2, 34)], (2.6, 1.2)), WEED, lo=1.5, hi=5.6, r=1)


def _anchor_fix(p, ax):
    p.stroke([(ax + 1, 23), (ax + 1, 55)], -1.6, on=["anchor_shaft"])
    p.stroke([(ax - 9.6, 47.6), (ax - 8.6, 44)], 1.4, on=["fluke_a"])
    p.stroke([(ax + 9, 44), (ax + 10, 48)], -1.2, on=["fluke_b"])
    p.stroke([(ax - 6, 20.4), (ax + 5, 20.4)], 1.2, on=["stock"])


HELM_D = ((24.6, 5.4), (31, 3), (37.4, 5.4), (39.6, 11.6), (37.6, 18), (31, 20), (24.4, 18), (22.4, 11.6))


def drowned_warden_south():
    """Facing us: one cold light in the middle of the helm's slit, the anchor stood on its crown in his left hand (our
    right), his right arm hanging, weed over that shoulder."""
    p = Pix()
    s = 0.74
    T = tr(s, 24, 61)
    ax = 48
    _square_body(p, T, s, DROWN, False, 0.8, 5)
    _anchor(p, ax)
    p.part("arm_far", Pix.m_tube([T((43, 25)), T((49, 31)), (ax - 2, 36)], (6 * s, 5 * s)), DROWN, lo=0.5, hi=4)
    p.part("hand", Pix.m_ell(ax, 36.4, 3.0, 2.8), DROWN, lo=2.4, hi=6.4, r=1)
    _pauldrons(p, T, DROWN, 2.0)
    p.part("helm", Pix.m_blob(T(*HELM_D)), DROWN, lo=1.2, hi=6, r=3)
    p.part("arm_near", Pix.m_tube(T((18.6, 27), (16.4, 35), (17.4, 42)), (7 * s, 6 * s)), DROWN, lo=1.2, hi=5.4)
    p.part("hand_near", Pix.m_ell(*T((17.6, 44.6)), 2.8, 2.6), DROWN, lo=2.4, hi=6.4, r=1)
    p.part("weed_a", Pix.m_tube(T((23, 18), (19, 24), (21.6, 31), (19, 38)), (3.2, 1.4)), WEED, lo=1.5, hi=5.6, r=1)
    return p


def _drowned_trim(p, T, back):
    _pauldron_trim(p, T, RUST, 4.5)
    line(p, T((22, 46), (27, 48), (31, 49), (35, 48), (40, 46)), RUST, 4, on=["fauld"])
    p.stroke(T((23, 43), (31, 46), (39, 43)), -1.4, on=["fauld"])
    p.stroke(T((25, 7), (23.6, 12), (25, 17)), 1.0, on=["helm"])
    p.stroke(T((25, 5.6), (31, 4), (36, 5.4)), 1.2, on=["helm"])
    p.stroke(T((24, 15.4), (31, 17), (38, 15.4)), -1.6, on=["helm"])                 # the neck plate
    for x, t, nm in ((26, 4, "l"), (36, 3.2, "r")):
        line(p, T((x - 3, 56), (x, 55), (x + 3, 56)), RUST, t, on=[f"boot_{nm}", f"leg_{nm}"])
    for x, y in ((14, 62), (16, 61), (37, 61)):                                      # water running off him
        p.colour([(x + (0 if not back else 14), y)], DROWN[6])


def _barnacles(p, R, qs):
    for q in qs:
        x, y = R(q)
        p.set([(x, y)], LINEN, 6)
        p.set([(x + 1, y + 1)], DROWN, 0.5)


def drowned_warden_south_fix(p):
    T = tr(0.74, 24, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    _drowned_trim(p, T, False)
    hx, hy = R((31, 11.6))
    p.set([(hx + d, hy + e) for d in (-3, -2, -1, 0, 1, 2, 3) for e in (-1, 0)], DROWN, 0)       # the slit, and one light in it
    p.set([(hx, hy), (hx, hy - 1)], CRYSTAL, 7)
    p.set([(hx - 1, hy), (hx + 1, hy)], CRYSTAL, 4)
    p.set([(hx - 1, hy + 3), (hx + 1, hy + 3), (hx, hy + 2)], DROWN, 0)
    p.stroke(T((31, 22), (31, 41)), 1.0, on=["torso"])
    p.shade(box(R((36, 0))[0], R((0, 20))[1], R((42, 0))[0], R((0, 50))[1]), -0.8, on=["torso", "fauld"])
    _barnacles(p, R, ((27, 27), (34, 35), (28, 53)))
    _anchor_fix(p, 48)
    return p


def drowned_warden_north():
    """His back: weed hangs down it in three strands, the helm shows no light, the anchor stands ahead of him on our left."""
    p = Pix()
    s = 0.74
    T = tr(s, 38, 61)
    ax = 14
    _anchor(p, ax)
    p.part("arm_far", Pix.m_tube([T((19, 25)), T((13, 31)), (ax + 2, 36)], (6 * s, 5 * s)), DROWN, lo=1.0, hi=4.8)
    p.part("hand", Pix.m_ell(ax, 36.4, 3.0, 2.8), DROWN, lo=2.4, hi=6.4, r=1)
    p.part("arm_near", Pix.m_tube(T((43.4, 27), (45.6, 35), (44.6, 42)), (7 * s, 6 * s)), DROWN, lo=0.8, hi=4.6)
    p.part("hand_near", Pix.m_ell(*T((44.4, 44.6)), 2.8, 2.6), DROWN, lo=2, hi=5.8, r=1)
    _square_body(p, T, s, DROWN, True, 0.8, 5)
    _pauldrons(p, T, DROWN, 2.0)
    p.part("weed_a", Pix.m_tube(T((25, 17), (22, 26), (25, 35), (22, 45)), (3.6, 1.4)), WEED, lo=1.5, hi=5.6, r=1)
    p.part("weed_b", Pix.m_tube(T((37, 17), (39, 25), (36.4, 33), (38.4, 40)), (3.2, 1.2)), WEED, lo=1.2, hi=5, r=1)
    p.part("helm", Pix.m_blob(T(*HELM_D)), DROWN, lo=1.2, hi=6, r=3)
    p.part("weed_d", Pix.m_tube(T((30, 6), (31.6, 13), (30, 20), (32, 28), (30.6, 34)), (3.0, 1.2)), WEED, lo=1.5, hi=5.6, r=1)
    return p


def drowned_warden_north_fix(p):
    T = tr(0.74, 38, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    _drowned_trim(p, T, True)
    p.stroke(T((31, 22), (31, 41)), -1.4, on=["torso"])
    p.stroke(T((24, 24), (28, 30), (27, 38)), -1.0, on=["torso"])
    p.shade(box(R((36, 0))[0], R((0, 20))[1], R((42, 0))[0], R((0, 50))[1]), -0.8, on=["torso", "fauld"])
    _barnacles(p, R, ((28, 25), (34, 38), (37, 53)))
    _anchor_fix(p, 14)
    return p


DRAWN = {("vault_warden_east", "S"): (vault_warden_south, vault_warden_south_fix),
         ("vault_warden_east", "N"): (vault_warden_north, vault_warden_north_fix),
         ("ember_sprite_east", "S"): (ember_sprite_south, _ember_fix(True)),
         ("ember_sprite_east", "N"): (ember_sprite_north, _ember_fix(False)),
         ("keep_warden_east", "S"): (keep_warden_south, keep_warden_south_fix),
         ("keep_warden_east", "N"): (keep_warden_north, keep_warden_north_fix),
         ("drowned_warden_east", "S"): (drowned_warden_south, drowned_warden_south_fix),
         ("drowned_warden_east", "N"): (drowned_warden_north, drowned_warden_north_fix)}


def drawn(name, view):
    fn, fx = DRAWN[(name, view)]
    p = fn()
    p = fx(p) or p
    img = np.array(p.render("E"))
    img, _ = P.tidy(img, keep_spurs="ember" in name)
    return img


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in names:
        v = {"E": east(n), "W": west(n)}
        for d in "SN":
            if (n, d) in DRAWN:
                v[d] = drawn(n, d)
        Z = 5
        order = [d for d in "SENW" if d in v]
        sh = Image.new("RGBA", (len(order) * (64 * Z + 10) + 10, 64 * Z + 100), (150, 150, 150, 255))
        dr = ImageDraw.Draw(sh)
        for i, d in enumerate(order):
            x = 10 + i * (64 * Z + 10)
            dr.text((x, 4), f"{n.replace('_east', '').replace('_', ' ')}: {dict(S='south (new)', E='east (approved, untouched)', N='north (new)', W='west (new)')[d]}", fill=(0, 0, 0))
            im = Image.fromarray(np.ascontiguousarray(v[d]))
            sh.alpha_composite(im.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, 20))
            sh.alpha_composite(im, (x, 26 + 64 * Z))
            if d != "E":
                im.save(OUT / f"{n}_{d}.png")
        sh.convert("RGB").save(OUT / f"{n}_views.png")
        print(n, order, OUT / f"{n}_views.png")


if __name__ == "__main__":
    main(sys.argv[1:] or ["vault_warden_east", "ember_sprite_east"])
