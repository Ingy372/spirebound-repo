#!/usr/bin/env python3
"""AI2: the Heron King walking EAST (Jay approved all four standing views, 2026-12-27, fifth set). East first; the
other directions after his yes.

The approved standing picture is the body of every step, pixel for pixel; what is drawn per step:
  * the two legs, from the hip under the body to the foot: a foot on the ground stays where it is while the body
    passes over it (six steps, going back by equal amounts), then lifts with the toes hanging and comes forward in
    two steps. The far leg is half a stride behind the near one.
  * the body rises and falls one pixel twice a stride, the way a wader steps.
  * the head and crown thrust a pixel forward as each foot is set down and come back as the body catches up
    (a wading bird's head-bob); the neck leans with it in whole pixels.
  * the tail's dark tip dips a pixel a beat after the body.
Nothing is left behind: every step is drawn from the legless body, never over the last step.

  python art/sketches/ai2_heron_walk.py     # -> .local/review/season2/heron_king/walk_e/{frames/E_k.png, walk.gif, strip.png}
(the film lays Tibia's flamingo beside it and stays local)"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import ai2_heron_stand as HS  # noqa: E402

STAND = ROOT / ".local" / "review" / "season2" / "heron_king" / "stand" / "E_0.png"
OUT = ROOT / ".local" / "review" / "season2" / "heron_king" / "walk_e"
GREY = (128, 128, 128, 255)
BOB = (0, 1, 1, 0, 0, 1, 1, 0)
HEAD = (1, 1, 0, 0, 1, 1, 0, 0)            # the head's thrust forward
TAIL = (0, 0, 1, 1, 0, 0, 1, 1)            # the tail tip's dip, a beat behind the body
STRIDE, LIFT = 5, (3, 3)
NECK_ROW, TAIL_COL = 30, 20
#        hip (x, y)   foot (x, y of its middle row)   first step of its cycle   tones
LEGS = (((41.0, 48.0), (43, 61), 4, HS.FAR),
        ((36.0, 48.0), (38, 62), 0, HS.LEG))


def foot_at(c):
    if c <= 5:
        return STRIDE - c * (2 * STRIDE / 5), 0
    return -STRIDE + (c - 5) * (2 * STRIDE / 3), LIFT[c - 6]


def legless():
    """the approved standing picture with its two legs taken off and the body's lower edge closed"""
    f = np.array(Image.open(STAND).convert("RGBA"))
    a = f.copy()
    for y in range(47, 64):
        for x in range(30, 52):
            if a[y, x, 3] and HS.golden(a[y, x]):
                a[y, x] = 0
    op = a[..., 3] > 0
    for y in range(40, 56):
        for x in range(20, 52):
            if op[y, x] and not op[y + 1, x] and sum(a[y, x, :3].astype(int)) > 150:
                a[y, x] = (*HS.LINE, 255)
    return a, f


def hanging_foot(a, x, y, tones):
    """a lifted foot: the toes closed and hanging"""
    for dx, dy, t in ((0, 0, 1), (1, 0, 2), (2, 0, 1), (1, 1, 1), (2, 1, 0), (3, 1, 0), (2, 2, 0)):
        a[y + dy, x + dx] = (*tones[t], 255)


def step(k, body):
    i = k - 1
    bob = BOB[i]
    b = np.zeros_like(body)
    b[bob:] = body[:64 - bob]
    if TAIL[i]:                                                    # the tail's tip dips
        t = b.copy()
        b[1:, :TAIL_COL] = t[:-1, :TAIL_COL]
        b[0, :TAIL_COL] = 0
    if HEAD[i]:                                                    # the head and crown thrust forward
        t = b.copy()
        top = NECK_ROW + bob
        b[:top, 1:] = t[:top, :-1]
        b[:top, 0] = 0
    out = np.zeros_like(body)
    solid = b[..., 3] > 0
    for (hx, hy), (fx, fy), off, tones in LEGS:
        dx, lift = foot_at((i + off) % 8)
        x1, y1 = fx + dx, fy - lift
        knee = ((hx + x1) / 2 + (4.0 if lift else 2.0), (hy + bob + y1) / 2 - (2.0 if lift else 0.0))
        new = np.zeros_like(body)
        HS.band(new, [(hx, hy + bob), knee, (x1 - 1, y1 - 1)], tones)
        if lift:
            hanging_foot(new, int(round(x1)) - 1, y1 - 1, tones)
        else:
            HS.foot(new, int(round(x1)), y1, tones)
        m = (new[..., 3] > 0) & ~solid
        out[m] = new[m]
    out[solid] = b[solid]
    return out


def on_grey(f, z):
    c = Image.new("RGBA", (64, 64), GREY)
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")


def pieces(a):
    op = a[..., 3] > 0
    seen = np.zeros_like(op)
    n = 0
    for y, x in zip(*np.nonzero(op)):
        if seen[y, x]:
            continue
        n += 1
        stack = [(y, x)]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            for yy in range(max(0, cy - 1), min(64, cy + 2)):
                for xx in range(max(0, cx - 1), min(64, cx + 2)):
                    if op[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
    return n


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = [np.array(C._canvas([f], 64)[0]) for f in C.tibia_look(212).frames["E"]]
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    body, stand = legless()
    Image.fromarray(stand).save(OUT / "frames" / "E_0.png")
    fr = [step(k, body) for k in range(1, 9)]
    for k, f in enumerate(fr, 1):
        Image.fromarray(f).save(OUT / "frames" / f"E_{k}.png")
    # the checks
    share = lambda a, b: round(100 * ((a != b).any(-1) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum())
    print("pieces per step:", [pieces(f) for f in fr])
    print("share of the picture that changes from step to step: ours", [share(fr[i], fr[(i + 1) % 8]) for i in range(8)],
          " Tibia's flamingo", [share(tib[1 + i], tib[1 + (i + 1) % 8]) for i in range(8)])
    for n, ((hx, hy), (fx, fy), off, _t) in enumerate(LEGS):
        cells = [(round(fx + foot_at((i + off) % 8)[0]), fy - foot_at((i + off) % 8)[1]) for i in range(8)]
        jumps = [max(abs(cells[(j + 1) % 8][0] - cells[j][0]), abs(cells[(j + 1) % 8][1] - cells[j][1])) for j in range(8)]
        print(("far" if n == 0 else "near") + " foot (x, row) in steps 1 to 8:", cells, " moves", jumps)
    kept = []
    for k, f in enumerate(fr, 1):                                  # the approved body is in every step: only moved, never repainted
        i, bob = k - 1, BOB[k - 1]
        ref = np.zeros_like(body)
        ref[bob:] = body[:64 - bob]
        mid = (slice(NECK_ROW + bob + 1, 46 + bob), slice(TAIL_COL + 1, 52))
        kept.append(int((f[mid] != ref[mid]).any(-1).sum()))
    print("body pixels repainted between the neck line and the hips, per step:", kept)
    ghost = [int(((f[..., 3] > 0) & (f[..., :3].sum(-1) == 0)).sum()) for f in fr]
    low = [int((f[63, :, 3] > 0).sum()) for f in fr]
    print("pixels on the frame's bottom edge per step:", low)
    Z = 3
    strip = Image.new("RGB", (8 * (64 * Z + 6) + 10, 2 * (64 * Z + 8) + 30), (128, 128, 128))
    d = ImageDraw.Draw(strip)
    d.text((8, 4), "Walking east, the eight steps, three times game size. Ours on top, Tibia's flamingo below.", fill=(255, 255, 255))
    for r, fs in enumerate((fr, tib[1:9])):
        for i, f in enumerate(fs):
            strip.paste(on_grey(f, Z), (8 + i * (64 * Z + 6), 24 + r * (64 * Z + 8)))
    strip.save(OUT / "strip.png")
    film = []
    for i in range(8):
        c = Image.new("RGB", (2 * 74 + 2 * (64 * Z + 10) + 10, 64 * Z + 40), (128, 128, 128))
        dd = ImageDraw.Draw(c)
        dd.text((8, 4), "Game size, then three times. Ours, then Tibia's flamingo.", fill=(255, 255, 255))
        c.paste(on_grey(fr[i], 1), (8, 24 + 64 * (Z - 1)))
        c.paste(on_grey(tib[1 + i], 1), (80, 24 + 64 * (Z - 1)))
        c.paste(on_grey(fr[i], Z), (156, 24))
        c.paste(on_grey(tib[1 + i], Z), (156 + 64 * Z + 10, 24))
        film.append(c)
    film[0].save(OUT / "walk.gif", save_all=True, append_images=film[1:], duration=110, loop=0)
    print(OUT / "walk.gif")


if __name__ == "__main__":
    main()
