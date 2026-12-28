"""Chat emblems people would chase (Jay, 2026-12-28: "most people want things that would be some sort of status
symbol"): eight pictures of 12 x 12 to stand beside a name in chat. None shows a number, a boss or a staff mark, so
none can pass for something earned in play.  python art/shopfx/emblems.py"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from kit import OUT, PANEL

COL = {"k": "140e0a", "g": "8a5c10", "y": "e0a828", "Y": "ffdc5a", "W": "ffffff", "d": "4a5468", "s": "98a4bc", "S": "dce6f6",
       "c": "7a3e16", "C": "c47a3a", "O": "f2b478", "r": "8e1a1a", "R": "d8402e", "T": "ff8a5a", "e": "2a6a2a", "E": "62b844",
       "L": "a8e878", "b": "2450b8", "B": "5c9cf4", "Q": "bce6ff", "n": "a8a08c", "N": "ece6d4", "w": "b8c4d8", "p": "6a2a9a", "P": "b068e8"}

CROWN = ["............", ".k...kk...k.", "k3k.k32k.k2k", "k3kkk32kkk2k", "k33k3322k22k", "k3333322222k", "k3J33A22J21k",
         "k3333322221k", "k1111111111k", ".kkkkkkkkkk.", "............", "............"]


def crown(tones, jewels):
    m = {"1": tones[0], "2": tones[1], "3": tones[2], "J": jewels[0], "A": jewels[1]}
    return ["".join(m.get(ch, ch) for ch in row) for row in CROWN]


EMBLEMS = {
    "crown_copper": crown("cCO", "CO"),
    "crown_silver": crown("dsS", "BB"),
    "crown_gold": crown("gyY", "RB"),
    "dragon_head": ["..k...k.....", ".krk.krk....", ".krrkrrkkk..", "..krRRRRRrk.", ".krRRYkRRRrk", ".krRRRRRRRTk", "krRRRRrrRRWk",
                    "krRRrkkkrWkk", "krRrk..kWk..", ".krk....k...", "..k.........", "............"],
    "crowned_skull": ["..k..kk..k..", ".kykkyYkkyk.", ".kyYyRyYyyk.", ".kkkkkkkkkk.", ".kNNNNNNNnk.", "kNNNNNNNNnnk", "kNkkNNkkNnnk",
                      "kNkkNNkkNnnk", "kNNNkkNNNnnk", ".kNNNNNNnnk.", "..kNkNkNnk..", "..kkkkkkkk.."],
    "laurel": ["....k..k....", "..kLk..kEk..", ".kLEk..kEek.", "kLEk....kEek", "kEk......kek", "kLEk....kEek", "kEEk....kEek",
               ".kLEk..kEek.", ".kEEekkeEek.", "..kEeyYeek..", "...kkyykk...", "....k..k...."],
    "winged_blade": [".....kk.....", "....kSsk....", "k...kSsk...k", "kWk.kSsk.kwk", "kWWkkSskkwwk", "kWWWkSskwwwk", ".kWWwSswwwk.",
                     "..kwwSswwk..", "...kyYYyk...", "....kcCk....", "....kyYk....", ".....kk....."],
    "flawless_gem": ["............", "..kkkkkkkk..", ".kQWQBQBBbk.", "kQWQQBBBBbbk", "kQQBQQBBbbbk", "kBQQBBBbbbbk", ".kBQBBBbbbk.",
                     "..kBQBBbbk..", "...kBBbbk...", "....kBbk....", ".....kk.....", "............"],
}
NAMES = ["Aldric", "Maren", "Tobias", "Ysolde", "Corwin", "Hesper", "Brann", "Liesel"]
LINES = ["anyone for the Bastion tonight?", "selling wolf pelts at the gate", "need a healer, floor two", "ty for the party!",
         "who has a spare rope?", "boss is up, come quick", "lf group, quarry", "gz on the level!"]


def pic(rows):
    a = np.zeros((12, 12, 4), np.uint8)
    for y, row in enumerate(rows):
        assert len(row) == 12, row
        for x, ch in enumerate(row):
            if ch != ".":
                v = COL[ch]
                a[y, x] = (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)
    return a


def main():
    d = OUT / "sh4_small_emblems2"
    d.mkdir(parents=True, exist_ok=True)
    pics = {k: pic(v) for k, v in EMBLEMS.items()}
    for k, a in pics.items():
        Image.fromarray(a).save(d / f"emblem_{k}.png")
    W, H = 560, 40 + len(pics) * 56
    im = Image.new("RGBA", (W, H), PANEL)
    dr = ImageDraw.Draw(im)
    dr.text((10, 8), "Chat emblems, 12 x 12: in a chat line at true size (dark and light panel) | four times | eight times", fill=(235, 235, 235, 255))
    for r, (k, a) in enumerate(pics.items()):
        y = 34 + r * 56
        p = Image.fromarray(a)
        for x0, bg, fg in ((10, (18, 18, 20, 255), (240, 240, 60, 255)), (10, None, None)):
            if bg is None:
                continue
            chat = Image.new("RGBA", (300, 22), bg)
            chat.alpha_composite(p, (4, 5))
            ImageDraw.Draw(chat).text((20, 5), f"{NAMES[r]}: {LINES[r]}", fill=fg)
            im.alpha_composite(chat, (x0, y))
        chat = Image.new("RGBA", (300, 22), (96, 88, 72, 255))
        chat.alpha_composite(p, (4, 5))
        ImageDraw.Draw(chat).text((20, 5), f"{NAMES[r]}: {LINES[r]}", fill=(250, 250, 250, 255))
        im.alpha_composite(chat, (10, y + 24))
        tile = Image.new("RGBA", (56, 50), (128, 128, 128, 255)); tile.alpha_composite(p.resize((48, 48), Image.NEAREST), (4, 1))
        im.alpha_composite(tile, (320, y))
        big = Image.new("RGBA", (100, 50), (128, 128, 128, 255))
        im.alpha_composite(tile, (320, y))
        dr.text((384, y + 18), k.replace("_", " "), fill=(210, 210, 210, 255))
    im.save(d / "sheet.png")
    big = Image.new("RGBA", (8 * 104 + 8, 112), (128, 128, 128, 255))
    for r, a in enumerate(pics.values()):
        big.alpha_composite(Image.fromarray(a).resize((96, 96), Image.NEAREST), (8 + r * 104, 8))
    big.save(d / "large.png")
    cols = "; ".join(f"{k} {len({tuple(c) for c in a[a[..., 3] > 0][:, :3]})} colours" for k, a in pics.items())
    (d / "checks.txt").write_text("eight still pictures of 12 x 12; " + cols + "\n", encoding="utf8")
    print(cols)


if __name__ == "__main__":
    main()
