#!/usr/bin/env python3
"""Spell effects drawn by hand (brief 2026-12-23: our 18 effects were soft and half see-through beside the stock ones).

  python art/effects/hand/handfx.py steel_arc [--as steel_arc_r2] [--beside 216 171]   # frames + a sheet under
                                                                    # .local/review/fx_hand/ (--as: the sheet's name)
  python art/effects/hand/handfx.py --page rank3_r1 ember_pillar:16 ice_spires:53   # several effects on one sheet
  python art/effects/hand/handfx.py text ice_spires 7                # one frame's letters with a ruler (read before a hand pass)
  python art/effects/hand/handfx.py put ice_spires 7 30 40 "olo/_w_"  # the hand pass: letters written at x y ("/" next row, "_" keep)
  python art/effects/hand/handfx.py --check                         # every hand effect keeps the manner's rules

An effect is a text file here, <name>.txt: a line "# palette" with letter=rrggbb pairs, then "# frame N" and the
frame's rows of letters ("." is nothing). A row is one tile wide (32) or two (64); the frame stands on the bottom-right
tile of the game's 64x64 cell, as the made effects do. Every pixel is fully there or not: no see-through, no blending.
The letters are the drawing: they are edited by hand, pixel by pixel, and nothing regenerates them.

Nothing here is installed: art/effects/paints.py and art/effects/output/ are untouched until the lead has passed an
effect. The sheet lays ours beside stock effects (comparison only), so it stays under .local/.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
OUT = ROOT / ".local" / "review" / "fx_hand"
BG = (96, 112, 84)


SIZE = {}                                                   # name -> 32 or 64, as drawn


def load(name):
    pal, frames, cur = {}, [], None
    for line in (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("# palette"):
            for pair in line.split()[2:]:
                k, v = pair.split("=")
                pal[k] = tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
        elif line.startswith("# frame"):
            cur = []
            frames.append(cur)
        elif line.strip() and not line.startswith("#") and cur is not None:
            cur.append(line.rstrip("\n"))
    out = []
    for n, rows in enumerate(frames):
        h, w = len(rows), max(len(r) for r in rows)
        if h not in (32, 64) or h != w or any(len(r) != w for r in rows):
            raise SystemExit(f"{name}: frame {n} is not a square of 32 or 64 letters "
                             f"({h} rows, widths {sorted(set(len(r) for r in rows))})")
        a = np.zeros((64, 64, 4), np.uint8)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    a[64 - h + y, 64 - w + x] = (*pal[ch], 255)
        out.append(a)
        SIZE[name] = w
    return pal, out


def faults(name):
    """The manner's rules that can be counted: clean tone count, a beat (grow, hold, break), nothing see-through."""
    pal, fs = load(name)
    px = [int((f[..., 3] > 0).sum()) for f in fs]
    bad = []
    if len(pal) > 9:
        bad.append(f"{len(pal)} colours (3 to 5 tones per colour, two colours at most)")
    peak = px.index(max(px))
    if not (1 <= peak <= len(fs) - 2):
        bad.append(f"the fullest frame is frame {peak}: no swell before it or no break-up after it")
    if px[-1] > max(px) * 0.25:
        bad.append(f"the last frame still holds {px[-1]} px of the peak's {max(px)}: it should have broken up")
    if any(px[i] == 0 for i in range(len(px))):
        bad.append("an empty frame")
    return px, bad


def rows_for(name, beside=()):
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import fxview
    pal, fs = load(name)
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(fs):
        Image.fromarray(f).save(d / f"frame_{i:02d}.png")
    rows = [(f"{name}: drawn by hand", [Image.fromarray(f) for f in fs])]
    old = sorted((ROOT / "art" / "effects" / "output" / name).glob("frame_*.png"))
    if old:
        rows.append((f"{name}: as it is in the game today", [Image.open(f).convert("RGBA") for f in old]))
    for b in beside:
        rows.append((f"stock effect {b} (comparison only)", fxview.frames(int(b))))
    return rows


def page(out, groups, Z=3):
    """Several effects on one sheet: groups is [(name, [stock numbers])]; each row enlarged with game size under it."""
    rows = [r for name, beside in groups for r in rows_for(name, beside)]
    n = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (n * 64 * Z + 20, len(rows) * (64 * Z + 64 + 30) + 10), (150, 150, 150))
    dr = ImageDraw.Draw(im)
    y = 6
    for label, frs in rows:
        dr.text((8, y), label, fill=(0, 0, 0))
        y += 14
        for i, f in enumerate(frs):
            c = Image.new("RGBA", (64, 64), BG + (255,))
            c.alpha_composite(f, (64 - f.width, 64 - f.height))
            im.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (10 + i * 64 * Z, y))
            im.paste(c.convert("RGB"), (10 + i * 64 * Z + (64 * Z - 64) // 2, y + 64 * Z + 4))
        y += 64 * Z + 64 + 16
    im.save(OUT / f"{out}.png")
    for name, _ in groups:
        px, bad = faults(name)
        print(f"{name}: pixels per frame {px}", *("FAULT: " + b for b in bad))
    print(OUT / f"{out}.png")


def sheet(name, beside=(), out=None):
    out = out or name
    rows = rows_for(name, beside)
    pal, fs = load(name)
    Z = 4
    n = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (n * 64 * Z + 20, len(rows) * (64 * Z + 64 + 30) + 10), (150, 150, 150))
    dr = ImageDraw.Draw(im)
    y = 6
    for label, frs in rows:
        dr.text((8, y), label, fill=(0, 0, 0))
        y += 14
        for i, f in enumerate(frs):
            c = Image.new("RGBA", (64, 64), BG + (255,))
            c.alpha_composite(f, (64 - f.width, 64 - f.height))
            im.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (10 + i * 64 * Z, y))
            im.paste(c.convert("RGB"), (10 + i * 64 * Z + 96, y + 64 * Z + 4))
        y += 64 * Z + 64 + 16
    im.save(OUT / f"{out}.png")
    Z = 10                                                  # the frames alone, large, for the pixel-by-pixel look
    w = SIZE[name]
    Z = 10 if w == 32 else 6
    big = Image.new("RGB", (len(fs) * (w * Z + 8) + 8, w * Z + 16), (150, 150, 150))
    for i, f in enumerate(fs):
        c = Image.new("RGBA", (w, w), BG + (255,))
        c.alpha_composite(Image.fromarray(f).crop((64 - w, 64 - w, 64, 64)))
        big.paste(c.resize((w * Z, w * Z), Image.NEAREST).convert("RGB"), (8 + i * (w * Z + 8), 8))
    big.save(OUT / f"{out}_big.png")
    px, bad = faults(name)
    print(f"{name}: {len(fs)} frames, {len(pal)} colours, pixels per frame {px}")
    for b in bad:
        print("  FAULT:", b)
    print(OUT / f"{out}.png")
    print(OUT / f"{out}_big.png")


def _split(name):
    """The file as (head lines, [frame rows]) so one frame can be read or changed in place."""
    lines = (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    head, frames = [], []
    for ln in lines:
        if ln.startswith("# frame"):
            frames.append([])
        elif frames and ln.strip() and not ln.startswith("#"):
            frames[-1].append(ln)
        elif not frames:
            head.append(ln)
    return head, frames


def _join(name, head, frames):
    out = list(head)
    for i, rows in enumerate(frames):
        out.append(f"# frame {i}")
        out += rows
    (HERE / f"{name}.txt").write_bytes(("\n".join(out) + "\n").encode())


def text(name, n):
    """One frame's letters with a ruler, cut to where the drawing is: the picture to read before a hand pass."""
    _, frames = _split(name)
    rows = frames[n]
    ys = [y for y, r in enumerate(rows) if r.strip(".")]
    if not ys:
        print("(empty)")
        return
    x0 = min(len(r) - len(r.lstrip(".")) for r in rows if r.strip("."))
    x1 = max(len(r.rstrip(".")) for r in rows)
    x0 = max(0, x0 - 2)
    x1 = min(len(rows[0]), x1 + 2)
    print("    " + "".join(str((x // 10) % 10) for x in range(x0, x1)))
    print("    " + "".join(str(x % 10) for x in range(x0, x1)))
    for y in range(max(0, ys[0] - 1), min(len(rows), ys[-1] + 2)):
        print(f"{y:3d} " + rows[y][x0:x1])


def put(name, n, x, y, art):
    """Hand pass: write letters into frame n from (x, y); "/" starts the next row, "_" leaves a pixel as it is."""
    head, frames = _split(name)
    pal, _ = load(name)
    for dy, run in enumerate(art.split("/")):
        row = list(frames[n][y + dy])
        for dx, ch in enumerate(run):
            if ch == "_":
                continue
            if ch != "." and ch not in pal:
                raise SystemExit(f"{name}: '{ch}' is not in the palette ({''.join(pal)})")
            row[x + dx] = ch
        frames[n][y + dy] = "".join(row)
    _join(name, head, frames)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "text":                          # text <name> <frame>
        text(args[1], int(args[2]))
        sys.exit(0)
    if args and args[0] == "put":                           # put <name> <frame> <x> <y> <letters/next row>  (repeatable: x y art ...)
        rest = args[3:]
        for i in range(0, len(rest), 3):
            put(args[1], int(args[2]), int(rest[i]), int(rest[i + 1]), rest[i + 2])
        sys.exit(0)
    if args and args[0] == "--check":
        n = 0
        for f in sorted(HERE.glob("*.txt")):
            px, bad = faults(f.stem)
            n += len(bad)
            print(f.stem, "ok" if not bad else bad)
        sys.exit(1 if n else 0)
    if args and args[0] == "--page":                        # --page <sheet name> name:216,249 name2:53 ...
        page(args[1], [(g.split(":")[0], g.split(":")[1].split(",") if ":" in g else []) for g in args[2:]])
        sys.exit(0)
    out = None
    if "--as" in args:                                      # a new file name for the sheet (a new round keeps the old)
        i = args.index("--as")
        out = args[i + 1]
        del args[i:i + 2]
    beside = args[args.index("--beside") + 1:] if "--beside" in args else []
    sheet(args[0], beside, out)
