#!/usr/bin/env python3
"""AI2, the Unrelieved Watchman facing south, west and north (Jay, 2026-12-27, on the east picture: "approve").
Built the way the approved east picture was (art/sketches/ai2_watchman_lean.py): Tibia's ghost (look 48, read at run
time) lends each view's lean, size and trailing robe; ours are the teal, the brimmed iron helm, the black face (two
eyes facing south, one facing west, none from behind), the halberd and the lit lantern. The pictures stay in .local
(a Tibia frame is under each).

  python art/sketches/ai2_watchman_views.py     # -> .local/review/season2/watchman/views/{S,W,N,E}_0.png, sample.png
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ai2_watchman_lean import LINE, TEAL, BLACK, EYE, IRON, WOOD, GLOW, put, figure   # noqa: E402

OUT = ROOT / ".local" / "review" / "season2" / "watchman" / "views"

# per view: the head's middle, where the brim crosses it (a row at the head's middle column and its slope), the face,
# the halberd (shaft column at row 40, rows it runs, which side the blade is on, whether the body hides it), the fist
# on the shaft and the sleeve to it, where the lantern hangs, and the hem's tears
VIEWS = {
    "S": dict(head=(38, 42), brim=(41, 0.45), span=(31, 46),
              face=[(x, y) for y in range(42, 47) for x in range(34, 43) if not (y == 46 and x in (34, 42))],
              eyes=[(35, 43), (36, 43), (39, 44), (40, 44)], glow=[(36, 44), (40, 45)],
              shaft=(29, 15, 61), blade=-1, behind=False, fist=(28, 46), sleeve=[(31, 46), (32, 46), (33, 47), (34, 47), (31, 47), (32, 47)],
              lantern=(42, 58), cord=[(43, 57)], tears=[(62, 55), (63, 54), (58, 57), (59, 57), (55, 58)]),
    "W": dict(head=(35, 35), brim=(36, -0.45), span=(28, 41),
              face=[(31, 37), (32, 37), (33, 37), (31, 38), (32, 38), (33, 38), (34, 38), (32, 39), (33, 39), (31, 36)],
              eyes=[(31, 37), (32, 37)], glow=[(32, 38)],
              shaft=(27, 13, 54), blade=-1, behind=False, fist=(26, 43), sleeve=[(29, 43), (30, 43), (31, 43), (32, 43), (33, 42), (34, 42), (29, 44), (30, 44), (31, 44)],
              lantern=(51, 47), cord=[(52, 46), (53, 45), (54, 44)], tears=[(52, 57), (53, 57), (56, 55), (57, 54), (50, 57)]),
    "N": dict(head=(35, 34), brim=(38, -0.3), span=(28, 43),
              face=[], eyes=[], glow=[],
              shaft=(46, 13, 41), blade=1, behind=True, fist=None, sleeve=[],
              lantern=(30, 47), cord=[(33, 45), (32, 46), (31, 46)], tears=[(48, 58), (49, 58), (53, 55), (54, 54), (46, 59)]),
}


def view(v):
    k = VIEWS[v]
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        t = C._canvas([C.tibia_look(48).frames[v][0]], 64)[0]
    lum = (t[..., 0].astype(float) * 3 + t[..., 1] * 4 + t[..., 2]) / 8
    body = np.zeros_like(t)
    cells = [(y, x) for y, x in zip(*np.nonzero(t[..., 3])) if lum[y, x] >= 45]
    ls = np.array([lum[y, x] for y, x in cells])
    order = ls.argsort().argsort() / max(1, len(ls) - 1)
    for (y, x), r in zip(cells, order):
        body[y, x] = (*TEAL[min(len(TEAL) - 1, int(r * len(TEAL)))], 255)
    for y, x in zip(*np.nonzero((t[..., 3] > 0) & (lum < 45))):
        body[y, x] = (*LINE, 255)
    hx, hy = k["head"]
    by, slope = k["brim"]
    brim_at = lambda x: by + (x - hx) * slope
    # ---- the helm: a smooth iron dome over the head above the brim, lit from the upper left
    for y in range(hy - 9, hy + 9):
        for x in range(k["span"][0], k["span"][1]):
            if not body[y, x, 3] or (x - hx) ** 2 + (y - hy) ** 2 > 81 or y > brim_at(x):
                continue
            lit = -((x - hx + 2) * 0.6 + (y - hy + 3) * 0.8) / 5
            body[y, x] = (*IRON[max(0, min(4, int(2.2 + lit * 2.2)))], 255)
    for x in range(k["span"][0], k["span"][1]):                         # the brim, a little past the head each side
        y = int(round(brim_at(x)))
        near = [body[yy, xx, 3] for yy in range(y - 1, y + 2) for xx in range(x - 1, x + 2)]
        if any(near):
            put(body, x, y, IRON[3])
            put(body, x, y + 1, IRON[0])
    # ---- under the brim: the black face and its eyes, only where this view shows a face
    for x, y in k["face"]:
        put(body, x, y, BLACK)
    for x, y in k["eyes"]:
        put(body, x, y, EYE)
    for x, y in k["glow"]:
        put(body, x, y, GLOW[1])
    for x, y in k["tears"]:
        body[y, x] = 0
    # ---- the halberd: a long shaft leaning as he does, the axe blade and spike on top
    tool = np.zeros_like(t)
    sx, y0, y1 = k["shaft"]
    col = lambda y: int(round(sx + (y - 40) * 0.12))
    for y in range(y0, y1):
        put(tool, col(y), y, WOOD[1])
        put(tool, col(y) + 1, y, WOOD[0])
    for dy in (-4, -3, -2, -1):
        put(tool, col(y0), y0 + dy, IRON[4])
        put(tool, col(y0) + 1, y0 + dy, IRON[2])
    s = k["blade"]
    for n, w in enumerate((2, 4, 5, 6, 6, 6, 5, 4, 2)):                 # the crescent blade
        for i in range(w):
            x = col(y0) + (2 + i if s > 0 else -1 - i)
            put(tool, x, y0 + n, IRON[4 if i == w - 1 else 3 if i >= w - 3 else 2])
    for i in range(3):                                                  # the back hook, on the other side
        put(tool, col(y0) + (-1 - i if s > 0 else 2 + i), y0 + 3 + (i > 1), IRON[3])
    out = np.zeros_like(t)
    if k["behind"]:
        out[tool[..., 3] > 0] = tool[tool[..., 3] > 0]
    out[body[..., 3] > 0] = body[body[..., 3] > 0]
    if not k["behind"]:
        out[tool[..., 3] > 0] = tool[tool[..., 3] > 0]
    for x, y in k["sleeve"]:
        put(out, x, y, TEAL[4 if y % 2 else 5])
    if k["fist"]:
        fx, fy = k["fist"]
        for dx, dy, c in ((0, 0, TEAL[8]), (1, 0, TEAL[8]), (2, 0, TEAL[6]), (0, 1, TEAL[8]), (1, 1, TEAL[7]), (2, 1, TEAL[5]),
                          (0, 2, TEAL[7]), (1, 2, TEAL[6]), (2, 2, TEAL[4])):
            put(out, fx + dx, fy + dy, c)
    # ---- the lantern, hanging lit from his other hand
    for x, y in k["cord"]:
        put(out, x, y, TEAL[6])
    lx, ly = k["lantern"]
    for dx, dy, c in ((1, 0, IRON[1]), (2, 0, IRON[1]), (0, 1, IRON[0]), (1, 1, IRON[2]), (2, 1, IRON[2]), (3, 1, IRON[0]),
                      (0, 2, IRON[0]), (1, 2, GLOW[2]), (2, 2, GLOW[1]), (3, 2, IRON[0]),
                      (0, 3, IRON[0]), (1, 3, GLOW[1]), (2, 3, GLOW[2]), (3, 3, IRON[0]),
                      (0, 4, IRON[0]), (1, 4, GLOW[0]), (2, 4, GLOW[1]), (3, 4, IRON[0]),
                      (0, 5, IRON[0]), (1, 5, IRON[1]), (2, 5, IRON[1]), (3, 5, IRON[0])):
        put(out, lx + dx, ly + dy, c)
    # ---- the outline, last, outside whatever was added
    op = out[..., 3] > 0
    pd = np.pad(op, 1)
    for y, x in zip(*np.nonzero(~op)):
        if pd[y + 1, x] or pd[y + 1, x + 2] or pd[y, x + 1] or pd[y + 2, x + 1]:
            out[y, x] = (*LINE, 255)
    return out, t


def grey(f, z):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        east, te = figure()
    pics = {"E": (east, te)}
    for v in "SWN":
        pics[v] = view(v)
    for v, (f, _) in pics.items():
        Image.fromarray(f).save(OUT / f"{v}_0.png")
    Z = 5
    names = {"E": "east (approved)", "S": "NEW: south", "W": "NEW: west", "N": "NEW: north"}
    im = Image.new("RGBA", (12 + 4 * (64 * Z + 10), 110 + 2 * (64 * Z + 24)), (128, 128, 128, 255))
    d = ImageDraw.Draw(im)
    d.text((12, 6), "The Unrelieved Watchman in all four directions. Game size first, then enlarged; Tibia's ghost, whose lean each stands on, below.", fill=(255, 255, 255))
    for i, v in enumerate("ESWN"):
        x = 12 + i * (64 * Z + 10)
        im.alpha_composite(grey(pics[v][0], 1), (x, 22))
        d.text((x + 70, 50), names[v], fill=(255, 255, 255))
        im.alpha_composite(grey(pics[v][0], Z), (x, 96))
        im.alpha_composite(grey(pics[v][1], Z), (x, 96 + 64 * Z + 20))
    im.convert("RGB").save(OUT / "sample.png")
    print(OUT / "sample.png")


if __name__ == "__main__":
    main()
