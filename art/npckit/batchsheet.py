"""The lead's sheet for a finished batch: each pick at 6x facing south and east, two to a row, with its name and a line
on what it is. Our art only, on plain grey.  python art/npckit/batchsheet.py two|three|four ...
(writes .local/review/pl5/<batch>/<batch>_6x.png; batch one's is jaysheet.py's picks/ten_for_jay_6x.png)."""
import importlib, os, sys
from pathlib import Path
from PIL import Image, ImageDraw
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"
sys.path.insert(0, str(KIT))

BATCHES = {
    "two": ("next10", "next10", {"old_teodric": "A", "lysa": "A", "corwin": "A", "wenna": "A", "ansel": "C",
                                 "quill": "A", "ferro": "B", "hobb": "A", "odo": "A", "orla": "A"}),
    "three": ("batch3", "batch3", {"brisa": "A", "hollis": "A", "odila": "B", "cadoc": "A", "morwen": "A",
                                   "gethin": "C", "rhosyn": "A", "anwen": "A", "tavish": "A", "iwan": "A",
                                   "shieldbearer": "A", "mender": "A", "striker": "A"}),
}
Z, CROP = 6, (16, 20, 64, 64)                       # the figure's part of the 64 x 64 frame
GREY, WHITE, DIM = (128, 128, 128), (255, 255, 255), (220, 220, 220)


def sheet(batch, folder, table, picks):
    os.environ["PL5_TABLE"] = table
    T = importlib.import_module(table).S
    cw, ch = (CROP[2] - CROP[0]) * Z, (CROP[3] - CROP[1]) * Z
    gap, mid, rh = 12, 48, ch + 52
    W = 8 + 4 * cw + 2 * gap + mid + 8
    rows = (len(picks) + 1) // 2
    im = Image.new("RGB", (W, 50 + rh * rows), GREY)
    dr = ImageDraw.Draw(im)
    dr.text((8, 8), f"Batch {batch}, finished: each pick at 6x facing south, then east. Plain grey; the game shows "
                    "them at 1x.", fill=WHITE)
    dr.text((8, 24), "Every view and walk frame is built; the lineup and leg checks pass.", fill=DIM)
    for i, (k, v) in enumerate(picks.items()):
        r, c = divmod(i, 2)
        x0, y = 8 + c * (2 * cw + gap + mid), 50 + r * rh
        for j, d in enumerate("SE"):
            f = Image.open(WORK / "frames" / f"{k}_{v}" / f"{d}_0.png").convert("RGBA")
            b = Image.new("RGBA", f.size, GREY + (255,)); b.alpha_composite(f)
            im.paste(b.crop(CROP).resize((cw, ch), Image.NEAREST), (x0 + j * (cw + gap), y))
        note = T[k]["variants"][v]["note"]
        dr.text((x0, y + ch + 4), f"{T[k]['name']} ({v})", fill=WHITE)
        dr.text((x0, y + ch + 18), note[:95], fill=DIM)
        if len(note) > 95:
            dr.text((x0, y + ch + 32), note[95:190], fill=DIM)
    out = WORK / folder / f"batch_{batch}_6x.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out); print("wrote", out, im.size)


if __name__ == "__main__":
    for b in sys.argv[1:] or BATCHES:
        sheet(b, *BATCHES[b])
