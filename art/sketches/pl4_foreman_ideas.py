#!/usr/bin/env python3
"""PL4, the Grey Foreman: two ideas on one sheet, east and south, standing (Jay, 2026-12-25, on the one stood on the
stone golem: "the pick doesnt look like it belongs in his hands. wrong concept for the wrong monster.").

He is a dead quarry boss: a man-shaped worker, grey, a lamp helmet, a pick. Each idea stands on a Tibia figure that
already grips a long tool in both hands, so the fingers are round the haft and the haft passes through the fists;
the tool's head is taken off and a pick head put on the same haft. The base frames are read from the local Tibia
files when this runs; nothing made from them is committed (pictures go under .local/).

  A  the burly ganger: bare dead-grey arms, the pick held upright in front of him
  B  the gaunt overseer: a long ragged dust coat, the pick carried slanted in both hands like a staff

  python art/sketches/pl4_foreman_ideas.py      # -> .local/review/pl4/foreman_ideas/
"""
from __future__ import annotations

import colorsys
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
import pl4_three_back as T  # noqa: E402
from pl4_cousins_finish import H, IRONR, LAMP, LAMPP, LINE, edge, font  # noqa: E402

OUT = T.ROOT / ".local" / "review" / "pl4" / "foreman_ideas"
DEAD = H("#2c3030 #444a48 #5e6662 #7a837c #98a198 #b8c0b4 #d6dccf")          # dead grey skin, a little green
COAT = H("#1c1a1c #2c282a #403a3a #585050 #736a66 #90867e #aea498")          # quarry dust on dark cloth
RUST = H("#3a1a0c #5c2a12 #80401a #a45a26 #c47a3a")
WOOD = H("#2a1a0e #4a3018 #6e4a26 #8e6a3a")

# per idea and view: the tool head's box (cleared), the haft's line (foot, eye), the lamp, the lit eye
IDEAS = {
    "A": dict(look=255, title="A: the burly ganger, pick upright in front", views={
        "E": dict(clear=[(42, 8, 64, 28), (53, 26, 64, 41)], eye=(49, 24), foot=(49, 31), lamp=(36, 30), lit=[(42, 37)]),
        "S": dict(clear=[(8, 40, 40, 64)], eye=(27, 49), foot=(41, 49), lamp=(36, 28), lit=[(37, 38), (41, 38)]),
        "W": dict(clear=[(26, 8, 48, 31), (26, 28, 31, 37)], eye=(39, 25), foot=(39, 31), lamp=(29, 32), lit=[(31, 41)]),
        "N": dict(clear=[(8, 27, 34, 48)], eye=(22, 38), foot=(33, 38), lamp=None, lit=[])}),
    "B": dict(look=264, title="B: the gaunt overseer, pick carried like a staff", views={
        "E": dict(clear=[(30, 8, 48, 18)], wipe=[(51, 27, 64, 39)], eye=(41, 16), foot=(45, 21), lamp=(37, 27), lit=[(42, 35)]),
        "S": dict(clear=[(7, 30, 20, 46)], wipe=[(26, 51, 38, 64)], eye=(17, 41), foot=(22, 46), lamp=(34, 25), lit=[(35, 36), (39, 36)])}),
}


def base(look, view, step=0):
    import construct as C
    return np.array(C.tibia_look(look).frames[view][step]).copy()


POS = {}


def moved(I, view, step):
    """This step's plan: the old head's boxes, the pick and the lamp each follow the piece of the body they sit on."""
    from pl4_vault_giant import _gray, ride
    P = dict(I["views"][view])
    if step:
        g0, g = _gray(base(I["look"], view, 0)), _gray(base(I["look"], view, step))
        x0, y0, x1, y1 = P["clear"][0]
        dx, dy = ride(g0, g, ((x0 + x1) / 2, (y0 + y1) / 2))
        P["clear"] = [(a + dx - 1, b + dy - 1, c + dx + 1, d + dy + 1) for a, b, c, d in P["clear"]]
        P["eye"], P["foot"] = (P["eye"][0] + dx, P["eye"][1] + dy), (P["foot"][0] + dx, P["foot"][1] + dy)
        if P["lamp"]:
            hx, hy = ride(g0, g, (P["lamp"][0] + 2, P["lamp"][1] + 5), 5)
            P["lamp"] = (P["lamp"][0] + hx, P["lamp"][1] + hy)
            P["lit"] = [(x + hx, y + hy) for x, y in P["lit"]]
    POS[view, step] = (P["eye"], P["lamp"])
    return P


def tone(ramp, t, lo=0, hi=None):
    hi = len(ramp) - 1 if hi is None else hi
    return ramp[int(round(lo + max(0.0, min(1.0, t)) * (hi - lo)))]


def foreman(idea, view, step=0):
    I = IDEAS[idea]
    P = moved(I, view, step)
    w = base(I["look"], view, step)
    a = w.copy()
    op = w[..., 3] > 0
    kind = np.full((64, 64), " ", "U1")
    lum = np.zeros((64, 64))
    for y, x in zip(*np.nonzero(op)):
        r, g, b = (int(c) for c in w[y, x, :3])
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h *= 360
        lum[y, x] = l = 0.299 * r + 0.587 * g + 0.114 * b
        inbox = any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in P["clear"])
        wipe = any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in P.get("wipe", []))
        if wipe or inbox and (s < 0.2 or l < 30 or ((h < 20 or h > 330) and s > 0.5) or (40 <= h <= 65 and s > 0.6)):
            k = "x"                                                   # the old tool's head: gone
        elif l < 30:
            k = "o"
        elif 30 <= h <= 52 and s > 0.8 and v > 0.45:
            k = "I"                                                   # the hair: his iron helmet
        elif 195 <= h <= 265 and s > 0.25:
            k = "C"                                                   # cloth
        elif (h < 12 or h > 320) and s > 0.45:
            k = "R"                                                   # red bits: rust
        elif s < 0.16:
            k = "g"                                                   # grey as it is (beard, boots), dusted
        elif 8 <= h <= 48 and v < 0.42:
            k = "W"                                                   # the haft and dark leather
        elif 8 <= h <= 48 and s > 0.62 and v < 0.85:
            k = "F"                                                   # fur and leather: the dust coat
        else:
            k = "D"                                                   # skin: dead grey
        kind[y, x] = k
    for k, ramp, lo, hi in (("I", IRONR, 2, len(IRONR) - 1), ("C", COAT, 1, 3), ("R", RUST, 1, 3), ("g", COAT, 3, 5), ("W", WOOD, 1, 3), ("F", COAT, 2, 4), ("D", DEAD, 3, 6)):
        m = kind == k
        if not m.any():
            continue
        p0, p1 = np.percentile(lum[m], 4), np.percentile(lum[m], 96)
        for y, x in zip(*np.nonzero(m)):
            a[y, x, :3] = tone(ramp, (lum[y, x] - p0) / max(1.0, p1 - p0), lo, hi)
    a[kind == "o", :3] = LINE
    a[kind == "x"] = 0
    for box in P["clear"] + P.get("wipe", []):                                            # close the outline where the old head came off
        a = edge(a, box)
    T.haft(a, P["eye"], P["foot"])
    ux, uy = P["foot"][0] - P["eye"][0], P["foot"][1] - P["eye"][1]
    n = (ux * ux + uy * uy) ** 0.5
    ux, uy = ux / n, uy / n
    px, py = uy, -ux
    arm = lambda s, k, d: (P["eye"][0] + s * px * k + ux * d, P["eye"][1] + s * py * k + uy * d)   # noqa: E731
    T.pick_head(a, P["eye"], arm(1, 8, 2.2), arm(-1, 8, 2.2), (arm(1, 4, .2), arm(-1, 4, .2)))
    for x, y in P["lit"]:
        if 0 <= x < 64 and 0 <= y < 64:
            a[y, x] = (255, 190, 70, 255)
    seen = np.zeros((64, 64), bool)                                   # specks left where the old head came off: gone
    for y0, x0 in zip(*np.nonzero(a[..., 3] > 0)):
        if seen[y0, x0]:
            continue
        comp, todo = [], [(y0, x0)]
        seen[y0, x0] = True
        while todo:
            y, x = todo.pop()
            comp.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1), (y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1)):
                if 0 <= yy < 64 and 0 <= xx < 64 and a[yy, xx, 3] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    todo.append((yy, xx))
        if len(comp) < 40:
            for y, x in comp:
                a[y, x] = 0
    if not P["lamp"]:
        return a
    lx, ly = P["lamp"]
    for dy, row in enumerate(LAMP):
        for dx, ch in enumerate(row):
            if ch != ".":
                a[ly + dy, lx + dx] = (*(LINE if ch == "o" else LAMPP[ch]), 255)
    return a


def cell(f, z):
    bg = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (1120, 150 + 2 * 290), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Grey Foreman: two ideas (each facing east, then south). Which one?", fill="white", font=font(19))
    for r, k in enumerate("AB"):
        fs = {v: foreman(k, v) for v in "ES"}
        for v, f in fs.items():
            Image.fromarray(f).save(OUT / f"{k}_{v}.png")
        d.text((16 + r * 400, 40), "GAME SIZE  " + IDEAS[k]["title"][:1], fill="white", font=font(12))
        for j, v in enumerate("ES"):
            im.alpha_composite(cell(fs[v], 1), (16 + r * 400 + j * 70, 58))
            im.alpha_composite(cell(fs[v], 4), (16 + j * 262, 152 + r * 290))
            im.alpha_composite(cell(base(IDEAS[k]["look"], v), 2), (560 + j * 134, 152 + r * 290))
        d.text((16, 134 + r * 290), IDEAS[k]["title"], fill="white", font=font(14))
        d.text((560, 134 + r * 290), "the Tibia figure it stands on", fill="white", font=font(12))
    im.convert("RGB").save(OUT / "sheet.png")
    print(OUT / "sheet.png")


def views_a():
    """Idea A, the one Jay took: all four views standing, then the walk."""
    import clearfilm
    d0 = OUT / "A" / "frames"
    d0.mkdir(parents=True, exist_ok=True)
    fr = {(v, i): foreman("A", v, i) for v in "NESW" for i in range(9)}
    for (v, i), f in fr.items():
        Image.fromarray(f).save(d0 / f"{v}_{i}.png")
    im = Image.new("RGBA", (4 * 262 + 30, 150 + 262 + 4 * 68 + 40), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "The Grey Foreman (idea A): north, east, south, west, and the walk", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    for j, v in enumerate("NESW"):
        im.alpha_composite(cell(fr[v, 0], 1), (16 + j * 74, 58))
        im.alpha_composite(cell(fr[v, 0], 4), (16 + j * 262, 150))
    d.text((16, 132), "enlarged: standing", fill="white", font=font(13))
    d.text((16, 420), "the walk at game size: 8 steps, north, east, south, west", fill="white", font=font(13))
    for r_, v in enumerate("NESW"):
        for i in range(1, 9):
            im.alpha_composite(cell(fr[v, i], 1), (16 + (i - 1) * 68, 440 + r_ * 68))
    im.convert("RGB").save(OUT / "A" / "views.png")
    for z in (1, 4):
        pics = []
        for i in list(range(1, 9)) * 3:
            c = Image.new("RGBA", (4 * 64 * z, 64 * z), (128, 128, 128, 255))
            for j, v in enumerate("NESW"):
                c.alpha_composite(cell(fr[v, i], z), (j * 64 * z, 0))
            pics.append(np.array(c.convert("RGB")))
        clearfilm.save(pics, str(OUT / "A" / f"walk_{z}x.webp"), 110)
    for v in "NESW":
        print(v, "pick's eye over the 8 steps:", [POS[v, i][0] for i in range(1, 9)], "standing", POS[v, 0][0])
    print(OUT / "A" / "views.png")


if __name__ == "__main__":
    if "A" in sys.argv:
        views_a()
    else:
        main()
