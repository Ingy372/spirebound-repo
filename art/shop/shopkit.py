#!/usr/bin/env python3
"""The drawing kit for the Spire Shop's art (roadmap SH5).

Shop pieces are SOLD, so every pixel is ours: nothing here reads a Tibia file, and nothing drawn with it may be laid
over, traced from or recoloured from a Tibia sprite (QUESTIONS.md Q165, SpireShop.NEVER_IN_SHOP). Our own class
outfits (Blender models of ours with hand-drawn heads) are the only figures looked at for pose and camera.

A piece is drawn by hand as letters: a list of rows, each row a list of (x, "letters") runs laid left to right; a
later run overwrites an earlier one, so big areas go down first and details on top. One letter is one colour of the
piece's palette; "." is empty and " " leaves what is under it.

  frame(rows, pal)            -> 64x64 RGBA array
  lint(a)                     -> list of plain-English faults (lone pixels, holes, light pixels on the outline)
  sheet(a, title, path)       -> Jay's picture: game size first and large, then enlarged, on plain grey
  grid(a, path, box)          -> a numbered pixel grid for the artist
  pair(a, others, path)       -> black outlines side by side (working check that a look is not another look recut)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
GREY = (128, 128, 128)
N = 64


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def palette(spec):
    """'o=14101a u=3c3e50 ...' -> {letter: (r, g, b)}"""
    return {k: hexc(v) for k, v in (t.split("=") for t in spec.split())}


def frame(rows, pal, a=None):
    a = np.zeros((N, N, 4), np.uint8) if a is None else a
    for y, runs in rows.items():
        for x, s in runs:
            for i, ch in enumerate(s):
                if ch == " " or not 0 <= x + i < N:
                    continue
                if ch == ".":
                    a[y, x + i] = 0
                else:
                    a[y, x + i] = pal[ch] + (255,)
    return a


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def lint(a, edge_max=95, glow=()):
    """glow: colours of things that shine (a star, a flame core): they may sit on the outline and stand alone."""
    out = []
    glow = {tuple(g) for g in glow}
    op = a[..., 3] > 0
    H, W = op.shape
    for y in range(H):
        for x in range(W):
            nb = [(y + dy, x + dx) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= y + dy < H and 0 <= x + dx < W]
            if op[y, x] and tuple(int(v) for v in a[y, x][:3]) in glow:
                continue
            if op[y, x]:
                if not any(op[p] for p in nb):
                    out.append(f"lone pixel at {x},{y}")
                elif any(not op[p] for p in nb) or len(nb) < 4:
                    if len(nb) == 4 and lum(a[y, x]) > edge_max:
                        out.append(f"light pixel on the outline at {x},{y} (#%02x%02x%02x)" % tuple(a[y, x][:3]))
                else:
                    same = sum(1 for p in nb + [(y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1)]
                               if tuple(a[p][:3]) == tuple(a[y, x][:3]))
                    if same == 0 and lum(a[y, x]) > 60:
                        near = min(sum(abs(int(a[p][i]) - int(a[y, x][i])) for i in range(3)) for p in nb)
                        if near > 150:
                            out.append(f"speck at {x},{y} (nothing like it beside it)")
            elif len(nb) == 4 and all(op[p] for p in nb):
                out.append(f"hole at {x},{y}")
    return out


def _font(size):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def on_grey(a, z, pad=0):
    im = Image.fromarray(a, "RGBA")
    bg = Image.new("RGBA", (N + 2 * pad, N + 2 * pad), GREY + (255,))
    bg.alpha_composite(im, (pad, pad))
    return bg.resize((bg.width * z, bg.height * z), Image.NEAREST).convert("RGB")


def sheet(a, title, path, note="", frames=None):
    """Game size first and large (1x and 2x), then 7x. frames: optional list of arrays shown as a strip (effects)."""
    big = on_grey(a, 7)
    W, Hh = 64 + 128 + big.width + 96, big.height + 96
    out = Image.new("RGB", (W, Hh), (46, 46, 52))
    d = ImageDraw.Draw(out)
    d.text((16, 10), title, fill=(255, 255, 255), font=_font(20))
    d.text((16, 46), "GAME SIZE", fill=(255, 255, 255), font=_font(13))
    out.paste(on_grey(a, 1), (16, 66))
    out.paste(on_grey(a, 2), (96, 66))
    d.text((96, 198), "twice game size", fill=(200, 200, 200), font=_font(12))
    d.text((256, 46), "enlarged", fill=(255, 255, 255), font=_font(13))
    out.paste(big, (256, 66))
    if note:
        d.text((16, Hh - 22), note, fill=(200, 200, 200), font=_font(12))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    return path


def grid(a, path, box=(20, 22, 64, 64), z=14):
    im = Image.fromarray(a, "RGBA")
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    base = Image.new("RGBA", (w, h), (150, 150, 150, 255))
    base.alpha_composite(im.crop(box))
    M = 18
    out = Image.new("RGB", (w * z + M, h * z + M), (40, 40, 40))
    out.paste(base.convert("RGB").resize((w * z, h * z), Image.NEAREST), (M, M))
    d = ImageDraw.Draw(out)
    for i in range(w + 1):
        d.line([(M + i * z, M), (M + i * z, M + h * z)], fill=(70, 70, 70) if (x0 + i) % 4 == 0 else (125, 125, 125))
        if (x0 + i) % 4 == 0 and i < w:
            d.text((M + i * z + 1, 2), str(x0 + i), fill=(255, 255, 255))
    for j in range(h + 1):
        d.line([(M, M + j * z), (M + w * z, M + j * z)], fill=(70, 70, 70) if (y0 + j) % 4 == 0 else (125, 125, 125))
        if (y0 + j) % 4 == 0 and j < h:
            d.text((1, M + j * z + 1), str(y0 + j), fill=(255, 255, 255))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    return path


def pair(a, others, path, z=4):
    """Black outlines side by side, and how much of ours lies outside each other figure's outline."""
    ims = [a] + [np.array(Image.open(ROOT / p).convert("RGBA")) for p in others]
    out = Image.new("RGB", (len(ims) * N * z, N * z), (235, 235, 235))
    for i, f in enumerate(ims):
        m = Image.fromarray(((f[..., 3] > 0) * 255).astype(np.uint8)).resize((N * z, N * z), Image.NEAREST)
        out.paste((0, 0, 0), (i * N * z, 0), m)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    mine = a[..., 3] > 0
    res = []
    for p, f in zip(others, ims[1:]):
        o = f[..., 3] > 0
        res.append((p, round(100 * (mine ^ o).sum() / max(1, (mine | o).sum()))))
    return res


def text(a, pal):
    """The frame as letters (for checking a drawing by eye in the terminal)."""
    inv = {v: k for k, v in pal.items()}
    ys, xs = np.nonzero(a[..., 3])
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    lines = ["    " + "".join(str(x % 10) for x in range(x0, x1))]
    for y in range(y0, y1):
        lines.append("%2d  " % y + "".join(inv.get(tuple(a[y, x][:3]), "?") if a[y, x][3] else "." for x in range(x0, x1)))
    return "\n".join(lines)


def load(path, pal):
    """A letter grid file: a line 'origin X Y', then one line a pixel row ('.' empty). Lines starting with # are notes."""
    a = np.zeros((N, N, 4), np.uint8)
    x0 = y0 = 0
    y = None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        if line.startswith("origin"):
            _, x0, y0 = line.split()
            x0, y0, y = int(x0), int(y0), int(y0)
            continue
        if line.startswith("rule"):
            continue
        row = line[4:] if line[:2].strip().isdigit() else line
        for i, ch in enumerate(row.rstrip()):
            if ch not in ". " and 0 <= x0 + i < N and 0 <= y < N:
                a[y, x0 + i] = pal[ch] + (255,)
        y += 1
    return a


def save(a, pal, path, x0=22, y0=24, notes=""):
    inv = {v: k for k, v in pal.items()}
    lines = [("# " + n) for n in notes.splitlines()] + [f"origin {x0} {y0}",
             "ruler" + "".join(str(x % 10) for x in range(x0 + 1, N))[:0]]
    lines[-1] = "ruler " [:4].ljust(4) + "".join(str(x % 10) for x in range(x0, N))
    for y in range(y0, N):
        lines.append("%2d  " % y + "".join(inv[tuple(a[y, x][:3])] if a[y, x][3] else "." for x in range(x0, N)))
    Path(path).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def run(name, title, pal, others=("vanguard", "ranger", "arcanist", "mystic"), src=None, box=(20, 22, 64, 64), glow=""):
    """Build one east frame from art/shop/<kind>/<name>_E.txt: frame, Jay's sheet, the artist's grid, lint, outline pair."""
    src = Path(src)
    a = load(src, pal)
    out = ROOT / "art" / "shop" / "out" / name
    out.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a, "RGBA").save(out / "E_0.png")
    sheet(a, title, out / "sheet.png")
    grid(a, ROOT / ".local" / "review" / "sh5" / f"{name}_grid.png", box)
    import json
    gl = [list(pal[ch]) for ch in glow]
    (out / "meta.json").write_text(json.dumps({"glow": gl}), encoding="utf-8")
    faults = lint(a, glow=gl)
    for f in faults:
        print("LINT", f)
    if others:
        print("outline differs from", pair(a, [f"art/output/{n}/frames/E_0.png" for n in others],
                                           ROOT / ".local" / "review" / "sh5" / f"{name}_pair.png"))
    ys, xs = np.nonzero(a[..., 3])
    print(name, "box", xs.min(), ys.min(), xs.max(), ys.max(), "colours", len({tuple(c) for c in a[a[..., 3] > 0][:, :3]}),
          "lint", len(faults))
    return a


def compose(rows, pal, path, notes="", x0=22, y0=20):
    """First lay-in of a letter grid from runs {y: [(x, 'letters'), ...]} (later runs overwrite); a run that leaves the
    canvas is an error. After this the grid file is the drawing and is edited row by row (art/shop/edit.py)."""
    for y, runs in rows.items():
        for x, s in runs:
            if x < x0 or x + len(s) > N or not y0 <= y < N:
                raise SystemExit(f"row {y}: run at {x} of {len(s)} letters leaves the canvas")
    save(frame(rows, pal), pal, path, x0, y0, notes)
