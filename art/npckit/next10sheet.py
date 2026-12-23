"""Overview of the next ten NPCs' three rough looks (round 6), south and east at 2x with game size under, beside the
Tibia look each wears today. Plain grey; Tibia pixels, so it stays under .local."""
import os, sys
from pathlib import Path
from PIL import Image, ImageDraw
os.environ["PL5_TABLE"] = "next10"
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
sys.path.insert(0, str(KIT))
import sketches3_frames as F
import next10
Z, GREY, WHITE, DIM = 2, (128, 128, 128), (255, 255, 255), (215, 215, 215)
G = 64 * Z
rows = list(next10.S.items())
rh = G + 64
colw = 2 * G + 14
W = 150 + 2 * G + 14 + 3 * colw
im = Image.new("RGB", (W, 40 + len(rows) * rh), GREY)
dr = ImageDraw.Draw(im)
dr.text((8, 6), "PL5 round 7: the next ten NPCs on the fixed kit, three rough looks each (south and east at 2x, game size under), beside today's Tibia look", fill=WHITE)
for c, L in enumerate("ABC"):
    dr.text((150 + 2 * G + 14 + c * colw, 24), L, fill=WHITE)
for r, (key, npc) in enumerate(rows):
    y = 40 + r * rh
    dr.text((8, y + 30), npc["name"], fill=WHITE)
    for k, line in enumerate([npc["job"][i:i + 22] for i in range(0, min(len(npc["job"]), 88), 22)]):
        dr.text((8, y + 44 + 12 * k), line, fill=DIM)
    x = 150
    for j, d in enumerate("SE"):
        f = F.frame(f"tibia:{npc['tibia']}", d).resize((G, G), Image.NEAREST)
        im.paste(f, (x + j * G, y), f)
    dr.text((x, y + G + 4), f"today: Tibia {npc['tibia']}", fill=DIM)
    x += 2 * G + 14
    for c, L in enumerate("ABC"):
        for j, d in enumerate("SE"):
            f = F.frame(f"{key}_{L}", d)
            im.paste(f.resize((G, G), Image.NEAREST), (x + j * G, y), f.resize((G, G), Image.NEAREST))
            im.paste(f, (x + j * G + 32, y + G - 6), f)
        dr.text((x, y + G + 50), npc["variants"][L]["note"][:44], fill=DIM)
        x += colw
out = WORK / "next10" / "next_ten_overview.png"
out.parent.mkdir(exist_ok=True)
im.save(out)
print("wrote", out, im.size)
