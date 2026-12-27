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
    # Night of 2026-12-26: the petals and the glass came off (Jay: a finisher kills, the monster never blooms or
    # shatters); the falling star takes the petals' numbers and the bolt is the redrawn one (fx3), on its old numbers.
    ("fin_star", "fx3_fin_star", "effect", 100, "on the tile of a monster as it dies"),
    ("fin_bolt", "fx3_fin_bolt", "effect", 100, "on the tile of a monster as it dies"),
    # 2026-12-27: the falling sword (approved) is staged too, so the spell session can film it with the new timing
    # (the monster stays up until the strike lands: the point lands at frame 3, 300 ms in).
    ("fin_blade", "fx3_fin_blade", "effect", 100, "on the tile of a monster as it dies"),
    ("aura_snow", "fx3_aura_snow", "aura", 110, "worn by a standing character; 96 x 96, the wearer's tile in the middle"),
    ("tack_barding", "tack_barding", "mount idle", [[110, 110]] * 5 + [[15000, 20000]], "the Fell Pony standing in its war barding"),
]


# A 96 x 96 finisher is NOT cut down to 64 (the lead, 2026-12-26). The game's effects are 64 x 64 with their own tile as
# the bottom-right quarter, so the picture is laid over four tiles as four ordinary effects that never overlap:
#   a  on the monster's tile          holds canvas x 0..63,  y 0..63
#   b  on the tile east of it         holds only the strip x 64..95, y 0..63   (the right half of its own frame)
#   c  on the tile south of it        holds only the strip x 0..63,  y 64..95  (the lower half of its own frame)
#   d  on the tile south-east of it   holds only the corner x 64..95, y 64..95
# The monster stands in the middle tile of the 96 x 96 canvas, which is the bottom-right quarter of piece a.
PIECES_AT = {"a": ((0, 0), (0, 0, 64, 64)), "b": ((1, 0), (64, 0, 96, 64)), "c": ((0, 1), (0, 64, 64, 96)), "d": ((1, 1), (64, 64, 96, 96))}


# Staging numbers agreed with the spell session (2026-12-26): 700 to 711 are ours, nothing of theirs goes there. Like
# its Winter's Breath (one storm sent as nine tile effects in the same instant), the four pieces share one frame count
# and one frame time and are sent together, one per tile. Real numbers are taken from the top of HAND_ONLY in
# art/effects/paints.py only when Jay approves a finisher (the spell session holds that file: ask it).
NUMBERS = {f"{n}_{k}": 700 + i * 4 + j for i, n in enumerate(("fin_star", "fin_blade", "fin_bolt")) for j, k in enumerate("abcd")}


def split(name, d):
    out = []
    for k, ((tx, ty), box) in PIECES_AT.items():
        pd = STAGE / f"{name}_{k}"
        pd.mkdir(parents=True)
        for f in sorted(d.glob("frame_*.png")):
            im = Image.open(f).convert("RGBA")
            piece = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            piece.alpha_composite(im.crop(box), (box[0] - tx * 32, box[1] - ty * 32))
            piece.save(pd / f.name)
        out.append({"folder": pd.name, "tile": [tx, ty], "holds": list(box), "staging_id": NUMBERS[pd.name]})
    back = None                                                   # proof: the four laid back on their tiles give the 96 x 96 picture again
    for f in sorted(d.glob("frame_*.png")):
        whole = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        for k, ((tx, ty), box) in PIECES_AT.items():
            whole.alpha_composite(Image.open(STAGE / f"{name}_{k}" / f.name), (tx * 32, ty * 32))
        if list(whole.getdata()) != list(Image.open(f).convert("RGBA").getdata()):
            raise SystemExit(f"{name} {f.name}: the four pieces do not give the picture back")
        back = True
    return out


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
        if kind == "effect":
            man[-1]["pieces"] = split(name, d)
        if name == "aura_snow":                                   # all its snow lies inside the wearer's own 64 x 64 cell (canvas 16..79),
            pd = STAGE / "aura_snow_one"                          # so in the game it is ONE effect on the wearer's tile: no split needed
            pd.mkdir(parents=True)
            for f in sorted(d.glob("frame_*.png")):
                im = Image.open(f).convert("RGBA")
                if im.getbbox() and not (im.getbbox()[0] >= 24 and im.getbbox()[1] >= 24 and im.getbbox()[2] <= 88 and im.getbbox()[3] <= 88):
                    raise SystemExit("aura_snow: snow outside the wearer's cell; it would need splitting")
                im.crop((24, 24, 88, 88)).save(pd / f.name)       # 8 px up and left: the client draws a player 8 px up and left of
            man[-1]["pieces"] = [{"folder": pd.name, "tile": [0, 0], "holds": [24, 24, 88, 88], "staging_id": 712}]   # his tile, an effect not (seen in the first film)
    (STAGE / "manifest.json").write_text(json.dumps({"about": "Shop pieces laid out for filming in the game; nothing here is installed", "pieces": man}, indent=1))
    for m in man:
        print(m["name"], m["kind"], m["frames"], "frames", m["size"])


if __name__ == "__main__":
    main()
