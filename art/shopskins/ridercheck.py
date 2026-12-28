#!/usr/bin/env python3
"""A shop mount's one east picture with a rider on it, as the client would draw them, beside Tibia's horse with the
same rider (the mount stage's own placement, art/workbench/stage.py). The picture holds Tibia's sprites and stays
under .local/review/shopmounts/.

  python art/shopskins/ridercheck.py <name under art/shopskins/out> <shift x> <shift y>
"""
import contextlib
import io
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))


def main(name, sx, sy):
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        import stage as S
        rider = S.load_rider("tibia:131")
        horse = C.tibia_look(438)
        ground = S.ground_tile("grass")
    ours = np.array(Image.open(ROOT / "art" / "shopskins" / "out" / name / "frames" / "E_0_0.png").convert("RGBA"))
    look = types.SimpleNamespace(frames={d: [ours] for d in "ESWN"}, shift=(sx, sy), n_walk=8)
    a = S.compose(look, rider, "E", 0, ground, (sx, sy))
    b = S.compose(horse, rider, "E", 0, ground, horse.shift)
    Z = 3
    out = Image.new("RGB", ((a.width + b.width) * Z + 30, max(a.height, b.height) * Z + 30), (128, 128, 128))
    ImageDraw.Draw(out).text((8, 4), f"{name} with a rider (mount shift {sx}, {sy}); Tibia's horse with the same rider. 3x.", fill=(255, 255, 255))
    out.paste(a.convert("RGB").resize((a.width * Z, a.height * Z), Image.NEAREST), (8, 22))
    out.paste(b.convert("RGB").resize((b.width * Z, b.height * Z), Image.NEAREST), (16 + a.width * Z, 22))
    d = ROOT / ".local" / "review" / "shopmounts" / name
    d.mkdir(parents=True, exist_ok=True)
    out.save(d / "rider.png")
    op = ours[..., 3] > 0
    ys, xs = np.nonzero(op)
    print(f"{name}: with a rider at mount shift ({sx}, {sy}); Tibia's horse shift {tuple(horse.shift)}; ours stands {xs.max() - xs.min() + 1} wide, {ys.max() - ys.min() + 1} tall; wrote {d / 'rider.png'}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
