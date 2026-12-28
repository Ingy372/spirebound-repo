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
# item id in SpireShop.catalog -> (folder of f_NN.png frames, ms per frame or a list[, which frame is the still])
# The still is the loop's first frame, or, for an effect that starts from nothing ("fullest"), the frame with the
# most in it. Empty frames are skipped when the square round the piece is measured.
APPROVED = {
    "mount_emberstag": ("emberstag", 100),
    "wings_aurora": ("wings_aurora", 110),
    "outfit_snowman_suit": ("snowman_suit_live", 130),
    # added for the showing of 2026-12-27 (the lead's list)
    "outfit_gilded_duelist": ("gilded_duelist_noble_2", 120),       # these three as Jay approved them on 2026-12-28
    "outfit_frostpelt_hunter": ("frostpelt_hunter_citizen_2", 120),
    "outfit_starweaver": ("starweaver_live4", 170),
    "wings_midnight": ("wings_midnight4", 130),                    # at the one wing size
    "aura_star_ring": ("fx3_aura_starring", 100),
    "aura_sunwheel": ("fx3_aura_sunwheel", 100),
    "aura_spirits": ("fx3_aura_spirits", 100),
    "trail_frost": ("fx3_trail_ice", 130),
    "trail_petals": ("fx3_trail_petals", 120),
    "trail_storm": ("fx3_trail_storm", 120),
    "levelup_coins": ("fx2_lvl_rain_mix", 80, "fullest"),
    "levelup_pillar": ("fx3_lvl_rise", 80, "fullest"),
    "finisher_blade": ("fx3_fin_blade", 90, "fullest"),
    "finisher_lightning": ("fx3_fin_bolt", 90, "fullest"),
    "finisher_star": ("fx3_fin_star", 90, "fullest"),
    # approved 2026-12-28
    "aura_snow_crystals": ("../../shopfx/out/sh4_aura_crystals", 110),
    "trail_comet": ("../../shopfx/out/sh4_trail_comet", 110),
    "trail_flowers": ("../../shopfx/out/sh4_trail_flowers", 110),
    "trail_molten": ("../../shopfx/out/sh4_trail_molten", 110),
    "trail_ducklings": ("../../shopfx/out/sh4_trail_ducklings", 110),
    "finisher_scythe": ("../../shopfx/out/sh4_fin_scythe", 90, "fullest"),
    "finisher_anvil": ("../../shopfx/out/sh4_fin_anvil", 90, "fullest"),
    "levelup_banners": ("../../shopfx/out/sh4_lvl_banners2", 90, "fullest"),
    "mount_moonpelt_wolf": ("moonpelt_wolf/E_life", 100, "E_[1-8].png"),
}
# (the three tack sets were drawn on our own pony, which Jay dropped on 2026-12-27: their pictures are off the page until
# the horse has its own)
# a still only, no loop: one standing picture, cut to its own outline and centred (any older loop is removed)
STILLS = {
    "outfit_ashen_knight": "ashen_knight_closed/E_0.png",
    "grave_granite": "../../shopfx/out/sh4_small_graves/grave_granite.png",
    "grave_marble": "../../shopfx/out/sh4_small_graves/grave_marble.png",
    "grave_gilt": "../../shopfx/out/sh4_small_graves/grave_gilt.png",
    "memorial_candles": "../../shopfx/out/sh4_small_graves/candle_ring.png",
    "frame_gilt": "../../shopfx/out/sh4_small_frames/frame_gilt.png",
    "frame_silver": "../../shopfx/out/sh4_small_frames/frame_silver.png",
    "frame_ivy": "../../shopfx/out/sh4_small_frames/frame_ivy.png",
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
    for item, (folder, ms, *which) in APPROVED.items():
        frames = [Image.open(f).convert("RGBA") for f in sorted((OUT / folder).glob(which[0] if which and which[0].endswith(".png") else "f_*.png"))]
        boxes = [f.getbbox() for f in frames if f.getbbox()]           # an empty frame has no box: skipped
        box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        side = max(box[2] - box[0], box[3] - box[1]) + 4               # a square round the piece, so the page centres it
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        crop = (cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side)
        frames = [f.crop(crop) for f in frames]
        still = frames[0]
        if which == ["fullest"]:
            still = max(frames, key=lambda f: sum(1 for a in f.getchannel("A").getdata() if a))
        still.save(DEST / f"{item}.png")
        g = [gif_frame(f) for f in frames]
        g[0].save(DEST / f"{item}.gif", save_all=True, append_images=g[1:], duration=ms, loop=0, transparency=255, disposal=2)
        print(item, len(frames), "frames", frames[0].size)
    for item, path in STILLS.items():
        im = Image.open(OUT / path).convert("RGBA")
        x0, y0, x1, y1 = im.getbbox()
        side = max(x1 - x0, y1 - y0) + 4
        o = Image.new("RGBA", (side, side))
        o.paste(im.crop((x0, y0, x1, y1)), ((side - x1 + x0) // 2, (side - y1 + y0) // 2))
        o.save(DEST / f"{item}.png")
        (DEST / f"{item}.gif").unlink(missing_ok=True)
        print(item, "still", o.size)


if __name__ == "__main__":
    main()
