"""The next ten NPCs as picked (lead's call, 2026-12-23), each in S E N W at 3x with the east walk at game size, on
plain grey; our art only (writes .local/review/pl5/next10/next_ten_picks.png)."""
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw
os.environ["PL5_TABLE"] = "next10"
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"
sys.path.insert(0, str(KIT))
import next10
# picked so that no two lineup look-alikes are both kept: Quill B (~ Osric C), Old Teodric B (~ Maren B), Lysa A with
# Ansel A, and Ansel C with Ferro C cannot all stand
PICKS = {"old_teodric": "A", "lysa": "A", "corwin": "A", "wenna": "A", "ansel": "C", "quill": "A", "ferro": "B",
         "hobb": "A", "odo": "A", "orla": "A"}
WHY = {
    "old_teodric": "the storyteller's long coat reads as an old man at once",
    "lysa": "the full basket of flowers is the clearest job of the three",
    "corwin": "a lute is the minstrel; the hood and the mug read as anyone",
    "wenna": "the tray of loaves says baker from across the square",
    "ansel": "the gold-trimmed mantle reads as money; his clerk look was too like Lysa's outline",
    "quill": "the bright bolt of cloth; his bench look was Osric's outline",
    "ferro": "the coach lantern at night; his driver look was Roan C's outline and his jacket Ansel C's",
    "hobb": "a satchel of letters at the hip, not another load on the back (Gimble carries the crate)",
    "odo": "the long lighting pole is the lamplighter",
    "orla": "a plank on the shoulder reads as a builder; the rod read as a staff",
}
G = 64 * 3
rh = G + 96
W = 8 + 4 * G + 8
im = Image.new("RGB", (W, 30 + rh * len(PICKS)), (128, 128, 128))
dr = ImageDraw.Draw(im)
dr.text((8, 8), "The next ten NPCs, picked: S E N W at 3x, the east walk at game size underneath, on the fixed kit", fill=(255, 255, 255))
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
out = WORK / "next10" / "next_ten_picks.png"
im.save(out); print("wrote", out, im.size)
