"""A frame blown up with a numbered pixel grid, for drawing by coordinates. python art/sketches/gridview.py in.png out.png [scale] [x0,y0,x1,y1]"""
import sys
from PIL import Image, ImageDraw


def gridview(im, scale=12, box=None, bg=(150, 150, 150)):
    im = im.convert("RGBA")
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    w, h = x1 - x0, y1 - y0
    base = Image.new("RGBA", (w, h), bg + (255,))
    base.alpha_composite(im.crop((x0, y0, x1, y1)))
    M = 18
    out = Image.new("RGB", (w * scale + M, h * scale + M), (40, 40, 40))
    out.paste(base.convert("RGB").resize((w * scale, h * scale), Image.NEAREST), (M, M))
    d = ImageDraw.Draw(out)
    for i in range(w + 1):
        d.line([(M + i * scale, M), (M + i * scale, M + h * scale)], fill=(70, 70, 70) if (x0 + i) % 4 == 0 else (125, 125, 125))
        if (x0 + i) % 4 == 0 and i < w:
            d.text((M + i * scale + 1, 2), str(x0 + i), fill=(255, 255, 255))
    for j in range(h + 1):
        d.line([(M, M + j * scale), (M + w * scale, M + j * scale)], fill=(70, 70, 70) if (y0 + j) % 4 == 0 else (125, 125, 125))
        if (y0 + j) % 4 == 0 and j < h:
            d.text((1, M + j * scale + 1), str(y0 + j), fill=(255, 255, 255))
    return out


if __name__ == "__main__":
    a = sys.argv
    box = tuple(int(v) for v in a[4].split(",")) if len(a) > 4 else None
    gridview(Image.open(a[1]), int(a[3]) if len(a) > 3 else 12, box).save(a[2])
