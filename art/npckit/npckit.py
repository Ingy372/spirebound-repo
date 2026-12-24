"""PL5 NPC kit (runs inside Blender): one figure on art/models/humanoid.py, a body build, trade dress and props
picked from a table (sketches.py). Rough sketches for the lead only: no face hand work, nothing approved.

A variant is a dict:
  build:    man | woman | stout | slim | old
  dress:    list of garments: skirt apron vest tabard coat mantle sash quilt
  hair:     short | bun | braid | long | cropped   (+ "beard", "moustache" in extras)
  hat:      None | flatcap | feathercap | kerchief | kettle | hood
  hands:    {"l": pose, "r": pose}  pose: staff | raise | shoulder | chest | hip | low | None (swings)
  props:    list of props (see PROPS below)
  colours:  {part: colour name from npkpal.C}
"""
from __future__ import annotations

import math

from mathutils import Euler, Vector
from pathlib import Path

import humanoid as H

BUILDS = {
    "man": dict(),
    "woman": dict(torso_r=(0.092, 0.138, 0.178), shoulder_y=0.150, arm_r=0.042, leg_r=0.046),
    "stout": dict(torso_r=(0.124, 0.178, 0.190), shoulder_y=0.176, arm_r=0.058, leg_r=0.058, hip_y=0.082),
    "slim": dict(torso_r=(0.088, 0.132, 0.186), arm_r=0.041, leg_r=0.045),
    "old": dict(torso_r=(0.098, 0.142, 0.176), arm_r=0.043, leg_r=0.046, head_z=0.940),
}

# which extra parts each piece needs (the palette must colour every one)
NEEDS = {
    "skirt": ["skirt", "hem"], "apron": ["apron", "apron_fold", "tie"], "vest": ["vest"], "tabard": ["tabard", "emblem"],
    "coat": ["coat"], "longcoat": ["coat"], "mantle": ["mantle"], "sash": ["sash"], "quilt": ["quilt"],
    "bun": [], "braid": [], "long": [], "beard": ["beard"], "moustache": ["beard"],
    "flatcap": ["hat"], "feathercap": ["hat", "feather"], "kerchief": ["hat"], "kettle": ["helm"], "hood": ["hood"],
    "staff": ["wood"], "spear": ["wood", "steel"], "halberd": ["wood", "steel"], "dead_lantern": ["iron", "pane"], "banner": ["wood", "flag"], "pole_lamp": ["wood", "iron", "glow"],
    "bell": ["brass"], "mug": ["wood", "iron"], "towel": ["linen"], "keg": ["wood", "iron"], "sack": ["sack"],
    "crate_back": ["wood"], "crate_front": ["wood"], "scales": ["brass"], "ledger": ["book", "paper"],
    "book_open": ["book", "paper"], "scroll": ["paper", "wood"], "quill": ["feather"],
    "sword_shoulder": ["wood"], "buckler_back": ["wood", "iron"], "helm_hand": ["steel"], "hammer": ["wood", "iron"],
    "bow_stave": ["wood"], "arrows_back": ["wood", "feather"], "arrows_hand": ["wood", "feather"],
    "horn": ["horn"], "pouches": ["leather2"], "lantern": ["iron", "glow"], "cane": ["wood"],
    "scroll_bundle": ["paper"], "pack": ["sack", "linen"], "shield_front": ["wood", "iron"],
    "board_front": ["wood", "paper"], "yoke": ["wood", "sack"], "book_stack": ["book", "paper"],
    "scroll_open": ["paper", "wood"], "hammer_big": ["wood", "iron"], "horn_raised": ["horn", "brass"], "horn_held": ["horn", "brass"], "horn_curved": ["horn", "brass", "leather2"], "chest_shoulder": ["wood", "iron"],
    # the human monsters (HL/PL4 on the NPC kit)
    "crutch": ["wood", "linen"], "sling": ["linen"], "coin_chain": ["iron", "sack"], "chest_back": ["wood", "iron"],
    "great_helm": ["helm", "visor"], "horned_helm": ["helm", "visor", "bone"], "soulfire": ["soulfire"],
    "lightning": ["spark"], "cap_horns": ["bone"], "javelins_back": ["wood", "steel"], "javelin_hand": ["wood", "steel"],
    "buckler_arm": ["brass", "iron"], "tower_shield": ["shield", "brass", "bone", "emblem"], "mace": ["wood", "iron"],
    "pauldrons": ["plate2"], "bone_sash": ["bone"],
    # the next ten NPCs (round 6)
    "basket_flowers": ["wood", "petal", "leaf"], "basket_hip": ["wood", "petal", "leaf"], "lute": ["wood", "pale_wood"],
    "bread_tray": ["wood", "bread"], "cloth_bolt": ["cloth"], "whip": ["wood", "leather2"], "plank_shoulder": ["pale_wood"],
    "letter_bag": ["sack", "paper"], "posy": ["petal", "leaf"],
    # the third ten (Highrest and the hired companions)
    "rope_coil": ["rope"], "crook": ["wood"],
}
# standing poses that need the elbow pointing out (re-posed after humanoid.pose)
REARM = ("hip", "fold", "carry")


# with a library head (art/heads/library.py, stamped after pixelize by run.py) the model's own head, hair and hat
# are not drawn at all: the head comes only from the hand-drawn library
HEAD_OBJS = ["head", "nose", "eye_l", "eye_r", "brow_l", "brow_r", "cap", "strand0", "strand1", "strand2", "fringe",
             "bun", "braid", "backhair", "beard", "hat", "peak", "feather", "knot", "helm", "brim", "hood", "cowl"]


def _lib(v):
    return "head" in v or v.get("nohead", False)


def parts_for(v):
    extra = []
    heads = [] if _lib(v) else [v.get("hat")] + v.get("extras", [])
    for k in v.get("dress", []) + heads + v.get("props", []):
        for p in NEEDS.get(k, []):
            if p not in extra:
                extra.append(p)
    return H.PARTS + extra


def spec_for(v):
    o = dict(BUILDS[v["build"]])
    o.update(stride=0.12, stride_shift=0.04, lift=0.055, bob=0.030, arm_swing=0.15, elbow_bend=0.03, sway=0.010)
    # legs (Jay, 2026-12-23: "all npc's calves are drawn huge ... they also look like they are bent at the knee"):
    # the bones are a hair shorter than hip to ankle so the standing leg is straight (humanoid's 0.25 + 0.25 against
    # 0.44 bent every knee), and the boot is narrower than the shin, which is narrower than the thigh, as on Tibia's
    # citizens (the old boot, 0.058 with a 1.14 cuff, was the "calf")
    lr = o.get("leg_r", 0.050)
    if not __import__("os").environ.get("PL5_OLDLEGS"):
        o.update(thigh=0.2205, shin=0.2205, boot_r=lr * 0.80, boot_h=0.100, foot_r=(0.064, lr * 0.80, 0.036))
    if "skirt" in v.get("dress", []):
        o.update(robe=("skirt", "hem", 0.110 if v["build"] != "stout" else 0.125), robe_follow=0.35, stride=0.11)
    o.update(v.get("spec", {}))
    return H.spec(**o)


def rules_for(v, parts):
    w = {"wood": 2.4, "steel": 2.6, "iron": 2.6, "brass": 3.0, "paper": 2.0, "feather": 3.0, "glow": 4.0,
         "emblem": 4.0, "sash": 2.2, "quilt": 2.4, "hat": 1.6, "helm": 1.6, "book": 2.0, "flag": 1.6, "horn": 3.0, "rope": 2.6,
         "leather2": 2.6, "linen": 1.8, "tie": 3.0, "apron_fold": 2.0, "petal": 3.6, "leaf": 2.6, "bread": 2.4, "cloth": 2.0, "pale_wood": 2.4, "beard": 1.5, "hem": 2.2,
         "visor": 4.0, "bone": 3.0, "soulfire": 4.0, "spark": 4.0, "shield": 1.6, "plate2": 2.2}
    return H.pixel_rules(
        weight={k: x for k, x in w.items() if k in parts},
        thin={k: 2 for k in ("wood", "iron", "brass", "feather", "quilt", "sash", "bone", "spark", "tie", "apron_fold") if k in parts},
        soft=[g for g in (["skin", "beard"], ["hair", "hat"], ["torso", "quilt"], ["skirt", "hem"]) if all(p in parts for p in g)],
        texture={k: ([0.14, 0.06] if k == "apron" else [0.35, 0.15]) for k in ("apron", "vest", "tabard", "coat", "mantle", "skirt", "sack", "hood") if k in parts},
        selout=[k for k in ("coat", "skirt", "mantle", "hood") if k in parts],
        no_outline=[k for k in ("glow", "soulfire", "spark") if k in parts],
    )


# ---- hand poses: fn(shoulder, a, walking) -> hand position (sign: +1 left, -1 right)
def _hand(kind, sign):
    def f(sh, a, walking):
        rock = 0.010 * math.sin(a) if walking else 0.0
        if kind == "staff":
            return sh + Vector((0.120 + rock, 0.030 * sign, -0.250))
        if kind == "raise":
            return sh + Vector((0.090, 0.030 * sign, 0.230 + rock))
        if kind == "shoulder":
            return sh + Vector((0.070, -0.040 * sign, -0.060))
        if kind == "chest":
            return sh + Vector((0.175 + rock, -0.105 * sign, -0.170))
        if kind == "hip":
            return sh + Vector((-0.030, 0.070 * sign, -0.250))
        if kind == "reach":                            # arm held out in front (the Iron Shade's lightning)
            return sh + Vector((0.300 + rock, -0.020 * sign, -0.080))
        if kind == "throw":                            # cocked back at shoulder height, ready to throw
            return sh + Vector((-0.050, 0.090 * sign, 0.110 + rock))
        if kind == "low":
            return sh + Vector((0.090 + rock, 0.040 * sign, -0.310))
        raise KeyError(kind)
    return f


def _rearm(m, p, k, kind):
    """Hands on hips, arms folded, carrying in front: the elbow points out to the side (humanoid bends it back)."""
    s, sign = m.spec, (1 if k == "l" else -1)
    sh, up, tr = p[f"shoulder_{k}"], p["up"], s["torso_r"]
    if kind == "hip":
        target = Vector((0.010, tr[1] * 1.02 * sign, s["belt_z"] + 0.020)) + up
        hint = Vector((-0.25, 1.0 * sign, 0.0))
    elif kind == "fold":
        target = Vector((tr[0] + 0.070, -0.050 * sign, s["torso_z"] + 0.040 + (0.020 if k == "l" else 0.0))) + up
        hint = Vector((0.2, 1.0 * sign, -0.4))
    else:  # carry: both hands under a load held in front at the belt
        target = Vector((tr[0] + 0.120, tr[1] * 0.80 * sign, s["belt_z"] + 0.030)) + up
        hint = Vector((-0.2, 0.6 * sign, -0.5))
    elbow, hand = H.two_bone(sh, target, s["upper_arm"], s["forearm"], hint)
    m.put_segment(f"upper_{k}", sh, elbow, s["arm_r"] * 1.10)
    m.put_segment(f"fore_{k}", elbow, hand, s["arm_r"] * 0.90)
    d = (hand - elbow).normalized()
    cuff = m.objects[f"cuff_{k}"]
    cuff.location = hand - d * 0.040
    cuff.rotation_mode = "QUATERNION"
    cuff.rotation_quaternion = d.to_track_quat("Z", "Y")
    m.objects[f"hand_{k}"].location = hand + d * 0.022
    p[f"elbow_{k}"], p[f"hand_{k}"] = elbow, hand + d * 0.022


def build(model_cls, facing, v):
    parts = parts_for(v)
    m = H.build(model_cls, facing, spec_for(v), parts)
    s = m.spec
    dress, props, hat, extras = v.get("dress", []), v.get("props", []), v.get("hat"), v.get("extras", [])
    hair = v.get("hair", "short")
    if _lib(v):
        hair, hat, extras = None, None, []
    if hair == "bun":
        m.ellipsoid("bun", "hair", radii=(0.060, 0.064, 0.056), segments=12, rings=8)
    if hair == "braid":
        m.tube("braid", "hair", points=6)
    if hair == "long":
        m.ellipsoid("backhair", "hair", radii=(0.060, 0.105, 0.160), segments=14, rings=10)
    if not _lib(v):
        m.ellipsoid("fringe", "hair", radii=(0.034, 0.090, 0.026), segments=12, rings=6)
    if "beard" in extras:
        m.ellipsoid("beard", "beard", radii=(0.064, 0.092, 0.070), segments=12, rings=8)
    if "moustache" in extras:
        m.ellipsoid("beard", "beard", radii=(0.030, 0.060, 0.018), segments=10, rings=6)
    if hat in ("flatcap", "feathercap"):
        m.ellipsoid("hat", "hat", radii=(0.128, 0.130, 0.048), segments=18, rings=8)
        m.box("peak", "hat", size=(0.070, 0.120, 0.016))
        if hat == "feathercap":
            m.tube("feather", "feather", points=6)
    if hat == "kerchief":
        m.ellipsoid("hat", "hat", radii=(0.104, 0.112, 0.040), segments=16, rings=8)
        m.capsule("knot", "hat")
    if hat == "kettle":
        m.ellipsoid("helm", "helm", radii=(0.128, 0.128, 0.090), segments=18, rings=10)
        m.ellipsoid("brim", "helm", radii=(0.170, 0.170, 0.016), segments=20, rings=6)
    if hat == "hood":
        m.ellipsoid("hood", "hood", radii=(0.140, 0.140, 0.140), segments=18, rings=10)
        m.ellipsoid("cowl", "hood", radii=(0.120, 0.190, 0.060), segments=16, rings=8)
    if "apron" in dress:
        # (Jay, 2026-12-23: "it looks like a box they are holding ... no strings or details to make it an apron"):
        # a bib with a neck strap, a front panel whose sides wrap back round the legs, two fold creases and a folded
        # hem, waist ties running round to a knot at the back with two tails
        m.box("apron_bib", "apron", size=(0.020, 0.130, 0.180))
        m.box("apron", "apron", size=(0.022, 0.200, 0.400))
        for k in ("l", "r"):
            m.box(f"apron_wing_{k}", "apron", size=(0.020, 0.080, 0.400))
            m.box(f"apron_crease_{k}", "apron_fold", size=(0.008, 0.016, 0.300))
            m.tube(f"apron_strap_{k}", "tie", points=4)
            m.tube(f"apron_tie_{k}", "tie", points=5)
            m.capsule(f"apron_tail_{k}", "tie", segments=6)
        m.box("apron_hem", "apron_fold", size=(0.026, 0.200, 0.030))
        m.ellipsoid("apron_knot", "tie", radii=(0.026, 0.036, 0.026), segments=10, rings=6)
    if "vest" in dress:
        m.frustum("vest", "vest", top_ratio=0.90, segments=18)
        m.box("shirtfront", "torso", size=(0.020, 0.050, 0.200))
    if "tabard" in dress:
        m.box("tab_f", "tabard", size=(0.024, 0.170, 0.420))
        m.box("tab_b", "tabard", size=(0.024, 0.200, 0.420))
        m.ellipsoid("emblem", "emblem", radii=(0.012, 0.040, 0.046), segments=10, rings=6)
    if "coat" in dress or "longcoat" in dress:
        m.frustum("coat", "coat", top_ratio=0.74 if "coat" in dress else 0.66, segments=18)
    if "mantle" in dress:
        m.ellipsoid("mantle", "mantle", radii=(0.135, 0.205, 0.075), segments=18, rings=8)
    if "sash" in dress:
        m.tube("sash", "sash", points=6)
    if "quilt" in dress:
        for i in range(3):
            m.ellipsoid(f"quilt{i}", "quilt", radii=(1, 1, 1), segments=18, rings=4)
    m.prop_objs = {}
    for p in props:
        before = set(m.objects)
        _build_prop(m, p)
        m.prop_objs[p] = [n for n in m.objects if n not in before]
    m.variant = v
    return m


def _build_prop(m, p):
    if p in ("staff", "cane", "bow_stave"):
        m.capsule(p, "wood")
    elif p == "spear":
        m.capsule("spear", "wood"); m.cone("spear_tip", "steel", segments=8)
    elif p == "halberd":
        # a halberd that reads at game size (AI2i2, the Watchman): a broad axe blade on one side of the head, a spike above
        m.capsule("halberd", "wood"); m.cone("halberd_tip", "steel", segments=8)
        m.box("halberd_blade", "steel", size=(0.018, 0.120, 0.130))
    elif p == "banner":
        m.capsule("banner", "wood"); m.box("flag", "flag", size=(0.012, 0.150, 0.120))
    elif p == "pole_lamp":
        m.capsule("pole", "wood"); m.capsule("arm", "iron"); m.box("lamp", "iron", size=(0.050, 0.050, 0.060))
        m.ellipsoid("lamp_glow", "glow", radii=(0.028, 0.028, 0.032), segments=8, rings=6)
    elif p == "lantern":
        # a lantern that reads (lead, 2026-12-23): a lit pane between an iron cap and base, not a glow hidden in a box
        m.box("lantern", "iron", size=(0.056, 0.056, 0.022)); m.box("lantern_base", "iron", size=(0.080, 0.080, 0.014))
        m.box("lantern_glow", "glow", size=(0.096, 0.096, 0.100))
    elif p == "dead_lantern":
        # the same lantern gone out (AI2i2, the Watchman: "his lantern long out"): a dark pane, no glow
        m.box("lantern", "iron", size=(0.056, 0.056, 0.022)); m.box("lantern_base", "iron", size=(0.080, 0.080, 0.014))
        m.box("lantern_glow", "pane", size=(0.096, 0.096, 0.100))
    elif p == "bell":
        m.cone("bell", "brass", segments=10); m.capsule("bell_grip", "brass")
    elif p == "mug":
        m.capsule("mug", "wood"); m.capsule("mug_band", "iron")
    elif p == "towel":
        m.box("towel", "linen", size=(0.120, 0.050, 0.200))
    elif p == "keg":
        m.capsule("keg", "wood", segments=14); m.capsule("keg_band", "iron", segments=14)
    elif p == "sack":
        m.ellipsoid("sack", "sack", radii=(0.110, 0.120, 0.150), segments=14, rings=10)
    elif p in ("crate_back", "crate_front"):
        m.box(p, "wood", size=(0.170, 0.250, 0.200) if p == "crate_back" else (0.150, 0.220, 0.150))
    elif p == "scales":
        m.capsule("sc_rod", "brass"); m.capsule("sc_beam", "brass")
        for k in ("l", "r"):
            m.ellipsoid(f"sc_pan_{k}", "brass", radii=(0.040, 0.040, 0.010), segments=12, rings=4)
    elif p in ("ledger", "book_open"):
        m.box("book", "book", size=(0.040, 0.140, 0.180) if p == "ledger" else (0.110, 0.180, 0.020))
        if p == "book_open":
            m.box("pages", "paper", size=(0.100, 0.165, 0.012))
    elif p == "scroll":
        m.capsule("scroll", "paper"); m.capsule("scroll_end", "wood")
    elif p == "scroll_bundle":
        for i in range(3):
            m.capsule(f"sb{i}", "paper")
    elif p == "quill":
        m.tube("quill", "feather", points=5)
    elif p == "sword_shoulder":
        m.capsule("wsword", "wood"); m.box("wguard", "wood", size=(0.020, 0.110, 0.022))
    elif p == "buckler_back":
        m.ellipsoid("buckler", "wood", radii=(0.020, 0.140, 0.140), segments=18, rings=8)
        m.ellipsoid("boss", "iron", radii=(0.024, 0.040, 0.040), segments=10, rings=6)
    elif p == "helm_hand":
        m.ellipsoid("held_helm", "steel", radii=(0.080, 0.075, 0.070), segments=14, rings=8)
    elif p == "hammer":
        m.capsule("ham_haft", "wood"); m.box("ham_head", "iron", size=(0.060, 0.090, 0.045))
    elif p in ("arrows_back", "arrows_hand"):
        for i in range(5):
            m.capsule(f"{p}{i}", "wood", segments=6)
            m.ellipsoid(f"{p}_f{i}", "feather", radii=(0.012, 0.012, 0.030), segments=6, rings=4)
    elif p == "horn":
        m.cone("horn", "horn", segments=10)
    elif p == "pouches":
        for i in range(3):
            m.ellipsoid(f"pouch{i}", "leather2", radii=(0.030, 0.036, 0.040), segments=10, rings=6)
    elif p == "pack":
        m.ellipsoid("pack", "sack", radii=(0.090, 0.150, 0.190), segments=16, rings=10)
        m.capsule("bedroll", "linen", segments=12)
    elif p == "shield_front":
        m.ellipsoid("shield", "wood", radii=(0.024, 0.260, 0.260), segments=20, rings=8)
        m.ellipsoid("shield_boss", "iron", radii=(0.030, 0.050, 0.050), segments=10, rings=6)
        m.frustum("shield_rim", "iron", top_ratio=1.0, segments=20)
    elif p in ("basket_flowers", "basket_hip"):
        m.frustum("fbasket", "wood", top_ratio=1.25, segments=14)
        for i in range(5):
            m.ellipsoid(f"fbloom{i}", "petal", radii=(0.030, 0.030, 0.026), segments=8, rings=6)
        for i in range(3):
            m.ellipsoid(f"fleaf{i}", "leaf", radii=(0.034, 0.022, 0.016), segments=8, rings=5)
    elif p == "posy":
        for i in range(3):
            m.ellipsoid(f"pbloom{i}", "petal", radii=(0.026, 0.026, 0.022), segments=8, rings=6)
        m.capsule("pstem", "leaf", segments=6)
    elif p == "lute":
        m.ellipsoid("lute_body", "wood", radii=(0.050, 0.120, 0.150), segments=16, rings=10)
        m.ellipsoid("lute_rose", "pale_wood", radii=(0.008, 0.030, 0.030), segments=10, rings=6)
        m.capsule("lute_neck", "wood", segments=6); m.box("lute_head", "pale_wood", size=(0.040, 0.050, 0.070))
    elif p == "bread_tray":
        m.box("btray", "wood", size=(0.300, 0.340, 0.024))
        for i in range(4):
            m.ellipsoid(f"loaf{i}", "bread", radii=(0.060, 0.040, 0.034), segments=10, rings=6)
    elif p == "cloth_bolt":
        m.capsule("bolt", "cloth", segments=12)
    elif p == "whip":
        m.capsule("whip_stock", "wood", segments=6); m.tube("whip_lash", "leather2", points=6)
    elif p == "plank_shoulder":
        m.box("plank", "pale_wood", size=(0.060, 0.700, 0.030))
    elif p == "rope_coil":
        for i in range(3):
            m.tube(f"rcoil{i}", "rope", points=9)
    elif p == "crook":
        m.tube("crook", "wood", points=6)
    elif p == "letter_bag":
        m.box("lbag", "sack", size=(0.070, 0.180, 0.160))
        for i in range(3):
            m.box(f"letter{i}", "paper", size=(0.040, 0.050, 0.030))
    elif p == "board_front":
        m.box("board", "wood", size=(0.030, 0.380, 0.300))
        for i in range(3):
            m.box(f"notice{i}", "paper", size=(0.010, 0.080, 0.090))
    elif p == "yoke":
        m.capsule("yoke", "wood")
        for k in ("l", "r"):
            m.ellipsoid(f"yoke_load_{k}", "sack", radii=(0.080, 0.080, 0.110), segments=12, rings=8)
    elif p == "book_stack":
        for i in range(7):
            m.box(f"bk{i}", "book" if i % 2 == 0 else "paper", size=(0.130, 0.190, 0.050))
    elif p == "scroll_open":
        m.box("scroll_sheet", "paper", size=(0.012, 0.260, 0.200))
        for k in ("t", "b"):
            m.capsule(f"scroll_rod_{k}", "wood")
    elif p == "hammer_big":
        m.capsule("bham_haft", "wood"); m.box("bham_head", "iron", size=(0.080, 0.150, 0.075))
    elif p == "crutch":
        m.capsule("crutch", "wood"); m.capsule("crutch_top", "wood"); m.capsule("crutch_pad", "linen")
    elif p == "sling":
        m.tube("sling", "linen", points=6)
    elif p == "coin_chain":
        m.capsule("chain", "iron", segments=6); m.ellipsoid("coinsack", "sack", radii=(0.060, 0.060, 0.075), segments=12, rings=8)
    elif p == "chest_back":
        m.box("bchest", "wood", size=(0.150, 0.240, 0.170))
        for i in range(2):
            m.box(f"bchest_band{i}", "iron", size=(0.156, 0.034, 0.176))
        m.box("bchest_lid", "iron", size=(0.156, 0.246, 0.026))
    elif p in ("great_helm", "horned_helm"):
        m.frustum("ghelm", "helm", top_ratio=0.86, segments=18)
        m.ellipsoid("ghelm_top", "helm", radii=(0.096, 0.096, 0.016), segments=16, rings=8)
        m.box("visor", "visor", size=(0.030, 0.170, 0.034))
        m.box("visor_v", "visor", size=(0.030, 0.034, 0.110))
        if p == "horned_helm":
            for k in ("l", "r"):
                m.tube(f"ghorn_{k}", "bone", points=6)
    elif p == "soulfire":
        m.ellipsoid("soulfire", "soulfire", radii=(0.080, 0.100, 0.050), segments=14, rings=8)
        for i in range(3):
            m.cone(f"flame{i}", "soulfire", segments=8)
    elif p == "lightning":
        for i in range(3):
            m.tube(f"bolt{i}", "spark", points=5)
    elif p == "cap_horns":
        for k in ("l", "r"):
            m.cone(f"chorn_{k}", "bone", segments=8)
    elif p == "javelins_back":
        for i in range(3):
            m.capsule(f"jav{i}", "wood", segments=6); m.cone(f"jav_tip{i}", "steel", segments=6)
    elif p == "javelin_hand":
        m.capsule("javh", "wood", segments=6); m.cone("javh_tip", "steel", segments=6)
    elif p == "buckler_arm":
        m.ellipsoid("buckler_a", "brass", radii=(0.022, 0.120, 0.120), segments=18, rings=8)
        m.ellipsoid("buckler_boss", "iron", radii=(0.020, 0.036, 0.036), segments=10, rings=6)
    elif p == "tower_shield":
        m.box("tshield", "shield", size=(0.040, 0.140, 0.440))
        m.box("tshield_rim", "brass", size=(0.034, 0.166, 0.466))
        m.ellipsoid("tshield_mark", "emblem", radii=(0.014, 0.050, 0.070), segments=10, rings=6)
        for k in ("l", "r"):
            m.tube(f"shorn_{k}", "bone", points=6)
    elif p == "mace":
        m.capsule("mace_haft", "wood"); m.ellipsoid("mace_head", "iron", radii=(0.040, 0.040, 0.058), segments=12, rings=8)
        for i in range(4):
            m.box(f"flange{i}", "iron", size=(0.018, 0.080, 0.090))
    elif p == "pauldrons":
        for k in ("l", "r"):
            m.ellipsoid(f"paul_{k}", "plate2", radii=(0.078, 0.082, 0.058), segments=14, rings=8)
    elif p == "bone_sash":
        m.tube("bsash", "bone", points=6)
    elif p == "horn_curved":
        m.tube("chorn", "horn", points=6)
        m.frustum("chorn_rim", "brass", top_ratio=1.0, segments=14)
        m.capsule("chorn_mouth", "brass", segments=8)
        m.tube("chorn_strap", "leather2", points=5)
    elif p in ("horn_raised", "horn_held"):
        m.cone("bighorn", "horn", segments=12); m.capsule("bighorn_band", "brass", segments=12)
    elif p == "chest_shoulder":
        m.box("strongbox", "wood", size=(0.200, 0.260, 0.160)); m.box("strongbox_band", "iron", size=(0.206, 0.040, 0.166))
    else:
        raise KeyError(p)


def _orient(o, d):
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")


def pose(m, t):
    v = m.variant
    hands = {k: _hand(kind, 1 if k == "l" else -1) for k, kind in v.get("hands", {}).items() if kind and kind not in REARM}
    p = H.pose(m, t, hands=hands)
    for k, kind in v.get("hands", {}).items():
        if kind in REARM:
            _rearm(m, p, k, kind)
    s = m.spec
    up, head, a, walking, cap = p["up"], p["head"], p["a"], p["walking"], p["cap"]
    al = p["lagged"]
    if not walking and "knee_l" in p and v.get("_tag"):                 # the leg check reads the standing legs from here (legcheck.py)
        import json
        legs = {}
        for k in ("l", "r"):
            u, w = p[f"hip_{k}"] - p[f"knee_{k}"], p[f"ankle_{k}"] - p[f"knee_{k}"]
            legs[k] = round(180.0 - math.degrees(u.angle(w)), 2)    # 0 = a straight leg
        lr = s["leg_r"]
        rec = dict(knee_bend_deg=legs, thigh_r=round(lr * 1.08, 4), shin_r=round(lr * 0.88, 4),
                   boot_r=round(s["boot_r"], 4), boot_cuff_r=round(s["boot_r"] * 1.14, 4))
        (Path(__file__).resolve().parents[2] / ".local/review/pl5/legpose").mkdir(exist_ok=True)
        (Path(__file__).resolve().parents[2] / ".local/review/pl5/legpose" / f"{v['_tag']}.json").write_text(json.dumps(rec))
    lag = (lambda amp: amp * math.sin(al)) if walking else (lambda amp: 0.0)
    tr = s["torso_r"]
    torso = p["torso"]
    O = m.objects
    if "fringe" in O:
        O["fringe"].location = head + Vector((0.050, 0, 0.110))
    if "bun" in O:
        O["bun"].location = head + Vector((-0.100, 0, 0.090))
    if "braid" in O:
        pts = [head + Vector((-0.120, lag(0.03) * i / 5, -0.080 - 0.060 * i)) for i in range(6)]
        m.set_tube("braid", [tuple(q) for q in pts], [0.030, 0.028, 0.026, 0.024, 0.020, 0.016])
    if "backhair" in O:
        O["backhair"].location = head + Vector((-0.100 - abs(lag(0.02)), lag(0.03), -0.100))
    if "beard" in O:
        big = "beard" in v.get("extras", [])
        O["beard"].location = head + (Vector((0.074, 0, -0.080)) if big else Vector((0.110, 0, -0.035)))
    hat = None if _lib(v) else v.get("hat")
    if "hat" in O and hat in ("flatcap", "feathercap"):
        O["hat"].location = cap + Vector((0.006, 0, 0.040))
        O["peak"].location = cap + Vector((0.110, 0, 0.010))
        O["peak"].rotation_mode = "XYZ"; O["peak"].rotation_euler = Euler((0, 0.25, 0))
        if "feather" in O:
            b = cap + Vector((-0.060, -0.090, 0.060))
            pts = [b + Vector((-0.014 * i - 0.004 * i * i, -0.003 * i, 0.020 * i - 0.003 * i * i + lag(0.004) * i)) for i in range(6)]
            m.set_tube("feather", [tuple(q) for q in pts], [0.026, 0.032, 0.032, 0.026, 0.018, 0.008])
    if hat == "kerchief":
        O["hat"].location = head + Vector((-0.030, 0, 0.108))
        m.put_segment("knot", head + Vector((-0.110, 0, 0.060)), head + Vector((-0.160, 0, 0.010 + lag(0.01))), 0.018, 0.010)
    if hat == "kettle":
        O["helm"].location = head + Vector((-0.010, 0, 0.062))
        O["brim"].location = head + Vector((-0.010, 0, 0.040))
    if hat == "hood":
        O["hood"].location = head + Vector((-0.060, 0, 0.012))
        O["cowl"].location = Vector((-0.010, 0, s["shoulder_z"] + 0.030)) + up
    if "apron" in O:
        low = (0.330 if "skirt" in v.get("dress", []) else 0.360) + 0.010   # above the knee, the legs show below
        bz = s["belt_z"]
        top = bz + 0.200                                   # the bib's top edge, on the chest
        hgt = bz - low                                     # the panel, from the waist down
        fx = tr[0] * 1.16
        O["apron_bib"].location = Vector((tr[0] * 1.04, 0, (bz + top) / 2)) + up
        O["apron_bib"].scale = (0.020, tr[1] * 0.78, top - bz)   # narrower than the skirt, so the tie pinches it
        O["apron"].location = Vector((fx, 0, bz - hgt / 2)) + up
        O["apron"].scale = (0.022, tr[1] * 1.10, hgt)
        O["apron_hem"].location = Vector((fx + 0.006, 0, low + 0.016)) + up
        O["apron_hem"].scale = (0.026, tr[1] * 1.10, 0.030)
        for k, sg in (("l", 1), ("r", -1)):
            w = O[f"apron_wing_{k}"]
            w.location = Vector((fx - 0.030, sg * (tr[1] * 0.55 + 0.034), bz - hgt / 2 + 0.010)) + up
            w.scale = (0.020, 0.080, hgt - 0.020)
            w.rotation_mode = "XYZ"; w.rotation_euler = Euler((0, 0, -sg * math.radians(32)))
            O[f"apron_crease_{k}"].location = Vector((fx + 0.012, sg * tr[1] * 0.30, bz - hgt / 2 - 0.030)) + up
            O[f"apron_crease_{k}"].scale = (0.008, 0.016, hgt * 0.75)
            # neck strap: bib corner, over the collar, to the back of the neck
            a0 = Vector((tr[0] * 1.04, sg * tr[1] * 0.36, top - 0.010)) + up
            pts = [a0, a0 + Vector((-0.030, sg * 0.004, 0.060)), Vector((0.010, sg * 0.060, s["shoulder_z"] + 0.050)) + up,
                   Vector((-0.050, sg * 0.030, s["shoulder_z"] + 0.060)) + up]
            m.set_tube(f"apron_strap_{k}", [tuple(q) for q in pts], [0.019] * 4)
            # waist tie: from the panel's top corner round the side to the knot at the back
            pts = [Vector((tr[0] * math.cos(a) * 1.06, sg * tr[1] * math.sin(a) * 1.06, bz + 0.005)) + up
                   for a in (0.55, 1.05, 1.55, 2.15, 2.75)]
            m.set_tube(f"apron_tie_{k}", [tuple(q) for q in pts], [0.020] * 5)
            kb = Vector((-tr[0] * 1.08, sg * 0.016, bz - 0.006)) + up
            m.put_segment(f"apron_tail_{k}", kb, kb + Vector((-0.012, sg * 0.030, -0.150 + lag(0.01))), 0.013)
        O["apron_knot"].location = Vector((-tr[0] * 1.10, 0, bz)) + up
    if "vest" in O:
        H.frustum(m, "vest", Vector((0, 0, s["belt_z"] - 0.020)) + up, (tr[0] * 1.06, tr[1] * 1.04), 0.250)
        O["shirtfront"].location = Vector((tr[0] * 0.98, 0, 0.700)) + up
    if "tab_f" in O:
        O["tab_f"].location = Vector((tr[0] * 1.05, 0, 0.560)) + up
        O["tab_b"].location = Vector((-tr[0] * 1.02, 0, 0.560)) + up
        O["emblem"].location = Vector((tr[0] * 1.12, 0, 0.700)) + up
    if "coat" in O and "longcoat" in v.get("dress", []):
        H.frustum(m, "coat", Vector((lag(0.01) - 0.010, 0, 0.190)) + up, (tr[0] * 1.38, tr[1] * 1.28), 0.640)
    elif "coat" in O:
        rx, ry = tr[0] * 1.30, tr[1] * 1.20
        H.frustum(m, "coat", Vector((lag(0.01) - 0.004, 0, 0.270)) + up, (rx, ry), 0.300)
    if "mantle" in O:
        O["mantle"].location = Vector((-0.010, 0, s["shoulder_z"] + 0.010)) + up
    if "sash" in O:
        pts = [Vector((tr[0] * (1.05 - 0.1 * abs(f - 0.5)), tr[1] * (0.85 - 1.7 * f), 0.86 - 0.30 * f)) + up for f in [i / 5 for i in range(6)]]
        m.set_tube("sash", [tuple(q) for q in pts], [0.022] * 6)
    for i in range(3):
        if f"quilt{i}" in O:
            z = 0.62 + 0.085 * i
            k = math.sqrt(max(0.0, 1 - ((z - s["torso_z"]) / tr[2]) ** 2))
            O[f"quilt{i}"].location = Vector((0, 0, z)) + up
            O[f"quilt{i}"].scale = (tr[0] * k * 1.04, tr[1] * k * 1.04, 0.007)
    hl, hr = p["hand_l"], p["hand_r"]
    for pr in v.get("props", []):
        _pose_prop(m, pr, p, s, up, hl, hr, lag, head)
    if _lib(v):
        for n in HEAD_OBJS + (["neck"] if v.get("nohead") else []):
            if n in O:
                O[n].scale = (0.0, 0.0, 0.0)
    for pr in v.get("hide", []):                      # a prop left out of this render (the "views" layer in run.py)
        for n in m.prop_objs.get(pr, []):
            O[n].scale = (0.0, 0.0, 0.0)
    if v.get("only"):                                  # the held-prop layer: nothing but those props is drawn
        keep = {n for pr in v["only"] for n in m.prop_objs.get(pr, [])}
        for n, o in O.items():
            if n not in keep:
                o.scale = (0.0, 0.0, 0.0)


def _pose_prop(m, pr, p, s, up, hl, hr, lag, head):
    O, tr = m.objects, s["torso_r"]
    if pr == "halberd":
        h = hr
        m.put_segment("halberd", h - Vector((0, 0, 0.300)), h + Vector((0, 0, 0.660)), 0.015)
        m.put_segment("halberd_tip", h + Vector((0, 0, 0.650)), h + Vector((0, 0, 0.770)), 0.024)
        O["halberd_blade"].location = h + Vector((0, -0.060, 0.560))
    elif pr in ("staff", "spear", "banner"):
        h = hr
        m.put_segment(pr, h - Vector((0, 0, 0.300)), h + Vector((0, 0, 0.640)), 0.015)
        if pr == "spear":
            m.put_segment("spear_tip", h + Vector((0, 0, 0.630)), h + Vector((0, 0, 0.740)), 0.028)
        if pr == "banner":
            O["flag"].location = h + Vector((-0.020, -0.075, 0.540 + lag(0.01)))
    elif pr == "cane":
        m.put_segment("cane", hr + Vector((0.020, 0, -0.330)), hr, 0.013)
    elif pr == "bow_stave":
        m.put_segment("bow_stave", hl - Vector((0.000, 0, 0.300)), hl + Vector((0.010, 0, 0.400)), 0.013)
    elif pr == "pole_lamp":
        h = hr
        top = h + Vector((0.000, 0, 0.660))
        m.put_segment("pole", h - Vector((0, 0, 0.300)), top, 0.014)
        m.put_segment("arm", top, top + Vector((0.110, 0, 0.000)), 0.008)
        O["lamp"].location = top + Vector((0.110, 0, -0.060 + lag(0.006)))
        O["lamp_glow"].location = top + Vector((0.110, 0, -0.060 + lag(0.006)))
    elif pr in ("lantern", "dead_lantern"):
        O["lantern"].location = hl + Vector((0.010, 0, -0.016))
        O["lantern_glow"].location = hl + Vector((0.010, 0, -0.072))
        O["lantern_base"].location = hl + Vector((0.010, 0, -0.126))
    elif pr == "bell":
        m.put_segment("bell", hr + Vector((0.016 + lag(0.01), 0, -0.150)), hr + Vector((0.004, 0, -0.020)), 0.085)
        m.put_segment("bell_grip", hr - Vector((0, 0, 0.030)), hr + Vector((0, 0, 0.050)), 0.016)
    elif pr == "mug":
        m.put_segment("mug", hr + Vector((0.030, 0, -0.030)), hr + Vector((0.030, 0, 0.110)), 0.058)
        m.put_segment("mug_band", hr + Vector((0.030, 0, 0.070)), hr + Vector((0.030, 0, 0.090)), 0.061)
    elif pr == "towel":
        O["towel"].location = p["shoulder_l"] + Vector((-0.010, 0.010, -0.040))
    elif pr == "keg":
        sh = p["shoulder_l"]
        m.put_segment("keg", sh + Vector((-0.080, 0.040, 0.090)), sh + Vector((0.120, 0.040, 0.090)), 0.075)
        m.put_segment("keg_band", sh + Vector((0.010, 0.040, 0.090)), sh + Vector((0.030, 0.040, 0.090)), 0.079)
    elif pr == "sack":
        O["sack"].location = p["shoulder_l"] + Vector((-0.110, -0.010, 0.050 + lag(0.006)))
    elif pr == "crate_back":
        O["crate_back"].location = Vector((-tr[0] - 0.090, 0, 0.800)) + up
    elif pr == "crate_front":
        O["crate_front"].location = (hl + hr) / 2 + Vector((0.040, 0, 0.040))
    elif pr == "scales":
        top = hr + Vector((0, 0, 0.180))
        m.put_segment("sc_rod", hr, top, 0.008)
        m.put_segment("sc_beam", top + Vector((0, 0.090, 0)), top + Vector((0, -0.090, 0)), 0.007)
        O["sc_pan_l"].location = top + Vector((0, 0.090, -0.090 + lag(0.008)))
        O["sc_pan_r"].location = top + Vector((0, -0.090, -0.090 - lag(0.008)))
    elif pr in ("ledger", "book_open"):
        c = (hl + hr) / 2 + Vector((0.030, 0, 0.040))
        O["book"].location = c
        O["book"].rotation_mode = "XYZ"
        O["book"].rotation_euler = Euler((0, -0.35 if pr == "ledger" else 0.55, 0))
        if pr == "book_open":
            O["pages"].location = c + Vector((0, 0, 0.012)); O["pages"].rotation_mode = "XYZ"
            O["pages"].rotation_euler = Euler((0, 0.55, 0))
    elif pr == "scroll":
        m.put_segment("scroll", hl + Vector((0.020, 0, 0.010)), hr + Vector((0.020, 0, 0.010)), 0.030)
        m.put_segment("scroll_end", hl + Vector((0.020, 0.030, 0.010)), hl + Vector((0.020, -0.000, 0.010)), 0.036)
    elif pr == "scroll_bundle":
        for i in range(3):
            b = hl + Vector((0.010, -0.030 * i, -0.020 + 0.010 * i))
            m.put_segment(f"sb{i}", b + Vector((-0.060, 0, -0.050)), b + Vector((0.080, 0, 0.070)), 0.020)
    elif pr == "quill":
        b = hr + Vector((0.000, 0, 0.010))
        pts = [b + Vector((-0.010 * i, 0.004 * i, 0.034 * i)) for i in range(5)]
        m.set_tube("quill", [tuple(q) for q in pts], [0.006, 0.016, 0.020, 0.016, 0.006])
    elif pr == "sword_shoulder":
        d = Vector((-0.60, -0.10, 0.80)).normalized()
        m.put_segment("wsword", hr - d * 0.030, hr + d * 0.360, 0.020, 0.016)
        O["wguard"].location = hr + d * 0.030; _orient(O["wguard"], d)
    elif pr == "buckler_back":
        O["buckler"].location = Vector((-tr[0] - 0.040, 0, 0.740)) + up
        O["boss"].location = Vector((-tr[0] - 0.062, 0, 0.740)) + up
    elif pr == "helm_hand":
        O["held_helm"].location = hl + Vector((0.020, 0, 0.040))
    elif pr == "hammer":
        m.put_segment("ham_haft", hl + Vector((0, 0, 0.040)), hl + Vector((0.010, 0, -0.160)), 0.012)
        O["ham_head"].location = hl + Vector((0.010, 0, -0.170))
    elif pr == "arrows_back":
        for i in range(5):
            b = Vector((-tr[0] - 0.030, 0.050 - 0.025 * i, 0.620)) + up
            tip = b + Vector((-0.040 - 0.006 * i, 0.020 * (i - 2) + lag(0.006), 0.420))
            m.put_segment(f"arrows_back{i}", b, tip, 0.007)
            O[f"arrows_back_f{i}"].location = tip
    elif pr == "arrows_hand":
        for i in range(5):
            b = hl + Vector((0.010, 0.012 * (i - 2), -0.120))
            tip = b + Vector((0.010 * (i - 2), 0.014 * (i - 2), 0.340))
            m.put_segment(f"arrows_hand{i}", b, tip, 0.007)
            O[f"arrows_hand_f{i}"].location = tip
    elif pr == "horn":
        b = Vector((0.030, tr[1] * 1.12, s["belt_z"] - 0.020)) + up
        m.put_segment("horn", b, b + Vector((-0.100, 0.010, -0.050)), 0.030)
    elif pr == "pack":
        O["pack"].location = Vector((-tr[0] - 0.080, 0, 0.700)) + up
        m.put_segment("bedroll", Vector((-tr[0] - 0.070, tr[1] * 1.15, 0.920)) + up,
                      Vector((-tr[0] - 0.070, -tr[1] * 1.15, 0.920)) + up, 0.050)
    elif pr == "shield_front":
        c = (hl + hr) / 2 + Vector((0.060, 0, 0.100))
        for n in ("shield", "shield_boss"):
            O[n].location = c + (Vector((0.026, 0, 0)) if n == "shield_boss" else Vector((0, 0, 0)))
        H.frustum(m, "shield_rim", c - Vector((0.012, 0, 0)), (0.268, 0.268), 0.020, rot=(0, math.pi / 2, 0))
    elif pr in ("basket_flowers", "basket_hip"):
        if pr == "basket_flowers":                 # carried in front in both hands
            c = (hl + hr) / 2 + Vector((0.030, 0, 0.020))
        else:                                      # on the hip, hung from the left hand
            c = hl + Vector((0.010, 0.030, -0.040))
        H.frustum(m, "fbasket", c - Vector((0, 0, 0.060)), (0.085, 0.085), 0.110)
        for i, (dx, dy) in enumerate(((0.03, 0.04), (-0.03, -0.04), (0.04, -0.03), (-0.02, 0.05), (0.0, 0.0))):
            O[f"fbloom{i}"].location = c + Vector((dx, dy, 0.070 + 0.012 * (i % 2)))
        for i, (dx, dy) in enumerate(((0.06, 0.0), (-0.05, 0.03), (0.0, -0.06))):
            O[f"fleaf{i}"].location = c + Vector((dx, dy, 0.050))
    elif pr == "posy":
        top = hr + Vector((0.020, 0, 0.130))
        m.put_segment("pstem", hr, top, 0.010)
        for i, (dy, dz) in enumerate(((0.025, 0.0), (-0.025, 0.006), (0.0, 0.030))):
            O[f"pbloom{i}"].location = top + Vector((0.010, dy, dz))
    elif pr == "lute":                              # played across the chest, neck up to the left
        c = Vector((tr[0] + 0.070, -0.020, 0.700)) + up
        O["lute_body"].location = c
        O["lute_rose"].location = c + Vector((0.048, 0, 0.020))
        top = c + Vector((0.010, 0.230, 0.200))
        m.put_segment("lute_neck", c + Vector((0, 0.080, 0.080)), top, 0.018)
        O["lute_head"].location = top + Vector((0, 0.020, 0.030))
    elif pr == "bread_tray":                        # a tray of loaves on the left palm, at shoulder height
        c = p["shoulder_l"] + Vector((0.080, 0.090, 0.050))
        O["btray"].location = c
        for i, (dx, dy) in enumerate(((0.07, 0.08), (-0.07, 0.08), (0.07, -0.08), (-0.07, -0.08))):
            O[f"loaf{i}"].location = c + Vector((dx, dy, 0.040))
    elif pr == "cloth_bolt":                        # a bolt of cloth on the shoulder
        b = p["shoulder_r"] + Vector((-0.020, -0.010, 0.060))
        m.put_segment("bolt", b + Vector((0.230, 0.010, -0.040)), b + Vector((-0.230, -0.010, 0.040)), 0.060)
    elif pr == "whip":
        top = hr + Vector((0.030, 0, 0.300))
        m.put_segment("whip_stock", hr - Vector((0, 0, 0.040)), top, 0.012)
        pts = [top + Vector((0.030 * i, -0.010 * i, 0.020 * i - 0.012 * i * i)) for i in range(6)]
        m.set_tube("whip_lash", [tuple(q) for q in pts], [0.008, 0.008, 0.007, 0.006, 0.005, 0.004])
    elif pr == "plank_shoulder":
        O["plank"].location = p["shoulder_r"] + Vector((0.020, -0.020, 0.060))
        O["plank"].rotation_mode = "XYZ"; O["plank"].rotation_euler = Euler((0, 0, math.radians(80)))
    elif pr == "rope_coil":                          # three loops of rope hung over the left shoulder, down the side
        sh = p["shoulder_l"]
        c = Vector((0.030, tr[1] + 0.095, sh.z - 0.150)) + up        # outside the left arm, hung from the shoulder
        for i in range(3):
            rr, off = 0.140 - 0.014 * i, Vector((0.016 * i, 0.012 * i, -0.010 * i))
            pts = [c + off + Vector((rr * 0.70 * math.cos(a), rr * 0.20 * math.cos(a), rr * math.sin(a)))
                   for a in [k * 2 * math.pi / 8 for k in range(9)]]
            m.set_tube(f"rcoil{i}", [tuple(q) for q in pts], [0.024] * 9)
    elif pr == "crook":                              # a shepherd's crook: a tall staff ending in a hook
        b = hr + Vector((0.0, 0.0, -0.420))
        top = hr + Vector((0.0, 0.0, 0.420))
        hook = [top + Vector((0.050 * (1 - math.cos(a)), 0.0, 0.055 * math.sin(a))) for a in (0.0, 1.0, 2.0, 3.0)]
        pts = [b, hr, top] + hook[1:]
        m.set_tube("crook", [tuple(q) for q in pts], [0.014] * len(pts))
    elif pr == "letter_bag":                        # a satchel at the left hip, letters showing
        c = Vector((0.040, tr[1] + 0.040, s["belt_z"] - 0.020)) + up
        O["lbag"].location = c
        for i in range(3):
            O[f"letter{i}"].location = c + Vector((0.0, -0.040 + 0.040 * i, 0.090))
    elif pr == "board_front":
        c = (hl + hr) / 2 + Vector((0.050, 0, 0.300))
        O["board"].location = c
        for i, (dy, dz) in enumerate(((0.075, 0.040), (-0.065, 0.055), (0.010, -0.060))):
            O[f"notice{i}"].location = c + Vector((0.020, dy, dz))
    elif pr == "yoke":
        y = s["shoulder_z"] + 0.050
        m.put_segment("yoke", Vector((-0.030, 0.340, y)) + up, Vector((-0.030, -0.340, y)) + up, 0.018)
        for k, sg in (("l", 1), ("r", -1)):
            O[f"yoke_load_{k}"].location = Vector((-0.030, 0.330 * sg, y - 0.200 + lag(0.008) * sg)) + up
    elif pr == "book_stack":
        c = (hl + hr) / 2 + Vector((0.050, 0, 0.040))
        for i in range(7):
            O[f"bk{i}"].location = c + Vector((0.006 * (i % 2), 0.008 * ((i * 7) % 3 - 1), 0.052 * i))
    elif pr == "scroll_open":
        c = (hl + hr) / 2 + Vector((0.040, 0, 0.000))
        O["scroll_sheet"].location = c
        for k, dz in (("t", 0.100), ("b", -0.100)):
            m.put_segment(f"scroll_rod_{k}", c + Vector((0.004, 0.150, dz)), c + Vector((0.004, -0.150, dz)), 0.016)
    elif pr == "hammer_big":
        m.put_segment("bham_haft", hr - Vector((0, 0, 0.060)), hr + Vector((0.010, 0, 0.260)), 0.016)
        O["bham_head"].location = hr + Vector((0.020, 0, 0.270))
    elif pr == "crutch":
        top = hr + Vector((-0.020, 0.000, 0.120))
        foot = Vector((0.150, -0.300, 0.020))
        m.put_segment("crutch", foot, top, 0.022)
        m.put_segment("crutch_top", top + Vector((0.050, 0, 0.000)), top - Vector((0.070, 0, 0.000)), 0.016)
        m.put_segment("crutch_pad", top + Vector((0.040, 0, 0.012)), top - Vector((0.060, 0, -0.012)), 0.020)
    elif pr == "sling":
        a = p["shoulder_r"] + Vector((0.020, 0.000, 0.040))
        e, h = p["elbow_l"], hl
        pts = [a, a.lerp(h, 0.35) + Vector((0.050, 0, 0)), h + Vector((0.030, 0, -0.030)), e.lerp(h, 0.5) + Vector((0.030, 0, -0.040)),
               e + Vector((0.020, 0, -0.030)), p["shoulder_l"] + Vector((0.010, 0, 0.040))]
        m.set_tube("sling", [tuple(q) for q in pts], [0.036] * 6)
    elif pr == "coin_chain":
        m.put_segment("chain", hr, hr + Vector((0.010, 0, -0.110)), 0.008)
        O["coinsack"].location = hr + Vector((0.012 + lag(0.008), 0, -0.170))
    elif pr == "chest_back":
        c = Vector((-tr[0] - 0.080, 0, 0.760)) + up
        O["bchest"].location = c
        for i, dy in enumerate((0.070, -0.070)):
            O[f"bchest_band{i}"].location = c + Vector((0, dy, 0))
        O["bchest_lid"].location = c + Vector((0, 0, 0.090))
    elif pr in ("great_helm", "horned_helm"):
        lift = 0.050 if v_float(m) else 0.0
        c = head + Vector((-0.004, 0, 0.012 + lift))
        H.frustum(m, "ghelm", c - Vector((0, 0, 0.110)), (0.108, 0.104), 0.200)
        O["ghelm_top"].location = c + Vector((0, 0, 0.088))
        O["visor"].location = c + Vector((0.106, 0, 0.012))     # just proud of the helm's face (radius 0.104-0.108)
        O["visor_v"].location = c + Vector((0.104, 0, -0.040))
        if pr == "horned_helm":
            for k, sg in (("l", 1), ("r", -1)):
                b = c + Vector((-0.010, 0.108 * sg, 0.030))
                pts = [b + Vector((0.004 * i, (0.024 * i - 0.0022 * i * i) * sg, 0.008 * i + 0.0048 * i * i)) for i in range(6)]
                m.set_tube(f"ghorn_{k}", [tuple(q) for q in pts], [0.032, 0.028, 0.023, 0.018, 0.012, 0.005])
    elif pr == "soulfire":
        c = Vector((0.004, 0, s["shoulder_z"] + 0.060)) + up
        O["soulfire"].location = c
        for i, (dy, hgt) in enumerate(((0.050, 0.110), (-0.050, 0.100), (0.000, 0.130))):
            b = c + Vector((0.020, dy, 0.010))
            m.put_segment(f"flame{i}", b, b + Vector((lag(0.01), 0, hgt)), 0.034)
    elif pr == "lightning":
        b = hr + Vector((0.030, 0, 0.040))
        for i, (dy, dz) in enumerate(((0.060, 0.120), (-0.050, 0.130), (0.010, 0.170))):
            pts = [b + Vector((0.070 * k, (dy * 1.8 * k / 4) + 0.035 * (1 if k % 2 else -1) * (k > 0), dz * 1.6 * k / 4 - 0.02 * k)) for k in range(5)]
            m.set_tube(f"bolt{i}", [tuple(q) for q in pts], [0.016, 0.015, 0.013, 0.010, 0.006])
    elif pr == "cap_horns":
        for k, sg in (("l", 1), ("r", -1)):
            b = head + Vector((-0.020, 0.090 * sg, 0.090))
            m.put_segment(f"chorn_{k}", b, b + Vector((0.006, 0.028 * sg, 0.050)), 0.022)
    elif pr == "javelins_back":
        for i in range(3):
            b = Vector((-tr[0] - 0.050, 0.040 * (i - 1), 0.420)) + up
            tip = b + Vector((-0.050, 0.110 * (i - 1), 0.740 - 0.040 * abs(i - 1)))
            m.put_segment(f"jav{i}", b, tip, 0.011)
            m.put_segment(f"jav_tip{i}", tip - Vector((0, 0, 0.010)), tip + (tip - b).normalized() * 0.090, 0.026)
    elif pr == "javelin_hand":
        d = Vector((0.95, 0.0, 0.18)).normalized()
        m.put_segment("javh", hr - d * 0.300, hr + d * 0.400, 0.012)
        m.put_segment("javh_tip", hr + d * 0.370, hr + d * 0.470, 0.026)
    elif pr == "buckler_arm":
        c = hl + Vector((0.050, 0.040, 0.020))
        O["buckler_a"].location = c
        O["buckler_boss"].location = c + Vector((0.020, 0, 0))
    elif pr == "tower_shield":
        c = Vector((0.050, tr[1] + 0.090, 0.360)) + up
        O["tshield"].location = c
        O["tshield_rim"].location = c - Vector((0.008, 0, 0))
        O["tshield_mark"].location = c + Vector((0.026, 0, 0.060))
        for k, sg in (("l", 1), ("r", -1)):                 # two short horns rising from the top corners
            b = c + Vector((0.010, 0.066 * sg, 0.220))
            pts = [b + Vector((0.002 * i, 0.010 * i * sg, 0.018 * i)) for i in range(6)]
            m.set_tube(f"shorn_{k}", [tuple(q) for q in pts], [0.024, 0.021, 0.018, 0.014, 0.009, 0.004])
    elif pr == "mace":
        top = hr + Vector((0.030, 0, 0.270))
        m.put_segment("mace_haft", hr - Vector((0, 0, 0.080)), top, 0.018)
        O["mace_head"].location = top
        for i in range(4):
            a = math.pi / 2 * i
            o = O[f"flange{i}"]
            o.location = top + Vector((0.050 * math.cos(a), 0.050 * math.sin(a), 0))
            o.rotation_mode = "XYZ"; o.rotation_euler = Euler((0, 0, a))
    elif pr == "pauldrons":
        for k in ("l", "r"):
            O[f"paul_{k}"].location = p[f"shoulder_{k}"] + Vector((-0.004, 0.012 * (1 if k == "l" else -1), 0.030))
    elif pr == "bone_sash":
        pts = [Vector((tr[0] * (1.08 - 0.1 * abs(f - 0.5)), tr[1] * (0.85 - 1.7 * f), 0.86 - 0.30 * f)) + up for f in [i / 5 for i in range(6)]]
        m.set_tube("bsash", [tuple(q) for q in pts], [0.030] * 6)
    elif pr == "horn_curved":
        # (Jay, 2026-12-23: "the triangle in taskmaster rhens hand is not recognizable"; the lead: held out it read as
        # a torch): an ox horn hung at his right hip on its strap, mouthpiece up at the belt, curving down to the
        # bell, which ends low and points down with a bright brass rim
        bz = s["belt_z"]
        b = Vector((tr[0] * 0.55, -(tr[1] + 0.030), bz + 0.030)) + up
        pts = [b + Vector((0.007 * i * i - 0.014 * i, -0.006 * i, -0.040 * i + lag(0.004) * i)) for i in range(6)]
        m.set_tube("chorn", [tuple(q) for q in pts], [0.012, 0.017, 0.023, 0.030, 0.038, 0.046])
        bell = pts[-1]; d = (pts[-1] - pts[-2]).normalized()
        H.frustum(m, "chorn_rim", bell + d * 0.006 - Vector((0, 0, 0.011)), (0.050, 0.050), 0.020)
        m.put_segment("chorn_mouth", b - d * 0.020, b + d * 0.006, 0.015)
        sh2 = p["shoulder_l"] + Vector((-0.020, 0.010, 0.030))
        sp = [b + Vector((0, 0, 0.010)), Vector((tr[0] * 1.02, -tr[1] * 0.45, bz + 0.140)) + up,
              Vector((tr[0] * 0.95, tr[1] * 0.30, s["shoulder_z"] - 0.020)) + up, sh2, sh2 + Vector((-0.060, 0, -0.060))]
        m.set_tube("chorn_strap", [tuple(q) for q in sp], [0.010] * 5)
    elif pr == "horn_held":                         # carried at the chest, bell forward: the face stays clear
        b = hr + Vector((-0.020, 0, 0.000))
        m.put_segment("bighorn", b, b + Vector((0.260, 0.000, 0.090)), 0.066)
        m.put_segment("bighorn_band", b + Vector((0.040, 0, 0.012)), b + Vector((0.058, 0, 0.018)), 0.056)
    elif pr == "horn_raised":
        b = hr + Vector((0.020, 0, 0.000))
        m.put_segment("bighorn", b, b + Vector((-0.080, 0.000, 0.300)), 0.070)
        m.put_segment("bighorn_band", b + Vector((-0.010, 0, 0.040)), b + Vector((-0.014, 0, 0.060)), 0.060)
    elif pr == "chest_shoulder":
        c = p["shoulder_l"] + Vector((-0.030, 0.020, 0.120 + lag(0.006)))
        O["strongbox"].location = c; O["strongbox_band"].location = c
    elif pr == "pouches":
        for i, ang in enumerate((0.8, 1.6, -0.9)):
            O[f"pouch{i}"].location = Vector((tr[0] * 1.05 * math.cos(ang), tr[1] * 1.05 * math.sin(ang), s["belt_z"] - 0.040)) + up


def v_float(m):
    return bool(m.variant.get("float_helm"))


def assign_depth_parts(m, depth_of):
    return None


def module_globals(key, variant, v):
    """What render_creature.py needs from a model module."""
    parts = parts_for(v)
    if not v.get("only"):
        v["_tag"] = ("old_" if __import__("os").environ.get("PL5_OLDLEGS") else "") + f"{key}_{variant}"
    return dict(
        NAME=f"pl5sk_{key}_{variant}".lower(), WALK_FRAMES=8, PALETTE=f"pl5sk_{key}_{variant}".lower(),
        REFERENCE=None, PROJECTION="oblique", CANVAS_OFFSET=H.CANVAS_OFFSET, PARTS=parts,
        PIXEL_RULES=rules_for(v, parts),
        build=lambda model_cls, facing: build(model_cls, facing, v), pose=pose, assign_depth_parts=assign_depth_parts,
    )
