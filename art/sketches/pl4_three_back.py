#!/usr/bin/env python3
"""PL4, three cousins Jay sent back for new key frames (2026-12-24; his words are in art/JAY_SAID.md):
the Vault Rat as a giant rat, the Pen Rat on all fours in a fighting stance, the Grey Foreman with one plain tool.

  python art/sketches/pl4_three_back.py [--check]     # frames and sheets -> .local/review/pl4/three_back/

The two rats are new drawings, pixel by pixel (the letter grids below), built the way Tibia's rat is built: a humped
body, an ear, a pointed snout, a long tail, the south view the east turned about the diagonal. The Foreman stands on
our own approved granite warden frames with his lamp helmet, and carries a pickaxe. Our own drawing only.
Each sheet shows game size first and large, as Jay asked ("could i see this again game sized?").
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from pl4_cousins_finish import (FIST, FISTP, IRONR, LAMP, LAMPP, PEN, RUSTR, SOOT, WOODR, base, blank, dust, edge,  # noqa: E402
                                font, patch, retone, spike, turned, veins)

OUT = ROOT / ".local" / "review" / "pl4" / "three_back"

# ---- the giant Vault Rat: soot grey, a heavy shoulder, a scarred muzzle, a long tail (40 x 17, east) -----------------
VP = dict(SOOT, s=(226, 168, 170), E=(255, 96, 64), f=SOOT["P"], F=SOOT["q"], c=(232, 226, 214))
VAULT_E = [
    "............................oo..........",
    ".....................ooooo.oPqo.........",
    "................ooooo56665ooPpqo........",
    "..............oo445566666554oPpooo......",
    "............oo34455666666655442o4555oo..",
    "...........o3344256656666554422445566s5o",
    "..........o233425565666655544224eE556s66",
    ".........o223324555566655554422345556s5P",
    ".........o2233245555655555444223455s665o",
    "..ooo....o22332445555555444432234566ooo.",
    ".oTTTo...o1223324445555444433223ooocc...",
    "oTtooTo..o122332444444443332221o34oo....",
    "oTo..oTo.o112232334443333222211oo.......",
    "oTo...oTooTo12223333333322211ffo........",
    ".oTo...oTTto1ff22222t2222fff1oo.........",
    "..oo....ooo.offFo..ottoofffFFo..........",
    ".............oooo...ooo..ooooo..........",
]

# ---- the Pen Rat on all fours: hunched, jaws open, the yard coat, straw, a chewed ear (32 x 15, east) ---------------
PP = dict(PEN, E=(255, 80, 48), m=(120, 28, 30), f=PEN["P"], F=PEN["q"])
PEN_E = [                                                        # 38 x 14 with its tail: hunched, the head low, jaws open
    "...................oooo...............",
    "................ooo5665oo...oo........",
    "..............oo45s66665oo.oPPo.......",
    "............oo4456666s6554ooPpPo......",
    "...........o344566666665543oPpoooo....",
    "..........o23445s666666554432o55665o..",
    "..........o2344556666555544321E55666o.",
    ".........o223445555s55554443225556665P",
    ".........o22334455555544443322owwwwoo.",
    "ooooo....o1223344444443333222ommmo....",
    "oTTTToooo.o122333333332ff211o4wwo.....",
    ".ooTTTTTTooo1ff2222tt2offfoooo........",
    "....oooooTt.oFfo.otto.oFFo............",
    ".........oo..oo...oo...oo.............",
]


def fur(a, pal, lo="2", hi="6"):
    """Tight fur: short strokes running down and back across the coat, each one tone step darker than the fur it
    crosses (a step lighter along the top of the back), staggered row by row so they never line up into grain."""
    ramp = [tuple(pal[str(i)]) for i in range(int(lo) - 1, int(hi) + 1)]
    idx = {c: i for i, c in enumerate(ramp)}
    src = a.copy()
    for y in range(64):
        for x in range(64):
            if (x + 3 * y) % 7 or (y % 2 and x % 2):
                continue
            for k in range(2):
                xx, yy = x - k, y + k
                if not (0 <= xx < 64 and yy < 64) or not src[yy, xx, 3]:
                    continue
                c = tuple(int(v) for v in src[yy, xx, :3])
                if c in idx and idx[c] >= 2:
                    up = yy > 0 and src[yy - 2, xx, 3] and tuple(int(v) for v in src[yy - 2, xx, :3]) not in idx
                    a[yy, xx, :3] = ramp[min(len(ramp) - 1, idx[c] + 1) if up else idx[c] - 1]
    return a


def rat(rows, pal, x0, y0):
    a = blank()
    rows = [r.replace(" ", "1") for r in rows]
    w = max(len(r) for r in rows)
    patch(a, x0, y0, [r.ljust(w, ".") for r in rows], pal)
    a = edge(fur(a, pal))
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    for n, ys, xs in C.components(a[..., 3] == 0, eight=False):          # a speck of air shut in (a tail's curl): closed
        if n <= 3:
            a[ys, xs] = (18, 12, 12, 255)
    return a


def vault_rat(view):
    e = rat(VAULT_E, VP, 22, 44)
    return e if view == "E" else turned(e)


def pen_rat(view):
    e = rat(PEN_E, PP, 25, 48)
    return e if view == "E" else turned(e)


# ---- the Grey Foreman: the lamp helmet kept, the maul and its chain gone, a pickaxe --------------------------------
PICK = (IRONR[4], IRONR[3], IRONR[1])


def haft(a, p0, p1):
    spike(a, [p0, p1], 4.2, 4.2, ((18, 12, 12),) * 3)
    spike(a, [p0, p1], 2.2, 2.2, (WOODR[2], WOODR[1], WOODR[0]))


def pick_head(a, eye, tip1, tip2, bend):
    """The iron head: two tapering arms from the eye of the haft, each curving through its bend point to a point."""
    layer = blank()
    spike(layer, [eye, bend[0], tip1], 4.0, 1.4, PICK)
    spike(layer, [eye, bend[1], tip2], 4.0, 1.4, PICK)
    patch(layer, eye[0] - 1, eye[1] - 1, ["iIi", "IiI", "iIi"], {"I": IRONR[2], "i": IRONR[4]})
    edge(layer)
    m = layer[..., 3] > 0
    a[m] = layer[m]


def grey_foreman(view):
    hb = (22, 26, 36, 36) if view == "E" else (26, 26, 37, 41)
    a = retone(base("granite_warden", view), [
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4 and hb[0] <= x < hb[2] and hb[1] <= y < hb[3], IRONR, 1, 4),
        (lambda x, y, c, h: 28 <= h[0] <= 62 and h[1] > 0.4, RUSTR, 1, 4)], keep_dark=0)
    if view == "E":
        dust(a, (37, 26, 54, 34))
        veins(a, [[(44, 42), (46, 45), (45, 48)], [(52, 50), (54, 54), (53, 58)], [(57, 56), (58, 60)]])
        haft(a, (16, 48), (37, 55))                                                # held out on his free side, as in the south
        pick_head(a, (15, 47), (19, 38), (11, 56), ((16, 42), (12, 51)))
        patch(a, 32, 51, FIST, FISTP)
        patch(a, 24, 48, FIST, FISTP)
        patch(a, 23, 31, LAMP, LAMPP)
    else:
        dust(a, (36, 32, 52, 38))
        veins(a, [[(40, 45), (43, 47), (42, 50)], [(50, 52), (53, 55)], [(56, 56), (58, 59)]])
        for y in range(28, 44):                                                    # the old mace's head goes; its haft stays
            for x in range(6, 22 - max(0, (y - 34))):
                a[y, x] = 0
        haft(a, (15, 37), (34, 47))
        pick_head(a, (14, 36), (19, 27), (9, 45), ((15, 31), (10, 40)))
        patch(a, 31, 44, FIST, FISTP)
        patch(a, 23, 39, FIST, FISTP)
        patch(a, 25, 31, LAMP, LAMPP)
    return edge(a)


FIGS = {"vault_rat": ("The Vault Rat, as a giant rat", "our rat (the look worn today)", "rat", vault_rat),
        "pen_rat": ("The Pen Rat, on all fours", "our rat (the look worn today)", "rat", pen_rat),
        "grey_foreman": ("The Grey Foreman, with a pickaxe", "our granite warden (the look worn today)", "granite_warden", grey_foreman)}


def on_grey(f, z):
    bg = Image.new("RGBA", (64, 64), (150, 150, 150, 255))
    bg.alpha_composite(Image.fromarray(f))
    return bg.resize((64 * z, 64 * z), Image.NEAREST)


def sheet(name, e, s):
    title, old_name, wears, _ = FIGS[name]
    old = [base(wears, v) for v in "ES"]
    im = Image.new("RGBA", (980, 560), (150, 150, 150, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), f"PL4: {title}", fill=(0, 0, 0), font=font(18))
    d.text((16, 40), "GAME SIZE: new (east, south)", fill=(0, 0, 0), font=font(14))
    d.text((330, 40), "game size: the look worn today", fill=(0, 0, 0), font=font(14))
    for k, f in enumerate((e, s)):
        im.alpha_composite(on_grey(f, 1), (40 + k * 110, 70))
        im.alpha_composite(on_grey(old[k], 1), (350 + k * 110, 70))
    d.text((640, 40), "twice game size: new", fill=(0, 0, 0), font=font(14))
    for k, f in enumerate((e, s)):
        im.alpha_composite(on_grey(f, 2), (650 + k * 150, 62))
    d.line([(10, 210), (970, 210)], fill=(110, 110, 110))
    d.text((16, 220), "enlarged four times: new (east, south)", fill=(0, 0, 0), font=font(13))
    d.text((560, 220), "enlarged: the look worn today", fill=(0, 0, 0), font=font(13))
    for k, f in enumerate((e, s)):
        im.alpha_composite(on_grey(f, 4), (16 + k * 262, 244))
        im.alpha_composite(on_grey(old[k], 3), (560 + k * 200, 244))
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(OUT / f"{name}_game_size_first.png")
    print(f"wrote {OUT / (name + '_game_size_first.png')}")


def check(built):
    import contextlib
    import functools
    import io
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import construct as C
    for n, (e, s) in built.items():
        d = OUT / "looks" / "art" / "output" / f"{n}_new" / "frames"
        d.mkdir(parents=True, exist_ok=True)
        for v, w, f in (("E", "W", e), ("S", "N", s)):                # only east and south are drawn: read those lines
            Image.fromarray(f).save(d / f"{v}_0.png")
            Image.fromarray(f).save(d / f"{w}_0.png")
    C.ours_look = functools.partial(C.ours_look, root=OUT / "looks")
    (OUT / "checks").mkdir(exist_ok=True)
    for n in built:
        if "rat" not in n:
            continue
        for kind, args in (("compare", ["compare", f"ours:{n}_new", "tibia:21", "tibia:56"]),
                           ("legs", ["legs", f"ours:{n}_new", "tibia:21", "tibia:56"]),
                           ("angle", ["angle", f"ours:{n}_new", "tibia:21"])):
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    C.main(args)
            except SystemExit as x:
                buf.write(f"\n(exit {x.code})\n")
            except Exception as x:
                buf.write(f"\nCOULD NOT RUN: {type(x).__name__}: {x}\n")
            (OUT / "checks" / f"{n}_{kind}.txt").write_text(buf.getvalue(), encoding="utf-8")
            print(f"--- {n} {kind}: {len(buf.getvalue())} characters")


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    built = {}
    for n, (_, _, _, fn) in FIGS.items():
        e, s = fn("E"), fn("S")
        built[n] = (e, s)
        for v, f in (("E", e), ("S", s)):
            Image.fromarray(f).save(OUT / "frames" / f"{n}_{v}.png")
        sheet(n, e, s)
    if "--check" in sys.argv:
        check(built)


if __name__ == "__main__":
    main()
