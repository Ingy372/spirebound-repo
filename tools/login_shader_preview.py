#!/usr/bin/env python3
"""The login screen as a living painting: a prototype of the shader the client will run, done with numpy so Jay can
judge the motion before it is built into the client.

Jay, 2026-12-08, on the first version (sprites and glows laid over a still picture): "it really reminds of me of a
1990's Christmas game (the level of motion and animation). i need players to see this screen and lose their mind at
the adventure thats in front of them."

So nothing is laid on top any more. The picture itself moves, every pixel, every frame:
  - a camera that slowly pushes toward the tower, with real depth (the ridge and climbers slide against the valley,
    the valley against the sky);
  - the storm turning round the summit (the cloud itself flows along a vortex, not a strip sliding past);
  - the star map rotating in its own tilted plane, its core pulsing, light rays sweeping down from it;
  - water running down the falls, mist flowing through the valley;
  - cloaks, hair and grass moving in the wind;
  - windows and town lights flickering as light, the mage's flame flaring; sparks and fireflies.
Each step below is written the way the fragment shader will do it (sample the picture at a moved position).

Usage: python tools/login_shader_preview.py [seconds] [fps]  -> .local/scratch/login/login_living.mp4
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art" / "login" / "master_16x9.jpg"
OUT = ROOT / ".local" / "scratch" / "login"
W, H = 1280, 720
S = W / 1920.0                                   # all positions below are in the 1920x1080 picture

STAR, STAR_RX, STAR_RY = (1065, 112), 380.0, 135.0
FLAME = (722, 832)
TOWER = [(1040, 138), (1100, 138), (1150, 230), (1182, 330), (1232, 430), (1292, 500), (1335, 560), (1405, 600),
         (1520, 705), (690, 705), (780, 620), (850, 560), (902, 500), (950, 400), (985, 300), (1002, 220)]
FRONT = [(0, 828), (300, 850), (312, 782), (398, 742), (424, 690), (462, 684), (484, 740), (522, 760), (544, 714),
         (584, 714), (602, 760), (628, 742), (642, 790), (664, 764), (702, 770), (738, 818), (760, 800), (790, 780),
         (816, 790), (826, 762), (848, 768), (842, 850), (838, 962), (1000, 1002), (1300, 1080), (0, 1080)]
FALLS = [(848, 648, 968, 726), (878, 726, 962, 804), (788, 728, 832, 784), (1138, 656, 1262, 704),
         (1328, 598, 1402, 692)]
CLOTH = [[(318, 770), (420, 745), (470, 800), (462, 880), (400, 870), (330, 860)],          # the knight's cape
         [(488, 790), (560, 760), (604, 800), (598, 890), (500, 885)],                      # the ranger's cloak
         [(648, 770), (690, 768), (700, 830), (650, 835)],                                  # the mage's hair
         [(606, 870), (700, 850), (722, 925), (615, 932)],                                  # her robe's hem
         [(768, 790), (802, 788), (806, 850), (766, 852)],                                  # the healer's hair
         [(726, 890), (830, 880), (836, 955), (730, 952)]]                                  # her robe's hem


def mask(draw_fn, feather):
    m = Image.new("L", (1920, 1080), 0)
    draw_fn(ImageDraw.Draw(m))
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    return np.asarray(m.resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0


def tile_noise(n, beta, seed):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((n, n)))
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None, :]
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1
    v = np.real(np.fft.ifft2(f / k ** beta))
    v -= v.min()
    return (v / v.max()).astype(np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 16
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    OUT.mkdir(parents=True, exist_ok=True)
    base = np.asarray(Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS), dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xx / S, yy / S                                    # picture coordinates of every pixel

    tower = mask(lambda d: d.polygon(TOWER, fill=255), 6)
    front = mask(lambda d: d.polygon(FRONT, fill=255), 4)
    falls = mask(lambda d: [d.rectangle(b, fill=255) for b in FALLS], 6)
    cloth = mask(lambda d: [d.polygon(p, fill=255) for p in CLOTH], 9)
    lum = base @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    sat = base.max(axis=2) - base.min(axis=2)
    falls *= smooth(0.45, 0.75, lum) * smooth(0.30, 0.12, sat)
    sky = smooth(610, 540, Y) * (1 - tower) * (1 - front)
    valley = smooth(590, 660, Y) * smooth(860, 760, Y) * (1 - front) * (1 - tower * 0.6)
    grass = front * smooth(850, 930, Y) * (1 - cloth)
    r, g, b = base[..., 0], base[..., 1], base[..., 2]
    warm = ((r > 0.66) & (g > 0.41) & (b < 0.59) & (r - b > 0.27)).astype(np.float32)
    warm *= np.maximum(tower * (Y > 290), (Y > 690) * (X > 860)) * (1 - front)
    warm = cv2.GaussianBlur(warm, (0, 0), 1.6)
    # depth: 0 the far sky, 1 the grass at the viewer's feet
    depth = np.where(Y > 600, 0.22 + 0.33 * (Y - 600) / 480.0, 0.0).astype(np.float32)
    depth = depth * (1 - tower) + 0.30 * tower
    depth = depth * (1 - front) + (0.80 + 0.20 * smooth(700, 1080, Y)) * front
    depth = cv2.GaussianBlur(depth, (0, 0), 2.5)

    ex, ey = (X - STAR[0]) / STAR_RX, (Y - STAR[1]) / STAR_RY
    erad = np.sqrt(ex * ex + ey * ey)
    star_m = smooth(1.12, 0.80, erad) * (1 - tower)
    # the map turns without dragging the tower's top round with it: paint the tower out of the turning copy
    hole = (mask(lambda d: d.polygon(TOWER, fill=255), 0) > 0.02).astype(np.uint8) * 255
    hole = cv2.dilate(hole, np.ones((9, 9), np.uint8)) * (erad < 1.3).astype(np.uint8)
    keep = (hole == 0).astype(np.float32)
    fill = cv2.GaussianBlur(base * keep[..., None], (0, 0), 22) / (cv2.GaussianBlur(keep, (0, 0), 22)[..., None] + 1e-4)
    soft = cv2.GaussianBlur(keep, (0, 0), 4)[..., None]
    skyonly = base * soft + fill * (1 - soft)
    dxs, dys = X - STAR[0], (Y - STAR[1]) * 2.4              # the storm turns in the same tilted plane
    rs = np.sqrt(dxs * dxs + dys * dys) + 1
    spd = (15.0 * np.exp(-rs / 700.0) + 4.0) * sky           # picture pixels a second
    flow_x = (-dys / rs) * spd + 7.0 * valley
    flow_y = (dxs / rs) * spd / 2.4 + 46.0 * falls
    ang = np.arctan2(Y - STAR[1], X - STAR[0])
    rdist = np.sqrt((X - STAR[0]) ** 2 + (Y - STAR[1]) ** 2)
    n1, n2 = tile_noise(512, 1.8, 3), tile_noise(512, 2.2, 9)
    cell = np.random.default_rng(4).uniform(0, 6.28, (H // 4 + 1, W // 4 + 1)).astype(np.float32)
    cell_ph = cell[(yy // 4).astype(int), (xx // 4).astype(int)]
    cell_sp = 1.5 + 2.5 * np.cos(cell_ph * 7.0) ** 2
    rng = np.random.default_rng(12)
    flies = rng.uniform(0, 1, (70, 5))                       # x, y, phase, speed, size
    sparks = rng.uniform(0, 1, (60, 5))
    vig = 1 - 0.55 * smooth(0.70, 1.45, np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2))

    def tex(img, px, py, wrap=False):
        return cv2.remap(img, (px * S).astype(np.float32), (py * S).astype(np.float32), cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE)

    def noise(img, u, v):
        return cv2.remap(img, (u % 512).astype(np.float32), (v % 512).astype(np.float32), cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_WRAP)

    video = cv2.VideoWriter(str(OUT / "login_living.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    PERIOD = 3.0
    for n in range(int(seconds * fps)):
        t = n / fps
        # wind in cloth and grass: the source position slides sideways, more toward the loose ends
        gust = 0.6 + 0.4 * math.sin(t * 0.7)
        wob = noise(n1, X * 0.6 + t * 60, Y * 0.6) - 0.5
        sx = X + cloth * (5.0 * np.sin(t * 2.6 + Y * 0.045 + X * 0.03) + 6.0 * wob) * gust \
            + grass * 2.2 * np.sin(t * 3.1 + X * 0.07 + wob * 9)
        sy = Y + cloth * 2.0 * np.cos(t * 2.1 + X * 0.05) * gust
        # flowing cloud, water and mist: two samples a half period apart, cross-faded (a flow map)
        p0, p1 = (t / PERIOD) % 1.0, (t / PERIOD + 0.5) % 1.0
        c0 = tex(base, sx - flow_x * PERIOD * (p0 - 0.5), sy - flow_y * PERIOD * (p0 - 0.5))
        c1 = tex(base, sx - flow_x * PERIOD * (p1 - 0.5), sy - flow_y * PERIOD * (p1 - 0.5))
        col = c0 + (c1 - c0) * abs(2 * p0 - 1)
        # the star map turns in its plane
        a = -t * math.radians(5.0)
        rx_, ry_ = ex * math.cos(a) - ey * math.sin(a), ex * math.sin(a) + ey * math.cos(a)
        rot = tex(skyonly, STAR[0] + rx_ * STAR_RX, STAR[1] + ry_ * STAR_RY)
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.2)
        lines = np.clip(rot - cv2.GaussianBlur(rot, (0, 0), 3), 0, 1)
        col = col + (rot - col) * star_m[..., None] + lines * star_m[..., None] * (0.8 + 1.6 * pulse) \
            * (0.5 + 0.5 * np.cos(erad * 16 - t * 3.0))[..., None]
        # light: rays from the star, its core, the windows, the flame
        rays = (noise(n2, ang * 420 + t * 9, rdist * 0.02) * noise(n1, ang * 700 - t * 6, rdist * 0.015)) ** 2
        rays *= np.exp(-rdist / 420.0) * (1 - front) * 1.1 * (0.7 + 0.3 * pulse) * smooth(20, 90, rdist)
        core = np.exp(-(rdist / 30.0) ** 2) * (0.35 + 0.45 * pulse) + np.exp(-(rdist / 130.0) ** 2) * 0.10
        col += rays[..., None] * np.array([0.55, 0.80, 1.0], dtype=np.float32)
        col += core[..., None] * np.array([0.75, 0.92, 1.0], dtype=np.float32)
        tw = 0.5 + 0.5 * np.sin(t * cell_sp + cell_ph)
        col += (warm * (0.15 + 0.85 * tw))[..., None] * np.array([1.0, 0.72, 0.36], dtype=np.float32) * 0.55
        fl = 0.6 + 0.4 * math.sin(t * 13) * math.sin(t * 7.3)
        fd = np.sqrt((X - FLAME[0]) ** 2 + (Y - FLAME[1]) ** 2)
        col += ((np.exp(-(fd / 16.0) ** 2) * 0.7 + np.exp(-(fd / 85.0) ** 2) * 0.14) * fl)[..., None] \
            * np.array([1.0, 0.70, 0.32], dtype=np.float32)
        glow = 0.5 + 0.5 * math.sin(2 * math.pi * t / 9.0)
        col += (smooth(0.55, 0.9, lum) * sky * 0.10 * glow)[..., None] * np.array([1.0, 0.75, 0.5], dtype=np.float32)
        # mist rolling through the valley, thicker in the hollows
        m = noise(n2, X * 0.35 - t * 16, Y * 0.9 + t * 3) * noise(n1, X * 0.22 - t * 9, Y * 0.5)
        col += (np.array([0.80, 0.85, 0.92], dtype=np.float32) - col) * (smooth(0.22, 0.55, m) * valley * (1 - 0.8 * smooth(1040, 1120, X) * smooth(1660, 1580, X)) * 0.34)[..., None]
        # sparks rising through the star map and fireflies over the ridge
        dots = np.zeros((H, W, 3), dtype=np.float32)
        for fx, fy, ph, sp, sz in flies:
            px_ = (fx * 1150 + 14 * math.sin(t * (0.4 + sp) + ph * 9)) * S
            py_ = (760 + fy * 300 + 10 * math.sin(t * (0.6 + sp * 0.7) + ph * 5)) * S
            k = max(0.0, math.sin(t * (0.8 + sp * 1.5) + ph * 20)) ** 2
            cv2.circle(dots, (int(px_), int(py_)), 1 + int(sz * 1.6), (1.0 * k, 0.85 * k, 0.4 * k), -1, cv2.LINE_AA)
        for fx, fy, ph, sp, sz in sparks:
            life = (t * (0.10 + 0.12 * sp) + ph) % 1.0
            a2 = fx * 6.28
            px_ = (STAR[0] + math.cos(a2) * STAR_RX * (0.2 + 0.7 * fy) + 20 * math.sin(life * 9 + ph * 7)) * S
            py_ = (STAR[1] + math.sin(a2) * STAR_RY * (0.2 + 0.7 * fy) + 60 - 190 * life) * S
            k = math.sin(life * math.pi) ** 2 * (0.5 + 0.5 * pulse)
            cv2.circle(dots, (int(px_), int(py_)), 1 + int(sz * 1.4), (0.6 * k, 0.9 * k, 1.0 * k), -1, cv2.LINE_AA)
        col += cv2.GaussianBlur(dots, (0, 0), 1.2) * 1.6 + cv2.GaussianBlur(dots, (0, 0), 5) * 1.2
        # the camera: a slow push toward the tower; near things slide more than far ones
        z = 1.045 + 0.035 * math.sin(2 * math.pi * t / 22.0 - 1.2)
        pan_x, pan_y = 16.0 * math.sin(2 * math.pi * t / 22.0), 6.0 * math.sin(2 * math.pi * t / 11.0)
        k = (depth - 0.30) * 1.7
        cx, cy = 1065.0, 560.0
        col = tex(np.clip(col, 0, 1.5), cx + (X - cx) / z + pan_x * k, cy + (Y - cy) / z + pan_y * k)
        col = np.clip(col * vig[..., None], 0, 1)
        video.write(cv2.cvtColor((col * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        if n % fps == 0:
            print(f"{t:.0f}s", flush=True)
            if int(t) in (2, 9):
                Image.fromarray((col * 255).astype(np.uint8)).save(OUT / f"living_{int(t):02d}.jpg", quality=90)
    video.release()
    print("done", OUT / "login_living.mp4")


if __name__ == "__main__":
    main()
