#!/usr/bin/env python3
"""The Spire Shop's launch effects (roadmap SH5): four auras, three footstep trails, three finishers and two
level-up effects, one short staged film and one frame strip each, for Jay's look.

  python art/shop/fx.py [name ...]     builds art/shop/out/fx_<name>/ : f_NN.png (the frames alone), film.png (an
                                        animated PNG at four times game size) and sheet.png (every frame in a row)

Drawn from nothing, in the manner Jay asked of effects (art/JAY_SAID.md, art/effects/hand/TIBIA_MANNER.md): chunky
pixel clusters, no thin rings, runes or magic circles, nothing thinner than two pixels, one colour family an effect,
a one-pixel rim in the colour's own darkest tone, hits that grow to a peak in the middle of the strip and then let
go, break up and leave bits. Auras and level-up effects stay small and sit round the wearer, never over the face.
The films are STAGED on plain grey with our own Vanguard, not filmed in the game: no client may be opened today.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import shopkit as K  # noqa: E402

VAN = ROOT / "art" / "output" / "vanguard" / "frames"
GREY = (128, 128, 128, 255)
FEET, CHEST, HEAD = (52, 58), (44, 46), (33, 35)      # where the Vanguard's parts sit in the 64 x 64 frame


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def pal(s):
    return [rgb(h) for h in s.split()]            # darkest (the rim) first, lightest last


GOLD = pal("7a4a08 c88a18 f2c23a ffe98a ffffff")
SNOW = pal("8ea4c8 c4d4ec e8f0fc ffffff ffffff")
FLY = pal("3a5a10 86b020 d2e84a f8ffb0 ffffff")
EMBER = pal("7a1c08 d84812 ff8a22 ffd45a fff6c0")
PINK = pal("8a2a56 d85a96 ff94c0 ffc8e0 ffffff")
FROST = pal("4a78b0 8ec0e8 c4e6fa f0fbff ffffff")
GLASS = pal("3a6090 86bcdc c0e6f6 eefcff ffffff")
BOLT = pal("8a6a10 e0b82a ffe66a fffbd0 ffffff")
LIGHT = pal("b08a2a f0cc5a ffe99a fff8d8 ffffff")


class Layer:
    def __init__(self, w=64, h=64):
        self.a = np.zeros((h, w, 4), np.uint8)

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= y < self.a.shape[0] and 0 <= x < self.a.shape[1]:
            self.a[y, x] = c

    def blob(self, x, y, p, size):
        """A chunky cluster: size 1 = 2 x 2, 2 = a 4 x 4 diamond, 3 = a 6 x 6 one; lit from the upper left."""
        x, y = int(round(x)), int(round(y))
        if size <= 1:
            for dx, dy, t in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1)):
                self.px(x + dx, y + dy, p[t])
            return
        r = size
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if abs(dx) + abs(dy) <= r + (0.5 if size > 2 else 0):
                    d = (dx + dy)                                  # light from the upper left
                    t = 4 if (dx, dy) in ((-1, -1), (0, -1), (-1, 0)) and size > 2 else 3 if d < 0 else 2 if d < 2 else 1
                    self.px(x + dx, y + dy, p[t])

    def poly(self, pts, c):
        im = Image.fromarray(self.a)
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=c)
        self.a = np.array(im)

    def line(self, pts, c, w=2):
        im = Image.fromarray(self.a)
        ImageDraw.Draw(im).line([(round(x), round(y)) for x, y in pts], fill=c, width=w)
        self.a = np.array(im)

    def rim(self, c):
        solid = self.a[..., 3] > 0
        e = np.zeros_like(solid)
        e[1:, :] |= solid[:-1, :]; e[:-1, :] |= solid[1:, :]; e[:, 1:] |= solid[:, :-1]; e[:, :-1] |= solid[:, 1:]
        self.a[e & ~solid] = c
        return self


def over(*layers):
    out = Image.new("RGBA", (layers[0].shape[1], layers[0].shape[0]), (0, 0, 0, 0))
    for l in layers:
        out.alpha_composite(Image.fromarray(l))
    return np.array(out)


# ---------------------------------------------------------------- auras (12 frames, looping, round the wearer)
def ring_points(n, t, rx=19, ry=9, cx=45, cy=52, tilt=-0.0):
    """n points going round the wearer; returns (x, y, in_front)."""
    out = []
    for i in range(n):
        g = 2 * math.pi * (i / n + t)
        out.append((cx + rx * math.cos(g), cy + ry * math.sin(g), math.sin(g) > 0))
    return out


def aura_gold(f, n):
    back, front = Layer(), Layer()
    rnd = random.Random(7)
    for i in range(9):                                            # slow motes rising round the body, each on its own column
        x = 28 + rnd.random() * 30
        ph = rnd.random()
        size = rnd.choice((1, 1, 2))
        u = (f / n + ph) % 1.0
        y = 61 - u * 34
        if u > 0.85:
            size = 1                                               # shrink as it goes out
        lay = front if i % 3 else back
        if abs(x - HEAD[0]) < 7 and abs(y - HEAD[1]) < 8:
            lay = back                                             # never over the face
        lay.blob(x + 1.5 * math.sin(6.28 * u + i), y, GOLD, size)
    return back.rim(GOLD[0]).a, front.rim(GOLD[0]).a


def aura_snow(f, n):
    back, front = Layer(), Layer()
    rnd = random.Random(11)
    for i in range(11):
        x = 22 + rnd.random() * 38
        ph = rnd.random()
        size = rnd.choice((1, 1, 2))
        u = (f / n + ph) % 1.0
        y = 22 + u * 40
        lay = front if i % 2 else back
        if abs(x - HEAD[0]) < 7 and abs(y - HEAD[1]) < 8:
            lay = back
        lay.blob(x - 5 * u + 1.5 * math.sin(6.28 * u * 2 + i), y, SNOW, size)
    return back.rim(SNOW[0]).a, front.rim(SNOW[0]).a


def aura_fireflies(f, n):
    back, front = Layer(), Layer()
    for k, (rx, ry, cy, sp, off) in enumerate(((20, 8, 54, 1, 0.0), (15, 6, 44, -1, 0.33), (11, 5, 34, 1, 0.61))):
        for (x, y, infront) in ring_points(2, sp * f / n + off, rx, ry, 45 - (54 - cy) * 0.55, cy):
            lit = (f + k * 3 + int(x)) % 4 != 0                    # they blink
            (front if infront else back).blob(x, y, FLY, 2 if lit else 1)
    return back.rim(FLY[0]).a, front.rim(FLY[0]).a


def aura_embers(f, n):
    back, front = Layer(), Layer()
    rnd = random.Random(23)
    for i in range(8):
        x = 34 + rnd.random() * 24
        ph = rnd.random()
        u = (f / n + ph) % 1.0
        y = 62 - u * 26                                            # embers lift from the feet to the waist and die
        size = 2 if u < 0.35 else 1
        lay = front if i % 2 else back
        lay.blob(x - 4 * u + 1.2 * math.sin(9 * u + i), y, EMBER, size)
        if u < 0.6:
            lay.px(x - 4 * u + 1.2 * math.sin(9 * u + i), y + size + 1, EMBER[1])
    return back.rim(EMBER[0]).a, front.rim(EMBER[0]).a


# ---------------------------------------------------------------- trails (8 frames, looping; the wearer walks east)
TW = 96                                                           # the film is three tiles wide so the trail shows


def trail(f, n, p, kind):
    lay = Layer(TW, 64)
    rnd = random.Random(5)
    for k in range(5):                                             # one mark for each step behind, older further left
        age = k + (f % 4) / 4.0
        x = 32 + FEET[0] - 6 - age * 13
        y = FEET[1] + (2 if k % 2 else -2) + rnd.choice((-1, 0, 1))
        if age > 4.6:
            continue
        if kind == "sparks":
            if age < 1:
                for g in range(5):
                    a = 3.4 + g * 0.5
                    lay.blob(x + math.cos(a) * (2 + 5 * age), y + math.sin(a) * (2 + 4 * age) - 2, p, 1)
                lay.blob(x, y - 1, p, 2)
            elif age < 2.5:
                for g in range(3):
                    lay.blob(x - 3 + g * 4 + rnd.choice((-1, 0, 1)), y - 1 - (g % 2) * 2, p, 1)
            elif age < 3.6:
                lay.blob(x, y, [p[0], p[0], p[1], p[1], p[2]], 1)
        elif kind == "petals":
            fall = max(0.0, 1.5 - age) * 6
            for g in range(2 if age < 3 else 1):
                px_, py_ = x - 3 + g * 6 + rnd.choice((-1, 0, 1)), y - fall * (1 + g * 0.3) + (g % 2) * 2
                q = p if age < 2.6 else [p[0], p[0], p[1], p[1], p[2]]
                lay.blob(px_, py_, q, 1)
                lay.px(px_ + 2, py_ + 1, q[2]); lay.px(px_ - 1, py_, q[3])        # a petal is a little wider than tall
        else:                                                      # frost prints: a boot-shaped patch of rime, then it melts
            q = p if age < 2 else [p[0], p[0], p[1], p[2], p[2]]
            if age < 3.4:
                lay.poly([(x - 2, y - 1), (x + 2, y - 2), (x + 4, y), (x + 2, y + 2), (x - 2, y + 1)], q[2])
                lay.line([(x - 2, y - 1), (x + 3, y - 1)], q[4 if age < 2 else 3], 1)
                lay.blob(x - 5, y, q, 1)                           # the heel
                if age < 2:
                    lay.blob(x + 1, y - 4, q, 1)                   # a crystal standing off it
            else:
                lay.blob(x, y, [p[0], p[0], p[1], p[1], p[1]], 1)
    return lay.rim(p[0]).a


# ---------------------------------------------------------------- finishers (8 frames, one tile, peak in frame 3 or 4)
C = (32, 34)


def fin_glass(f, n):
    lay = Layer()
    rnd = random.Random(3)
    grow = (0.25, 0.55, 0.85, 1.0, 1.0, 1.0, 1.0, 1.0)[f]
    fly = (0, 0, 0, 1, 4, 8, 12, 15)[f]
    for i in range(9):
        g = i * 0.70 + rnd.random() * 0.3
        L = (7 + rnd.random() * 6) * grow
        if f >= 6 and i % 2:
            continue
        if f == 7:
            L *= 0.45
        r0 = 2 + fly * (0.8 + 0.4 * rnd.random())
        bx, by = C[0] + math.cos(g) * r0, C[1] + math.sin(g) * r0 * 0.85 + (fly * fly) * 0.03
        tip = (bx + math.cos(g) * L, by + math.sin(g) * L * 0.85)
        s = g + 1.57
        w = 2.4 if f < 7 else 1.4
        lay.poly([(bx + math.cos(s) * w, by + math.sin(s) * w), tip, (bx - math.cos(s) * w, by - math.sin(s) * w)], GLASS[2])
        lay.line([(bx + math.cos(s) * w, by + math.sin(s) * w), tip], GLASS[4], 1)
        lay.line([(bx - math.cos(s) * w, by - math.sin(s) * w), tip], GLASS[1], 1)
    if f < 3:
        lay.blob(C[0], C[1], GLASS, 3)
    return lay.rim(GLASS[0]).a


def fin_bolt(f, n):
    lay = Layer()
    path = [(38, 2), (31, 11), (37, 18), (29, 27), (34, 38)]
    forks = ([(37, 18), (44, 20), (46, 25)], [(29, 27), (23, 29), (21, 34)])
    if f <= 4:
        k = (2, 3, 5, 5, 5)[f]
        lay.line(path[:k], BOLT[3], 4)
        lay.line(path[:k], BOLT[4], 2)
        if f >= 2:
            for fk in forks[:2 if f < 4 else 1]:
                lay.line(fk, BOLT[3], 2)
    if 2 <= f <= 4:                                                # the burst where it lands: a small pointed star
        r = (0, 0, 5, 8, 6)[f]
        pts = []
        for i in range(10):
            g = i * 0.6283 - 1.57
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((34 + math.cos(g) * rr, 39 + math.sin(g) * rr * 0.7))
        lay.poly(pts, BOLT[3])
        lay.blob(34, 39, [BOLT[0], BOLT[3], BOLT[4], BOLT[4], BOLT[4]], 2)
    if f >= 4:                                                     # it lets go: pieces of the bolt hang, then sparks fly out
        d = (0, 0, 0, 0, 3, 7, 11, 14)[f]
        for i, (g, base) in enumerate(((3.5, (30, 36)), (5.9, (38, 36)), (2.7, (30, 41)), (0.5, (38, 41)), (4.4, (32, 33)), (5.1, (36, 33)))):
            if f == 7 and i % 2:
                continue
            lay.blob(base[0] + math.cos(g) * d, base[1] + math.sin(g) * d * 0.7, BOLT, 2 if f < 6 else 1)
    return lay.rim(BOLT[0]).a


def fin_petals(f, n):
    lay = Layer()
    open_ = (0.3, 0.6, 0.85, 1.0, 1.0, 1.0, 1.0, 1.0)[f]
    out = (0, 0, 0, 0, 3, 7, 11, 14)[f]
    for i in range(7):
        g = i * (6.283 / 7) + 0.3 + out * 0.04
        if f == 7 and i % 2:
            continue
        L = 9 * open_ * (1.0 if f < 6 else 0.7 if f == 6 else 0.5)
        bx, by = C[0] + math.cos(g) * (1 + out), C[1] + math.sin(g) * (1 + out) * 0.8 + out * out * 0.02
        tip = (bx + math.cos(g) * L, by + math.sin(g) * L * 0.8)
        s = g + 1.57
        w = 3.0 * open_
        mid = (bx + math.cos(g) * L * 0.55, by + math.sin(g) * L * 0.8 * 0.55)
        lay.poly([(bx, by), (mid[0] + math.cos(s) * w, mid[1] + math.sin(s) * w), tip, (mid[0] - math.cos(s) * w, mid[1] - math.sin(s) * w)], PINK[2])
        lay.line([(bx, by), mid], PINK[1], 1)
        lay.blob(tip[0] - 1, tip[1] - 1, [PINK[0], PINK[3], PINK[3], PINK[4], PINK[4]], 1)
    if f < 5:
        lay.blob(C[0], C[1], GOLD, 2 if f else 1)                  # the flower's gold heart
    return lay.rim(PINK[0]).a


# ---------------------------------------------------------------- level-up effects (10 frames, on the player)
def lvl_pillar(f, n):
    back, front = Layer(), Layer()
    w = (2, 5, 8, 9, 9, 8, 6, 4, 2, 0)[f]
    top = (40, 22, 6, 0, 0, 0, 0, 4, 14, 0)[f]
    cx = 45
    if w:
        for y in range(top, 61):                                   # the column stands behind the player, leaning as they do
            xc = cx
            ww = w * (0.88 + 0.12 * math.sin(y * 0.55 + f * 1.7))  # its edge ripples upward
            for x in range(int(xc - ww), int(xc + ww) + 1):
                d = abs(x - xc) / max(ww, 1)
                back.px(x, y, LIGHT[4] if d < 0.25 else LIGHT[3] if d < 0.55 else LIGHT[2] if d < 0.85 else LIGHT[1])
        back.poly([(cx - w - 5, 60), (cx, 57), (cx + w + 5, 60), (cx, 63)], LIGHT[2])      # its pool on the ground
    rnd = random.Random(9)
    for i in range(8):                                             # bits of light lifting off round it
        x = cx - 14 + rnd.random() * 28
        u = (f / n + rnd.random()) % 1.0
        if 1 <= f <= 8 and abs(x - HEAD[0]) > 6:
            front.blob(x, 60 - u * 44, LIGHT, 1 if (i + f) % 3 else 2)
    return back.rim(LIGHT[0]).a, front.rim(LIGHT[0]).a


def lvl_coins(f, n):
    back, front = Layer(), Layer()
    rnd = random.Random(17)
    for i in range(10):
        x = 26 + rnd.random() * 34
        start = rnd.randint(0, 4)
        ground = 56 + rnd.random() * 6
        t = f - start
        if t < 0:
            continue
        y = 8 + t * t * 2.6 + t * 4
        lay = front if i % 2 else back
        if abs(x - HEAD[0]) < 8 and y < 46:
            lay = back
        if y < ground:
            wide = (t + i) % 3 != 1                                # the coin turns as it falls: round, then edge-on
            if wide:
                lay.blob(x, y, GOLD, 2)
            else:
                lay.line([(x, y - 2), (x, y + 2)], GOLD[3], 2)
        elif t < 9 and y < ground + 22:
            lay.blob(x + (i % 3 - 1) * 2, ground - (2 if y < ground + 8 else 0), GOLD, 2 if y < ground + 14 else 1)   # one bounce, then it lies and goes
    return back.rim(GOLD[0]).a, front.rim(GOLD[0]).a


FX = {
    "aura_gold":      ("Aura: slow gold motes", "aura", aura_gold, 12),
    "aura_snow":      ("Aura: drifting snow", "aura", aura_snow, 12),
    "aura_fireflies": ("Aura: circling fireflies", "aura", aura_fireflies, 12),
    "aura_embers":    ("Aura: rising embers", "aura", aura_embers, 12),
    "trail_sparks":   ("Footstep trail: sparks", "trail", lambda f, n: trail(f, n, BOLT, "sparks"), 8),
    "trail_petals":   ("Footstep trail: petals", "trail", lambda f, n: trail(f, n, PINK, "petals"), 8),
    "trail_frost":    ("Footstep trail: frost prints", "trail", lambda f, n: trail(f, n, FROST, "frost"), 8),
    "fin_glass":      ("Finisher: shattering glass", "hit", fin_glass, 8),
    "fin_bolt":       ("Finisher: a lightning fork", "hit", fin_bolt, 8),
    "fin_petals":     ("Finisher: a bloom of petals", "hit", fin_petals, 8),
    "lvl_pillar":     ("Level-up: a pillar of light", "aura", lvl_pillar, 10),
    "lvl_coins":      ("Level-up: a shower of coins", "aura", lvl_coins, 10),
}


def build(key):
    title, kind, fn, n = FX[key]
    d = ROOT / "art" / "shop" / "out" / f"fx_{key}"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    stand = np.array(Image.open(VAN / "E_0.png").convert("RGBA"))
    alone, staged = [], []
    for f in range(n):
        if kind == "aura":
            back, front = fn(f, n)
            alone.append(over(back, front))
            staged.append(over(back, stand, front))
        elif kind == "trail":
            marks = fn(f, n)
            walk = np.zeros((64, TW, 4), np.uint8)
            walk[:, 32:] = np.array(Image.open(VAN / f"E_{1 + f % 8}.png").convert("RGBA"))
            alone.append(marks)
            staged.append(over(marks, walk))
        else:
            a = fn(f, n)
            alone.append(a)
            staged.append(a)
        Image.fromarray(alone[-1]).save(d / f"f_{f:02d}.png")
    z = 4
    big = []
    for s in staged:
        im = Image.new("RGBA", (s.shape[1], s.shape[0]), GREY)
        im.alpha_composite(Image.fromarray(s))
        big.append(im.resize((s.shape[1] * z, s.shape[0] * z), Image.NEAREST))
    hold = 110 if kind != "hit" else 120
    durations = [hold] * n
    if kind != "aura" or key.startswith("lvl"):
        if kind != "trail":
            durations[-1] = 900                                    # a one-shot effect rests before it plays again
    big[0].save(d / "film.png", save_all=True, append_images=big[1:], duration=durations, loop=0)
    # the strip: every frame at game size, then at three times
    w, h = staged[0].shape[1], staged[0].shape[0]
    crop = (16, 8, 64, 64) if kind == "aura" else (0, 24, w, 64) if kind == "trail" else (8, 0, 56, 56)
    cw, ch = crop[2] - crop[0], crop[3] - crop[1]
    zz = 3 if kind != "trail" else 2
    strip = Image.new("RGBA", (max(n * (cw * zz + 4) + 16, 520), 40 + ch + 28 + ch * zz + 16), (46, 46, 52, 255))
    dr = ImageDraw.Draw(strip)
    dr.text((10, 8), f"{title}: {n} frames, left to right (staged on grey, not filmed in the game)", fill=(255, 255, 255, 255))
    dr.text((10, 24), "GAME SIZE", fill=(220, 220, 220, 255))
    for i, s in enumerate(staged):
        im = Image.new("RGBA", (w, h), GREY)
        im.alpha_composite(Image.fromarray(s))
        im = im.crop(crop)
        strip.paste(im, (10 + i * (cw + 3), 40))
        strip.paste(im.resize((cw * zz, ch * zz), Image.NEAREST), (10 + i * (cw * zz + 4), 40 + ch + 24))
    strip.save(d / "sheet.png")
    return d, alone


if __name__ == "__main__":
    for key in (sys.argv[1:] or list(FX)):
        d, frames = build(key)
        sizes = [int((f[..., 3] > 0).sum()) for f in frames]
        print(f"{key}: {len(frames)} frames, pixels drawn per frame {sizes}")
