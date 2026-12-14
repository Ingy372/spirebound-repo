#!/usr/bin/env python3
"""The mount stage: shows a mount with a rider the way the game client draws them, on our real ground, beside a
Tibia mount and rider at the same scale (Jay, 2026-12-08, after the Fell Pony: our mounts must be "on par with
something of this caliber", and any tool that helps dial in accuracy should be built).

  python art/workbench/stage.py show --mount ours:fell_pony [--rider placeholder] [options]
  python art/workbench/stage.py selftest

  --mount LOOK        the mount (a look as art/workbench/construct.py reads them: ours:fell_pony, ours:fell_pony@HEAD,
                      tibia:392, sheet:path.png)
  --rider WHO         none (the mount alone), placeholder (a plain seated stand-in, the default), tibia:128 (a Tibia
                      outfit in its riding pose), or ours:arcanist (one of our outfits; ours have no riding pose yet,
                      so its standing frames are used and the sheet says so)
  --ref-mount LOOK    the Tibia mount shown beside it (default tibia:392, the War Horse); --ref-mount none hides it
  --ref-rider WHO     its rider (default tibia:128, a citizen, in the riding pose)
  --ground LIST       grass, road, dirt, highlands, or several: grass,road,highlands (default)
  --scales LIST       1,2,4 (default)
  --mount-shift X Y   override the mount's displacement (the client's "shift"; see below)
  --out NAME          folder name under .local/review/tools/stage/ (default: the mount's name)

How the client draws a rider (OTClient Redemption, Creature::internalDraw, checked here against Tibia's own War Horse
and citizen): the tile point is moved up-left by the mount's displacement, the mount is drawn there (and its own
draw subtracts its displacement again), then the point is moved back by the outfit's displacement and the outfit is
drawn in its riding pose (pattern z = 1). For a sprite whose bottom-right sits at the tile's bottom-right:
    mount drawn at   tile - 2 x mount shift
    rider drawn at   tile - mount shift
Tibia's mounts have no displacement and its outfits (8, 8), so a Tibia rider is drawn level with its mount and its
riding pose is drawn to sit on the saddle. Our renders carry the shift meta.json implies (0, 0 for placed renders).

Writes, under .local/review/tools/stage/<name>/ (local only: they hold Tibia's sprites beside ours):
  sheet_<ground>_<s>x.png   ours on top, the reference below; rows S E N W; columns stand + every walk frame
  walk_<ground>_<s>x.gif    the walk looping, four directions, ours on top and the reference below
"""
from __future__ import annotations

import argparse
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import construct as C  # noqa: E402

ROOT = C.ROOT
OUT_BASE = C.LOCAL / "review" / "tools" / "stage"
DIRS = "SENW"
TILE = 32
GROUNDS = {"grass": 4526, "road": 870, "dirt": 103, "highlands": 970}     # our map's ground items (tools/mapgen.py ID)
FALLBACK = {"grass": (86, 132, 60), "road": (128, 124, 116), "dirt": (122, 96, 66), "highlands": (150, 140, 84)}
FRAME_MS = 110

# Where a riding pose sits inside its 64 px canvas, per direction (x0, y0, x1, y1): measured once from Tibia's citizen
# (outfit 128, riding pose) for its box only, never its pixels. The placeholder rider is drawn inside these boxes so it
# lands where any rider drawn to Tibia's rules would.
RIDER_BOX = {"S": (26, 15, 56, 43), "E": (15, 26, 43, 56), "N": (22, 24, 54, 48), "W": (24, 22, 48, 54)}


# ================================================================ riders
class Rider:
    def __init__(self, label, frames, shift, note=""):
        self.label, self.frames, self.shift, self.note = label, frames, tuple(shift), note

    def frame(self, d, k, n_mount_walk):
        seq = self.frames[d]
        if k == 0 or len(seq) == 1:
            return seq[0]
        n = len(seq) - 1
        return seq[1 + ((k - 1) * n) // max(n_mount_walk, 1)]


def placeholder_frame(d, size=64):
    """A plain seated stand-in: head, leaning torso, thigh and shin, one flat cool grey with a dark outline. Height runs
    up-left in the game's view, so the head sits up-left of the seat in every direction."""
    x0, y0, x1, y1 = RIDER_BOX[d]
    w, h = x1 - x0, y1 - y0
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    body, dark = (150, 160, 178, 255), (24, 26, 34, 255)
    seat = (x0 + 0.62 * w, y0 + 0.66 * h)
    neck = (x0 + 0.30 * w, y0 + 0.30 * h)
    knee = (x0 + 0.86 * w, y0 + 0.74 * h) if d in "SE" else (x0 + 0.46 * w, y0 + 0.86 * h)
    foot = (x0 + 0.90 * w, y1 - 1) if d in "SE" else (x0 + 0.62 * w, y1 - 1)
    for a, b, wd in ((seat, neck, 9), (seat, knee, 6), (knee, foot, 5)):
        dr.line([a, b], fill=body, width=wd)
    r = 5.5
    hc = (x0 + 0.20 * w, y0 + 0.17 * h)
    dr.ellipse([hc[0] - r, hc[1] - r, hc[0] + r, hc[1] + r], fill=body)
    a = np.array(im)
    m = a[..., 3] > 0
    edge = m & ~C.erode(m, 1)
    a[edge] = dark
    return a


def load_rider(spec):
    if spec in (None, "", "none"):
        return None
    if spec == "placeholder":
        fr = {d: [placeholder_frame(d)] for d in DIRS}
        return Rider("placeholder rider", fr, (8, 8), "placeholder: a plain stand-in placed where a Tibia-style riding pose sits")
    if spec.startswith("tibia:") or spec.split(":")[0].isdigit():
        lid = int(spec.split(":")[-1] if spec.startswith("tibia:") else spec.split(":")[0])
        lk = C.tibia_look(lid, mounted=True)
        return Rider(f"Tibia outfit {lid} (riding pose)", lk.frames, lk.shift)
    lk = C.load_look(spec)
    ride = ROOT / "art" / "output" / spec.split(":")[-1] / "ride"
    if spec.startswith("ours:") and "@" not in spec and ride.is_dir():      # its riding pose, as the game packs it
        fr = {d: [np.array(Image.open(ride / f"{d}_{k}.png").convert("RGBA")) for k in range(9)] for d in DIRS}
        return Rider(f"{lk.label} (riding pose)", fr, lk.shift)
    return Rider(f"{lk.label} (standing frames: ours have no riding pose yet)", lk.frames, lk.shift,
                 "our outfits have no riding pose yet: their standing frames are shown")


# ================================================================ ground
def ground_tile(kind):
    """One 32 px tile of the ground item our map uses (client art, local only), or a flat colour without the client."""
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from spriteview import Sprites, load_items
        items = load_items()
        spr = Sprites().get(items[GROUNDS[kind]]["sprites"][0]).convert("RGBA")
        return np.array(spr.resize((TILE, TILE), Image.NEAREST) if spr.size != (TILE, TILE) else spr)
    except Exception:          # noqa: BLE001 - no client files here (the cloud workspace): a flat stand-in
        t = np.zeros((TILE, TILE, 4), np.uint8)
        t[..., :3] = FALLBACK[kind]
        t[..., 3] = 255
        return t


# ================================================================ composing
def placements(mount_size, mount_shift, rider_size, rider_shift, tile_xy):
    """Top-left corners (x, y) of the mount and the rider for a creature standing on the tile whose top-left is tile_xy,
    following the client: mount at tile - 2 x mount shift, rider at tile - mount shift (both sprites anchored by their
    bottom-right corner to the tile's bottom-right)."""
    tx, ty = tile_xy
    mx, my = mount_shift
    m = (tx + TILE - mount_size - 2 * mx, ty + TILE - mount_size - 2 * my)
    r = None
    if rider_size:
        r = (tx + TILE - rider_size - mx, ty + TILE - rider_size - my)
    return m, r


def cell_layout(mount, rider, mount_shift):
    """How many tiles a cell needs above and to the left of the standing tile so nothing is cut off."""
    msize = mount.frames["S"][0].shape[0]
    rsize = rider.frames["S"][0].shape[0] if rider else 0
    m, r = placements(msize, mount_shift, rsize, rider.shift if rider else (0, 0), (0, 0))
    lo = min(m[0], m[1], *(r if r else (0, 0)))
    extra = max(1, math.ceil(-lo / TILE)) if lo < 0 else 1
    return extra, extra + 2          # tiles before the standing tile, tiles per side


def compose(mount, rider, d, k, ground, mount_shift):
    extra, n = cell_layout(mount, rider, mount_shift)
    cell = np.zeros((n * TILE, n * TILE, 4), np.uint8)
    for ty in range(n):
        for tx in range(n):
            cell[ty * TILE:(ty + 1) * TILE, tx * TILE:(tx + 1) * TILE] = ground
    img = Image.fromarray(cell)
    tile = (extra * TILE, extra * TILE)
    mf = mount.frames[d][min(k, len(mount.frames[d]) - 1)]
    rf = rider.frame(d, k, mount.n_walk) if rider else None
    m, r = placements(mf.shape[0], mount_shift, rf.shape[0] if rf is not None else 0,
                      rider.shift if rider else (0, 0), tile)
    img.alpha_composite(Image.fromarray(mf), m)
    if rf is not None:
        img.alpha_composite(Image.fromarray(rf), r)
    return img


def block(mount, rider, ground, mount_shift, scale, label):
    cols = len(mount.frames["S"])
    cells = [[compose(mount, rider, d, k, ground, mount_shift) for k in range(cols)] for d in DIRS]
    cw = cells[0][0].width * scale
    pad, lab = 4 * scale, 18
    out = Image.new("RGB", (cols * (cw + pad) + pad + 20, lab + 4 * (cw + pad) + pad), (36, 40, 38))
    dr = ImageDraw.Draw(out)
    dr.text((20, 3), label, fill=(230, 230, 230), font=C._font(12))
    for r, d in enumerate(DIRS):
        dr.text((5, lab + r * (cw + pad) + cw // 2), d, fill=(230, 230, 230), font=C._font(12))
        for c in range(cols):
            out.paste(cells[r][c].convert("RGB").resize((cw, cw), Image.NEAREST),
                      (20 + pad + c * (cw + pad), lab + pad + r * (cw + pad)))
    return out


def walk_gif(rows, ground, scale, path):
    """rows: [(mount, rider, shift)]; one row of four directions each, looping through the walk frames."""
    n = max(r[0].n_walk for r in rows)
    frames = []
    for k in range(1, n + 1):
        strip = []
        for mount, rider, shift in rows:
            kk = 1 + ((k - 1) * mount.n_walk) // n
            cells = [compose(mount, rider, d, kk, ground, shift).convert("RGB") for d in DIRS]
            row = Image.new("RGB", (sum(c.width for c in cells), max(c.height for c in cells)))
            x = 0
            for c in cells:
                row.paste(c, (x, 0))
                x += c.width
            strip.append(row)
        im = Image.new("RGB", (max(s.width for s in strip), sum(s.height for s in strip)))
        y = 0
        for s in strip:
            im.paste(s, (0, y))
            y += s.height
        frames.append(im.resize((im.width * scale, im.height * scale), Image.NEAREST))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=FRAME_MS, loop=0)


def run(mount_spec, rider_spec="placeholder", ref_mount="tibia:392", ref_rider="tibia:128", grounds=("grass",),
        scales=(1, 2, 4), mount_shift=None, out_dir=None):
    mount = C.load_look(mount_spec)
    rider = load_rider(rider_spec)
    shift = tuple(mount_shift) if mount_shift else mount.shift
    refm = C.load_look(ref_mount) if ref_mount and ref_mount != "none" else None
    refr = load_rider(ref_rider) if refm else None
    out = C.guard_out(out_dir or OUT_BASE / mount.label)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for g in grounds:
        tile = ground_tile(g)
        for s in scales:
            top = block(mount, rider, tile, shift, s,
                        f"{mount.label} (shift {shift[0]},{shift[1]}) + {rider.label if rider else 'no rider'} on {g}, {s}x"
                        + (f"  [{rider.note}]" if rider and rider.note else ""))
            parts = [top]
            if refm:
                parts.append(block(refm, refr, tile, refm.shift, s,
                                   f"reference: {refm.source} + {refr.label if refr else 'no rider'}, same scale"))
            sheet = Image.new("RGB", (max(p.width for p in parts), sum(p.height for p in parts)), (36, 40, 38))
            y = 0
            for p in parts:
                sheet.paste(p, (0, y))
                y += p.height
            sp = out / f"sheet_{g}_{s}x.png"
            sheet.save(sp)
            rows = [(mount, rider, shift)] + ([(refm, refr, refm.shift)] if refm else [])
            gp = out / f"walk_{g}_{s}x.gif"
            walk_gif(rows, tile, s, gp)
            written += [sp, gp]
    return written


def cmd_show(a):
    written = run(a.mount, a.rider, a.ref_mount, a.ref_rider, a.ground.split(","), [int(s) for s in a.scales.split(",")],
                  a.mount_shift, Path(a.out_dir) if a.out_dir else (OUT_BASE / a.out if a.out else None))
    for p in written:
        print("wrote", p)


# ================================================================ the seat (how a rider sits on a mount, in numbers)
# The lead, 2026-12-11, sending back a rider who "reads as a standing figure laid over the pony": measure the rider's
# height above the saddle and how far he reaches below the back line, for the Tibia pair and for ours, per direction.
def seat_numbers(mount, rider, d, mount_shift, k=0):
    """The standing frame, measured the way east is drawn: south and north are first turned about the diagonal (how
    Tibia and we build them), so "above the back" and "below the belly line" mean the same in all four."""
    mf, rf = mount.frames[d][min(k, len(mount.frames[d]) - 1)], rider.frames[d][min(k, len(rider.frames[d]) - 1)]
    m, r = placements(mf.shape[0], mount_shift, rf.shape[0], rider.shift, (0, 0))
    ox, oy = min(m[0], r[0]), min(m[1], r[1])
    size = max(m[0] - ox + mf.shape[1], r[0] - ox + rf.shape[1], m[1] - oy + mf.shape[0], r[1] - oy + rf.shape[0])
    M, R = np.zeros((size, size), bool), np.zeros((size, size), bool)
    M[m[1] - oy:m[1] - oy + mf.shape[0], m[0] - ox:m[0] - ox + mf.shape[1]] = mf[..., 3] > 0
    R[r[1] - oy:r[1] - oy + rf.shape[0], r[0] - ox:r[0] - ox + rf.shape[1]] = rf[..., 3] > 0
    if d in "SN":
        M, R = M.T, R.T
    if not R.any() or not M.any():
        return None
    rows, cols = np.nonzero(R.any(1))[0], np.nonzero(R.any(0))[0]
    top, bottom = int(rows.min()), int(rows.max())
    mid = cols[len(cols) // 4:len(cols) - len(cols) // 4]                 # the middle half of the rider's width
    tops = [int(np.argmax(M[:, x])) for x in mid if M[:, x].any()]
    back = int(np.median(tops)) if tops else int(np.nonzero(M.any(1))[0].min())
    canvas = np.zeros((size, size, 4), np.uint8)
    canvas[..., 3] = M * 255
    belly = C.leg_rows_of(canvas, "E")[1]                                 # the mount's body line, where its legs begin
    mrows, mcols = np.nonzero(M.any(1))[0], np.nonzero(M.any(0))[0]
    return {"rider": [int(cols.max() - cols.min() + 1), bottom - top + 1],
            "mount": [int(mcols.max() - mcols.min() + 1), int(mrows.max() - mrows.min() + 1)],
            # on the mount or in it (Jay, 2026-12-13): how high the back under the rider stands over the mount's foot
            # line, and how far the mount's highest point (neck, head or rump) rises over that back line around him
            "back_over_feet": int(mrows.max()) - back, "rise": back - int(mrows.min()),
            "above_back": back - top, "below_back": bottom - back, "below_belly": bottom - belly,
            "on_mount": round(float((R & M).sum()) / float(R.sum()), 2),
            "along": round(float((cols.mean() - mcols.min()) / max(mcols.max() - mcols.min(), 1)), 2)}


def seat_lines(pairs):
    """pairs: [(label, mount, rider, shift)]. Plain lines, one per direction and pair."""
    out = ["How the rider sits, standing frame (south and north measured turned about the diagonal, like east and west):",
           "  above the back = rider's top over the mount's back line under him; below the back = how far he reaches under",
           "  that line; past the belly = how far under the line where the mount's legs begin (minus = he ends above it);",
           "  on the mount = share of the rider's pixels that lie over the mount; along = where his middle is from the",
           "  mount's tail end (0) to its head end (1) for east and south, head end (0) to tail end (1) for west and north.",
           "  ON the mount or IN it: back over the feet = how high the back under the rider stands over the mount's foot line",
           "  (standing, then lowest to highest in the walk); rises round him = how far the mount's highest point (neck, head,",
           "  rump) stands over that back line. A higher back or a bigger rise than the Tibia mount's sinks the rider in."]
    for d in DIRS:
        for label, mount, rider, shift in pairs:
            n = seat_numbers(mount, rider, d, shift)
            if n is None:
                continue
            out.append(f"  facing {d}  {label:<26} rider {n['rider'][0]}x{n['rider'][1]} px  above the back {n['above_back']:>3}  "
                       f"below the back {n['below_back']:>3}  past the belly {n['below_belly']:>+4}  on the mount {n['on_mount']:.0%}  "
                       f"along {n['along']}")
            walk = [w["back_over_feet"] for w in (seat_numbers(mount, rider, d, shift, k) for k in range(1, len(mount.frames[d]))) if w]
            out.append(f"            {'':<26} back over the feet {n['back_over_feet']:>3}" +
                       (f" (walk {min(walk)} to {max(walk)})" if walk else "") + f"  rises round him {n['rise']:>3}")
    return out


def seat_closeup(pairs, ground, path, zoom=6):
    """The four standing directions, one row per pair, on the ground, at `zoom`."""
    cells = [[compose(mount, rider, d, 0, ground, shift) for d in DIRS] for _l, mount, rider, shift in pairs]
    w = max(c.width for row in cells for c in row) * zoom
    sheet = Image.new("RGB", (4 * (w + 6) + 6, len(pairs) * (w + 20) + 6), (36, 40, 38))
    dr = ImageDraw.Draw(sheet)
    for j, (row, pair) in enumerate(zip(cells, pairs)):
        dr.text((8, j * (w + 20) + 4), pair[0], fill=(230, 230, 230))
        for i, c in enumerate(row):
            sheet.paste(c.resize((c.width * zoom, c.height * zoom), Image.NEAREST).convert("RGB"), (6 + i * (w + 6), j * (w + 20) + 20))
    sheet.save(path)


def cmd_seat(a):
    mount, rider = C.load_look(a.mount), load_rider(a.rider)
    refm, refr = C.load_look(a.ref_mount), load_rider(a.ref_rider)
    shift = tuple(a.mount_shift) if a.mount_shift else mount.shift
    pairs = [(f"{refr.label.split(' (')[0]} on {refm.label}", refm, refr, refm.shift),
             (f"{rider.label.split(' (')[0]} on {mount.label}", mount, rider, shift)]
    out = C.guard_out(Path(a.out_dir) if a.out_dir else OUT_BASE / (a.out or mount.label))
    out.mkdir(parents=True, exist_ok=True)
    lines = seat_lines(pairs)
    print("\n".join(lines))
    (out / "seat.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    seat_closeup(pairs, ground_tile(a.ground), out / f"seat_{a.zoom}x.png", a.zoom)
    print("wrote", out / f"seat_{a.zoom}x.png", "and seat.txt")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("--mount", required=True)
    s.add_argument("--rider", default="placeholder")
    s.add_argument("--ref-mount", default="tibia:392")
    s.add_argument("--ref-rider", default="tibia:128")
    s.add_argument("--ground", default="grass,road,highlands")
    s.add_argument("--scales", default="1,2,4")
    s.add_argument("--mount-shift", type=int, nargs=2)
    s.add_argument("--out")
    s.add_argument("--out-dir")
    s.set_defaults(fn=cmd_show)
    e = sub.add_parser("seat")
    e.add_argument("--mount", required=True)
    e.add_argument("--rider", required=True)
    e.add_argument("--ref-mount", default="tibia:435")
    e.add_argument("--ref-rider", default="tibia:128")
    e.add_argument("--ground", default="grass")
    e.add_argument("--zoom", type=int, default=6)
    e.add_argument("--mount-shift", type=int, nargs=2)
    e.add_argument("--out")
    e.add_argument("--out-dir")
    e.set_defaults(fn=cmd_seat)
    t = sub.add_parser("selftest")
    t.set_defaults(fn=lambda a: sys.exit(selftest()))
    a = p.parse_args(argv)
    a.fn(a)


# ================================================================ self-test (made-up sprites only)
def selftest():
    results = []

    def check(ok, what, detail=""):
        results.append(bool(ok))
        print(f"  {'pass' if ok else 'FAIL'}  {what}" + (f"  ({detail})" if detail else ""))

    # the client's arithmetic
    m, r = placements(64, (0, 0), 64, (8, 8), (64, 64))
    check(m == (32, 32) and r == (32, 32), "no mount shift: mount and rider share the sprite corner", (m, r))
    m, r = placements(64, (6, 4), 64, (8, 8), (64, 64))
    check(m == (20, 24) and r == (26, 28), "a mount shift moves the mount twice and the rider once", (m, r))
    m, r = placements(32, (0, 0), 0, (0, 0), (64, 64))
    check(m == (64, 64) and r is None, "a 32 px sprite sits on its tile; no rider means none drawn", (m, r))

    toy = C.Look("toy", {d: [C._toy_horse(d, p) for p in range(9)] for d in DIRS})
    ph = load_rider("placeholder")
    check(all(ph.frames[d][0][..., 3].any() for d in DIRS), "the placeholder rider has a figure facing every way")
    for d in DIRS:
        a = ph.frames[d][0][..., 3] > 0
        ys, xs = np.nonzero(a)
        x0, y0, x1, y1 = RIDER_BOX[d]
        if not (xs.min() >= x0 - 3 and xs.max() <= x1 + 3 and ys.min() >= y0 - 5 and ys.max() <= y1 + 1):
            check(False, f"placeholder inside its riding box facing {d}", (xs.min(), ys.min(), xs.max(), ys.max()))
            break
    else:
        check(True, "the placeholder sits inside the riding boxes")
    g = np.zeros((TILE, TILE, 4), np.uint8)
    g[..., 1] = 120
    g[..., 3] = 255
    cell = np.array(compose(toy, ph, "E", 3, g, (0, 0)))
    check(cell.shape[0] % TILE == 0 and cell[..., 3].min() == 255, "a cell is whole tiles of ground", cell.shape)
    cell_alone = np.array(compose(toy, None, "E", 3, g, (0, 0)))
    check(not np.array_equal(cell, cell_alone), "with a rider the cell differs from the mount alone")
    # on the mount or in it: the same toy stood 4 rows taller on its legs has a higher back under the same rider
    def taller(fr):
        ys = np.nonzero((fr[..., 3] > 0).any(1))[0]
        cut = int(ys.max()) - 3
        out = np.zeros_like(fr)
        out[:cut - 4] = fr[4:cut]
        out[cut - 4:cut] = fr[cut - 1]
        out[cut:] = fr[cut:]
        return out
    tall = C.Look("tall", {d: [taller(f) for f in toy.frames[d]] for d in DIRS})
    a, b_ = seat_numbers(toy, ph, "E", (0, 0)), seat_numbers(tall, ph, "E", (0, 0))
    check(a and b_ and b_["back_over_feet"] == a["back_over_feet"] + 4 and b_["above_back"] == a["above_back"] - 4,
          "a mount 4 rows taller on its legs: back 4 higher over the feet, 4 less of the rider above it",
          (a and a["back_over_feet"], b_ and b_["back_over_feet"]))
    check(any("back over the feet" in ln for ln in seat_lines([("toy", toy, ph, (0, 0))])), "the seat report says how high the back stands")
    extra, n = cell_layout(toy, ph, (20, 20))
    check(extra >= 2, "a big shift grows the cell so nothing is cut off", (extra, n))
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        orig = C.load_look
        C.load_look = lambda spec: toy if spec == "toy" else orig(spec)
        try:
            w = run("toy", "placeholder", "toy", "placeholder", ["grass"], [1, 2], None, tdir / "a")
            w2 = run("toy", "none", "none", None, ["road"], [1], None, tdir / "b")
        finally:
            C.load_look = orig
        check(len(w) == 4 and all(p.exists() for p in w), "sheets and walk loops are written at each scale", len(w))
        with Image.open(w[1]) as gif:
            nf = getattr(gif, "n_frames", 1)
        check(nf == 8, "the walk loop has one picture per walk frame", nf)
        with Image.open(w[0]) as i1, Image.open(w[2]) as i2:
            s1, s2 = i1.size, i2.size
        check(s2[0] > 1.8 * s1[0], "the 2x sheet is twice the 1x one", (s1, s2))
        check(len(w2) == 2 and all(p.exists() for p in w2), "a mount alone, with no reference, works")
    try:
        C.guard_out(ROOT / "art" / "output" / "stage")
        check(False, "writing outside .local is refused")
    except SystemExit:
        check(True, "writing outside .local is refused")
    bad = results.count(False)
    print(f"stage selftest: {'ALL PASS' if not bad else str(bad) + ' FAILED'} ({len(results)} checks)")
    return 1 if bad else 0


if __name__ == "__main__":
    main()
