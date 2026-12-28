#!/usr/bin/env python3
"""Live motion for the Spire Shop's pieces (roadmap SH5; Jay, 2026-12-26: "all premium skins should have something
moving or flashing. lights that rise in brightness and fall, or physical motion for attracting attention").

A premium sample is one direction (east) with its short motion loop. This file holds what the loops share: the
looping picture Jay sees (game size first, then large), the frame strip, and small live fire.

  python art/shop/motion.py emberstag      art/shop/out/emberstag/{f_NN.png, film.png, sheet.png}

Every pixel is ours: nothing here reads a Tibia picture.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import shopkit as K  # noqa: E402

OUT = ROOT / "art" / "shop" / "out"
GREY = (128, 128, 128, 255)
PANEL = (44, 44, 50, 255)
FIRE = [(255, 246, 200, 255), (255, 210, 92, 255), (244, 136, 32, 255), (198, 56, 22, 255), (116, 24, 14, 255)]
HEIGHT = [3, 4, 5, 4, 3, 5, 4, 3]
LEAN = [0, 1, 1, 0, -1, -1, 0, 0]


def put(a, x, y, c):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
        a[y, x] = c


def flame(a, x, y, f, seed=0, big=0, pal=FIRE):
    """A small live flame standing on (x, y): a white-hot foot, a yellow heart, orange body, a red tongue that leans
    and stretches frame by frame, and now and then a spark let go above it."""
    p = (f + seed * 3) % 8
    h = HEIGHT[p] + big
    for k in range(h):
        lean = round(LEAN[p] * k / max(1, h - 1))
        if k == 0:
            row = [(-1, pal[2]), (0, pal[0]), (1, pal[2])]
        elif k == 1:
            row = [(-1, pal[2]), (0, pal[1]), (1, pal[3])] if h > 3 else [(0, pal[1]), (1, pal[2])]
        elif k < h - 1:
            row = [(0, pal[1] if k == 2 and h > 4 else pal[2]), (1 if LEAN[p] >= 0 else -1, pal[3])]
        else:
            row = [(0, pal[3])]
        for dx, c in row:
            put(a, x + dx + lean, y - k, c)
    if p in (2, 5):
        put(a, x + LEAN[p] * 2, y - h - 1, pal[2] if p == 2 else pal[3])
    if p == 3:
        put(a, x + 1, y - h - 2, pal[4])


def film(frames, path, ms=100, z=4, title=""):
    """The looping picture: game size at the left (as a player sees it), twice game size, and large."""
    h, w = frames[0].shape[:2]
    W, H = 12 + w + 12 + 2 * w + 12 + z * w + 12, 26 + z * h + 12
    out = []
    for a in frames:
        im = Image.new("RGBA", (W, H), PANEL)
        d = ImageDraw.Draw(im)
        d.text((12, 6), (title + "   " if title else "") + "game size  |  twice  |  large", fill=(235, 235, 235, 255))
        x = 12
        for s in (1, 2, z):
            tile = Image.new("RGBA", (w * s, h * s), GREY)
            tile.alpha_composite(Image.fromarray(a).resize((w * s, h * s), Image.NEAREST))
            im.alpha_composite(tile, (x, 26))
            x += w * s + 12
        out.append(im)
    path.parent.mkdir(parents=True, exist_ok=True)
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=1)


def strip(frames, path, z=2, title=""):
    h, w = frames[0].shape[:2]
    n = len(frames)
    per = min(n, 8)
    rows = math.ceil(n / per)
    im = Image.new("RGBA", (12 + per * (w * z + 6), 26 + rows * (h * z + 6)), PANEL)
    ImageDraw.Draw(im).text((12, 6), (title + ": " if title else "") + f"every frame of the loop ({n})", fill=(235, 235, 235, 255))
    for i, a in enumerate(frames):
        tile = Image.new("RGBA", (w * z, h * z), GREY)
        tile.alpha_composite(Image.fromarray(a).resize((w * z, h * z), Image.NEAREST))
        im.alpha_composite(tile, (12 + (i % per) * (w * z + 6), 26 + (i // per) * (h * z + 6)))
    im.save(path)


def write(name, frames, title, ms=100):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    for i, a in enumerate(frames):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    film(frames, d / "film.png", ms, title=title)
    strip(frames, d / "sheet.png", title=title)
    return d


# ---------------------------------------------------------------- the Emberstag's burning antlers
STAG = ROOT / "art" / "shop" / "base" / "emberstag_E_0.png"          # the approved east frame (ours, from our own model)
TIPS = [(43, 7, 0), (49, 6, 1), (51, 12, 2), (39, 17, 3), (45, 16, 4), (54, 17, 5), (48, 18, 6)]


def emberstag():
    base = np.array(Image.open(STAG).convert("RGBA"))
    frames = []
    for f in range(8):
        a = base.copy()
        for x, y, s in TIPS:
            flame(a, x, y, f, s, big=1 if s in (0, 1, 5) else 0)
        swell = (1, 2, 3, 2, 1, 0, 0, 0)[f]                      # the ember on the brow breathes
        if swell >= 2:
            put(a, 53, 26, FIRE[1]); put(a, 52, 26, FIRE[2])
        if swell == 3:
            put(a, 54, 26, FIRE[2])
        frames.append(a)
    return write("emberstag", frames, "The Emberstag, antlers alight")


def emberstag_views():
    """The Emberstag standing in all four directions, antlers alight in each (art/shop/base/emberstag/: west is the same
    animal facing left under the same light, south and north are east and west turned about the diagonal, as Tibia
    builds its four-legged creatures; the flames are lit after the turn, so they rise in every view)."""
    import json
    src = ROOT / "art" / "shop" / "base" / "emberstag"
    tips = json.loads((src / "tips.json").read_text())
    d = OUT / "emberstag"
    four = []
    for f in range(8):
        row = np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            a = np.array(Image.open(src / f"{v}_0.png").convert("RGBA"))
            if v == "E":                                          # east keeps the fire Jay approved, flame for flame
                for x, y, s_ in TIPS:
                    flame(a, x, y + bob[f], f, s_, big=1 if s_ in (0, 1, 5) else 0)
            else:
                for s_, (x, y) in enumerate(tips[v]):
                    dx_, dy_ = (0, bob[f]) if v == "W" else (bob[f], 0)          # south and north are turned: down becomes right
                    flame(a, x + dx_, y + dy_ - (1 if v == "W" else 0), f, s_, big=1 if s_ in (0, 4) else 0)
            (d / v).mkdir(parents=True, exist_ok=True)
            Image.fromarray(a).save(d / v / f"f_{f:02d}.png")
            row[:, i * 70:i * 70 + 64] = a
        four.append(row)
    film(four, d / "film_four.png", 100, z=3, title="The Emberstag: east, south, north, west")
    return d


def emberstag_walk():
    """The Emberstag walking in all four directions with its antlers alight. The walk is locked (art/CLAUDE.md): above
    the belly line every frame is the standing picture, only the legs are drawn per step (a four-beat walk, built in
    art/sketches/sh5_mounts.py). The ghost check is run on the frames before the fire is lit."""
    import json, types
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import headsync as H
    src = ROOT / "art" / "shop" / "base" / "emberstag"
    tips = json.loads((src / "tips.json").read_text())
    cut = int((src / "cut.txt").read_text()) - 12                    # the locked picture: head, neck, antlers, back, cloth and tail,
    bob = json.loads((src / "bob.json").read_text())                 # above the shoulders and haunches that now turn with the legs
    raw = {v: [np.array(Image.open(src / f"{v}_0.png").convert("RGBA"))] + [np.array(Image.open(src / "walk" / f"{v}_{k}.png").convert("RGBA")) for k in range(1, 9)] for v in "NESW"}
    lines, ok = H.ghosts(types.SimpleNamespace(frames=raw), {v: cut for v in "NESW"})
    print(*lines, sep="\n")
    d = OUT / "emberstag"
    four = []
    for f in range(8):
        row = np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            a = raw[v][f + 1].copy()
            if v == "E":
                for x, y, s_ in TIPS:
                    flame(a, x, y, f, s_, big=1 if s_ in (0, 1, 5) else 0)
            else:
                for s_, (x, y) in enumerate(tips[v]):
                    flame(a, x, y - (1 if v == "W" else 0), f, s_, big=1 if s_ in (0, 4) else 0)
            Image.fromarray(a).save(d / v / f"walk_{f:02d}.png")
            row[:, i * 70:i * 70 + 64] = a
        four.append(row)
    film(four, d / "film_four_walk.png", 100, z=3, title="The Emberstag walking: east, south, north, west")
    strip(four, d / "sheet_four_walk.png", z=1, title="The Emberstag walking: every frame")
    return ok


def wolf_views():
    """The Moonpelt Wolf standing in all four directions (east approved by Jay, 2026-12-26). The frames come from our
    own model (art/sketches/sh5_mounts.py moonpelt_wolf): west is the same animal facing left, south and north are
    east and west turned about the diagonal, as on the pony and the Emberstag."""
    import shutil
    src = ROOT / ".local" / "review" / "sh5_mounts" / "moonpelt_wolf"
    d = OUT / "moonpelt_wolf"
    row = np.zeros((64, 4 * 70, 4), np.uint8)
    for i, v in enumerate("ESNW"):
        shutil.copyfile(src / f"{v}_0.png", d / f"{v}_0.png")      # east too: its moon moved to the middle of the cloth (Jay, 2026-12-26)
        row[:, i * 70:i * 70 + 64] = np.array(Image.open(d / f"{v}_0.png").convert("RGBA"))
    film([row, row], d / "film_four_stand.png", 600, z=3, title="The Moonpelt Wolf standing: east, south, north, west")
    return d


MOON = {"E": (19, 36, 26, 43), "S": (36, 19, 43, 26), "N": (34, 35, 42, 43), "W": (35, 34, 43, 42)}     # the moon and the cloth round it, standing


def wolf_walk():
    """The Moonpelt Wolf walking in all four directions, built as the Emberstag's walk: each leg turns from its own
    shoulder or hip under the same coat, and the body is one picture that sinks and rises through three levels. The
    ghost check is run on everything above the shoulders and haunches (head, ruff, back, cloth and its moon, tail)."""
    import shutil, types
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import headsync as H
    src = ROOT / ".local" / "review" / "sh5_mounts" / "moonpelt_wolf"
    d = OUT / "moonpelt_wolf"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import holes
    raw, filled = {}, 0
    for v in "NESW":
        (d / v).mkdir(exist_ok=True)
        raw[v] = [np.array(Image.open(src / f"{v}_0.png").convert("RGBA"))]
        gaps = [q for patch in holes.enclosed(raw[v][0]) for q in patch]
        for k in range(1, 9):
            fr = np.array(Image.open(src / "walk" / f"{v}_{k}.png").convert("RGBA"))
            for patch in holes.enclosed(fr):                       # a lone empty pixel where a turning leg meets the coat is
                (x, y), = patch if len(patch) == 1 else ((None, None),)   # closed with the coat above it; the gaps the standing
                if x is not None and not any(abs(x - hx) <= 2 and abs(y - hy) <= 2 for hx, hy in gaps):   # picture has stay
                    fr[y, x] = fr[y - 1, x]
                    filled += 1
            # the moon rides with the cloth (Jay, 2026-12-27: "the moon jumps as the wolf walks"): the cloth's middle is the
            # standing picture's own, moved only as the body sinks, so the moon keeps its spot on the cloth in every frame
            sink = (0, 0, 1, 2, 1, 0, 1, 2, 1)[k]
            dx, dy = (0, sink) if v in "EW" else (sink, 0)
            x0, y0, x1, y1 = MOON[v]
            fr[y0 + dy:y1 + 1 + dy, x0 + dx:x1 + 1 + dx] = raw[v][0][y0:y1 + 1, x0:x1 + 1]
            Image.fromarray(fr).save(d / v / f"walk_{k - 1:02d}.png")
            raw[v].append(fr)
    lines, ok = H.ghosts(types.SimpleNamespace(frames=raw), {v: 34 for v in "NESW"})
    print(*lines, sep="\n")
    print("lone empty pixels closed at the leg joins:", filled)
    four = []
    for f in range(8):
        row = np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            row[:, i * 70:i * 70 + 64] = raw[v][f + 1]
        four.append(row)
    film(four, d / "film_four_walk.png", 100, z=3, title="The Moonpelt Wolf walking: east, south, north, west")
    strip(four, d / "sheet_four_walk.png", z=1, title="The Moonpelt Wolf walking: every frame")
    return ok


LIFE_SHIFT = 3                                  # the wolf stood against the square's left edge: it moves right so the brush has room


TAIL_WAVE = (None,                 # 0: hanging along the haunch, the standing picture's own brush
             (-60, -68, -80),      # 1: hanging, about to lift
             (-15, -45, -80),      # 2: the root lifts, the tip trails down
             (55, 30, -50),        # 3: through level, hooked over
             (50, 58, 62),         # 4: highest, the tip above the line of the back
             (10, 50, 80),         # 5: the root falls, the tip still up: bent the other way
             (-35, 30, 80),        # 6
             (-65, -55, -10))      # 7: nearly down, the tip last


TAIL_SEG = (None, 4.6, 4.8, 5.2, 5.8, 5.8, 5.4, 4.8)     # each joint's length: longest where the brush stands in the air, since
                                                         # the square leaves no room behind the wolf


def wolf_life(k):
    """What moves besides the legs in walk frame k (0 to 7), facing east. The body sinks twice a stride (BOB); the head
    dips one frame behind it and sways once a stride; the ruff's clumps follow the head a frame later; the brush swings
    from its root once a stride, its tip a beat and a half behind, so it hangs in a curve."""
    import sh5_mounts as SM
    lag = SM.BOB[(k - 1) % 8]
    head = 5.0 - 5.5 * lag + 1.5 * math.sin(2 * math.pi * k / 8)
    lag2 = SM.BOB[(k - 2) % 8]
    # the brush moves as a wave, up and down, where there is room (the wolf fills its square from side to side, but
    # there is air above the back): it hangs as in the standing picture, lifts with its tip trailing, stands highest
    # with the tip above the line of the back, and comes down with the tip bent the other way
    out = dict(head=head, ruff=(5.0 - 5.5 * lag2) * 0.8)
    if TAIL_WAVE[k]:
        out["chain"], out["seg"] = TAIL_WAVE[k], TAIL_SEG[k]
    return out


def wolf_walk_east():
    """Jay, 2026-12-27: "upon seeing the tibian horses animation, this needs to have more life to it. the tail can
    move, head can sway". East only: the approved standing picture and the leg work stay; the head, ears, ruff and
    brush move (wolf_life). Written to art/shop/out/moonpelt_wolf/E_life/E_0..E_8.png."""
    import contextlib, io
    sys.path.insert(0, str(ROOT / "art" / "sketches"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    with contextlib.redirect_stdout(io.StringIO()):
        import sh5_mounts as SM
    import holes
    d = OUT / "moonpelt_wolf"
    out = d / "E_life"
    out.mkdir(exist_ok=True)

    def right(a, n=LIFE_SHIFT):
        b = np.zeros_like(a)
        b[:, n:] = a[:, :a.shape[1] - n]
        assert not a[:, a.shape[1] - n:, 3].any()
        return b

    stand = np.array(Image.open(d / "E_0.png").convert("RGBA"))
    gaps = [q for patch in holes.enclosed(stand) for q in patch]
    frames, legs, filled, tips, masks = [right(stand)], [], 0, [], []
    for k in range(8):
        step = SM.moonpelt(pose=SM.gait2(k, swing=21.0, bend=40.0, px=0.95), life=wolf_life(k))
        fr = np.zeros_like(step)
        fr[SM.BOB[k]:] = step[:64 - SM.BOB[k]]
        tips.append((SM.moonpelt.tail_tip[0], SM.moonpelt.tail_tip[1] + SM.BOB[k]))
        masks.append(SM.moonpelt.tail_mask.copy())
        for patch in holes.enclosed(fr):
            (x, y), = patch if len(patch) == 1 else ((None, None),)
            if x is not None and not any(abs(x - hx) <= 2 and abs(y - hy) <= 2 for hx, hy in gaps):
                fr[y, x] = fr[y - 1, x]
                filled += 1
        x0, y0, x1, y1 = MOON["E"]
        fr[y0 + SM.BOB[k]:y1 + 1 + SM.BOB[k], x0:x1 + 1] = stand[y0:y1 + 1, x0:x1 + 1]       # the moon keeps its spot on the cloth
        before = np.array(Image.open(d / "E" / f"walk_{k:02d}.png").convert("RGBA"))
        diff = (fr != before).any(-1)
        b = SM.BOB[k]
        legs.append((int(diff[50 + b:, 9:].sum()), int(diff[36 + b:44 + b, 19:27].sum())))   # below the belly right of the brush; the cloth and its moon
        frames.append(right(fr))
    for k, f in enumerate(frames):
        assert not (f[0].any() or f[:, 0].any() or f[:, -1].any()), k      # the paws stand on the bottom row, as approved
        Image.fromarray(f).save(out / f"E_{k}.png")
    tx, ty = [t[0] for t in tips], [t[1] for t in tips]
    ty = [t[1] - SM.BOB[k] for k, t in enumerate(tips)]
    row = Image.new("RGBA", (12 + 8 * 36, 12 + 40 + 12 + 120), GREY)   # the test: the brush alone, black, at game size (and 3x below)
    for k, m in enumerate(masks):
        t = np.zeros((40, 30, 4), np.uint8)
        t[..., 3] = m[20:60, 0:30] * 255
        im = Image.fromarray(t)
        row.alpha_composite(im, (12 + k * 36, 12))
    big = row.crop((0, 0, row.width, 12 + 40)).resize((row.width * 3, (12 + 40) * 3), Image.NEAREST)
    both = Image.new("RGBA", (big.width, 52 + big.height), GREY)
    both.alpha_composite(row.crop((0, 0, row.width, 52)), (0, 0))
    both.alpha_composite(big, (0, 52))
    both.save(out / "tail_black.png")
    sil = [np.array(m) for m in masks]
    print("brush outline: pixels that differ from the frame before:", [int((sil[k] != sil[k - 1]).sum()) for k in range(8)], "of about", int(np.mean([m.sum() for m in sil])))
    print(f"the brush's tip against the back: up and down {max(ty) - min(ty)} px {ty}; forward and back {max(tx) - min(tx)} px {tx}")
    print("leg pixels changed in each walk frame:", [a for a, b in legs], "; cloth and moon pixels changed:", [b for a, b in legs])
    print("lone empty pixels closed at the leg joins:", filled, "; holes:", [len(holes.enclosed(f)) - len(holes.enclosed(frames[0])) for f in frames[1:]])
    film(frames[1:], out / "film.png", 100, z=5, title="The Moonpelt Wolf walking east")
    strip(frames[1:], out / "sheet.png", z=3, title="The Moonpelt Wolf walking east")
    return out


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(globals()[k]())
