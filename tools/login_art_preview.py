#!/usr/bin/env python3
"""A moving example of the login screen, made from the same layers and the same motion rules the client uses
(client/modules/client_background/background.lua), so Jay can judge it without opening the client.

Usage: python tools/login_art_preview.py [seconds] [fps]     -> .local/scratch/login/login_full.mp4 (+ .webp, smaller)
"""
from __future__ import annotations

import math
import random
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "client" / "modules" / "client_background" / "img"
OUT = ROOT / ".local" / "scratch" / "login"
W, H = 1920, 1080


def parse():
    lua = (IMG.parent / "layers.lua").read_text(encoding="utf-8")
    layers = []
    for line in lua.split("LAYERS = {")[1].split("\n}")[0].splitlines():
        d = {}
        for k, v in re.findall(r"(\w+) = ('[^']*'|[-\d.]+|true)", line):
            d[k] = v.strip("'") if v.startswith("'") else (True if v == "true" else float(v))
        if d:
            layers.append(d)
    nums = lambda s: [float(x) for x in re.findall(r"-?\d+\.?\d*", s)]
    smoke = nums(lua.split("SMOKE = ")[1].splitlines()[0])
    rings = nums(lua.split("RINGS = ")[1].splitlines()[0])
    crystal = nums(lua.split("CRYSTAL = ")[1].splitlines()[0])
    return (layers, list(zip(smoke[0::2], smoke[1::2])),
            [rings[i:i + 4] for i in range(0, len(rings), 4)], crystal)


CACHE = {}


def img(name, size=None):
    key = (name, size)
    if key not in CACHE:
        im = Image.open(IMG / f"{name}.png").convert("RGBA")
        if size and im.size != size:
            im = im.resize(size, Image.NEAREST)
        CACHE[key] = im
    return CACHE[key]


def put(canvas, im, x, y, opacity=1.0):
    if opacity <= 0.004:
        return
    if opacity < 0.996:
        a = np.asarray(im).copy()
        a[..., 3] = (a[..., 3] * opacity).astype(np.uint8)
        im = Image.fromarray(a, "RGBA")
    x, y = int(math.floor(x)), int(math.floor(y))
    if x >= W or y >= H or x + im.width <= 0 or y + im.height <= 0:
        return
    sx, sy = max(0, -x), max(0, -y)
    if sx or sy:
        im = im.crop((sx, sy, im.width, im.height))
    canvas.alpha_composite(im, (max(0, x), max(0, y)))


def shared(t):
    return (0.5 - 0.5 * math.cos(2 * math.pi * t / 3)) ** 1.3


def rand(a, b):
    return a + random.random() * (b - a)


class Pool:
    """The client's pool(): sprites that live, move and fade."""

    def __init__(self, count, spawn, move):
        self.items, self.spawn, self.move = [], spawn, move
        for i in range(1, count + 1):
            P = {"i": i, "age": 0.0, "life": 1.0, "img": None, "w": 6, "h": 6, "x": 0.0, "y": 0.0}
            spawn(P, True)
            self.items.append(P)

    def draw(self, canvas, t, dt):
        for P in self.items:
            P["age"] += dt
            if P["age"] >= P["life"]:
                self.spawn(P, False)
            o = max(0.0, min(1.0, self.move(P, t)))
            put(canvas, img(P["img"], (P["w"], P["h"])), P["x"], P["y"], o)


def make_pools(layers, smoke, rings, crystal):
    pools = {}
    for d in layers:
        k = d["kind"]
        if k == "sparks":
            def spawn(P, first, d=d):
                if random.random() < 0.25:
                    P["x0"], P["y0"] = crystal[0] + rand(-8, 8), crystal[1] + rand(-4, 8)
                else:
                    cx, cy, rx, ry = random.choice(rings)
                    a = rand(0, math.pi) * (-1 if d.get("lower") else 1)
                    P["x0"], P["y0"] = cx + rx * math.cos(a), cy - ry * math.sin(a)
                P["vy"], P["vx"] = rand(18, 32), rand(-4, 4)
                P["life"] = rand(1.8, 3.0)
                P["age"] = rand(0, P["life"]) if first else 0
                big = random.random() < 0.3
                P["img"] = "spark_cyan_big" if big else "spark_cyan_small"
                P["w"] = P["h"] = 8 if big else 6

            def move(P, t):
                P["x"] = P["x0"] + P["vx"] * P["age"] - P["w"] / 2
                P["y"] = P["y0"] - P["vy"] * P["age"] - P["h"] / 2
                u = P["age"] / P["life"]
                return min(1, P["age"] / 0.2) * min(1, (1 - u) / 0.4) * (0.3 + 0.7 * shared(t))
            pools[id(d)] = Pool(16, spawn, move)
        elif k == "smoke":
            def spawn(P, first):
                e = smoke[(P["i"] - 1) % len(smoke)]
                P["x0"], P["y0"] = e
                P["rise"], P["life"] = rand(10, 16), rand(4, 6)
                P["age"] = (((P["i"] - 1) // len(smoke)) * 0.9 + rand(0, 0.3)) % P["life"] if first else 0

            def move(P, t):
                u = P["age"] / P["life"]
                stage = min(2, int(u * 3))
                P["img"] = f"smoke{stage}"
                P["w"] = P["h"] = (14, 22, 30)[stage]
                P["x"] = P["x0"] + 6 * P["age"] - P["w"] / 2
                P["y"] = P["y0"] - P["rise"] * P["age"] - P["h"] / 2
                return (1 - u) * min(1, P["age"] / 0.4) * 0.85
            pools[id(d)] = Pool(24, spawn, move)
        elif k == "motes":
            X1, Y0, Y1 = d.get("x1", 1000), d.get("y0", 160), d.get("y1", 1000)

            def spawn(P, first, X1=X1, Y0=Y0, Y1=Y1):
                P["x0"] = rand(0, X1) if first else rand(-20, 200)
                P["y0"] = rand(Y0, Y1)
                P["life"] = rand(10, 25)
                P["age"] = rand(0, P["life"]) if first else 0
                P["bob"], P["tw"], P["ph"] = rand(3, 6), rand(1.5, 3.5), rand(0, 6.28)
                big = random.random() < 0.35
                P["img"] = "mote_gold_big" if big else "mote_gold_small"
                P["w"] = P["h"] = 8 if big else 6

            def move(P, t, X1=X1):
                P["x"] = P["x0"] + 8 * P["age"]
                P["y"] = P["y0"] + 6 * math.sin(2 * math.pi * P["age"] / P["bob"] + P["ph"])
                u = P["age"] / P["life"]
                edge = min(1, u / 0.1, (1 - u) / 0.1, (X1 - P["x"]) / 80)
                return edge * (0.55 + 0.45 * math.sin(2 * math.pi * P["age"] / P["tw"] + P["ph"]))
            pools[id(d)] = Pool(40, spawn, move)
        elif k == "petals":
            Y0, Y1 = d.get("y0", 560), d.get("y1", 980)

            def spawn(P, first, Y0=Y0, Y1=Y1):
                P["kind"] = "leaf" if P["i"] % 2 == 0 else "petal"
                P["speed"] = rand(40, 70)
                P["y0"] = rand(Y0, Y1)
                P["life"] = (W + 60) / P["speed"]
                P["age"] = rand(0, P["life"]) if first else 0
                P["ph"] = rand(0, 6.28)

            def move(P, t):
                P["x"] = -30 + P["speed"] * P["age"]
                P["y"] = P["y0"] + 10 * math.sin(P["age"] * 2.2 + P["ph"])
                P["img"] = f"{P['kind']}{int(P['age'] / 0.15) % 4}"
                return 1
            pools[id(d)] = Pool(7, spawn, move)
    return pools


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 20
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    random.seed(7)
    layers, smoke, rings, crystal = parse()
    pools = make_pools(layers, smoke, rings, crystal)
    OUT.mkdir(parents=True, exist_ok=True)
    video = cv2.VideoWriter(str(OUT / "login_full.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    small = []
    dt = 1.0 / fps
    for n in range(int(seconds * fps)):
        t = n * dt
        c = Image.new("RGBA", (W, H))
        for d in layers:
            k = d["kind"]
            if k == "static":
                put(c, img(d["img"]), d["x"], d["y"])
            elif k == "pulse":
                p = shared(t) if d["clock"] == "shared" else 0.5 - 0.5 * math.cos(2 * math.pi * t / d["period"])
                im = img(d["img"])
                x, y = d["x"], d["y"]
                if d["grow"] > 0:
                    s = 1 + d["grow"] * p
                    x, y = d["cx"] + (x - d["cx"]) * s, d["cy"] + (y - d["cy"]) * s
                    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BILINEAR)
                put(c, im, x, y, d["lo"] + (d["hi"] - d["lo"]) * p ** d["power"])
            elif k == "drift":
                off = (t * d["speed"]) % W
                o = 0.9 + 0.1 * math.sin(2 * math.pi * t / d["breathe"]) if d["breathe"] > 0 else 1
                put(c, img(d["img"]), off - W, d["y"], o)
                put(c, img(d["img"]), off, d["y"], o)
            elif k == "frames":
                put(c, img(f"{d['img']}{int(t * d['fps']) % int(d['frames']):02d}"), d["x"], d["y"])
            elif k == "birds":
                tb = t + 22                                   # start the example with the flock already in the sky
                x = -120 + 35 * (tb % 70)
                base_y = 150 + ((int(tb // 70) * 37) % 150)
                f = int(tb / 0.11) % 4
                for i, (ox, oy) in enumerate([(0, 0), (-26, 10), (-30, -9), (-54, 18), (-58, -16)], 1):
                    put(c, img(f"bird{(f + i) % 4}", (22, 12)), x + ox, base_y + oy + 3 * math.sin(tb * 2 + i))
            elif k == "dragon":
                u = (t + 40) % 110
                put(c, img(f"dragon{int(u / 0.14) % int(d['frames'])}", (int(d["w"]), int(d["h"]))),
                    W + 40 - 26 * u, 210 + ((int((t + 40) // 110) * 53) % 90) + 8 * math.sin(u * 0.9))
            else:
                pools[id(d)].draw(c, t, dt)
        rgb = np.asarray(c.convert("RGB"))
        video.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
        if n % 2 == 0 and t < 10:
            small.append(Image.fromarray(rgb).resize((1280, 720), Image.LANCZOS))
        if n % fps == 0:
            print(f"{t:.0f}s", flush=True)
    video.release()
    small[0].save(OUT / "login_full.webp", save_all=True, append_images=small[1:], duration=int(2000 / fps),
                  loop=0, quality=70, method=3)
    print("done", OUT / "login_full.mp4")


if __name__ == "__main__":
    main()
