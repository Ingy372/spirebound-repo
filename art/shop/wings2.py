#!/usr/bin/env python3
"""A bolder pair of shop wings (roadmap SH5), after Jay's answer of 2026-12-26 on the first three ("7/10 ... it just
doesnt feel premium or special enough"): a big silhouette and live light. One pair only, until he answers.

  python art/shop/wings2.py      art/shop/out/wings_aurora/{f_NN.png, film.png, sheet.png}

Aurora wings: seven long blades of light a side, taller than the wearer, that open and close slowly while colour
runs through them from root to tip (ice blue, violet, rose) and tips that flare. Each wing is fixed by its root to one
pixel of the wearer's back in every frame and every direction (Jay, 2026-12-26: "they need to be at the players back at
all times"), and nothing falls from them: the ground belongs to a trail or footprints ("lets cut the heavy sparkle fall").
Drawn from nothing; staged on grey behind our Vanguard, not filmed in the game.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import motion as M  # noqa: E402

N = 12
BAND = [(120, 236, 255), (110, 160, 255), (176, 120, 255), (255, 130, 214), (255, 200, 236), (120, 236, 255)]
RIM = (30, 22, 86, 255)


def hue(u):
    u = (u % 1.0) * (len(BAND) - 1)
    i = int(u)
    t = u - i
    a, b = BAND[i], BAND[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3)) + (255,)


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c[:3]) + (255,)


def wing(lay, root, f, far=False, flip=1, base=30.0, hang=82.0):
    """One wing, fixed by its root to one pixel of the wearer's back. A short arm of light stands out from the root;
    the blades fan from along it, the inner ones hanging back and down, the outer ones standing; the wing lifts and
    settles on the root and its blades spread and close. flip = -1 draws the wing to the right instead of the left."""
    beat = math.sin(2 * math.pi * f / N)
    arm_a = math.radians(base + 8 * beat)
    reach = 9 if not far else 8
    ax, ay = -math.cos(arm_a) * flip, -math.sin(arm_a)
    n = 8
    for i in range(n):                                           # i = 0 by the body, n - 1 at the wing's end
        t = i / (n - 1)
        b0 = (root[0] + ax * reach * t, root[1] + ay * reach * t)
        a = arm_a - math.radians((hang - (hang - 10) * t) * (0.88 + 0.12 * beat))
        L = (14 + 22 * t ** 0.8) * (0.85 if far else 1.0)
        dx, dy = -math.cos(a) * flip, -math.sin(a)
        px, py = -dy, dx
        tip = (b0[0] + dx * L, b0[1] + dy * L)
        mid = (b0[0] + dx * L * 0.4, b0[1] + dy * L * 0.4)
        w = 3.2 if not far else 2.6
        col = hue(i / 10.0 - f / N + (0.35 if far else 0))
        if far:
            col = shade(col, 0.6)
        lay.poly([b0, (mid[0] + px * w, mid[1] + py * w), tip, (mid[0] - px * w, mid[1] - py * w)], col)
        lay.poly([b0, (mid[0] - px * w * flip, mid[1] - py * w * flip), tip], shade(col, 0.72))    # the shaded half of each blade
        lay.line([(b0[0] + dx * 2, b0[1] + dy * 2), (b0[0] + dx * L * 0.8, b0[1] + dy * L * 0.8)], shade(col, 1.5) if far else (255, 255, 255, 255), 1)
        if not far and (i + f) % 4 == 0 and i > 2:
            X.star(lay, tip[0], tip[1], 2, [None, None, col, shade(col, 1.3), (255, 255, 255, 255)])
    lay.line([root, (root[0] + ax * reach, root[1] + ay * reach)], (236, 250, 255, 255) if not far else (150, 170, 220, 255), 3)   # the arm


W_, H_, OX, OY = 164, 108, 50, 44
# Where the wings join the Vanguard's back in each view (pixels of his own 64 x 64 frame), and how they lie:
#   east and west: seen from the side, both wings sweep back from one place on the back, the far one behind the near;
#   south: he faces us, so the wings are behind the body, one each side of the shoulders;
#   north: we see his back, so the wings lie over it, meeting at the spine between the shoulder blades.
ROOTS = {
    "E": dict(near=((35, 45), 1, 24), far=((35, 43), 1, 52), front=False),
    # Jay, 2026-12-26 (second note on the west view): "that still not at is back. it looks like its floating away from
    # his back." The root stood at the outer edge of his cape and touched only its outline. It now sits on his shoulder
    # blades, four pixels inside the cape's edge, so the body overlaps the root as it does facing east. The wings are
    # the same pixels, moved.
    # Measured 2026-12-26 (night): one more pixel in, so no row of the root stands clear of his back in any of the
    # twelve beat frames (five of them had a one-pixel gap on the top rows).
    # Jay, 2026-12-27 (third note, with a circle drawn on the middle of his back): "it still looks off to me. can i
    # see the wings more at the place i circled in the picture?" The circle is about five pixels toward his chest and
    # three lower than the old root, on the body itself, where a wing drawn behind him cannot show. The root moves
    # there, and facing west the near wing is laid over his back (the far one stays behind him), so the wing is seen
    # leaving the circled place. Placement and layer order only: the wings are the same pixels.
    # Jay, 2026-12-27 (fourth note): "much closer. the wing thats closest to us needs to move a little closer to the
    # other wing by maybe a pixel or a few ... on the new wings you drew, they arent as detailed in connecting to the
    # back." The near wing goes up two pixels, to the height of the far one, and where it leaves his back it now has
    # a joint: a shoulder knob, three short covert blades over the root, and its shadow on his back (joint()).
    # Jay, 2026-12-27 (fifth note, with two pictures): "its getting worse not better. the placement of the second image
    # is more right, but it doesnt connect to the back smooth and has hard lines and edges. it needs to be more smooth
    # like the first image, just directly on his back, covering some or all of the cape." The pair is the earlier
    # smooth one (W_before: the near wing two pixels below and one behind the far one), set at the place of his
    # second picture's height, on the cape in the middle of his back, and laid over him. The wing pixels are the
    # first picture's own, outline and open gaps included, only moved (two left, one down): west_old_new() proves it,
    # 0 pixels different. (The round before this drew the rim two and three times over, which made thick dark edges and
    # filled the gaps between the feather tips: rim() adds to the layer each time it is called.)
    "W": dict(near=((41, 42), -1, 24), far=((40, 40), -1, 52), front=False, over_back=True),
    "W_joint": dict(near=((38, 42), -1, 24), far=((37, 42), -1, 52), front=False, near_front=True, joint=True),   # as he last saw it
    "W_last": dict(near=((38, 44), -1, 24), far=((37, 42), -1, 52), front=False, near_front=True),   # as he last saw it
    "W_before": dict(near=((43, 41), -1, 24), far=((42, 39), -1, 52), front=False),      # as he last saw it, for the old-beside-new sheet
    "S": dict(near=((32, 42), 1, 40), far=((42, 41), -1, 40), front=False, pair=True),
    "N": dict(near=((36, 46), 1, 34), far=((40, 45), -1, 34), front=True, pair=True),
}


HIP = 5        # rows below the wing's root where his hips begin (facing west)


def joint(lay, root, f, flip=-1, base=24.0):
    """Where the near wing leaves his back (facing west, where it lies over him): three short covert blades fanned
    over the root in deeper tones, so the root is not one flat patch of light, and a round shoulder knob they grow from."""
    beat = math.sin(2 * math.pi * f / N)
    arm_a = math.radians(base + 8 * beat)
    for j, (off, L) in enumerate(((74, 6.0), (44, 7.5), (14, 7.0))):
        a = arm_a - math.radians(off)
        dx, dy = -math.cos(a) * flip, -math.sin(a)
        px, py = -dy, dx
        b0 = (root[0] + dx * 1.5, root[1] + dy * 1.5)
        col = hue(0.1 * j - f / N)
        mid = (b0[0] + dx * L * 0.45, b0[1] + dy * L * 0.45)
        tip = (b0[0] + dx * L, b0[1] + dy * L)
        lay.poly([b0, (mid[0] + px * 1.8, mid[1] + py * 1.8), tip, (mid[0] - px * 1.8, mid[1] - py * 1.8)], col)
        lay.poly([b0, (mid[0] + px * 1.8, mid[1] + py * 1.8), tip], shade(col, 0.74))                 # each covert's under half
        lay.line([b0, (mid[0] + px * 2.4, mid[1] + py * 2.4), tip], (64, 70, 168, 255), 1)             # and a dark edge under it, so the three part
        lay.line([(b0[0] + dx, b0[1] + dy), (b0[0] + dx * L * 0.7, b0[1] + dy * L * 0.7)], (255, 255, 255, 255), 1)
        lay.px(tip[0], tip[1], (255, 255, 255, 255))
    x, y = int(round(root[0])), int(round(root[1]))
    for ox, oy, c in ((0, -1, (255, 255, 255, 255)), (1, -1, (236, 250, 255, 255)), (-1, 0, (236, 250, 255, 255)), (0, 0, (255, 255, 255, 255)),
                      (1, 0, (170, 206, 250, 255)), (-1, 1, (150, 176, 236, 255)), (0, 1, (120, 140, 214, 255)), (1, 1, (96, 110, 190, 255))):
        lay.px(x + ox, y + oy, c)                                    # the knob: lit from the upper left like him


def stage(r, man, a, b, hip=H_, root=None, f=0):
    """The wings alone, and laid with the man: behind him, over him, or (near_front) the far wing behind and the near over."""
    if r.get("joint") and root is not None:
        joint(b, root, f, flip=r["near"][1], base=r["near"][2])
    wings = F.over(a.rim(RIM).a, b.rim(RIM).a)
    if r.get("over_back"):                                         # the whole pair, exactly as drawn, lies on his back and cape;
        low = np.zeros_like(man)                                    # his hips and legs stay in front of the feathers behind them
        low[hip:] = man[hip:]
        return wings, F.over(F.over(man, wings), low)
    if r.get("near_front"):                                        # the near wing lies over his back, but his hips and legs
        near = b.rim(RIM).a
        body = man.copy()
        if r.get("joint") and root is not None:                     # the wing's shadow on his back: his own pixels, darkened,
            x0, y0 = int(round(root[0])), int(round(root[1]))        # one pixel out from the wing on the chest side and under the root
            for y in range(y0 - 5, y0 + 9):
                for x in range(x0 - 7, x0 + 3):
                    if body[y, x, 3] and not near[y, x, 3] and (near[y, x + 1, 3] or near[y - 1, x, 3] or near[y - 1, x + 1, 3]):
                        body[y, x, :3] = (body[y, x, :3] * 0.55).astype(np.uint8)
        st = F.over(F.over(a.rim(RIM).a, body), near)               # stay in front of the feathers that hang behind them
        low = np.zeros_like(man)
        low[hip:] = man[hip:]
        return wings, F.over(st, low)
    return wings, (F.over(man, wings) if r["front"] else F.over(wings, man))


def view(v, f, roots=None):
    """(the wings alone, the wings on the Vanguard) for one direction and one frame of the beat."""
    r = ROOTS[roots or v]
    man = np.zeros((H_, W_, 4), np.uint8)
    man[OY:OY + 64, OX:OX + 64] = np.array(Image.open(X.VAN / f"{v}_0.png").convert("RGBA"))
    a, b = F.Layer(W_, H_), F.Layer(W_, H_)
    (xy, flip, base) = r["far"]
    wing(a, (OX + xy[0], OY + xy[1]), f, far=not r.get("pair"), flip=flip, base=base)
    (xy, flip, base) = r["near"]
    wing(b, (OX + xy[0], OY + xy[1]), f, flip=flip, base=base)
    return stage(r, man, a, b, hip=OY + xy[1] + HIP, root=(OX + xy[0], OY + xy[1]), f=f)


def aurora():
    d = M.OUT / "wings_aurora"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    frames = []
    for f in range(N):
        wings, staged = view("E", f)
        Image.fromarray(wings[:, :118]).save(d / f"f_{f:02d}.png")
        frames.append(np.ascontiguousarray(staged[:, :118]))
    M.film(frames, d / "film.png", 110, z=3, title="Aurora wings, facing east (staged on grey)")
    M.strip(frames, d / "sheet.png", z=1, title="Aurora wings, facing east")
    # the beat in all four directions, side by side (standing; the walk comes next)
    crop4 = {"E": (0, 0, 118, 108), "S": (10, 0, 150, 108), "N": (10, 0, 150, 108), "W": (40, 0, 164, 108)}
    four = []
    for f in range(N):
        tiles = []
        for v in "ESNW":
            wings, st = view(v, f)
            c = crop4[v]
            tiles.append(st[c[1]:c[3], c[0]:c[2]])
            vd = d / v
            vd.mkdir(exist_ok=True)
            Image.fromarray(wings).save(vd / f"f_{f:02d}.png")       # the wings alone, on the Vanguard's 164 x 108 stage
        row = np.zeros((108, sum(t.shape[1] + 6 for t in tiles), 4), np.uint8)
        x = 0
        for t in tiles:
            row[:, x:x + t.shape[1]] = t
            x += t.shape[1] + 6
        four.append(row)
    M.film(four, d / "film_four.png", 110, z=2, title="Aurora wings: east, south, north, west (staged on grey)")
    # one still each of north, south and west: game size, then three times
    z = 3
    crop = {"N": (10, 10, 150, 108), "S": (10, 10, 150, 108), "W": (40, 10, 164, 108)}
    tiles = []
    for v in "NSW":
        _, st = view(v, 3)
        im = Image.new("RGBA", (W_, H_), M.GREY)
        im.alpha_composite(Image.fromarray(st))
        tiles.append((v, im.crop(crop[v])))
    wd = sum(t.width * z + t.width + 30 for _, t in tiles) + 12
    sh = Image.new("RGBA", (wd, 30 + 98 * z + 12), M.PANEL)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(sh)
    x = 12
    for v, t in tiles:
        dr.text((x, 8), {"N": "facing north (his back to us: the wings lie over it)", "S": "facing south (the wings are behind him)", "W": "facing west"}[v] + "  - game size, then large", fill=(235, 235, 235, 255))
        sh.paste(t, (x, 30))
        sh.paste(t.resize((t.width * z, t.height * z), Image.NEAREST), (x + t.width + 10, 30))
        x += t.width * z + t.width + 30
    sh.save(d / "views.png")
    return d


# Facing west his back leans away from the root in walk frames 2 to 4 (measured: the top rows of the root stood 1 to 3
# pixels clear of his back there). The root follows his shoulder down in those frames, a pixel at a time. Placement
# only: the wings are the same pixels.
W_SEAT = [(0, 0), (0, 1), (-1, 1), (-1, 0), (0, 0), (0, 0), (0, 0), (0, 0)]


def walk(west=None, save=True):
    """The wings on the walking Vanguard, all four directions: the root rides on the same place on his back in every
    walk frame (found by where his shoulders are in that frame, in whole pixels), and the wings keep beating."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
    import headsync as H
    d = M.OUT / "wings_aurora"
    crop4 = {"E": (0, 0, 118, 108), "S": (10, 0, 150, 108), "N": (10, 0, 150, 108), "W": (40, 0, 164, 108)}
    four, moves = [], {}
    for k in range(8):
        tiles = []
        for v in "ESNW":
            r = ROOTS[west if v == "W" and west else v]
            stand = np.array(Image.open(X.VAN / f"{v}_0.png").convert("RGBA"))
            step = np.array(Image.open(X.VAN / f"{v}_{k + 1}.png").convert("RGBA"))
            (nx, ny) = r["near"][0]
            dx, dy = H.match(stand, step, (max(0, nx - 7), max(0, ny - 7), min(63, nx + 7), min(63, ny + 7)), reach=4)
            if v == "W":
                # Jay, 2026-12-26: "everything looks good minute the west walk. the wings are slightly off on that one ...
                # please dont change them other than placement." Facing west the small box round the root also holds his
                # swinging sword arm, which pulled the reading a pixel down and right of his back in seven frames of
                # eight. His whole upper body (head, shoulders, chest) is read instead, as it already agrees with the
                # root box in the east walk. Only the root's place changes: the wings are the same pixels, moved.
                ys_, xs_ = np.nonzero(stand[..., 3])
                dx, dy = H.match(stand, step, (int(xs_.min()), int(ys_.min()), int(xs_.max()), int(ys_.min()) + 22), reach=4)
            if v == "W":
                ex, ey = W_SEAT[k]
                dx, dy = dx + ex, dy + ey
            moves.setdefault(v, []).append((int(dx), int(dy)))
            man = np.zeros((H_, W_, 4), np.uint8)
            man[OY:OY + 64, OX:OX + 64] = step
            a, b = F.Layer(W_, H_), F.Layer(W_, H_)
            f = round(k * N / 8)
            (xy, flip, base) = r["far"]
            wing(a, (OX + xy[0] + dx, OY + xy[1] + dy), f, far=not r.get("pair"), flip=flip, base=base)
            (xy, flip, base) = r["near"]
            wing(b, (OX + xy[0] + dx, OY + xy[1] + dy), f, flip=flip, base=base)
            wings, st = stage(r, man, a, b, hip=OY + xy[1] + dy + HIP, root=(OX + xy[0] + dx, OY + xy[1] + dy), f=f)
            vd = d / v
            vd.mkdir(exist_ok=True)
            if save:
                Image.fromarray(wings).save(vd / f"walk_{k + 1}.png")
            c = crop4[v]
            tiles.append(st[c[1]:c[3], c[0]:c[2]])
        row = np.zeros((108, sum(t.shape[1] + 6 for t in tiles), 4), np.uint8)
        x = 0
        for t in tiles:
            row[:, x:x + t.shape[1]] = t
            x += t.shape[1] + 6
        four.append(row)
    if not save:
        return [row[:, -130:-6] for row in four]                       # the west tiles only, for the old-beside-new sheet
    M.film(four, d / "film_walk.png", 100, z=2, title="Aurora wings, walking: east, south, north, west (staged on grey)")
    M.strip(four, d / "sheet_walk.png", z=1, title="Aurora wings, walking")
    for v in "ESNW":
        print("walking", v, "the root rides with the back by", moves[v])
    return d


def west_old_new():
    """Facing west: old, last and new (Jay, 2026-12-27, fourth note): standing at game size and three times, then all
    twelve standing and all eight walking pictures of each, one row each."""
    from PIL import ImageDraw
    d = M.OUT / "wings_aurora"
    c = (40, 0, 164, 108)
    cut = lambda st: Image.fromarray(np.ascontiguousarray(st[c[1]:c[3], c[0]:c[2]]))
    sets = (("the smooth one (his first picture)", "W_before"), ("last (his second picture)", "W_joint"), ("new", None))
    stand = {k: [cut(view("W", f, roots=r)[1]) for f in range(N)] for k, r in sets}
    walks = {k: [Image.fromarray(np.ascontiguousarray(t[:, :124])) for t in walk(west=r, save=False)] for k, r in sets}
    w, h, z = 124, 108, 3
    sh = Image.new("RGBA", (max(3 * (w + w * z + 30) + 20, 12 * (w + 4) + 20), 30 + h * z + 6 * (h + 22) + 30), M.GREY)
    dr = ImageDraw.Draw(sh)
    x = 10
    for k, _ in sets:
        dr.text((x, 8), f"{k}: game size, then large", fill=(20, 20, 20, 255))
        sh.alpha_composite(stand[k][3], (x, 26))
        sh.alpha_composite(stand[k][3].resize((w * z, h * z), Image.NEAREST), (x + w + 10, 26))
        x += w + w * z + 30
    y = 30 + h * z
    for label, rows in (("standing, all 12 pictures", stand), ("walking, all 8 pictures", walks)):
        for k, _ in sets:
            dr.text((10, y + 2), f"{label}: {k}", fill=(20, 20, 20, 255))
            for i, im in enumerate(rows[k]):
                sh.alpha_composite(im, (10 + i * (w + 4), y + 16))
            y += h + 22
    for f in range(N):                                              # the proof: the new wings moved back are the first picture's wings
        old, new = view("W", f, roots="W_before")[0], view("W", f)[0]
        dx, dy = ROOTS["W_before"]["near"][0][0] - ROOTS["W"]["near"][0][0], ROOTS["W_before"]["near"][0][1] - ROOTS["W"]["near"][0][1]
        back = np.zeros_like(new)
        back[max(0, dy):H_ + min(0, dy), max(0, dx):W_ + min(0, dx)] = new[max(0, -dy):H_ - max(0, dy), max(0, -dx):W_ - max(0, dx)]
        print(f"picture {f}: wing layer moved back by ({dx}, {dy}) differs from the first picture's in {int((back != old).any(-1).sum())} pixels")
    sh.save(d / "west_old_new.png")
    return d / "west_old_new.png"


if __name__ == "__main__":
    print(aurora())
    print(walk())
    print(west_old_new())
