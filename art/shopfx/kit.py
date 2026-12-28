"""Shop effects drawn by the spell art session (Fable), night of 2026-12-27 (docs/design/shop-art-night-brief-2026-12-27.md).
Helpers only: the stage with our Vanguard on it and the layer come from art/shop (imported, never edited); the film
here shows the loop at game size on grey and on dark ground, then three times the size."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shop"))
import fx as F  # noqa: E402
import fx2 as X  # noqa: E402
import fx3 as X3  # noqa: E402

OUT = HERE / "out"
GREY, DARK, PANEL = (128, 128, 128, 255), (38, 46, 34, 255), (44, 44, 50, 255)
pal = F.pal
over = F.over


LAST = {}


def Stage(*a, **k):
    """The shop's stage, remembered so the checks can lay the wearer alone beside each frame."""
    st = X.Stage(*a, **k)
    LAST["st"], LAST["walk"] = st, bool(k.get("walk"))
    return st


def cover_check(frames):
    """The largest share of the wearer's own pixels that anything drawn in front of them changes, over all frames,
    and the frame it happens in; and the box everything drawn reaches, measured from the middle of their tile."""
    st, worst, at = LAST["st"], 0.0, 0
    for i, fr in enumerate(frames):
        man = st.man(i) if LAST["walk"] else st.man()
        body = man[..., 3] > 0
        hid = body & (fr[..., :3] != man[..., :3]).any(axis=-1)
        share = hid.sum() / max(1, body.sum())
        if share > worst:
            worst, at = share, i
    return worst, at


def hsh(x, y, s=0):
    return ((int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(s) * 83492791)) % 1000 / 1000.0


def disc(lay, x, y, r, c):
    for dy in range(-int(r) - 1, int(r) + 2):
        for dx in range(-int(r) - 1, int(r) + 2):
            if dx * dx + dy * dy <= r * r + 0.3:
                lay.px(x + dx, y + dy, c)


def seg(lay, x0, y0, x1, y1, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        t = i / n
        lay.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)


def film(frames, path, ms, title):
    h, w = frames[0].shape[:2]
    W, H = 12 + w + 12 + w + 12 + 3 * w + 12, 26 + 3 * h + 12
    out = []
    for a in frames:
        im = Image.new("RGBA", (W, H), PANEL)
        ImageDraw.Draw(im).text((12, 6), title + "   game size on grey | on dark ground | three times", fill=(235, 235, 235, 255))
        x = 12
        for s, bg in ((1, GREY), (1, DARK), (3, GREY)):
            tile = Image.new("RGBA", (w * s, h * s), bg)
            tile.alpha_composite(Image.fromarray(a).resize((w * s, h * s), Image.NEAREST))
            im.alpha_composite(tile, (x, 26))
            x += w * s + 12
        out.append(im)
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=1)


def sheet(frames, path, title, z=2, bg=GREY, pick=None):
    """Frames in rows for reading; `pick` chooses which (default every one)."""
    idx = list(pick) if pick else list(range(len(frames)))
    h, w = frames[0].shape[:2]
    per = min(len(idx), 6)
    rows = math.ceil(len(idx) / per)
    im = Image.new("RGBA", (12 + per * (w * z + 6), 26 + rows * (h * z + 6)), PANEL)
    ImageDraw.Draw(im).text((12, 6), f"{title}: frames {idx[0]} to {idx[-1]} of {len(frames)}", fill=(235, 235, 235, 255))
    for k, i in enumerate(idx):
        tile = Image.new("RGBA", (w * z, h * z), bg)
        tile.alpha_composite(Image.fromarray(frames[i]).resize((w * z, h * z), Image.NEAREST))
        im.alpha_composite(tile, (12 + (k % per) * (w * z + 6), 26 + (k // per) * (h * z + 6)))
    im.save(path)


def loop_check(alone):
    """How many pixels change from each frame to the next, and from the last back to the first (a jump shows as a far
    larger number), and whether any frame is empty."""
    d = [int((alone[i] != alone[(i + 1) % len(alone)]).any(axis=-1).sum()) for i in range(len(alone))]
    empty = [i for i, a in enumerate(alone) if not a[..., 3].any()]
    return d, empty


def build(key, title, fn):
    frames, alone, ms = fn()
    d = OUT / key
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    for i, a in enumerate(alone):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    film(frames, d / "film.png", ms, title)
    sheet(frames, d / "sheet.png", title)
    ch, empty = loop_check(alone)
    worst, at = cover_check(frames)
    ys, xs = np.nonzero(np.max([a[..., 3] for a in alone], axis=0))
    st = LAST["st"]
    reach = (int(xs.min() - st.feet[0]), int(xs.max() - st.feet[0]), int(ys.min() - st.feet[1]), int(ys.max() - st.feet[1]))
    (d / "checks.txt").write_text(
        f"loop: {len(frames)} frames of {ms} ms; pixels changed frame to frame {min(ch[:-1])} to {max(ch[:-1])}, last back to first {ch[-1]}; empty frames {empty or 'none'}\n"
        f"cover: at most {worst:.0%} of the wearer's own pixels are drawn over (frame {at})\n"
        f"reach from the feet: {reach[0]} to {reach[1]} px across, {reach[2]} to {reach[3]} px up and down\n", encoding="utf8")
    print((d / "checks.txt").read_text(encoding="utf8"), end="")
    print(f"{key}: {len(frames)} frames of {ms} ms; pixels changed frame to frame {min(ch[:-1])} to {max(ch[:-1])}, last to first {ch[-1]}; empty frames {empty or 'none'}")
    return frames


def build_once(key, title, fn, kill=None):
    """A piece that plays once (a level-up, a finisher): the film loops for looking only. Checks: how long it runs,
    when it strikes, and that its last frame leaves nothing drawn."""
    frames, alone, ms = fn()
    d = OUT / key
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("f_*.png"):
        old.unlink()
    for i, a in enumerate(alone):
        Image.fromarray(a).save(d / f"f_{i:02d}.png")
    film(frames, d / "film.png", ms, title)
    sheet(frames, d / "sheet.png", title, z=2)
    left = int((alone[-1][..., 3] > 0).sum())
    total = sum(ms) if isinstance(ms, list) else ms * len(frames)
    txt = f"plays once: {len(alone)} drawn frames, {total} ms on the film with its still beats; pixels still drawn in the last frame: {left}\n"
    if kill is not None:
        txt += f"the blow lands on drawn frame {kill[0]}, {kill[0] * kill[1]} ms after it starts; the monster stands until then and its body lies there after\n"
    else:
        worst, at = cover_check(frames)
        txt += f"cover: at most {worst:.0%} of the wearer's own pixels are drawn over (frame {at})\n"
    (d / "checks.txt").write_text(txt, encoding="utf8")
    print(key + ": " + txt, end="")
    return frames
