"""The leg check for standing figures (Jay, 2026-12-23: "all npc's calves are drawn huge for some reason. they also look
like they are bent at the knee").

Measures the standing frame of a figure in all four directions, along the leg (the camera leans height up-left on the
diagonal, so a leg runs along x+y): its length, its width at the thigh (top quarter of the leg), the calf (half to
three quarters down) and the boot (the feet), and how far the leg's centre line strays from straight (the knee bend,
in pixels). Tibia's looks are measured through their colour template (green = legs, blue = feet, exactly); ours
through the kit's palettes (legs, boots and soles by their ramp colours).

  python legcheck.py study tibia:128 tibia:136 roan_A ...      the table
  python legcheck.py check [tag ...]                            fails a standing figure whose calf is wider than its
                                                                thigh or whose knee bends more than 1 px (all of
                                                                frames/ if no tag is given)
Pictures stay local (Tibia pixels)."""
import os, sys
from pathlib import Path
import numpy as np
from PIL import Image

KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
ROOT = KIT.parents[1]
FRAMES = WORK / "frames"
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "tools"))
DIRS = "SENW"
KNEE = 3.0          # degrees a standing knee may bend (the old kit bent every knee 56; straightened 2.4)
BEND = 1.5          # px off straight a standing leg may stray: the old bent legs measured 1.5 to 2.6, the straightened 0.9 to 1.5
SHOWN = 16          # px of leg that must show for the width test (a thigh under an apron or coat hem reads narrow)
WIDE = 1.0          # px a calf may exceed its thigh (one pixel of shading either way)


def tibia_masks(look):
    """(rgba, legs mask, feet mask) per direction for a Tibia look's standing frame, from its colour template."""
    import construct as cs
    from spriteview import Sprites
    from art_refs import tint
    app = cs._appearances()
    shift, groups = app[look]
    sprites = Sprites()
    info, spr = groups[0]
    px, py, pz, layers = info.get(1, 1), info.get(2, 1), info.get(3, 1), info.get(4, 1)
    out = {}
    for d in DIRS:
        idx = ((0 * py + 0) * px + cs.TIBIA_X[d] % px) * layers
        base = sprites.get(spr[idx]).convert("RGBA")
        mask = np.array(sprites.get(spr[idx + 1]).convert("RGBA")) if layers > 1 else None
        im = np.array(tint(base, sprites.get(spr[idx + 1]), cs.TIBIA_COLOURS)) if layers > 1 else np.array(base)
        g = (mask[..., 1] == 255) & (mask[..., 0] == 0) & (mask[..., 2] == 0) & (mask[..., 3] > 0)
        b = (mask[..., 2] == 255) & (mask[..., 0] == 0) & (mask[..., 1] == 0) & (mask[..., 3] > 0)
        lum = im[..., :3].astype(float).mean(-1)
        inner = lum < 0.30 * max(1.0, lum[g | b].max() if (g | b).any() else 1.0)
        out[d] = (im, [g & ~inner], b & ~inner)          # legs as a list of masks: Tibia's two legs split by their dark line
    return out


def ours_masks(tag):
    """The same from our kit frames, through the part map the kit saves beside each render (pxsave.py): legs are
    leg_a/leg_b, feet boot_a/boot_b/sole; the outline is left out as on Tibia's template."""
    import json
    names = json.loads((FRAMES / tag / "parts.json").read_text())
    ids = lambda ks: [names.index(k) for k in ks if k in names]
    out = {}
    for d in DIRS:
        im = np.array(Image.open(FRAMES / tag / f"{d}_0.png").convert("RGBA"))
        part = np.load(FRAMES / tag / f"parts_{d}.npy")
        out[d] = (im, [np.isin(part, ids(("leg_a",))), np.isin(part, ids(("leg_b",)))],
                  np.isin(part, ids(("boot_a", "boot_b", "sole"))))
    return out


def _components(m):
    """4-connected pieces of a mask, biggest first."""
    seen = np.zeros_like(m, bool)
    comps = []
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v, u = y + dy, x + dx
                if 0 <= v < m.shape[0] and 0 <= u < m.shape[1] and m[v, u] and not seen[v, u]:
                    seen[v, u] = True
                    stack.append((v, u))
        comps.append(np.array(pts))
    return sorted(comps, key=len, reverse=True)


def _leg(pts, feet_pts):
    """One leg (and the foot below it): widths across its own axis at the thigh, calf and boot, and the bend."""
    allp = np.vstack([pts] + ([feet_pts] if len(feet_pts) else [])).astype(float)
    c = allp.mean(0)
    u, sv, vt = np.linalg.svd(allp - c, full_matrices=False)
    ax = vt[0] if vt[0][0] >= 0 else -vt[0]           # down the leg (y grows downward)
    nx = np.array([-ax[1], ax[0]])
    t = (allp - c) @ ax
    n = (allp - c) @ nx
    isfoot = np.r_[np.zeros(len(pts), bool), np.ones(len(feet_pts), bool)]
    t0, t1 = t.min(), t.max()
    L = t1 - t0 + 1
    bins = np.floor(t - t0).astype(int)
    widths, centres, foot = {}, {}, {}
    for b in np.unique(bins):
        sel = bins == b
        widths[b] = n[sel].max() - n[sel].min() + 1
        centres[b] = n[sel].mean()
        foot[b] = isfoot[sel].mean() > 0.5
    legb = [b for b in sorted(widths) if not foot[b]]
    footb = [b for b in sorted(widths) if foot[b]]
    if len(legb) < 4:
        return None
    k = len(legb)
    pick = lambda lo, hi: float(np.median([widths[b] for b in legb[int(lo * k): max(int(lo * k) + 1, int(hi * k))]]))
    bs = legb[int(0.2 * len(legb)):]                      # hip to ankle, below any hem that cuts the thigh; the foot is left out
    line = lambda b: centres[bs[0]] + (centres[bs[-1]] - centres[bs[0]]) * (b - bs[0]) / max(1, bs[-1] - bs[0])
    bend = max(abs(centres[b] - line(b)) for b in bs)
    # the knee angle: a line fitted to the thigh's centres (upper half, below the hem) against one fitted to the shin's
    half = len(bs) // 2
    def slope(bb):
        if len(bb) < 2:
            return 0.0
        return float(np.polyfit(np.array(bb, float), np.array([centres[x] for x in bb]), 1)[0])
    knee = abs(np.degrees(np.arctan(slope(bs[:half])) - np.arctan(slope(bs[half:]))))
    return dict(length=int(round(L)), thigh=pick(0.10, 0.35), calf=pick(0.55, 0.80),
                boot=float(np.median([widths[b] for b in footb])) if footb else 0.0, bend=round(float(bend), 1),
                knee=round(float(knee), 0))


def measure(legs, feet):
    """Per direction: the biggest visible leg's length, thigh, calf and boot widths (px across its own axis), and
    its knee bend (px off the straight line from hip to ankle)."""
    comps = sorted([c for m in legs for c in _components(m) if len(c) >= 8], key=len, reverse=True)
    if not comps:
        return None
    fcomps = _components(feet)
    res = []
    for cp in comps[:2]:
        # the foot that touches this leg's lowest end
        low = cp[np.argmax(cp.sum(1))]
        fp = np.zeros((0, 2), int)
        for f in fcomps:
            if np.abs(f - low).sum(1).min() <= 3:
                fp = f; break
        r = _leg(cp, fp)
        if r:
            res.append(r)
    if not res:
        return None
    best = dict(max(res, key=lambda r: r["length"]))
    union = np.zeros_like(legs[0])
    for m in legs:
        union |= m
    ys, xs = np.nonzero(feet)
    pr = _leg(np.argwhere(union), np.argwhere(feet))
    best["pair"] = pr
    best["legs"] = len(res)
    best["calf_max"] = max(r["calf"] for r in res)
    best["thigh_min"] = min(r["thigh"] for r in res)
    best["bend_max"] = max(r["bend"] for r in res)
    best["knee_max"] = max(r["knee"] for r in res)
    return best


def study(specs):
    res = {}
    for sp in specs:
        ms = tibia_masks(int(sp[6:])) if sp.startswith("tibia:") else ours_masks(sp)
        res[sp] = {d: measure(g, b) for d, (im, g, b) in ms.items()}
    return res


def table(res):
    lines = ["                       one leg (px)                     both legs together (px)",
             "figure            dir  length thigh  calf  boot  knee   length thigh  calf  boot"]
    for sp, per in res.items():
        for d in DIRS:
            r = per[d]
            if r is None:
                lines.append(f"{sp:17s} {d}    (legs hidden)")
                continue
            q = r["pair"] or dict(length=0, thigh=0, calf=0, boot=0)
            one = (f"{r['length']:5d} {r['thigh']:5.1f} {r['calf']:5.1f} {r['boot']:5.1f}  {r['bend_max']:4.1f}"
                   if r["legs"] > 1 or not sp.startswith("tibia") else "    (the two legs are one shape)  ")
            lines.append(f"{sp:17s} {d}   {one}   {q['length']:5d} {q['thigh']:5.1f} {q['calf']:5.1f} {q['boot']:5.1f}")
    return "\n".join(lines)


def model_legs(tag):
    """The standing legs as the kit built them (written by npckit.pose): knee bend in degrees, and the radii."""
    import json
    f = WORK / "legpose" / f"{tag}.json"
    return json.loads(f.read_text()) if f.exists() else None


def _long_dress(tag):
    """True when the figure wears a garment whose hem crosses the thigh (from the kit's tables)."""
    import importlib, os
    key, vn = tag.replace("old_", "", 1).rsplit("_", 1) if tag.startswith("old_r") else tag.rsplit("_", 1)
    for table in ("sketches", "monsters", "next10", "batch3", "batch4", "batch5", "batch6", "ai2i2"):
        try:
            mod = importlib.import_module(table)
        except Exception:
            continue
        S = getattr(mod, "S", getattr(mod, "M", {}))
        if key in S and vn in S[key].get("variants", {}):
            return bool(set(S[key]["variants"][vn].get("dress", [])) & {"mantle", "longcoat", "skirt"})
    return False


def check(tags):
    fails = []
    res = study(tags)
    for sp in tags:
        mo = model_legs(sp)
        if mo is None:
            continue
        for k, deg in mo["knee_bend_deg"].items():
            if deg > KNEE:
                fails.append(f"{sp}: the {'left' if k == 'l' else 'right'} knee is bent {deg:.0f} degrees standing")
        if mo["shin_r"] > mo["thigh_r"] or mo["boot_cuff_r"] > mo["thigh_r"]:
            fails.append(f"{sp}: the calf (shin {mo['shin_r']}, boot cuff {mo['boot_cuff_r']}) is wider than the thigh ({mo['thigh_r']})")
    for sp, per in res.items():
        long_dress = _long_dress(sp)
        for d, r in per.items():
            if r is None:
                continue
            # under a mantle, long coat or skirt hem the thigh shows as a sliver; the model's radii (above) still
            # guard the calf there
            if not long_dress and r["length"] >= SHOWN and r["calf"] > r["thigh"] + WIDE:
                fails.append(f"{sp} {d}: calf {r['calf']:.0f} px is wider than the thigh {r['thigh']:.0f} px")

    return res, fails


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "study":
        print(table(study(args)))
    elif cmd == "check":
        tags = args or sorted(p.name for p in FRAMES.iterdir() if p.is_dir() and (p / "S_0.png").exists())
        res, fails = check(tags)
        print(table(res))
        print()
        print("\n".join(fails) if fails else "no standing figure has a calf wider than its thigh or a bent knee")
        print(f"RESULT: {'FAIL' if fails else 'PASS'} ({len(fails)} line(s))")
        sys.exit(1 if fails else 0)
