#!/usr/bin/env python3
"""Lays out the shop pieces that Jay wants to see IN THE GAME, ready to be packed and filmed (2026-12-26). Nothing is
installed and no client is opened by this: it only writes pictures and a list.

  python art/shop/stage.py     -> art/shop/stage/<name>/frame_NN.png  and  art/shop/stage/manifest.json

Finishers are 96 x 96 (three tiles by three, the monster in the middle), eight frames, named frame_NN.png the
way the spell effects are (those are 64 x 64). The snow aura is cut to 96 x 96 (three tiles by three) round
the wearer's tile. The war barding is the pony's standing loop: five glint frames, then one still frame the client
holds for 15 to 20 seconds (a random time between a phase's minimum and maximum, which the client's animator reads).
"""
import json
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT, STAGE = HERE / "out", HERE / "stage"
PIECES = [
    # name, source folder, kind, ms per frame (or [min, max] pairs), note
    ("fin_petals", "fx2_fin_petals", "effect", 110, "on the tile of a monster as it dies"),
    ("fin_glass", "fx2_fin_glass", "effect", 110, "on the tile of a monster as it dies"),
    ("fin_bolt", "fx2_fin_bolt", "effect", 110, "on the tile of a monster as it dies"),
    ("aura_snow", "fx3_aura_snow", "aura", 110, "worn by a standing character; 96 x 96, the wearer's tile in the middle"),
    ("tack_barding", "tack_barding", "mount idle", [[110, 110]] * 5 + [[15000, 20000]], "the Fell Pony standing in its war barding"),
]


def main():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    man = []
    for name, src, kind, ms, note in PIECES:
        d = STAGE / name
        d.mkdir(parents=True)
        frames = sorted((OUT / src).glob("f_*.png"))
        for i, f in enumerate(frames):
            im = Image.open(f).convert("RGBA")
            if name == "aura_snow":                               # the aura stage is 100 x 92 with the man's frame at (18, 24)
                big = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
                big.alpha_composite(im, (-18 + 16, -24 + 16))       # his 64 x 64 frame sits at (16, 16): one tile of margin up and left
                im = big
            im.save(d / f"frame_{i:02d}.png")
        man.append({"name": name, "kind": kind, "frames": len(frames), "size": list(Image.open(d / "frame_00.png").size), "ms": ms, "where": note})
    (STAGE / "manifest.json").write_text(json.dumps({"about": "Shop pieces laid out for filming in the game; nothing here is installed", "pieces": man}, indent=1))
    for m in man:
        print(m["name"], m["kind"], m["frames"], "frames", m["size"])


if __name__ == "__main__":
    main()
