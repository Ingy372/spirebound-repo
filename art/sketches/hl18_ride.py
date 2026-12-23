#!/usr/bin/env python3
"""HL18, second step (nothing installed): the four robed riders' riding frames in all four directions, built on the
upright seated east frame the lead passed (hl18_seated.upright).

  python art/sketches/hl18_ride.py            # frames -> .local/review/hl18/ride/<name>/<dir>_<0..8>.png, a sheet,
                                              # and the mount stage for each rider (pictures local: Tibia beside ours)

East: the passed frame, riding the pony's back up and down per walk frame (as art/studio/vanguard_ride/ride.py does).
West: the same recipe on the outfit's own approved west standing frame: head to belt kept pixel for pixel, its rows
below the chin stepped so the back stands up, set on the east lap mirrored (the thigh forward along the saddle, the
robe falling from the knee, the boot under it). South and north are east and west turned about the diagonal, as
Tibia's riding outfits and our other riders are built.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import hl18_seated as H  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl18"
NAMES = ("arcanist", "arcanist_m", "mystic", "mystic_m")
AX = 72                                # east column x lies at west column AX - x (the lap over the saddle cloth's front edge, as facing east)
LAP_DY = 2                             # the pony's back stands two rows lower under the saddle facing west
CUT_W = 97                             # the west standing frame is kept down to the belt: pixels with x + y <= CUT_W
SHEAR_FROM_W, SHEAR_W = 40, 0.8        # below the chin each row steps back: facing west the standing figure leans
MOVE_W = (0, -12)                      # forward over the neck, so it is stood up further than the east one


def _ride():
    spec = importlib.util.spec_from_file_location("ride", ROOT / "art" / "studio" / "vanguard_ride" / "ride.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def west(name):
    s = np.array(Image.open(H.OUT / name / "frames" / "W_0.png").convert("RGBA"))
    a = np.zeros_like(s)
    for y in range(64):
        k = -round(max(0, y - SHEAR_FROM_W) * SHEAR_W)
        for x in range(64):
            if s[y, x, 3] and x + y <= CUT_W:
                X, Y = x + k + MOVE_W[0], y + MOVE_W[1]
                if 0 <= X < 64 and 0 <= Y < 64:
                    a[Y, X] = s[y, x]
    pal = {**H.PALS[name.replace("_m", "")], **H.BOOT, "K": H.K}
    for y, (xs, row) in H.LAP.items():
        for i, ch in enumerate(row):
            a[y + LAP_DY, AX - (xs + i)] = (*pal[ch], 255)
    return a


def frames(name, R):
    e, w = np.array(H.upright(name)), west(name)
    out = {}
    for d, f in (("E", e), ("W", w)):
        bob = R.back_bob(d)
        out[d] = [R.moved(f, 0, bob[k])[0] for k in range(9)]
    out["S"] = [np.ascontiguousarray(f.transpose(1, 0, 2)) for f in out["E"]]
    out["N"] = [np.ascontiguousarray(f.transpose(1, 0, 2)) for f in out["W"]]
    return out


def sheet(allf):
    Z = 5
    im = Image.new("RGBA", (4 * (64 * Z + 8) + 8, len(allf) * (64 * Z + 22) + 8), (150, 150, 150, 255))
    d_ = ImageDraw.Draw(im)
    for j, (name, fr) in enumerate(allf.items()):
        for i, d in enumerate("SENW"):
            c = Image.new("RGBA", (64, 64))
            c.alpha_composite(Image.open(H.OUT / "fell_pony_c" / "frames" / f"{d}_0.png").convert("RGBA"))
            c.alpha_composite(Image.fromarray(fr[d][0]))
            x, y = 8 + i * (64 * Z + 8), 6 + j * (64 * Z + 22)
            d_.text((x, y), f"{name}, facing {dict(S='south', E='east', N='north', W='west')[d]}" + (" (passed)" if d == "E" else ""), fill=(0, 0, 0))
            im.alpha_composite(c.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, y + 14))
    im.convert("RGB").save(OUT / "riders_four_views.png")
    print(OUT / "riders_four_views.png")


def stage_for(name, fr):
    import construct as C
    import stage as S
    real = S.load_rider

    def load(spec):
        if spec == f"ours:{name}":
            return S.Rider(f"{name} (HL18 seated proposal)", fr, C.load_look(spec).shift)
        return real(spec)
    S.load_rider = load
    try:
        for p in S.run("ours:fell_pony_c", f"ours:{name}", "tibia:435", "tibia:138", ("grass",), (2, 4), None, OUT / "stage" / name):
            print("wrote", p)
        S.load_rider = real
        old = real(f"ours:{name}")
        lines = S.seat_lines([(f"{name} seated (proposal)", C.load_look("ours:fell_pony_c"), S.Rider(name, fr, old.shift), C.load_look("ours:fell_pony_c").shift),
                              (f"{name} as installed", C.load_look("ours:fell_pony_c"), old, C.load_look("ours:fell_pony_c").shift)])
        (OUT / "stage" / name / "seat.txt").write_text("\n".join(lines), encoding="utf-8")
    finally:
        S.load_rider = real


def main():
    R = _ride()
    allf = {}
    for name in NAMES:
        allf[name] = frames(name, R)
        d = OUT / "ride" / name
        d.mkdir(parents=True, exist_ok=True)
        for k_, fs in allf[name].items():
            for k, f in enumerate(fs):
                Image.fromarray(f).save(d / f"{k_}_{k}.png")
    sheet(allf)
    if "--stage" in sys.argv:
        for name in NAMES:
            stage_for(name, allf[name])


if __name__ == "__main__":
    main()
