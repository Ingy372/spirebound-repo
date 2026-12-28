#!/usr/bin/env python3
"""AI2: the Unrelieved Watchman walking SOUTH, WEST and NORTH (Jay approved the east walk, 2026-12-27, sixth set).

His approved south is not his approved east flipped corner to corner (697 of 1,013 pixels differ; west and north are
their own drawings too), so each approved standing picture is moved the way the east one was: it follows Tibia's
ghost (look 48) in that direction, and the same cloth and lantern life is laid on it.
  * the slide: the ghost's own, measured per direction. South: 0 1 2 3 4 3 2 1 px left and 0 2 5 7 10 8 5 3 px up
    (the east slide flipped, as Tibia builds it). West: the ghost slides 7 px right and 7 px down; north the same.
    Our west and north figures stand 3 to 4 px from the right and bottom edges of their picture, so their slide is
    the ghost's scaled to the room there is (west 3 right and 4 down, north 4 right and 3 down).
  * the robe's lower third trails up to 3 px behind the slide and opens up to 2 px and closes twice in the walk;
  * the sleeve to the halberd hangs a pixel lower on every other pair of steps (south and west; north shows none);
  * the lantern swings 2 px each way on its cord and its flame flickers. It is lifted off the standing picture
    first (the view is built once more without it), so nothing is left behind.
Helm, face and halberd are the approved picture's, pixel for pixel, only moved.

  python art/sketches/ai2_watchman_walks.py    # -> .local/review/season2/watchman/walk_<d>/frames/<D>_k.png, walk4/{walk.gif, strip.png}
(the frames are built on a Tibia frame and the film shows Tibia's ghost: all of it stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
BASE = ROOT / ".local" / "review" / "season2" / "watchman"
GREY = (128, 128, 128, 255)
TRAIL = (0, 1, 2, 3, 3, 2, 1, 0)
OPEN = (0, 1, 2, 1, 0, 1, 2, 1)
SLEEVE = (0, 1, 1, 0, 0, 1, 1, 0)
SWING = (0, 1, 2, 1, 0, -1, -2, -1)
# per direction: the slide (dx, dy per step), the robe's lower third (from this row down, from this column right; south
# is worked flipped corner to corner, where its hem lies as east's does), and which way the hem lags
MOVE = {
    "S": dict(dx=(0, -1, -2, -3, -4, -3, -2, -1), dy=(0, -2, -5, -7, -10, -8, -5, -3), row=53, col=0, lag=1, flip=True),
    "W": dict(dx=(0, 1, 2, 3, 3, 2, 1, 1), dy=(0, 1, 2, 3, 4, 3, 2, 1), row=50, col=36, lag=-1, flip=False),
    "N": dict(dx=(0, 1, 2, 3, 4, 3, 2, 1), dy=(0, 1, 2, 3, 3, 2, 1, 1), row=51, col=36, lag=-1, flip=False),
}
T = lambda a: np.ascontiguousarray(a.transpose(1, 0, 2))


def bare_view(d):
    """the approved view built once more with no lantern or cord"""
    import ai2_watchman_views as V
    k = V.VIEWS[d]
    lx, ly = k["lantern"]
    cord = set(k["cord"])
    keep = V.put
    V.put = lambda a, x, y, c: None if ((lx <= x <= lx + 3 and ly <= y <= ly + 5) or (x, y) in cord) else keep(a, x, y, c)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            out = np.array(V.view(d)[0])
    finally:
        V.put = keep
    return out, k


def robe(a, i, row, col, lag):
    b = a.copy()
    rows = [y for y in range(row, 64) if b[y, col:, 3].any()]
    if not rows:
        return a
    last = rows[-1]
    for y in rows:
        t = (y - row) / max(1, last - row)
        d, o = lag * int(TRAIL[i] * t + 0.5), int(OPEN[i] * t + 0.5)
        xs = [x for x in range(col, 64) if b[y, x, 3]]
        if not xs or not (d or o):
            continue
        x0, x1 = xs[0], xs[-1]
        mid = (x0 + x1) // 2
        line = [b[y, x].copy() for x in range(x0, mid + 1)] + [b[y, mid].copy()] * o + [b[y, x].copy() for x in range(mid + 1, x1 + 1)]
        a[y, col:] = 0
        start = x0 + d - (o if lag < 0 else 0)                         # the hem opens away from the body
        for n, px in enumerate(line):
            if 0 <= start + n < 64:
                a[y, start + n] = px
    return a


def step(d, k, stand, bare, view):
    i = k - 1
    m = MOVE[d]
    a = bare.copy()
    a = T(robe(T(a), i, m["row"], m["col"], m["lag"])) if m["flip"] else robe(a, i, m["row"], m["col"], m["lag"])
    if SLEEVE[i] and view["sleeve"]:                                   # the sleeve hangs a pixel lower
        b = a.copy()
        for x in sorted({x for x, _ in view["sleeve"]}):
            ys = [y for xx, y in view["sleeve"] if xx == x]
            y0, y1 = min(ys), max(ys)
            a[y0:y1 + 3, x] = b[y0 - 1:y1 + 2, x]
            a[y0 - 1, x] = b[y0 - 2, x]
    lay = (stand != bare).any(-1) & (stand[..., 3] > 0)                # the lantern, on its cord
    ly = view["lantern"][1]
    glow = None
    for y, x in zip(*np.nonzero(lay)):
        sw = 0 if y < ly else int(round(SWING[i] / 2)) if y == ly else SWING[i]
        if 0 <= x + sw < 64:
            a[y, x + sw] = stand[y, x]
    if i % 2:                                                          # the flame flickers
        import ai2_watchman_lean as L
        glow = [tuple(g) for g in L.GLOW]
        lx = view["lantern"][0]
        for y in range(ly + 1, ly + 5):
            for x in range(lx + SWING[i], lx + 4 + SWING[i]):
                if 0 <= x < 64 and a[y, x, 3]:
                    c = tuple(int(v) for v in a[y, x, :3])
                    if c in glow[1:]:
                        a[y, x, :3] = glow[1] if c == glow[2] else glow[2]
    out = np.zeros_like(a)
    dx, dy = m["dx"][i], m["dy"][i]
    ys, xs = np.nonzero(a[..., 3])
    out[ys + dy, xs + dx] = a[ys, xs]
    return out, a


def pieces(f):
    op = f[..., 3] > 0
    seen = np.zeros_like(op)
    n = 0
    for y, x in zip(*np.nonzero(op)):
        if seen[y, x]:
            continue
        n += 1
        st = [(y, x)]
        seen[y, x] = True
        while st:
            cy, cx = st.pop()
            for ny in (cy - 1, cy, cy + 1):
                for nx in (cx - 1, cx, cx + 1):
                    if 0 <= ny < 64 and 0 <= nx < 64 and op[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        st.append((ny, nx))
    return n


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        ghost = C.tibia_look(48)
    tib = {d: [np.array(C._canvas([f], 64)[0]) for f in ghost.frames[d]] for d in "ESWN"}
    ours = {"E": [np.array(Image.open(BASE / "walk_e" / "frames" / f"E_{k}.png").convert("RGBA")) for k in range(9)]}
    box = lambda f: (int(np.nonzero(f[..., 3].any(0))[0].min()), int(np.nonzero(f[..., 3].any(1))[0].min()))
    for d in "SWN":
        stand = np.array(Image.open(BASE / "views" / "frames" / f"{d}_0.png").convert("RGBA"))
        bare, view = bare_view(d)
        out = BASE / f"walk_{d.lower()}" / "frames"
        out.mkdir(parents=True, exist_ok=True)
        Image.fromarray(stand).save(out / f"{d}_0.png")
        fr, flat = [], []
        for k in range(1, 9):
            f, a = step(d, k, stand, bare, view)
            Image.fromarray(f).save(out / f"{d}_{k}.png")
            fr.append(f)
            flat.append(a)
        ours[d] = [stand] + fr
        m = MOVE[d]
        lx, ly = view["lantern"]
        allow = np.zeros((64, 64), bool)                               # where a step may differ from the approved picture
        if m["flip"]:
            allow[:, m["row"]:] = True
        else:
            allow[m["row"]:, m["col"] - 5:] = True
        allow[ly - 4:ly + 8, max(0, lx - 4):lx + 8] = True
        for x, y in view["sleeve"]:
            allow[y - 2:y + 4, x] = True
        print(f"{d}: left edge and top row per step: ours", [box(f) for f in fr], " Tibia's ghost", [box(f) for f in tib[d][1:9]])
        print(f"{d}: pixels per step", [int((f[..., 3] > 0).sum()) for f in fr], " standing", int((stand[..., 3] > 0).sum()),
              "; lost at the picture's edge in the slide:", [int((a[..., 3] > 0).sum() - (f[..., 3] > 0).sum()) for a, f in zip(flat, fr)])
        print(f"{d}: helm, face and halberd pixels that differ from the approved picture, per step:", [int(((a != stand).any(-1) & ~allow).sum()) for a in flat])
        print(f"{d}: step 1 is the standing picture:", bool((fr[0] == stand).all()), "; pieces per step:", [pieces(f) for f in fr])
        print(f"{d}: robe, sleeve and lantern pixels that differ from the step before (slide taken out):", [int((flat[i] != flat[i - 1]).any(-1).sum()) for i in range(8)])
    o4 = BASE / "walk4"
    o4.mkdir(parents=True, exist_ok=True)

    def cell(f, z):
        c = Image.new("RGBA", (64, 64), GREY)
        c.alpha_composite(Image.fromarray(f))
        return c.resize((64 * z, 64 * z), Image.NEAREST)

    film = []
    for k in range(1, 9):
        fr = Image.new("RGBA", (8 * 132 + 8, 22 + 68 + 136), GREY)
        ImageDraw.Draw(fr).text((6, 4), "The Watchman walking south, east, north, west (left four) beside Tibia's ghost (right four). Game size, then twice the size.", fill=(255, 255, 255))
        for n, (src, d) in enumerate([(ours, d) for d in "SENW"] + [(tib, d) for d in "SENW"]):
            fr.alpha_composite(cell(src[d][k], 1), (4 + n * 132, 22))
            fr.alpha_composite(cell(src[d][k], 2), (4 + n * 132, 22 + 68))
        film.append(fr.convert("RGB").quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(o4 / "walk.gif", save_all=True, append_images=film[1:], duration=110, loop=0, disposal=1)
    Z = 3
    strip = Image.new("RGB", (8 * (64 * Z + 4) + 8, 3 * (64 * Z + 4) + 8), (128, 128, 128))
    for r, d in enumerate("SWN"):
        for k in range(1, 9):
            strip.paste(cell(ours[d][k], Z).convert("RGB"), (4 + (k - 1) * (64 * Z + 4), 4 + r * (64 * Z + 4)))
    strip.save(o4 / "strip.png")
    print(o4 / "walk.gif")


if __name__ == "__main__":
    main()
