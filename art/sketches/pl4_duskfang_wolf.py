#!/usr/bin/env python3
"""PL4, Duskfang (east only) built on the war wolf's own frame, part by part, the way the approved mounts were built
on Tibia's mounts (Jay, 2026-12-25: "the feet are to round, the body is a weird shape, the head is getting better but
it still is off. the tail looks like another leg").

The war wolf's frame is read from the local Tibia files at run time and nothing made from it is committed: every
picture goes under .local/. What is the wolf's: the body, the narrow jointed legs and flat paws, the head, the tail
that leaves the rump and hangs clear behind. What is ours: the dusk coat in whole tone steps, a pale chest and jaw,
raised hackles from neck to loin, the crescent moon on the shoulder, lit violet eyes, a fuller tail in the coat's colour.

  python art/sketches/pl4_duskfang_wolf.py      # -> .local/review/pl4/duskfang/wolf/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
from pl4_cousins_finish import CRESCENT, DUSKC, INDIGO, LINE, MOON, PALE, edge, font, lum, patch, ridge  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "duskfang" / "wolf"
WAR_WOLF = 3
COAT = [DUSKC[0], DUSKC[1], DUSKC[2], DUSKC[3], DUSKC[4], DUSKC[4], DUSKC[5], DUSKC[6]]      # dark flank to lit back


def wolf(view="E", step=0):
    import construct as C
    return np.array(C.tibia_look(WAR_WOLF).frames[view][step]).copy()


# north and south: the spine from neck to loin (the dark saddle and the hackles follow it) and the shoulder's moon mark
SPINE = {"S": ([(46, 12), (44, 20), (42, 28), (42, 36), (43, 42)], (37, 33)), "N": ([(41, 18), (40, 26), (40, 34), (42, 42), (45, 50)], (44, 21))}


SHOULDER = {"E": (33, 43), "W": (33, 43), "S": (39, 35), "N": (46, 23)}      # W is worked turned round, so it shares E's
POS = {}                                                                      # where the moon mark went, for the proof


def _gray(w):
    return np.where(w[..., 3] > 0, w[..., :3].astype(float).mean(2), -40.0)


def ride(view, step, w):
    """How far this step's shoulder has moved from where it stands (the fur under the mark, found again by matching),
    and the stride's own swing: the marks and hackles ride on the body (Jay, 2026-12-25: "the C on the wolf is still
    and doesnt move, same for the spines")."""
    if step == 0:
        return 0, 0, 0.0
    g0 = _gray(wolf(view, 0))
    if view == "W":
        g0 = g0[:, ::-1]
    g, (cx, cy) = _gray(w), SHOULDER[view]
    if view == "W":
        cx -= 2
    best = None
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            e = float(((g0[cy - 7:cy + 8, cx - 7:cx + 8] - g[cy - 7 + dy:cy + 8 + dy, cx - 7 + dx:cx + 8 + dx]) ** 2).mean()) + 0.5 * (abs(dx) + abs(dy))
            if best is None or e < best[0]:
                best = (e, dx, dy)
    return best[1], best[2], 2 * np.pi * (step - 1) / 8


def along(view, w, step=0):
    """The north and south frames: the same coat, the saddle and hackles laid down the spine."""
    ox, oy, ph = ride(view, step, w)
    sway = (lambda t: int(round(np.sin(ph - t * 1.3)))) if step else (lambda t: 0)
    a = w.copy()
    op = w[..., 3] > 0
    l = np.array([[lum(w[y, x]) for x in range(64)] for y in range(64)])
    line = op & (l < 40)
    fur = op & ~line
    lo, hi = np.percentile(l[fur], 3), np.percentile(l[fur], 97)
    pts, mark = SPINE[view]
    mark = (mark[0] + ox + sway(0), mark[1] + oy + (int(round(1.2 * np.sin(ph))) if step else 0))   # the shoulder blade slides with the stride
    POS[view, step] = mark
    spine = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        spine += [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n)]
    spine = [(x + ox + sway(i / len(spine) * 4), y + oy) for i, (x, y) in enumerate(spine)]              # the spine bends as he walks
    for y, x in zip(*np.nonzero(fur)):
        k = int(round(min(1.0, max(0.0, (l[y, x] - lo) / (hi - lo))) * (len(COAT) - 1)))
        d = min(abs(x - sx) + abs(y - sy) * .4 for sx, sy in spine)
        dark = d <= 2.2 or (abs(x - mark[0] - 1.5) <= 4 and abs(y - mark[1] - 2) <= 4)
        a[y, x, :3] = COAT[max(0, k - 2) if dark else k]
    a[line, :3] = LINE
    for y, x in zip(*np.nonzero(op & (w[..., 0] > 200) & (w[..., 2] < 90))):
        a[y, x, :3] = (255, 236, 150)
    for i, (x, y) in enumerate(spine):                             # the hackles: pale-tipped locks down the spine
        if i % 4 == 1 and fur[y, x]:
            a[y, x, :3] = PALE[4]
            if fur[y + 1, x]:
                a[y + 1, x, :3] = COAT[6]
            if fur[y + 2, x]:
                a[y + 2, x, :3] = COAT[0]
    patch(a, *mark, CRESCENT, {"M": MOON[1], "m": MOON[0]})
    return a


def duskfang(view="E", step=0):
    if view in "NS":
        return along(view, wolf(view, step), step)
    if view == "W":                                                # the west frame is the east one turned round
        f = _east(wolf("W", step)[:, ::-1].copy(), -2, "W", step)
        return f[:, ::-1].copy()
    return _east(wolf("E", step), 0, "E", step)


def _east(w, dx, view="E", step=0):
    ox, oy, ph = ride(view, step, w)
    st = int(round(1.4 * np.sin(ph))) if step else 0               # the shoulder blade slides fore and aft with the near foreleg
    mx, my = 31 + dx + ox + st, 41 + oy
    POS[view, step] = (63 - mx - 3, my) if view == "W" else (mx, my)
    a = w.copy()
    op = w[..., 3] > 0
    l = np.array([[lum(w[y, x]) for x in range(64)] for y in range(64)])
    line = op & (l < 40)
    fur = op & ~line
    lo, hi = np.percentile(l[fur], 3), np.percentile(l[fur], 97)
    ys, xs = np.nonzero(op)
    top = {x: ys[xs == x].min() for x in set(xs.tolist())}
    low = {}                                                       # where each column's topmost run of fur ends
    for x in top:
        y = top[x]
        while y < 63 and op[y + 1, x]:
            y += 1
        low[x] = y - 1
    for y, x in zip(*np.nonzero(fur)):
        t = min(1.0, max(0.0, (l[y, x] - lo) / (hi - lo)))
        k = int(round(t * (len(COAT) - 1)))
        X = x - dx
        under = 46 <= X <= 58 and y >= 44 and low[x] - y <= 2          # the lower jaw only, following its own edge (never a box)
        saddle = 18 <= X <= 44 and y - top[x] <= 4                  # a dark saddle from neck to loin, under the hackles
        mark = mx - 2 <= x <= mx + 6 and my - 2 <= y <= my + 6                      # and dark fur behind the moon mark
        a[y, x, :3] = COAT[min(len(COAT) - 1, k + (2 if low[x] - y <= 1 else 1))] if under else COAT[max(0, k - 2) if saddle or mark else k]
    a[line, :3] = LINE
    for y, x in zip(*np.nonzero(op & (w[..., 0] > 200) & (w[..., 2] < 90))):     # the eyes, lit violet
        a[y, x, :3] = (255, 236, 150)
    # the tail: the wolf's own, a pixel fuller down its back edge, in the coat's colour
    for y in range(41, 52):
        row = np.nonzero(a[y, :12, 3])[0]
        if len(row):
            x = row.min()
            if x > 0:
                a[y, x - 1] = (*COAT[2 if y % 3 else 3], 255)
    # the hackles, neck to loin, pale at the tips
    ridge(a, [(q + dx + ox + (int(round(np.sin(ph - j * 1.1))) if step else 0), h + (1 if step and np.sin(ph - j * 1.1) > .5 else 0)) for j, (q, h) in enumerate(((24, 2), (28, 3), (32, 3), (36, 4), (40, 3)))], (COAT[6], COAT[4], COAT[1]), 0.5, box=(14 + dx, 26, 44 + dx, 42), tip=PALE[4])
    patch(a, mx, my, CRESCENT, {"M": MOON[1], "m": MOON[0]})
    return edge(a)


def cell(f, z, bg=(128, 128, 128, 255)):
    im = Image.new("RGBA", (64, 64), bg)
    im.alpha_composite(Image.fromarray(f))
    return im.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    f, w = duskfang(), wolf()
    Image.fromarray(f).save(OUT / "duskfang_E.png")
    old = np.array(Image.open(OUT.parent / "frames" / "duskfang_matched_E.png").convert("RGBA"))
    im = Image.new("RGBA", (1000, 500), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), "Duskfang, east: redrawn on the war wolf's build", fill="white", font=font(19))
    for k, (t, g) in enumerate((("GAME SIZE: new", f), ("the one you sent back", old), ("Tibia's war wolf", w))):
        d.text((20 + k * 200, 40), t, fill="white", font=font(12))
        im.alpha_composite(cell(g, 1), (20 + k * 200, 58))
        im.alpha_composite(cell(g, 2), (90 + k * 200, 58))
    d.text((20, 196), "enlarged: new", fill="white", font=font(14))
    im.alpha_composite(cell(f, 4), (20, 218))
    d.text((300, 196), "enlarged: the one you sent back", fill="white", font=font(14))
    im.alpha_composite(cell(old, 4), (300, 218))
    d.text((580, 196), "enlarged: Tibia's war wolf", fill="white", font=font(14))
    im.alpha_composite(cell(w, 4), (580, 218))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


def views():
    """All four views standing, then the walk: every frame of the war wolf's own walk put through the same recipe."""
    fr = {(v, i): duskfang(v, i) for v in "NESW" for i in range(9)}
    d0 = OUT / "frames"
    d0.mkdir(parents=True, exist_ok=True)
    for (v, i), f in fr.items():
        Image.fromarray(f).save(d0 / f"{v}_{i}.png")
    fr = {k: np.array(Image.open(d0 / f"{k[0]}_{k[1]}.png")) for k in fr}
    im = Image.new("RGBA", (1100, 60 + 80 + 280 + 4 * 70 + 30), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((20, 8), "Duskfang: north, east, south, west on the war wolf's build, and the walk", fill="white", font=font(19))
    d.text((20, 40), "GAME SIZE: new", fill="white", font=font(12))
    d.text((420, 40), "game size: Tibia's war wolf", fill="white", font=font(12))
    for j, v in enumerate("NESW"):
        im.alpha_composite(cell(fr[v, 0], 1), (20 + j * 74, 58))
        im.alpha_composite(cell(wolf(v), 1), (420 + j * 74, 58))
        im.alpha_composite(cell(fr[v, 0], 4), (20 + j * 262, 150))
    d.text((20, 132), "enlarged: standing", fill="white", font=font(13))
    d.text((20, 414), "the walk at game size: 8 steps, north, east, south, west", fill="white", font=font(13))
    for r, v in enumerate("NESW"):
        for i in range(1, 9):
            im.alpha_composite(cell(fr[v, i], 1), (20 + (i - 1) * 70, 434 + r * 68))
    im.convert("RGB").save(OUT / "views.png")
    for z in (1, 4):
        fs = []
        for i in range(1, 9):
            c = Image.new("RGBA", (4 * 64 * z, 64 * z), (128, 128, 128, 255))
            for j, v in enumerate("NESW"):
                c.alpha_composite(cell(fr[v, i], z), (j * 64 * z, 0))
            fs.append(c.convert("RGB"))
        import clearfilm
        clearfilm.save([np.array(q) for q in fs * 3], str(OUT / f"walk_{z}x.webp"), 110)
    for v in "NESW":
        print(v, "moon mark over the 8 steps:", [POS[v, i] for i in range(1, 9)], "standing", POS[v, 0])
    print(OUT / "views.png")


if __name__ == "__main__":
    main()
    views()
