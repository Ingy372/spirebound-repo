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
P.RIGID_WITH.update({"door_edge": "door_rim"})
SENT_BACK = {"vault_warden_east": "vault_warden"}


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
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or ["vault_warden_east"]:
        P.build(n)
        sheet(n)
