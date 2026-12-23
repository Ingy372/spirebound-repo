"""The five human monsters, round 2 on the kit: standing in all four directions at 3x (game size under), beside the
Tibia look each wears today and our approved Watchguard, at 2x. Plain grey; Tibia pixels, so it stays under .local."""
import os, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw
os.environ["PL5_TABLE"] = "monsters"
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
sys.path.insert(0, str(KIT))
import sketches3_frames as F
import monsters
Z, GREY, WHITE, DIM = 3, (128, 128, 128), (255, 255, 255), (215, 215, 215)
G = 64 * Z
rows = list(monsters.M.items())
rh = G + 90
W = 8 + 2 * (2 * 128 + 12) + 4 * G + 10
im = Image.new("RGB", (W, 30 + len(rows) * rh), GREY)
dr = ImageDraw.Draw(im)
dr.text((8, 6), "The five human monsters, round 2: standing S E N W at 3x with game size under; at 2x on the left the Tibia look today, then our Watchguard", fill=WHITE)
for r, (key, mon) in enumerate(rows):
    y = 30 + r * rh
    x = 8
    for lab, src in ((f"today: Tibia {mon['tibia']}", f"tibia:{mon['tibia']}"), ("ours, approved: Watchguard", "ours:watchguard")):
        for j, d in enumerate("SE"):
            f = F.frame(src, d).resize((128, 128), Image.NEAREST)
            im.paste(f, (x + j * 128, y + 30), f)
        dr.text((x, y + 162), lab, fill=DIM)
        x += 2 * 128 + 12
    for j, d in enumerate("SENW"):
        f = F.frame(f"{key}_A", d)
        big = f.resize((G, G), Image.NEAREST)
        im.paste(big, (x + j * G, y), big)
        im.paste(f, (x + j * G + 64, y + G - 4), f)
    note = mon["variants"]["A"]["note"]
    dr.text((x, y + G + 62), (mon["name"] + ": " + note)[:150], fill=WHITE)
out = WORK / "monsters" / "five_monsters_round2.png"
im.save(out)
print("wrote", out, im.size)
