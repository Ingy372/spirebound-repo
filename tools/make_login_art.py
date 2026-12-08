#!/usr/bin/env python3
"""Build the animated login screen from one picture (art/login/master_16x9.jpg).

Jay, 2026-12-08: the login background "worked fine for a placeholder but i would like to work on the real artwork
that will be shipped with the client. it should be motion and visual heavy, reflecting the power of AI and the epic
adventure they are about to embark on in a single image." He made the picture with Grok from the lead's prompt and
picked this one ("i actually think i like this image better"); Grok could not draw separate layers, so every moving
part is cut or computed here from the one picture:

  the picture; a slow breathing of the sunset behind the tower; cloud shadows drifting across the sky; birds and the
  dragon now and then; the tower drawn again over them; the star map above the summit (the Arbiter) rippling outward
  from its centre star, with a pulsing core and cyan sparks; the waterfalls running; windows, town lights and road
  lanterns twinkling in three groups; chimney smoke; valley mist drifting behind the town and the ridge; the ridge
  and the four climbers drawn again in front; the mage's flame flickering; fireflies and blown leaves; a vignette;
  the logo with its glow (kept from the earlier screen).

Positions are pixels of the picture at 1920x1080. Writes client/modules/client_background/img/*.png and layers.lua,
which background.lua animates. The small sprites (birds, dragon, sparks, motes, petals, leaves, smoke, logo) are the
ones already in img/ from the earlier screen (tools/build_login_bg.py).

Usage: python tools/make_login_art.py [--preview]     (--preview also writes .local/scratch/login/preview_*.png)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art" / "login" / "master_16x9.jpg"
OUT = ROOT / "client" / "modules" / "client_background" / "img"
W, H = 1920, 1080

STAR = (1065, 112)                     # the centre star of the map above the summit
STAR_RX, STAR_RY = 380.0, 135.0        # how far the map reaches
FLAME = (722, 832)                     # the mage's flame
RING_BOX = (680, 0, 1450, 270)
FALLS_BOX = (780, 580, 1420, 820)
FALLS = [(848, 648, 968, 726), (878, 726, 962, 804), (788, 728, 832, 784), (1138, 656, 1262, 704),
         (1328, 598, 1402, 692)]
TOWER = [(1040, 138), (1100, 138), (1150, 230), (1182, 330), (1232, 430), (1292, 500), (1335, 560), (1405, 600),
         (1520, 705), (690, 705), (780, 620), (850, 560), (902, 500), (950, 400), (985, 300), (1002, 220)]
TOWN_BOX = (1060, 690, 1650, 885)
# the ridge with the four climbers on it, traced loosely round their heads and cloaks
FRONT = [(0, 828), (300, 850), (312, 782), (398, 742), (424, 690), (462, 684), (484, 740), (522, 760), (544, 714),
         (584, 714), (602, 760), (628, 742), (642, 790), (664, 764), (702, 770), (738, 818), (760, 800), (790, 780),
         (816, 790), (826, 762), (848, 768), (842, 850), (838, 962), (1000, 1002), (1300, 1080), (0, 1080)]
SMOKE = [(1232, 792), (1296, 770), (1392, 786), (1476, 790)]
N_RING, N_FALLS = 48, 12


def poly_mask(points, feather):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.asarray(m, dtype=np.float32) / 255.0


def box_mask(box, feather):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rectangle(box, fill=255)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.asarray(m, dtype=np.float32) / 255.0


def save_rgba(name, rgb, alpha, box=None):
    """rgb: (3,) colour or HxWx3 array; alpha: HxW 0..1. Cropped to box (or to where alpha is) and saved.
    Returns x, y, w, h."""
    a = np.clip(alpha, 0, 1)
    if box is None:
        ys, xs = np.nonzero(a > 0.004)
        box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    x0, y0, x1, y1 = box
    out = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    if np.ndim(rgb) == 1:
        out[..., :3] = np.asarray(rgb, dtype=np.uint8)
    else:
        out[..., :3] = np.clip(rgb[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    out[..., 3] = (a[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT / f"{name}.png", optimize=True)
    return x0, y0, x1 - x0, y1 - y0


def tile_noise(w, h, beta, seed):
    """Soft cloud noise that repeats seamlessly left to right and top to bottom (filtered in frequency space)."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * (h / w) * 2.2          # stretched sideways: long wisps
    fx = np.fft.fftfreq(w)[None, :]
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1
    n = np.real(np.fft.ifft2(f / k ** beta))
    n -= n.min()
    return n / n.max()


def strip(name, y0, h, noise, colour, peak, lo, hi, centre=None, spread=None):
    """A drifting strip W wide: alpha from the noise between lo and hi, faded out toward its top and bottom."""
    a = np.clip((noise - lo) / (hi - lo), 0, 1) ** 1.5 * peak
    yy = np.arange(h, dtype=np.float32)
    if centre is None:
        env = np.clip(np.minimum(yy + 40, h - yy) / 140.0, 0, 1)
    else:
        env = np.exp(-((yy - centre) / spread) ** 2)
    a = a * env[:, None]
    out = np.zeros((h, W, 4), dtype=np.uint8)
    out[..., :3] = colour
    out[..., 3] = (a * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT / f"{name}.png", optimize=True)
    return y0, h


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
    src = src.filter(ImageFilter.UnsharpMask(radius=1.4, percent=55, threshold=2))
    src.save(OUT / "base.png", optimize=True)
    px = np.asarray(src, dtype=np.float32)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tower = poly_mask(TOWER, 5)
    front = poly_mask(FRONT, 4)
    L = []                                                   # lines of layers.lua, back to front

    def static(name, x, y, w, h):
        L.append(f"{{ kind = 'static', img = '{name}', x = {x}, y = {y}, w = {w}, h = {h} }}")

    def pulse(name, x, y, w, h, lo, hi, clock, period, power=1.0, grow=0.0, cx=0, cy=0):
        L.append(f"{{ kind = 'pulse', img = '{name}', x = {x}, y = {y}, w = {w}, h = {h}, lo = {lo}, hi = {hi}, "
                 f"power = {power}, clock = '{clock}', period = {period}, grow = {grow}, cx = {cx}, cy = {cy} }}")

    static("base", 0, 0, W, H)

    # the sunset breathing behind the tower
    warm_sky = ((r > 185) & (g > 135) & (b < 175) & (yy < 580)).astype(np.float32) * (1 - tower)
    glow = gaussian_filter(warm_sky, 26)
    pulse("sunglow", *save_rgba("sunglow", (255, 206, 150), glow / glow.max() * 0.42), 0.15, 1.0, "sun", 11)

    # cloud shadows and pale wisps crossing the sky, behind the tower
    n1 = tile_noise(W, 600, 1.7, 11)
    y0, h = strip("skyshade", 0, 600, n1, (22, 26, 44), 0.42, 0.50, 0.85)
    L.append(f"{{ kind = 'drift', img = 'skyshade', y = {y0}, h = {h}, speed = 5, breathe = 0 }}")
    y0, h = strip("skywisp", 0, 600, tile_noise(W, 600, 1.9, 23), (214, 196, 190), 0.16, 0.55, 0.9)
    L.append(f"{{ kind = 'drift', img = 'skywisp', y = {y0}, h = {h}, speed = 9, breathe = 0 }}")
    L.append("{ kind = 'birds' }")
    L.append("{ kind = 'dragon', w = 164, h = 88, frames = 8 }")
    static("tower", *save_rgba("tower", px, tower))

    # the star map: its bright lines ripple outward from the centre star and a soft beam sweeps round it
    x0, y0, x1, y1 = RING_BOX
    hp = np.clip((lum - gaussian_filter(lum, 5)) / 34.0, 0, 1)
    cool = np.clip((b - r + 30) / 60.0, 0, 1)
    ex, ey = (xx - STAR[0]) / STAR_RX, (yy - STAR[1]) / STAR_RY
    rad = np.sqrt(ex * ex + ey * ey)
    ang = np.arctan2(ey, ex)
    lines = hp * cool * np.clip(1.25 - rad, 0, 1) * (1 - poly_mask(TOWER, 2)) * box_mask(RING_BOX, 0)
    lines = np.maximum(lines, gaussian_filter(lines, 1.2) * 0.8)
    for f in range(N_RING):
        u = f / N_RING
        wave = (0.5 + 0.5 * np.cos(2 * math.pi * (rad * 2.5 - 2 * u))) ** 3
        sweep = (0.5 + 0.5 * np.cos(ang - 2 * math.pi * u)) ** 6
        a = lines * (0.10 + 0.95 * wave + 0.55 * sweep)
        save_rgba(f"ring{f:02d}", (188, 236, 255), a, RING_BOX)
    L.append(f"{{ kind = 'frames', img = 'ring', x = {x0}, y = {y0}, w = {x1 - x0}, h = {y1 - y0}, "
             f"frames = {N_RING}, fps = 8 }}")
    core = np.exp(-(((xx - STAR[0]) / 95.0) ** 2 + ((yy - STAR[1]) / 60.0) ** 2))
    core = np.maximum(core * 0.55, np.exp(-(((xx - STAR[0]) / 16.0) ** 2 + ((yy - STAR[1]) / 16.0) ** 2)))
    pulse("starglow", *save_rgba("starglow", (196, 240, 255), core * 0.85), 0.25, 1.0, "shared", 0,
          grow=0.14, cx=STAR[0], cy=STAR[1])
    L.append("{ kind = 'sparks', lower = true }")

    # the waterfalls: white streaks running down
    x0, y0, x1, y1 = FALLS_BOX
    water = np.zeros((H, W), dtype=np.float32)
    for bx in FALLS:
        water = np.maximum(water, box_mask(bx, 5))
    sat = px.max(axis=2) - px.min(axis=2)
    water *= np.clip((lum - 120) / 70.0, 0, 1) * np.clip((70 - sat) / 40.0, 0, 1)
    col_phase = np.random.default_rng(5).uniform(0, 2 * math.pi, W // 3 + 1)[(xx // 3).astype(int)]
    for f in range(N_FALLS):
        run = (0.5 + 0.5 * np.sin(2 * math.pi * (yy / 22.0 - f / N_FALLS) + col_phase)) ** 2
        save_rgba(f"falls{f:02d}", (236, 244, 255), water * run * 0.62, FALLS_BOX)
    L.append(f"{{ kind = 'frames', img = 'falls', x = {x0}, y = {y0}, w = {x1 - x0}, h = {y1 - y0}, "
             f"frames = {N_FALLS}, fps = 12 }}")

    # windows, town lights and road lanterns, twinkling in three groups
    warm = ((r > 168) & (g > 105) & (b < 150) & (r - b > 70)).astype(np.float32)
    where = np.maximum(tower * (yy > 290), np.maximum(box_mask(TOWN_BOX, 8), (yy > 700) * (xx > 860)))
    flame_zone = np.exp(-(((xx - FLAME[0]) / 40.0) ** 2 + ((yy - FLAME[1]) / 40.0) ** 2))
    warm = warm * where * (1 - front) * (flame_zone < 0.2)
    block = ((xx // 9).astype(int) * 7 + (yy // 9).astype(int) * 13) % 3
    for i, period in enumerate((2.3, 3.7, 5.3)):
        m = gaussian_filter(warm * (block == i), 1.6)
        m = np.clip(m * 2.2, 0, 1)
        pulse(f"lights{i}", *save_rgba(f"lights{i}", (255, 208, 128), m * 0.9), 0.0, 1.0, "own", period)
    L.append("{ kind = 'smoke' }")

    # valley mist, behind the town's roofs and the ridge
    y0, h = strip("mist", 590, 290, tile_noise(W, 290, 2.0, 37), (206, 216, 232), 0.5, 0.42, 0.85,
                  centre=140, spread=95)
    L.append(f"{{ kind = 'drift', img = 'mist', y = {y0}, h = {h}, speed = 14, breathe = 9 }}")
    static("town", *save_rgba("town", px, box_mask((1090, 720, 1620, 860), 26) * 0.6))
    static("front", *save_rgba("front", px, front))

    # the mage's flame
    small = np.exp(-(((xx - FLAME[0]) / 13.0) ** 2 + ((yy - FLAME[1]) / 15.0) ** 2))
    wide = np.exp(-(((xx - FLAME[0]) / 60.0) ** 2 + ((yy - FLAME[1]) / 60.0) ** 2))
    pulse("flame", *save_rgba("flame", (255, 206, 120), small * 0.8), 0.25, 1.0, "own", 0.47, grow=0.2,
          cx=FLAME[0], cy=FLAME[1] + 6)
    pulse("flamewide", *save_rgba("flamewide", (255, 176, 90), wide * 0.26), 0.3, 1.0, "own", 1.9)
    L.append("{ kind = 'motes', x1 = 1100, y0 = 640, y1 = 1040 }")
    L.append("{ kind = 'petals', y0 = 700, y1 = 1040 }")

    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    static("vignette", *save_rgba("vignette", (4, 6, 14), np.clip((d - 0.72) / 0.75, 0, 1) ** 1.6 * 0.6,
                                  (0, 0, W, H)))
    pulse("logoglow", 62, 15, 953, 172, 0.12, 1.0, "shared", 0)
    static("logo", 65, 17, 948, 155)

    rings = ", ".join(f"{{ cx = {STAR[0]}, cy = {STAR[1]}, rx = {int(STAR_RX * k)}, ry = {int(STAR_RY * k)} }}"
                      for k in (0.3, 0.45, 0.6, 0.75, 0.9))
    lua = ["-- Generated by tools/make_login_art.py from art/login/master_16x9.jpg (Jay's pick, 2026-12-08).",
           "-- Positions are pixels of the 1920x1080 picture. LAYERS is back to front.", "LAYERS = {"]
    lua += [f"  {line}," for line in L]
    lua += ["}", "ROCKS = {}",
            "SMOKE = { " + ", ".join(f"{{ {x}, {y} }}" for x, y in SMOKE) + " }",
            f"RINGS = {{ {rings} }}", f"CRYSTAL = {{ {STAR[0]}, {STAR[1]} }}", ""]
    (OUT.parent / "layers.lua").write_bytes("\n".join(lua).encode("utf-8"))
    print(f"wrote {len(L)} layers to {OUT}")

    if "--preview" in sys.argv:
        prev = ROOT / ".local" / "scratch" / "login"
        prev.mkdir(parents=True, exist_ok=True)
        for t in (0, 12, 30):
            im = src.convert("RGBA")
            for name, off in (("skyshade", int(t * 5)), ("skywisp", int(t * 9))):
                s = Image.open(OUT / f"{name}.png")
                im.alpha_composite(s, ((off % W) - W, 0))
                im.alpha_composite(s, (off % W, 0))
            for name, box in (("tower", None), (f"ring{t % N_RING:02d}", RING_BOX), ("starglow", None),
                              (f"falls{t % N_FALLS:02d}", FALLS_BOX), ("lights0", None), ("lights2", None)):
                s = Image.open(OUT / f"{name}.png")
                if box is None:
                    a = np.asarray(Image.open(OUT / f"{name}.png"))[..., 3]
                    line = next(x for x in L if f"'{name}'" in x)
                    bx = int(line.split("x = ")[1].split(",")[0]), int(line.split("y = ")[1].split(",")[0])
                else:
                    bx = box[:2]
                im.alpha_composite(s, bx)
            s = Image.open(OUT / "mist.png")
            off = int(t * 14) % W
            im.alpha_composite(s, (off - W, 590))
            im.alpha_composite(s, (off, 590))
            for name in ("town", "front", "flame", "flamewide", "vignette"):
                line = next(x for x in L if f"'{name}'" in x)
                bx = int(line.split("x = ")[1].split(",")[0]), int(line.split("y = ")[1].split(",")[0])
                im.alpha_composite(Image.open(OUT / f"{name}.png"), bx)
            im.alpha_composite(Image.open(OUT / "logo.png"), (65, 17))
            im.convert("RGB").save(prev / f"preview_{t:02d}.png")
        print(f"previews in {prev}")


if __name__ == "__main__":
    main()
