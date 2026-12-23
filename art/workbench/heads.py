#!/usr/bin/env python3
"""The NPC head library's tool (PL5 plan B): look at and place the hand-drawn heads of art/heads/library.py.

  python art/workbench/heads.py list
  python art/workbench/heads.py sheet [--out FILE]       # every piece, four directions, 6x and game size, plain grey
  python art/workbench/heads.py show <piece> [--hair brown --hat red --skin fair --beard]
  python art/workbench/heads.py selftest                 # the base still is the approved head, every piece fits its cell

From code:  heads.grid(view, pieces) -> the letters;  heads.stamp(rgba_array, view, pieces, hair=..., hat=..., skin=...,
feather=..., origin=(24, 26)) paints a head onto a 64x64 frame (clearing where a piece says so). `pieces` is a list
drawn in order, e.g. ["long", "beard"] or ["cropped", "kettle_helm"]; the base head is always under them.
Pictures go to .local/review/pl5/heads/ (the lead looks before anything goes further).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "heads"))
import library as L  # noqa: E402

VIEWS = "SENW"
OUT = ROOT / ".local" / "review" / "pl5" / "heads"


def _chain(piece):
    p = L.PIECES[piece]
    return (_chain(p["on"]) if p.get("on") else []) + [piece]


def grid(view, pieces=()):
    g = [list(L.BASE[view].get(r, "." * L.W).ljust(L.W, ".")) for r in range(L.H)]
    for name in [q for p in pieces for q in _chain(p)]:
        for r, segs in L.PIECES[name][view].items():
            for c0, s in segs:
                for i, ch in enumerate(s):
                    if ch != ".":
                        g[r][c0 + i] = ch
    return ["".join(r) for r in g]


def colours(hair="brown", skin="fair", hat="linen", feather="white"):
    m = dict(L.OUTLINE)
    m.update({str(i + 1): c for i, c in enumerate(L.HAIR[hair])})
    m.update({ch: c for ch, c in zip("abcd", L.SKIN[skin])})
    m.update({ch: c for ch, c in zip("pqrs", L.HAT[hat])})
    m.update({ch: c for ch, c in zip("fg", L.FEATHER[feather])})
    m["m"] = L.LIPS[skin]
    return m


def stamp(a, view, pieces=(), origin=L.ORIGIN, **cols):
    m = colours(**cols)
    for r, row in enumerate(grid(view, pieces)):
        for c, ch in enumerate(row):
            x, y = origin[0] + c, origin[1] + r
            if ch == "." or not (0 <= x < a.shape[1] and 0 <= y < a.shape[0]):
                continue
            a[y, x] = (0, 0, 0, 0) if ch == "_" else (*m[ch], 255)
    return a


def picture(view, pieces=(), **cols):
    a = np.zeros((L.H, L.W, 4), np.uint8)
    return Image.fromarray(stamp(a, view, pieces, origin=(0, 0), **cols))


SHOW = [("short", {}), ("cropped", {"hair": "black"}), ("long", {"hair": "fair"}), ("bun", {"hair": "red"}),
        ("braid", {"hair": "fair"}), ("short", {"hair": "grey"}), ("short", {"hair": "white"}), ("beard", {}),
        ("moustache", {"hair": "black"}), ("kerchief", {"hat": "red"}), ("flat_cap", {"hat": "brown"}),
        ("feathered_cap", {"hat": "green", "feather": "red"}), ("kettle_helm", {"hat": "steel"}),
        ("hood", {"hat": "blue"}), ("straw_hat", {"hat": "straw"}),
        ("woman", {}), (("woman", "long"), {"hair": "red"}), (("woman", "kerchief", "low_bun"), {"hat": "teal", "hair": "black"}),
        (("woman", "kettle_helm", "low_bun"), {"hat": "steel", "hair": "fair"}),
        ("elder", {"hair": "grey"}), (("elder", "thin"), {"hair": "grey"}), (("elder", "thin", "beard"), {"hair": "white"}),
        (("elder", "woman", "kerchief", "low_bun"), {"hat": "wine", "hair": "white"}),
        ("thin", {"hair": "grey", "skin": "tan"}), (("woman", "bun"), {"hair": "brown", "skin": "dark"}),
        ("hood", {"hat": "archive"}), ("hood", {"hat": "charcoal"}),
        ("kerchief", {"hat": "mustard"}), ("flat_cap", {"hat": "olive"}), ("flat_cap", {"hat": "grey"}),
        ("feathered_cap", {"hat": "wine", "feather": "white"}),
        ("mask", {"hat": "wine"}), (("mask", "hood"), {"hat": "wine"}), ("bandage", {"hat": "linen"}),
        (("cropped", "bandage"), {"hat": "linen", "hair": "black"})]


def sheet(out=None):
    Z, pad = 6, 10
    cw, ch = L.W * Z + pad, L.H * Z + L.H + 34
    im = Image.new("RGBA", (4 * cw * 4 + pad, ((len(SHOW) + 3) // 4) * ch + 30), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((pad, 6), "NPC head library: the approved head and its pieces, facing south, east, north, west (6x, game size under)", fill=(0, 0, 0))
    for i, (piece, cols) in enumerate(SHOW):
        bx, by = (i % 4) * 4 * cw + pad, (i // 4) * ch + 30
        piece, label0 = (piece, piece) if isinstance(piece, str) else (list(piece), " + ".join(piece))
        label = label0 + ("" if not cols else "  (" + ", ".join(f"{k} {v}" for k, v in cols.items()) + ")")
        d.text((bx, by), label, fill=(0, 0, 0))
        for k, v in enumerate(VIEWS):
            p = picture(v, [piece] if isinstance(piece, str) else piece, **cols)
            im.alpha_composite(p.resize((L.W * Z, L.H * Z), Image.Resampling.NEAREST), (bx + k * cw, by + 14))
            im.alpha_composite(p, (bx + k * cw + L.W * Z // 2 - 10, by + 16 + L.H * Z))
    out = Path(out) if out else OUT / "head_library.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out)
    print(f"wrote {out}")


def selftest():
    bad = 0
    for v in VIEWS:                                         # the base is the approved head, pixel for pixel
        f = ROOT / "art" / "output" / "vanguard" / "frames" / f"{v}_0.png"
        if f.exists():
            a = np.array(Image.open(f).convert("RGBA"))
            m = colours()
            skin_any = {tuple(c) for s in L.SKIN.values() for c in s}
            for r, row in enumerate(grid(v)):
                for c, chh in enumerate(row):
                    if chh in ".#abcd":
                        continue
                    px = tuple(int(q) for q in a[L.ORIGIN[1] + r, L.ORIGIN[0] + c][:3])
                    if px != m[chh]:
                        bad += 1
                        print(f"  base {v} row {r} col {c}: library {m[chh]}, the Vanguard has {px}")
    for name, p in L.PIECES.items():
        for v in VIEWS:
            for r, segs in p[v].items():
                for c0, s in segs:
                    if not (0 <= r < L.H and 0 <= c0 and c0 + len(s) <= L.W) or set(s) - set("._o#12345abcdpqrsfgm"):
                        bad += 1
                        print(f"  {name} {v} row {r}: does not fit the cell or uses an unknown letter: {c0} {s!r}")
        for v, eyes in (("S", ((14, 8), (14, 12))), ("E", ((9, 13), (13, 13)))):       # a piece never takes an eye away
            g = grid(v, [name])
            for r, c in eyes:
                if g[r][c] != "#":
                    bad += 1
                    print(f"  {name} {v}: covers the eye at row {r}, column {c}")
    print("heads selftest:", "PASS" if not bad else f"{bad} fault(s)")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("sheet")
    s.add_argument("--out")
    s = sub.add_parser("show")
    s.add_argument("pieces", nargs="+")
    for k, d in (("hair", "brown"), ("hat", "linen"), ("skin", "fair"), ("feather", "white")):
        s.add_argument(f"--{k}", default=d)
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for n, p in L.PIECES.items():
            print(f"{n:15s} {p['what']}")
        print("hair:", ", ".join(L.HAIR), "| skin:", ", ".join(L.SKIN), "| hat:", ", ".join(L.HAT), "| feather:", ", ".join(L.FEATHER))
    elif a.cmd == "sheet":
        sheet(a.out)
    elif a.cmd == "show":
        Z = 10
        im = Image.new("RGBA", (4 * (L.W * Z + 10), L.H * Z), (150, 150, 150, 255))
        for k, v in enumerate(VIEWS):
            p = picture(v, a.pieces, hair=a.hair, hat=a.hat, skin=a.skin, feather=a.feather)
            im.alpha_composite(p.resize((L.W * Z, L.H * Z), Image.Resampling.NEAREST), (k * (L.W * Z + 10), 0))
        OUT.mkdir(parents=True, exist_ok=True)
        f = OUT / ("show_" + "_".join(a.pieces) + ".png")
        im.convert("RGB").save(f)
        print(f"wrote {f}")
    else:
        sys.exit(1 if selftest() else 0)


if __name__ == "__main__":
    main()
