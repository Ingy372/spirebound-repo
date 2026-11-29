#!/usr/bin/env python3
"""Build the animated login screen from Grok's layered login pack (art/login_screen/grok_v2/).

Jay (2026-11-28): "i had grok try. i like its attempt much better this time. if you could just remove the login
box, stamp at the bottom, and box around the login box. i would also like you to get the mist moving in this new
one and windmill turning." Then: "Switch them all on" (every animation Grok's pack describes).

Grok's preview.png had a mock "Enter Game" box, a dashed "calm zone" box and a "version label" stamp drawn on; its
layers are clean (they stack up exactly to composite.png), so the screen is built from the layers, following
art/login_screen/grok_v2/ANIMATION_NOTES.md:

  sky; sun rays (slow pulse); far clouds (drift); birds (a flock now and then); the dragon flying across now and
  then, wings beating (Jay asked for it to fly like the birds); mountains; horizon haze
  (drift); plains (windmill sails removed) and our turning windmill sails; rocks orbiting the spire (behind it on
  the far side, in front on the near side, smaller and hazier behind); the spire; its rings, bloom and crown flare
  (one shared pulse); cyan sparks rising from the rings; the town; chimney smoke; valley mist (drift, breathes);
  foreground hill and banner pole; heroes (gentle cloth sway, the knight's armour still); the banner (flowing); gold motes and drifting petals and
  leaves; the vignette; the logo glow (same pulse) and the SPIREBOUND logo.

Everything goes to client/modules/client_background/img/ plus layers.lua, which background.lua animates.
Usage: python tools/build_login_bg.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "art" / "login_screen" / "grok_v2"
LAYERS = PACK / "layers"
SPR = LAYERS / "sprites"
OUT = ROOT / "client" / "modules" / "client_background" / "img"
W, H = 1920, 1080
MILL_HUB, MILL_R = (665, 716), 42        # the windmill on the plains (layer 07; its sail tips reach into layer 05)
MILL_BODY = (655, 672, 714, 770)         # x0, x1, y0, y1 of the mill house, kept as painted
HAZE = (226, 206, 160)                   # rocks behind the spire are tinted toward this (Grok's dim rule)


def layer(n):
    return Image.open(next(LAYERS.glob(f"{n:02d}_*.png"))).convert("RGBA")


def sprite(name):
    return Image.open(SPR / name).convert("RGBA")


def stack(parts):
    acc = Image.new("RGBA", (W, H))
    for p in parts:
        acc.alpha_composite(layer(p) if isinstance(p, int) else p)
    return acc


def remove_sails(img: Image.Image) -> Image.Image:
    """Paint the windmill's sails out: inside a disc round the hub, each row is blended between the picture just
    left and right of the disc (the fields run in horizontal bands); the mill house stays."""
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


def banner_frames(n=22, amp=6.0, k=0.02):
    """Grok's banner sway: dx(y) = amp * (y - top)/h * sin(2*pi*t/T - k*(y - top)), crossbar pinned; one loop."""
    cloth = layer(18)
    x0, y0, x1, y1 = cloth.getbbox()
    pad = int(amp) + 2
    box = (x0 - pad, y0, x1 + pad, y1)
    src = np.array(cloth.crop(box))
    h = y1 - y0
    frames = []
    for i in range(n):
        ph = 2 * math.pi * i / n
        out = np.zeros_like(src)
        for r in range(h):
            dx = int(round(amp * r / h * math.sin(ph - k * r)))
            out[r] = np.roll(src[r], dx, axis=0)
        frames.append(Image.fromarray(out))
    return box[0], box[1], frames


CLOTH = {   # Jay (2026-11-28): "turn down the wave on the heros clothing, and stop it on the knights all together.
            # thats metal, not suppose to move." Columns of the hero sprite, hem sway in pixels, phase.
    "archer": ((150, 212), 1.5, 1.6),
    "mage": ((254, 346), 2.5, 3.4),
    "healer": ((380, 461), 2.2, 4.9),
}


def hero_frames(n=16):
    """Gentler cloth than Grok's loop, and the knight's armour stays still. Grok's frames show which pixels are
    cloth (the ones that ever change); those rows of tabard and robe sway sideways, more toward the hem, from Grok's
    still frame. Everything else (bodies, staffs, bow, the knight) is the still frame."""
    from scipy import ndimage
    f = [np.array(sprite(f"hero_cloth_f{i}.png")) for i in range(6)]
    base = f[0]
    changed = np.zeros(base.shape[:2], bool)
    for g in f[1:]:
        changed |= np.abs(g.astype(int) - base.astype(int)).sum(2) > 0
    frames = []
    masks = {}
    for name, ((c0, c1), amp, ph) in CLOTH.items():
        m = np.zeros_like(changed)
        m[:, c0:c1] = changed[:, c0:c1]
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2)) & (base[..., 3] > 0)
        rows = np.where(m.any(1))[0]
        masks[name] = (m, rows[0], rows[-1], amp, ph)
    for i in range(n):
        t = 2 * math.pi * i / n
        out = base.copy()
        for m, top, hem, amp, ph in masks.values():
            out[m] = 0
        for m, top, hem, amp, ph in masks.values():
            for y in range(top, hem + 1):
                xs = np.where(m[y])[0]
                if not len(xs):
                    continue
                k = (y - top) / max(hem - top, 1)
                dx = int(round(amp * k * math.sin(t + ph - k * 1.5)))
                dst = np.clip(xs + dx, 0, base.shape[1] - 1)
                out[y, dst] = base[y, xs]
        frames.append(Image.fromarray(out))
    return frames


def dragon_frames(n=8):
    """Grok's distant dragon with its wings beating: the wings (everything above the shoulders, not the head or the
    tail tip) fold down toward the shoulder line and back up."""
    img = layer(4)
    img = img.crop(img.getbbox())
    a = np.array(img)
    h, w = a.shape[:2]
    pivot = 52                                    # the shoulder line in the sprite
    yy, xx = np.mgrid[0:h, 0:w]
    wing = (a[..., 3] > 0) & (yy < pivot) & ~((xx < 34) & (yy > 38)) & ~((xx > 138) & (yy > 42))
    body = a.copy()
    body[wing] = 0
    wings = a.copy()
    wings[~wing] = 0
    frames = []
    for i in range(n):
        fold = 0.5 + 0.5 * math.cos(2 * math.pi * i / n)          # 1 = wings up as painted, 0 = folded flat
        f = 0.12 + 0.88 * fold
        out = np.zeros_like(a)
        for yd in range(pivot):
            ys = int(round(pivot - (pivot - yd) / f))
            if 0 <= ys < pivot:
                out[yd] = wings[ys]
        rest = Image.fromarray(out)
        rest.alpha_composite(Image.fromarray(body))
        frames.append(rest)
    return frames


def crop(img):
    """Trim an image to what it draws; returns (image, x, y)."""
    bb = img.getbbox()
    return img.crop(bb), bb[0], bb[1]


def strip(img):
    """Trim a seamless tile to the rows it draws (full width, so it still tiles)."""
    a = np.array(img)[..., 3]
    rows = np.where(a.max(1) > 0)[0]
    y0, y1 = int(rows[0]), int(rows[-1]) + 1
    return img.crop((0, y0, W, y1)), y0, y1 - y0


def dimmed(img, dim):
    a = np.array(img).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - 0.30 * dim) + np.array(HAZE) * 0.20 * dim
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def padded(img, size):
    out = Image.new("RGBA", (size, size))
    out.alpha_composite(img, ((size - img.width) // 2, (size - img.height) // 2))
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    man = json.loads((PACK / "manifest.json").read_text())
    lua = ["-- Generated by tools/build_login_bg.py from Grok's login pack v2 (art/login_screen/grok_v2/).",
           "-- Positions are pixels of the 1920x1080 picture. LAYERS is back to front.", "LAYERS = {"]

    def save(img, name):
        img.save(OUT / f"{name}.png", optimize=True)

    def static(img, name):
        img, x, y = crop(img)
        save(img, name)
        lua.append(f"  {{ kind = 'static', img = '{name}', x = {x}, y = {y}, w = {img.width}, h = {img.height} }},")

    def pulse(img, name, lo, hi, power=1.0, clock="shared", grow=0, cx=0, cy=0, period=0):
        img, x, y = crop(img)
        save(img, name)
        lua.append(f"  {{ kind = 'pulse', img = '{name}', x = {x}, y = {y}, w = {img.width}, h = {img.height}, "
                   f"lo = {lo}, hi = {hi}, power = {power}, clock = '{clock}', period = {period}, grow = {grow}, "
                   f"cx = {cx}, cy = {cy} }},")

    def drift(img, name, speed, breathe=0):
        img, y, h = strip(img)
        save(img, name)
        lua.append(f"  {{ kind = 'drift', img = '{name}', y = {y}, h = {h}, speed = {speed}, breathe = {breathe} }},")

    def frames(imgs, name, x, y, fps):
        for i, f in enumerate(imgs):
            save(f, f"{name}{i:02d}")
        lua.append(f"  {{ kind = 'frames', img = '{name}', x = {x}, y = {y}, w = {imgs[0].width}, "
                   f"h = {imgs[0].height}, frames = {len(imgs)}, fps = {fps} }},")

    save(layer(1).convert("RGB"), "sky")
    lua.append("  { kind = 'static', img = 'sky', x = 0, y = 0, w = 1920, h = 1080 },")
    pulse(layer(2), "sun", 0.75, 1.0, clock="sun", period=7)
    drift(layer(3), "clouds", 6)
    lua.append("  { kind = 'birds' },")
    dragon = dragon_frames()
    for i, f in enumerate(dragon):
        save(f, f"dragon{i}")
    lua.append(f"  {{ kind = 'dragon', w = {dragon[0].width}, h = {dragon[0].height}, frames = {len(dragon)} }},")
    static(remove_sails(layer(5)), "mountains")
    drift(layer(6), "haze", 10)
    static(remove_sails(layer(7)), "plains")
    mx, my, mill = sail_frames()
    frames(mill, "mill", mx, my, 12)
    lua.append("  { kind = 'rocks', side = 'back' },")
    static(layer(9), "spire")
    pulse(layer(10), "glow", 0.10, 1.0)
    pulse(layer(11), "bloom", 0.0, 1.0, power=1.5)
    crys = man["layers"][[l["z"] for l in man["layers"]].index(11.5)]["anim"]
    cg = sprite("crystal_glow.png")
    save(cg, "crystal")
    bx, by = crys["box_px"][:2]
    lua.append(f"  {{ kind = 'pulse', img = 'crystal', x = {bx}, y = {by}, w = {cg.width}, h = {cg.height}, lo = 0, "
               f"hi = 1, power = 1, clock = 'shared', period = 0, grow = 0.12, cx = {crys['crystal_px'][0]}, "
               f"cy = {crys['crystal_px'][1]} }},")
    lua.append("  { kind = 'rocks', side = 'front' },")
    lua.append("  { kind = 'sparks' },")
    static(layer(13), "town")
    lua.append("  { kind = 'smoke' },")
    drift(layer(14), "mist", 16, breathe=9)
    static(stack([15, 17]), "foreground")
    hb = man["heroes_cloth"]["box_px"]
    frames(hero_frames(), "heroes", hb[0], hb[1], 8)
    fx, fy, flag = banner_frames()
    frames(flag, "flag", fx, fy, 10)
    lua.append("  { kind = 'motes' },")
    lua.append("  { kind = 'petals' },")
    static(layer(19), "vignette")
    pulse(layer(20), "logoglow", 0.12, 1.0)
    static(layer(21), "logo")
    lua.append("}")

    # the orbiting rocks: one picture for the near side, a darker hazier one for the far side
    lua.append("ROCKS = {")
    for i, r in enumerate(man["orbit"]["rocks"], 1):
        img = sprite(Path(r["sprite"]).name)
        save(dimmed(img, 0.25), f"rock{i:02d}")
        save(dimmed(img, 0.80), f"rock{i:02d}b")
        lua.append(f"  {{ img = 'rock{i:02d}', w = {img.width}, h = {img.height}, cx = {r['cx']}, cy = {r['cy']}, "
                   f"rx = {r['rx']}, ry = {r['ry']}, phase = {math.radians(r['phase_deg']):.4f}, "
                   f"period = {r['period_ms'] / 1000:.3f}, scale = {r['base_scale']} }},")
    lua.append("}")

    # small sprites for the particles (petals and leaves padded to one size so frames line up)
    for i in range(4):
        save(sprite(f"bird_{i}.png"), f"bird{i}")
        save(padded(sprite(f"petal_{i}.png"), 6), f"petal{i}")
        save(padded(sprite(f"leaf_{i}.png"), 6), f"leaf{i}")
    for i in range(3):
        save(sprite(f"smoke_puff_{i}.png"), f"smoke{i}")
    for n in ("spark_cyan_small", "spark_cyan_big", "mote_gold_small", "mote_gold_big"):
        save(sprite(f"{n}.png"), n)
    smoke = man["layers"][[l["z"] for l in man["layers"]].index(13.5)]["anim"]["emitters_px"]
    rings = man["layers"][[l["z"] for l in man["layers"]].index(10)]["anim"]["rings"]
    lua.append("SMOKE = { " + ", ".join(f"{{ {x}, {y} }}" for x, y in smoke) + " }")
    lua.append("RINGS = { " + ", ".join(f"{{ cx = {r['cx']}, cy = {r['cy']}, rx = {r['rx']}, ry = {r['ry']} }}"
                                        for r in rings) + " }")
    lua.append(f"CRYSTAL = {{ {crys['crystal_px'][0]}, {crys['crystal_px'][1]} }}")
    (OUT.parent / "layers.lua").write_text("\n".join(lua) + "\n")
    print(f"{len(list(OUT.glob('*.png')))} images written to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
