#!/usr/bin/env python3
"""HL9: Jay's five picks (2026-12-23: Aurochs A, Wether A, Wyrmling A, Sunscale B, Slinger A), one standing east frame
each, on one sheet for the lead. The four creatures are their picked sketches (art/sketches/hl9_pix.py) with the far
feet stood beside the near ones; the Slinger is redrawn on a person's own parts (the sketch stood on the watchguard
mannequin, which reads as a slab at this size). Every frame goes through the tidy pass (lone pixels off, shut-in
specks closed, larger openings listed).

  python art/sketches/hl9_finish.py          # frames and sheet -> .local/review/hl9/finish/ (local: Tibia beside them)
  python art/sketches/hl9_finish.py --check  # the construction study of each against its Tibia look (east lines)
"""
from __future__ import annotations

import contextlib
import functools
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import hl9_pix as X  # noqa: E402
from hl9_fable import BONE, IRON, WOOD, BRONZE, LEATHER, SKIN, RED  # noqa: E402
from hl9_hornguard import Man, DARK, _line  # noqa: E402
from pixkit import Pix  # noqa: E402
from pl4_finish import tidy  # noqa: E402

OUT = ROOT / ".local" / "review" / "hl9" / "finish"


def slinger():
    """Slinger A, the javelin-man: three javelins slung on his back with their points up past the head, a round
    bronze buckler on the far arm, one javelin raised to throw; a leather cap with small horns, a bare face, a red
    tunic with a bone sash."""
    m = Man("E")
    p = m.p
    for k, c in enumerate((-9.4, -7.6, -5.8)):                                         # the bundle on his back
        m.part(f"jav{k}", Pix.m_tube(m.A((15, c), (38 + k, c - 0.6 - k * 0.5)), (1.3, 1.3)), WOOD, lo=3, hi=6, r=1)
        m.part(f"tip{k}", Pix.m_tube(m.A((38 + k, c - 0.6 - k * 0.5), (42.4 + k, c - 0.8 - k * 0.6)), (2.0, 0.6)), IRON, lo=4, hi=7, r=1)
    hx, hy = m.P(36.4, -8.6)                                                          # the javelin raised to throw
    m.part("spear", Pix.m_tube([(hx - 9, hy + 2.6), (hx + 18, hy - 5)], (1.4, 1.4)), WOOD, lo=3, hi=6.4, r=1)
    m.part("spear_tip", Pix.m_tube([(hx + 18, hy - 5), (hx + 23, hy - 6.4)], (2.4, 0.6)), IRON, lo=4, hi=7, r=1)
    bx, by = m.P(20.6, 6.2)                                                           # the buckler on the far arm
    m.part("buckler", Pix.m_ell(bx, by, 4.4, 4.4), BRONZE, lo=2, hi=7, r=2)
    m.part("boss", Pix.m_ell(bx + 0.4, by - 0.2, 1.5, 1.5), IRON, lo=4, hi=7, r=1)
    m.part("leg_far", Pix.m_tube(m.A((13, 2.4), (8, 3.0), (4.4, 3.2)), (4.0, 3.2)), LEATHER, lo=0.5, hi=3.8, r=1)
    m.part("boot_far", Pix.m_tube(m.A((3.8, 2.8), (3.2, 6.4)), (3.6, 3.0)), DARK, lo=2, hi=5, r=1)
    m.part("leg_near", Pix.m_tube(m.A((13, -2.2), (7, -2.6), (2.6, -2.6)), (4.4, 3.4)), LEATHER, lo=1, hi=5.4, r=1)
    m.part("boot_near", Pix.m_tube(m.A((1.8, -3.0), (0.8, 0.8)), (3.8, 3.2)), DARK, lo=2, hi=6, r=1)
    m.part("torso", Pix.m_tube(m.A((13, 0), (20, 0.2), (26.6, 0)), (8.4, 9.4)), RED, lo=1, hi=5.6, r=2)
    m.part("shoulders", Pix.m_tube(m.A((27, -4), (27.4, 4)), (4.6, 4.2)), RED, lo=2, hi=6.4, r=2)
    tid = p.names["torso"], p.names["shoulders"]
    for off in (0, 1):                                                                # the bone sash, two pixels wide
        for q in _line(m.A((27 + off, -3.6), (15 + off, 3.6))):
            if p.owner[q[1], q[0]] in tid:
                p.set([q], BONE, 6 - off)
    for q in _line(m.A((15.4, -4), (15.4, 4))):                                       # the belt
        if p.owner[q[1], q[0]] == tid[0]:
            p.set([q], LEATHER, 2)
    m.part("arm_near", Pix.m_tube(m.A((26.4, -5.6), (31, -9), (36.4, -8.6)), (3.6, 3.0)), RED, lo=1.6, hi=6, r=1)
    m.part("hand_near", Pix.m_ell(hx, hy, 1.6, 1.6), SKIN, lo=3, hi=6.4, r=1)
    x, y = m.P(33.2, 0.3)
    for i, (rx, ry, s) in enumerate(((x - 3.2, y - 1.0, -1), (x + 2.2, y - 3.8, 1))):       # the cap's small horns
        m.part(f"horn{i}", Pix.m_tube([(rx, ry), (rx + s * 3.6, ry - 1.4), (rx + s * 4.6, ry - 5.6)], (2.4, 0.8)), BONE, lo=3, hi=7, r=1)
    m.part("cap", Pix.m_ell(x, y, 5.2, 5.2), LEATHER, lo=1.6, hi=6.4, r=2)
    fx, fy = m.P(31.6, 2.6)
    m.part("face", Pix.m_ell(fx, fy, 2.8, 3.0), SKIN, lo=3, hi=6.6, r=1, sep=None)
    ex, ey = (round(v) for v in m.P(32.6, 3.4))
    p.set([(ex, ey)], DARK, 0)
    for q in _line(m.A((35.6, -1.6), (34.6, 4.4))):                                   # the cap's brow band
        if p.owner[q[1], q[0]] == p.names["cap"]:
            p.set([q], LEATHER, 1)
    return p


PICKS = [("crowned_aurochs", "Crowned Aurochs (A)", lambda: X.aurochs(), 199, "horn_brute"),
         ("fell_wether", "Fell Wether (A)", lambda: X.wether(), 14, "grazer"),
         ("mesa_wyrmling", "Mesa Wyrmling (A)", lambda: X.wyrmling(), 271, None),
         ("sunscale", "Sunscale (B)", lambda: X.sunscale(None, disc=11, wings="raised"), 239, None),
         ("hornguard_slinger", "Hornguard Slinger (A)", slinger, 129, "ranger")]
KEEP_SPURS = ("mesa_wyrmling", "sunscale")           # claws and frill points are single pixels on purpose


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, title, fn, _lid, _ours in PICKS:
        p = fn()
        img = np.array(p.render("E"))
        img, note = tidy(img, keep_spurs=key in KEEP_SPURS)
        ys, xs = np.nonzero(img[..., 3])                    # one clear pixel on every side where there is room
        dx = (1 - xs.min() if xs.min() < 1 else 0) or (62 - xs.max() if xs.max() > 62 else 0)
        dy = (1 - ys.min() if ys.min() < 1 else 0) or (62 - ys.max() if ys.max() > 62 else 0)
        img = np.roll(img, (dy, dx), (0, 1))
        ys, xs = np.nonzero(img[..., 3])
        edge = bool(xs.min() < 1 or xs.max() > 62 or ys.min() < 1 or ys.max() > 62)
        Image.fromarray(img).save(OUT / f"{key}_E.png")
        ys, xs = np.nonzero(img[..., 3])
        print(f"{key}: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}; touches the canvas edge: {edge}; {note}")


def sheet():
    import construct as C
    try:
        fnt, small = ImageFont.truetype("arial.ttf", 15), ImageFont.truetype("arial.ttf", 11)
    except OSError:
        fnt = small = ImageFont.load_default()
    Z, CW, CH = 5, 64 * 5 + 280, 64 * 5 + 44
    sh = Image.new("RGBA", (3 * CW + 20, 2 * CH + 40), (150, 150, 150, 255))
    d = ImageDraw.Draw(sh)
    d.text((10, 6), "HL9: Jay's five picks, standing east frame only (5x and game size), beside the Tibia look each wears "
           "today and our approved figure", fill=(0, 0, 0), font=fnt)
    for i, (key, title, _fn, lid, ours) in enumerate(PICKS):
        x, y = 10 + (i % 3) * CW, 34 + (i // 3) * CH
        im = Image.open(OUT / f"{key}_E.png").convert("RGBA")
        d.text((x, y), title, fill=(0, 0, 0), font=fnt)
        sh.alpha_composite(im.resize((64 * Z, 64 * Z), Image.Resampling.NEAREST), (x, y + 20))
        rx = x + 64 * Z + 6
        d.text((rx, y + 22), "game size", fill=(40, 40, 40), font=small)
        sh.alpha_composite(im, (rx, y + 34))
        yy = y + 104
        try:
            fr = Image.fromarray(C.tibia_look(lid).frames["E"][0])
            d.text((rx, yy), f"today: Tibia {lid}", fill=(40, 40, 40), font=small)
            sh.alpha_composite(fr.resize((fr.width * 2, fr.height * 2), Image.Resampling.NEAREST), (rx, yy + 12))
            rx += 134
        except Exception as e:
            print("no Tibia reference:", e)
        if ours:
            o = Image.open(ROOT / "art" / "output" / ours / "frames" / "E_0.png").convert("RGBA")
            d.text((rx, yy), f"ours: {ours}", fill=(40, 40, 40), font=small)
            sh.alpha_composite(o.resize((128, 128), Image.Resampling.NEAREST), (rx, yy + 12))
    sh.convert("RGB").save(OUT / "hl9_five_standing_east.png")
    print("wrote", OUT / "hl9_five_standing_east.png")


def check():
    """The construction study on the single east frame (the other directions are filled with it: read EAST lines)."""
    import construct as C
    looks = OUT / "looks"
    C.ours_look = functools.partial(C.ours_look, root=looks)
    (OUT / "checks").mkdir(parents=True, exist_ok=True)
    for key, _title, _fn, lid, _ours in PICKS:
        dd = looks / "art" / "output" / f"hl9_{key}" / "frames"
        dd.mkdir(parents=True, exist_ok=True)
        im = Image.open(OUT / f"{key}_E.png")
        for v in "ESWN":
            im.save(dd / f"{v}_0.png")
        (dd.parent / "meta.json").write_text('{"shift": [0, 0]}', encoding="utf-8")
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                C.main(["compare", f"ours:hl9_{key}", f"tibia:{lid}"])
        except SystemExit:
            pass
        except Exception as e:
            buf.write(f"\n(tool error: {type(e).__name__}: {e})\n")
        (OUT / "checks" / f"{key}.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"===== {key} (against Tibia {lid})")
        for ln in buf.getvalue().splitlines():
            if "facing E" in ln:
                print(ln[:220])


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        build()
        sheet()
