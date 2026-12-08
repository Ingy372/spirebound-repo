#!/usr/bin/env python3
"""Turn Jay's login-screen video (art/login/clip_v1.mp4, made with Grok from the picture he picked, camera locked)
into a seamless loop: the last second is cross-faded into the first, so the end runs into the start with no jump.

Jay, 2026-12-08, after two animated-still versions (the second "kinda gave me motion sickness"): "maybe we should
lean in the direction of a gif?"

Usage: python tools/make_login_loop.py [clip] [fade_frames]
  -> .local/scratch/login/login_loop.mp4 (the loop played three times, for judging the seam)
  -> .local/scratch/login/loop_frames/000.png ... (one loop, the frames the client build will use)
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".local" / "scratch" / "login"


def main():
    clip = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "art" / "login" / "clip_v1.mp4"
    fade = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    v = cv2.VideoCapture(str(clip))
    fps = v.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = v.read()
        if not ok:
            break
        frames.append(f)
    n = len(frames) - fade                                   # the loop's length
    loop = []
    for k in range(n):
        if k < fade:
            w = k / fade
            w = w * w * (3 - 2 * w)
            f = cv2.addWeighted(frames[k], w, frames[n + k], 1 - w, 0)
        else:
            f = frames[k]
        loop.append(f)
    h, w_ = loop[0].shape[:2]
    (OUT / "loop_frames").mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(loop):
        cv2.imwrite(str(OUT / "loop_frames" / f"{i:03d}.png"), f)
    out = cv2.VideoWriter(str(OUT / "login_loop.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w_, h))
    for _ in range(3):
        for f in loop:
            out.write(f)
    out.release()
    print(f"{len(frames)} frames in, loop of {n} frames ({n / fps:.1f} s at {fps:.0f} a second), {w_}x{h}")


if __name__ == "__main__":
    main()
