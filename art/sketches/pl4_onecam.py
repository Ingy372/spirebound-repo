#!/usr/bin/env python3
"""PL4 and HL9: the three wardens and the Hornguard drawn again under one camera (art/sketches/onecam.py), after Jay sent
them back on 2026-12-25 for the heavy lean back and the weapons behind the body facing south.

  python art/sketches/pl4_onecam.py [vault keep drowned hornguard]   -> .local/review/pl4/onecam/<name>/<V>_0.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pl4_finish as P  # noqa: E402
from pl4_finish import BRASS, CRIMSON, CRYSTAL, DROWN, GLOW, GOLD, IRON, LEATHER, LINEN, ROYAL, RUST, STEEL, WEED, WOOD, ring  # noqa: E402
from hl9_fable import BONE, BRONZE, OXRED  # noqa: E402
from onecam import Fig, Stack, place, slant  # noqa: E402

OUT = P.ROOT / ".local" / "review" / "pl4" / "onecam"
TORSO = Stack([(23, -1, 7, 9), (30, 0.6, 7.6, 10), (38, 2.4, 8, 12), (43, 3.4, 5.6, 9)])
FAULD = Stack([(15, 0, 9, 11.4), (20, -0.6, 8.2, 10.4), (25, -0.8, 7, 9)])
# standing tall (Fable, 2026-12-25): the chest over the hips, not carried forward; only the camera slants him
TALL = Stack([(23, -.4, 7, 9), (30, 0, 7.6, 10), (38, .5, 8, 12), (43, .8, 5.6, 9)])


def man(g, plate, boot=None, leg=None, lo=1.0, hi=5.4, head=(7.5, 0, 50), rh=(14, -13, 27), lh=(12, 14, 27), torso=None, fauld=None, sleeve=None, pauld=None, hand=None, trim=GOLD, knee=None, tall=False):
    """The build all four share: knees bent and feet planted apart, chest carried forward over the toes, head forward of it."""
    boot, leg, sleeve, pauld, hand = boot or plate, leg or plate, sleeve or plate, pauld or plate, hand or plate
    feet = (("r", -6.6, 2.4), ("l", 6.6, -2.4)) if g.v != "E" else (("r", -6.8, -4), ("l", 6.8, 5.4))
    if tall:                                                   # legs straight under the hips, feet a little apart
        feet = (("r", -5.8, 1.0), ("l", 5.8, -1.0)) if g.v not in "EW" else (("r", -5.8, -2.2), ("l", 5.8, 2.6))
    kf = (.8, 2.2) if tall else (3, 4.6)
    for n, s, f in feet:
        sg = 1 if s > 0 else -1
        g.limb(f"leg_{n}", [(-1 + tall, s * .8, 23), (f + kf[0], s * 1.05, 13), (f, s * 1.1, 4)], (8.4, 6.8), leg, lo=lo * .9, hi=hi * .92)
        g.ball(f"knee_{n}", (f + kf[1], s * 1.05, 12.6), 3.0, knee or plate, bias=1, lo=lo + 1, hi=hi + .6, r=2)
        g.hull(f"boot_{n}", [(f + a, s * 1.1 + b + sg * a * .12, u) for a, w, u in ((-4, 3, 0), (-3.6, 2.8, 5), (2, 3.6, 5), (7, 3.6, 0), (6.4, 3.0, 2.6), (9, 2, 0)) for b in (-w, w)],
               boot, bias=-3, lo=lo + .6, hi=hi + .8, r=2)
        if g.v in "SE":
            g.line([(f + a, s * 1.1 + b, 5) for a, b in ((2.4, -3.8), (4.4, -2), (4.8, 0), (4.4, 2), (2.4, 3.8))], trim, 5, [f"boot_{n}", f"leg_{n}"])
    g.stack("fauld", fauld or FAULD, plate, lo=lo, hi=hi - .4, r=2)
    g.stack("torso", torso or (TALL if tall else TORSO), plate, lo=lo, hi=hi, r=3)
    for n, s, h in (("r", -1, rh), ("l", 1, lh)):
        sh = (.8 if tall else 3.4, s * 12.6, 40.5)
        el = ((sh[0] + h[0]) / 2 - 3.4, (sh[1] + h[1]) / 2 + s * 3.2, min(31, (sh[2] + h[2]) / 2 - 3))
        g.limb(f"arm_{n}", [sh, el, h], (7, 5.6), sleeve, lo=lo + .2, hi=hi, bias=1)
        g.ball(f"hand_{n}", h, 3.1, hand, bias=6, lo=lo + 1.6, hi=hi + 1.2, r=2)
        g.ball(f"pauldron_{n}", (sh[0], sh[1] + s * .8, 42), (5.8, 5.4, 5.0), pauld, bias=6, lo=lo + 1, hi=hi + 1.2, r=3)
    return head


def helm(h, r=8.6, up=8.4, down=8.2, flat=0.8):
    f, s, u = h
    return Stack([(u - down, f - 1, r * .74, r * .74, s), (u - down + 3, f - .4, r * .96, r * .96, s), (u, f, r, r, s), (u + up * .55, f, r * .93, r * .93, s), (u + up, f - .4, r * flat, r * flat, s)])


def trims(g, rmp, tone, plate, f=3.4):
    for n, s in (("r", -1), ("l", 1)):
        st = Stack([(37, f, 5.2, 4.8, s * 13.4), (42, f, 5.8, 5.4, s * 13.4), (47, f, 1, 1, s * 13.4)])
        g.band(st, 39, rmp, tone, [f"pauldron_{n}"])
        g.band(st, 43.4, None, -1.6, [f"pauldron_{n}"])


TURN = {"E": 26, "W": 8}


def face_at(g, st, u, ang=30):
    """Where the visor shows: dead ahead facing south, on the near edge of the face from the sides, nowhere from behind."""
    a = {"S": 0, "E": -ang, "W": ang + 12, "N": 180}[g.v]
    q, n = st.surf(a, u)
    return q, (n if g.v != "N" else (1, 0, 0))


# ---------------------------------------------------------------------------------------------------------------------
def upright_from(g, hand, dx=0.0, dy=0.0):
    x, y = g.pr(hand)
    return x + dx, y + dy


def vault(v, kx=0.32, tall=False):
    """The door bearer: black plate, the keyhole helm, the vault door on his left arm, the key sword upright in his right."""
    g = Fig(v, 1.0, kx, TURN.get(v, 0))
    rh, lh = {"S": (15, -20, 27), "W": (24, -13, 24), "E": (22, -15, 27), "N": (13, -17, 28)}[v], {"E": (17, 15, 28), "W": (10, 15, 27)}.get(v, (12, 13, 28))
    if tall:        # facing east the key is in the near hand and the door on the far arm behind him; facing west the door is in front
        rh = {"S": (11, -19, 28), "W": (17, -12, 27), "E": (18, -15, 28), "N": (9, -17, 28)}[v]
        lh = {"E": (5, 14, 28), "W": (8, 15, 27)}.get(v, (9, 13, 28))
    h = man(g, IRON, lo=1.1, hi=5.6, rh=rh, lh=lh, tall=tall, head=(2.4, 0, 50) if tall else (7.5, 0, 50))
    TS = TALL if tall else TORSO
    # the cape, hung from the shoulders behind him
    top = [(-1.6, s, 42) for s in (-10, -5, 0, 5, 10)]
    hem = [(-9 - (i % 2) * .6, s, 7 + (i % 2) * 3.4) for i, s in enumerate((15, 11.4, 7.6, 3.8, 0, -3.8, -7.6, -11.4, -15))]
    g.flat("cape", top + [(-7.5, 14, 28)] + hem + [(-7.5, -14, 28)], CRIMSON, (-9, 0, 26), lo=1, hi=5.2, r=4)
    for s in (-9, -4.4, 0, 4.4, 9):
        n = [(-1, 0, .1)] * 8
        t = np.linspace(0, 1, 8)
        g.line([(-3 - 5.6 * a, s * (1 + .25 * a), 38 - 27 * a) for a in t], None, -1.3 if s != -4.4 else 1.0, ["cape"], n)
    st = helm(h)
    g.stack("helm", st, IRON, bias=8, lo=1.4, hi=6.4, r=3)
    g.hull("helm_top", [st.surf(a, h[2] + 8.4, -.8)[0] for a in range(0, 360, 20)], IRON, bias=12, lo=4.2, hi=6.4, r=2, sep=None)
    g.band(st, h[2] + 4.8, GOLD, 5, ["helm"])
    g.line([(-1.6, a, 42.4) for a in (-9, 0, 9)], GOLD, 5, ["cape"], [(-1, 0, .1)] * 3)
    g.dots(st, [(a, h[2] + u) for a in ((38, -38) if v == "S" else (80, -80) if v == "E" else (140, -140, 100)) for u in (1.6, -3.6)], GOLD, 6, ["helm"])
    q, n = face_at(g, st, h[2] - .6)
    if v == "S":
        g.pixels(q, n, ["ooooo", "oGGGo", "oGHGo", "ooGoo", ".oGo.", ".oGo.", "..o.."], {"o": (IRON, 0), "G": (GLOW, 5), "H": (GLOW, 7)}, ["helm"])
    else:
        g.pixels(q, n, ["oooo", "oGHo", "oGHo", "ooGo", ".oGo", ".oGo", "..oo"], {"o": (IRON, 0), "G": (GLOW, 5), "H": (GLOW, 7)}, ["helm"])
    g.seam(st, 180, h[2] - 7, h[2] + 4, None, -1.4, ["helm"])
    g.band(FAULD, 16.2, GOLD, 4.4, ["fauld"])
    g.band(FAULD, 20.4, None, -1.4, ["fauld"])
    g.seam(TS, 0, 25, 41, None, 1.2, ["torso"])
    g.band(TS, 31, None, -1.2, ["torso"])
    trims(g, GOLD, 4.8, IRON, .8 if tall else 3.4)
    # the vault's round door
    c, nn = {"E": (27, 15, 27), "W": (15, 17, 26)}.get(v, (18, 13, 27)), {"E": (1, .22, .16), "W": (1, .55, .1)}.get(v, (1, 0, .16))
    if tall:
        c, nn = {"E": (4, 17, 27), "W": (7, 17.5, 26)}.get(v, (13, 13, 27)), {"E": (.45, 1, .12), "W": (.3, 1, .12)}.get(v, (1, 0, .16))
    face = [g.disc(c, nn, 10.6, t) for t in (-1.6, 1.4)]
    front = g.faces(nn)
    g.hull("door_rim", face[0] + face[1], BRASS, bias=5, lo=1.6, hi=6.4, r=2)
    side = 1.4 if front else -1.6
    inner = g.disc(c, nn, 8.6, side)
    g.flat("door_face", inner, STEEL if front else IRON, c, bias=6, lo=2.6 if front else 1.6, hi=6.2 if front else 4.4, r=3)
    if front:
        a, b = g.disc(c, nn, 7.4, side), g.disc(c, nn, 9.6, side)
        g.line([a[0], a[20]], IRON, 2, ["door_face"]); g.line([a[10], a[30]], IRON, 2, ["door_face"])
        g.ball("door_hub", tuple(np.array(c) + np.array(nn) * 1.8), 2.5, GOLD, bias=9, lo=2.6, hi=7, r=1)
        for i in range(0, 40, 5):
            g.line([b[i]], BRASS, 1, ["door_rim"])
    # the key sword, upright: the bow under the fist, the bit at the top turned away from him
    x, y = upright_from(g, rh)
    top = {"E": -18, "W": -21}.get(v, -23)
    out = -1
    if v in "NE":
        out = 1
    z = 30 if v in "SE" else 0
    g.screen("key_shaft", "tube", [(x, y + 6), (x, y + top)], (2.4, 2.4), GOLD, rh, z, smooth=False, lo=3, hi=7, r=1)
    g.ball("fist", rh, 3.2, IRON, bias=z + 20, lo=2.4, hi=7, r=2)
    g.screen("key_bit", "hulls", [[(x + out * a, y + b) for a, b in ((0, top - 1.6), (6.4, top - 1.6), (6.4, top + 1.6), (4, top + 1.6), (4, top + 3.6), (6.4, top + 3.6), (6.4, top + 7), (0, top + 7))]], 0, GOLD, rh, z + .5, lo=2, hi=6.4, r=2)
    g.mark(lambda p, _P: None)
    bow = (x, y + 9.4)
    import onecam
    g.screen("key_bow", "hulls", [[(bow[0] + 4.2 * np.cos(t), bow[1] + 4.2 * np.sin(t)) for t in np.linspace(0, 6.3, 24)]], 0, GOLD, rh, z + 1, lo=2, hi=7, r=2)
    g.screen("key_eye", "hulls", [[(bow[0] + 1.9 * np.cos(t), bow[1] + 1.9 * np.sin(t)) for t in np.linspace(0, 6.3, 16)]], 0, IRON, rh, z + 1.2, flat=0.4, sep=None)
    return g


def tabard(g, rmp, hem, tone=4.8, back=True):
    for a0, a1 in ((-52, 52), (128, 232))[:2 if back else 1]:
        g.patch(TORSO, a0, a1, 23, 43, rmp, 0, ["torso"])
        g.patch(FAULD, a0 + 4, a1 - 4, 14.6, 25, rmp, 0, ["fauld"])
        for a in (a0 + 24, a1 - 30):
            g.seam(TORSO, a, 24, 40, None, -1.2, ["torso"])
            g.seam(FAULD, a, 15, 24, None, -1.2, ["fauld"])
        g.band(FAULD, 15.6, hem, tone, ["fauld"], a0 + 4, a1 - 4)


def board(g, c, nn, w, z0, z1, name, rim, face, fr=(1.6, 6), ff=(2, 5), inset=1.8, spikes=0, bias=5, hang=0.0):
    """A shield that is a plate facing nn: its outline, thickness and face; returns a mapper (across, up) -> space."""
    n = np.array(nn, float) / np.linalg.norm(nn)
    a = np.cross((0, 0, 1.0), n); a /= np.linalg.norm(a)                  # across, toward his left
    up = np.cross(n, a)
    at = lambda i, j, t=0.0: tuple(np.array(c) + a * (i + hang * j) + up * j + n * t)     # noqa: E731
    sd = 1 if g.faces(nn) else -1
    out = [(-w, z1), (w, z1), (w, z0 + 5), (0, z0), (-w, z0 + 5)] if not spikes else [(-w, z1), (w, z1), (w, z0), (-w, z0)]
    g.hull(name + "_rim", [at(i, j, t) for i, j in out for t in (-1.2, 1.2)], rim, bias=bias, lo=fr[0], hi=fr[1], r=2)
    k = inset
    g.flat(name, [at(i * (w - k) / w, j + (-k if j > 0 else k * 1.3), 1.2 * sd) for i, j in out], face, c, bias=bias + 1, lo=ff[0], hi=ff[1], r=3)
    return at, sd


def mace(g, hand, z, top=-15, foot=8, head=(4.4, 5.0)):
    """Straight up and down on the picture in every view (Jay)."""
    x, y = upright_from(g, hand)
    g.screen("mace_shaft", "tube", [(x, y + foot), (x, y + top)], (2.4, 2.4), IRON, hand, z, smooth=False, lo=3, hi=7, r=1)
    e = [[(x + head[0] * np.cos(t), y + top - 3 + head[1] * np.sin(t)) for t in np.linspace(0, 6.28, 24)]]
    g.screen("mace_bit", "hulls", e, 0, IRON, hand, z + 1, lo=2.4, hi=7, r=2)
    g.screen("mace_tip", "tube", [(x, y + top - 7.6), (x, y + top - 10.4)], (2.2, .8), IRON, hand, z + 1.1, smooth=False, lo=3, hi=7, r=1)
    def cuts(p, PP):
        ox, oy = PP(hand)
        for k in (-2.4, 0, 2.4):
            p.stroke([(ox - 4, oy + top - 3 + k), (ox + 4, oy + top - 3 + k)], -2.4, on=["mace_bit"])
    g.mark(cuts)


def keep(v, kx=0.32):
    """The gate: bright plate, the keep's blue, the cross visor and plume, a length of portcullis for a shield, the mace."""
    g = Fig(v, 0.94, kx, TURN.get(v, 0))
    g.lift = 2
    rh, lh = {"S": (14, -20, 27), "W": (27, -13, 25), "E": (23, -15, 25), "N": (12, -18, 28)}[v], {"E": (18, 15, 28)}.get(v, (12, 13, 28))
    h = man(g, STEEL, lo=2, hi=6, rh=rh, lh=lh)
    tabard(g, ROYAL, GOLD)
    st = helm(h, flat=.6)
    g.stack("helm", st, STEEL, bias=8, lo=2.4, hi=6.8, r=3)
    g.band(st, h[2] - 7, GOLD, 5, ["helm"])
    arc = [(h[0] + 9.4 * np.cos(t) - .6, h[2] - 1 + 12.4 * np.sin(t)) for t in np.linspace(.75, 3.0, 12)]
    inn = [(h[0] + 7 * np.cos(t) - .6, h[2] - 1 + 8 * np.sin(t)) for t in np.linspace(3.0, .75, 12)]
    for i in range(11):
        q = [(f, s, u) for f, u in (arc[i], arc[i + 1], inn[10 - i], inn[11 - i]) for s in (-1.5, 1.5)]
        g.crest = getattr(g, "crest", []) + [q]
    from onecam import hullpts
    g.add("crest", "hulls", [hullpts([g.pr(a) for a in q]) for q in g.crest], 0, ROYAL, (h[0], 0, h[2] + 9), 12, lo=2, hi=6.4, r=2)
    q, n = face_at(g, st, h[2] - 1)
    k = {"o": (IRON, 0)}
    g.pixels(q, n, ["ooooo", "..o..", "..o..", "..o.."] if v == "S" else ["oooo", ".oo.", "..o.", "..o."] if v == "E" else ["oooo", ".o..", ".o..", ".o.."], k, ["helm"])
    trims(g, GOLD, 5, STEEL)
    q, n = TORSO.surf(0 if v == "S" else -18, 32)
    g.pixels(q, n, ["GGG", "G.G", "GGG", ".G.", ".G.", ".G.", ".G.", ".GG", ".G.", ".GG"], {"G": (GOLD, 6)}, ["torso", "fauld"])
    q, n = FAULD.surf(-118 if v != "W" else 118, 21)
    g.pixels(q, n, [".G.", "G.G", ".G.", "G.G", "G.G"], {"G": (GOLD, 6)}, ["fauld"])
    # the length of portcullis on the left arm
    nn = {"E": (1, .26, 0), "W": (1, .55, 0)}.get(v, (1, 0, .1))
    at, sd = board(g, (25, 15, 26) if v == "E" else (18, 13.4, 25), nn, 9.4, -11.6, 13, "gate", IRON, IRON, (2, 4.4), (.6, .7), inset=1.4, spikes=1, hang={"S": g.kx, "N": -g.kx}.get(v, 0))
    bars, rows = ((-6, -2, 2, 6) if v in "NS" else (-3.6, 3.6)), ((-8, 0, 8) if v in "NS" else (-5, 5))
    for i in bars:
        g.limb(f"tooth_{i}", [at(i, -11, 0), at(i, -15.4, 0)], (3, 1), IRON, bias=4.5, lo=1, hi=4, r=1)
        g.line([at(i, -14, 1.2 * sd), at(i, 13, 1.2 * sd)], IRON, 5 if sd > 0 else 4, ["gate", "gate_rim"])
    for j in rows:
        if v in "NS":
            g.line([at(-9.4, j, 1.2 * sd), at(9.4, j, 1.2 * sd)], IRON, 5.6 if v == "S" else 4, ["gate", "gate_rim"])
        if v != "N":
            for i in bars:
                g.line([at(i, j, 1.2 * sd)], STEEL, 7, ["gate", "gate_rim"])
    z = 30 if v in "SE" else 0
    mace(g, rh, z, foot=6)
    g.ball("fist", rh, 3.2, STEEL, bias=z + 20, lo=3, hi=7, r=2)
    return g


def drowned(v, kx=0.32):
    """Weed and anchor: drowned plate, one cold light in the helm, the anchor stood on its crown before him."""
    g = Fig(v, 0.94, kx, TURN.get(v, 0))
    lh = {"S": (15, 24, 28), "N": (10, 22, 29), "E": (23, 14, 28), "W": (29, 12, 27)}[v]
    rh = (7, -16, 22)
    h = man(g, DROWN, lo=1.2, hi=5.4, rh=rh, lh=lh, trim=RUST)
    st = helm(h, flat=.62)
    g.stack("helm", st, DROWN, bias=8, lo=1.6, hi=6.4, r=3)
    c = {"E": -26, "W": 34}.get(v, 0)                                         # the face plate, darker, let into the helm
    if v != "N":
        g.patch(st, c - 42, c + 42, h[2] - 8, h[2] + 3.4, DROWN, -1.1, ["helm"])
        g.band(st, h[2] + 4.2, None, 1.4, ["helm"], c - 60, c + 60)
        g.seam(st, c, h[2] + 3, h[2] + 8, None, 1.0, ["helm"])
        g.dots(st, [(c + a, h[2] - 4.6) for a in (-14, 0, 14)], DROWN, 0, ["helm"])
    g.band(st, h[2] + 3, DROWN, .8, ["helm"])
    g.band(FAULD, 16.4, RUST, 4.4, ["fauld"])
    g.band(FAULD, 20.4, None, -1.4, ["fauld"])
    g.band(TORSO, 31, None, -1.4, ["torso"])
    g.seam(TORSO, 0, 26, 41, None, 1.2, ["torso"])
    g.dots(TORSO, [(24, 35), (-34, 28), (200, 30), (150, 37)], LINEN, 6, ["torso"])
    g.dots(FAULD, [(-60, 19), (160, 19)], LINEN, 6, ["fauld"])
    trims(g, RUST, 4.6, DROWN)
    q, n = face_at(g, st, h[2] - 1)
    g.pixels(q, n, ["ooooo", "oCHCo", "ooooo"] if v == "S" else ["oooo", "oHCo", "oooo"], {"o": (DROWN, 0), "H": (CRYSTAL, 7), "C": (CRYSTAL, 4)}, ["helm"])
    # the weed: three strands down his back, one over the right shoulder
    kw = dict(lo=1.5, hi=5.8, r=1)
    for i, (s, e) in enumerate(((-6.5, 17), (1, 12), (8, 20)) if v != "W" else ((-7, 24), (9, 15))):
        g.limb(f"weed_{i}", [(h[0] - 7.4, s * .7, 54 - abs(s) * .3), (h[0] - 9.8, s, 47), (-5.8, s * 1.15, 38), (-9.4, s * 1.1 + 1.6, 28), (-10.4, s * 1.2 - .8, e)], (3.4, 1.4), WEED, bias=14 if v in "NW" else -6, **kw)
    k = 5.4 if v == "S" else 0                                                 # facing us it hangs down his breast, not his arm
    g.limb("weed_f", [(2, k - 13.4, 47.4), (8.8, k - 15, 42), (9.6 + k / 2, k - 13.4, 34), (10.4, k - 12, 27)], (3.2, 1.4), WEED, bias=12, **kw)
    # the anchor, upright, his left hand on its shaft
    x, y = upright_from(g, lh)
    z = 34 if v != "N" else -30
    w = 1.0 if v in "NS" else .82
    top, bot = y - 22, y + 21
    A = lambda a, b: (x + a * w, bot + b)                                              # noqa: E731
    R = dict(lo=1.4, hi=5.8, r=1)
    g.screen("fluke", "tube", P.spl([A(-9.4, -9), A(-7, -3.4), A(0, 0), A(7, -3.4), A(9.4, -9)]), (3.6, 3.6), RUST, lh, z, smooth=False, **R)
    for sg in (-1, 1):
        g.screen(f"fluke_{sg}", "hulls", [[A(sg * 6.2, -7.4), A(sg * 9.2, -15.4), A(sg * 12, -7)]], 0, RUST, lh, z + .2, **R)
    g.screen("shaft", "tube", [(x, top), (x, bot)], (3, 3), RUST, lh, z + .4, smooth=False, **R)
    g.screen("stock", "tube", [(x - 6.4 * w, top + 4), (x + 6.4 * w, top + 4)], (2.8, 2.8), RUST, lh, z + .5, smooth=False, **R)
    for nme, rr, rm, kk in (("ring", 3.5, RUST, dict(R)), ("ring_eye", 1.5, IRON, dict(flat=.4, sep=None))):
        g.screen(nme, "hulls", [[(x + rr * np.cos(t), top - 1.6 + rr * np.sin(t)) for t in np.linspace(0, 6.3, 22)]], 0, rm, lh, z + (.6 if rr > 2 else .7), **kk)
    g.screen("weed_a", "tube", [(x - 3.6 * w, top + 5), (x - 5, top + 9), (x - 3, top + 13), (x - 4.6, top + 17)], (2.8, 1.2), WEED, lh, z + .8, **kw)
    g.mark(lambda p, PP: p.stroke([(PP(lh)[0] + 1, PP(lh)[1] - 16), (PP(lh)[0] + 1, PP(lh)[1] + 19)], -1.6, on=["shaft"]))
    g.ball("fist", lh, 3.3, DROWN, bias=z + 20, lo=2.4, hi=6.8, r=2)
    return g


def hornguard(v="E", kx=0.32):
    """Jay's sketch C: bronze helm with wide horns, ox-red tabard over iron, the horned skull shield, the flanged mace."""
    g = Fig(v, 0.76, kx, TURN.get(v, 0))
    g.lift = 4.6
    rh, lh = (23, -14, 28), (23, 15, 27)
    h = man(g, IRON, boot=LEATHER, leg=LEATHER, pauld=IRON, hand=LEATHER, trim=BRONZE, knee=BRONZE, lo=1.8, hi=5.8, rh=rh, lh=lh)
    g.patch(FAULD, 0, 360, 14.6, 25, LEATHER, .4, ["fauld"])
    tabard(g, OXRED, BONE, 5)
    g.band(TORSO, 24, LEATHER, 1.6, ["torso", "fauld"])
    g.dots(TORSO, [(a, 24) for a in (-70, -45, -20, 5, 30)], BRONZE, 7, ["torso", "fauld"])
    g.band(TORSO, 40, BONE, 5, ["torso"], -50, 50)
    st = helm(h, flat=.55)
    g.stack("helm", st, BRONZE, bias=8, lo=2, hi=7, r=3)
    g.band(st, h[2] - 6.6, BRONZE, 1.4, ["helm"])
    g.band(st, h[2] + 4, BRONZE, 2, ["helm"])
    q, n = face_at(g, st, h[2] - 1.4)
    g.pixels(q, n, ["ooooo", "..oo.", "..o..", "..o.."], {"o": (IRON, 0)}, ["helm"])
    # the horns: rooted on either side of the helm in an iron cuff, wide, sweeping out and up
    x, y = g.pr((h[0], 0, h[2] + 2))
    for nme, sg, pts, z in (("r", -1, ((-5, 0), (-10, -1), (-13.4, -5), (-13, -10), (-9, -14.4)), 14), ("l", 1, ((4, -4), (9, -6), (12.8, -9), (13.6, -13), (11.4, -17.4)), -4)):
        g.screen(f"horn_{nme}", "tube", P.spl([(x + a, y + b) for a, b in pts]), (4.8, 1.2), BONE, h, z, smooth=False, lo=2.4, hi=7, r=2)
        g.screen(f"cuff_{nme}", "tube", [(x + pts[0][0], y + pts[0][1] - 1.6), (x + pts[0][0], y + pts[0][1] + 1.6)], (2.4, 2.4), IRON, h, z + .5, smooth=False, lo=2.4, hi=6, r=1)
    trims(g, BRONZE, 6, IRON)
    nn = (1, -.1, 0)
    at, sd = board(g, (29, 14, 26), nn, 8.4, -17, 14, "shield", BRONZE, IRON, (1.8, 6.4), (2, 5))
    for nme, sg in (("a", -1), ("b", 1)):
        g.limb(f"shorn_{nme}", [at(sg * 5.6, 13), at(sg * 9.4, 16), at(sg * 9.6, 21), at(sg * 6.6, 26)], (4, 1.2), BONE, bias=8, lo=2.6, hi=7, r=1)
    g.pixels(at(0, 0, 1.2), nn, ["B....", "B...B", "BBBBB", ".oBo.", ".BBB.", "..BB.", "..BB."], {"B": (BONE, 6), "o": (IRON, 0)}, ["shield"])
    for i, j in ((-6, 10), (6, 10), (-6, -9), (6, -9)):
        g.line([at(i, j, 1.2)], BRONZE, 7, ["shield"])
    mace(g, rh, 30, top=-11, foot=7, head=(4, 4.4))
    g.ball("fist", rh, 3.4, LEATHER, bias=50, lo=3, hi=7, r=2)
    return g


FIGS = {"vault": vault, "keep": keep, "drowned": drowned, "hornguard": hornguard,
        "vault_tall": lambda v, kx=0.32: vault(v, kx, tall=True)}

SLANT = {}


def build(name, views="NESW", kx=0.32, tag="", verbose=True):
    figs = {v: FIGS[name](v, kx) for v in views}
    at, size = place(figs)
    d = OUT / (name + tag)
    d.mkdir(parents=True, exist_ok=True)
    out = {}
    for v in views:
        p = figs[v].draw(*at[v])
        img, *note = P.tidy(np.array(p.render("E")))
        out[v] = Image.fromarray(img)
        out[v].save(d / f"{v}_0.png")
        m = p.of(*[n for n in p.names if n.split("_")[0] in ("helm", "torso", "fauld", "leg", "knee", "boot")])
        ys = np.nonzero(m.any(1))[0]
        SLANT[name + tag, v] = body = float(np.polyfit(-ys, [np.nonzero(m[y])[0].mean() for y in ys], 1)[0])    # minus: the top goes left
        if verbose:
            print(name + tag, v, "size", size[v], "at", tuple(round(q, 1) for q in at[v]), "slant: whole %+.2f, body %+.2f" % (slant(img), body), "CLIPPED" if p.clipped else "", *note)
    return out


def sheet(names, views="NESW", z=6, path=None):
    im = Image.new("RGBA", (len(views) * 64 * z, len(names) * 64 * z), (150, 150, 150, 255))
    for r, n in enumerate(names):
        for i, v in enumerate(views):
            f = OUT / n / f"{v}_0.png"
            if f.exists():
                q = Image.open(f)
                im.alpha_composite(q.resize((64 * z, 64 * z), 0), (i * 64 * z, r * 64 * z))
                im.alpha_composite(q, (i * 64 * z + 64 * z - 66, r * 64 * z + 2))
    im.convert("RGB").save(path or OUT / "look.png")


if __name__ == "__main__":
    for n in sys.argv[1:] or FIGS:
        build(n, "E" if n == "hornguard" else "NESW")
    if not sys.argv[1:] or "vault" in sys.argv:
        build("vault", kx=0.0, tag="_upright")                     # the same figure with no slant, for Jay to compare
    sheet(sys.argv[1:] or [*FIGS, "vault_upright"])
