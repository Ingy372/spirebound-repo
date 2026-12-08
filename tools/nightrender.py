#!/usr/bin/env python3
"""A night view of a map area (roadmap HL12): tools/maprender.py's picture with the dark laid over it and a pool of light
round every light source, roughly as the client draws night (each light reaches about its brightness in tiles and fades
to the dark). For checking that roads and streets are lit; the client's own night is the real test.

    python tools/nightrender.py <out.png> <x> <y> <w> <h> [z] [scale] [top]
    python tools/nightrender.py --floor2 <folder>     Highrest, a country road with a junction, and the Pass, at night

Light sources: what the client's appearances file says gives light (brightness and colour); without the client files,
maps/lighting.py's table of the lights our builders place.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]

AMBIENT = 0.16          # how much of the picture shows with no light at all (a dark night, not black)
TINT = (255, 214, 160)  # lamplight is warm


def light_table():
    """item id -> (brightness, (r, g, b))."""
    import lighting
    out = {i: (b, TINT) for i, b in lighting.LIGHT.items()}
    try:
        from spriteview import fields, THINGS
        path = next(THINGS.glob("appearances-*.dat"))
        for num, _wt, v in fields(path.read_bytes()):
            if num != 1:
                continue
            iid, light = None, None
            for n2, _w2, v2 in fields(v):
                if n2 == 1:
                    iid = v2
                elif n2 == 3:
                    for n3, _w3, v3 in fields(v2):
                        if n3 == 23:
                            b = c = 0
                            for n4, _w4, v4 in fields(v3):
                                if n4 == 1:
                                    b = v4
                                elif n4 == 2:
                                    c = v4
                            light = (b, c)
            if iid is not None and light and light[0] > 0:
                out[iid] = (light[0], _colour(light[1]))
    except Exception as err:                   # no client files on this PC: the builders' table only
        print("nightrender: lights from maps/lighting.py only:", err)
    return out


def _colour(c):
    """Tibia's 8-bit light colour (6 x 6 x 6 cube) to RGB, warmed a little."""
    if not c:
        return TINT
    r, g, b = (c // 36) % 6, (c // 6) % 6, c % 6
    return tuple(min(255, int(v * 51 * 0.6 + t * 0.4)) for v, t in zip((r, g, b), TINT))


def night(m, x0, y0, w, h, z, out, scale=1.0, top=None, lights=None):
    from PIL import Image
    import numpy as np
    from maprender import Renderer
    tmp = Path(out).with_suffix(".day.png")
    Renderer().render(m, x0, y0, w, h, z, str(tmp), 1.0, top)
    img = np.asarray(Image.open(tmp).convert("RGB")).astype(np.float32) / 255.0
    tmp.unlink()
    lights = lights or light_table()
    H, W = img.shape[:2]
    lum = np.full((H, W, 3), AMBIENT, dtype=np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    n = 0
    for zf in range(z, (z if top is None else top) - 1, -1):
        off = (z - zf) * 32
        for (x, y, zz), items in m.items.items():
            if zz != zf or not (x0 - 10 <= x < x0 + w + 10 and y0 - 10 <= y < y0 + h + 10):
                continue
            for iid, _a in items:
                if iid in lights:
                    b, col = lights[iid]
                    cx, cy = (x - x0) * 32 + 16 - off, (y - y0) * 32 + 16 - off
                    reach = (b + 0.5) * 32
                    a0, a1 = max(0, int(cx - reach)), min(W, int(cx + reach) + 1)
                    b0, b1 = max(0, int(cy - reach)), min(H, int(cy + reach) + 1)
                    if a0 >= a1 or b0 >= b1:
                        continue
                    d = np.sqrt((xs[b0:b1, a0:a1] - cx) ** 2 + (ys[b0:b1, a0:a1] - cy) ** 2)
                    k = np.clip(1.0 - d / reach, 0, 1) ** 0.8
                    lum[b0:b1, a0:a1] = np.maximum(lum[b0:b1, a0:a1], k[..., None] * (np.array(col, dtype=np.float32) / 255.0))
                    n += 1
    pic = np.clip(img * lum * 1.15, 0, 1)
    im = Image.fromarray((pic * 255).astype("uint8"))
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(f"wrote {out} ({im.width}x{im.height}, {n} lights)")


def floor2(folder):
    """Highrest, a country road with a junction, and the Pass's canyon at night (the whole map is built first)."""
    import finished_check
    import lighting
    from floors import origin
    m = finished_check.build_world()
    X0, Y0 = origin(2)
    lights = light_table()
    folder = Path(folder)
    night(m, X0 + 100, Y0 + 205, 100, 80, 7, str(folder / "highrest_night.png"), 0.5, 6, lights)
    # a country road: the junction with the most road round it, away from Highrest
    roads = {(x, y) for (x, y, z) in m.road_tiles if z == 7 and X0 <= x < X0 + 300 and Y0 <= y < Y0 + 300}
    js = [j for j in lighting.junctions(roads) if not (X0 + 95 <= j[0] <= X0 + 200 and Y0 + 200 <= j[1] <= Y0 + 285)]
    j = max(js, key=lambda p: (sum(1 for a in range(-18, 19) for b in range(-12, 13) if (p[0] + a, p[1] + b) in roads), p))
    night(m, j[0] - 22, j[1] - 15, 44, 30, 7, str(folder / "country_road_night.png"), 0.75, 6, lights)
    night(m, X0 + 132, Y0 + 50, 50, 46, 7, str(folder / "pass_night.png"), 0.6, 6, lights)
    # and the same country road by day, to compare
    from maprender import Renderer
    Renderer().render(m, j[0] - 22, j[1] - 15, 44, 30, 7, str(folder / "country_road_day.png"), 0.75, 6)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--floor2":
        floor2(a[1] if len(a) > 1 else ".local/review/hl12")
    else:
        import maprender
        x, y, w, h = (int(v) for v in a[1:5])
        z = int(a[5]) if len(a) > 5 else 7
        sc = float(a[6]) if len(a) > 6 else 1.0
        tp = int(a[7]) if len(a) > 7 else None
        fl = ((x - 2000) // 400 + 2,) if x >= 2000 else ()
        night(maprender.build_map(fl), x, y, w, h, z, a[0], sc, tp)
