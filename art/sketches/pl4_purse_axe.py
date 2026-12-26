#!/usr/bin/env python3
"""PL4, Ironpurse, the four standing views again (Jay, 2026-12-26: "the shovel ... turn it into a battle axe ... is not
in any hand. it needs to be decided if its one handed or two. also the strong box needs to be secured in the same
position across all 4 drawings."). The lead decided: two-handed.

So: a double-bitted battle axe (two curved blades, far wider than the haft) held across the body with both fists
closed round the haft, facing east, south and west; facing north his body hides the hands and the axe head shows
past his shoulder. The strongbox is one object: the same size, square on the upper back between the shoulders, the
same tilt to his spine in every view, held by two straps. Standing views only; the walk follows Jay's yes.
The base (Tibia look 129) is read from the local client files when this runs; nothing made from it is committed.

  python art/sketches/pl4_purse_axe.py      # -> .local/review/pl4/purse_axe/
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "workbench"))
from pl4_cousins_finish import LINE, font  # noqa: E402
from pl4_drowned_east import tone, cell  # noqa: E402
import pl4_humans_walk as P  # noqa: E402

OUT = ROOT / ".local" / "review" / "pl4" / "purse_axe"
SKIN = [(150, 100, 76), (206, 150, 112), (236, 190, 150)]
S2 = 0.7071
# per view: the box's centre, whether it is in front of the body, the haft from butt to head, the two fists along it
# (0 = butt, 1 = head), and whether the axe is in front of the body
VIEWS = {
    "E": dict(box=(37.5, 44.5), box_front=True, butt=(37, 57), head=(56, 37), fists=(0.3, 0.62), axe_front=True),
    "S": dict(box=(47.5, 37.0), box_front=False, butt=(57, 45), head=(37, 54), fists=(0.3, 0.62), axe_front=True),
    "W": dict(box=(53.5, 44.5), box_front=True, butt=(57, 47), head=(34, 51), fists=(0.3, 0.62), axe_front=True),
    "N": dict(box=(46.5, 44.5), box_front=True, butt=(50, 54), head=(29, 48), fists=(), axe_front=False),
}


def stamp(a, mask, colour, front=True, body=None):
    """Lay one part: in front it covers what is there and gets a dark line all round; behind it shows only where the
    figure is not."""
    had = a[..., 3] > 0
    put = mask if front else mask & ~had
    if body is not None:
        put = put & ~body
    for y, x in zip(*np.nonzero(put)):
        a[y, x] = (*colour(x, y), 255)
    pd = np.pad(put, 1)
    ring = (pd[:-2, 1:-1] | pd[2:, 1:-1] | pd[1:-1, :-2] | pd[1:-1, 2:]) & ~put
    if not front:
        ring &= ~had
    if body is not None:
        ring &= ~body
    a[ring] = (*LINE, 255)
    return put


def grid():
    return np.mgrid[0:64, 0:64][1] + .5, np.mgrid[0:64, 0:64][0] + .5


def purse(view, step=0):
    """step 0 is the approved standing view; steps 1 to 8 are the walk: the box and the axe ride on his body, moved
    by how far the body has moved in that step, so neither slides on him."""
    V = VIEWS[view]
    w = P.base(129, view, step)
    ox, oy = P.body_off(129, view, step, w)
    P.POS["purse", view, step] = (ox, oy)
    a = w.copy()
    kind, lum = P.read(w)
    P.paint(a, kind, lum, {"cloth": (P.MAROON, 0, 4), "hair": (P.HAIRD, 0, 3), "leath": (P.LEATH, 0, 3), "metal": (P.IRON, 0, 3)},
            ("purse_axe", view), step)
    X, Y = grid()
    head_px = (a[..., 3] > 0) & np.isin(kind, ("hair", "skin")) & (Y < 46 + oy)     # his head stays in front of the box
    # the strongbox: 9 across the spine, 8 along it, the spine running from upper left to lower right in every view
    cx, cy = V["box"][0] + ox, V["box"][1] + oy
    t = ((X - cx) * S2 - (Y - cy) * S2)                                        # across the spine
    u = ((X - cx) * S2 + (Y - cy) * S2)                                        # along it
    box = (abs(t) <= 4.6) & (abs(u) <= 4.1)

    def box_col(x, y):
        tt, uu = ((x + .5 - cx) - (y + .5 - cy)) * S2, ((x + .5 - cx) + (y + .5 - cy)) * S2
        if abs(abs(tt) - 2.6) < 0.75 or abs(uu) > 3.3:
            return tone(P.IRON, 0.8 - (uu + 4) * 0.07, 2, 5)                   # iron bands and edges
        return tone(P.WOOD, 0.85 - (uu + 4) * 0.09, 1, 3)
    stamp(a, box, box_col, V["box_front"], head_px if V["box_front"] and view != "N" else None)
    if V["box_front"]:
        a[int(cy), int(cx)] = (240, 200, 90, 255)                              # its lock
    # two straps from the box round his chest
    if view in "ESW":
        body = (a[..., 3] > 0) & np.isin(kind, ("cloth", "leath")) & ~box
        for off in (-2.0, 2.0):
            line = (abs(((X - cx) * S2 + (Y - cy) * S2) - off) < 0.75) & body & (abs(t) < 14)
            a[line, :3] = P.WOOD[3]
    # the axe
    (bx, by), (hx, hy) = V["butt"], V["head"]
    bx, by, hx, hy = bx + ox, by + oy, hx + ox, hy + oy
    L = ((hx - bx) ** 2 + (hy - by) ** 2) ** 0.5
    dx, dy = (hx - bx) / L, (hy - by) / L
    s = (X - bx) * dx + (Y - by) * dy                                          # along the haft from the butt
    q = -(X - bx) * dy + (Y - by) * dx                                         # across it
    haft = (abs(q) <= 1.05) & (s >= 0) & (s <= L + 1)
    blade = (s >= L - 5.2) & (s <= L + 3.2) & (abs(q) > 1.0) & (abs(q) <= 6.2) & \
            (((s - (L - 1)) / 4.6) ** 2 + ((abs(q) - 7.6) / 6.6) ** 2 <= 1.0)   # two crescents, one each side
    front = V["axe_front"]
    stamp(a, haft, lambda x, y: P.WOOD[3] if (-(x + .5 - bx) * dy + (y + .5 - by) * dx) < 0 else P.WOOD[1], front)
    stamp(a, blade, lambda x, y: tone(P.IRON, 0.25 + abs(-(x + .5 - bx) * dy + (y + .5 - by) * dx) / 7.0, 1, 5), front)
    for f in V["fists"]:                                                       # both fists closed round the haft
        fx, fy = bx + dx * L * f, by + dy * L * f
        fist = ((X - fx) ** 2 + (Y - fy) ** 2) <= 2.1 ** 2
        stamp(a, fist, lambda x, y: SKIN[2] if (y + .5 - fy) < -0.4 else (SKIN[1] if (y + .5 - fy) < 1.0 else SKIN[0]))
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "frames").mkdir(exist_ok=True)
    fr = {v: purse(v) for v in "ESWN"}
    for v, f in fr.items():
        Image.fromarray(f).save(OUT / "frames" / f"{v}_0.png")
    names = {"E": "facing east", "S": "facing south", "W": "facing west", "N": "facing north"}
    im = Image.new("RGBA", (4 * 270 + 30, 440), (50, 50, 54, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 8), "Ironpurse: two-handed battle axe, the strongbox fixed on his back", fill="white", font=font(19))
    d.text((16, 40), "GAME SIZE", fill="white", font=font(12))
    for j, v in enumerate("ESWN"):
        im.alpha_composite(cell(fr[v], 1), (16 + j * 70, 58))
        d.text((16 + j * 270, 134), names[v], fill="white", font=font(12))
        im.alpha_composite(cell(fr[v], 6).crop((20 * 6, 22 * 6, 64 * 6, 64 * 6)), (16 + j * 270, 152))
    im.convert("RGB").save(OUT / "views.png")
    print(OUT / "views.png")


def walk():
    out = ROOT / ".local" / "review" / "pl4" / "purse_axe_walk"
    fr = P.publish("Ironpurse with the battle axe", purse, out)
    old = np.array(Image.open(OUT / "frames" / "E_0.png").convert("RGBA"))
    print("east standing vs the approved picture: %d of 4096 pixels differ" % int((old != fr["E", 0]).any(2).sum()))
    z = Image.new("RGB", (9 * 192, 4 * 160), (128, 128, 128))
    for r_, v in enumerate("NESW"):
        for i in range(9):
            c = Image.new("RGBA", (64, 64), (128, 128, 128, 255))
            c.alpha_composite(Image.fromarray(fr[v, i]))
            z.paste(c.crop((16, 20, 64, 60)).resize((192, 160), Image.NEAREST).convert("RGB"), (i * 192, r_ * 160))
    z.save(out / "zoom.png")
    print(out)


if __name__ == "__main__":
    walk() if sys.argv[1:] == ["walk"] else main()
