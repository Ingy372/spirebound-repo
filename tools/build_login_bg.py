#!/usr/bin/env python3
"""Build the login-screen background from Grok's layered login pack (art/login_screen/grok_v2/).

Jay (2026-11-28): "i had grok try. i like its attempt much better this time. if you could just remove the login
box, stamp at the bottom, and box around the login box. i would also like you to get the mist moving in this new
one and windmill turning".

Grok's preview.png had a mock "Enter Game" box, a dashed "calm zone" box and a "version label" stamp drawn on; its
layers (and composite.png, which they stack up to exactly) are clean, so the background is built from the layers:

  back.png      layers 01-05 (sky, sun rays, far clouds, the distant dragon, mountains), sail tips removed
  haze          layer 06, the horizon haze: drifts to the right, seamless, two copies side by side
  mid.png       layers 07-13 (plains, river, windmill body, rocks, spire with its glow, town), windmill sails removed
  mill00..      the windmill's sails, turning (redrawn in the painting's colours)
  mist          layer 14, the valley mist: drifts to the right faster, and breathes a little
  front.png     layers 15-21 (foreground hill, heroes, banner, vignette, the SPIREBOUND logo and its glow)

Everything goes to client/modules/client_background/img/ plus layers.lua, which background.lua animates.
Usage: python tools/build_login_bg.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "art" / "login_screen" / "grok_v2" / "layers"
OUT = ROOT / "client" / "modules" / "client_background" / "img"
W, H = 1920, 1080
MILL_HUB, MILL_R = (665, 716), 42        # the windmill on the plains (layer 07)
MILL_BODY = (655, 672, 714, 770)         # x0, x1, y0, y1 of the mill house, kept as painted


def layer(n):
    return Image.open(next(PACK.glob(f"{n:02d}_*.png"))).convert("RGBA")


def stack(nums):
    acc = Image.new("RGBA", (W, H))
    for n in nums:
        acc.alpha_composite(layer(n) if isinstance(n, int) else n)
    return acc


def remove_sails(img: Image.Image) -> Image.Image:
    """Paint the sails out of the plains layer: inside a disc round the hub, each row is blended between the
    picture just left and right of the disc (the fields run in horizontal bands); the mill house stays."""
    a = np.array(img).astype(np.float32)
    cx, cy = MILL_HUB
    r = MILL_R
    bx0, bx1, by0, by1 = MILL_BODY
    for y in range(cy - r, cy + r + 1):
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        x0, x1 = cx - dx - 1, cx + dx + 1
        if x1 - x0 < 2:
            continue
        lc = a[y, x0 - 2:x0 + 1].mean(0)
        rc = a[y, x1:x1 + 3].mean(0)
        t = np.linspace(0, 1, x1 - x0)[:, None]
        row = lc * (1 - t) + rc * t
        keep = np.zeros(x1 - x0, bool)
        if by0 + 6 <= y < by1:                        # below the hub: the mill house shows through
            keep[max(bx0 - x0, 0):max(bx1 - x0, 0)] = True
        seg = a[y, x0:x1]
        seg[~keep] = row[~keep]
        a[y, x0:x1] = seg
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def sail_frames(n=60):
    """Four lattice sails in the painting's colours, drawn 4x big, turned, then shrunk back to crisp pixels.
    They look the same every quarter turn, so n frames cover 90 degrees."""
    dark, light, mid = (60, 50, 40), (160, 144, 112), (120, 104, 82)
    s = MILL_R + 4
    k = 4
    c = s * k
    big = Image.new("RGBA", (2 * c, 2 * c))
    d = ImageDraw.Draw(big)
    for q in range(4):
        ang = q * math.pi / 2

        def P(u, v):   # u along the sail, out from the hub; v across it
            return (c + (v * math.cos(ang) + u * math.sin(ang)) * k, c + (v * math.sin(ang) - u * math.cos(ang)) * k)
        d.polygon([P(0, -1), P(39, -1), P(39, 1), P(0, 1)], fill=dark)
        d.polygon([P(9, 1), P(39, 1), P(39, 8), P(9, 8)], fill=light, outline=dark, width=k)
        for u in range(13, 39, 4):
            d.line([P(u, 1), P(u, 8)], fill=mid, width=k)
        d.line([P(9, 4.5), P(39, 4.5)], fill=mid, width=k)
    d.ellipse([c - 3 * k, c - 3 * k, c + 3 * k, c + 3 * k], fill=dark)
    frames = []
    for i in range(n):
        rot = big.rotate(-90.0 * i / n, resample=Image.NEAREST, center=(c, c))
        small = np.array(rot.resize((2 * s, 2 * s), Image.BOX)).astype(np.float32)
        al = small[..., 3:4]
        rgb = np.where(al > 0, small[..., :3] * 255 / np.maximum(al, 1), 0)
        out = np.zeros_like(small)
        out[..., :3] = rgb
        out[..., 3] = np.where(al[..., 0] > 110, 255, 0)
        frames.append(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)))
    return MILL_HUB[0] - s, MILL_HUB[1] - s, frames


def strip(img: Image.Image):
    """Crop a full-canvas mist tile to the rows that hold any mist (full width, so it still tiles)."""
    a = np.array(img)[..., 3]
    rows = np.where(a.max(1) > 0)[0]
    y0, y1 = int(rows[0]), int(rows[-1]) + 1
    return img.crop((0, y0, W, y1)), y0, y1 - y0


def save(img, name):
    img.save(OUT / name, optimize=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    save(stack([1, 2, 3, 4, remove_sails(layer(5))]).convert("RGB"), "back.png")   # the sail tips poke above the horizon
    haze, hy, hh = strip(layer(6))
    save(haze, "haze.png")
    save(stack([remove_sails(layer(7)), 8, 9, 10, 11, 12, 13]), "mid.png")
    mx, my, frames = sail_frames()
    for i, f in enumerate(frames):
        save(f, f"mill{i:02d}.png")
    mist, vy, vh = strip(layer(14))
    save(mist, "mist.png")
    save(stack([15, 16, 17, 18, 19, 20, 21]), "front.png")

    fw, fh = frames[0].size
    lua = [
        "-- Generated by tools/build_login_bg.py from Grok's login pack v2. Positions in pixels of the 1920x1080 picture.",
        "-- Back to front. drift = pixels per second to the right (seamless, wraps); frames/fps = a looping animation.",
        "LAYERS = {",
        "  { img = 'back', x = 0, y = 0, w = 1920, h = 1080 },",
        f"  {{ img = 'haze', x = 0, y = {hy}, w = 1920, h = {hh}, drift = 10 }},",
        "  { img = 'mid', x = 0, y = 0, w = 1920, h = 1080 },",
        f"  {{ img = 'mill', x = {mx}, y = {my}, w = {fw}, h = {fh}, frames = {len(frames)}, fps = 12 }},",
        f"  {{ img = 'mist', x = 0, y = {vy}, w = 1920, h = {vh}, drift = 16, breathe = 9 }},",
        "  { img = 'front', x = 0, y = 0, w = 1920, h = 1080 },",
        "}",
    ]
    (OUT.parent / "layers.lua").write_text("\n".join(lua) + "\n")
    print(f"{len(list(OUT.glob('*.png')))} images written to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
