#!/usr/bin/env python3
"""PL4, the east frames redrawn to face east (Jay, 2026-12-23: "certain aspects are drawn almost still facing the camera
instead of facing east like it is suppose to. the are concepts are good ideas, but it looks funny").

  python art/sketches/pl4_east.py [vault_warden_east]    # draws; sheet beside the frame sent back and Tibia's knights

The concept of each figure stands; its facing is redrawn whole, part by part (art/JAY_SAID.md, the PL4 entry): what is
carried shows its side or edge, the visor sits on the helm's east face, the chest is three-quarter. Each figure is a
new drawing under a new name (pl4_<name>_east); the frame that was sent to Jay and its locked project are left as
they are. Pictures hold Tibia looks beside ours and stay under .local/review/pl4/east/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pl4_finish as P  # noqa: E402
from pl4_finish import BRASS, CRIMSON, GLOW, GOLD, IRON, STEEL, Pix, box, fig, path, ring  # noqa: E402

OUT = P.ROOT / ".local" / "review" / "pl4" / "east"
KEY0, KEY1 = (34.0, 38.0), (9.0, 8.0)          # the key sword: from the near hand back over the near shoulder
DOOR = (50.5, 36.0, 4.6, 13.0)                 # the vault door on the far arm, seen nearly edge-on


def _along(t, off=0.0):
    dx, dy = KEY1[0] - KEY0[0], KEY1[1] - KEY0[1]
    n = math.hypot(dx, dy)
    return (KEY0[0] + dx * t + (-dy / n) * off * -1, KEY0[1] + dy * t + (dx / n) * off * -1)


@fig("vault_warden_east", [("cape", ["cape"]), ("door", ["arm_far", "door_edge", "door_rim", "door_face", "door_hub"]),
                           ("legs", ["leg_far", "boot_far", "leg_near", "boot_near", "knee_near"]),
                           ("body", ["pauldron_far", "torso", "fauld", "gorget", "pauldron"]),
                           ("helm", ["helm", "helm_top"]),
                           ("key", ["key_shaft", "key_bit", "arm_near", "hand_near", "key_bow"])])
def vault_warden_east():
    """The door bearer facing east: black plate seen three-quarter from his near side; the vault's round door on the
    far arm, held out ahead, shows as a narrow upright ellipse; the key sword lies back over the near shoulder, seen
    from its side; the helm is in profile, its keyhole visor on the east face."""
    p = Pix()
    p.part("cape", Pix.m_blob([(22, 17), (15, 24), (11, 36), (8, 50), (11, 57), (14, 53), (17, 58), (20, 54), (23, 57), (26, 40), (28, 22)]),
           CRIMSON, lo=1, hi=5, r=4)
    # the far arm reaches ahead into the back of the door
    p.part("arm_far", Pix.m_tube([(37, 23), (43, 27), (48, 32)], (6, 5)), IRON, lo=0.5, hi=4.2)
    cx, cy, rx, ry = DOOR
    p.part("door_edge", Pix.m_ell(cx - 2.2, cy, rx, ry), IRON, lo=1, hi=4.4, r=2)          # the slab's thickness
    p.part("door_rim", Pix.m_ell(cx, cy, rx, ry), BRASS, lo=2, hi=6.6, r=2)
    p.part("door_face", Pix.m_ell(cx + 0.3, cy, rx - 1.7, ry - 2.2), STEEL, lo=3, hi=6.4, r=2, sep="all")
    p.part("door_hub", Pix.m_ell(cx + 0.5, cy, 1.3, 2.6), GOLD, lo=3, hi=7, r=1)
    # legs: one behind the other, toes to the east
    p.part("leg_far", Pix.m_tube([(35, 44), (37, 50), (37, 54)], (8, 6.5)), IRON, lo=0.3, hi=3.6)
    p.part("boot_far", Pix.m_blob([(34, 53), (40, 52.4), (46.4, 55.6), (46.4, 58), (34, 58)]), IRON, lo=0.5, hi=4.4, r=2)
    p.part("leg_near", Pix.m_tube([(27, 44), (27.5, 51), (27.5, 57)], (9.5, 7.5)), IRON, lo=0.8, hi=5)
    p.part("knee_near", Pix.m_ell(29.5, 50.5, 3.2, 2.8), IRON, lo=2.5, hi=7, r=2)
    p.part("boot_near", Pix.m_blob([(23, 56), (30, 55.4), (37.6, 58.6), (37.6, 61.6), (23, 61.6)]), IRON, lo=1, hi=5.4, r=2)
    # the body, three-quarter: the flank faces us, the breast turns away to the east
    p.part("pauldron_far", Pix.m_ell(38.6, 21.2, 3.6, 3.6), IRON, lo=1, hi=4.4, r=2)
    p.part("torso", Pix.m_blob([(23, 20), (30, 17), (37.6, 19.6), (40.4, 29), (38.6, 41), (31, 44), (24, 42), (21, 31)]), IRON, lo=0.5, hi=4.6, r=4)
    p.part("fauld", Pix.m_blob([(22, 41), (31, 44), (39.6, 41), (41, 47), (32, 50), (21, 47)]), IRON, lo=0.8, hi=4.6, r=2)
    p.part("gorget", Pix.m_ell(32.4, 19.4, 6.0, 2.2), IRON, lo=2, hi=5, r=2)
    # the helm in profile: round behind, flat on top, the face plate jutting to the east
    p.part("helm", Pix.m_blob([(24, 6), (31, 3.6), (38, 4.8), (41.2, 9.6), (43, 14.4), (40, 18.6), (32.4, 20), (25.6, 18.4), (23.4, 12)]),
           IRON, lo=1.2, hi=6.4, r=3)
    p.part("helm_top", Pix.m_ell(31.4, 5.2, 6.6, 1.7), IRON, lo=4.5, hi=7, r=2)
    # the near shoulder, then the key laid back over it, then the arm that holds it
    p.part("pauldron", Pix.m_blob([(15, 21), (20, 17), (26, 18), (29, 23), (27, 28), (20, 29), (15, 26)]), IRON, lo=2, hi=7, r=3)
    p.part("key_shaft", Pix.m_tube([KEY0, KEY1], (2.6, 2.6), smooth=False), GOLD, lo=3, hi=7, r=1)
    bit = [_along(0.80), _along(0.80, 6.4), _along(0.86, 6.4), _along(0.86, 3.4), _along(0.91, 3.4), _along(0.91, 6.4),
           _along(0.985, 6.4), _along(0.985)]
    p.part("key_bit", Pix.m_poly(bit), GOLD, lo=2, hi=6.4, r=2)
    p.part("arm_near", Pix.m_tube([(21, 28), (23, 35), (30, 37.4)], (7, 6)), IRON, lo=1.2, hi=5.6)
    p.part("hand_near", Pix.m_ell(32.6, 36.6, 3.2, 3.2), IRON, lo=2.5, hi=7, r=2)
    bx, by = _along(-0.13)
    p.part("key_bow", ring(bx, by, 4.2, 4.2, 1.7), GOLD, lo=2, hi=7, r=2)
    return p


def vault_warden_east_fix(p):
    cx, cy, rx, ry = DOOR
    face = p.of("door_face")
    # the handwheel seen edge-on: an upright bar with a hub, its shadow to the right; rivets down the rim's near edge
    bar = Pix.m_px([(round(cx), y) for y in range(round(cy - 8), round(cy + 9))]) & face
    p.paint(bar, IRON)
    p.tone[bar] = 1.2
    p.fixed |= bar
    for y in range(round(cy - 10), round(cy + 11), 3):
        x = round(cx - (rx - 0.9) * math.sqrt(max(0, 1 - ((y - cy) / ry) ** 2)))
        if p.owner[y, x] == p.names["door_rim"]:
            p.set([(x, y)], BRASS, 0.6)
    p.stroke([(cx - 6.4, cy - 7), (cx - 6.8, cy), (cx - 6.4, cy + 7)], 1.2, on=["door_edge"])        # light on the slab's edge
    # the helm: the face plate turns from the light; the visor is a keyhole cut in the east face, seen from the side,
    # and nothing else on the side of the helm
    p.shade(box(37, 6, 44, 19), -1.2, on=["helm"])
    p.stroke([(36, 7), (37, 13), (36, 18)], 1.4, on=["helm"])                       # the plate's edge catches the light
    p.set([(38, 9), (39, 9), (40, 9), (38, 10), (41, 10), (39, 11), (41, 11), (39, 12), (41, 12), (39, 13), (41, 13), (39, 14), (41, 14), (40, 15)], IRON, 0)
    p.set([(39, 10), (40, 10), (40, 11), (40, 12), (40, 13), (40, 14)], GLOW, 4)
    p.set([(40, 10), (40, 11)], GLOW, 7)
    p.set([(39, 10), (40, 12)], GLOW, 6)
    # (no eye slit along the helm's side: two lit dots there read as eyes turned to the camera)
    p.set([(39, 17), (41, 17), (40, 18)], IRON, 0)                                  # breathing holes
    band = [(x, 7 if 27 <= x <= 36 else 6) for x in range(24, 41)]
    p.paint(Pix.m_px(band), GOLD, on=["helm"])
    p.stroke(band, 0, on=["helm"], absolute=5)
    p.set([(25, 6), (26, 6), (27, 7), (28, 7), (29, 7)], GOLD, 7)
    p.set([(38, 6), (39, 6), (40, 6)], GOLD, 3.5)
    p.set([(27, 11), (27, 14), (28, 17)], GOLD, 6)                                  # studs down the helm's near side
    p.stroke([(25, 9), (24, 13), (26, 18)], 1.0, on=["helm"])
    # the breast: its middle ridge sits well to the east; what is east of it turns from the light
    p.shade(box(36, 20, 42, 44), -1.0, on=["torso", "fauld"])
    p.stroke([(35, 22), (36, 31), (35, 41)], 1.2, on=["torso"])
    q = path([(27, 20), (32, 21), (38, 20)])
    p.paint(Pix.m_px(q), GOLD, on=["gorget", "torso"])
    p.stroke(q, 0, on=["gorget", "torso"], absolute=4.5)
    for pts, on, t in (([(15, 26), (17, 28), (20, 29), (24, 29), (27, 28)], ["pauldron"], 5),
                       ([(22, 46), (27, 48), (32, 49), (37, 48), (40, 46)], ["fauld"], 4.5),
                       ([(24, 56), (27, 55), (31, 56)], ["boot_near", "leg_near"], 5),
                       ([(35, 53), (38, 52), (41, 53)], ["boot_far", "leg_far"], 3.5)):
        q = path(pts)
        p.paint(Pix.m_px(q), GOLD, on=on)
        p.stroke(q, 0, on=on, absolute=t)
    p.stroke([(16, 22), (21, 20), (26, 21)], -1.8, on=["pauldron"])
    p.stroke([(15, 24), (21, 23), (27, 24)], -1.8, on=["pauldron"])
    p.set([(18, 20), (22, 19), (19, 25), (24, 26)], IRON, 7)
    p.stroke([(22, 43), (27, 45), (32, 46)], -1.4, on=["fauld"])
    p.stroke([(23, 59), (37, 59)], 1.2, on=["boot_near"])
    p.stroke([(35, 56), (46, 56)], 1.0, on=["boot_far"])
    p.set([(36, 60), (37, 60), (45, 57), (46, 57)], IRON, 6)                        # toe caps toward the east
    p.set([(32, 34), (34, 35), (35, 37)], IRON, 7)                                  # the gauntlet's knuckles
    # the key: a groove down the shaft, light on the bit's upper edge
    p.stroke([_along(0.2), _along(0.75)], -2, on=["key_shaft"])
    p.stroke([_along(0.81, 5.8), _along(0.98, 5.8)], 0, on=["key_bit"], absolute=7)
    for pts in ([(20, 24), (16, 36), (14, 51)], [(24, 30), (21, 42), (20, 53)]):
        p.stroke(pts, -1.4, on=["cape"])
    p.stroke([(17, 26), (13, 40), (10, 50)], 1.0, on=["cape"])
    return p


P.FIX["vault_warden_east"] = vault_warden_east_fix
P.LEAN["vault_warden_east"] = 0.3
P.RIGID["vault_warden_east"] = ["helm", "helm_top", "door_edge", "door_rim", "door_face", "door_hub", "key_bit", "key_bow"]
P.RIGID_WITH.update({"door_edge": "door_rim", "mace_bit": "mace_shaft", "mace_tip": "mace_shaft", "hand_near": "mace_shaft"})
# =====================================================================================================================
# the other three Jay sent back, redrawn the same way: the body three-quarter from its near side, the helm in profile,
# whatever is carried seen from its side or its edge
from pl4_finish import COAL, CRYSTAL, DROWN, LINEN, ROYAL, RUST, WEED, about, line, spl, tr  # noqa: E402


def east_body(p, T, s, plate, lo=0.8, hi=5.0):
    """The Vault Warden's east stance at another size: one leg behind the other, toes east, the flank toward us."""
    p.part("leg_far", Pix.m_tube(T((35, 44), (37, 50), (37, 54)), (8 * s, 6.5 * s)), plate, lo=lo - 0.5, hi=hi - 1.4)
    p.part("boot_far", Pix.m_blob(T((34, 53), (40, 52.4), (46.4, 55.6), (46.4, 58), (34, 58))), plate, lo=lo - 0.3, hi=hi - 0.6, r=2)
    p.part("leg_near", Pix.m_tube(T((27, 44), (27.5, 51), (27.5, 57)), (9.5 * s, 7.5 * s)), plate, lo=lo, hi=hi)
    p.part("knee_near", Pix.m_ell(*T((29.5, 50.5)), 3.2 * s, 2.8 * s), plate, lo=lo + 1.7, hi=7, r=2)
    p.part("boot_near", Pix.m_blob(T((23, 56), (30, 55.4), (37.6, 58.6), (37.6, 61.6), (23, 61.6))), plate, lo=lo + 0.2, hi=hi + 0.4, r=2)
    p.part("pauldron_far", Pix.m_ell(*T((38.6, 21.2)), 3.6 * s, 3.6 * s), plate, lo=lo + 0.2, hi=hi - 0.6, r=2)
    p.part("torso", Pix.m_blob(T((23, 20), (30, 17), (37.6, 19.6), (40.4, 29), (38.6, 41), (31, 44), (24, 42), (21, 31))), plate, lo=lo - 0.3, hi=hi - 0.4,
           r=max(2, round(4 * s)))
    p.part("fauld", Pix.m_blob(T((22, 41), (31, 44), (39.6, 41), (41, 47), (32, 50), (21, 47))), plate, lo=lo, hi=hi - 0.4, r=2)


def near_pauldron(p, T, s, plate, lo=2.0):
    p.part("pauldron", Pix.m_blob(T((15, 21), (20, 17), (26, 18), (29, 23), (27, 28), (20, 29), (15, 26))), plate, lo=lo, hi=7, r=max(2, round(3 * s)))


# ---------------------------------------------------------------------------------------------------------------------
MACE0, MACE1 = (39.0, 39.0), (39.0, 20.0)         # the mace, upright in the near hand: its foot, and where the head sits (Jay: "straight up and down")
GATE = [(42, 26), (47.4, 24), (48, 49), (46.6, 53.6), (45, 49.6), (43.4, 54.4), (42, 50.4)]      # the portcullis, nearly edge-on


@fig("keep_warden_east", [("gate", ["arm_far", "gate_edge", "gate"]),
                          ("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                          ("body", ["pauldron_far", "torso", "fauld", "tabard", "pauldron"]),
                          ("helm", ["helm", "crest"]),
                          ("mace", ["mace_shaft", "mace_bit", "mace_tip", "arm_near", "hand_near"])])
def keep_warden_east():
    """The gate, facing east: bright plate and the keep's blue seen from his near side; the length of portcullis on the
    far arm is held out ahead and shows its edge; the key mace hangs from the near hand, its head low behind him; the
    helm is in profile, a pointed visor to the east and the plume streaming back."""
    p = Pix()
    s = 0.86
    T = tr(s, 26, 61)
    p.part("arm_far", Pix.m_tube(T((37, 23), (43, 27), (49, 31)), (6 * s, 5 * s)), STEEL, lo=1, hi=4.6)
    p.part("gate_edge", Pix.m_poly([(x - 2.2, y + 0.6) for x, y in GATE]), IRON, lo=0.5, hi=2.4, r=1)
    p.part("gate", Pix.m_poly(GATE), IRON, lo=1, hi=3, r=1)
    east_body(p, T, s, STEEL, lo=1.6, hi=6)
    p.part("tabard", Pix.m_blob(T((26, 21), (31, 20), (37.4, 21), (40, 30), (39, 45), (32, 48.6), (26, 46.4), (24.6, 33))), ROYAL, lo=1.5, hi=5.4, r=3, sep=None)
    # the helm and crest exactly as on the frame Jay was shown first (Jay, 2026-12-23: "his helmet got pointy at the face")
    p.part("helm", Pix.m_blob(T((24, 6), (31, 2.4), (38, 5.4), (40.4, 12), (38.6, 18), (31.5, 20), (25, 18), (23.4, 12))), STEEL, lo=2, hi=7, r=3)
    p.part("crest", Pix.m_blob(T((22, 4), (27, -1), (33, -1.6), (37, 2), (31, 1.6), (26, 4.6))), ROYAL, lo=2, hi=6, r=1)
    near_pauldron(p, T, s, STEEL, lo=2.8)
    # the mace points east (Jay: "needs to have his mace pointing east"): out of the near hand, ahead of him, across the gate
    p.part("mace_shaft", Pix.m_tube([MACE0, MACE1], (2.6, 2.6), smooth=False), IRON, lo=3, hi=7, r=1)
    p.part("mace_bit", Pix.m_ell(MACE1[0], MACE1[1] - 3.4, 4.6, 5.2), IRON, lo=2, hi=6.6, r=2)
    p.part("mace_tip", Pix.m_tube([(MACE1[0], MACE1[1] - 8.4), (MACE1[0], MACE1[1] - 11)], (2.2, 0.8), smooth=False), IRON, lo=3, hi=7, r=1)
    p.part("arm_near", Pix.m_tube([T((21, 28)), T((25, 36)), (MACE0[0] - 5.4, MACE0[1] - 4.6)], (7 * s, 6 * s)), STEEL, lo=1.6, hi=6)
    p.part("hand_near", Pix.m_ell(MACE0[0] - 2.2, MACE0[1] - 5, 2.8, 2.8), STEEL, lo=3, hi=7, r=1)
    return p


def keep_warden_east_fix(p):
    T = tr(0.86, 26, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    # the great helm turned east: the cross visor sits on its east face, so it shows narrow (a short sight, a longer
    # breath slit under it), and nothing on the helm's side; the face plate keeps the first frame's mid steel
    hx, hy = R((38.4, 11))
    import pixkit as K
    E = (lambda a: a[:, ::-1]) if K.FLIP else (lambda a: a)      # arrays seen in the east drawing's own columns, so the
    f = p.of("helm") & E(box(hx - 4, hy - 7, hx + 5, hy + 9))    # west view (laid mirrored) gets the same details
    p.tone[f] = np.clip(p.tone[f], 3.6, 5.4)
    p.set([(hx - 1, hy), (hx, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1), (hx, hy + 2), (hx, hy + 3)], IRON, 0)
    p.set([(hx + 1, hy + 5), (hx - 1, hy + 6)], IRON, 0)
    p.stroke(T((25, 9), (24, 13), (26, 18)), 1.0, on=["helm"])
    line(p, T((24, 17), (31, 19.4), (39, 17)), GOLD, 5, on=["helm"])
    # the portcullis from its edge: two bars up it, three cross bars, a rivet where they meet
    g, tone, fixed = E(p.of("gate")), E(p.tone), E(p.fixed)
    yy, xx = np.indices((64, 64))
    for x, t in ((43, 5.6), (46, 4.6)):
        m = g & (xx == x)
        tone[m] = t
        fixed[m] = True
    for y0 in (29, 37, 45):
        for x in range(41, 49):
            y = y0 - round((x - 42) / 3)
            if g[y, x]:
                tone[y, x] = 5.6
                fixed[y, x] = True
                if g[y + 1, x] and x not in (43, 46):
                    tone[y + 1, x] = 0.4
        for x in (43, 46):
            p.set([(x, y0 - round((x - 42) / 3))], STEEL, 7)
    # the tabard seen three-quarter: the breast is the narrow strip to the east, with the gold key on it
    p.stroke(T((35.4, 22), (36.2, 33), (35.4, 46)), -1.0, on=["tabard"])        # the fold where the breast turns east (no shade laid over the blue)
    line(p, T((38, 27), (38.2, 37)), GOLD, 6, on=["tabard"])
    p.set([R((37, 25.4)), R((39.2, 25.4))], GOLD, 6)
    line(p, T((26, 46.4), (32, 48.6), (39, 45)), GOLD, 4.6, on=["tabard"])
    p.stroke(T((29.6, 34), (29, 47)), -1.6, on=["tabard"])                      # the slit at his side
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.6, on=["pauldron"])
    p.stroke(T((15, 24), (21, 23), (27, 24)), -1.6, on=["pauldron"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), GOLD, 5, on=["pauldron"])
    line(p, T((24, 56), (27, 55), (31, 56)), GOLD, 5, on=["boot_near", "leg_near"])
    line(p, T((35, 53), (38, 52), (41, 53)), GOLD, 3.6, on=["boot_far", "leg_far"])
    p.stroke(T((23, 59), (37, 59)), -1.4, on=["boot_near"])
    # the mace: dark cuts between lit flanges, a groove down the shaft
    mx, my = MACE1[0], MACE1[1] - 3.4
    for k in (-2.4, 0, 2.4):                               # the flanges lie across the upright head
        p.stroke([(mx - 4, my + k), (mx + 4, my + k)], -2.4, on=["mace_bit"])
    p.stroke([(mx - 1, my - 4), (mx - 1, my + 4)], 1.2, on=["mace_bit"])
    p.stroke([(MACE0[0] + 0.6, MACE0[1] - 2), (MACE1[0] + 0.6, MACE1[1] + 2)], -1.6, on=["mace_shaft"])
    kx, ky = R((28, 43.6))                                                       # the gaoler's keys at his belt
    for x, y, t in ((kx, ky, 6), (kx + 1, ky - 1, 6), (kx + 2, ky, 6), (kx + 1, ky + 1, 6), (kx, ky + 2, 5), (kx, ky + 3, 4), (kx + 2, ky + 2, 6), (kx + 2, ky + 3, 5)):
        p.set([(x, y)], GOLD, t)
    return p


# ---------------------------------------------------------------------------------------------------------------------
ANCH0, ANCH1 = (33.6, 17.0), (51.6, 57.0)      # the anchor's shaft: its ring end by his far shoulder, its crown on the ground ahead


def _anch(t, off=0.0):
    dx, dy = ANCH1[0] - ANCH0[0], ANCH1[1] - ANCH0[1]
    n = math.hypot(dx, dy)
    return (ANCH0[0] + dx * t - dy / n * off, ANCH0[1] + dy * t + dx / n * off)


@fig("drowned_warden_east", [("anchor", ["fluke", "fluke_a", "fluke_b", "anchor_shaft", "stock", "anchor_ring", "weed_c"]),
                             ("legs", ["leg_far", "boot_far", "leg_near", "knee_near", "boot_near"]),
                             ("body", ["arm_far", "hand", "pauldron_far", "torso", "fauld", "pauldron", "arm_near", "hand_near"]),
                             ("helm", ["weed_b", "helm"]), ("weed", ["weed_a"])])
def drowned_warden_east():
    """Weed and anchor, facing east: the anchor stands on its crown ahead of him, leaned back into his far hand, its
    arms in the line he faces (so it shows its side: one fluke toward him, one away) and its stock end-on as a knob;
    the helm is in profile with its one cold light on the east face; weed trails off his back."""
    p = Pix()
    s = 0.74
    T = tr(s, 25, 61)
    arc = spl([_anch(0.82, 7.4), _anch(0.94, 5.4), _anch(1.0), _anch(0.97, -5.4), _anch(0.85, -7.6)])
    p.part("fluke", Pix.m_tube(arc, (3.4, 3.4)), RUST, lo=1, hi=5, r=2)
    a, b = _anch(0.82, 7.4), _anch(0.85, -7.6)
    p.part("fluke_a", Pix.m_poly([(a[0] - 2.8, a[1] + 2.6), (a[0] + 0.6, a[1] - 6.4), (a[0] + 3.6, a[1] + 1.6)]), RUST, lo=1.5, hi=5.6, r=1)
    p.part("fluke_b", Pix.m_poly([(b[0] + 3.0, b[1] + 2.4), (b[0] + 0.4, b[1] - 6.4), (b[0] - 3.4, b[1] + 1.6)]), RUST, lo=1.5, hi=5.6, r=1)
    p.part("anchor_shaft", Pix.m_tube([ANCH0, ANCH1], (3.0, 3.0), smooth=False), RUST, lo=1.5, hi=5.6, r=1)
    p.part("stock", Pix.m_ell(*_anch(0.1), 2.3, 2.3), RUST, lo=2, hi=6.4, r=1)                         # end-on
    rx, ry = _anch(-0.085)
    p.part("anchor_ring", ring(rx, ry, 3.3, 3.3, 1.5), RUST, lo=2, hi=6, r=1)
    wx, wy = _anch(0.2)
    p.part("weed_c", Pix.m_tube([(wx - 1, wy), (wx - 2.6, wy + 5), (wx - 0.6, wy + 9), (wx - 2.4, wy + 13)], (2.6, 1.2)), WEED, lo=1.5, hi=5.6, r=1)
    east_body(p, T, s, DROWN, lo=0.8, hi=5)
    hx, hy = _anch(0.5)
    p.part("arm_far", Pix.m_tube([T((37, 23)), T((42, 30)), (hx - 2, hy)], (6 * s, 5 * s)), DROWN, lo=0.5, hi=4, under=["torso", "pauldron_far"]) \
        if False else p.part("arm_far", Pix.m_tube([T((38, 24)), ((T((38, 24))[0] + hx) / 2, hy - 0.6), (hx - 2, hy)], (6 * s, 5 * s)), DROWN, lo=0.5, hi=4)
    p.part("hand", Pix.m_ell(hx, hy, 3.0, 2.8), DROWN, lo=2.4, hi=6.4, r=1)
    p.part("weed_b", Pix.m_tube(T((25, 9), (20, 15), (21.6, 22), (19, 28)), (3.0, 1.2)), WEED, lo=1.5, hi=5.6, r=1)
    p.part("helm", Pix.m_blob(T((24, 6), (31, 3.4), (38, 4.8), (41.6, 9.6), (43.4, 14.4), (40, 18.6), (32.4, 20), (25.6, 18.4), (23.4, 12))), DROWN, lo=1.2, hi=6, r=3)
    near_pauldron(p, T, s, DROWN, lo=2.0)
    p.part("arm_near", Pix.m_tube(T((21, 28), (21, 36), (24.6, 43)), (7 * s, 6 * s)), DROWN, lo=1.2, hi=5.4)
    p.part("hand_near", Pix.m_ell(*T((25.6, 45)), 2.8, 2.6), DROWN, lo=2.4, hi=6.4, r=1)
    p.part("weed_a", Pix.m_tube(T((18, 19), (15, 28), (18, 37), (15, 46)), (3.2, 1.4)), WEED, lo=1.5, hi=5.6, r=1)
    return p


def drowned_warden_east_fix(p):
    T = tr(0.74, 25, 61)
    R = lambda q: tuple(round(v) for v in T(q))                                    # noqa: E731
    # the helm in profile: the face plate turns from the light; one cold light in a slit on the east face
    p.shade(Pix.m_poly(T((37.6, 5), (44, 9), (44, 19), (37, 19))), -1.0, on=["helm"])
    p.stroke(T((36.6, 7), (37.4, 13), (36.4, 18)), 1.2, on=["helm"])
    ex, ey = R((40.6, 11.6))
    p.set([(ex - 1, ey), (ex, ey), (ex + 1, ey), (ex - 1, ey - 1), (ex, ey - 1), (ex + 1, ey - 1)], DROWN, 0)
    p.set([(ex, ey)], CRYSTAL, 7)
    p.set([(ex + 1, ey)], CRYSTAL, 4)
    p.set([R((40.4, 16)), R((42, 17.4))], DROWN, 0)
    p.stroke(T((25, 8), (24, 13), (26, 18)), 1.0, on=["helm"])
    p.stroke(T((24, 6), (31, 4.6), (37, 5.6)), 1.2, on=["helm"])
    p.stroke(T((23.6, 14.6), (31, 16.6), (37, 15.6)), -1.6, on=["helm"])         # the neck plate
    # the breast is to the east and in shade
    p.shade(Pix.m_poly(T((36, 20), (42, 20), (42, 44), (35.4, 44))), -1.0, on=["torso", "fauld"])
    p.stroke(T((35, 22), (36, 31), (35, 41)), 1.0, on=["torso"])
    for q in ((25, 26), (31, 33), (27, 53)):                                     # barnacles: a pale dot and its shadow
        x, y = R(q)
        p.set([(x, y)], LINEN, 6)
        p.set([(x + 1, y + 1)], DROWN, 0.5)
    line(p, T((22, 46), (27, 48), (32, 49), (37, 48), (40, 46)), RUST, 4, on=["fauld"])
    line(p, T((15, 26), (17, 28), (20, 29), (24, 29), (27, 28)), RUST, 4.5, on=["pauldron"])
    line(p, T((24, 56), (27, 55), (31, 56)), RUST, 4, on=["boot_near", "leg_near"])
    p.stroke(T((16, 22), (21, 20), (26, 21)), -1.6, on=["pauldron"])
    p.stroke(T((22, 43), (27, 45), (32, 46)), -1.4, on=["fauld"])
    p.stroke(T((23, 59), (37, 59)), 1.0, on=["boot_near"])
    # the anchor: a dark side down the shaft, light on the fluke that faces the sky
    p.stroke([_anch(0.16, 1), _anch(0.96, 1)], -1.6, on=["anchor_shaft"])
    p.stroke([_anch(0.84, 7), _anch(0.94, 5)], 1.4, on=["fluke"])
    p.stroke([_anch(0.96, -4.6), _anch(0.87, -7)], -1.0, on=["fluke"])
    sx, sy = (round(v) for v in _anch(0.1))
    p.set([(sx, sy)], RUST, 0.6)                                                 # the stock's end grain
    p.set([(sx - 1, sy - 1)], RUST, 7)
    for x, y in ((16, 61), (18, 62), (49, 60)):                                  # water running off him
        p.colour([(x, y)], DROWN[6])
    return p


# ---------------------------------------------------------------------------------------------------------------------
@fig("ember_sprite_east", [("shadow", ["shadow"]), ("hand_far", ["hand_b"]), ("flame", ["flame_out", "flame_mid", "flame_core"]),
                           ("cage", ["base", "cap", "handle", "bar_a", "bar_b", "bar_c", "latch"]), ("hand_near", ["hand_a"])])
def ember_sprite_east():
    """The caged flame, facing east: the fire streams back to the west as it drifts, its one coal eye looks out
    between the east bars, and both ember hands reach ahead of the cage, the far one smaller and dimmer."""
    p = Pix()
    U = about(0.74, 32)
    p.part("shadow", Pix.m_ell(33, 60, 5.4, 1.8), COAL, flat=0, sep=None)
    p.part("hand_b", Pix.m_ell(*U((50.6, 35.4)), 2.0, 2.0), GLOW, lo=1.5, hi=5, r=1)
    p.part("handle", ring(32, 36.2, 3.2, 3.4, 1.3) & box(0, 0, 63, 36), IRON, lo=3, hi=7, r=1)
    p.part("flame_out", Pix.m_blob(U((26, 46), (24, 38), (25, 30), (20, 24), (13, 17), (21, 19), (18, 9), (26, 15), (28, 7), (32, 17), (38, 25),
                                      (40, 38), (38, 46), (32, 48))), GLOW, lo=1.5, hi=3.4, r=2)
    p.part("flame_mid", Pix.m_blob(U((28, 46), (27, 38), (28, 30), (24, 23), (28, 25), (26, 16), (31, 23), (35, 30), (37, 39), (35, 46))), GLOW, flat=4.6, sep=None)
    p.part("flame_core", Pix.m_blob(U((30, 46), (30, 40), (31, 34), (31, 29), (34.6, 35), (35.4, 41), (34.6, 46))), GLOW, flat=7, sep=None)
    p.part("cap", Pix.m_blob(U((24, 31), (32, 27.6), (40, 31), (40.6, 33), (23.4, 33))), IRON, lo=3, hi=7, r=2, sep=None)
    p.part("base", Pix.m_blob(U((23.4, 46), (40.6, 46), (39, 50.4), (32, 52), (25, 50.4))), IRON, lo=2, hi=6, r=2, sep=None)
    for nm, x in (("bar_a", 24.6), ("bar_b", 29.4), ("bar_c", 39.4)):            # the cage turned: its east side stands open between two bars
        p.part(nm, Pix.m_tube(U((x, 32), (x, 47)), (1.2, 1.2)), IRON, flat=5 if nm == "bar_a" else 3.4, sep=None)
    p.part("latch", Pix.m_tube(U((40.4, 38.6), (43, 38.6)), (1.2, 1.2), smooth=False), IRON, flat=5, sep=None)
    p.part("hand_a", Pix.m_ell(*U((47, 43.4)), 2.7, 2.7), GLOW, lo=2.4, hi=7, r=1)
    return p


def ember_sprite_east_fix(p):
    U = about(0.74, 32)
    R = lambda q: tuple(round(v) for v in U(q))                                    # noqa: E731
    ex, ey = R((36, 40))
    p.set([(ex, ey), (ex, ey - 1)], COAL, 0)                                     # one coal eye, on the east side of the fire
    p.set([(ex - 1, ey - 2), (ex, ey - 2)], GLOW, 7)
    p.stroke(U((25, 32), (39, 32)), -1.8, on=["cap"])
    p.stroke(U((26, 30), (31, 28.4)), 1.0, on=["cap"])
    p.set(U((32, 51), (32, 52)), IRON, 2)
    p.colour(U((32, 53), (32, 54)), IRON[4])
    for x, y, c in ((14, 28, 5), (9, 20, 4), (12, 11, 6), (20, 4, 5), (6, 30, 3), (17, 33, 4)):      # sparks left behind it
        p.colour([R((x, y))], GLOW[c])
    p.set([R((46.4, 42.6)), R((50.2, 34.8))], GLOW, 7)
    p.set([R((48.6, 45))], GLOW, 1.5)
    return p


for _n, _f, _k, _r in (("keep_warden_east", keep_warden_east_fix, 0.3, ["helm", "crest", "mace_shaft", "mace_bit", "mace_tip", "hand_near"]),
                       ("drowned_warden_east", drowned_warden_east_fix, 0.4,
                        ["helm", "fluke", "fluke_a", "fluke_b", "anchor_shaft", "stock", "anchor_ring", "weed_c"]),
                       ("ember_sprite_east", ember_sprite_east_fix, 0.0, [])):
    P.FIX[_n] = _f
    P.LEAN[_n] = _k
    P.RIGID[_n] = _r

SENT_BACK = {"vault_warden_east": "vault_warden", "keep_warden_east": "keep_warden", "drowned_warden_east": "drowned_warden",
             "ember_sprite_east": "ember_sprite"}
TIBIA_BESIDE = {"ember_sprite_east": (49,)}


def cells_for(name):
    import construct as C
    new = Image.open(P.OUT / f"{name}_E.png").convert("RGBA")
    OUT.mkdir(parents=True, exist_ok=True)
    new.save(OUT / f"{name}_E.png")
    cells = [(f"{name[:-5].replace('_', ' ')}: redrawn to face east", new),
             ("the frame Jay sent back", Image.open(P.OUT / f"{SENT_BACK[name]}_E.png").convert("RGBA"))]
    for lid in TIBIA_BESIDE.get(name, (131,)):
        f = Image.fromarray(C.tibia_look(lid).frames["E"][0])
        c = Image.new("RGBA", (64, 64))
        c.alpha_composite(f, (64 - f.width, 64 - f.height))
        cells.append((f"Tibia look {lid} facing east (comparison only)", c))
    return cells


def sheet_many(names, out):
    sys.path.insert(0, str(P.ROOT / "art" / "workbench"))
    Z = 5
    rows = [cells_for(n) for n in names]
    cw, rh = 64 * Z + 12, 64 * Z + 64 + 36
    sh = Image.new("RGBA", (3 * cw + 12, len(rows) * rh + 8), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    for j, cells in enumerate(rows):
        for i, (label, im) in enumerate(cells):
            x, y = 12 + i * cw, 4 + j * rh
            d.text((x, y), label, fill=(0, 0, 0))
            sh.alpha_composite(im.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, y + 14))
            sh.alpha_composite(im, (x + 130, y + 18 + 64 * Z))
    sh.convert("RGB").save(OUT / out)
    print(OUT / out)


THREE = ["keep_warden_east", "drowned_warden_east", "ember_sprite_east"]



def sheet(name):
    sys.path.insert(0, str(P.ROOT / "art" / "workbench"))
    import construct as C
    OUT.mkdir(parents=True, exist_ok=True)
    new = Image.open(P.OUT / f"{name}_E.png").convert("RGBA")
    new.save(OUT / f"{name}_E.png")
    cells = [("redrawn to face east", new), ("the frame Jay sent back", Image.open(P.OUT / f"{SENT_BACK[name]}_E.png").convert("RGBA"))]
    for lid in (131, 134):
        f = Image.fromarray(C.tibia_look(lid).frames["E"][0])
        c = Image.new("RGBA", (64, 64))
        c.alpha_composite(f, (64 - f.width, 64 - f.height))
        cells.append((f"Tibia look {lid} facing east (comparison only)", c))
    Z = 6
    sh = Image.new("RGBA", (len(cells) * (64 * Z + 12) + 12, 64 * Z + 64 + 40), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(cells):
        x = 12 + i * (64 * Z + 12)
        d.text((x, 4), label, fill=(0, 0, 0))
        sh.alpha_composite(im.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, 18))
        sh.alpha_composite(im, (x + 160, 22 + 64 * Z))
    sh.convert("RGB").save(OUT / f"{name}.png")
    print(OUT / f"{name}.png")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--three" in sys.argv:
        for n in args or THREE:
            P.build(n)
        sheet_many(THREE, "pl4_three_east.png")
    else:
        for n in args or ["vault_warden_east"]:
            P.build(n)
            sheet(n)
