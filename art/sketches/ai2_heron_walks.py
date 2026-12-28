#!/usr/bin/env python3
"""The Heron King walking west, south and north (Floor 2's hidden mini-boss), from his approved standing pictures.

West is his approved east walk mirrored, as his approved standing west is his east mirrored. South and north are
drawn here on the leaning build of his approved standing pictures (ai2_heron_views.leaning, the same numbers): with
every step at rest this file reproduces those two pictures pixel for pixel, and that is printed.

The bob (Jay: "the head can bobble more like a real birds. look at the range of motion on the flemingos walk"): the
same dart and hang as the approved east walk (HEAD in ai2_heron_walk.py). Tibia's flamingo, facing us and facing
away, carries its head 5 to 7 px up and down against the body (measured below, printed), so here the head travels
6 px along the way he walks: down the picture toward us in the south walk, up it in the north walk, the neck
folding with it. The body sinks a pixel twice a walk, the legs step turn about, the tail tip dips a beat behind.

  python art/sketches/ai2_heron_walks.py     # -> .local/review/season2/heron_king/walk_{w,s,n}/frames, walk4/
"""
from __future__ import annotations

import contextlib
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "sketches"))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import ai2_heron_views as HV  # noqa: E402
import ai2_heron_walk as HW  # noqa: E402

KING = ROOT / ".local" / "review" / "season2" / "heron_king"
PAL, tube = HV.PAL, HV.tube
REST = dict(head=0, bob=0, tail=0, legs=((0, 0, 0), (0, 0, 0)))
HEADWAY = tuple(round(h * 0.75) for h in HW.HEAD)       # 2, 2, 0, -2, -4, -2, 0, 2: six pixels of travel


def leaning(east, back, head=0, bob=0, tail=0, legs=((0, 0, 0), (0, 0, 0))):
    """ai2_heron_views.leaning with the parts free to move. head: how far the head has gone the way he walks
    (toward us is down the picture, away is up it); bob: the body's sink; tail: the tail tip's dip;
    legs: for the far and the near leg, (how far the foot is along the way he walks, its lift, the knee's bend)."""
    a = np.zeros_like(east)
    slate = lambda p: int(p[2]) > int(p[0]) and sum(int(v) for v in p[:3]) < 420
    way = -1 if back else 1                                           # down the picture toward us, up it going away
    for (x0, y0, x1, y1, x2, y2), far, (along, lift, bend) in (((34, 49, 39, 55, 44, 60), True, legs[0]), ((38, 47, 44, 53, 50, 59), False, legs[1])):
        ramp = [tuple(int(c * .7) for c in t) for t in HV.LEGS] if far else HV.LEGS
        fx, fy = x2 + round(along * 0.5) * way, y2 + along * way - lift
        fy = min(fy, 60)
        kx, ky = x1 + round(along * 0.25) * way - bend, y1 + round(along * 0.5) * way - round(lift * 0.5) + bob
        tube(a, [(x0, y0 + bob), (kx, ky), (fx, fy)], [1.3, 1.5, 1.1], ramp)
        for dx, dy, i in ((-2, 2, 1), (-1, 1, 2), (0, 2, 1), (1, 1, 2), (2, 1, 1), (3, 2, 0), (-3, 3, 0), (1, 3, 0)):
            if 0 <= fy + dy < 64:
                a[fy + dy, fx + dx] = (*ramp[i], 255)
    b = bob
    tube(a, [(40, 45 + b), (45, 49 + b + tail * .5), (48 if back else 46, (52 if back else 50) + b + tail)], [4.2, 2.6, 1.2], HV.BLACK + [PAL["f"]])
    body = np.zeros_like(a)
    tube(body, [(40, 45), (34, 40), (29, 35)], [5.6, 7.6, 6.4], HV.PALE)
    for y, x in zip(*np.nonzero(body[..., 3])):
        side = (x - 34) + (y - 40)
        wing = True if back else (x - y) > -4 or side > 5
        if back and (x + y) < 66 and (x - y) in range(-9, 0):
            wing = False
        if wing:
            t = east[min(49, max(36, y + 2)), min(44, max(17, x - 6))]
            body[y, x] = t if t[3] and slate(t) else (*HV.SLATE[2], 255)
            if not back and (x - y) == -3 and side <= 5:
                body[y, x] = (*PAL["e"], 255)
    if b:
        body = np.roll(body, b, axis=0)
    m = body[..., 3] > 0
    a[m] = body[m]
    h = head * way + b                                                # the head's rows moved; the neck folds or stretches to it
    part = lambda q: b + (h - b) * q                                  # 0 at the shoulders, 1 at the head
    npts = [(28, 33), (25, 28), (26, 22), (24, 17)] if not back else [(28, 33), (26, 27), (25, 22), (23, 17)]
    fold = (0.5 if head * way > 0 else 0)                             # a sunk head pushes the neck's curve out
    tube(a, [(x - (fold * 2 if n in (1, 2) else 0), y + part(n / 3)) for n, (x, y) in enumerate(npts)], [3.0, 2.6, 2.4, 2.4], HV.PALE)
    if back:
        ppts = [(27.5, 31), (26.5, 26), (25.5, 21), (24, 16)]
        tube(a, [(x, y + part(n / 3)) for n, (x, y) in enumerate(ppts)], [1.3, 1.2, 1.2, 1.4], HV.BLACK)
    hx, hy = (23.5, 15.5 + h) if not back else (22.5, 15 + h)
    tube(a, [(hx, hy), (hx + .1, hy)], [3.7, 3.7], HV.BLACK if back else HV.PALE)
    if back:
        tube(a, [(19.5, 15 + h), (15.5, 14 + h), (11.5, 12.5 + h)], [1.5, 1.1, 0.6], HV.BEAK)
        for x, y in ((20, 17), (21, 18), (19, 16)):
            a[y + h, x] = (*PAL["b"], 255)
    else:
        tube(a, [(hx + 1.5, hy - 2.5), (hx + 2.6, hy - 1)], [2.2, 1.8], HV.BLACK)
        tube(a, [(21.5, 17.5 + h), (18, 21.5 + h), (14.5, 25.5 + h)], [1.7, 1.3, 0.6], HV.BEAK)
        for x, y in ((20, 15), (24, 18)):
            a[y + h, x] = (*PAL["x"], 255)
        a[14 + h, 20] = (*PAL["z"], 255)
    for y in range(7, 15):                                            # the crown, his own pixels, set on the head
        for x in range(38, 49):
            if east[y, x, 3] and 0 <= y - 3 + h < 64:
                q = east[y, x].copy()
                if back and int(q[0]) > 150 and int(q[1]) < 80:
                    q[:3] = PAL["o"]
                a[y - 3 + h, x - (20 if not back else 21)] = q
    op = a[..., 3] > 0                                                # the dark line round him, last
    gold = op & (a[..., 0].astype(int) > a[..., 2].astype(int) + 40)
    legsm = gold & (np.indices((64, 64))[0] > 46 + b)
    pd = np.pad(op & ~legsm, 1)
    near = pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]
    a[near & ~op] = (*PAL["#"], 255)
    return a


def pose(i):
    """step i (0 to 7): the legs turn about, the foot on the ground sliding back, the other lifted and brought on"""
    legs = []
    for off in (0, 4):
        p = ((i + off) % 8) / 8.0
        along = round(4 * math.cos(2 * math.pi * p))                  # 4 px ahead to 4 px behind
        lift = round(3 * max(0.0, -math.sin(2 * math.pi * p)))       # lifted on the way forward
        legs.append((along, lift, 1 if lift else 0))
    return dict(head=HEADWAY[i], bob=HW.BOB[i], tail=HW.TAIL[i], legs=tuple(legs))


SOUTH_ROOM = 2          # facing us his crown stands 3 rows from the picture's top: the whole bob is carried 2 rows lower so the crown is never cut


def on_grey(f, z):
    c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
    c.alpha_composite(Image.fromarray(f))
    return c.resize((64 * z, 64 * z), Image.NEAREST).convert("RGB")


def main():
    east = np.array(Image.open(KING / "stand" / "E_0.png").convert("RGBA"))
    stand = {d: np.array(Image.open(KING / "views" / "frames" / f"{d}_0.png").convert("RGBA")) for d in "ESWN"}
    print("with every part at rest this file draws his approved standing pictures: south",
          bool((leaning(east, False, **REST) == stand["S"]).all()), " north", bool((leaning(east, True, **REST) == stand["N"]).all()))
    walk = {"E": [np.array(Image.open(KING / "walk_e" / "frames" / f"E_{k}.png").convert("RGBA")) for k in range(1, 9)]}
    walk["W"] = [np.ascontiguousarray(f[:, ::-1]) for f in walk["E"]]
    walk["S"] = [leaning(east, False, **{**pose(i), "head": pose(i)["head"] + SOUTH_ROOM}) for i in range(8)]
    walk["N"] = [leaning(east, True, **pose(i)) for i in range(8)]
    print("west standing is east mirrored:", bool((stand["W"] == stand["E"][:, ::-1]).all()), "; the west walk is the approved east walk mirrored, 8 of 8 steps")
    for d in "WSN":
        out = KING / f"walk_{d.lower()}" / "frames"
        out.mkdir(parents=True, exist_ok=True)
        Image.fromarray(stand[d]).save(out / f"{d}_0.png")
        for k, f in enumerate(walk[d], 1):
            Image.fromarray(f).save(out / f"{d}_{k}.png")
    with contextlib.redirect_stdout(io.StringIO()):
        import construct as C
        tib = {d: [np.array(C._canvas([f], 64)[0]) for f in C.tibia_look(212).frames[d]] for d in "ESWN"}
    share = lambda a, b: round(100 * ((a != b).any(-1) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() / ((a[..., 3] > 0) | (b[..., 3] > 0)).sum())

    def crown_row(f):                                                 # the head's height: the top row of the figure
        return int(np.nonzero(f[..., 3].any(1))[0].min())

    def flam_head(f):                                                 # the flamingo's head against its body, rows
        op = f[..., 3] > 0
        pink = op & (f[..., 0].astype(int) > f[..., 2].astype(int) + 5) & ~((f[..., 0] > 200) & (f[..., 1] > 120) & (f[..., 2] < 90))
        ys, xs = np.nonzero(pink)
        o = np.argsort(xs + ys)[:12]
        return round(float(ys[o].mean() - np.median(ys)), 1)

    for d in "SN":
        fr = walk[d]
        ours = [crown_row(f) - HW.BOB[i] for i, f in enumerate(fr)]
        theirs = [flam_head(f) for f in tib[d][1:9]]
        print(f"{'south' if d == 'S' else 'north'}: head against the body, rows, per step: ours {ours} (travels {max(ours) - min(ours)} px); "
              f"Tibia's flamingo {theirs} (travels {round(max(theirs) - min(theirs), 1)} px)")
        print("   pieces per step:", [HW.pieces(f) for f in fr], "; share of the picture that changes from step to step: ours",
              [share(fr[i], fr[(i + 1) % 8]) for i in range(8)], " flamingo", [share(tib[d][1 + i], tib[d][1 + (i + 1) % 8]) for i in range(8)])
        print("   pixels on the picture's edge per step:", [int((f[0, :, 3] > 0).sum() + (f[63, :, 3] > 0).sum() + (f[:, 0, 3] > 0).sum() + (f[:, 63, 3] > 0).sum()) for f in fr])
        body = [(slice(34 + HW.BOB[i], 46 + HW.BOB[i]), slice(30, 44)) for i in range(8)]
        ref = stand[d][34:46, 30:44]
        print("   body pixels repainted (his back and wings, x 30 to 43, 12 rows), per step:", [int((fr[i][body[i]] != ref).any(-1).sum()) for i in range(8)])
    w4 = KING / "walk4"
    w4.mkdir(parents=True, exist_ok=True)
    Z = 3
    strip = Image.new("RGB", (8 * (64 * Z + 6) + 10, 4 * (64 * Z + 8) + 30), (128, 128, 128))
    ImageDraw.Draw(strip).text((8, 4), "The Heron King walking: east, south, west, north; the eight steps, three times game size.", fill=(255, 255, 255))
    for r, d in enumerate("ESWN"):
        for i, f in enumerate(walk[d]):
            strip.paste(on_grey(f, Z), (8 + i * (64 * Z + 6), 24 + r * (64 * Z + 8)))
    strip.save(w4 / "strip.png")
    film = []
    for i in range(8):
        c = Image.new("RGB", (4 * 132 + 12, 20 + 68 + 132 + 70), (128, 128, 128))
        dd = ImageDraw.Draw(c)
        dd.text((6, 4), "Game size, then twice; Tibia's flamingo at game size below. East, south, west, north.", fill=(255, 255, 255))
        for n, d in enumerate("ESWN"):
            c.paste(on_grey(walk[d][i], 1), (6 + n * 132 + 32, 20))
            c.paste(on_grey(walk[d][i], 2), (6 + n * 132, 20 + 68))
            c.paste(on_grey(tib[d][1 + i], 1), (6 + n * 132 + 32, 20 + 68 + 132))
        film.append(c.quantize(colors=255, dither=Image.Dither.NONE))
    film[0].save(w4 / "walk.gif", save_all=True, append_images=film[1:], duration=110, loop=0, disposal=1)
    print("wrote", w4)


if __name__ == "__main__":
    main()
