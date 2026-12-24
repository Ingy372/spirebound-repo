"""Batch three as picked (the lead took these, 2026-12-23), each in S E N W at 3x with the east walk at game size, on
plain grey; our art only (writes .local/review/pl5/batch3/batch3_picks.png)."""
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw
os.environ["PL5_TABLE"] = "batch3"
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"
sys.path.insert(0, str(KIT))
import batch3 as next10
# picked so that no lineup look-alike pair is kept together and nothing clashes with batches one and two
PICKS = {"brisa": "A", "hollis": "A", "odila": "B", "cadoc": "A", "morwen": "A", "gethin": "C", "rhosyn": "A",
         "anwen": "A", "tavish": "A", "iwan": "A", "shieldbearer": "A", "mender": "A", "striker": "A"}
WHY = {k: "" for k in PICKS}
G = 64 * 3
rh = G + 96
W = 8 + 4 * G + 8
im = Image.new("RGB", (W, 30 + rh * len(PICKS)), (128, 128, 128))
dr = ImageDraw.Draw(im)
dr.text((8, 8), "Batch three, picked: S E N W at 3x, the east walk at game size underneath, on the fixed kit", fill=(255, 255, 255))
for r, (k, v) in enumerate(PICKS.items()):
    y = 30 + r * rh
    tag = f"{k}_{v}"
    for j, d in enumerate("SENW"):
        f = Image.open(WORK / "frames" / tag / f"{d}_0.png").convert("RGBA").resize((G, G), Image.NEAREST)
        im.paste(f, (8 + j * G, y), f)
    for i in range(9):
        f = Image.open(WORK / "frames" / tag / f"E_{i}.png").convert("RGBA")
        im.paste(f, (8 + i * 70, y + G - 6), f)
    dr.text((8, y + G + 60), f"{next10.S[k]['name']} {v}: {next10.S[k]['variants'][v]['note']}"[:150], fill=(255, 255, 255))
    dr.text((8, y + G + 74), "why: " + WHY[k], fill=(220, 220, 220))
out = WORK / "batch3" / "batch3_picks.png"
im.save(out); print("wrote", out, im.size)
