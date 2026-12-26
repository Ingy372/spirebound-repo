#!/usr/bin/env python3
"""Puts the real art of every APPROVED shop piece where the shop page looks for it, in place of its stand-in drawing:
website/public/img/shop/<item id>.png (a still) and .gif (its loop). The site builder (tools/gen_site.py) picks them up
by itself the next time the site is built. Only pieces Jay has said yes to are listed, and only our own pictures.

  python art/shop/publish.py
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "out"
DEST = ROOT / "website" / "public" / "img" / "shop"
# item id in SpireShop.catalog -> (folder of f_NN.png frames, ms per frame or a list)
APPROVED = {
    "outfit_starweaver": ("starweaver_live", 120),
    "mount_emberstag": ("emberstag", 100),
    "tack_parade": ("tack_parade", 120),
    "tack_festival": ("tack_festival", 120),
    "tack_war_barding": ("tack_barding", [110] * 5 + [17000]),     # the glint, then the long rest Jay asked for
    "wings_aurora": ("wings_aurora", 110),
    "outfit_snowman_suit": ("snowman_suit_live", 130),
}


def gif_frame(im):
    """RGBA pixel art -> a palette frame with one clear index (GIF has no half-clear pixels; ours has none either)."""
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im, mask=im.getchannel("A"))
    p = rgb.quantize(colors=255, dither=Image.Dither.NONE)
    clear = im.getchannel("A").point(lambda a: 255 if a < 128 else 0)
    p.paste(255, mask=clear)
    return p


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for item, (folder, ms) in APPROVED.items():
        frames = [Image.open(f).convert("RGBA") for f in sorted((OUT / folder).glob("f_*.png"))]
        box = None
        for f in frames:
            b = f.getbbox()
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        side = max(box[2] - box[0], box[3] - box[1]) + 4               # a square round the piece, so the page centres it
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        crop = (cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side)
        frames = [f.crop(crop) for f in frames]
        frames[0].save(DEST / f"{item}.png")
        g = [gif_frame(f) for f in frames]
        g[0].save(DEST / f"{item}.gif", save_all=True, append_images=g[1:], duration=ms, loop=0, transparency=255, disposal=2)
        print(item, len(frames), "frames", frames[0].size)


if __name__ == "__main__":
    main()
