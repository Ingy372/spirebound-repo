#!/usr/bin/env python3
"""Build the animated login-screen background from Jay's picture (art/login_screen/source_grok.png).

Jay (2026-11-28): "this is the image i would like to use for the background on the client. can you clean it up,
animate it so the background is alive, above the heroes add spirebound like whats in the current set up, and
remove the excess art that grok put in there of the login box, box around the login box, and stamp".

Jay's animation wishes (same day): rocks orbiting the spire slowly, the blue rings glowing brighter and dimmer with
the pulsing beam on top, the mist moving over the forest and mountains, the flag flowing, the windmill turning, a
slight magical sparkle across the screen and the adventurers' clothes alive.

Steps:
  1. clean: paint out Grok's fake login box, the dashed "calm zone" box and its label, and the "version label" stamp
     (art/login_screen/clean.png);
  2. cut the moving parts out and fill the hole behind each one, so they can move without leaving a ghost: the
     floating rocks, the banner, the windmill sails (redrawn, turning), the four heroes (cloth sways, staffs and
     shields stay still); the spire is its own layer so rocks can pass behind it;
  3. make the extra layers: one glow per blue ring, the beacon, staff-orb glows, two strips of drifting mist, the
     foreground (flagpole and stones stand in front of the mist), sparkles and the "Spirebound" title with a shine;
  4. write the images to client/modules/client_background/img/ and layers.lua (positions in picture pixels), which
     client/modules/client_background/background.lua animates.

Needs the client fonts in .local/client (the title uses the client's own Martel font).
Usage: python tools/build_login_bg.py
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art" / "login_screen" / "source_grok.png"
OUT = ROOT / "client" / "modules" / "client_background" / "img"
FONT = ROOT / ".local" / "client" / "data" / "fonts" / "ttf" / "martel.ttf"
W, H = 1920, 1080
RNG = np.random.default_rng(7)


# ----------------------------------------------------------------------------------------------------- 1. clean
def dash_mask(a: np.ndarray) -> np.ndarray:
    """Pixels of Grok's dashed rectangle (2 px light dashes) and its 'calm zone' label."""
    L = a.mean(2)
    m = np.zeros(L.shape, bool)
    def strip(x0, x1, y0, y1, axis):
        sub = L[y0:y1, x0:x1]
        if axis == 0:   # vertical line: compare with columns 4 px left and right
            ref = np.minimum(L[y0:y1, x0 - 4:x1 - 4], L[y0:y1, x0 + 4:x1 + 4])
        else:
            ref = np.minimum(L[y0 - 4:y1 - 4, x0:x1], L[y0 + 4:y1 + 4, x0:x1])
        m[y0:y1, x0:x1] |= sub - ref > 12
    strip(657, 665, 296, 766, 0)      # left
    strip(1257, 1266, 296, 766, 0)    # right
    strip(657, 1266, 296, 303, 1)     # top
    strip(657, 1266, 757, 766, 1)     # bottom
    # the label: light text on sky
    box = L[302:321, 662:868]
    m[302:321, 662:868] |= box > np.median(box) + 14
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return m


def fill_rows(a: np.ndarray, x0: int, x1: int, y0: int, y1: int, pad: int = 6) -> None:
    """Fill a rectangle of plain sky by blending each row between the sky just left and just right of it."""
    left = a[y0:y1, x0 - pad:x0].mean(1)
    right = a[y0:y1, x1:x1 + pad].mean(1)
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    fill = left[:, None, :] * (1 - t) + right[:, None, :] * t
    # smooth vertically so single noisy rows don't streak, then add the picture's own fine grain back
    fill = cv2.GaussianBlur(fill.astype(np.float32), (1, 9), 0)
    fill += RNG.normal(0, 1.4, fill.shape[:2])[..., None]
    a[y0:y1, x0:x1] = np.clip(fill, 0, 255)


def blend_patch(a: np.ndarray, src: np.ndarray, x0, y0, feather=14) -> None:
    """Paste src at (x0, y0) with soft edges on all sides."""
    h, w = src.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]).astype(np.float32)
    al = np.clip(d / feather, 0, 1)[..., None]
    a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - al) + src * al


def clean(a: np.ndarray) -> np.ndarray:
    a = a.astype(np.float32)
    # the dashed box and its label first, so no dash gets copied into the box fill below
    m = dash_mask(a.astype(np.uint8))
    a = cv2.inpaint(np.clip(a, 0, 255).astype(np.uint8), m.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32)
    # Grok's login box (x 819-1101, y 397-684): sky above, hazy mountains and the plain's edge at the bottom.
    bx0, bx1, by0, by1 = 816, 1104, 394, 688
    sky_end = 612
    fill_rows(a, bx0, bx1, by0, sky_end + 20)
    # mountain band: the hazy far range only exists just left and just right of the box, so each half is the
    # mirror image of its neighbour (seamless at the box edges), meeting softly in the middle
    y = sky_end - 10
    band_h = by1 - y + 4
    half = (bx1 - bx0) // 2
    k = 48                                                         # half-width of the soft meeting in the middle
    lsrc = a[y:y + band_h, bx0 - half - k:bx0][:, ::-1]          # mirrored: column 0 = the column next to the box
    rsrc = a[y:y + band_h, bx1:bx1 + half + k][:, ::-1]           # mirrored: last column = the column next to the box
    n = bx1 - bx0
    lfull = np.zeros((band_h, n, 3), np.float32); lfull[:, :half + k] = lsrc
    rfull = np.zeros((band_h, n, 3), np.float32); rfull[:, half - k:] = rsrc[:, -(n - half + k):]
    t = np.clip((np.arange(n) - (half - k)) / (2 * k - 1), 0, 1)
    t = (t * t * (3 - 2 * t))[None, :, None]
    band = lfull * (1 - t) + rfull * t
    v = np.clip((np.arange(band_h) - 2) / 14.0, 0, 1)[:, None, None]
    v = np.minimum(v, np.clip((band_h - 1 - np.arange(band_h)) / 3.0, 0, 1)[:, None, None])
    a[y:y + band_h, bx0:bx1] = a[y:y + band_h, bx0:bx1] * (1 - v) + band * v
    # the "version label" stamp, bottom right: copy meadow from just left of it
    sx0, sy0 = 1794, 1058
    pw = W - sx0 + 10
    patch = a[sy0 - 4:H, sx0 - 10 - pw:sx0 - 10].copy()
    blend_patch(a, patch, sx0 - 10, sy0 - 4, feather=6)
    a[sy0 + 2:H, sx0:W] = patch[6:, 10:]
    return np.clip(a, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------ 2. cut-outs and layers
CX = 1433                                     # the spire's axis
ROCKS = [  # floating rocks and debris (box around each); they orbit the spire
    (1170, 198, 1224, 272), (1172, 352, 1276, 504), (1568, 229, 1656, 366), (1632, 464, 1708, 584),
    (1297, 572, 1340, 628), (1562, 614, 1600, 664),
    (1512, 108, 1532, 130), (1672, 171, 1694, 196), (1247, 327, 1269, 353), (1160, 524, 1181, 546),
]


def grabcut(img, rect, it=6):
    x0, y0, x1, y1 = rect
    m = np.zeros(img.shape[:2], np.uint8)
    bg = np.zeros((1, 65), np.float64)
    fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(img[..., ::-1].copy(), m, (x0, y0, x1 - x0, y1 - y0), bg, fg, it, cv2.GC_INIT_WITH_RECT)
    return (m == 1) | (m == 3)


def small_mask(img, rect):
    """Debris too small for grabCut: everything in the box that differs from the sky around it."""
    x0, y0, x1, y1 = rect
    sub = img[y0:y1, x0:x1].astype(np.float32)
    edge = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]])
    d = np.abs(sub - np.median(edge, 0)).sum(2)
    m = np.zeros(img.shape[:2], bool)
    m[y0:y1, x0:x1] = d > 40
    return m


def rgba(img, mask, x0, y0, x1, y1):
    out = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    out[..., :3] = img[y0:y1, x0:x1]
    out[..., 3] = mask[y0:y1, x0:x1] * 255
    return out


def save(arr, name):
    Image.fromarray(arr).save(OUT / name, optimize=True)


def tower_mask():
    """The spire as a tapering column (hand-measured edges, inset a little so no sky comes along)."""
    m = np.zeros((H, W), bool)
    for y in range(64, 704):
        t = (y - 85) / (690 - 85)
        lx = 1385 + (1330 - 1385) * t + 3
        rx = 1475 + (1535 - 1475) * t - 3
        if y < 85:   # the crown
            lx, rx = 1398, 1466
        m[y, int(lx):int(rx) + 1] = True
    return m


def ring_layers(a):
    """Each glowing blue ring around the spire as its own glow sprite (bottom ring first)."""
    f = a.astype(np.int32)
    zone = np.zeros((H, W), bool)
    zone[70:700, 1280:1590] = True
    m = zone & (f[..., 2] - f[..., 0] > 35) & (f[..., 2] > 205) & (f[..., 1] > 185)
    rows = np.where(m.sum(1) > 6)[0]
    bands, cur = [], [rows[0]]
    for r in rows[1:]:
        if r - cur[-1] > 3:
            bands.append(cur)
            cur = []
        cur.append(r)
    bands.append(cur)
    out = []
    for b in bands:
        y0, y1 = max(b[0] - 14, 0), min(b[-1] + 15, H)
        mm = np.zeros((H, W), bool)
        mm[y0:y1] = m[y0:y1]
        xs = np.where(mm.any(0))[0]
        if len(xs) < 40:
            continue
        x0, x1 = xs[0] - 16, xs[-1] + 17
        core = mm[y0:y1, x0:x1].astype(np.float32)
        halo = cv2.GaussianBlur(core, (0, 0), 4.0) * 2.2 + cv2.GaussianBlur(core, (0, 0), 1.4) * 1.2
        img = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
        img[..., :3] = np.array([150, 225, 255])
        img[..., :3] = img[..., :3] * (1 - core[..., None]) + np.array([235, 252, 255]) * core[..., None]
        img[..., 3] = np.clip(np.maximum(halo, core) * 255, 0, 255)
        out.append((x0, y0, img.astype(np.uint8)))
    out.sort(key=lambda r: -r[1])
    return out


def beam_layer():
    """The beacon at the spire's top: a bright star plus a beam reaching up off the screen."""
    w, h = 220, 150
    cx, cy = 110, 44                                   # (1433, 44) on the picture
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(xx - cx, (yy - cy) * 1.3)
    glow = np.exp(-(r / 26) ** 2) + 0.35 * np.exp(-(r / 60) ** 2)
    up = np.clip((cy + 30 - yy) / 30, 0, 1)
    beam = np.exp(-((xx - cx) / (3 + (cy - yy).clip(0) * 0.04)) ** 2) * up
    flare = np.exp(-((yy - cy) / 1.6) ** 2) * np.exp(-((xx - cx) / 70) ** 2) * 0.7
    al = np.clip(glow + beam * 0.9 + flare, 0, 1)
    core = np.clip(np.exp(-(r / 9) ** 2) + beam * 0.6, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = np.array([120, 210, 255]) * (1 - core[..., None]) + np.array([240, 252, 255]) * core[..., None]
    img[..., 3] = al * 255
    return 1433 - cx, 44 - cy, img.astype(np.uint8)


def soft_glow(size, rgb, power=1.0):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2
    r = np.hypot(xx - c, yy - c) / c
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = rgb
    img[..., 3] = np.clip(1 - r, 0, 1) ** (2.0 * power) * 255
    return img.astype(np.uint8)


def periodic_noise(h, w, scales, seed):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w))
    ky = np.fft.fftfreq(h)[:, None]
    kx = np.fft.fftfreq(w)[None, :]
    for s, amp in scales:
        f = np.fft.fft2(rng.normal(size=(h, w)))
        f *= np.exp(-(kx ** 2 * s ** 2 + ky ** 2 * (s * 0.45) ** 2) * 20)
        n = np.real(np.fft.ifft2(f))
        acc += (n - n.mean()) / (n.std() + 1e-9) * amp
    return acc


def mist_layer(h, profile, alpha, seed):
    """A strip of drifting mist, seamless left to right (it scrolls and wraps)."""
    n = periodic_noise(h, W, [(60, 1.0), (20, 0.5), (7, 0.2)], seed)
    n = np.clip((n - 0.1) / 1.6, 0, 1) ** 1.3
    img = np.zeros((h, W, 4), np.float32)
    img[..., :3] = np.array([238, 230, 214])
    img[..., 3] = np.clip(n * profile[:, None] * alpha * 255, 0, 255)
    return img.astype(np.uint8)


def row_fill_disc(a, cx, cy, r, keep):
    """Remove what is inside a disc by blending each row between the picture just left and right of it."""
    out = a.astype(np.float32).copy()
    for y in range(cy - r, cy + r + 1):
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        x0, x1 = cx - dx - 1, cx + dx + 1
        if x1 - x0 < 2:
            continue
        lc = out[y, x0 - 2:x0 + 1].mean(0)
        rc = out[y, x1:x1 + 3].mean(0)
        t = np.linspace(0, 1, x1 - x0)[:, None]
        row = lc * (1 - t) + rc * t
        k = ~keep[y, x0:x1]
        seg = out[y, x0:x1]
        seg[k] = row[k]
        out[y, x0:x1] = seg
    return np.clip(out, 0, 255).astype(np.uint8)


def windmill(a, base):
    hx, hy, r = 662, 717, 42
    body = np.zeros((H, W), bool)
    body[714:768, 653:670] = True
    plate = row_fill_disc(a, hx, hy, r, body)
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (xx - hx) ** 2 + (yy - hy) ** 2 <= r * r
    base[disc] = plate[disc]
    base[body & (yy >= 722)] = a[body & (yy >= 722)]
    # the sails are redrawn (cutting the painted ones out took bits of field with them): four lattice sails in the
    # painting's colours, drawn 4x big, turned, then shrunk back to crisp pixels
    dark, light, mid = (62, 50, 38), (178, 160, 124), (132, 114, 88)
    s = r + 4
    k = 4
    big = Image.new("RGBA", (2 * s * k, 2 * s * k))
    d = ImageDraw.Draw(big)
    c = s * k
    for q in range(4):
        def P(u, v):   # u along the sail (out from the hub), v across it; sail q points up, right, down, left
            ang = q * math.pi / 2
            return (c + (v * math.cos(ang) + u * math.sin(ang)) * k, c + (v * math.sin(ang) - u * math.cos(ang)) * k)
        d.polygon([P(0, -1), P(39, -1), P(39, 1), P(0, 1)], fill=dark)              # the stock
        d.polygon([P(9, 1), P(39, 1), P(39, 8), P(9, 8)], fill=light, outline=dark, width=k)
        for u in range(13, 39, 4):
            d.line([P(u, 1), P(u, 8)], fill=mid, width=k)
        d.line([P(9, 4.5), P(39, 4.5)], fill=mid, width=k)
    d.ellipse([c - 3 * k, c - 3 * k, c + 3 * k, c + 3 * k], fill=dark)
    spr = np.array(big)
    frames = []
    n = 60
    for i in range(n):
        M = cv2.getRotationMatrix2D((c, c), -90.0 * i / n, 1.0)    # the sails look the same every quarter turn
        rot = cv2.warpAffine(spr, M, spr.shape[1::-1], flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
        small = cv2.resize(rot, (2 * s, 2 * s), interpolation=cv2.INTER_AREA).astype(np.float32)
        al = small[..., 3:4]
        rgb = np.where(al > 0, small[..., :3] * 255 / np.maximum(al, 1), 0)
        out = np.zeros_like(small)
        out[..., :3] = rgb
        out[..., 3] = np.where(al[..., 0] > 110, 255, 0)
        frames.append(np.clip(out, 0, 255).astype(np.uint8))
    return hx - s, hy - s, frames


def banner(a, base):
    from scipy import ndimage
    x0, y0, x1, y1 = 176, 628, 300, 842
    f = a[y0:y1, x0:x1].astype(np.int32)
    red = (f[..., 0] > f[..., 1] * 1.45) & (f[..., 0] > 60) & (f[..., 0] > f[..., 2] * 1.2)
    red[:, :14] = False                              # keep the pole out
    red[:8] = False                                  # the crossbar stays put
    gold = (f[..., 0] > 150) & (f[..., 1] > 100) & (f[..., 2] < 120)
    m = ndimage.binary_fill_holes(red | (gold & ndimage.binary_dilation(red, iterations=6)))
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    full = np.zeros((H, W), bool)
    full[y0:y1, x0:x1] = m
    hole = cv2.dilate(full.astype(np.uint8), np.ones((5, 5), np.uint8))
    plate = cv2.inpaint(a, hole, 5, cv2.INPAINT_TELEA)
    base[hole > 0] = plate[hole > 0]
    cloth = rgba(a, full, x0, y0, x1, y1).astype(np.float32)
    top = np.where(m.any(1))[0][0]
    hh = m.shape[0] - top
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    s = np.clip((yy - top) / hh, 0, 1) ** 1.2
    frames = []
    n = 32
    for i in range(n):
        ph = 2 * math.pi * i / n
        wave = np.sin(ph - yy * 0.055 + xx * 0.025)
        dx = 5.5 * s * wave + 2.0 * s * np.sin(ph * 2 - yy * 0.09)
        dy = 1.2 * s * np.cos(ph - xx * 0.05)
        c = cv2.remap(cloth, (xx - dx).astype(np.float32), (yy - dy).astype(np.float32), cv2.INTER_NEAREST,
                      borderValue=(0, 0, 0, 0))
        shade = 1 + 0.16 * s * np.cos(ph - yy * 0.055 + xx * 0.025)
        c[..., :3] *= shade[..., None]
        frames.append(np.clip(c, 0, 255).astype(np.uint8))
    return x0, y0, frames


FOREGROUND = [(0, 700, 182, 1010), (296, 736, 446, 950)]   # the two standing stones on the left

HEROES = [  # (box, cloth band top, cloth band bottom, sway px, phase, cloth columns: shields and staffs stay still)
    ((600, 850, 690, 1006), 935, 985, 1.2, 0.0, (624, 688)),     # knight: tabard skirt
    ((690, 862, 775, 1006), 900, 975, 1.6, 1.7, (712, 764)),     # ranger: hood and tunic
    ((812, 850, 900, 1004), 870, 995, 2.2, 3.1, (812, 874)),     # mage: hat tip and robe
    ((896, 862, 990, 1004), 885, 995, 1.8, 4.4, (906, 966)),     # cleric: robe
]


def heroes(a, base):
    x0, y0, x1, y1 = 596, 846, 994, 1008
    masks = [grabcut(a, box, 5) for box, *_ in HEROES]
    allm = np.zeros((H, W), bool)
    for m in masks:
        allm |= m
    hole = cv2.dilate(allm.astype(np.uint8), np.ones((5, 5), np.uint8))
    plate = cv2.inpaint(a, hole, 4, cv2.INPAINT_TELEA)
    base[hole > 0] = plate[hole > 0]
    frames = []
    n = 24
    for i in range(n):
        ph = 2 * math.pi * i / n
        fr = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        for (box, b0, b1, amp, phase, (c0, c1)), m in zip(HEROES, masks):
            bx0, by0, bx1, by1 = box
            still = m.copy()
            still[:, c0:c1] = False                  # staff, shield: copied as they are
            ys_, xs_ = np.where(still[by0:by1, bx0:bx1])
            m = m.copy()
            m[:, :c0] = False
            m[:, c1:] = False
            for y in range(by0, by1):
                sh = 0
                if b0 <= y <= b1:
                    k = (y - b0) / max(b1 - b0, 1)
                    sh = int(round(amp * k * math.sin(ph + phase - k * 2.2)))
                row_m = m[y, bx0:bx1]
                src = a[y, bx0:bx1]
                if sh:
                    row_m = np.roll(row_m, sh)
                    src = np.roll(src, sh, axis=0)
                xs = np.where(row_m)[0]
                xs = xs[(xs >= c0 - bx0) & (xs < c1 - bx0)]   # cloth never lands on the staff or a neighbour
                fr[y - y0, bx0 - x0 + xs, :3] = src[xs]
                fr[y - y0, bx0 - x0 + xs, 3] = 255
            fr[ys_ + by0 - y0, xs_ + bx0 - x0, :3] = a[ys_ + by0, xs_ + bx0]
            fr[ys_ + by0 - y0, xs_ + bx0 - x0, 3] = 255
        frames.append(fr)
    return x0, y0, frames


def title_frames():
    font = ImageFont.truetype(str(FONT), 94)
    text = "Spirebound"
    pad = 30
    l, t, r, b = font.getbbox(text, stroke_width=4)
    w, h = r - l + pad * 2, b - t + pad * 2

    def draw(fill_img):
        m = Image.new("L", (w, h))
        ImageDraw.Draw(m).text((pad - l, pad - t), text, font=font, fill=255)
        st = Image.new("L", (w, h))
        ImageDraw.Draw(st).text((pad - l, pad - t), text, font=font, fill=255, stroke_width=4, stroke_fill=255)
        out = Image.new("RGBA", (w, h))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(st.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.75)))
        out.alpha_composite(sh, (0, 5))
        out.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (w, h), (22, 15, 10)).split(), st)))
        fi = fill_img.copy()
        fi.putalpha(m)
        out.alpha_composite(fi)
        return out

    yy = np.linspace(0, 1, h)[:, None, None]
    grad = (np.array([255, 246, 222]) * (1 - yy) + np.array([214, 184, 128]) * yy) * np.ones((1, w, 1))
    frames = [draw(Image.fromarray(grad.astype(np.uint8)))]
    xx = np.arange(w)[None, :]
    ys = np.arange(h)[:, None]
    n = 18
    for i in range(n):
        c = -120 + (w + 240) * i / (n - 1)
        band = np.exp(-(((xx - c) + (ys - h / 2) * 0.5) / 26.0) ** 2)[..., None]
        g = grad * (1 - band * 0.7) + np.array([255, 255, 255]) * band * 0.7
        frames.append(draw(Image.fromarray(g.astype(np.uint8))))
    return [np.array(f) for f in frames]


def sparkle():
    img = np.zeros((9, 9, 4), np.uint8)
    c = 4
    for d, al in [(3, 50), (2, 120), (1, 210), (0, 255)]:
        for (x, y) in [(c + d, c), (c - d, c), (c, c + d), (c, c - d)]:
            img[y, x] = (255, 250, 225, al)
    img[c, c] = (255, 255, 255, 255)
    return img


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    if not FONT.exists():
        print("needs the client fonts in .local/client (run windows/Install-Client.bat once)")
        return 1
    src = np.array(Image.open(SRC).convert("RGB"))
    a = clean(src)
    Image.fromarray(a).save(ROOT / "art" / "login_screen" / "clean.png")
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    base = a.copy()
    lua = ["-- Generated by tools/build_login_bg.py. Positions are in pixels of the 1920x1080 picture.", "LAYERS = {}"]

    # rocks: cut out, hole filled, each one a sprite that orbits the spire
    allrock = np.zeros((H, W), bool)
    lua.append("LAYERS.rocks = {")
    for i, r in enumerate(ROCKS):
        m = grabcut(a, r) if (r[2] - r[0]) > 30 else small_mask(a, r)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
        allrock |= m
        ys, xs = np.where(m)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        save(rgba(a, m, x0, y0, x1, y1), f"rock{i}.png")
        lua.append(f"  {{ img = 'rock{i}', x = {x0}, y = {y0}, w = {x1 - x0}, h = {y1 - y0} }},")
    lua.append("}")
    hole = cv2.dilate(allrock.astype(np.uint8), np.ones((5, 5), np.uint8))
    plate = cv2.inpaint(a, hole, 9, cv2.INPAINT_TELEA)
    base[hole > 0] = plate[hole > 0]

    # windmill, banner and heroes: animated frames that cover their own corner of the base
    mx, my, mframes = windmill(a, base)
    for i, f in enumerate(mframes):
        save(f, f"mill{i:02d}.png")
    bx, by, bframes = banner(a, base)
    for i, f in enumerate(bframes):
        save(f, f"flag{i:02d}.png")
    hx, hy, hframes = heroes(a, base)
    for i, f in enumerate(hframes):
        save(f, f"heroes{i:02d}.png")
    save(base, "base.png")

    # the foreground (flagpole and the standing stones on the left) sits in front of the drifting mist
    fg = np.zeros((H, W), bool)
    for rect in FOREGROUND:
        fg |= grabcut(base, rect, 5)
    pole = np.zeros((H, W), bool)
    pole[598:1000, 183:204] = True
    f = base.astype(np.int32)
    fg |= pole & (f.sum(2) < 330)
    ys, xs = np.where(fg)
    fx0, fy0, fx1, fy1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    save(rgba(base, fg, fx0, fy0, fx1, fy1), "foreground.png")

    tm = tower_mask()
    tm[allrock] = False
    ty0, ty1 = 60, 706
    txs = np.where(tm.any(0))[0]
    save(rgba(base, tm, txs[0], ty0, txs[-1] + 1, ty1), "tower.png")
    rings = ring_layers(a)
    for i, (x, y, img) in enumerate(rings):
        save(img, f"ring{i}.png")
    bmx, bmy, beam = beam_layer()
    save(beam, "beam.png")
    save(soft_glow(40, (120, 200, 255)), "orb_blue.png")
    save(soft_glow(30, (255, 170, 120)), "orb_warm.png")
    save(sparkle(), "sparkle.png")
    save(soft_glow(12, (255, 240, 200), 0.7), "mote.png")
    prof1 = np.sin(np.linspace(0, math.pi, 140)) ** 1.5
    save(mist_layer(140, prof1, 0.55, 11), "mist_far.png")
    prof2 = np.sin(np.linspace(0, math.pi, 150)) ** 1.4
    save(mist_layer(150, prof2, 0.6, 23), "mist_near.png")
    tf = title_frames()
    for i, f in enumerate(tf):
        save(f, f"title{i:02d}.png")
    th, tw = tf[0].shape[:2]

    def entry(name, x, y, w, h, extra=""):
        return f"{{ img = '{name}', x = {x}, y = {y}, w = {w}, h = {h}{extra} }}"
    lua.append(f"LAYERS.axis = {CX}")
    lua.append("LAYERS.tower = " + entry("tower", txs[0], ty0, txs[-1] + 1 - txs[0], ty1 - ty0))
    lua.append("LAYERS.rings = {")
    for i, (x, y, img) in enumerate(rings):
        lua.append("  " + entry(f"ring{i}", x, y, img.shape[1], img.shape[0]) + ",")
    lua.append("}")
    lua.append("LAYERS.beam = " + entry("beam", bmx, bmy, beam.shape[1], beam.shape[0]))
    lua.append("LAYERS.mill = " + entry("mill", mx, my, mframes[0].shape[1], mframes[0].shape[0], f", frames = {len(mframes)}, fps = 12"))
    lua.append("LAYERS.flag = " + entry("flag", bx, by, bframes[0].shape[1], bframes[0].shape[0], f", frames = {len(bframes)}, fps = 10"))
    lua.append("LAYERS.heroes = " + entry("heroes", hx, hy, hframes[0].shape[1], hframes[0].shape[0], f", frames = {len(hframes)}, fps = 7"))
    lua.append("LAYERS.orbs = { " + entry("orb_blue", 864, 837, 40, 40) + ", " + entry("orb_warm", 961, 866, 30, 30) + " }")
    lua.append("LAYERS.mist = { " + entry("mist_far", 0, 590, W, 140, ", speed = 7") + ", "
               + entry("mist_near", 0, 712, W, 150, ", speed = 13") + " }")
    lua.append("LAYERS.foreground = " + entry("foreground", fx0, fy0, fx1 - fx0, fy1 - fy0))
    lua.append("LAYERS.title = " + entry("title", 800 - tw // 2, 878 - th, tw, th, f", frames = {len(tf)}"))
    (OUT.parent / "layers.lua").write_text("\n".join(lua) + "\n")
    print(f"{len(list(OUT.glob('*.png')))} images written to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
