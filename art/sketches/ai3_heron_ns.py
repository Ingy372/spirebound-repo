#!/usr/bin/env python3
"""The Heron King facing true south and true north, standing and walking (Jay, 2026-12-28: "north and south angles
are totally off. north is pointing northwest and south is south west").

The earlier south and north (ai2_heron_views.leaning) lay along the diagonal, feet at the lower right and head at
the upper left. Here he stands upright on the middle line of his tile, over the spot where his approved east
picture's feet stand (x 41): facing us the pale breast is in the middle with a folded wing either side, the neck
rises straight, the face looks at us and the beak comes down toward us; from behind we see the back and both wings,
the dark tail hanging toward us, the black plume down the neck and the back of the cap, the beak hidden beyond the
head. East and west are untouched. Colours, feather pixels and the crown are his own from the approved east picture.
Tibia's flamingo was looked at for the camera only (seen from above and in front): no pixel is taken from it.

  python art/sketches/ai3_heron_ns.py     # -> .local/review/season2/heron_king/upright/
"""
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
import ai2_heron_views as HV  # noqa: E402
import ai2_heron_walk as HW  # noqa: E402
import ai2_heron_walks as W  # noqa: E402

KING = ROOT / ".local" / "review" / "season2" / "heron_king"
OUT = KING / "upright"
PAL, tube = HV.PAL, HV.tube
CX = 41                                                     # the middle line: where his east picture's feet stand
REST = dict(head=0, bob=0, tail=0, legs=((0, 0, 0), (0, 0, 0)))


def upright(east, back, head=0, bob=0, tail=0, legs=((0, 0, 0), (0, 0, 0))):
    """head: how far the head has gone the way he walks (down the picture toward us, up it going away);
    bob: the body's sink; tail: the tail tip's dip; legs: for the left and right leg as we see them,
    (how far the foot is along the way he walks, its lift, the knee's bend)."""
    a = np.zeros_like(east)
    slate = lambda p: int(p[2]) > int(p[0]) and sum(int(v) for v in p[:3]) < 420
    way = -1 if back else 1
    b = bob
    if back:                                                # the tail hangs toward us, over the legs
        pass
    else:                                                   # from the front only its dark tip shows, low between the legs
        tube(a, [(CX, 48 + b), (CX, 51 + b + tail)], [3.0, 1.4], HV.BLACK + [PAL["f"]])
    for side, (along, lift, bend) in ((-1, legs[0]), (1, legs[1])):          # two legs side by side, feet flat on one line
        hx, hy = CX + side * 4, 48 + b
        fx, fy = CX + side * 5, min(60, 59 + round(along * 0.5) * way - lift)
        kx, ky = CX + side * (4 + bend), 54 + round(along * 0.25) * way - round(lift * 0.5) + b
        tube(a, [(hx, hy), (kx, ky), (fx, fy)], [1.3, 1.5, 1.1], HV.LEGS)
        toes = ((-2, 2, 1), (-1, 1, 2), (0, 2, 2), (0, 3, 1), (1, 1, 2), (2, 2, 1), (-3, 3, 0), (3, 3, 0)) if not back else \
               ((-2, 1, 1), (-1, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 1), (-3, 2, 0), (3, 2, 0), (0, 2, 0))
        for dx, dy, i in toes:
            if 0 <= fy + dy < 63:
                a[fy + dy, fx + dx] = (*HV.LEGS[i], 255)
    body = np.zeros_like(a)                                 # the body: an egg on the middle line, broad at the shoulders
    tube(body, [(CX, 47), (CX, 41), (CX, 36)], [6.6, 9.6, 7.6], HV.PALE)
    for y, x in zip(*np.nonzero(body[..., 3])):
        dx = x - CX
        wing = True if back else abs(dx) >= 5 + (y > 45)    # facing us: a folded wing either side of the pale breast
        if back and abs(dx) <= 1 and y < 40:                # the pale mantle between the shoulders
            wing = False
        if wing:
            sx = 30 + abs(dx) * (2 if back else 1)          # his east wing's own hand-laid feathers, laid out from the middle
            t = east[min(49, max(36, y + 1)), min(44, max(17, sx if dx < 0 else 61 - sx))]
            body[y, x] = t if t[3] and slate(t) else (*HV.SLATE[2], 255)
            if not back and abs(dx) == 5 + (y > 45):
                body[y, x] = (*PAL["e"], 255)               # the wing's lit edge against the breast
            if back and dx == 0 and y >= 40:
                body[y, x] = (*HV.SLATE[1], 255)            # where the two wings meet over the back
    m = body[..., 3] > 0
    yy = np.indices((64, 64))[0]
    sh = np.roll(m, b, axis=0) if b else m
    a[sh] = np.roll(body, b, axis=0)[sh] if b else body[m]
    if back:                                                # the tail, dark, hanging toward us below the wings
        tube(a, [(CX, 46 + b), (CX, 50 + b + tail * .5), (CX, 54 + b + tail)], [4.4, 2.8, 1.2], HV.BLACK + [PAL["f"]])
    hx, hy = CX, 15 + head * way + b                        # the head, on the middle line
    if back:
        npts = [(CX, 34 + b), (CX + 1, 28 + b), (CX - 1, 22 + b + (hy - 15 - b) * .5), (hx, hy + 2)]
    else:
        npts = [(CX, 34 + b), (CX - 1, 28 + b), (CX + 1, 22 + b + (hy - 15 - b) * .5), (hx, hy + 2)]
    tube(a, npts, [3.0, 2.6, 2.4, 2.4], HV.PALE)
    if back:                                                # the black plume down the back of the neck
        tube(a, [(p[0], p[1]) for p in npts[::-1]], [1.5, 1.2, 1.2, 1.0], HV.BLACK)
    tube(a, [(hx, hy), (hx + .1, hy)], [4.9, 4.9], HV.BLACK if back else HV.PALE)
    if back:
        for x, y in ((hx - 5, hy + 1), (hx - 4, hy + 2), (hx + 5, hy + 1), (hx + 4, hy + 2)):
            a[int(y), int(x)] = (*PAL["b"], 255)            # a sliver of pale cheek either side
    else:
        tube(a, [(hx - 2.6, hy - 3.2), (hx + 2.6, hy - 3.2)], [1.5, 1.5], HV.BLACK)       # the black cap over the brow
        tube(a, [(hx, hy + 1.5), (hx, hy + 5.5), (hx, hy + 9.5)], [1.8, 1.3, 0.6], HV.BEAK)   # the beak, coming down toward us
        for x in (hx - 3, hx + 3):                                                        # an eye either side of it
            a[int(hy), int(x)] = (*PAL["x"], 255)
            a[int(hy) - 1, int(x)] = (*PAL["x"], 255)
            a[int(hy), int(x + (1 if x < hx else -1))] = (*PAL["z"], 255)
    for y in range(7, 15):                                  # the crown, his own pixels, set on the head
        for x in range(38, 49):
            if east[y, x, 3]:
                q = east[y, x].copy()
                if back and int(q[0]) > 150 and int(q[1]) < 80:
                    q[:3] = PAL["o"]
                ty = y - 15 + int(hy) + 4 - 7
                if 0 <= ty < 64:
                    a[ty, x - 43 + CX] = q
    op = a[..., 3] > 0                                      # the dark line round him, last (the legs carry none, as in the east picture)
    gold = op & (a[..., 0].astype(int) > a[..., 2].astype(int) + 40)
    legsm = gold & (yy > 47 + b)
    pd = np.pad(op & ~legsm, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*PAL["#"], 255)
    return a


def main():
    east = np.array(Image.open(KING / "stand" / "E_0.png").convert("RGBA"))
    stand = {d: np.array(Image.open(KING / "views" / "frames" / f"{d}_0.png").convert("RGBA")) for d in "EW"}
    old = {d: np.array(Image.open(KING / "views" / "frames" / f"{d}_0.png").convert("RGBA")) for d in "SN"}
    stand["S"], stand["N"] = upright(east, False, **REST), upright(east, True, **REST)
    walk = {"E": [np.array(Image.open(KING / "walk_e" / "frames" / f"E_{k}.png").convert("RGBA")) for k in range(1, 9)]}
    walk["W"] = [np.ascontiguousarray(f[:, ::-1]) for f in walk["E"]]
    room = 2                                                # facing us the bob is carried 2 rows lower so the crown is never cut
    walk["S"] = [upright(east, False, **{**W.pose(i), "head": W.pose(i)["head"] + room}) for i in range(8)]
    walk["N"] = [upright(east, True, **W.pose(i)) for i in range(8)]
    for d in "SN":
        out = OUT / f"walk_{d.lower()}" / "frames"
        out.mkdir(parents=True, exist_ok=True)
        Image.fromarray(stand[d]).save(out / f"{d}_0.png")
        for k, f in enumerate(walk[d], 1):
            Image.fromarray(f).save(out / f"{d}_{k}.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = {d: [np.array(C._canvas([f], 64)[0]) for f in C.tibia_look(212).frames[d]] for d in "ESWN"}
    for d in "SN":
        f = stand[d]
        ys, xs = np.nonzero(f[..., 3])
        print(f"{'south' if d == 'S' else 'north'} standing: x {xs.min()} to {xs.max()} (middle {(xs.min() + xs.max()) / 2}, his feet's line {CX}), y {ys.min()} to {ys.max()}; "
              f"left and right halves alike in {round(100 * (f[..., 3] > 0)[:, CX - 12:CX + 13].__eq__((f[..., 3] > 0)[:, CX - 12:CX + 13][:, ::-1]).mean())} of 100 pixels of the outline's box")
        fr = walk[d]
        crown = [int(np.nonzero(g[..., 3].any(1))[0].min()) - HW.BOB[i] for i, g in enumerate(fr)]
        print(f"   walk: head against the body per step {crown} (travels {max(crown) - min(crown)} px); pieces per step {[HW.pieces(g) for g in fr]}; "
              f"edge pixels per step {[int((g[0, :, 3] > 0).sum() + (g[63, :, 3] > 0).sum() + (g[:, 0, 3] > 0).sum() + (g[:, 63, 3] > 0).sum()) for g in fr]}")
    Z = 4
    sheet = Image.new("RGB", (4 * (64 * Z + 8) + 8 + 2 * 72, 2 * (64 * Z + 8) + 26), (128, 128, 128))
    dd = ImageDraw.Draw(sheet)
    dd.text((8, 4), "The Heron King standing: east, south, west, north. Top: as sent back (south and north lay on the diagonal). Below: true south and north.", fill=(255, 255, 255))
    for n, d in enumerate("ESWN"):
        sheet.paste(W.on_grey(old[d] if d in "SN" else stand[d], Z), (8 + n * (64 * Z + 8), 22))
        sheet.paste(W.on_grey(stand[d], Z), (8 + n * (64 * Z + 8), 22 + 64 * Z + 8))
    for n, d in enumerate("SN"):
        sheet.paste(W.on_grey(stand[d], 1), (4 * (64 * Z + 8) + 12 + n * 70, 22 + 64 * Z + 8))
        sheet.paste(W.on_grey(tib[d][0], 1), (4 * (64 * Z + 8) + 12 + n * 70, 22 + 64 * Z + 8 + 80))
    sheet.save(OUT / "stand.png")
    strip = Image.new("RGB", (8 * (64 * 3 + 6) + 10, 2 * (64 * 3 + 8) + 30), (128, 128, 128))
    ImageDraw.Draw(strip).text((8, 4), "The Heron King walking true south and true north; the eight steps, three times game size.", fill=(255, 255, 255))
    for r, d in enumerate("SN"):
        for i, f in enumerate(walk[d]):
            strip.paste(W.on_grey(f, 3), (8 + i * (64 * 3 + 6), 24 + r * (64 * 3 + 8)))
    strip.save(OUT / "strip.png")
    film = []
    for i in range(8):
        c = Image.new("RGB", (4 * 132 + 12, 20 + 68 + 132 + 70), (128, 128, 128))
        ImageDraw.Draw(c).text((6, 4), "Game size, then twice; Tibia's flamingo at game size below. East, south, west, north.", fill=(255, 255, 255))
        for n, d in enumerate("ESWN"):
            c.paste(W.on_grey(walk[d][i], 1), (6 + n * 132 + 32, 20))
            c.paste(W.on_grey(walk[d][i], 2), (6 + n * 132, 20 + 68))
            c.paste(W.on_grey(tib[d][1 + i], 1), (6 + n * 132 + 32, 20 + 68 + 132))
        film.append(c.quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(OUT / "walk.gif", save_all=True, append_images=film[1:], duration=110, loop=0, disposal=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
