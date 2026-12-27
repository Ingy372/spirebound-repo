#!/usr/bin/env python3
"""The leg-join check (2026-12-26, Jay on three locked walks: "i see a hard line"; "same hard line appearing at the
chest as it walks"; "the legs still look a little funny while walking").

A locked walk keeps the body as one picture and takes only the legs from each walk frame. Cut along a straight belly
line, a moving leg loses its shoulder or haunch there and a hard line shows where the still body meets it. This
check lists, for every walk frame, any STRAIGHT EDGE OF 4 PIXELS OR MORE in the band where legs join the body that is
not in the standing view of that direction (skipped with --drawn, for a walk whose body is drawn afresh in every
frame and so never equals the standing picture; and, since the locked body went, two more faults: the body's old outline
left inside the coat where a leg has swung past it, and any piece not joined to the animal): a run of pixels, side by side, each of which differs from the pixel
under it (a line lying flat) or beside it (a line standing up), while the standing picture, moved to where the body
is in that frame, has no such edge at that very place.

  python art/workbench/legjoin.py <frames dir> E=46 W=46 [N=45 S=46] [--band 12] [--picture out.png]
  python art/workbench/legjoin.py selftest

The cut is the belly line of that view (rows for east and west; columns for north and south, whose legs point
right). RESULT: PASS only when no frame has such an edge. Good to a pixel; look at the picture too.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import headsync as H  # noqa: E402
import lockwalk as LW  # noqa: E402

RUN = 4
STEP = 24


def edges(a):
    """(flat, upright): where a pixel differs from the one under it / the one to its right, both being drawn"""
    c = a[..., :3].astype(int)
    op = a[..., 3] > 0
    flat = np.zeros(op.shape, bool)
    up = np.zeros(op.shape, bool)
    flat[:-1] = (np.abs(c[:-1] - c[1:]).sum(-1) > STEP) & op[:-1] & op[1:]
    flat[:-2] &= op[2:]                                       # the underline along a figure's underside is no join
    up[:, :-1] = (np.abs(c[:, :-1] - c[:, 1:]).sum(-1) > STEP) & op[:, :-1] & op[:, 1:]
    return flat, up


def near(m, axis):
    """the same edge a row (or column) either side still counts as the standing picture's own"""
    out = m.copy()
    if axis == 0:
        out[1:] |= m[:-1]
        out[:-1] |= m[1:]
    else:
        out[:, 1:] |= m[:, :-1]
        out[:, :-1] |= m[:, 1:]
    return out


def runs(m, axis):
    """runs of RUN or more along a row (axis 1) or a column (axis 0): [(y, x, length)]"""
    found = []
    if axis == 0:
        m = m.T
    for i in range(m.shape[0]):
        j = 0
        while j < m.shape[1]:
            if m[i, j]:
                k = j
                while k < m.shape[1] and m[i, k]:
                    k += 1
                if k - j >= RUN:
                    found.append((i, j, k - j) if axis == 1 else (j, i, k - j))
                j = k
            else:
                j += 1
    return found


def frame_edges(stand, frame, cut, band):
    dx, dy = (int(v) for v in H.match(stand, frame, LW.body_box(stand, cut)))
    moved = np.zeros_like(stand)
    ys, xs = np.nonzero(stand[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
    moved[ys[ok] + dy, xs[ok] + dx] = stand[ys[ok], xs[ok]]
    ff, fu = edges(frame)
    sf, su = edges(moved)
    rows = np.zeros((64, 64), bool)
    rows[max(0, cut + dy - band):min(64, cut + dy + 1)] = True      # down to the belly line: below it the legs are the frame's own drawing
    legs = (frame[min(63, cut + dy + 1):min(64, cut + dy + 5), :, 3] > 0).any(0)       # only over the legs
    cols = np.zeros(64, bool)
    for x in np.nonzero(legs)[0]:
        cols[max(0, x - 3):x + 4] = True
    belly = np.nonzero((moved[max(0, cut + dy - 3):cut + dy + 1, :, 3] > 0).any(0))[0]   # the tail is drawn per frame and
    if len(belly):                                                    # may move: only the barrel's own width is read
        cols[:belly.min() + 2] = False
        cols[belly.max() - 1:] = False
    zone = rows & cols[None, :]
    flat = runs(ff & ~sf & zone, 1)          # exact place: a textured coat has edges everywhere a pixel away
    up = runs(fu & ~su & zone, 0)
    return flat, up, (dx, dy)


def _lum(a):
    return a[..., 0].astype(int) * 3 + a[..., 1].astype(int) * 4 + a[..., 2].astype(int)


def old_outline(stand, frame, cut):
    """(a) the body's OLD outline, left between the body and a leg that has swung out past it (Jay, 2026-12-26: "at
    the furthest point of extension a weird line in popping up between the legs and body"). A pixel is listed when,
    it is the very pixel of the standing picture (moved to where the body is in this frame), dark, with nothing
    beyond it there; and in this walk frame coat lies on BOTH sides of it. A leg's own shading is not listed: it is
    not the standing picture's pixel on its outer edge; nor is the thin stepping contour Tibia draws where a leg
    passes the body (see below). Returned as [(y, x)] lists."""
    dx, dy = (int(v) for v in H.match(stand, frame, LW.body_box(stand, cut)))
    moved = np.zeros_like(stand)
    ys, xs = np.nonzero(stand[..., 3])
    ok = (ys + dy >= 0) & (ys + dy < 64) & (xs + dx >= 0) & (xs + dx < 64)
    moved[ys[ok] + dy, xs[ok] + dx] = stand[ys[ok], xs[ok]]
    sop, fop = moved[..., 3] > 0, frame[..., 3] > 0
    L, LS = _lum(frame) // 8, _lum(moved) // 8
    hit = np.zeros((64, 64), bool)
    GAP = 14                                                           # how much lighter than the line the coat must be

    def coat(y, x, sy, sx):
        """walking from the line through dark pixels only: is coat reached within 3 pixels?"""
        for r in (1, 2, 3):
            yy, xx = y + sy * r, x + sx * r
            if not (0 <= yy < 64 and 0 <= xx < 64) or not fop[yy, xx]:
                return False
            if L[yy, xx] - L[y, x] >= GAP:
                return True
        return False

    for y in range(3, 61):
        for x in range(3, 61):
            # the very pixel of the standing picture, still there, and dark
            if not (sop[y, x] and fop[y, x]) or LS[y, x] >= 40 or (frame[y, x] != moved[y, x]).any():
                continue
            for sy, sx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                # in the standing picture nothing lay beyond it on this side (within 2 px): it was the outline there
                was_out = False
                for r in (1, 2, 3):                                    # through the outline's own thickness
                    if not sop[y + sy * r, x + sx * r]:
                        was_out = True
                        break
                    if LS[y + sy * r, x + sx * r] >= 40:
                        break
                if was_out and coat(y, x, sy, sx) and coat(y, x, -sy, -sx):
                    hit[y, x] = True
                    break
    runs_, seen = [], np.zeros_like(hit)
    for y, x in zip(*np.nonzero(hit)):
        if seen[y, x]:
            continue
        stack, comp = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            comp.append((int(cy), int(cx)))
            for yy in range(cy - 1, cy + 2):
                for xx in range(cx - 1, cx + 2):
                    if 0 <= yy < 64 and 0 <= xx < 64 and hit[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        # A contour ONE pixel thick that steps along between a leg and the body is how Tibia's horse and the approved
        # Emberstag draw a leg passing the body, and is not listed. The leftover of a cut-and-paste walk is: two or
        # more pixels thick, or a straight run of RUN pixels.
        cs = set(comp)
        thick = any(((y + 1, x) in cs and (y, x + 1) in cs and (y + 1, x + 1) in cs) for y, x in cs)
        straight = any(all((y, x + i) in cs for i in range(RUN)) or all((y + i, x) in cs for i in range(RUN)) for y, x in cs)
        if thick or straight:
            runs_.append(sorted(comp))
    return runs_


def loose(frame):
    """(b) every piece of the picture that is not joined to the animal (its largest piece): [(pixels, y, x)]"""
    op = frame[..., 3] > 0
    seen = np.zeros_like(op)
    comps = []
    for y, x in zip(*np.nonzero(op)):
        if seen[y, x]:
            continue
        stack, comp = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            comp.append((int(cy), int(cx)))
            for yy, xx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):          # side by side: a corner touch is no join
                if 0 <= yy < 64 and 0 <= xx < 64 and op[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return [(len(c), c[0][0], c[0][1]) for c in comps[1:]]


def mend(stand, frame, cut, band=12):
    """break up what the check would list: along a listed flat edge every second pixel under it takes the tone
    above it (along an upright one, every second pixel beside it), so the two tones mesh and no straight run is
    left. Used by the walk builders after the body is locked; the frame is changed in place."""
    for _ in range(4):
        flat, up, _mv = frame_edges(stand, frame, cut, band)
        if not flat and not up:
            break
        for (y, x, n) in flat:
            for i in range(n):
                if (x + i + y) % 2 == 0 and frame[y + 1, x + i, 3]:
                    frame[y + 1, x + i] = frame[y, x + i]
        for (y, x, n) in up:
            for i in range(n):
                if (x + y + i) % 2 == 0 and frame[y + i, x + 1, 3]:
                    frame[y + i, x + 1] = frame[y + i, x]
    return frame


def check(folder, cuts, band=12, picture=None, drawn=False):
    folder = Path(folder)
    if (folder / "frames").is_dir():
        folder = folder / "frames"
    lines, bad, marks = [], 0, {}
    for v, cut in cuts.items():
        turn = v in "SN"
        fr = [np.array(Image.open(folder / f"{v}_{k}.png").convert("RGBA")) for k in range(9)]
        if turn:
            fr = [f.transpose(1, 0, 2) for f in fr]
        worst = 0
        for k in range(1, 9):
            flat, up, _ = frame_edges(fr[0], fr[k], cut, band)
            if drawn:
                flat, up = [], []
            for (y, x, n) in flat:
                where = f"row {y}, columns {x} to {x + n - 1}" if not turn else f"column {y}, rows {x} to {x + n - 1}"
                lines.append(f"  facing {v} frame {k}: a straight {'flat' if not turn else 'upright'} edge of {n} px at {where}  <-- LINE")
            for (y, x, n) in up:
                where = f"column {x}, rows {y} to {y + n - 1}" if not turn else f"row {x}, columns {y} to {y + n - 1}"
                lines.append(f"  facing {v} frame {k}: a straight {'upright' if not turn else 'flat'} edge of {n} px at {where}  <-- LINE")
            old = old_outline(fr[0], fr[k], cut)
            for comp in old:
                (y0, x0), (y1, x1) = comp[0], comp[-1]
                if turn:
                    y0, x0, y1, x1 = x0, y0, x1, y1
                lines.append(f"  facing {v} frame {k}: {len(comp)} px of the body's old outline left inside the coat, from ({x0}, {y0}) to ({x1}, {y1})  <-- OLD OUTLINE")
            bits = loose(fr[k])
            for n, y, x in bits:
                if turn:
                    y, x = x, y
                lines.append(f"  facing {v} frame {k}: a piece of {n} px not joined to the animal, at ({x}, {y})  <-- LOOSE")
            worst += len(flat) + len(up) + len(old) + len(bits)
            marks[(v, k)] = (flat, up, turn, [p for comp in old for p in comp])
        lines.append(f"  {'FAIL' if worst else 'pass'} facing {v}: {worst} fault(s): straight edges at a leg join, the body's old outline inside the coat, loose pieces")
        bad += worst
    lines.append("LEG JOIN: " + ("none" if not bad else f"{bad} fault(s)") + f"\nRESULT: {'PASS' if not bad else 'FAIL'}")
    if picture:
        Z = 4
        im = Image.new("RGB", (8 * 64 * Z + 9 * 8, len(cuts) * (64 * Z + 8) + 8), (128, 128, 128))
        for r, v in enumerate(cuts):
            for k in range(1, 9):
                f = Image.open(folder / f"{v}_{k}.png").convert("RGBA")
                c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
                c.alpha_composite(f)
                c = np.array(c.convert("RGB").resize((64 * Z, 64 * Z), Image.NEAREST))
                flat, up, turn, oldpx = marks[(v, k)]
                for (y, x) in oldpx:
                    yy, xx = (y, x) if not turn else (x, y)
                    c[yy * Z:yy * Z + Z, xx * Z:xx * Z + Z] = (255, 0, 255)
                for (y, x, n) in flat:
                    for i in range(n):
                        yy, xx = (y, x + i) if not turn else (x + i, y)
                        c[yy * Z + Z - 1:yy * Z + Z + 1, xx * Z:xx * Z + Z] = (255, 0, 0)
                for (y, x, n) in up:
                    for i in range(n):
                        yy, xx = (y + i, x) if not turn else (x, y + i)
                        c[yy * Z:yy * Z + Z, xx * Z + Z - 1:xx * Z + Z + 1] = (255, 0, 0)
                im.paste(Image.fromarray(c), (8 + (k - 1) * (64 * Z + 8), 8 + r * (64 * Z + 8)))
        Path(picture).parent.mkdir(parents=True, exist_ok=True)
        im.save(picture)
        lines.append(f"wrote {picture} (4x, every listed edge in red)")
    return lines, not bad


def selftest():
    st = np.zeros((64, 64, 4), np.uint8)
    st[20:40, 10:50] = (120, 90, 60, 255)                    # a body
    st[40:56, 14:20] = (120, 90, 60, 255)                    # two legs
    st[40:56, 40:46] = (120, 90, 60, 255)
    good = st.copy()
    good[40:56] = 0
    good[40:56, 17:23] = (120, 90, 60, 255)                  # the legs stepped, same coat: no line
    good[40:56, 37:43] = (120, 90, 60, 255)
    cut = good.copy()
    cut[38:40, 14:26] = (70, 50, 30, 255)                    # a darker haunch chopped off flat under the body
    ok = 0
    for name, fr, want in (("legs stepped, coat runs on", good, True), ("a haunch cut off flat", cut, False)):
        flat, up, _ = frame_edges(st, fr, 39, 12)
        got = not (flat or up)
        print(("ok  " if got == want else "WRONG ") + name + f": {len(flat) + len(up)} edge(s)")
        ok += got == want
    swung = st.copy()                                        # a leg swung out past the rump, the rump's outline left in place
    edged = st.copy()
    edged[20:40, 10:12] = (20, 14, 10, 255)                  # the standing picture with its outline drawn down the rump
    swung = edged.copy()
    swung[30:38, 5:10] = (120, 90, 60, 255)                  # a leg's coat now lies beyond that outline
    got = len(old_outline(edged, swung, 39)) > 0 and not old_outline(edged, edged, 39)
    print(("ok  " if got else "WRONG ") + "the rump's old outline left between rump and leg is listed")
    ok += got
    bit = st.copy()
    bit[58:61, 30:33] = (230, 220, 200, 255)
    got = len(loose(bit)) == 1 and not loose(st)
    print(("ok  " if got else "WRONG ") + "a hoof with no leg is listed, a whole figure is not")
    ok += got
    print(f"legjoin selftest: {ok} of 4")
    return 0 if ok == 4 else 1


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    band, picture, cuts, folder, drawn = 12, None, {}, None, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--band":
            band, i = int(argv[i + 1]), i + 1
        elif a == "--drawn":
            drawn = True
        elif a == "--picture":
            picture, i = argv[i + 1], i + 1
        elif "=" in a:
            cuts[a.split("=")[0]] = int(a.split("=")[1])
        else:
            folder = a
        i += 1
    lines, ok = check(folder, cuts, band, picture, drawn)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
