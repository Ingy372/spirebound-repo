#!/usr/bin/env python3
"""The sheet for our one face (art/heads/face.py): ours beside Tibia's own heads, at game size and enlarged, the face
alone, and the three skins. Writes .local/review/face_study/our_face.png (it holds Tibia sprites: local only).
  python art/heads/face_sheet.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "art" / "heads"), str(ROOT / "art" / "workbench"), str(ROOT / "tools")]
import construct as C                                                    # noqa: E402
from face import FACE, palette                                           # noqa: E402
from facerules import views                                              # noqa: E402

GREY = (128, 128, 128)
BOX = 18                                                                 # every head is shown in an 18 px square
TIBIA = [(128, "citizen"), (132, "noble"), (133, "summoner")]
COLOURS = (116, 69, 114, 114)                                            # Tibia's own colours: brown hair


def font(size):
    for name in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def ours(view, skin="fair", hair="brown", face_only=False):
    pal = palette(skin, hair)
    im = Image.new("RGB", (BOX, BOX), GREY)
    for y, row in enumerate(views(FACE)[view]):
        for x, c in enumerate(row):
            if c == "." or (face_only and c in "12345"):
                continue
            im.putpixel((x + 1, y + 1), pal[c])
    return im


def tibia(look, view, face_only=False):
    def fr(col):
        return np.asarray(C.tibia_look(look, colours=col).frames[view][0]).astype(int)
    a, h1, h2 = fr(COLOURS), fr((0,) + COLOURS[1:]), fr((94,) + COLOURS[1:])
    b = fr((COLOURS[0], 10, 10, 10))
    op = a[..., 3] > 0
    hair = ((a != h1).any(-1) | (a != h2).any(-1)) & op
    body = (a != b).any(-1) & op
    lum = .299 * a[..., 0] + .587 * a[..., 1] + .114 * a[..., 2]
    skin = op & ~hair & ~body & (a[..., 0] > a[..., 1]) & (a[..., 1] > a[..., 2]) & (lum > 45) & (a[..., 0] - a[..., 2] > 20)
    ys, xs = np.nonzero(op)
    hy, hx = np.nonzero(hair)
    x0 = max(0, min(a.shape[1] - BOX, int(np.median(hx)) - BOX // 2))
    y0 = max(0, ys.min() - 1)
    out = np.full(a.shape[:2] + (3,), GREY, np.uint8)
    keep = (skin | (op & (lum <= 45) & ~body)) if face_only else op
    out[keep] = a[..., :3][keep]
    return Image.fromarray(out).crop((x0, y0, x0 + BOX, y0 + BOX))


def main():
    Z, pad, lab = 10, 24, 30
    big, small = font(22), font(15)
    cw = BOX * Z + pad
    Wd = 60 + 8 * cw
    rows = [("1. Real game size, and the same 3 times as big", 190), ("2. Enlarged 10 times: ours above, Tibia's citizen below", 2 * (BOX * Z + lab) + 20),
            ("3. The face alone (hair taken away), 10 times", BOX * Z + lab + 20),
            ("4. Our head in three skins, 10 times", BOX * Z + lab + 20)]
    Ht = sum(h + 50 for _, h in rows) + 20
    S = Image.new("RGB", (Wd, Ht), GREY)
    d = ImageDraw.Draw(S)

    def put(im, x, y, z, text):
        d.text((x, y), text, fill="white", font=small)
        S.paste(im.resize((im.width * z, im.height * z), Image.NEAREST), (x, y + lab - 6))

    y = 14
    d.text((20, y), rows[0][0], fill="white", font=big); y += 40
    x = 30
    for name, get in [("OURS", lambda v: ours(v))] + [(f"Tibia {n}", lambda v, i=i: tibia(i, v)) for i, n in TIBIA]:
        d.text((x, y), name, fill=(255, 230, 120) if name == "OURS" else "white", font=small)
        for k, v in enumerate("ESNW"):
            d.text((x + k * 62 + 4, y + 22), v, fill="white", font=small)
            S.paste(get(v), (x + k * 62, y + 44))
            S.paste(get(v).resize((BOX * 3, BOX * 3), Image.NEAREST), (x + k * 62, y + 74))
        x += 4 * 62 + 50
    import library as L                                                  # the head Jay approved on 2026-12-07
    lp = {**L.OUTLINE, **dict(zip("12345", L.HAIR["brown"])), **dict(zip("abcd", L.SKIN["fair"]))}
    d.text((x, y), "approved in December", fill=(255, 230, 120), font=small)
    for k, v in enumerate("ES"):
        im = Image.new("RGB", (BOX, BOX), GREY)
        for r, row in L.BASE[v].items():
            for c, ch in enumerate(row):
                if ch != "." and 0 <= c - 3 < BOX and 0 <= r - 3 < BOX:
                    im.putpixel((c - 3, r - 3), lp[ch])
        d.text((x + k * 62 + 4, y + 22), v, fill="white", font=small)
        S.paste(im.resize((BOX * 3, BOX * 3), Image.NEAREST), (x + k * 62, y + 74))
    y += rows[0][1]

    d.text((20, y), rows[1][0], fill="white", font=big); y += 40
    for k, v in enumerate("ESNW"):
        put(ours(v), 30 + k * cw, y, Z, f"OURS  {v}")
        put(tibia(128, v), 30 + k * cw, y + BOX * Z + lab + 10, Z, f"Tibia citizen  {v}")
    y += rows[1][1]

    d.text((20, y), rows[2][0], fill="white", font=big); y += 40
    for k, (t, im) in enumerate([("OURS  E", ours("E", face_only=True)), ("OURS  S", ours("S", face_only=True)),
                                 ("Tibia citizen  E", tibia(128, "E", True)), ("Tibia citizen  S", tibia(128, "S", True))]):
        put(im, 30 + k * cw, y, Z, t)
    y += rows[2][1]

    d.text((20, y), rows[3][0], fill="white", font=big); y += 40
    k = 0
    for skin, hair in (("fair", "brown"), ("brown", "black"), ("dark", "black")):
        for v in "ES":
            put(ours(v, skin, hair), 30 + k * cw, y, Z, f"{skin} skin  {v}")
            k += 1
    for j, (skin, hair) in enumerate((("brown", "black"), ("dark", "black"))):   # the darker two at game size and 3 times
        x, yy = 30 + 6 * cw, y + 10 + j * 95
        d.text((x, yy), f"{skin}: game size, 3x", fill="white", font=small)
        for i, v in enumerate("ES"):
            S.paste(ours(v, skin, hair), (x + i * 24, yy + 26))
            S.paste(ours(v, skin, hair).resize((BOX * 3, BOX * 3), Image.NEAREST), (x + 58 + i * 60, yy + 26))
    out = ROOT / ".local" / "review" / "face_study" / "our_face.png"
    S.crop((0, 0, 1460, Ht)).save(out)
    print(out)


if __name__ == "__main__":
    main()
