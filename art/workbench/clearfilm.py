"""Films of spells sharp enough to judge (Jay, 2026-12-25: "some of the gif's are very low quality. i cant see enough
detail to give correction"). The old GIFs threw away every second pixel for "game size" and all but 255 colours, and the
page then stretched them. These are cut from fxcap's raw frames (64 pixels a tile, full colour) and lose nothing:

    python art/workbench/clearfilm.py <today's raw> <new raw> "<title>" <out folder> [tiles, default 7]

writes  1 <title> - today and new.webp   side by side, real speed, trimmed to the spell
        2 <title> - new, slow.webp       the new one alone at a third of the speed (the page shows it twice as big)
        3 <title> - stills.png           six moments of the new one
Never resize these, never save them as GIF.   python art/workbench/clearfilm.py selftest
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fxcap as F  # noqa: E402

TILE, SLOW, STEP = 64, 3, 33


def square(frames, tiles):
    """The middle `tiles` x `tiles` of each frame (the caster stands in the middle tile), whole tiles only."""
    h, w = frames[0][1].shape[:2]
    s = min(tiles * TILE, h, w)
    x, y = (w - s) // 2, (h - s) // 2
    return [(ms, im[y:y + s, x:x + s]) for ms, im in frames]


def span(frames, cast):
    """(first ms, last ms) of the spell: from just before the cast to a little after its last moving picture."""
    base = np.median(np.stack([im for ms, im in frames if ms <= cast][-5:]), axis=0) if cast else frames[0][1]
    busy = [(ms, float((np.abs(im.astype(int) - base).max(axis=2) > 24).mean())) for ms, im in frames if cast <= ms <= cast + 3000]
    top = max(v for _, v in busy)
    return cast - 150, max(ms for ms, v in busy if v > 0.3 * top) + 350


def at(frames, ms):
    return next((im for t, im in reversed(frames) if t <= ms), frames[0][1])


def save(pics, path, ms):
    """Lossless, full colour; pictures the same as the one before are folded into it."""
    keep, durs = [], []
    for p in pics:
        if keep and np.array_equal(keep[-1], p):
            durs[-1] += ms
        else:
            keep.append(p)
            durs.append(ms)
    durs[-1] += 400
    ims = [Image.fromarray(p) for p in keep]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=durs, loop=0, lossless=True, quality=60, method=2)


def words(text, width):
    im = Image.new("RGB", (width, 28), (40, 40, 44))
    ImageDraw.Draw(im).text((8, 4), text, fill="white", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17))
    return np.asarray(im)


def films(old, new, title, out, tiles=7):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (fo, no), (fn, nn) = F.load_raw(old), F.load_raw(new)
    co, cn = no["cast_ms"], nn["cast_ms"]
    fo, fn = square(fo, tiles), square(fn, tiles)
    (a, b), (c, d) = span(fo, co), span(fn, cn)
    first, last = -150, max(b - co, d - cn)
    size, gap = fn[0][1].shape[1], np.zeros((fn[0][1].shape[0] + 28, 10, 3), np.uint8)
    lt, ln = words("TODAY", size), words("NEW", size)
    pair = [np.hstack([np.vstack([lt, at(fo, co + t)]), gap, np.vstack([ln, at(fn, cn + t)])]) for t in range(first, last, STEP)]
    paths = [out / f"1 {title} - today and new.webp", out / f"2 {title} - new, slow.webp", out / f"3 {title} - stills.png"]
    save(pair, paths[0], STEP)
    save([at(fn, t) for t in range(c, d, STEP)], paths[1], STEP * SLOW)
    ts = [int(cn + (d - 350 - cn) * k / 6) for k in range(1, 7)]
    cells = [np.vstack([words(f"{(t - cn) / 1000:.1f} seconds after the words", size), at(fn, t)]) for t in ts]
    rows = [np.hstack([cells[i], gap, cells[i + 1]]) for i in (0, 2, 4)]
    Image.fromarray(np.vstack(rows)).save(paths[2])
    return paths


def selftest():
    """Not a pixel or colour lost: a made-up scene of thousands of colours comes back exactly as it went in."""
    rng = np.random.default_rng(1)
    pics = [rng.integers(0, 256, (64, 96, 3), dtype=np.uint8) for _ in range(4)]
    p = F.OUT / "_clear_selftest.webp"
    save([pics[0], pics[0]] + pics[1:], p, STEP)
    g = Image.open(p)
    back = []
    for i in range(g.n_frames):
        g.seek(i)
        back.append(np.asarray(g.convert("RGB")).copy())
    g.close()
    p.unlink()
    ok = len(back) == 4 and all(np.array_equal(x, y) for x, y in zip(pics, back))
    print("clearfilm selftest:", "ok" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    for path in films(*sys.argv[1:5], tiles=int(sys.argv[5]) if len(sys.argv) > 5 else 7):
        print(path, round(path.stat().st_size / 1e6, 1), "MB")
