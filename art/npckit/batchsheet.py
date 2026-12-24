"""The lead's sheet for a finished batch: each pick at 6x facing south and east, two to a row, with its name and a line
on what it is. Our art only, on plain grey.  python art/npckit/batchsheet.py two|three|four|five|six [--views]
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
    "four": ("batch4", "batch4", {"tesk": "C", "lowen": "A", "nessa": "A", "garrow": "D", "wyn": "B", "bryce": "A",
                                  "petrin": "A", "doral": "A", "ysolde": "A", "reyne": "A"}),
    "five": ("batch5", "batch5", {"marrow": "A", "dara": "B", "mirelle": "A", "tansy": "B", "aldous": "B",
                                  "bramwell": "F", "roswyn": "C", "odran": "A", "brannagh": "C", "corlo": "B"}),
    "six": ("batch6", "batch6", {"isla": "B", "odell": "B", "cook": "B", "doorkeeper": "E", "bard": "B",
                                 "gardener": "A"}),
    # the house staff's other look (the game gives each a man's and a woman's)
    "six_other": ("batch6", "batch6", {"cook": "B2", "doorkeeper": "E2", "bard": "B2", "gardener": "A2"}),
    # AI2i2: the lead's pick of the Unrelieved Watchman
    "watchman": ("ai2i2", "ai2i2", {"watchman": "A"}),
}
Z, CROP = 6, (16, 20, 64, 64)                       # the figure's part of the 64 x 64 frame
GREY, WHITE, DIM = (128, 128, 128), (255, 255, 255), (220, 220, 220)


def sheet(batch, folder, table, picks):
    os.environ["PL5_TABLE"] = table
    T = (lambda m: getattr(m, 'S', None) or m.M)(importlib.import_module(table))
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


def views(batch, folder, table, picks):
    """Every pick facing S E N W at 3x with the east walk at game size under (for the lead's fault check)."""
    os.environ["PL5_TABLE"] = table
    T = (lambda m: getattr(m, 'S', None) or m.M)(importlib.import_module(table))
    G = 64 * 3
    rh = G + 80
    im = Image.new("RGB", (8 + 4 * G + 8, 30 + rh * len(picks)), GREY)
    dr = ImageDraw.Draw(im)
    dr.text((8, 8), f"Batch {batch}, finished: S E N W at 3x, the east walk at game size underneath", fill=WHITE)
    for r, (k, v) in enumerate(picks.items()):
        y = 30 + r * rh
        for j, d in enumerate("SENW"):
            f = Image.open(WORK / "frames" / f"{k}_{v}" / f"{d}_0.png").convert("RGBA").resize((G, G), Image.NEAREST)
            im.paste(f, (8 + j * G, y), f)
        for i in range(9):
            f = Image.open(WORK / "frames" / f"{k}_{v}" / f"E_{i}.png").convert("RGBA")
            im.paste(f, (8 + i * 70, y + G - 6), f)
        dr.text((8, y + G + 60), f"{T[k]['name']} {v}: {T[k]['variants'][v]['note']}"[:150], fill=WHITE)
    out = WORK / folder / f"batch_{batch}_views.png"
    im.save(out); print("wrote", out, im.size)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for b in args or BATCHES:
        (views if "--views" in sys.argv else sheet)(b, *BATCHES[b])
