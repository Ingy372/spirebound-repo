"""study.py <name> <regex or ids,comma> [--max N] [--ours path ...]: Tibia's own items laid out at game size and four
times, with each one's size, number of colours and outline tone, for studying their manner beside ours. Pictures go to
.local/review/sh4_study/ on this PC only: nothing here is committed and no pixel is taken."""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from spriteview import Sprites, load_items  # noqa: E402

a = sys.argv[1:]
name, what = a[0], a[1]
mx = int(a[a.index("--max") + 1]) if "--max" in a else 16
ours = a[a.index("--ours") + 1:] if "--ours" in a else []
items, spr = load_items(), Sprites()
if re.fullmatch(r"[\d,]+", what):
    ids = [int(v) for v in what.split(",")]
else:
    rx = re.compile(what, re.I)
    ids = [i for i, it in sorted(items.items()) if rx.search(it.get("name") or "") and it["sprites"]][:mx]
pics = []
for p in ours:
    pics.append(("ours " + Path(p).stem, Image.open(p).convert("RGBA")))
for i in ids:
    it = items.get(i)
    if it and it["sprites"]:
        pics.append((f"{i} {it['name']}", spr.get(it["sprites"][0]).convert("RGBA")))
Z = 4
W = sum(max(p.width * Z, 70) + 8 for _, p in pics) + 8
H = max(p.height for _, p in pics) * (Z + 1) + 60
im = Image.new("RGBA", (W, H), (128, 128, 128, 255))
d = ImageDraw.Draw(im)
x = 8
for label, p in pics:
    arr = np.array(p)
    solid = arr[..., 3] > 0
    cols = {tuple(c) for c in arr[solid][:, :3]}
    ys, xs = np.nonzero(solid)
    edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
    lum = arr[edge][:, :3].mean() if edge.any() else 0
    print(f"{label}: {xs.max() - xs.min() + 1} x {ys.max() - ys.min() + 1} px, {len(cols)} colours, outline brightness {lum:.0f}, inside {arr[solid & ~edge][:, :3].mean() if (solid & ~edge).any() else 0:.0f}")
    im.alpha_composite(p.resize((p.width * Z, p.height * Z), Image.NEAREST), (x, 20))
    im.alpha_composite(p, (x, 24 + p.height * Z))
    d.text((x, 4), label[:14], fill=(255, 255, 255, 255))
    x += max(p.width * Z, 70) + 8
out = ROOT / ".local" / "review" / "sh4_study"
out.mkdir(parents=True, exist_ok=True)
im.save(out / f"{name}.png")
print(out / f"{name}.png", im.size)
