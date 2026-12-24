#!/usr/bin/env python3
"""Measure how Tibia draws its missiles and hit effects, so ours are drawn the same way (Jay, 2026-12-24, on our first
spell looks: "it looks like its from another game").

  python art/effects/hand/tibia_measure.py                    # the stock missiles and hits our class basics replace
  python art/effects/hand/tibia_measure.py ours               # the same numbers for our hand-drawn ones, to compare

For each: size on the tile, how many colours, how many of its pixels are see-through, how dark its darkest edge is,
how many frames, and how the amount drawn rises and falls frame by frame. The numbers went into
art/effects/hand/TIBIA_MANNER.md. Pictures hold stock sprites: .local/review/tools/fxview/ only.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "tools"))
import fxview  # noqa: E402

MISSILES = [(4, "fire"), (5, "energy"), (29, "ice"), (37, "small ice"), (30, "earth"), (39, "small earth"), (3, "arrow"),
            (2, "bolt"), (1, "spear"), (31, "holy"), (38, "small holy")]
HITS = [(37, "fire attack"), (16, "hit by fire"), (12, "energy hit"), (303, "purple spark"), (44, "ice attack"),
        (42, "ice area"), (272, "hit area green"), (1, "draw blood"), (4, "block hit"), (3, "poff"), (46, "small plants")]


def lum(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def measure(im):
    a = np.asarray(im.convert("RGBA")).astype(int)
    al = a[..., 3]
    on = al > 0
    if not on.any():
        return None
    ys, xs = np.nonzero(on)
    solid = al == 255
    cols = {tuple(p) for p in a[on][:, :3]}
    # edge pixels: drawn pixels with an empty 4-neighbour
    pad = np.pad(on, 1)
    edge = on & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    L = lum(a[..., :3])
    return dict(w=xs.max() - xs.min() + 1, h=ys.max() - ys.min() + 1, px=int(on.sum()), colours=len(cols),
                soft=float((on & ~solid).sum()) / on.sum(), edge_lum=float(L[edge].mean()), in_lum=float(L[on & ~edge].mean()) if (on & ~edge).any() else float("nan"),
                top=int(ys.min()), bottom=int(ys.max()), H=a.shape[0], W=a.shape[1])


def report(label, fs, missile):
    ms = [m for m in (measure(f) for f in fs) if m]
    if not ms:
        print(f"{label}: nothing drawn"); return
    if missile:
        e = measure(fs[5]) if len(fs) == 9 and measure(fs[5]) else ms[0]
        d = measure(fs[2]) if len(fs) == 9 and measure(fs[2]) else ms[0]
        print(f"{label}: east {e['w']}x{e['h']} px, {e['px']} px drawn, {e['colours']} colours, see-through {e['soft']:.0%}, "
              f"edge brightness {e['edge_lum']:.0f}, inside {e['in_lum']:.0f}; north-east {d['w']}x{d['h']}, {d['px']} px")
    else:
        peak = max(ms, key=lambda m: m["px"])
        print(f"{label}: {len(fs)} frames, cell {peak['W']}x{peak['H']}, peak {peak['w']}x{peak['h']} px ({peak['px']} px), "
              f"{peak['colours']} colours at peak, see-through {peak['soft']:.0%}, edge brightness {peak['edge_lum']:.0f}, inside {peak['in_lum']:.0f}; "
              f"px per frame {[m['px'] for m in ms]}; rows {peak['top']}-{peak['bottom']}")


def sheet(rows, out, Z=4):
    W = max(sum(f.size[0] for f in fs) + 4 * len(fs) for _, fs in rows) * Z + 8
    H = sum(max(f.size[1] for f in fs) * Z + 8 for _, fs in rows)
    im = Image.new("RGB", (W, H), fxview.BG)
    y = 4
    for _, fs in rows:
        x = 4
        for f in fs:
            g = f.resize((f.size[0] * Z, f.size[1] * Z), Image.NEAREST)
            im.paste(g, (x, y), g)
            x += g.size[0] + 4 * Z
        y += max(f.size[1] for f in fs) * Z + 8
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(out)


def main(argv):
    if argv[:1] == ["ours"]:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import handfx
        names = argv[1:] or ["ember_bolt", "violet_spark", "ice_shard", "trail_arrow", "thorn_dart", "ember_hit", "violet_hit", "frost_hit", "arrow_hit"]
        for n in names:
            if handfx.marks(n)[0] == "missile":
                _, nine = handfx.missile(n)
                report("ours " + n, [Image.fromarray(nine[d], "RGBA") for d in handfx.DIRS], True)
            else:
                pal, fs = handfx.load(n)
                report("ours " + n, [Image.fromarray(f, "RGBA") for f in fs], False)
        return
    rows = []
    for tid, name in MISSILES:
        fs = fxview.frames(tid, 4)
        report(f"missile {tid} {name}", fs, True); rows.append((name, fs))
    sheet(rows, fxview.OUT / "measure_missiles.png")
    rows = []
    for tid, name in HITS:
        fs = fxview.frames(tid, 3)
        report(f"effect {tid} {name}", fs, False); rows.append((name, fs))
    sheet(rows, fxview.OUT / "measure_hits.png", Z=3)


if __name__ == "__main__":
    main(sys.argv[1:])
