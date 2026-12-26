#!/usr/bin/env python3
"""The page sheet for a finished creature: game size first, then twice game size, then every walk frame, and looping GIFs.

  python art/workbench/walksheet.py <frames dir> <out dir> --title "Fell Wether" [--ms 110] [--beside name=picture.png ...]

Jay judges at game size ("could i see this again game sized?", 2026-12-24), so that row is always first, with a player
beside the creature for scale. <frames dir> holds <N|E|S|W>_<0..n>.png, 0 standing, the rest the walk; a creature with
only standing frames gets a sheet without the walk rows. Writes sheet.png, walk_1x.gif and walk_2x.gif (the four
directions side by side, plain grey). Pictures with Tibia looks in them stay under .local/.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
GREY, LINE, DARK = (128, 128, 128, 255), (116, 116, 116, 255), (50, 50, 54, 255)
VIEWS = "NESW"
PLAYER = ROOT / "art" / "output" / "vanguard" / "frames" / "E_0.png"


def cell(im, z, grid=True):
    """One frame on plain grey with the game's 32 px squares marked, standing at the box's lower right as in the client."""
    c = Image.new("RGBA", (64, 64), GREY)
    if grid:
        d = ImageDraw.Draw(c)
        d.line([(32, 0), (32, 63)], fill=LINE)
        d.line([(0, 32), (63, 32)], fill=LINE)
    im = im.convert("RGBA")
    c.alpha_composite(im, (64 - im.width, 64 - im.height))
    return c.resize((64 * z, 64 * z), Image.Resampling.NEAREST)


def load(d):
    fr = {}
    for v in VIEWS:
        fr[v] = [Image.open(p) for p in sorted(Path(d).glob(f"{v}_*.png"), key=lambda p: int(p.stem.split("_")[1]))]
        if not fr[v]:
            raise SystemExit(f"no frames facing {v} in {d}")
    n = {len(f) for f in fr.values()}
    if len(n) != 1:
        raise SystemExit(f"the four views have different numbers of frames: {sorted(n)}")
    return fr


def sheet(fr, title, beside, path):
    try:
        big, small = ImageFont.truetype("arial.ttf", 18), ImageFont.truetype("arial.ttf", 13)
    except OSError:
        big = small = ImageFont.load_default()
    n = len(fr["E"])
    rows = 4 if n > 1 else 0
    im = Image.new("RGBA", (max(20 + 9 * 148, 640), 300 + rows * 150), DARK)
    d = ImageDraw.Draw(im)
    d.text((20, 10), f"{title} at game size (as on your screen): north, east, south, west", fill="white", font=big)
    for i, v in enumerate(VIEWS):
        im.alpha_composite(cell(fr[v][0], 1), (20 + i * 74, 40))
    x = 20 + 4 * 74 + 20
    for name, pic in beside:
        im.alpha_composite(cell(pic, 1), (x, 40))
        d.text((x, 108), name, fill=(220, 220, 220), font=small)
        x += 110
    d.text((20, 130), "twice game size", fill=(220, 220, 220), font=small)
    for i, v in enumerate(VIEWS):
        im.alpha_composite(cell(fr[v][0], 2), (20 + i * 140, 150))
    for j, v in enumerate(VIEWS if rows else ""):
        y = 298 + j * 150
        d.text((20, y - 16), f"walk {v} at twice game size: standing, then frames 1 to {n - 1}", fill=(220, 220, 220), font=small)
        for k, f in enumerate(fr[v]):
            im.alpha_composite(cell(f, 2), (20 + k * 148, y))
    im.convert("RGB").save(path)


def gif(fr, z, ms, path):
    out = []
    for k in range(1, len(fr["E"])):
        gap = 16 * z                                                  # plain grey between directions: a neighbour's hoof
        c = Image.new("RGBA", (4 * 64 * z + 5 * gap, 64 * z + 2 * gap), GREY)   # at a cell's edge read as a second animal
        for i, v in enumerate(VIEWS):
            c.alpha_composite(cell(fr[v][k], z, grid=False), (gap + i * (64 * z + gap), gap))
        out.append(c.convert("RGB").quantize(255, dither=Image.Dither.NONE))
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=1)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("frames")
    a.add_argument("out")
    a.add_argument("--title", required=True)
    a.add_argument("--ms", type=int, default=110)
    a.add_argument("--beside", action="append", default=[], help="name=picture (repeat); a player is always shown")
    o = a.parse_args(argv)
    fr, out = load(o.frames), Path(o.out)
    out.mkdir(parents=True, exist_ok=True)
    beside = [("a player", Image.open(PLAYER))] + [(b.split("=", 1)[0], Image.open(b.split("=", 1)[1])) for b in o.beside]
    sheet(fr, o.title, beside, out / "sheet.png")
    if len(fr["E"]) > 1:
        for z in (1, 2):
            gif(fr, z, o.ms, out / f"walk_{z}x.gif")
    print(out / "sheet.png")


if __name__ == "__main__":
    main()
