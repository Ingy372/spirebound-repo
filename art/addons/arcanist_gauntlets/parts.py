"""Which body part each pixel of a class-outfit frame is, read from the render's id pass of the look wearing its first
addon (art/output/<base>_a1/passes, on this PC only) and lined up with the finished frame. Used by draw.py to follow
the arms through the walk; nothing here draws."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2]
OUT = ART / "output"


def _lin(a):
    a = a.astype(np.float64) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def dressed(base, key, a1=True):
    im = Image.open(OUT / base / "frames" / f"{key}.png").convert("RGBA")
    if a1:
        im.alpha_composite(Image.open(OUT / f"{base}_a1" / "overlay" / f"{key}.png").convert("RGBA"))
    return np.array(im)


def parts(base, key, _c={}):
    """64x64 array of part names ('' where the pass has nothing), lined up with the frame of base + addon 1."""
    if (base, key) in _c:
        return _c[base, key]
    name = f"{base}_a1"
    meta = json.loads((OUT / name / "meta.json").read_text(encoding="utf-8"))
    names = meta["parts"]
    idp = np.array(Image.open(OUT / name / "passes" / f"{key}_id.png").convert("RGBA"))
    ids = np.rint(_lin(idp[..., 0]) * 255 / 8).astype(int)
    ids[idp[..., 3] <= 127] = 0
    s = int(meta.get("supersample", 4))
    h, w = ids.shape[0] // s, ids.shape[1] // s
    b = ids[:h * s, :w * s].reshape(h, s, w, s).swapaxes(1, 2).reshape(h, w, s * s)
    cnt = np.stack([(b == k).sum(-1) for k in range(len(names))], -1)
    cnt[..., 0] = 0
    small = cnt.argmax(-1)
    small[cnt.max(-1) == 0] = 0
    frame = dressed(base, key)[..., 3] > 0
    fy, fx = np.nonzero(frame)
    hy, hx = np.nonzero(small > 0)
    best, bo = -1, (0, 0)
    for oy in range(fy.min() - hy.min() - 3, fy.min() - hy.min() + 4):
        for ox in range(fx.min() - hx.min() - 3, fx.min() - hx.min() + 4):
            yy, xx = hy + oy, hx + ox
            ok = (yy >= 0) & (yy < 64) & (xx >= 0) & (xx < 64)
            sc = int(frame[yy[ok], xx[ok]].sum())
            if sc > best:
                best, bo = sc, (oy, ox)
    out = np.full((64, 64), "", object)
    yy, xx = hy + bo[0], hx + bo[1]
    ok = (yy >= 0) & (yy < 64) & (xx >= 0) & (xx < 64)
    out[yy[ok], xx[ok]] = [names[i] for i in small[hy[ok], hx[ok]]]
    out[~frame] = ""
    _c[base, key] = out
    return out


def ember_mask(base, key):
    """The base's own small flame, by its colours."""
    a = np.array(Image.open(OUT / base / "frames" / f"{key}.png").convert("RGBA")).astype(int)
    ramp = json.loads((ART / "pipeline" / "palette.json").read_text(encoding="utf-8"))["ramps"][base]["ember"]
    m = np.zeros((64, 64), bool)
    for c in {tuple(c[:3]) for c in ramp}:
        m |= (a[..., :3] == c).all(-1) & (a[..., 3] > 0)
    return m


if __name__ == "__main__":
    for base in ("arcanist", "arcanist_m"):
        for d in "SENW":
            row = []
            for i in range(9):
                p = parts(base, f"{d}_{i}")
                e = ember_mask(base, f"{d}_{i}")
                agree = int(((p == "ember") & e).sum())
                row.append((int(e.sum()), agree, int((p == "arm_a").sum()), int((p == "hand").sum())))
            print(base, d, "(ember px, of them labelled ember, off-arm px, hand px)", row)
