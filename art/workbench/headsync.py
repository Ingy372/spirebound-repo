#!/usr/bin/env python3
"""The head-and-body check for walks (built 2026-12-26 after Jay sent back two mount walks the same day: the
Hornwater Steer, "the neck is moving in a different rhythm than the body and it makes it looks broken", and the Chime
Hart, "this one is out of sync too. it looks broken when it walks"; and the steer's nose "cut off" at the frame edge).

For every walk frame it measures how far the head and how far the shoulders have moved from the standing frame, ours
beside the Tibia base, and FAILS a view where
  * our shoulders do not move as the base's shoulders do (2 px or more apart in any frame): the front we drew is
    sliding over the body it is built on (the Chime Hart facing west: the whole front swung 4 px with the base's
    head while the base's own shoulders stayed put), or
  * our head moves against our own shoulders in more frames than the base's head does against its shoulders (one
    frame of slack), or further than the base's ever does: a head with a rhythm of its own (the Hornwater Steer
    facing east: 7 frames of 8 against the base's 3), or
  * any opaque pixel touches the edge of the frame in any frame, unless the base itself fills the whole frame.
It measures by fitting a box, so it is good to about a pixel: read the table, and look at the strip as well.

  python art/workbench/headsync.py ghost <ours> E=46 W=46 [N=.. S=..]   # the ghost check (see ghosts())
  python art/workbench/headsync.py check <ours> <base>      # specs as construct.py takes them, or dir:<frames folder>
  python art/workbench/headsync.py selftest                 # a planted still head and a planted edge pixel must fail
`construct.py motion` prints the same lines after its own. Pictures hold Tibia sprites and stay under .local/.
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DIRS = "NESW"


class Folder:
    """frames read from a folder of <N|E|S|W>_<k>.png"""
    def __init__(self, path):
        p = Path(path)
        self.label = p.parent.name if p.name == "frames" else p.name
        self.frames = {}
        for d in DIRS:
            seq, k = [], 0
            while (p / f"{d}_{k}.png").exists():
                seq.append(np.array(Image.open(p / f"{d}_{k}.png").convert("RGBA")))
                k += 1
            if seq:
                self.frames[d] = seq


def load(spec):
    if spec.startswith("dir:"):
        return Folder(spec[4:])
    sys.path.insert(0, str(HERE))
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        return C.load_look(spec)


def regions(stand, view):
    """the head box and the shoulder box of a standing frame: the head is the end of the figure it faces toward"""
    a = stand[..., 3] > 0
    ys, xs = np.nonzero(a)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if view in "EW":
        top = (y0, y0 + int(h * 0.55))
        if view == "E":
            head, body = (x1 - int(w * 0.28), x1), (x0 + int(w * 0.30), x0 + int(w * 0.62))
        else:
            head, body = (x0, x0 + int(w * 0.28)), (x1 - int(w * 0.62), x1 - int(w * 0.30))
        return [head[0], top[0], head[1], top[1]], [body[0], top[0], body[1], top[1]]
    if view == "S":
        head, body = (y1 - int(h * 0.28), y1), (y0 + int(h * 0.30), y0 + int(h * 0.62))
    else:
        head, body = (y0, y0 + int(h * 0.28)), (y1 - int(h * 0.62), y1 - int(h * 0.30))
    return [x0, head[0], x1, head[1]], [x0, body[0], x1, body[1]]


def match(ref, img, box, reach=7):
    """how far the content of box in ref has moved in img: the shift that fits best"""
    x0, y0, x1, y1 = box
    size = img.shape[0]
    patch = ref[y0:y1 + 1, x0:x1 + 1].astype(int)
    pa = patch[..., 3] > 0
    best = None
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            if not (0 <= x0 + dx and x1 + dx < size and 0 <= y0 + dy and y1 + dy < size):
                continue
            q = img[y0 + dy:y1 + dy + 1, x0 + dx:x1 + dx + 1].astype(int)
            qa = q[..., 3] > 0
            union = pa | qa
            if not union.any():
                continue
            diff = (pa != qa) | (pa & qa & (np.abs(patch[..., :3] - q[..., :3]).sum(-1) > 40))
            cost = diff[union].mean() + 0.003 * (abs(dx) + abs(dy))
            if best is None or cost < best[0]:
                best = (cost, dx, dy)
    return (best[1], best[2]) if best else (0, 0)


def study(look, view):
    fr = look.frames[view]
    hb, bb = regions(fr[0], view)
    rows = []
    for k in range(1, len(fr)):
        h, b = match(fr[0], fr[k], hb), match(fr[0], fr[k], bb)
        rows.append({"frame": k, "head": h, "body": b, "part": (h[0] - b[0], h[1] - b[1])})
    edge = []
    for k, f in enumerate(fr):
        a = f[..., 3] > 0
        sides = [n for n, m in (("left", a[:, 0]), ("right", a[:, -1]), ("top", a[0]), ("bottom", a[-1])) if m.any()]
        if sides:
            edge.append((k, sides))
    return {"rows": rows, "edge": edge, "head_box": hb, "body_box": bb}


def gap(p):
    return max(abs(p[0]), abs(p[1]))


def check(ours, base, views=DIRS, locked=()):
    """-> (lines, ok)"""
    lines = [f"Head and body in the walk: {ours.label} beside {getattr(base, 'label', 'the base')}",
             "  per frame, in pixels from the standing frame (x right, y down): head, shoulders, and how far they part"]
    ok = True
    for v in views:
        if v not in ours.frames or len(ours.frames[v]) < 2:
            continue
        so = study(ours, v)
        sb = study(base, v) if base is not None and v in base.frames and len(base.frames[v]) > 1 else None
        lines.append(f"== facing {v} ==")
        why = []
        slide = []
        for i, r in enumerate(so["rows"]):
            b = sb["rows"][i] if sb and i < len(sb["rows"]) else None
            off = max(abs(r["body"][0] - b["body"][0]), abs(r["body"][1] - b["body"][1])) if b else 0
            if off >= 2:
                slide.append(r["frame"])
            lines.append(f"  frame {r['frame']}: ours head {r['head']} shoulders {r['body']} part {r['part']}"
                         + (f"   | base head {b['head']} shoulders {b['body']} part {b['part']}" if b else "")
                         + (f"  <-- shoulders {off} px off the base's" if off >= 2 else ""))
        ours_n = sum(1 for r in so["rows"] if gap(r["part"]))
        base_n = sum(1 for r in sb["rows"] if gap(r["part"])) if sb else 0
        ours_max = max(gap(r["part"]) for r in so["rows"])
        base_max = max(gap(r["part"]) for r in sb["rows"]) if sb else 0
        lines.append(f"  the head moves against the shoulders in {ours_n} frames (base {base_n}), at most {ours_max} px (base {base_max})")
        if slide:
            why.append(f"the shoulders do not follow the base's in frames {slide}")
        if v in locked:
            lines.append("  locked walk: above the legs every frame is the standing picture (ghost check), so head and "
                         "shoulders cannot part; the fitted boxes above also catch the legs and are not judged")
        elif ours_n > base_n + 1 or ours_max > base_max:
            why.append("the head has a rhythm of its own against the shoulders")
        full = sb is not None and all(len(sb["edge"]) == len(base.frames[v]) for _ in (0,)) and False
        edge = so["edge"]
        if sb is not None:
            ys, xs = np.nonzero(np.any([f[..., 3] > 0 for f in base.frames[v]], 0))
            if xs.max() - xs.min() >= 62 or ys.max() - ys.min() >= 62:
                full = True
        if edge and full:
            lines.append(f"  {len(edge)} frame(s) touch the frame edge, as the base does: it fills the whole frame")
            edge = []
        for k, sides in edge:
            lines.append(f"  frame {k}: touches the frame's {' and '.join(sides)} edge  <-- EDGE")
        if edge:
            why.append(f"{len(edge)} frame(s) touch the frame edge")
        lines.append((f"  FAIL facing {v}: " + "; ".join(why)) if why else f"  pass facing {v}")
        if why:
            ok = False
    lines.append("RESULT: " + ("PASS" if ok else "FAIL"))
    return lines, ok


def ghosts(ours, cuts):
    """The ghost check (Jay, 2026-12-26, on the Chime Hart: "im getting another deer popping up in the last fram of
    some of the walks"): a new front had been laid over the old one without clearing it, so a second nose, bell and
    back line stood beside the first. In every walk frame the standing picture above the belly line is found where
    it fits best; any opaque pixel above that line that the standing picture does not cover there, and any place
    where the frame's pixel is not the standing picture's, is a finding. cuts: {view: belly line} (a row for east
    and west; a column for north and south, which are the side view turned about the diagonal)."""
    lines, ok = [], True
    for v in DIRS:
        if v not in cuts or v not in ours.frames:
            continue
        turn = v in "SN"
        fs = [f.transpose(1, 0, 2) if turn else f for f in ours.frames[v]]
        stand, cut = fs[0], cuts[v]
        op = stand[..., 3] > 0
        op[cut + 1:] = False
        ys, xs = np.nonzero(op)
        w = xs.max() - xs.min()
        x0, x1 = xs.min() + int(w * 0.25), xs.max() - int(w * 0.25)
        yy = np.nonzero(op[:, x0:x1 + 1].any(1))[0]
        box = [int(x0), int(max(yy.min(), cut - 16)), int(x1), int(cut)]
        bad = []
        for k in range(1, len(fs)):
            dx, dy = match(stand, fs[k], box)
            want = np.zeros_like(stand)
            sy, sx = np.nonzero(op)
            keep = (sy + dy >= 0) & (sy + dy < 64) & (sx + dx >= 0) & (sx + dx < 64)
            want[sy[keep] + dy, sx[keep] + dx] = stand[sy[keep], sx[keep]]
            above = np.zeros((64, 64), bool)
            above[:max(0, cut + dy + 1)] = True
            got = fs[k]
            extra = above & (got[..., 3] > 0) & (want[..., 3] == 0)
            other = above & (want[..., 3] > 0) & ((got[..., 3] == 0) | (np.abs(got[..., :3].astype(int) - want[..., :3].astype(int)).sum(-1) > 40))
            n = int(extra.sum() + other.sum())
            if n:
                bad.append((k, int(extra.sum()), int(other.sum())))
        if bad:
            ok = False
            lines.append(f"  FAIL facing {v}: " + "; ".join(f"frame {k}: {e} px of something else above the legs, {c} px not the standing picture's" for k, e, c in bad))
        else:
            lines.append(f"  pass facing {v}: above the legs every walk frame is the standing picture and nothing else")
    lines.append("GHOSTS: " + ("none" if ok else "FOUND"))
    return lines, ok


def selftest():
    """a made figure whose body bobs: with the head riding it passes, with the head held still it fails, and with a
    pixel on the frame edge it fails"""
    def figure(body_dy, head_dy, edge=False):
        a = np.zeros((64, 64, 4), np.uint8)
        rs = np.random.RandomState(5)
        tex = rs.randint(60, 200, (64, 64, 3))
        a[24 + body_dy:40 + body_dy, 10:44, :3] = tex[24:40, 10:44]
        a[24 + body_dy:40 + body_dy, 10:44, 3] = 255
        a[40 + body_dy:54, 12:16] = (40, 40, 40, 255)
        a[40 + body_dy:54, 38:42] = (40, 40, 40, 255)
        a[16 + head_dy:30 + head_dy, 44:58, :3] = tex[0:14, 0:14]
        a[16 + head_dy:30 + head_dy, 44:58, 3] = 255
        if edge:
            a[20, 63] = (200, 200, 200, 255)
        return a

    class L:
        label = "made"

    bob = [0, 1, 2, 3, 2, 1, 0, 1, 2]
    base, good, still, cut = L(), L(), L(), L()
    base.frames = {"E": [figure(b, b) for b in bob]}
    good.frames = {"E": [figure(b, b) for b in bob]}
    still.frames = {"E": [figure(b, 0) for b in bob]}
    cut.frames = {"E": [figure(b, b, edge=(i == 3)) for i, b in enumerate(bob)]}
    res = [("a head that rides its body passes", check(good, base, "E")[1] is True),
           ("a head held still over a bobbing body fails", check(still, base, "E")[1] is False),
           ("a pixel on the frame edge fails", check(cut, base, "E")[1] is False)]
    for what, good_ in res:
        print(("ok   " if good_ else "FAIL ") + what)
    return all(g for _, g in res)


def main(argv):
    if argv[:1] == ["selftest"]:
        return 0 if selftest() else 1
    if argv[:1] == ["ghost"] and len(argv) >= 3:
        lines, ok = ghosts(load(argv[1]), {c.split("=")[0]: int(c.split("=")[1]) for c in argv[2:]})
        print("\n".join(lines))
        return 0 if ok else 1
    if argv[:1] == ["check"] and len(argv) >= 2:
        ours = load(argv[1])
        locked = ()
        if "--locked" in argv:                             # --locked E=45 W=45 ...: views proven locked by the ghost check
            cuts = {c.split("=")[0]: int(c.split("=")[1]) for c in argv[argv.index("--locked") + 1:]}
            locked = tuple(v for v in cuts if ghosts(ours, {v: cuts[v]})[1])
            argv = argv[:argv.index("--locked")]
        lines, ok = check(ours, load(argv[2]) if len(argv) > 2 else None, locked=locked)
        print("\n".join(lines))
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
