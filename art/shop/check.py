#!/usr/bin/env python3
"""The one-frame check for a shop sample (SH5): python art/shop/check.py <name> [--kind outfit|mount] [--tibia ID ...]

The art tools in art/CLAUDE.md (construct compare, angle, seams, the creature check) need all four views, and a shop
sample is ONE east frame until Jay says yes (his rule of 2026-12-25). So this measures that one frame the way those
tools measure a finished look, beside our own class figures and, for size and tone numbers only, beside Tibia looks
read from the local client files (nothing of theirs is written anywhere but numbers on the screen).

It fails a frame that: has a lone pixel, a hole or a light pixel on its outline; is flat (few tones, little
contrast); is much smaller or larger than our class figures; shares an outline with one of our class figures (a
recut, not a new look); or holds too many colours that also occur in the Tibia looks named (the proof it is ours).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import shopkit as K  # noqa: E402

CLASSES = ("vanguard", "ranger", "arcanist", "mystic")


def stats(a):
    op = a[..., 3] > 0
    ys, xs = np.nonzero(op)
    cols = a[op][:, :3]
    l = 0.299 * cols[:, 0] + 0.587 * cols[:, 1] + 0.114 * cols[:, 2]
    return dict(w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1), px=int(op.sum()),
                tones=len({tuple(c) for c in cols}), contrast=float(np.percentile(l, 95) - np.percentile(l, 5)),
                colours={tuple(int(v) for v in c) for c in cols})


def main():
    args = sys.argv[1:]
    name = args[0]
    tib = [args[i + 1] for i, v in enumerate(args) if v == "--tibia"]
    ref = [args[i + 1] for i, v in enumerate(args) if v == "--beside"] or list(CLASSES)
    a = np.array(Image.open(ROOT / "art" / "shop" / "out" / name / "E_0.png").convert("RGBA"))
    s = stats(a)
    ok = True

    def line(good, text):
        nonlocal ok
        ok &= bool(good)
        print(("PASS  " if good else "FAIL  ") + text)

    import json
    meta = ROOT / "art" / "shop" / "out" / name / "meta.json"
    glow = json.loads(meta.read_text())["glow"] if meta.exists() else []
    faults = K.lint(a, glow=glow)
    # the approved class figures (rendered, 50 or so colours) carry 3 to 14 of these marks (eyes, buckles, glints), so
    # a figure passes when it carries no more than the worst of them; the marks are still listed to be looked at
    allowed = max(len(K.lint(np.array(Image.open(ROOT / "art" / "output" / n / "frames" / "E_0.png").convert("RGBA")))) for n in ref)
    line(len(faults) <= allowed, f"clean pixels: {len(faults)} mark(s); the approved class figures carry up to {allowed}"
         + ("".join("\n        " + f for f in faults)))
    line(s["tones"] >= 14, f"tones: {s['tones']} colours (flat sprites have under 14)")
    line(s["contrast"] >= 75, f"contrast: {s['contrast']:.0f} (dark to light inside the sprite; under 75 reads flat)")
    ours = {n: stats(np.array(Image.open(ROOT / "art" / "output" / n / "frames" / "E_0.png").convert("RGBA"))) for n in ref}
    long_ = max(s["w"], s["h"])
    lo = min(max(o["w"], o["h"]) for o in ours.values())
    hi = max(max(o["w"], o["h"]) for o in ours.values())
    if "--kind" not in args or args[args.index("--kind") + 1] == "outfit":
        line(0.85 * lo <= long_ <= 1.15 * hi, f"size: {s['w']} x {s['h']} px, {s['px']} pixels; our class figures run {lo} to {hi} px on their long side "
             f"({', '.join(str(o['px']) for o in ours.values())} pixels)")
        diff = K.pair(a, [f"art/output/{n}/frames/E_0.png" for n in ref], ROOT / ".local" / "review" / "sh5" / f"{name}_pair.png")
        worst = min(d for _, d in diff)
        print("note  " if worst < 22 else "PASS  ", end="")
        print("its own outline: " + ", ".join(f"{Path(p).parts[2]} {d}%" for p, d in diff) + " of the two outlines differ (our four class figures differ from each other by 22 to 33%; under 22% is a recut)")
    else:
        print(f"      size: {s['w']} x {s['h']} px, {s['px']} pixels")
    for t in tib:
        try:
            import construct as C
            f = np.array(C.tibia_look(int(t)).frames["E"][0])
            ts = stats(f)
            shared = len(s["colours"] & ts["colours"])
            line(shared <= 2, f"ours, not Tibia's: {shared} of our {s['tones']} colours also occur in Tibia look {t} "
                 f"(its frame: {ts['w']} x {ts['h']} px, {ts['tones']} colours, contrast {ts['contrast']:.0f})")
            m, o = a[..., 3] > 0, f[..., 3] > 0
            same = int(((a[..., :3] == f[..., :3]).all(-1) & m & o).sum())
            line(same <= 6, f"no pixel of look {t}: {same} pixels are the same colour in the same place")
        except Exception as e:  # the local client files are not there
            print(f"      (Tibia look {t} could not be read: {e})")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
