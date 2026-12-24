"""Overview of a sketch batch: python art/npckit/overview.py batch4|batch5|batch6. Three rough looks each, south and east at 2x with game size under, beside the
Tibia look each wears today. Plain grey; Tibia pixels, so it stays under .local."""
import importlib, os, sys
from pathlib import Path
from PIL import Image, ImageDraw
TABLE = sys.argv[1]
os.environ["PL5_TABLE"] = TABLE
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
sys.path.insert(0, str(KIT))
import sketches3_frames as F
_m = importlib.import_module(TABLE)
next10 = type("T", (), {"S": getattr(_m, "S", None) or _m.M})
TITLES = {"batch4": "PL5 batch four: the last seven of Highrest, Taskmaster Doral, Pedlar Ysolde and Quartermaster Reyne",
          "batch5": "PL5 batch five: the fence, the coachwoman, the manor and mansion staff, two of the waiting quarter's keepers",
          "batch6": "PL5 batch six: the last two keepers and the four hired house staff",
          "ai2i2": "AI2i2: the Unrelieved Watchman, the one once-a-season monster on two legs"}
Z, GREY, WHITE, DIM = 2, (128, 128, 128), (255, 255, 255), (215, 215, 215)
G = 64 * Z
rows = list(next10.S.items())
rh = G + 76
colw = 2 * G + 14
NC = max(len(n["variants"]) for _, n in rows)
W = 150 + 2 * G + 14 + NC * colw
im = Image.new("RGB", (W, 40 + len(rows) * rh), GREY)
dr = ImageDraw.Draw(im)
dr.text((8, 6), TITLES[TABLE] + ", three rough looks each (south and east at 2x, game size under), beside today's Tibia look", fill=WHITE)
for c, L in enumerate("ABCDEFG"[:NC]):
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
    for c, L in enumerate(npc["variants"]):
        for j, d in enumerate("SE"):
            f = F.frame(f"{key}_{L}", d)
            im.paste(f.resize((G, G), Image.NEAREST), (x + j * G, y), f.resize((G, G), Image.NEAREST))
            im.paste(f, (x + j * G + 32, y + G - 6), f)
        nt = npc["variants"][L]["note"]
        dr.text((x, y + G + 48), nt[:46], fill=DIM)
        dr.text((x, y + G + 60), nt[46:92], fill=DIM)
        x += colw
out = WORK / TABLE / f"{TABLE}_overview.png"
out.parent.mkdir(exist_ok=True)
im.save(out)
print("wrote", out, im.size)
