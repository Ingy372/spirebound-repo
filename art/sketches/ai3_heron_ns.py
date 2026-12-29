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
    """Seen from above and in front, as Tibia's flamingo is (the lead, 2026-12-28: he was "a flat front and back
    cut-out"): the body is a foreshortened oval lying on the ground plane, its back and folded wings on show; the
    neck stands up out of its front end, so facing south the back and wings show behind the neck, and facing north
    they lie in front of it with the dark tail nearest us; the legs are short under the body.
    head: how far the head has gone the way he walks (down the picture toward us, up it going away);
    bob: the body's sink; tail: the tail tip's dip; legs: for the left and right leg as we see them,
    (how far the foot is along the way he walks, its lift, the knee's bend)."""
    a = np.zeros_like(east)
    slate = lambda p: int(p[2]) > int(p[0]) and sum(int(v) for v in p[:3]) < 420
    way = -1 if back else 1
    b = bob
    yy = np.indices((64, 64))[0]
    BY = 44 if back else 39                                  # the body's middle on the picture
    if not back:                                             # the tail's dark tip, beyond the back, furthest from us
        tube(a, [(CX, BY - 6 + b), (CX, BY - 11 + b - tail)], [4.2, 1.6], HV.BLACK + [PAL["f"]])
    for side, (along, lift, bend) in ((-1, legs[0]), (1, legs[1])):          # two short legs under the body, feet flat on one line
        hx, hy = CX + side * 3, BY + 6 + b
        fx, fy = CX + side * 4, min(60, (59 if not back else 58) + round(along * 0.5) * way - lift)
        kx, ky = CX + side * (3 + bend), BY + 12 + round(along * 0.25) * way - round(lift * 0.5) + b
        tube(a, [(hx, hy), (kx, ky), (fx, fy)], [1.3, 1.5, 1.1], HV.LEGS)
        toes = ((-2, 2, 1), (-1, 1, 2), (0, 2, 2), (0, 3, 1), (1, 1, 2), (2, 2, 1), (-3, 3, 0), (3, 3, 0)) if not back else \
               ((-2, 1, 1), (-1, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 1), (-3, 2, 0), (3, 2, 0), (0, 2, 0))
        for dx, dy, i in toes:
            if 0 <= fy + dy < 63:
                a[fy + dy, fx + dx] = (*HV.LEGS[i], 255)
    body = np.zeros_like(a)                                  # the body from above: an oval on the middle line, broadest across the wings
    tube(body, [(CX, BY - 6), (CX, BY), (CX, BY + 6)], [7.4, 10.2, 7.6] if back else [6.2, 8.6, 6.4], HV.PALE)   # slimmer facing us
    for y, x in zip(*np.nonzero(body[..., 3])):
        dx = x - CX
        bib = (dx / 4.6) ** 2 + ((y - (BY + 11)) / 6.0) ** 2 < 1                # facing us the pale breast shows below the wings
        wing = True if back else not bib
        if back and abs(dx) <= 1 and y < BY - 4:             # the pale mantle between the shoulders
            wing = False
        if wing:
            sx = 31 - abs(dx) if dx <= 0 else 31 + abs(dx)   # his east wing's own hand-laid feathers, one wing each side of the spine
            t = east[min(49, max(36, y - BY + 43 + (0 if back or dx <= 0 else 2))), min(44, max(17, sx + (0 if back or dx <= 0 else 3)))]   # facing us the two wings are not a mirror pair
            c = t if t[3] and slate(t) else np.array((*HV.SLATE[2], 255), np.uint8)
            if dx > 5:                                       # the wing away from the light, a step darker
                k = min(range(len(HV.SLATE)), key=lambda q: sum(abs(int(c[j]) - HV.SLATE[q][j]) for j in range(3)))
                c = np.array((*HV.SLATE[max(0, k - 1)], 255), np.uint8)
            body[y, x] = c
            if dx == 0:
                body[y, x] = (*HV.SLATE[0], 255)             # where the two wings meet along the spine
            if dx in (-1,) and y % 3:
                body[y, x] = (*HV.SLATE[3], 255)             # the near wing's lit edge beside it
            if not back and ((dx / 4.6) ** 2 + ((y - (BY + 11)) / 6.0) ** 2 < 1.45):
                body[y, x] = (*PAL["e"], 255)                # the wings' lit edge against the breast
    m = body[..., 3] > 0
    sh = np.roll(m, b, axis=0) if b else m
    a[sh] = np.roll(body, b, axis=0)[sh] if b else body[m]
    if back:                                                 # the tail and crossed wing tips, dark, nearest to us
        tube(a, [(CX, BY + 5 + b), (CX, BY + 9 + b + tail * .5), (CX, BY + 13 + b + tail)], [4.6, 3.0, 1.3], HV.BLACK + [PAL["f"]])
        for k in range(5):
            a[BY + 3 + k + b, CX - 5 + k] = (*HV.SLATE[0], 255)                # the wing tips crossing over it
            a[BY + 3 + k + b, CX + 5 - k] = (*HV.SLATE[0], 255)
    hx, hy = CX, (22 if back else 21) + head * way + b       # the head: seen from above it stands only a little way up the picture from the breast,
                                                             # in front of the back when he faces us, beyond it when he faces away
    base = (CX, BY - 5 + b) if back else (CX, BY + 6 + b)    # the neck leaves the body at its front end
    mid = (base[1] + hy) / 2.0
    if back:
        npts, nw = [base, (CX + 1, mid + 4), (CX - 1, mid - 3), (hx, hy + 2)], [3.3, 2.8, 2.5, 2.4]
    else:                                                    # facing us: the long neck in its S-bend, narrower than the head, the body behind it
        npts, nw = [base, (CX + 4.0, mid + 5), (CX + 3.0, mid - 1), (CX - 3.2, mid - 6), (hx, hy + 2.5)], [2.9, 2.4, 2.1, 2.0, 2.0]
        for y in range(int(hy) + 6, int(base[1]) - 1):       # its shadow on the back behind it
            for x in range(CX + 5, CX + 7):
                if a[y, x, 3] and slate(a[y, x]):
                    a[y, x] = (*HV.SLATE[0], 255)
        tube(a, [(hx + 1.5, hy - 1.5), (hx + 5, hy + 2), (hx + 6.5, hy + 7), (hx + 6, hy + 11)], [1.6, 1.4, 1.0, 0.6], HV.BLACK)   # the black crest, trailing behind the head
    if not back:                                             # a dark edge where the neck stands in front of the body
        tube(a, npts[:-1], [w + 1.0 for w in nw[:-1]], [HV.SLATE[0], HV.SLATE[0]], only=lambda x, y: bool(a[y, x, 3]))
    tube(a, npts, nw, HV.PALE)
    if back:                                                 # the black plume down the back of the neck
        tube(a, [(p[0], p[1]) for p in npts[::-1]], [1.5, 1.2, 1.2, 1.0], HV.BLACK)
    else:                                                    # the dark streaks down the front of a heron's neck
        for k in range(1, 7):
            q = k / 7.0
            i = min(len(npts) - 2, int(q * (len(npts) - 1)))
            r = q * (len(npts) - 1) - i
            a[int(npts[i][1] + (npts[i + 1][1] - npts[i][1]) * r), int(npts[i][0] + (npts[i + 1][0] - npts[i][0]) * r)] = (*PAL["e"], 255)
    hr = 4.9 if back else 4.2                                # facing us the head is small and narrow, as in his east picture
    tube(a, [(hx, hy), (hx + .1, hy)], [hr, hr], HV.BLACK if back else HV.PALE)
    if back:
        for x, y in ((hx - 5, hy + 1), (hx - 4, hy + 2), (hx + 5, hy + 1), (hx + 4, hy + 2)):
            a[int(y), int(x)] = (*PAL["b"], 255)             # a sliver of pale cheek either side
    else:
        tube(a, [(hx - 2.2, hy - 3.2), (hx + 2.2, hy - 3.2)], [1.2, 1.2], HV.BLACK)       # the black cap over the brow
        tube(a, [(hx, hy + 2.0), (hx - 0.4, hy + 7.5), (hx - 0.8, hy + 13.5)], [1.4, 1.2, 0.6], HV.BEAK)   # the long beak, down and toward us in front of the neck
        for x in (hx - 3, hx + 3):                                                        # an eye either side of it
            a[int(hy), int(x)] = (*PAL["x"], 255)
            a[int(hy) - 1, int(x)] = (*PAL["x"], 255)
            a[int(hy), int(x + (1 if x < hx else -1))] = (*PAL["z"], 255)
    for y in range(7, 15):                                   # the crown, his own pixels, set on the head
        for x in range(38, 49):
            if east[y, x, 3]:
                q = east[y, x].copy()
                if back and int(q[0]) > 150 and int(q[1]) < 80:
                    q[:3] = PAL["o"]
                ty = y - 15 + int(hy) + 4 - 7
                if 0 <= ty < 64:
                    a[ty, x - 43 + CX] = q
    op = a[..., 3] > 0                                       # the dark line round him, last (the legs carry none, as in the east picture)
    gold = op & (a[..., 0].astype(int) > a[..., 2].astype(int) + 40)
    legsm = gold & (yy > BY + 8 + b)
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
    room = 0                                                # facing us the bob is carried 2 rows lower so the crown is never cut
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
    dd.text((8, 4), "The Heron King standing: east, south, west, north. Top: as sent back (south and north lay on the diagonal). Below: true south and north, seen from above.", fill=(255, 255, 255))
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
