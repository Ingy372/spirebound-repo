#!/usr/bin/env python3
"""Turn Jay's pixel-art login video (made with Grok from the pixel-art picture, camera locked) into a true pixel-art
loop for the client.

Jay, 2026-12-08: "i think the login screen would look better drawn in tibia pixel art instead of so realistic"; on the
video: "that has a hard reset that happens. can you clean it up so that it looks a little more seamless".

Grok's video only looks like pixel art: its pixels are uneven, slightly blurred and shimmer from frame to frame, and
its last frame does not match its first. This makes it real:
  1. the last second is cross-faded into the first, so the loop has no jump;
  2. every other frame is kept (12 a second, the pace of pixel animation);
  3. each frame goes onto one exact grid, 640 x 360, shown at 3x on a 1080p screen;
  4. one fixed palette for the whole loop (no colour appears in one frame only);
  5. pixels that barely change over the loop are frozen to one colour (stone, mountains and ground stop
     shimmering), and a moving pixel keeps its colour until the picture really changes (no flicker between two
     near colours).

Usage: python tools/make_login_pixel_loop.py [clip] [colours] [fade_frames]
  -> .local/scratch/login/pixel_loop.mp4 (three loops at full size) and pixel_loop_frames/000.png ...
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".local" / "scratch" / "login"
GW, GH = 640, 360
FADE, STEP = 24, 2
FREEZE, HOLD = 20.0, 16.0             # colour distances: frozen below FREEZE over the whole loop; HOLD = hysteresis


def main():
    clip = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art" / "login" / "pixel_clip_v1.mp4"
    colours = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    fade = int(sys.argv[3]) if len(sys.argv) > 3 else FADE      # frames blended at the join; fewer for a clip made to loop
    v = cv2.VideoCapture(str(clip))
    fps = v.get(cv2.CAP_PROP_FPS)
    src = []
    while True:
        ok, f = v.read()
        if not ok:
            break
        src.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32))
    n = len(src) - fade
    loop = []
    for k in range(n):
        if k < fade:
            w = k / fade
            w = w * w * (3 - 2 * w)
            loop.append(src[k] * w + src[n + k] * (1 - w))
        else:
            loop.append(src[k])
    loop = loop[::STEP]
    # onto the grid: area-average down to 640 wide, then pad top and bottom to 360 rows by repeating the edge rows
    small = []
    for f in loop:
        s = cv2.resize(f, (GW, round(f.shape[0] * GW / f.shape[1])), interpolation=cv2.INTER_AREA)
        pad = GH - s.shape[0]
        if pad > 0:
            s = np.vstack([np.repeat(s[:1], pad // 2, 0), s, np.repeat(s[-1:], pad - pad // 2, 0)])
        small.append(s[:GH])
    stack = np.stack(small)                                   # frames, rows, columns, 3
    # freeze what barely changes: its colour is the median over the loop
    med = np.median(stack, axis=0)
    spread = np.percentile(np.sqrt(((stack - med) ** 2).sum(axis=3)), 90, axis=0)   # ignore a stray frame or two
    frozen = spread < FREEZE
    frozen = cv2.erode(frozen.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)   # leave moving edges free
    # one palette for the loop, from the still parts and a spread of frames
    mosaic = np.vstack([med] + [stack[i] for i in range(0, len(stack), max(1, len(stack) // 6))])
    pal_img = Image.fromarray(mosaic.clip(0, 255).astype(np.uint8)).quantize(colors=colours, method=Image.MAXCOVERAGE,
                                                                             dither=Image.NONE)
    pal = np.array(pal_img.getpalette()[:colours * 3], dtype=np.float32).reshape(-1, 3)

    def nearest(img):
        d = ((img[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(axis=3)
        return d.argmin(axis=2)

    still = nearest(med)
    out, prev = [], None
    for f in stack:
        idx = nearest(f)
        if prev is not None:                                  # keep the old colour unless the picture moved away
            keep = np.sqrt(((f - pal[prev]) ** 2).sum(axis=2)) < HOLD
            idx = np.where(keep, prev, idx)
        idx = np.where(frozen, still, idx)
        prev = idx
        out.append(pal[idx].astype(np.uint8))
    (OUT / "pixel_loop_frames").mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(out):
        Image.fromarray(f).save(OUT / "pixel_loop_frames" / f"{i:03d}.png")
    video = cv2.VideoWriter(str(OUT / "pixel_loop.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps / STEP, (GW * 3, GH * 3))
    for _ in range(3):
        for f in out:
            video.write(cv2.cvtColor(cv2.resize(f, (GW * 3, GH * 3), interpolation=cv2.INTER_NEAREST),
                                     cv2.COLOR_RGB2BGR))
    video.release()
    print(f"{len(src)} frames in; loop of {len(out)} frames at {fps / STEP:.0f} a second ({len(out) * STEP / fps:.1f} s), "
          f"{GW}x{GH}, {colours} colours, {frozen.mean() * 100:.0f}% of the picture frozen")


if __name__ == "__main__":
    main()
