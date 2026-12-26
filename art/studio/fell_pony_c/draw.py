#!/usr/bin/env python3
"""Every frame of the Fell Pony: standing and eight walk frames, east and west, each built from the inside of its
own camera render (renders/<view>_<frame>.png, baked by walk_render.py); south and north by the diagonal rule.

    python art/studio/fell_pony_c/draw.py            writes frames/<view>_<n>.png (with tack),
                                                     tack/<view>_<n>.png (the tack alone, its own layer)
    python art/studio/fell_pony_c/draw.py --export   also art/output/fell_pony_c, and then lays the approved throat on it

How a frame is made (the east standing frame Jay approved, draw_E.py, is the pattern and stays exactly as it is):
1. The base is that frame's render: its part boundaries, its light turned into the coat's tone steps. West is its own
   render of the same body through the same camera (the head still comes toward the viewer, the lamp still stands
   upper left, the other pair of legs is the near pair): never east mirrored.
2. The hand work of the approved frame rides on the parts it was drawn on. The head's (lid and eye, the nose patch,
   the ears, the forelock, the noseband) follows the head; the mane follows the neck; the saddle cloth, girth and
   breast strap follow the barrel; the tail hair follows the tail. In the walk each lands where its part is in that
   frame's render, so the head nods and the back rises with the model's walk. In the west view the same drawings are
   used turned to face west.
3. Legs change shape every frame, so their finish is made from the render's own parts: the fetlock is the pale
   feather, the foot is the hoof, a far leg is darker with a dark line where it meets the body or a near leg.
4. Small movements a render does not give: the mane's lights travel along the crest, the tail hair swings a pixel,
   the near ear turns a pixel on two frames.
5. One dark outline; no pixel left sticking out of it and no one-pixel dent (cleaned frame by frame, listed if any
   is left).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_E as D      # noqa: E402  the approved east standing frame: palette, ramps, hand grids

PAL, ORDER = D.PAL, D.ORDER
FRAMES = 8
HAIR_LAYERS = ("mane", "forelock", "tail")
RAMP = dict(D.RAMP,
            feather=[(0.60, "P"), (0.42, "Q"), (0.0, "q")],
            coat_far=[(0.70, "d"), (0.0, "e")],
            feather_far=[(0.55, "Q"), (0.0, "q")],
            hoof_far=[(0.55, "n"), (0.0, "N")])
MATERIAL = dict(D.MATERIAL, sock_near="feather", leg_far="coat_far", sock_far="feather_far", paw_far="hoof_far")
HEAD = ("head", "snout", "nose", "ear", "eye", "muzzle", "rim", "jaw", "line", "glint")
TAIL = ("tail_base", "tail_tip")
HEAD_ERASE = [(22, 62), (26, 62), (28, 55), (28, 56), (28, 57), (28, 58), (28, 59)]    # draw_E.ERASE's nose and lip
TAIL_SWING = [0, 0, 1, 1, 0, 0, -1, -1]          # columns the lower tail hair swings, walk frame 1..8 (east; west turned)
FEATHER_REACH = 2.3                              # pixels of leg above a hoof that are feather
EAR_TURN = (3, 7)                                # walk frames on which the near ear turns a pixel back

# South and north: False = east and west turned about the diagonal (what is installed). True = each from its own
# render (build_sn, sn_finish.py): a trial, not finished: at the size that fits the canvas the head is 10 px wide and
# the hand finish does not carry yet.
SN_OWN = False

# Jay, 2026-12-11: "count all of the legs on the tibia horse for each direction, then count the legs on our horse and
# match it." Counted with `construct.py legs` (Tibia's horse, look 435): facing west and north two legs show (the far
# pair is behind the near pair and the body) but for a frame or two of the walk; facing east and south three show but
# for two frames. The frames listed here are the ones in which our far legs are behind the near ones and the body
# too, so they are not drawn. The approved east standing frame shows three, as Tibia's does, and is not touched.
FAR_HIDDEN = {"E": (6, 7), "W": (0, 1, 2, 4, 5, 6, 8)}

_cache = {}


def load(view, f):
    key = (view, f)
    if key not in _cache:
        a = np.asarray(Image.open(HERE / "renders" / f"{view}_{f}.png").convert("RGBA")).astype(int)
        names = json.loads((HERE / "renders" / "legend.json").read_text())["parts"]
        on = a[..., 3] > 0
        part = np.where(on, a[..., 0] // 8, -1)
        if "stripe" in names:                             # the dorsal stripe showed behind the saddle cloth as a dark
            part[part == names.index("stripe")] = names.index("body")   # square once the croup was carried back: coat
        if f in FAR_HIDDEN.get(view, ()):
            part[np.isin(part, [names.index(n) for n in D.FAR if n in names])] = -1
        _cache[key] = (part, a[..., 1] / 255.0, names)
    return _cache[key]


def group_masks(view, f):
    part, _, names = load(view, f)
    idx = lambda ns: [names.index(n) for n in ns if n in names]
    on = part >= 0
    legs = np.isin(part, idx(D.LEGS + D.FAR))
    head, tail, neck = np.isin(part, idx(HEAD)), np.isin(part, idx(TAIL)), np.isin(part, idx(("neck",)))
    hair = np.isin(part, idx(("mane", "mane_hi")))
    return {"head": head, "tail": tail, "neck": neck, "body": on & ~legs & ~head & ~tail & ~neck & ~hair}


def align(ref, mask, reach=10):
    """(rows, columns) to move `ref` so it lies best on `mask`."""
    best, at = -1, (0, 0)
    ys, xs = np.nonzero(ref)
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            yy, xx = ys + dy, xs + dx
            ok = (yy >= 0) & (yy < 64) & (xx >= 0) & (xx < 64)
            n = int(mask[yy[ok], xx[ok]].sum()) * 100 - abs(dy) - abs(dx)
            if n > best:
                best, at = n, (dy, dx)
    return at


def place(group, view, f):
    """Where a drawing made on `group` of the approved east frame goes in this frame: (mirror, rows, columns)."""
    ref = group_masks("E", 0)[group]
    if view == "W":
        ref = ref[:, ::-1]
    dy, dx = align(ref, group_masks(view, f)[group])
    return view == "W", dy, dx


def put(cell, where):
    mirror, dy, dx = where
    y, x = cell
    return y + dy, (63 - x if mirror else x) + dx


def base(view, f, legacy):
    """The render as clean tone steps, split into layers along the render's own part boundaries (draw_E.base, for
    any frame; `legacy` keeps the approved frame's own materials: its leg finish is hand grids)."""
    part, light, names = load(view, f)
    on = part >= 0
    mat = np.full((64, 64), "", object)
    lay_of = np.full((64, 64), "", object)
    xs = np.nonzero(on.any(0))[0]
    mid = (xs.min() + xs.max()) // 2
    ys_ = np.nonzero(on.any(1))[0]
    midy = (ys_.min() + ys_.max()) // 2
    material = D.MATERIAL if legacy else MATERIAL
    for y, x in zip(*np.nonzero(on)):
        nm = names[part[y, x]]
        mat[y, x] = material.get(nm, "coat")
        hind = (x < mid) if view == "E" else (x > mid) if view == "W" else (y < midy) if view == "S" else (y > midy)
        lay_of[y, x] = ("far_fore" if nm in D.FAR else ("near_hind" if hind else "near_fore") if nm in D.LEGS
                        else D.LAYER.get(nm, "body"))
    if not legacy:                                       # the feather: the leg's last pixels above each hoof
        idx = lambda ns: [names.index(n) for n in ns if n in names]
        for paw, leg, m_ in (("paw_near", D.LEGS, "feather"), ("paw_far", D.FAR, "feather_far")):
            hoof = np.argwhere(part == names.index(paw))
            for y, x in zip(*np.nonzero(np.isin(part, idx(leg)) & (part != names.index(paw)))):
                if len(hoof) and ((hoof - (y, x)) ** 2).sum(1).min() <= FEATHER_REACH ** 2:
                    mat[y, x] = m_
    light = light.copy()
    for _ in range(2):
        new = light.copy()
        for y, x in zip(*np.nonzero(on)):
            v = [light[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1), (y, x))
                 if 0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx] and mat[yy, xx] == mat[y, x]]
            new[y, x] = sum(v) / len(v)
        light = new
    tone = np.full((64, 64), "", object)
    for y, x in zip(*np.nonzero(on)):
        tone[y, x] = next(ch for lim, ch in RAMP[mat[y, x]] if light[y, x] >= lim)
    for _ in range(3):
        new = tone.copy()
        for y, x in zip(*np.nonzero(on)):
            nb = [tone[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))
                  if 0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx] and mat[yy, xx] == mat[y, x]]
            if len(nb) >= 2 and nb.count(tone[y, x]) == 0:
                new[y, x] = max(set(nb), key=nb.count)
        tone = new
    lay = {nm: np.zeros((64, 64, 4), np.uint8) for nm in ORDER}
    for y, x in zip(*np.nonzero(on)):
        lay[lay_of[y, x]][y, x] = (*PAL[tone[y, x]], 255)
    return lay, light, on, lay_of


def cells(rows):
    return {(y, x0 + i): ch for y, (x0, letters) in rows.items() for i, ch in enumerate(letters) if ch != "."}


def compose(lay):
    out = np.zeros((64, 64, 4), np.uint8)
    for nm in ORDER:
        m = lay[nm][..., 3] > 0
        out[m] = lay[nm][m]
    return out


def clean(lay):
    """No pixel sticking out, no one-pixel dent: spurs come off, dents are filled, until the outline is quiet."""
    for _ in range(8):
        al = compose(lay)[..., 3] > 0
        spurs, dents = D.rough(al)
        if not spurs and not dents:
            break
        for y, x in spurs:
            for nm in ORDER:
                lay[nm][y, x] = 0
        al = compose(lay)[..., 3] > 0
        for y, x in D.rough(al)[1]:
            src = next(((yy, xx) for yy, xx in ((y, x - 1), (y, x + 1), (y - 1, x), (y + 1, x))
                        if 0 <= yy < 64 and 0 <= xx < 64 and al[yy, xx]), None)
            if src:
                lay["body"][y, x] = compose(lay)[src]
    return lay


def build_sn(view, f, tack=True):
    """South and north, each from its own render (the same body through the same lift, turned so a flank shows). Their
    hand work (sn_finish.py) is drawn on that view's own standing frame and rides on its parts through the walk."""
    import sn_finish as F
    lay, light, on, lay_of = base(view, f, False)
    ref, now = group_masks(view, 0), group_masks(view, f)
    where = {g: (False, *align(ref[g], now[g])) if ref[g].any() and now[g].any() else (False, 0, 0)
             for g in ("head", "neck", "body", "tail")}
    for layer, group, rows in F.FINISH[view]:
        for (y, x), ch in cells(rows).items():
            Y, X = put((y, x), where[group])
            if 0 <= Y < 64 and 0 <= X < 64:
                if ch == "_":
                    for nm in ORDER:
                        lay[nm][Y, X] = 0
                else:
                    lay[layer][Y, X] = (*PAL[ch], 255)
    far = lay["far_fore"][..., 3] > 0
    for y, x in zip(*np.nonzero(far)):
        for xx in (x - 1, x + 1):
            if 0 <= xx < 64 and on[y, xx] and not far[y, xx]:
                lay["far_fore"][y, x] = (*PAL["K"], 255)
    if tack:
        for group, rows in F.TACK[view]:
            for (y, x), ch in cells(rows).items():
                Y, X = put((y, x), where[group])
                if 0 <= Y < 64 and 0 <= X < 64 and compose(lay)[Y, X, 3] > 0:
                    lay["tack"][Y, X] = (*next(c for lim, c in D.TACK_PAL[ch] if light[Y, X] >= lim), 255)
    return finish_outline(lay, False)


def finish_outline(lay, legacy):
    whole = compose(lay)[..., 3] > 0
    for y, x in zip(*np.nonzero(whole)):
        if not any(0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            for nm in ORDER:
                lay[nm][y, x] = 0
    if not legacy:
        clean(lay)
    whole = compose(lay)[..., 3] > 0
    skip = {PAL[ch] for ch in D.OUTLINE_SKIP}
    for nm in ORDER:
        L = lay[nm]
        for y, x in zip(*np.nonzero(L[..., 3] > 0)):
            keep_pale = (legacy or nm in HAIR_LAYERS) and tuple(int(v) for v in L[y, x][:3]) in skip
            if not keep_pale and any(not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx])
                                     for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                L[y, x] = (*PAL["K"], 255)
    return lay


def build(view, f, tack=True):
    if view in "SN":
        return build_sn(view, f, tack)
    legacy = (view, f) == ("E", 0)
    lay, light, on, lay_of = base(view, f, legacy)
    where = {g: place(g, view, f) for g in ("head", "neck", "body", "tail")}
    walk = f > 0
    # ---- the hand work of the approved frame, riding on its parts
    stamps = [("head", "head", D.FINISH["head"]), ("far_ear", "head", D.FINISH["far_ear"]),
              ("near_ear", "head", D.FINISH["near_ear"]), ("forelock", "head", D.FINISH["forelock"]),
              ("mane", "neck", D.FINISH["mane"]), ("tail", "tail", D.FINISH["tail"])]
    if legacy:
        stamps += [(nm, None, D.FINISH[nm]) for nm in ("far_fore", "near_fore")]    # (the hind leg's finish: HAND)
    if view == "W":                  # west's neck lies forward: the mane drawn for east's upright neck stood up as a tuft
        stamps = [st for st in stamps if st[0] != "mane"]     # behind the ears; west keeps the render's own crest
    for layer, group, rows in stamps:
        rows_y = sorted(rows)
        for (y, x), ch in cells(rows).items():
            if layer == "mane" and walk and f % 2 == 0:                     # the lights travel along the crest
                ch = {"T": "g", "g": "T"}.get(ch, ch) if x - rows[y][0] == 1 else ch
            Y, X = put((y, x), where[group]) if group else (y, x)
            if layer == "tail" and walk and y >= rows_y[len(rows_y) // 2]:  # the lower hair swings
                X += TAIL_SWING[f - 1] * (-1 if view == "W" else 1)
            if layer == "near_ear" and walk and f in EAR_TURN and y <= rows_y[1]:
                X += 1 if view == "W" else -1
            if 0 <= Y < 64 and 0 <= X < 64:
                lay[layer][Y, X] = (*PAL[ch], 255)
    for y, x in (D.ERASE if legacy else HEAD_ERASE):
        Y, X = (y, x) if legacy else put((y, x), where["head"])
        if 0 <= Y < 64 and 0 <= X < 64:
            for nm in ORDER:
                lay[nm][Y, X] = 0
    # ---- west carries its head low (the rider must show above it), so the mane's top, drawn for the upright east
    # neck, stood up behind the ears as two spikes: nothing of the mane above the ears' second row
    if view == "W":
        tops = [np.nonzero((lay[nm][..., 3] > 0).any(1))[0].min() for nm in ("near_ear", "far_ear") if lay[nm][..., 3].any()]
        if tops:
            lay["mane"][:min(tops) + 2] = 0
    # ---- hair in the mane's own slate steps (the lead, 2026-12-13: the rump ended in a wall and the tail was a dark
    # block; west's mane must lie along the neck): the tail from its outer edge inward, west's crest from its top down
    out_side = 1 if view == "W" else -1
    T = lay["tail"]
    for y in range(64):
        xs = sorted(np.nonzero(T[y, :, 3] > 0)[0], reverse=view == "W")
        for i, x in enumerate(xs):
            ch = ("T" if y % 2 == 0 else "g") if i == 1 else "g" if i == 2 else "m" if i == 3 else "M" if i < len(xs) - 1 else "X"
            T[y, x] = (*PAL[ch if len(xs) > 3 else "m"], 255)
    if view == "W":                                        # a crest three pixels deep along the top of the neck, poll to withers
        Mn = lay["mane"]
        Mn[:] = 0
        neck = group_masks(view, f)["neck"]
        whole_ = compose(lay)[..., 3] > 0
        cols = np.nonzero(neck.any(0))[0]
        ear_x = max((int(np.nonzero((lay[nm][..., 3] > 0).any(0))[0].max()) for nm in ("near_ear", "far_ear") if lay[nm][..., 3].any()), default=0)
        for x in range(max(int(cols.min()), ear_x + 1), int(cols.max()) + 3):
            ys = np.nonzero(whole_[:, x])[0]
            if len(ys):
                for i, ch in enumerate(("m", "T" if x % 2 == 0 else "g", "M")):     # (three deep: four read as a strap)
                    Mn[ys[0] + i, x] = (*PAL[ch], 255)
    # ---- a far leg's own dark line where it meets the body or a near leg (every frame but the approved one)
    if not legacy:
        far = lay["far_fore"][..., 3] > 0
        for y, x in zip(*np.nonzero(far)):
            for xx in (x - 1, x + 1):
                if 0 <= xx < 64 and on[y, xx] and not far[y, xx]:
                    lay["far_fore"][y, x] = (*PAL["K"], 255)
    # ---- the tack, its own layer: toned by the render's light, lying on the animal only
    if tack:
        head_rows = {(y + D.TACK_SHIFT[0], x0 + i + D.TACK_SHIFT[1]) for y, (x0, l) in D.TACK_ROWS.items() for i in range(len(l))}
        for (y, x), ch in D.tack_cells().items():
            y, x = y + D.TACK_SHIFT[0], x + D.TACK_SHIFT[1]
            Y, X = put((y, x), where["head" if (y, x) in head_rows else "body"])
            if 0 <= Y < 64 and 0 <= X < 64 and on[Y, X] and (compose(lay)[Y, X, 3] > 0) and \
                    lay_of[Y, X] not in ("near_hind", "near_fore", "far_fore"):
                lay["tack"][Y, X] = (*next(c for lim, c in D.TACK_PAL[ch] if light[Y, X] >= lim), 255)
    # ---- render grit, then the outline
    whole = compose(lay)[..., 3] > 0
    for y, x in zip(*np.nonzero(whole)):
        if not any(0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx] for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            for nm in ORDER:
                lay[nm][y, x] = 0
    if not legacy:
        clean(lay)
    whole = compose(lay)[..., 3] > 0
    skip = {PAL[ch] for ch in D.OUTLINE_SKIP}
    for nm in ORDER:
        L = lay[nm]
        for y, x in zip(*np.nonzero(L[..., 3] > 0)):
            keep_pale = (legacy or nm in HAIR_LAYERS) and tuple(int(v) for v in L[y, x][:3]) in skip
            if not keep_pale and any(not (0 <= yy < 64 and 0 <= xx < 64 and whole[yy, xx])
                                     for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                L[y, x] = (*PAL["K"], 255)
    return lay


# South and north in the game (the lead, 2026-12-13, with the same rider on a Tibia horse beside ours): ours read "tipped
# on its side: our pony's legs stick out sideways and long where [Tibia's] tuck down under the body". Tibia's horse is
# built by the same turn, but its legs are a quarter of its height and ours are longer and thinner, so turned they are
# two long bars out to the side. In south and north only, the legs are drawn this share of their east and west length
# (seen from above and behind, a leg under the body shows shorter); the body, head, tack and so the rider's seat are
# the turn exactly. East and west are not touched.
SN_LEG = 0.85
SN_FAR = 8
_leg_line = {}


def leg_line(view, frames):
    """The row of the standing frame where the figure narrows to its legs (the same row for every frame of a view)."""
    if view not in _leg_line:
        on = frames[(view, 0)][0][..., 3] > 0
        ys = np.nonzero(on.any(1))[0]
        width = on.sum(1)
        _leg_line[view] = next((y for y in range((ys.min() + ys.max()) // 2, ys.max() + 1) if width[y] < 0.62 * width.max()), ys.max())
    return _leg_line[view]


def diagonal(img, line=None):
    """South from east, north from west: the view turned about the diagonal (art/QUADRUPED_RULES.md), the legs below
    `line` then drawn SN_LEG as long."""
    t = np.ascontiguousarray(img.transpose(1, 0, 2))
    if line is None or SN_LEG >= 1:
        return t
    cols = np.nonzero((t[..., 3] > 0).any(0))[0]
    first, last = line + 2, int(cols.max())
    if last <= first:
        return t
    n = max(2, int(round((last - first + 1) * SN_LEG)))
    # the far legs are short (they end above the near feet): the first SN_FAR columns are kept whole so a far leg keeps
    # its visible length when turned, and the near legs give up the columns from their lower part
    whole = min(SN_FAR, n - 2, last - first)
    src = np.unique(np.concatenate([np.arange(first, first + whole),
                                    np.round(np.linspace(first + whole, last, n - whole)).astype(int)]))
    out = np.zeros_like(t)
    out[:, :first] = t[:, :first]
    out[:, first:first + len(src)] = t[:, src]
    on = out[..., 3] > 0                                     # the outline closed again where columns went
    for y, x in zip(*np.nonzero(on[:, first:])):
        x += first
        if any(not (0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx]) for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            if tuple(int(v) for v in out[y, x][:3]) not in {PAL[ch] for ch in D.OUTLINE_SKIP}:
                out[y, x] = (*PAL["K"], 255)
    return out


# The rider sits ON the pony (Jay, 2026-12-13, the same rider on Tibia's horses beside ours: "when sitting on the tibia
# [horse] is looks like hes sitting higher 'on' the horse. on ours we look like were sitting in it."). Measured with
# stage.py seat: Tibia's mounts stand on the same foot line as ours, but their back passes 3 to 5 px lower in the
# frame, so more of the rider shows above it. Ours stood too tall on its legs. In every exported frame the legs lose
# LOWER rows (taken evenly from the upper leg, never from the feather or hoof) and everything above comes down by as
# many: the feet stay on their line, the back comes down under the rider. The studio's own frames, and the east
# standing frame Jay approved, are not changed; this is how they are stood in the game.
# Only the approved east standing frame is stood lower this way (2 rows, which brings its "back over the feet" to
# Tibia horse 437's 31 and keeps its three legs). The east walk and every west frame are rendered on a body that
# already stands lower on shorter, whole legs (rungs CE and CW of the ladder body, walk_render.py), with the west
# head and neck carried lower and almost no bob, so nothing is taken out of them.
LOWER = {("E", 0): 1, **{("E", k): 1 for k in range(1, 9)}}   # (the east walk: one row, so the back stays where the seat was passed)
HOOF_ROWS = 5                                   # rows at the foot that are never taken (hoof and feather)


def lowered(img, line, n):
    """The frame with its body n rows lower: that many rows taken from the upper leg below `line`."""
    if n <= 0:
        return img
    rows = np.nonzero((img[..., 3] > 0).any(1))[0]
    first, last = line + 2, int(rows.max()) - HOOF_ROWS
    if last - first + 1 <= n:
        return img
    drop = set(int(v) for v in np.round(np.linspace(first, last, n + 2))[1:-1])
    keep = [y for y in range(64) if y not in drop]
    out = np.zeros_like(img)
    out[len(drop):] = img[keep]
    on = out[..., 3] > 0                                     # the outline closed again where rows went
    skip = {PAL[ch] for ch in D.OUTLINE_SKIP}
    for y, x in zip(*np.nonzero(on[first:])):
        y += first
        if any(not (0 <= yy < 64 and 0 <= xx < 64 and on[yy, xx]) for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            if tuple(int(v) for v in out[y, x][:3]) not in skip:
                out[y, x] = (*PAL["K"], 255)
    return out


# The walk with a steady back (the lead, 2026-12-13: the back travelled 6 rows in the east walk where Tibia's travels 1
# or 2, so the rider bobbed). The body now keeps its height through the walk (bob 0.012 in rungs CE and CW); a leg of
# one length swung out from a body that does not sink ends above the ground, so in the frames where no foot reached
# the standing foot line the legs are drawn that much longer (rows repeated evenly in the upper leg, never in the
# feather or hoof): a reaching leg shows longer, and a foot is on the ground in every frame.
FOOT_LINE = 62


def grounded(img, line):
    rows = np.nonzero((img[..., 3] > 0).any(1))[0]
    n = FOOT_LINE - int(rows.max())
    first, last = line + 2, int(rows.max()) - HOOF_ROWS
    if n <= 0 or last <= first:
        return img
    again = [int(v) for v in np.round(np.linspace(first, last, n + 2))[1:-1]]
    order = []
    for y in range(64):
        order.append(y)
        order += [y] * again.count(y)
    out = np.zeros_like(img)
    out[:] = img[order[:64]]
    return out


# Far legs drawn by hand (the lead, 2026-12-13, on Jay's "count all of the legs ... and match it": "Stop trying to get
# it from rig settings; draw the missing far leg by hand ... frame by frame, as pixels"). In these walk frames the rig's
# far leg is behind a near one, where Tibia's horse shows a third; a far leg is drawn in behind the belly line, in the
# far legs' darker tones, ending a little above the near feet as the approved standing frame's far foreleg does.
# {(view, frame): {row: (first column, letters)}} on the exported frame; "." leaves a pixel, "_" clears it.
HAND = {
    # the east standing frame's near hind leg (Jay, 2026-12-13: "the back leg looks a little smaller than the front leg"):
    # a hock, a cannon as thick as the foreleg's, the same feather and hoof, one row short of the forefoot's line
    ("E", 0): {54: (6, "_KcccdeK_"), 55: (6, "_KccddeK_"), 56: (6, "_KccddK__"), 57: (6, "_KbcddK__"), 58: (6, "_KqQPqK__"),
               59: (6, "_KQPPoK__"), 60: (6, "_KPQnnK__"), 61: (6, "__KKKK___")},
    # built as the rendered far legs of the neighbouring frames are: a forearm a pixel wider than the cannon, a knee
    # step, the far-leg shade with one darker edge, a feather and a pale hoof; it leaves the body just behind the near
    # foreleg, under the chest, and swings back
    ("E", 2): {49: (26, "KeeeeK"), 50: (26, "KfeeeK"), 51: (26, "KfeeK"), 52: (25, "KfeeK"), 53: (25, "KfeK"),
               54: (24, "KfeK"), 55: (24, "KeeK"), 56: (23, "KeqqK"), 57: (23, "KqQQK"), 58: (23, "KKKKK")},
    ("E", 3): {50: (29, "KeeeeK"), 51: (29, "KfeeeK"), 52: (29, "KfeeK"), 53: (28, "KfeeK"), 54: (28, "KfeK"),
               55: (27, "KfeK"), 56: (27, "KeeK"), 57: (26, "KeqqK"), 58: (26, "KqQQK"), 59: (26, "KKKKK")},
}
# South and north after the turn: {(view, frame): rows} in the same form, on the turned frame.
# North standing, touched up by hand after the turn (the lead, 2026-12-13: "the two legs are one pale-hoofed stub and a
# long bar"; QUADRUPED_RULES "A mount's ends"): both legs the same build (a dark line at the root, a light top and a dark
# underside, feather, hoof), the foreleg shorter and the hind leg longer; the near ear's sideways spike shortened.
HAND_SN = {
    ("N", 0): {15: (20, "__KKK"), 16: (20, "__Kcc"), 17: (21, "_Kdd"),
               24: (50, "KKKKKKKK___"), 25: (50, "KcccccccKK_"), 26: (50, "KbbbbbcqQPK"), 27: (50, "KccccddqPnK"),
               28: (50, "KdddddeKKK_"), 29: (50, "ddddKKKKK__"), 30: (54, "K_____"),
               46: (58, "__"), 47: (53, "KKKKKKKKKK"), 48: (54, "KcccbqQPK"), 49: (54, "KcbbbqQPK"), 50: (54, "KccddqPnK"),
               51: (54, "KdeeeeKKK"), 52: (54, "KKKKKK___")},
}


# South (Jay, 2026-12-13: "on the south drawing the mane almost looks like the characters leg"): turned, the mane is a long
# slate bar from the rider's elbow out past the neck, the shape and tone of a steel limb. For the south view only, before
# the turn: nothing of the mane on the rows nearest the withers (a gap of coat between him and it), and the rest one
# pixel thinner. East, west and north keep the whole mane.
S_MANE_CUT, S_MANE_THIN = 7, 1


def south_mane(img):
    out = img.copy()
    hair = {PAL[ch] for ch in "mgTMX"}
    is_hair = np.zeros((64, 64), bool)
    for y in range(64):
        for x in range(22, 64):                             # (the tail's hair is at the other end)
            is_hair[y, x] = bool(out[y, x, 3]) and tuple(int(v) for v in out[y, x, :3]) in hair
    rows = [y for y in range(64) if is_hair[y].any()]
    if not rows:
        return out
    for y in rows:
        xs = np.nonzero(is_hair[y])[0]
        left = int(xs.min())
        n = len(xs) if y > rows[-1] - S_MANE_CUT else S_MANE_THIN
        gone = [x for x in range(max(left - 1, 0), 64) if x < left or is_hair[y, x]][:n + 1]   # its outline pixel too
        if left - 1 >= 0 and tuple(int(v) for v in out[y, left - 1, :3]) != PAL["K"]:
            gone = gone[1:] if gone and gone[0] == left - 1 else gone
            gone = [x for x in xs[:n]]
        for x in gone:
            out[y, x] = 0
        rest = [x for x in range(64) if out[y, x, 3]]
        nxt = min((x for x in rest if x > max(gone, default=left)), default=None)
        if nxt is not None:
            out[y, nxt] = (*PAL["K"], 255)                 # the new edge gets the outline
    return out


ROOT_LINE = False     # (tried: a dark line at each root; the leg count then lost a leg in walk frame 2)


def north_legs(img, line):
    """The north standing frame's hand leg build carried to a walk frame (the lead, 2026-12-14: "so standing and walking
    do not differ"): across each leg a light top, a dark underside, and a dark line where the leg leaves the body."""
    out = img.copy()
    coat = {PAL[ch]: ch for ch in "abcdef"}
    first = line + 2
    rooted = set()
    for x in range(first, 64):
        ys = np.nonzero(out[:, x, 3] > 0)[0]
        if not len(ys):
            continue
        runs = np.split(ys, np.nonzero(np.diff(ys) > 1)[0] + 1)
        for k, run in enumerate(runs):
            if not 3 <= len(run) <= 9:                       # (longer: still the body)
                continue
            inner = [y for y in run[1:-1] if tuple(int(v) for v in out[y, x, :3]) in coat]
            key = int(run[0]) // 6
            if ROOT_LINE and inner and key not in rooted and x <= first + 6:
                rooted.add(key)
                for y in inner:
                    out[y, x] = (*PAL["K"], 255)
                continue
            for i, y in enumerate(inner):
                ch = "c" if i == 0 else "e" if i == len(inner) - 1 and len(inner) > 3 else "d" if i >= len(inner) // 2 else "c"
                out[y, x] = (*PAL[ch], 255)
    return out


# The throat (Jay, 2026-12-14: the neck "looks weird being so thick"; the lead: a straight wedge as wide as the head
# where they meet, with no throat). Drawn by hand on the standing frame of each view and carried to every walk frame
# by where that frame's head lies: the underline cuts up behind the jaw, the cheek hangs a row deeper with a darker
# tone under it, and the neck's underline runs concave into the chest. South and north get it by the turn.
THROAT = {
    "E": {26: (46, "e"), 27: (44, "eK_K"), 28: (43, "eK__Kdeeee"), 29: (42, "eK____KKKKK"), 30: (43, "eK__"), 31: (44, "eK_")},
    "W": {36: (16, "eKK"), 37: (11, "eeeeeK__K"), 38: (11, "KeeeeK__K"), 39: (12, "KKKK")},
}


def head_shift(view, f):
    """(rows, columns) this frame's head lies from the standing frame's of the same view."""
    return (0, 0) if f == 0 else align(group_masks(view, 0)["head"], group_masks(view, f)["head"], reach=6)


def throat(img, view, f):
    dy, dx = head_shift(view, f)
    for y, (x0, letters) in THROAT.get(view, {}).items():
        for i, ch in enumerate(letters):
            yy, xx = y + dy, x0 + i + dx
            if not (0 <= yy < 64 and 0 <= xx < 64) or ch == ".":
                continue
            if ch == "_":
                img[yy, xx] = 0
            elif ch == "K" or img[yy, xx, 3]:                # tone only where there is horse; the line always
                img[yy, xx] = (*PAL[ch], 255)
    return img


def hand(img, rows):
    for y, (x0, letters) in (rows or {}).items():
        for i, ch in enumerate(letters):
            if ch == "_":
                img[y, x0 + i] = 0
            elif ch != ".":
                img[y, x0 + i] = (*PAL[ch], 255)
    return img


def all_frames(tack=True):
    out = {}
    for view in ("EWSN" if SN_OWN else "EW"):
        for f in range(FRAMES + 1):
            lay = build(view, f, tack)
            out[(view, f)] = (compose(lay), lay)
    return out


def export(name, frames):
    """art/output/<name>/frames/<D>_<n>.png and meta.json, in the form the packers and the checks read."""
    root = HERE.parent.parent / "output" / name
    (root / "frames").mkdir(parents=True, exist_ok=True)
    for q in (root / "frames").glob("*.png"):
        q.unlink()
    for (view, f), (img, _) in frames.items():
        line = leg_line(view, frames)
        img = hand(throat(grounded(lowered(img, line, LOWER.get((view, f), 0)), line).copy(), view, f), HAND.get((view, f)))
        Image.fromarray(img).save(root / "frames" / f"{view}_{f}.png")
        if not SN_OWN and view in "EW":
            sn = "S" if view == "E" else "N"
            turned = diagonal(south_mane(img) if sn == "S" else img, line + LOWER.get((view, f), 0))
            if sn == "N" and f > 0:
                turned = north_legs(turned, line)
            Image.fromarray(hand(turned, HAND_SN.get((sn, f)))).save(root / "frames" / f"{sn}_{f}.png")
    meta = {"name": name, "studio": "fell_pony_c", "walk_frames": FRAMES, "order": list("NESW"), "diagonal_views": not SN_OWN,
            "shift": [0, 0], "auto_place": [1, 1], "parts": ["none"], "palette": "fell_pony_c"}
    (root / "meta.json").write_bytes((json.dumps(meta, indent=1) + "\n").encode())
    sheet = Image.new("RGBA", ((FRAMES + 1) * 64, 4 * 64), (0, 0, 0, 0))
    for r, d in enumerate("NESW"):
        for i in range(FRAMES + 1):
            sheet.paste(Image.open(root / "frames" / f"{d}_{i}.png"), (i * 64, r * 64))
    sheet.save(root / f"{name}_sheet.png")
    return root


if __name__ == "__main__":
    fr = all_frames(True)
    # No bare (untacked) copy is written any more, here or in art/output: the old one carried the throat Jay sent
    # back, and three shop tack sets were painted on it (Jay, 2026-12-26: "all of the horses have the wrong throat. we
    # need to delete this image so this doesnt happen again"). The shop's bare frame is art/shop/base/.
    for sub in ("frames", "tack"):
        (HERE / sub).mkdir(exist_ok=True)
    rough_left = []
    for (view, f), (img, lay) in fr.items():
        Image.fromarray(img).save(HERE / "frames" / f"{view}_{f}.png")
        Image.fromarray(lay["tack"]).save(HERE / "tack" / f"{view}_{f}.png")
        if (view, f) == ("W", 0):                          # the west standing frame's layers, as east's are kept
            (HERE / "layers" / "W").mkdir(parents=True, exist_ok=True)
            for nm in ORDER:
                Image.fromarray(lay[nm]).save(HERE / "layers" / "W" / f"{nm}.png")
            Image.fromarray(img).save(HERE / "standing_W.png")
            (HERE / "render_W.png").write_bytes((HERE / "renders" / "W_0.png").read_bytes())
            legend = json.loads((HERE / "render_E.png.json").read_text())
            legend["facing"] = "W"
            (HERE / "render_W.png.json").write_bytes((json.dumps(legend, indent=1) + "\n").encode())
        spurs, dents = D.rough(img[..., 3] > 0)
        if spurs or dents:
            rough_left.append(f"{view} frame {f}: sticking out {spurs}, dents {dents}")
    approved = np.asarray(Image.open(HERE / "standing_E.png").convert("RGBA"))
    same = np.array_equal(approved, fr[("E", 0)][0])
    print(f"wrote {len(fr)} frames; east standing frame {'is the approved frame, pixel for pixel' if same else 'DIFFERS from the approved frame: ' + str(int((approved != fr[('E', 0)][0]).any(-1).sum())) + ' px'}")
    print("outline:", "; ".join(rough_left) if rough_left else "no pixel sticking out and no dent in any frame")
    if "--export" in sys.argv:
        print("exported", export("fell_pony_c", fr))
        # the throat Jay approved on 2026-12-23 is not in this file's own drawing: it is laid on the exported frames
        # by art/sketches/pony_throat_all.py, so an export must always be followed by it or the old throat comes back
        import subprocess
        subprocess.run([sys.executable, str(HERE.parent.parent / "sketches" / "pony_throat_all.py"), "--apply"], check=True)
        root = HERE.parent.parent / "output" / "fell_pony_c"
        sheet = Image.new("RGBA", ((FRAMES + 1) * 64, 4 * 64), (0, 0, 0, 0))          # the sheet again, with the throat on it
        for r, d in enumerate("NESW"):
            for i in range(FRAMES + 1):
                sheet.paste(Image.open(root / "frames" / f"{d}_{i}.png"), (i * 64, r * 64))
        sheet.save(root / "fell_pony_c_sheet.png")
        print("the approved throat laid on all 36 exported frames")
