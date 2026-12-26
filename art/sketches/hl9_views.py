#!/usr/bin/env python3
"""HL9: the other three directions of the standing frames Jay approved ("approve hl9-four-standing-frames", 2026-12-23).

  python art/sketches/hl9_views.py crowned_aurochs            # W drawn, S and N turned; sheet beside the Tibia look
  python art/sketches/hl9_views.py crowned_aurochs --check    # construction study, leg count, seams, camera

East is the approved frame, untouched (it is read from the locked studio project and must still equal it).
West is the same animal's description laid mirrored under the same upper-left light (pixkit.FLIP): not the east
picture flipped. South is east turned about the diagonal and north is west turned (the diagonal rule: Tibia's own
four-legged looks are built so, pixel for pixel). Hand touch-ups per view are the FIX lists below.
Pictures hold a Tibia look beside ours and stay under .local/review/hl9/views/.
"""
from __future__ import annotations

import functools
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import pixkit as K  # noqa: E402
import hl9_finish as F  # noqa: E402
from pl4_finish import tidy  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "views"
LOOKS = OUT / "looks"
PICK = {k: (t, fn, lid) for k, t, fn, lid, _o in F.PICKS}
SMALL = ("fell_wether", "mesa_wyrmling")
FIX = {}                       # {(key, view): [(x, y, (r, g, b) or None), ...]} exact pixels set by hand after the build


def east(key):
    import studio
    return studio.compose(studio.Project(f"hl9_{key}"), "E", 0)


def west(key):
    K.FLIP = True
    try:
        p = PICK[key][1]()
        img = np.array(p.render("E"))
    finally:
        K.FLIP = False
    img, note = tidy(img, keep_spurs=key in F.KEEP_SPURS)
    ys, xs = np.nonzero(img[..., 3])
    dx = (1 - xs.min() if xs.min() < 1 else 0) or (62 - xs.max() if xs.max() > 62 else 0)
    dy = (1 - ys.min() if ys.min() < 1 else 0) or (62 - ys.max() if ys.max() > 62 else 0)
    if key in SMALL:                     # a small animal stands at the box's lower right in every view, on its own tile
        dx = 62 - xs.max() - (2 if key == "mesa_wyrmling" else 0)      # room for its tail's swing
    return np.roll(img, (dy, dx), (0, 1)), note


def views(key):
    e = east(key)
    w, note = west(key)
    v = {"E": e, "W": w}
    for d in "EW":
        for x, y, c in FIX.get((key, d), ()):
            v[d][y, x] = (0, 0, 0, 0) if c is None else (*c, 255)
    assert (v["E"] == east(key)).all(), "the approved east frame is never touched"
    v["S"], v["N"] = v["E"].transpose(1, 0, 2).copy(), v["W"].transpose(1, 0, 2).copy()
    for d in "SN":
        for x, y, c in FIX.get((key, d), ()):
            v[d][y, x] = (0, 0, 0, 0) if c is None else (*c, 255)
    return v, note


def build(key):
    import construct as C
    v, note = views(key)
    d = LOOKS / "art" / "output" / key / "frames"
    (d.parent).mkdir(parents=True, exist_ok=True)
    (d.parent / "meta.json").write_text('{"shift": [0, 0]}', encoding="utf-8")
    d.mkdir(parents=True, exist_ok=True)
    for k, a in v.items():
        Image.fromarray(a).save(d / f"{k}_0.png")
        ys, xs = np.nonzero(a[..., 3])
        print(f"{key} {k}: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}, {len(ys)} px")
    print(f"{key} W: {note}")
    t = C.tibia_look(PICK[key][2])
    Z = 4
    sh = Image.new("RGBA", (4 * (64 * Z + 10) + 10, 2 * (64 * Z + 64 + 30) + 10), (150, 150, 150, 255))
    dr = ImageDraw.Draw(sh)
    for r, (label, get) in enumerate(((f"{PICK[key][0]}: ours", lambda k: Image.fromarray(v[k])),
                                      (f"Tibia look {PICK[key][2]} (comparison only)", lambda k: Image.fromarray(t.frames[k][0])))):
        y = 6 + r * (64 * Z + 64 + 30)
        for i, k in enumerate("SENW"):
            x = 10 + i * (64 * Z + 10)
            dr.text((x, y), f"{label}, facing {dict(S='south', E='east', N='north', W='west')[k]}"
                    + (" (approved)" if r == 0 and k == "E" else ""), fill=(0, 0, 0))
            f = get(k)
            c = Image.new("RGBA", (64, 64))
            c.alpha_composite(f, (64 - f.width, 64 - f.height))
            sh.alpha_composite(c.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, y + 14))
            sh.alpha_composite(c, (x + 96, y + 18 + 64 * Z))
    sh.convert("RGB").save(OUT / f"{key}_four_views.png")
    print(OUT / f"{key}_four_views.png")


def check(key):
    import contextlib
    import io
    import construct as C
    C.ours_look = functools.partial(C.ours_look, root=LOOKS)
    lid = PICK[key][2]
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for name, argv in (("compare", ["compare", f"ours:{key}", f"tibia:{lid}"]),
                       ("legs", ["legs", f"ours:{key}", f"tibia:{lid}"]),
                       ("seams_W", ["seams", str(LOOKS / "art" / "output" / key / "frames" / "W_0.png"), "--against", str(LOOKS / "art" / "output" / key / "frames" / "E_0.png"), "--base", f"tibia:{lid}"]),
                       ("angle", ["angle", f"ours:{key}", f"tibia:{lid}"])):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                C.main(argv)
        except SystemExit as e:
            buf.write(f"\n(exit {e.code})\n")
        except Exception as e:                              # a check that cannot run says so; it is not skipped silently
            buf.write(f"\nCOULD NOT RUN: {type(e).__name__}: {e}\n")
        (OUT / "checks" / f"{key}_{name}.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"--- {name}: {OUT / 'checks' / (key + '_' + name + '.txt')} ({len(buf.getvalue().splitlines())} lines)")


if __name__ == "__main__":
    keys = [a for a in sys.argv[1:] if not a.startswith("--")] or ["crowned_aurochs"]
    for k in keys:
        build(k)
        if "--check" in sys.argv:
            check(k)
