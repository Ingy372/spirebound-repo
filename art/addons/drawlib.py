"""Small drawing helpers for hand-made headpieces (rule A11, art/OUTFIT_RULES.md). A piece's own draw.py uses these to
write S.png, E.png, N.png (and W.png) into its folder; art/pipeline/addon_overlay.py moves them with the head.

Nothing here invents a design: every shape and position is given by the piece's draw.py, which is the drawing.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parent.parent
OUTLINE = (27, 20, 22, 255)


def ramps(palette: str) -> dict:
    return json.loads((ART / "pipeline" / "palette.json").read_text(encoding="utf-8"))["ramps"][palette]


class Canvas:
    def __init__(self, palette: str):
        self.px = np.zeros((64, 64, 4), np.uint8)
        self.r = ramps(palette)

    def col(self, key: str, tone: int):
        return tuple(self.r[key][max(0, min(7, tone))][:3]) + (255,)

    def put(self, x, y, c):
        if 0 <= x < 64 and 0 <= y < 64:
            self.px[int(y), int(x)] = c

    def dots(self, key, tone, pts):
        for x, y in pts:
            self.put(x, y, self.col(key, tone))

    def row(self, y, x0, key, tones):
        """A run of pixels from x0, one tone number per pixel (None skips)."""
        for i, t in enumerate(tones):
            if t is not None:
                self.put(x0 + i, y, self.col(key, t))

    def feather(self, base, tip, width, key, bar_key, bars=3, bend=0.0, shaft=None, bar_tone=2):
        """A feather from base to tip (pixel coordinates): widest a third of the way up, lit on its upper-left edge,
        with dark bars across it and a dark tip. bend bows it sideways (pixels at mid length)."""
        (x0, y0), (x1, y1) = base, tip
        ln = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        steps = int(ln * 3) + 1
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u + nx * bend * math.sin(math.pi * u)
            cy = y0 + (y1 - y0) * u + ny * bend * math.sin(math.pi * u)
            w = width * (0.45 + 0.55 * math.sin(math.pi * min(1.0, u * 1.5 + 0.12))) * (1.0 if u < 0.8 else max(0.25, (1 - u) / 0.2))
            k = -w / 2
            while k <= w / 2 + 1e-6:
                x, y = round(cx + nx * k), round(cy + ny * k)
                band = int(u * (bars * 2 + 1))
                dark = band % 2 == 1 or u > 0.93
                side = (nx * k * -0.7 + ny * k * -0.7)                   # toward the upper left = lit
                if dark:
                    c = self.col(bar_key, bar_tone)
                elif shaft and abs(k) < 0.5:
                    c = self.col(shaft, 7)
                else:
                    c = self.col(key, 6 if side > 0.4 else 5 if side > -0.4 else 3)
                self.put(x, y, c)
                k += 0.5

    def ellipse(self, cx, cy, rx, ry, key, lo=2, hi=6, light=(-0.6, -0.8)):
        """A filled ellipse shaded in flat tone steps from the light (upper left by default)."""
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u, v = (x - cx) / rx, (y - cy) / ry
                if u * u + v * v <= 1.0:
                    lit = (u * light[0] + v * light[1]) * 0.5 + 0.5         # 0 dark side .. 1 lit side
                    self.put(x, y, self.col(key, lo + round((hi - lo) * lit)))

    def arc(self, cx, cy, rx, ry, a0, a1, key, tones=(4, 6, 7, 6, 4)):
        """A one-pixel line along part of an ellipse (angles in degrees, 0 = right, 90 = down), toned along its run."""
        seen = []
        n = int(max(rx, ry) * 8)
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pt = (round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)))
            if pt not in seen:
                seen.append(pt)
        for i, (x, y) in enumerate(seen):
            self.put(x, y, self.col(key, tones[min(len(tones) - 1, i * len(tones) // len(seen))]))

    def crescent(self, cx, cy, r, key, bite=0.96, lift=0.42, squeeze=1.0):
        """A crescent moon lying on its back (horns up): a disc of radius r with a smaller disc bitten out of its
        top. squeeze narrows it sideways (the same moon seen partly from the side). Lit from the upper left."""
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                u, v = (x - cx) / squeeze, y - cy
                if u * u + v * v <= r * r and u * u + (v + r * lift) ** 2 > (r * bite) ** 2:
                    lit = (-u * 0.6 - v * 0.2) / r * 0.5 + 0.5
                    self.put(x, y, self.col(key, 4 + round(3 * max(0.0, min(1.0, lit)))))

    def outline(self, keep_inside=None):
        """A dark outline on every empty pixel that touches the piece (4 neighbours)."""
        a = self.px[..., 3] > 0
        edge = np.zeros_like(a)
        edge[1:, :] |= a[:-1, :]
        edge[:-1, :] |= a[1:, :]
        edge[:, 1:] |= a[:, :-1]
        edge[:, :-1] |= a[:, 1:]
        edge &= ~a
        if keep_inside is not None:
            edge &= keep_inside
        self.px[edge] = OUTLINE

    def save(self, folder: Path, d: str):
        Image.fromarray(self.px).save(folder / f"{d}.png")


def head_shifts(base: str, boxes: dict, reach: int = 3) -> dict:
    """How far the head has moved in every frame from the standing frame, by matching the standing frame's head box
    (x0, y0, x1, y1 per direction) against each walk frame."""
    out = {}
    for d, (x0, y0, x1, y1) in boxes.items():
        ref = np.array(Image.open(ART / "output" / base / "frames" / f"{d}_0.png").convert("RGBA")).astype(int)
        patch = ref[y0:y1 + 1, x0:x1 + 1]
        row = []
        for i in range(9):
            fr = np.array(Image.open(ART / "output" / base / "frames" / f"{d}_{i}.png").convert("RGBA")).astype(int)
            best = None
            for dy in range(-reach, reach + 1):
                for dx in range(-reach, reach + 1):
                    if y0 + dy < 0 or x0 + dx < 0 or y1 + dy > 63 or x1 + dx > 63:
                        continue
                    cand = fr[y0 + dy:y1 + 1 + dy, x0 + dx:x1 + 1 + dx]
                    score = int((cand == patch).all(-1).sum()) - (abs(dx) + abs(dy))
                    if best is None or score > best[0]:
                        best = (score, dx, dy)
            row.append([best[1], best[2]])
        out[d] = row
    return out
