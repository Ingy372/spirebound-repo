#!/usr/bin/env python3
"""Run the camera check and the leg count on the HL9 creature sketches (CLAUDE.md: no creature goes to the lead
without them). Sketches are not sprites in art/output, so each is written to a scratch folder laid out like one
(.local/review/hl9/fable/looks/) and the tools are pointed at it. A sketch has only south and east; west and north are
filled with the east mirrored and turned so the tools run, and only the east and south lines are to be read.

  python art/sketches/hl9_check.py [creature ...]     # text -> .local/review/hl9/fable/checks/<creature>.txt
"""
from __future__ import annotations

import contextlib
import functools
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import construct as C  # noqa: E402
import camera as CAM  # noqa: E402
import hl9_pix as X  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "fable"
LOOKS = OUT / "looks"
SETUP = {"aurochs": ("hl9_mammoth", "crowned_aurochs", 199), "wether": ("hl9_sheep", "fell_wether", 14),
         "wyrmling": ("hl9_hatchling_winged", "mesa_wyrmling", 271), "sunscale": ("hl9_wyvern_winged", "sunscale", 239)}


def export(name, letter):
    p = X.CREATURES[name][letter]()
    e = np.array(p.render("E"))
    w = e[:, ::-1]
    frames = {"E": e, "S": e.transpose(1, 0, 2), "W": w, "N": w.transpose(1, 0, 2)}
    key = f"hl9_{name}_{letter}"
    d = LOOKS / "art" / "output" / key / "frames"
    d.mkdir(parents=True, exist_ok=True)
    for v, a in frames.items():
        Image.fromarray(np.ascontiguousarray(a)).save(d / f"{v}_0.png")
    (d.parent / "meta.json").write_text('{"shift": [0, 0]}', encoding="utf-8")
    return key


def run(fn, argv):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            fn(argv)
    except SystemExit as e:
        buf.write(f"\n(exit: {e})\n")
    except Exception as e:                                  # a tool that cannot read a sketch must not stop the rest
        buf.write(f"\n(tool error: {type(e).__name__}: {e})\n")
    return buf.getvalue()


def main():
    C.ours_look = functools.partial(C.ours_look.__wrapped__ if hasattr(C.ours_look, "__wrapped__") else C.ours_look, root=LOOKS)
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for name in (sys.argv[1:] or list(SETUP)):
        cam, body, tib = SETUP[name]
        text = []
        for letter in sorted(X.CREATURES[name]):
            key = export(name, letter)
            text.append(f"================ {name} {letter}\n--- camera check ({cam}, body {body})\n")
            text.append(run(CAM.main, ["check", f"ours:{key}", "--camera", cam, "--body", body]))
            text.append(f"--- leg count against tibia:{tib}\n")
            text.append(run(C.main, ["legs", f"ours:{key}", f"tibia:{tib}", "--out-dir", str(OUT / "checks" / f"legs_{key}")]))
        (OUT / "checks" / f"{name}.txt").write_text("".join(text), encoding="utf-8")
        print(f"wrote {OUT / 'checks' / (name + '.txt')}")


if __name__ == "__main__":
    main()
