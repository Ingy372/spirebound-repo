"""Trap Mimic: the treasure chest that bites, in the Underkeep's deeper wings (gen_monsters.py: 2200 health, 1100
experience, hits hard, pays well). A money monster (roadmap N6). Until now it wore Tibia's tortoise (look 197).

One animal (art/DETAIL_RULES.md rule 2): a coffer-beast. The chest IS its shell and skull: the lid is its upper jaw,
the body its lower jaw and belly, and it scuttles on six jointed legs like a spider crab under a stone.

Identity (art/CRAWLER_RULES.md step 1):
  Coat:      a cold grey-green oak coffer gone damp in the dark, bound in verdigris-green copper bands with corner caps
             and rivets, moss on the lid; a broken black padlock hanging off the hasp. (Tibia's chests are brown oak
             and gold; the Paymaster's strongbox is warm oak and brass.)
  Signature: the lid gaping as a jaw: rows of pale teeth on both rims, a deep red maw, a fat purple tongue lolling
             over the front with a gold coin stuck to it, and two small yellow eyes glinting in the gap under the lid.
  Attitude:  greedy and twitchy: it chomps as it scuttles, the lid clapping, the tongue swinging.
Look-alike: its borrowed look, Tibia's tortoise (a low shell on stumpy legs), is the size bar; ours is a chest with a
mouth, nothing like a shell.

Detail (art/DETAIL_RULES.md):
  1. A coffer-beast: a domed lid with planks, copper bands, corner caps and rivets; a hasp and broken padlock; teeth
     on both rims, the maw, the tongue, two eyes; six legs in two segments with pale claw tips; moss; coins.
  3. No smooth balls: the chest and lid are boxes (flat planes catch light), the dome a flattened half-shape.
  4. Lines: plank seams along the front and sides and across the lid.
  5. Marks in three sizes: big bands and moss, medium lock and caps, small rivets, teeth, coins, eye glints.
  7. Rims: the copper bands round every edge, a pale lip on the maw.
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector

NAME = "trap_mimic"
WALK_FRAMES = 8
PALETTE = "trap_mimic"
HEIGHT_SHEAR = 0.30
LEAN = 0.0
REFERENCE = "look_197.png"   # its borrowed look, Tibia's tortoise (comparison only, never shipped)
SIZE = 1.55
GROUND_STRETCH = 1.0
AUTO_PLACE = (1, 1)
LEG_PARTS = ["leg_a", "leg_b", "claw"]
HEAD_PARTS = ["maw", "teeth", "tongue", "eye"]
SIGNATURE = ["band"]          # from behind it must look like a plain chest (that is the trap); the teeth show S, E, W
CHECK = {"size": (0.85, 1.60), "head": 0.04, "legs_side": 0.03, "legs_updown": 0.02, "eye": 1}
PIXEL_RULES = {
    "weight": {"eye": 9.0, "teeth": 3.4, "tongue": 2.0, "maw": 1.6, "band": 2.6, "rivet": 3.5, "lock": 3.0, "plank": 3.0,
               "coin": 4.0, "moss": 1.6, "claw": 3.0, "leg_a": 1.4, "leg_b": 1.4, "box": 1.2, "lip": 3.0},
    "thin": {"eye": 2, "teeth": 2, "band": 2, "rivet": 2, "lock": 2, "plank": 2, "coin": 2, "claw": 2, "lip": 2},
    "soft": [["box", "plank", "moss"], ["band", "rivet"], ["maw", "tongue", "lip"]],
    "no_outline": [],
    "fur": [],
    "texture": {"box": [0.55, 0.35], "moss": [0.7, 0.4], "leg_a": [0.3, 0.0], "leg_b": [0.3, 0.0], "band": [0.25, 0.0]},
    "bands": [0.34, 0.45, 0.55, 0.64, 0.73, 0.82, 0.90],
    "selout": ["box", "band", "leg_a", "leg_b"],
}

PARTS = ["none", "box", "plank", "band", "rivet", "lock", "maw", "lip", "teeth", "tongue", "eye", "leg_a", "leg_b",
         "claw", "coin", "moss"]

L, W, H = 0.42, 0.34, 0.15          # the coffer's body: length (x), width (y), height (z)
LIFT = 0.075                       # how high its legs carry it
TEETH = 6
LEGS = [(0.13, 0.0), (0.0, 0.5), (-0.13, 0.0)]   # (x along the side, gait phase): a tripod gait with the other side


def build(model_cls, facing):
    m = model_cls(facing, PARTS)
    m.box("body", "box", size=(L, W, H))
    m.box("lid", "box", size=(L + 0.02, W + 0.02, 0.06))
    m.ellipsoid("dome", "box", radii=(L / 2 + 0.005, W / 2 + 0.006, 0.050), segments=10, rings=5)
    m.box("maw", "maw", size=(L - 0.05, W - 0.05, 0.02))
    m.box("maw_back", "maw", size=(0.02, W - 0.05, 0.10))
    m.box("maw_lid", "maw", size=(L - 0.04, W - 0.04, 0.012))      # the red underside of the lid: the roof of its mouth
    m.tube("lip_up", "lip", points=4)
    m.tube("lip", "lip", points=4)
    for i in range(TEETH):
        m.cone(f"tooth_lo{i}", "teeth", segments=4)
        m.cone(f"tooth_up{i}", "teeth", segments=4)
    m.tube("tongue", "tongue", points=5)
    m.ellipsoid("tongue_tip", "tongue", radii=(0.030, 0.040, 0.012), segments=8, rings=5)
    m.ellipsoid("coin0", "coin", radii=(0.018, 0.018, 0.005), segments=8, rings=4)
    m.ellipsoid("coin1", "coin", radii=(0.016, 0.016, 0.005), segments=8, rings=4)
    m.ellipsoid("coin2", "coin", radii=(0.016, 0.016, 0.005), segments=8, rings=4)
    for k in ("l", "r"):
        m.ellipsoid(f"eye_{k}", "eye", radii=(0.020, 0.024, 0.020), segments=6, rings=4)
    # copper bands: two round the body, two over the lid, caps on the four front/back corners
    for i in range(2):
        m.box(f"band{i}", "band", size=(0.030, W + 0.016, H + 0.012))
        m.box(f"lidband{i}", "band", size=(0.030, W + 0.030, 0.070))
    for i in range(4):
        m.box(f"cap{i}", "band", size=(0.040, 0.040, H + 0.016))
    for i in range(8):
        m.ellipsoid(f"rivet{i}", "rivet", radii=(0.010, 0.010, 0.010), segments=6, rings=4)
    for i in range(3):
        m.tube(f"plank{i}", "plank", points=2)
    m.tube("lidplank", "plank", points=2)
    # the hasp and the broken padlock
    m.box("hasp", "lock", size=(0.012, 0.040, 0.060))
    m.box("padlock", "lock", size=(0.020, 0.050, 0.050))
    m.tube("shackle", "lock", points=4)
    m.ellipsoid("moss0", "moss", radii=(0.060, 0.045, 0.016), segments=8, rings=4)
    m.ellipsoid("moss1", "moss", radii=(0.036, 0.030, 0.014), segments=8, rings=4)
    for side in ("l", "r"):
        part = "leg_a" if side == "l" else "leg_b"
        for i in range(len(LEGS)):
            m.capsule(f"thigh_{side}{i}", part, segments=6)
            m.capsule(f"shin_{side}{i}", part, segments=6)
            m.cone(f"claw_{side}{i}", "claw", segments=4)
    return m


def pose(m, t):
    a = 0.0 if t is None else 2 * math.pi * t
    moving = t is not None
    bob = 0.010 * abs(math.sin(2 * a)) if moving else 0.0
    rock = 0.04 * math.sin(2 * a) if moving else 0.0             # it rolls a little side to side as it scuttles
    base = Vector((0.0, 0.0, LIFT + H / 2 + bob))
    rot = Euler((rock, 0.0, 0.0))
    R = rot.to_matrix()

    def at(v):
        return base + R @ Vector(v)

    for name in ("body",):
        o = m.objects[name]
        o.location = base
        o.rotation_mode = "XYZ"
        o.rotation_euler = rot
    # the lid: hinged at the back top edge, gaping; it claps as it moves
    gape = 1.15 + (0.12 * math.sin(2 * a + 0.8) if moving else 0.0)
    hinge = at((-L / 2, 0.0, H / 2))
    LR = Euler((rock, -gape, 0.0)).to_matrix()
    lid_c = hinge + LR @ Vector((L / 2 + 0.01, 0.0, 0.030))
    for name, off in (("lid", (0.0, 0.0, 0.0)), ("dome", (0.0, 0.0, 0.028))):
        o = m.objects[name]
        o.location = lid_c + LR @ Vector(off)
        o.rotation_mode = "XYZ"
        o.rotation_euler = Euler((rock, -gape, 0.0))
    # the maw inside, its back wall, the pale lip round the lower rim
    mw = m.objects["maw"]
    mw.location = at((0.0, 0.0, H / 2 - 0.012))
    mw.rotation_mode = "XYZ"
    mw.rotation_euler = rot
    mb = m.objects["maw_back"]
    mb.location = hinge + LR @ Vector((0.03, 0.0, -0.045))
    mb.rotation_mode = "XYZ"
    mb.rotation_euler = Euler((rock, -gape * 0.5, 0.0))
    ml = m.objects["maw_lid"]
    ml.location = lid_c + LR @ Vector((0.0, 0.0, -0.032))
    ml.rotation_mode = "XYZ"
    ml.rotation_euler = Euler((rock, -gape, 0.0))
    m.set_tube("lip_up", [tuple(hinge + LR @ Vector((L - 0.004, y, -0.006))) for y in (-0.14, -0.05, 0.05, 0.14)], [0.008] * 4)
    m.set_tube("lip", [tuple(at((L / 2 - 0.012, y, H / 2 + 0.004))) for y in (-0.13, -0.045, 0.045, 0.13)], [0.008] * 4)
    # teeth on both rims: the lower row points up, the upper row (on the lid's front edge) points down
    for i in range(TEETH):
        y = -0.14 + 0.28 * i / (TEETH - 1)
        lo = at((L / 2 - 0.018, y, H / 2))
        m.put_segment(f"tooth_lo{i}", lo, lo + R @ Vector((0.006, 0, 0.050 + 0.012 * (i % 2))), 0.017)
        up = hinge + LR @ Vector((L + 0.000, y, -0.002))
        m.put_segment(f"tooth_up{i}", up, up + LR @ Vector((-0.004, 0, -0.052 - 0.012 * ((i + 1) % 2))), 0.017)
    # the eyes, glinting in the gap under the lid's front edge
    for sign, k in ((1, "l"), (-1, "r")):
        # glowing knot-holes in the lid's front corners: its eyes, seen from every side
        m.objects[f"eye_{k}"].location = hinge + LR @ Vector((L + 0.006, 0.120 * sign, 0.030))
    # the tongue lolls out over the front edge and swings, a coin stuck to it
    sw = 0.030 * math.sin(a - 0.7) if moving else 0.0
    t0 = at((L / 2 - 0.10, 0.010, H / 2 - 0.005))
    pts = [t0, at((L / 2 - 0.02, 0.015 + sw * 0.3, H / 2 + 0.012)), at((L / 2 + 0.040, 0.020 + sw * 0.6, H / 2 - 0.010)),
           at((L / 2 + 0.070, 0.025 + sw, H / 2 - 0.060)), at((L / 2 + 0.078, 0.030 + sw * 1.2, H / 2 - 0.110))]
    m.set_tube("tongue", [tuple(p) for p in pts], [0.020, 0.026, 0.028, 0.026, 0.022])
    tip = m.objects["tongue_tip"]
    tip.location = Vector(pts[-1]) + Vector((0.004, 0, -0.010))
    tip.rotation_mode = "XYZ"
    tip.rotation_euler = Euler((0.0, 1.3, 0.0))
    m.objects["coin0"].location = Vector(pts[3]) + Vector((0.026, 0.0, 0.0))
    m.objects["coin0"].rotation_mode = "XYZ"
    m.objects["coin0"].rotation_euler = Euler((0.0, 1.2, 0.0))
    m.objects["coin1"].location = at((L / 2 - 0.060, -0.080, H / 2 + 0.006))
    m.objects["coin2"].location = at((L / 2 - 0.110, 0.070, H / 2 + 0.006))
    # copper bands, corner caps and rivets
    for i, x in enumerate((-0.11, 0.11)):
        b = m.objects[f"band{i}"]
        b.location = at((x, 0.0, 0.0))
        b.rotation_mode = "XYZ"
        b.rotation_euler = rot
        lb = m.objects[f"lidband{i}"]
        lb.location = lid_c + LR @ Vector((x, 0.0, 0.004))
        lb.rotation_mode = "XYZ"
        lb.rotation_euler = Euler((rock, -gape, 0.0))
    for i, (x, y) in enumerate(((L / 2, W / 2), (L / 2, -W / 2), (-L / 2, W / 2), (-L / 2, -W / 2))):
        c = m.objects[f"cap{i}"]
        c.location = at((x * 0.98, y * 0.98, 0.0))
        c.rotation_mode = "XYZ"
        c.rotation_euler = rot
    rv = [(L / 2 + 0.006, -0.11, 0.05), (L / 2 + 0.006, 0.11, 0.05), (L / 2 + 0.006, -0.11, -0.05), (L / 2 + 0.006, 0.11, -0.05),
          (-0.11, W / 2 + 0.010, 0.05), (0.11, W / 2 + 0.010, 0.05), (-0.11, -W / 2 - 0.010, 0.05), (0.11, -W / 2 - 0.010, 0.05)]
    for i, v in enumerate(rv):
        m.objects[f"rivet{i}"].location = at(v)
    # plank seams: two along the front, one along the near side; one across the lid
    for i, (p0, p1) in enumerate((((L / 2 + 0.002, -0.10, 0.025), (L / 2 + 0.002, 0.10, 0.025)),
                                  ((L / 2 + 0.002, -0.10, -0.030), (L / 2 + 0.002, 0.10, -0.030)),
                                  ((-0.09, W / 2 + 0.002, -0.010), (0.09, W / 2 + 0.002, -0.010)))):
        m.set_tube(f"plank{i}", [tuple(at(p0)), tuple(at(p1))], [0.006, 0.006])
    m.set_tube("lidplank", [tuple(lid_c + LR @ Vector((-0.17, 0.0, 0.058))), tuple(lid_c + LR @ Vector((0.17, 0.0, 0.058)))],
               [0.006, 0.006])
    # the hasp on the lid's front edge, the broken padlock hanging off it, swinging
    hs = hinge + LR @ Vector((L + 0.012, 0.0, 0.010))
    m.objects["hasp"].location = hs
    swing = 0.020 * math.sin(a - 1.2) if moving else 0.0
    pl = at((L / 2 + 0.020, swing, -0.035))
    m.objects["padlock"].location = pl
    m.set_tube("shackle", [tuple(pl + Vector((0, -0.018, 0.022))), tuple(pl + Vector((0.004, -0.020, 0.050))),
                           tuple(pl + Vector((0.006, 0.006, 0.060))), tuple(pl + Vector((0.010, 0.030, 0.045)))], [0.006] * 4)
    # moss on the lid
    m.objects["moss0"].location = lid_c + LR @ Vector((-0.06, 0.05, 0.075))
    m.objects["moss1"].location = lid_c + LR @ Vector((0.08, -0.07, 0.070))
    for nm in ("moss0", "moss1"):
        m.objects[nm].rotation_mode = "XYZ"
        m.objects[nm].rotation_euler = Euler((rock, -gape, 0.0))
    # six legs: out from under the sides, knee up, claw down; a tripod gait (the other side half a step behind)
    for sign, side in ((1, "l"), (-1, "r")):
        for i, (x, ph) in enumerate(LEGS):
            phase = ph + (0.5 if side == "r" else 0.0)
            u = ((t or 0.0) + phase) % 1.0
            step = (0.050 * math.cos(2 * math.pi * u)) if moving else 0.0
            lift = (0.040 * max(0.0, math.sin(2 * math.pi * u))) if moving else 0.0
            hip = at((x, sign * (W / 2 - 0.010), -H / 2 + 0.020))
            foot = Vector((x * 1.25 + step, sign * (W / 2 + 0.130), 0.010 + lift))
            knee = (hip + foot) / 2 + Vector((0.0, sign * 0.030, 0.090))
            m.put_segment(f"thigh_{side}{i}", hip, knee, 0.020)
            m.put_segment(f"shin_{side}{i}", knee, foot + Vector((0, 0, 0.020)), 0.016)
            m.put_segment(f"claw_{side}{i}", foot + Vector((0, 0, 0.022)), foot + Vector((0.010, sign * 0.012, -0.008)), 0.012)


def assign_depth_parts(m, depth_of):
    return None
