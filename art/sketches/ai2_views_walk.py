#!/usr/bin/env python3
"""AI2: the Unrelieved Watchman and the Walking Cairn, approved facing east (Jay, 2026-12-26), finished: the other
three views and the walk, from the same drawings (ai2_round.py: `watchman(view, step)`, `cairn(view, step)`).
East is the approved picture, untouched. West is the same drawing mirrored before it leans, so it leans as every
figure in the game does. South turns the face square to us; north is seen from behind, with no face.
The Watchman has no feet: he drifts, rising and sinking a pixel while the rags of his hem swing. The Cairn's two
foot stones step in turn and the stack rocks.

  python art/sketches/ai2_views_walk.py [watchman] [walking_cairn]   # -> .local/review/season2/<name>/frames
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
import ai2_round as R  # noqa: E402

FN = {"watchman": R.watchman, "walking_cairn": R.cairn}

for name in sys.argv[1:] or FN:
    out = R.OUT / name / "frames"
    out.mkdir(parents=True, exist_ok=True)
    for v in "ESWN":
        for k in range(9):
            Image.fromarray(FN[name](v, k)).save(out / f"{v}_{k}.png")
    print(out)
