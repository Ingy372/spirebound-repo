#!/usr/bin/env python3
"""Run the construction study on PL4's standing east frames, each against the Tibia look it wears today and our
approved figure of the same family. Only one frame exists, so it is written to a scratch folder laid out like a sprite
(.local/review/pl4/finish/looks/), the other three directions filled with the same frame so the tool runs: read the
EAST lines only.   python art/sketches/pl4_check.py [name ...]   -> .local/review/pl4/finish/checks/<name>.txt
"""
from __future__ import annotations

import contextlib
import functools
import io
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import construct as C  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "finish"
LOOKS = OUT / "looks"
REF = {"vault_warden": 131, "teodric": 134, "ironpurse": 129, "drowned_warden": 131, "ember_sprite": 49, "iron_shade": 129,
       "keep_warden": 131, "deep_sentinel": 131}


def main():
    names = sys.argv[1:] or list(REF)
    C.ours_look = functools.partial(C.ours_look, root=LOOKS)
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for n in names:
        d = LOOKS / "art" / "output" / f"pl4_{n}" / "frames"
        d.mkdir(parents=True, exist_ok=True)
        im = Image.open(OUT / f"{n}_E.png")
        for v in "ESWN":
            im.save(d / f"{v}_0.png")
        (d.parent / "meta.json").write_text('{"shift": [0, 0]}', encoding="utf-8")
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                C.main(["compare", f"ours:pl4_{n}", f"tibia:{REF[n]}", "--out-dir", str(OUT / "checks")])
        except SystemExit as e:
            buf.write(f"\n(exit: {e})\n")
        except Exception as e:
            buf.write(f"\n(tool error: {type(e).__name__}: {e})\n")
        (OUT / "checks" / f"{n}.txt").write_text(buf.getvalue(), encoding="utf-8")
        east = [l for l in buf.getvalue().splitlines() if "facing E" in l or "tool error" in l or "exit" in l]
        print(f"===== {n} (against Tibia {REF[n]})")
        print("\n".join(l[:230] for l in east[:9]))


if __name__ == "__main__":
    main()
