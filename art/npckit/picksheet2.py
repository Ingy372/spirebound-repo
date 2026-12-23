"""The ten picked NPCs after the kit fixes (legs, mouths, aprons, Rhen's horn): S E N W standing at 3x, the east walk at
game size, Tibia's citizen look at 2x, and each figure's leg numbers from legcheck.py; a top band shows the legs
before and after beside Tibia 128 and 136. Plain grey; Tibia pixels, so it stays under .local."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
sys.path.insert(0, str(KIT))
import sketches3_frames as F
import sketches
import legcheck as LC
PICKS = {"ketta_C": 136, "hesta_A": 136, "tamsin_B": 136, "roan_A": 128, "osric_C": 128, "rhen_B": 128,
         "halsey_B": 128, "gimble_A": 128, "nell_A": 136, "maren_B": 136}
Z, GREY, WHITE, DIM, RED = 3, (128, 128, 128), (255, 255, 255), (215, 215, 215), (255, 150, 150)
G = 64 * Z
rh = G + 96
W = max(8 + 2 * 128 + 12 + 4 * G + 330, 8 + 6 * 266 + 10)
top = 420
im = Image.new("RGB", (W, 30 + top + len(PICKS) * rh), GREY)
dr = ImageDraw.Draw(im)
dr.text((8, 6), "The ten picked NPCs after the kit fixes: legs straightened and slimmed, no mouths, real aprons, Rhen's horn; "
        "S E N W at 3x, east walk at game size, Tibia's citizen at 2x", fill=WHITE)
# top band: the legs, Tibia / before / after, south and east at 3x, with numbers
y = 30
for k, (lab, src) in enumerate((("Tibia 128", "tibia:128"), ("Tibia 136", "tibia:136"), ("before: Roan A", "old_roan_A"),
                                ("after: Roan A", "roan_A"), ("before: Rhen B", "old_rhen_B"), ("after: Rhen B", "rhen_B"))):
    x = 8 + k * 2 * 128 + k * 10
    for j, d in enumerate("SE"):
        f = F.frame(src, d) if src.startswith("tibia") else Image.open(WORK / "frames" / src / f"{d}_0.png").convert("RGBA")
        b = f.resize((128, 128), Image.NEAREST)
        im.paste(b, (x + j * 128, y), b)
    dr.text((x, y + 132), lab, fill=WHITE)
res = LC.study(["tibia:128", "tibia:136", "old_roan_A", "roan_A", "old_rhen_B", "rhen_B"])
for i, line in enumerate(LC.table(res).splitlines()):
    dr.text((8, y + 150 + 10 * i), line, fill=DIM)
for i, tg in enumerate(("old_roan_A", "roan_A", "old_rhen_B", "rhen_B")):
    mo = LC.model_legs(tg)
    if mo:
        dr.text((560, y + 160 + 14 * i), f"{tg:11s} model: knees bent {mo['knee_bend_deg']['l']:.0f} and {mo['knee_bend_deg']['r']:.0f} degrees; "
                f"thigh {mo['thigh_r']}, shin {mo['shin_r']}, boot cuff {mo['boot_cuff_r']}", fill=WHITE)
dr.text((560, y + 230), "Tibia's legs are measured through its colour template; its two legs touch, so only the pair is given.", fill=DIM)
dr.text((560, y + 242), "Ours: one leg and the pair, from the part map of each render. A thigh under an apron or coat hem reads narrow.", fill=DIM)
_, fails = LC.check(list(PICKS))
y0 = 30 + top
for r, (tag, cit) in enumerate(PICKS.items()):
    y = y0 + r * rh
    x = 8
    for j, d in enumerate("SE"):
        f = F.frame(f"tibia:{cit}", d).resize((128, 128), Image.NEAREST)
        im.paste(f, (x + j * 128, y + 30), f)
    dr.text((x, y + 162), f"Tibia citizen {cit}", fill=DIM)
    x += 2 * 128 + 12
    for j, d in enumerate("SENW"):
        f = F.frame(tag, d)
        big = f.resize((G, G), Image.NEAREST)
        im.paste(big, (x + j * G, y), big)
    for k in range(9):
        f = Image.open(WORK / "frames" / tag / f"E_{k}.png").convert("RGBA")
        im.paste(f, (x + k * 70, y + G - 8), f)
    key, v = tag.rsplit("_", 1)
    dr.text((x, y + G + 58), f"{sketches.S[key]['name']} {v}: {sketches.S[key]['variants'][v]['note']}"[:150], fill=WHITE)
    tx = x + 4 * G + 8
    per = LC.study([tag])[tag]
    dr.text((tx, y + 10), "legs (one leg): length thigh calf boot knee", fill=DIM)
    for i, d in enumerate("SENW"):
        q = per[d]
        t = "hidden" if q is None else f"{d}: {q['length']:3d} {q['thigh']:4.1f} {q['calf']:4.1f} {q['boot']:4.1f}  {q['bend_max']:3.1f}"
        dr.text((tx, y + 26 + 12 * i), t, fill=WHITE)
    mo = LC.model_legs(tag)
    if mo:
        dr.text((tx, y + 76), f"model: knees {mo['knee_bend_deg']['l']:.0f} / {mo['knee_bend_deg']['r']:.0f} deg, thigh>shin>boot", fill=WHITE)
    mine = [f for f in fails if f.startswith(tag + " ") or f.startswith(tag + ":")]
    for i, f in enumerate(mine[:4]):
        dr.text((tx, y + 92 + 12 * i), f[len(tag) + 1:][:52], fill=RED)
    if not mine:
        dr.text((tx, y + 92), "leg check: PASS", fill=(170, 255, 170))
out = WORK / "picks" / "ten_picks_kit_fixed.png"
im.save(out)
print("wrote", out, im.size)
