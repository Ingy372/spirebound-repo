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

    def crescent(self, cx, cy, r, key, bite=0.96, lift=0.42, squeeze=1.0, tall=1.0):
        """A crescent moon lying on its back (horns up): a disc of radius r with a smaller disc bitten out of its
        top. squeeze narrows it sideways (the same moon seen partly from the side). Lit from the upper left."""
        for y in range(int(cy - r * tall) - 1, int(cy + r * tall) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                u, v = (x - cx) / squeeze, (y - cy) / tall         # tall stretches it upward: longer horns
                if u * u + v * v <= r * r and u * u + (v + r * lift) ** 2 > (r * bite) ** 2:
                    lit = (-u * 0.6 - v * 0.2) / r * 0.5 + 0.5
                    self.put(x, y, self.col(key, 4 + round(3 * max(0.0, min(1.0, lit)))))

    def quill(self, pts, key, tone=6, spine_key=None, spine_tone=3, side=1):
        """A slim feather along a path of points: a darker spine one pixel wide with one row of vane beside it
        (side +1 or -1 picks which side), the last pixels vane only, so the tip is soft. Two pixels wide at most."""
        path = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)))
            for i in range(n + (1 if (x1, y1) == pts[-1] else 0)):
                q = (round(x0 + (x1 - x0) * i / max(1, n)), round(y0 + (y1 - y0) * i / max(1, n)))
                if not path or path[-1] != q:
                    path.append(q)
        for i, (x, y) in enumerate(path):
            j = min(i + 1, len(path) - 1)
            dx, dy = path[j][0] - path[max(0, j - 1)][0], path[j][1] - path[max(0, j - 1)][1]
            nx, ny = (-dy, dx) if side > 0 else (dy, -dx)
            if abs(nx) + abs(ny) == 2:                   # a diagonal step: keep the vane beside, not corner to corner
                nx = 0
            if 1 <= i < len(path) - 2:
                self.put(x + nx, y + ny, self.col(key, tone if i % 4 else tone - 1))
            self.put(x, y, self.col(spine_key or key, spine_tone) if i < len(path) - 2 else self.col(key, tone))

    def grid(self, x0, y0, rows, tokens):
        """Pixels typed as rows of letters from (x0, y0): tokens maps a letter to (key, tone); 'o' is the outline
        colour, '.' or a space nothing. The way a piece that replaces part of the head (hair, a wreath) is drawn."""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == "o":
                    self.put(x0 + i, y0 + j, OUTLINE)
                elif ch not in ". ":
                    self.put(x0 + i, y0 + j, self.col(*tokens[ch]))

    def beads(self, x, y0, y1, pattern):
        """A hanging strand at column x from y0 down to y1: pattern is a list of (key, tone) or None (a gap),
        repeated down the strand. Drawn after outline(), so beads stay single pixels."""
        for i, y in enumerate(range(y0, y1 + 1)):
            b = pattern[i % len(pattern)]
            if b:
                self.put(x, y, self.col(*b))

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


def anchor_shifts(base: str, part: str) -> dict:
    """How far the head has moved in every frame from the standing frame, measured the way the approved hand-made
    heads are placed (art/workbench/bench.py: the top-left of a part in the rendered frame). This is the measure to
    use: a crown placed by it moves exactly with the face. head_shifts() above (patch matching) disagreed with it by a
    pixel in some frames and is kept only for comparison."""
    import sys
    sys.path.insert(0, str(ART / "workbench"))
    import bench
    sp = bench.Sprite(base)
    out = {}
    for d in "SENW":
        o0 = sp.origin(f"{d}_0", part)
        out[d] = [[sp.origin(f"{d}_{i}", part)[0] - o0[0], sp.origin(f"{d}_{i}", part)[1] - o0[1]] for i in range(9)]
    return out


STILL = {d: [[0, 0]] * 9 for d in "SENW"}      # a head that does not move a whole pixel in the walk


def empty_of(base: str, d: str):
    """Where the standing frame of a look is empty: pass to Canvas.outline(keep_inside=...) so a piece drawn inside
    the figure gets its dark outline only where it leaves the figure."""
    return np.array(Image.open(ART / "output" / base / "frames" / f"{d}_0.png").convert("RGBA"))[..., 3] == 0
