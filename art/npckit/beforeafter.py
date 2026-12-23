"""The ten as Jay sent them back (crops of picks/ten_npcs_for_jay.png) beside the same ten on the fixed kit, S E N W at 3x."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
sys.path.insert(0, str(KIT))
import sketches3_frames as F, sketches, legcheck as LC
TAGS = ["ketta_C", "hesta_A", "tamsin_B", "roan_A", "osric_C", "rhen_B", "halsey_B", "gimble_A", "nell_A", "maren_B"]
old = Image.open(WORK / "picks" / "ten_npcs_for_jay.png").convert("RGB")
G, rh = 192, 236
W = 8 + 4 * G + 24 + 4 * G + 8
im = Image.new("RGB", (W, 40 + rh * len(TAGS)), (128, 128, 128))
dr = ImageDraw.Draw(im)
dr.text((8, 6), "Left: as Jay sent them back.  Right: the fixed kit (straight legs, slim calves, no mouths, aprons with straps, ties and folds, Rhen's horn).", fill=(255, 255, 255))
dr.text((8, 20), "S E N W standing at 3x on plain grey.", fill=(215, 215, 215))
_, fails = LC.check(TAGS)
for r, t in enumerate(TAGS):
    y = 40 + r * rh
    im.paste(old.crop((536, 30 + 302 * r, 536 + 4 * G, 30 + 302 * r + G)), (8, y))
    x = 8 + 4 * G + 24
    for j, d in enumerate("SENW"):
        f = F.frame(t, d).resize((G, G), Image.NEAREST)
        im.paste(f, (x + j * G, y), f)
    k, v = t.rsplit("_", 1)
    ok = not [f for f in fails if f.startswith(t)]
    dr.text((8, y + G + 6), f"{sketches.S[k]['name']} {v}", fill=(255, 255, 255))
    dr.text((x, y + G + 6), "leg check PASS" if ok else "leg check FAIL", fill=(170, 255, 170) if ok else (255, 150, 150))
out = WORK / "picks" / "ten_before_after.png"
im.save(out); print("wrote", out, im.size)
