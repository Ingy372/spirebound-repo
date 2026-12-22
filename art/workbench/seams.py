#!/usr/bin/env python3
"""The seam and proportion checker: must pass before any multi-view sprite goes to the lead or to Jay (Jay,
2026-12-22, agreeing to it after ten rounds of the Chime Hart's west view: "examine the legs and chest and youi will
see a clear ledge in the deers chest ... what can we do to improve this pipeline because its clearly not working").

  python art/workbench/construct.py seams <spec> [--against <approved spec>] [--base tibia:<id>] [--share 0.15]
  python art/workbench/construct.py poses tibia:<id>
  python art/workbench/seams.py selftest            (also: construct.py seams selftest)

A <spec> is one frame or a whole look:
  path/to/frame.npy | path/to/frame.png      one 64x64 RGBA frame (its facing is read from where the head is)
  ours:<name>[:D] | tibia:<id>[:D]          a look's standing frame in direction D, or all four when D is left out

What it checks
1. Ledges (fail): a flat run of 5 or more outline pixels with open space beyond it that ends in a wall 3 or more
   pixels deep: the shelf left where two pasted parts meet (the Chime Hart's west v16, row 48 under the chest). Read on
   all four sides of the outline. Notches (open space less than 3 deep, as between antler tines) and a hoof's flat top
   near the ground are not ledges.
2. Tone seams (look at them, not a fail): a straight line of 6 or more pixels where two tones of the same colour meet
   with a clear step, the mark of two sources joined. Tibia's own frames have a few (fringes, saddle edges), so these
   are listed for the eye only.
3. Proportions against the approved view (`--against`, fail): one table, a line per measure, in pixels:
   collar to chest bottom, back line to chest bottom, chest front to saddle front, collar to saddle front (the neck),
   head top above the back line, legs showing, and each named marking (bib, collar, saddle) by rows, widest width and
   pixel count. Markings are found by colour (white bib, blue collar and saddle, the saddle being the bigger blue).
   A view Tibia makes by turning another about the diagonal (south from east, north from west) is turned back first.
   A line fails when it differs from the approved view by more than 15% or 2 pixels, whichever is larger, unless the
   Tibia base frames for the two directions (`--base`) differ the same way (then it says so and passes).
5. Loose pixels (fail): any opaque group not joined to the figure (8-connected), however small: a speck in the air
   left where parts were pasted, moved or dropped (the Chime Hart's walk, 2026-12-22: single dark pixels beside the
   chest in east walk 1 and west walks 2 to 4 got past the builder and the lead).
4. Poses (`poses tibia:<id>`): whether a look's four standing frames share one pose (body tilt, head carried up or
   down, legs gathered or stretched), naming the directions that do not. Run it before a mount is started on a base.

Text goes to the screen and a .txt; the picture (each failing spot boxed, at 6x) goes under .local/review/tools/seams/
only, since a look's frames may be Tibia's.
"""
from __future__ import annotations

import colorsys
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import construct as cs  # noqa: E402

OUT_BASE = cs.LOCAL / "review" / "tools" / "seams"
SHARE, MIN_PX = 0.15, 2


# ================================================================ loading
def load_frames(spec):
    """{direction or label: RGBA frame}; a single frame comes back under '?' with its facing guessed."""
    p = Path(spec)
    if p.suffix.lower() in (".npy", ".png") and p.exists():
        img = np.load(p) if p.suffix.lower() == ".npy" else np.array(Image.open(p).convert("RGBA"))
        return {guess_facing(img): img}, p.stem, ".local" in p.as_posix() or "artref" in p.as_posix()
    parts = spec.split(":")
    d = parts[-1] if len(parts) > 1 and parts[-1] in list("NESW") else None
    look = cs.load_look(":".join(parts[:-1]) if d else spec)
    frames = {k: look.frames[k][0] for k in ("E", "S", "W", "N")}
    if d:
        frames = {d: frames[d]}
    return frames, look.label + (f"_{d}" if d else ""), look.tibia


def guess_facing(img):
    """E or W from where the top of the figure (head, antlers) sits."""
    a = img[..., 3] > 0
    ys, xs = np.nonzero(a)
    y0, y1 = ys.min(), ys.max()
    top = a[y0:y0 + max(1, int(0.3 * (y1 - y0)))]
    tx = np.nonzero(top.any(0))[0].mean()
    return "E" if tx > (xs.min() + xs.max()) / 2 else "W"


def side_view(img, d):
    """South and north are compared as east and west after turning back about the diagonal."""
    if d == "S":
        return img.transpose(1, 0, 2), "E"
    if d == "N":
        return img.transpose(1, 0, 2), "W"
    return img, d


# ================================================================ 1. ledges
def ledges(img, minrun=5, wall=3, thick=3, feet=0.15):
    a = img[..., 3] > 0
    H, W = a.shape
    ys = np.nonzero(a.any(1))[0]
    ground = ys.max() if len(ys) else H
    fig_h = (ys.max() - ys.min() + 1) if len(ys) else H
    views = {"underside": (a, lambda y, x: (y, x)),
             "top side": (a[::-1], lambda y, x: (H - 1 - y, x)),
             "right side": (a.T, lambda y, x: (x, y)),
             "left side": (a.T[::-1], lambda y, x: (x, W - 1 - y))}
    out = []
    for name, (A, back) in views.items():
        for y in range(thick, A.shape[0] - wall - 1):
            row = A[y] & ~A[y + 1]
            x = 0
            while x < A.shape[1]:
                if not row[x]:
                    x += 1
                    continue
                x2 = x
                while x2 + 1 < A.shape[1] and row[x2 + 1]:
                    x2 += 1
                opened = (~A[y + 1:y + 4, x:x2 + 1]).all(axis=0).mean()
                if x2 - x + 1 >= minrun and A[y - thick + 1:y + 1, x:x2 + 1].all() and opened >= 0.8:
                    for e in (x - 1, x2 + 1):
                        if 0 <= e < A.shape[1] and A[y + 1:y + 1 + wall, e].all():
                            (r0, c0), (r1, c1) = back(y, x), back(y, x2)
                            box = [min(c0, c1), min(r0, r1), max(c0, c1), max(r0, r1)]
                            if name == "top side" and box[1] >= ground - feet * fig_h:
                                break                    # a hoof's flat top on the ground: not a join
                            out.append({"side": name, "box": box, "run": x2 - x + 1})
                            break
                x = x2 + 1
    # one corner is often found from both of its faces: keep the first
    kept = []
    for f in out:
        b = f["box"]
        if any(b[0] <= k["box"][2] + 1 and b[2] >= k["box"][0] - 1 and b[1] <= k["box"][3] + 1 and
               b[3] >= k["box"][1] - 1 for k in kept):
            continue
        kept.append(f)
    return kept


def loose(img):
    """opaque groups not joined (8-connected) to the largest: [{'box': [x0, y0, x1, y1], 'px': n}]"""
    a = img[..., 3] > 0
    lab = np.zeros(a.shape, int)
    groups = []
    for y0, x0 in zip(*np.nonzero(a)):
        if lab[y0, x0]:
            continue
        st, pts = [(y0, x0)], []
        lab[y0, x0] = len(groups) + 1
        while st:
            y, x = st.pop()
            pts.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1] and a[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = len(groups) + 1
                        st.append((yy, xx))
        groups.append(pts)
    groups.sort(key=len, reverse=True)
    out = []
    for g in groups[1:]:
        ys, xs = [p[0] for p in g], [p[1] for p in g]
        out.append({"box": [min(xs), min(ys), max(xs), max(ys)], "px": len(g), "side": "loose", "run": len(g)})
    return out


# ================================================================ 2. tone seams
def _hsv(img):
    a = img[..., 3] > 0
    out = np.zeros(img.shape[:2] + (3,))
    for y, x in zip(*np.nonzero(a)):
        out[y, x] = colorsys.rgb_to_hsv(*(img[y, x, :3] / 255.0))
    return out


def tone_seams(img, minrows=6, step=18):
    a = img[..., 3] > 0
    L = cs.luminance(img[..., :3])
    inner = a & (L > cs.OUTLINE_LUM)
    hsv = _hsv(img)
    out = []
    for axis in (0, 1):
        A = inner if axis == 0 else inner.T
        Hh = hsv if axis == 0 else hsv.transpose(1, 0, 2)
        LL = L if axis == 0 else L.T
        for x in range(A.shape[1] - 1):
            dh = np.abs(Hh[:, x, 0] - Hh[:, x + 1, 0])
            dh = np.minimum(dh, 1 - dh)
            same = (dh < 0.06) & (Hh[:, x, 1] > 0.15) & (Hh[:, x + 1, 1] > 0.15)
            ok = A[:, x] & A[:, x + 1] & same & (np.abs(LL[:, x] - LL[:, x + 1]) >= step)
            y = 0
            while y < A.shape[0]:
                if not ok[y]:
                    y += 1
                    continue
                y2 = y
                while y2 + 1 < A.shape[0] and ok[y2 + 1]:
                    y2 += 1
                if y2 - y + 1 >= minrows:
                    box = [x, y, x + 1, y2] if axis == 0 else [y, x, y2, x + 1]
                    out.append({"line": "vertical" if axis == 0 else "horizontal", "box": box, "rows": y2 - y + 1})
                y = y2 + 1
    return out


# ================================================================ 3. proportions
def family(rgb):
    h, s, v = colorsys.rgb_to_hsv(*(np.asarray(rgb, float) / 255.0))
    if v < 0.25:
        return "dark"
    if s < 0.18 and v > 0.75:
        return "white"
    if s < 0.18:
        return "grey"
    hd = h * 360
    if 195 <= hd <= 265 and s > 0.3:
        return "blue"
    if 38 <= hd <= 60 and s > 0.45 and v > 0.55:
        return "gold"
    if (hd <= 18 or hd >= 340) and s > 0.45:
        return "red"
    return "coat"


def markings(img):
    """The named markings by colour: bib (biggest white piece), saddle (biggest blue, or a big red one), collar (second
    blue)."""
    a = img[..., 3] > 0
    fam = np.full(a.shape, "", object)
    for y, x in zip(*np.nonzero(a)):
        fam[y, x] = family(img[y, x, :3])
    found = {}
    for col, names in (("white", ("bib",)), ("blue", ("saddle", "collar")), ("red", ("saddle",))):
        comps = sorted([c for c in cs.components(fam == col) if c[0] >= 4], key=lambda c: -c[0])
        if col == "red":                                  # a red saddle (Tibia's own tack) when there is no blue one
            if "saddle" in found or not comps or comps[0][0] < 40:
                continue
        for nm, c in zip(names, comps):
            n, cy, cx = c
            widths = [int((cy == y).sum()) for y in range(cy.min(), cy.max() + 1)]
            found[nm] = {"px": int(n), "rows": int(cy.max() - cy.min() + 1), "width": int(max(widths)),
                         "box": [int(cx.min()), int(cy.min()), int(cx.max()), int(cy.max())],
                         "centre": [float(cx.mean()), float(cy.mean())]}
    return found


def proportions(img, facing):
    """Measures in pixels on a side view (east or west); None where a landmark is missing."""
    a = img[..., 3] > 0
    mk = markings(img)
    ys, xs = np.nonzero(a)
    s = 1 if facing == "E" else -1
    m = {k: None for k in ("collar_to_chest", "back_to_chest", "chest_to_saddle", "neck", "head_above_back")}
    back = None
    if "saddle" in mk:
        sb = mk["saddle"]["box"]
        cx = int(round(mk["saddle"]["centre"][0]))
        y = sb[1]
        while y - 1 >= 0 and a[y - 1, cx]:
            y -= 1                                   # up through the saddle's own rim to the back's outline
        back = y
    chest = None
    if "bib" in mk:
        bb = mk["bib"]["box"]
        L = cs.luminance(img[..., :3])
        chest = bb[3]
        cols = range(bb[0], bb[2] + 1)
        while chest + 1 < a.shape[0] and any(a[chest + 1, x] and L[chest + 1, x] < cs.OUTLINE_LUM for x in cols) \
                and chest - bb[3] < 2:
            chest += 1                               # the dark outline under the bib belongs to the chest
    if back is not None and chest is not None:
        m["back_to_chest"] = chest - back
    if "collar" in mk and chest is not None:
        m["collar_to_chest"] = chest - mk["collar"]["box"][3]
    if "bib" in mk and "saddle" in mk:
        bb, sb = mk["bib"]["box"], mk["saddle"]["box"]
        front_bib = bb[2] if s > 0 else bb[0]
        rows = range(bb[1], bb[3] + 1)
        front = max(x for y in rows for x in np.nonzero(a[y])[0]) if s > 0 else \
            min(x for y in rows for x in np.nonzero(a[y])[0])
        saddle_front = sb[2] if s > 0 else sb[0]
        m["chest_to_saddle"] = abs(front - saddle_front)
        del front_bib
    if "collar" in mk and "saddle" in mk:
        c, sb = mk["collar"]["centre"], mk["saddle"]["box"]
        sf = (sb[2] if s > 0 else sb[0], sb[1])
        m["neck"] = round(float(np.hypot(c[0] - sf[0], c[1] - sf[1])), 1)
    if back is not None:
        W = xs.max() - xs.min() + 1
        f0, f1 = (xs.max() - int(0.35 * W), xs.max()) if s > 0 else (xs.min(), xs.min() + int(0.35 * W))
        top = np.nonzero(a[:, f0:f1 + 1].any(1))[0].min()
        m["head_above_back"] = int(back - top)
    m["legs"] = cs.leg_count(img, facing)
    for nm in ("bib", "collar", "saddle"):
        if nm in mk:
            m[f"{nm}_rows"], m[f"{nm}_width"], m[f"{nm}_px"] = mk[nm]["rows"], mk[nm]["width"], mk[nm]["px"]
    return m, mk, {"back": back, "chest": chest}


WORDS = {"collar_to_chest": "collar to chest bottom", "back_to_chest": "back line to chest bottom",
         "chest_to_saddle": "chest front to saddle front", "neck": "collar to saddle front (neck)",
         "head_above_back": "head top above the back line", "legs": "legs showing",
         "bib_rows": "bib rows", "bib_width": "bib widest", "bib_px": "bib pixels",
         "collar_rows": "collar rows", "collar_width": "collar widest", "collar_px": "collar pixels",
         "saddle_rows": "saddle rows", "saddle_width": "saddle widest", "saddle_px": "saddle pixels"}


def compare(view, approved, base_view=None, base_approved=None, share=SHARE):
    """[(failed, text)] one per measure."""
    out = []
    for k, w in WORDS.items():
        v, a_ = view.get(k), approved.get(k)
        if v is None or a_ is None:
            if (v is None) != (a_ is None):
                out.append((False, f"{w}: {'not found in this view' if v is None else 'not found in the approved view'}"))
            continue
        lim = max(share * abs(a_), MIN_PX) if k != "legs" else 0
        diff = v - a_
        if abs(diff) <= lim:
            out.append((False, f"{w}: {v:g} against {a_:g} (ok)"))
            continue
        bv, ba = (base_view or {}).get(k), (base_approved or {}).get(k)
        if bv is not None and ba is not None and np.sign(bv - ba) == np.sign(diff) and \
                abs((bv - ba) - diff) <= max(share * abs(ba), MIN_PX):
            out.append((False, f"{w}: {v:g} against {a_:g}, but the Tibia base differs the same way ({bv:g} "
                               f"against {ba:g}): passes"))
            continue
        more = "more" if diff > 0 else "less"
        out.append((True, f"{w}: {v:g} against {a_:g} in the approved view ({abs(diff):g} px {more}; allowed "
                          f"{lim:g}) FAIL"))
    return out


# ================================================================ 4. poses
def pose_of(img, facing):
    """Body tilt (front mass higher = rearing, degrees), the muzzle's height (share of the figure height from the
    top: low = head down), and how far apart the feet stand against the figure's length (gathered or stretched)."""
    a = img[..., 3] > 0
    ys, xs = np.nonzero(a)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    W, H = x1 - x0 + 1, y1 - y0 + 1
    s = 1 if facing == "E" else -1

    def centre(f0, f1):
        c0, c1 = (x0 + int(f0 * W), x0 + int(f1 * W)) if s > 0 else (x1 - int(f1 * W), x1 - int(f0 * W))
        sub = a[:, c0:c1 + 1]
        yy = np.nonzero(sub)[0]
        return float(yy.mean()) if len(yy) else float(y0)
    rear, front = centre(0.05, 0.35), centre(0.55, 0.85)
    tilt = float(np.degrees(np.arctan2(rear - front, 0.5 * W)))
    r = cs.analyse(img, facing) or {}
    head = next((m["box"] for m in r.get("masses", []) if m["kind"] == "head"), None)
    muzzle = float(((head[1] + head[3]) / 2 - y0) / H) if head else 0.5     # the head mass's middle, from the top
    feet = cs.foot_points(img)
    spread = float((max(f[0] for f in feet) - min(f[0] for f in feet)) / W) if len(feet) >= 2 else 0.0
    return {"tilt": round(tilt, 1), "muzzle": round(muzzle, 2), "spread": round(spread, 2)}


def poses(look_spec):
    frames, label, _t = load_frames(look_spec)
    res = {}
    for d, img in frames.items():
        sv, f = side_view(img, d)
        res[d] = pose_of(sv, f)
    turned = {}
    if "S" in frames and "E" in frames:
        turned["S"] = bool(np.array_equal(frames["S"], frames["E"].transpose(1, 0, 2)))
    if "N" in frames and "W" in frames:
        turned["N"] = bool(np.array_equal(frames["N"], frames["W"].transpose(1, 0, 2)))
    lines = [f"Poses of {label}'s four standing frames (south and north read after turning back about the diagonal):"]
    for d in ("E", "S", "W", "N"):
        if d in res:
            r = res[d]
            lines.append(f"  facing {d}: body tilt {r['tilt']:+.0f} deg (plus = front higher, rearing), head at "
                         f"{r['muzzle']:.0%} of the height from the top (more = head lower), feet spread {r['spread']:.0%} "
                         f"of the length" + (" (exactly east turned)" if turned.get(d) and d == "S" else
                                             " (exactly west turned)" if turned.get(d) and d == "N" else ""))
    odd = []
    e, w = res.get("E"), res.get("W")
    if e and w:
        if abs(e["tilt"] - w["tilt"]) >= 8:
            odd.append(f"the body tilts {e['tilt']:+.0f} deg facing east and {w['tilt']:+.0f} deg facing west "
                       f"({'east rears' if e['tilt'] > w['tilt'] else 'west rears'})")
        if abs(e["muzzle"] - w["muzzle"]) >= 0.04:
            odd.append(f"the head is carried {'higher' if e['muzzle'] < w['muzzle'] else 'lower'} facing east (head at "
                       f"{e['muzzle']:.0%}) than facing west ({w['muzzle']:.0%})")
        if abs(e["spread"] - w["spread"]) >= 0.15:
            odd.append(f"the legs are {'stretched' if e['spread'] > w['spread'] else 'gathered'} facing east "
                       f"({e['spread']:.0%}) against facing west ({w['spread']:.0%})")
    for d, src in (("S", "E"), ("N", "W")):
        if d in res and src in res and not turned.get(d):
            r, q = res[d], res[src]
            if abs(r["tilt"] - q["tilt"]) >= 8 or abs(r["muzzle"] - q["muzzle"]) >= 0.12:
                odd.append(f"facing {d} is not {src} turned and is in another pose (tilt {r['tilt']:+.0f} against "
                           f"{q['tilt']:+.0f}, muzzle {r['muzzle']:.0%} against {q['muzzle']:.0%})")
    if odd:
        lines.append("  NOT ONE POSE: " + "; ".join(odd) + ". Do not carry an approved part from one of these "
                     "directions to another as it is; fit each direction to its own base frame.")
    else:
        lines.append("  one pose in every direction")
    return {"label": label, "poses": res, "turned": turned, "odd": odd}, lines


# ================================================================ picture and report
def picture(frames, findings, path, zoom=6):
    cells = []
    for d, img in frames.items():
        c = cs._on_grey(img, zoom)
        dr = ImageDraw.Draw(c)
        for f in findings.get(d, []):
            x0, y0, x1, y1 = f["box"]
            col = (255, 30, 30) if f.get("fail", True) else (255, 200, 0)
            dr.rectangle([(x0 - 1) * zoom, (y0 - 1) * zoom, (x1 + 2) * zoom - 1, (y1 + 2) * zoom - 1], outline=col, width=3)
        cells.append((d, c))
    font = cs._font(12)
    cw = max(c.width for _d, c in cells)
    sheet = Image.new("RGB", (len(cells) * (cw + 8) + 8, cells[0][1].height + 28), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for i, (d, c) in enumerate(cells):
        sheet.paste(c, (8 + i * (cw + 8), 24))
        dr.text((8 + i * (cw + 8), 6), f"facing {d}: red = fails, yellow = look at it", fill=(230, 230, 230), font=font)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def run_seams(spec, against=None, base=None, share=SHARE, out_dir=None, quiet=False):
    frames, label, _t = load_frames(spec)
    lines = [f"Seam and proportion check: {label}" + (f" against {Path(against).stem if Path(against).exists() else against}"
                                                       if against else "")]
    failed = False
    marks = {}
    for d, img in frames.items():
        lg = ledges(img)
        ts = tone_seams(img)
        lo = loose(img)
        marks[d] = [dict(f, fail=True) for f in lg + lo] + [dict(f, fail=False) for f in ts]
        for f in lo:
            failed = True
            x0, y0, x1, y1 = f["box"]
            lines.append(f"  facing {d}: LOOSE PIXELS off the figure at x {x0}-{x1} y {y0}-{y1} ({f['px']} px, joined to "
                         f"nothing). FAIL")
        if lg:
            failed = True
            for f in lg:
                x0, y0, x1, y1 = f["box"]
                where = (f"row {y0}, columns {x0} to {x1}" if y0 == y1 else f"column {x0}, rows {y0} to {y1}"
                         if x0 == x1 else f"x {x0}-{x1} y {y0}-{y1}")
                lines.append(f"  facing {d}: LEDGE on the {f['side']} at {where} ({f['run']} px flat, ending in a "
                             f"wall): two parts meet in a shelf. FAIL")
        else:
            lines.append(f"  facing {d}: no ledges")
        for f in ts:
            x0, y0, x1, y1 = f["box"]
            lines.append(f"  facing {d}: a straight {f['line']} tone line of {f['rows']} px at x {x0}-{x1} y {y0}-{y1} "
                         f"(two sources joined? look at it)")
    if against:
        afr, alab, _ = load_frames(against)
        ad, aimg = next(iter(afr.items()))
        asv, af = side_view(aimg, ad)
        aprops, amk, _al = proportions(asv, af)
        bfr = load_frames(base)[0] if base else {}
        for d, img in frames.items():
            sv, f = side_view(img, d)
            vp, vmk, _vl = proportions(sv, f)
            bv = ba = None
            if bfr:
                bsv, bf = side_view(bfr[d], d) if d in bfr else (None, None)
                basv, baf = side_view(bfr[ad], ad) if ad in bfr else (None, None)
                bv = proportions(bsv, bf)[0] if bsv is not None else None
                ba = proportions(basv, baf)[0] if basv is not None else None
            lines.append(f"  -- facing {d} against the approved view ({alab}"
                         + (", turned back about the diagonal" if d in "SN" else "") + ") --")
            for bad, t in compare(vp, aprops, bv, ba, share):
                lines.append("    " + t)
                failed |= bad
    lines.append("RESULT: " + ("FAIL" if failed else "PASS"))
    out = cs.guard_out(Path(out_dir) if out_dir else OUT_BASE / label)
    out.mkdir(parents=True, exist_ok=True)
    picture(frames, marks, out / "seams.png")
    (out / "seams.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not quiet:
        print("\n".join(lines))
        print(f"wrote {out / 'seams.png'} (6x, failing spots boxed in red) and seams.txt")
    return failed, lines


def cmd_seams(a):
    if a.spec == "selftest":
        sys.exit(selftest())
    failed, _l = run_seams(a.spec, a.against, a.base, a.share, a.out_dir)
    sys.exit(1 if failed else 0)


def cmd_poses(a):
    rep, lines = poses(a.look)
    print("\n".join(lines))
    out = cs.guard_out(OUT_BASE / f"poses_{rep['label']}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "poses.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "poses.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    frames, _l, _t = load_frames(a.look)
    picture(frames, {}, out / "poses.png")
    print(f"wrote {out / 'poses.png'}, poses.txt")


def add_parsers(sub):
    s = sub.add_parser("seams", help="ledges, tone seams and proportions against the approved view")
    s.add_argument("spec")
    s.add_argument("--against")
    s.add_argument("--base")
    s.add_argument("--share", type=float, default=SHARE)
    s.add_argument("--out-dir")
    s.set_defaults(fn=cmd_seams)
    p = sub.add_parser("poses", help="do a look's four standing frames share one pose?")
    p.add_argument("look")
    p.set_defaults(fn=cmd_poses)


# ================================================================ self-test (made-up figures; the local Chime Hart
# frames when they are on this PC)
def _toy(ledge=False, chest_drop=0):
    """A made-up pony: a round barrel, the fore leg grown out of the breast (or, with ledge, set back under a flat
    chest), a bib, a collar and a saddle."""
    pil = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    coat = (150, 105, 60, 255)
    d.ellipse([12, 22, 52, 42 + chest_drop], fill=coat)                 # barrel and breast
    d.polygon([(40, 30), (46, 14), (54, 14), (52, 30)], fill=coat)     # neck
    d.ellipse([44, 8, 58, 20], fill=coat)                              # head
    d.polygon([(16, 36), (22, 36), (21, 58), (17, 58)], fill=coat)     # hind legs from the round haunch
    d.polygon([(22, 38), (28, 38), (27, 58), (23, 58)], fill=coat)
    if ledge:
        d.rectangle([44, 30, 51, 40 + chest_drop], fill=coat)          # a flat-bottomed chest block...
        d.rectangle([38, 40 + chest_drop, 41, 58], fill=coat)          # ...with the leg set back under it
    else:
        d.polygon([(36, 34), (50, 34 + chest_drop), (46, 58), (41, 58)], fill=coat)   # the breast runs into the leg
        d.ellipse([28, 39 + chest_drop, 40, 66], fill=(0, 0, 0, 0))     # the belly arches between the legs
    im = np.array(pil)
    d2 = ImageDraw.Draw(pil)
    d2.ellipse([43, 33 + chest_drop - 4, 50, 39 + chest_drop], fill=(235, 232, 225, 255))   # bib
    d2.line([(42, 27), (52, 25)], fill=(40, 70, 170, 255), width=2)                         # collar
    d2.rectangle([22, 22, 34, 28], fill=(40, 70, 170, 255))                                  # saddle
    im = np.array(pil)
    m = im[..., 3] > 0
    im[m & ~cs.erode(m, 1)] = (30, 20, 12, 255)
    return im


def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))
    good, bad = _toy(), _toy(ledge=True)
    check(not ledges(good), "a fore leg grown out of the breast has no ledge", ledges(good))
    lb = ledges(bad)
    check(any(f["side"] == "underside" for f in lb), "a fore leg set back under a flat chest makes a ledge", lb)
    check(not loose(good), "a whole figure has no loose pixels", loose(good))
    speck = good.copy()
    speck[2, 2] = (6, 7, 8, 255)
    ls = loose(speck)
    check(len(ls) == 1 and ls[0]["box"][:2] == [2, 2], "one dark pixel in the air is found as loose", ls)
    touch = good.copy()
    ys, xs = np.nonzero(good[..., 3])
    touch[ys[0] - 1, xs[0] + 1] = (6, 7, 8, 255)
    check(not loose(touch), "a pixel touching the figure corner to corner is not loose", loose(touch))
    with tempfile.TemporaryDirectory() as tmp:
        np.save(Path(tmp) / "speck.npy", speck)
        failed_s, lines_s = run_seams(str(Path(tmp) / "speck.npy"), out_dir=str(Path(tmp) / "s"), quiet=True)
        check(failed_s and any("LOOSE PIXELS" in t for t in lines_s), "the report fails on a loose pixel and says so")
    pg, _m, _l = proportions(good, "E")
    pd, _m, _l = proportions(_toy(chest_drop=5), "E")
    cmp_ = compare(pd, pg)
    check(any(bad_ and "back line to chest bottom" in t for bad_, t in cmp_),
          "a chest hanging 5 rows lower under the back fails against the approved view", [t for b_, t in cmp_ if b_][:2])
    check(not any(b_ for b_, _t in compare(pg, pg)), "a view passes against itself")
    cmp_b = compare(pd, pg, base_view={"back_to_chest": 20}, base_approved={"back_to_chest": 15})
    check(any("Tibia base differs the same way" in t for _b, t in cmp_b), "a difference the base shares passes, said so")
    turned = side_view(good.transpose(1, 0, 2), "S")
    check(np.array_equal(turned[0], good) and turned[1] == "E", "south is read as east after turning back")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "bad.npy"
        np.save(p, bad)
        failed, lines = run_seams(str(p), out_dir=str(Path(tmp) / "o"), quiet=True)
        check(failed and (Path(tmp) / "o" / "seams.png").exists(), "the report fails and writes its picture")
    # the real cases, on this PC only
    rb = cs.LOCAL / "review" / "rebase"
    if (rb / "hartW16_new.npy").exists():
        lw16 = ledges(np.load(rb / "hartW16_new.npy"))
        check(any(f["side"] == "underside" and f["box"][1] == 48 and f["box"][0] == 22 and f["box"][2] == 30 for f in lw16),
              "the Chime Hart's west v16 fails at row 48, columns 22 to 30", lw16)
        for nm in ("hartW17_new", "hart4_new", "base_685_E", "base_685_W", "base_685_S", "base_685_N"):
            check(not ledges(np.load(rb / f"{nm}.npy")), f"{nm} has no ledge")
        w14 = np.load(rb / "hartW14_new.npy")
        h4 = np.load(rb / "hart4_new.npy")
        cmp_ = compare(proportions(w14, "W")[0], proportions(h4, "E")[0])
        hit = [t for b_, t in cmp_ if b_ and "back line to chest bottom" in t]
        check(hit, "the Chime Hart's west v14 fails the table against the approved east", hit)
        tmpd = Path(tempfile.mkdtemp())
        for d in "ESWN":
            Image.fromarray(np.load(rb / f"base_685_{d}.npy")).save(tmpd / f"{d}.png")
        e, w = np.load(rb / "base_685_E.npy"), np.load(rb / "base_685_W.npy")
        pe, pw = pose_of(e, "E"), pose_of(w, "W")
        check(pe["tilt"] - pw["tilt"] >= 8, "look 685: east rears (its body tilts further up than west's)", (pe, pw))
    else:
        print("  (the Chime Hart frames are not on this PC: their checks are skipped)")
    if (cs.LOCAL / "artref").exists():
        try:
            rep, lines = poses("tibia:685")
            check(rep["odd"], "poses tibia:685 reports that east and west are different poses", rep["odd"][:1])
            rep, lines = poses("tibia:435")
            check(isinstance(rep["odd"], list), "poses tibia:435 runs", rep["odd"][:1])
        except SystemExit as e:
            print(f"  (Tibia's client files are not readable here: {e})")
    bad_n = results.count(False)
    print(f"seams selftest: {'ALL PASS' if not bad_n else str(bad_n) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad_n else 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    add_parsers(sp)
    args = ap.parse_args()
    args.fn(args)
