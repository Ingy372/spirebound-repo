"""Jay's sheet: each of the ten NPCs at 6x facing south and east, the look he sent back beside the new one, with a
line on what changed. Our art only, on plain grey (writes .local/review/pl5/picks/ten_for_jay_6x.png)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"
sys.path.insert(0, str(KIT))
import sketches
BASE = "legs straightened and slimmed (no more bent knees or big calves), no mouth"
WHAT = {
    "ketta_C": BASE,
    "hesta_A": BASE + "; a tan leather apron over a grey shirt and dark slate trousers, on two neck straps, tied in at the waist, ending above the knee",
    "tamsin_B": BASE + "; apron straps and ties in dark leather so they show, hem above the knee",
    "roan_A": BASE + "; a russet apron over the white shirt, on straps, tied at the waist, hem above the knee",
    "osric_C": BASE + "; his legs in the north and west views fixed the same way; apron straps that show",
    "rhen_B": BASE + "; a curved ox horn hung at his hip on its strap, bell down, instead of the triangle",
    "halsey_B": BASE, "gimble_A": BASE, "nell_A": "no mouth (her legs are under the skirt)", "maren_B": BASE,
}
Z, CROP = 6, (16, 20, 64, 64)                       # the figure's part of the 64 x 64 frame
cw, ch = (CROP[2] - CROP[0]) * Z, (CROP[3] - CROP[1]) * Z
old = Image.open(WORK / "picks" / "ten_npcs_for_jay.png").convert("RGBA")
GREY, WHITE, DIM = (128, 128, 128), (255, 255, 255), (220, 220, 220)
gap, rh = 16, ch + 44
W = 8 + 4 * cw + 3 * gap + 40
im = Image.new("RGB", (W, 50 + rh * len(WHAT)), GREY)
dr = ImageDraw.Draw(im)
dr.text((8, 8), "The ten NPCs again, at 6x. Left pair: the look you sent back (south, east). Right pair: the new look.", fill=WHITE)
dr.text((8, 24), "Plain grey; the game shows them at 1x.", fill=DIM)
for r, (tag, what) in enumerate(WHAT.items()):
    y = 50 + r * rh
    k, v = tag.rsplit("_", 1)
    for j, d in enumerate("SE"):
        # the sent-back sheet drew each standing view at 3x: take it back to 1x, then up to 6x
        o = old.crop((536 + j * 192, 30 + 302 * r, 536 + (j + 1) * 192, 30 + 302 * r + 192)).resize((64, 64), Image.NEAREST)
        n = Image.open(WORK / "frames" / tag / f"{d}_0.png").convert("RGBA")
        for col, f in ((j, o), (2 + j, n)):
            x = 8 + col * (cw + gap) + (40 if col >= 2 else 0)
            b = Image.new("RGBA", f.size, GREY + (255,)); b.alpha_composite(f)
            im.paste(b.crop(CROP).resize((cw, ch), Image.NEAREST), (x, y))
    dr.line([(8 + 2 * (cw + gap) + 12, y), (8 + 2 * (cw + gap) + 12, y + ch)], fill=DIM, width=2)
    dr.text((8, y + ch + 6), f"{sketches.S[k]['name']}: {what}", fill=WHITE)
out = WORK / "picks" / "ten_for_jay_6x.png"
im.save(out); print("wrote", out, im.size)
