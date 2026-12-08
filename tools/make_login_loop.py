#!/usr/bin/env python3
"""Turn Jay's login-screen video (art/login/clip_v1.mp4, made with Grok from the picture he picked, camera locked)
into a seamless loop: the last second is cross-faded into the first, so the end runs into the start with no jump.

Jay, 2026-12-08, after two animated-still versions (the second "kinda gave me motion sickness"): "maybe we should
lean in the direction of a gif?"

Usage: python tools/make_login_loop.py [clip] [fade_frames]
  -> .local/scratch/login/login_loop.mp4 (the loop played three times, for judging the seam)
  -> .local/scratch/login/loop_frames/000.png ... (one loop)
       python tools/make_login_loop.py --install
  -> writes the frames of the loop Jay picked (art/login/pixel_clip_v2.mp4, half-second blend) straight into the
     installed client, .local/client/modules/client_background/img/loop000.png ... The frames are about 200 MB
     as full-colour pictures, so they are made on the PC from the 5 MB video and are not kept in git. The client
     loads .png only (a .jpg name is refused), found by testing on 2026-12-08.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".local" / "scratch" / "login"


def main():
    install = "--install" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--install"]
    clip = Path(args[0]) if args else ROOT / "art" / "login" / ("pixel_clip_v2.mp4" if install else "clip_v1.mp4")
    fade = int(args[1]) if len(args) > 1 else (12 if install else 24)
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
    if install:
        dst = ROOT / ".local" / "client" / "modules" / "client_background" / "img"
        dst.mkdir(parents=True, exist_ok=True)
        for old in list(dst.glob("loop*.png")) + list(dst.glob("loop*.jpg")):
            old.unlink()
        for i, f in enumerate(loop):
            cv2.imwrite(str(dst / f"loop{i:03d}.png"), f)
        print(f"installed {n} frames ({w_}x{h}) in {dst}")
        return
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
