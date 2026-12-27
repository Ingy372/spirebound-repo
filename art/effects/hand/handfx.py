#!/usr/bin/env python3
"""Spell effects drawn by hand (brief 2026-12-23: our 18 effects were soft and half see-through beside the stock ones).

  python art/effects/hand/handfx.py steel_arc [--as steel_arc_r2] [--beside 216 171]   # frames + a sheet under
                                                                    # .local/review/fx_hand/ (--as: the sheet's name)
  python art/effects/hand/handfx.py --page rank3_r1 ember_pillar:16 ice_spires:53   # several effects on one sheet
  python art/effects/hand/handfx.py text ice_spires 7                # one frame's letters with a ruler (read before a hand pass)
  python art/effects/hand/handfx.py put ice_spires 7 30 40 "olo/_w_"  # the hand pass: letters written at x y ("/" next row, "_" keep)
  python art/effects/hand/handfx.py --check                         # every hand effect keeps the manner's rules
  python art/effects/hand/handfx.py missile lance_arrow --beside 49 4   # a missile: its nine directions, and in flight

  python art/effects/hand/handfx.py stage                           # the eighteen built as the game takes them, in a
                                                                    # staging folder, and proved against the letters
  python art/effects/hand/handfx.py install                         # ON JAY'S YES ONLY: the staged build into the game files

A missile is the same kind of file with a line "# missile e ne": its frames are the directions drawn by hand, in that
order (one tile each). The directions not drawn are turned or mirrored from those, pixel for pixel (north from east,
north-west from north-east, and so on), so two drawings make all eight; any direction may be drawn itself instead.
A line "# loop" marks an effect that repeats while it lasts (no swell and break-up asked of it); "# part" marks one
that another effect carries on from or hands over to (the banner's planting and its fall).

An effect is a text file here, <name>.txt: a line "# palette" with letter=rrggbb pairs, then "# frame N" and the
frame's rows of letters ("." is nothing). A row is one tile wide (32) or two (64); the frame stands on the bottom-right
tile of the game's 64x64 cell, as the made effects do. Every pixel is fully there or not: no see-through, no blending.
The letters are the drawing: they are edited by hand, pixel by pixel, and nothing regenerates them.

Nothing here is installed: art/effects/paints.py and art/effects/output/ are untouched until the lead has passed an
effect. The sheet lays ours beside stock effects (comparison only), so it stays under .local/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
OUT = ROOT / ".local" / "review" / "fx_hand"
BG = (96, 112, 84)


SIZE = {}                                                   # name -> 32 or 64, as drawn


def load(name):
    pal, frames, cur = {}, [], None
    for line in (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("# palette"):
            for pair in line.split()[2:]:
                k, v = pair.split("=")
                pal[k] = tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
        elif line.startswith("# frame"):
            cur = []
            frames.append(cur)
        elif line.strip() and not line.startswith("#") and cur is not None:
            cur.append(line.rstrip("\n"))
    out = []
    for n, rows in enumerate(frames):
        h, w = len(rows), max(len(r) for r in rows)
        if h not in (32, 64) or h != w or any(len(r) != w for r in rows):
            raise SystemExit(f"{name}: frame {n} is not a square of 32 or 64 letters "
                             f"({h} rows, widths {sorted(set(len(r) for r in rows))})")
        a = np.zeros((64, 64, 4), np.uint8)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    a[64 - h + y, 64 - w + x] = (*pal[ch], 255)
        out.append(a)
        SIZE[name] = w
    return pal, out


def marks(name):
    """The file's own marks: ("missile", [directions drawn]) / ("loop", []) / ("", [])."""
    for line in (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("# missile"):
            return "missile", line.split()[2:]
        if line.strip() == "# loop":
            return "loop", []
        if line.strip() == "# part":                        # one part of a look that another effect carries on
            return "part", []
    return "", []


DIRS = ["nw", "n", "ne", "w", "c", "e", "sw", "s", "se"]     # the client's order: three across, three down
TURN = {"n": ("e", lambda a: np.rot90(a, 1)), "s": ("e", lambda a: np.rot90(a, 3)), "w": ("e", lambda a: a[:, ::-1]),
        "nw": ("ne", lambda a: a[:, ::-1]), "se": ("ne", lambda a: np.rot90(a, 3)), "sw": ("ne", lambda a: np.rot90(a, 2))}


def missile(name):
    """The nine directions of a missile as 32x32 pictures (the middle one: the east drawing's bright head only)."""
    pal, fs = load(name)
    drawn = dict(zip(marks(name)[1], (f[32:, 32:] for f in fs)))
    if "e" not in drawn or "ne" not in drawn:
        raise SystemExit(f"{name}: a missile needs at least the east and north-east drawings")
    out = {}
    for d in DIRS:
        if d in drawn:
            out[d] = drawn[d]
        elif d == "c":
            c = np.zeros((32, 32, 4), np.uint8)
            c[12:20, 12:20] = drawn["e"][12:20, 22:30]
            out[d] = c
        else:
            src, fn = TURN[d]
            out[d] = np.ascontiguousarray(fn(drawn[src]))
    return pal, out


def missile_sheet(name, beside=(), out=None, Z=4):
    """Ours in nine directions (large and at game size), stock missiles the same way, and ours flying over grass."""
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import fxview
    pal, ours = missile(name)
    sets = [(name, [Image.fromarray(ours[d]) for d in DIRS])]
    for b in beside:
        st = fxview.frames(int(b), 4)
        if len(st) >= 9:
            sets.append((f"stock {b}", st[:9]))
    W = len(sets) * (3 * 32 * Z + 20) + 3 * 32 + 320
    im = Image.new("RGB", (W, 3 * 32 * Z + 150), (150, 150, 150))
    d = ImageDraw.Draw(im)
    x = 6
    for label, fs in sets:
        d.text((x, 2), label, fill=(20, 20, 20))
        for i, f in enumerate(fs):
            cell = Image.new("RGBA", (32, 32), BG + (255,))
            cell.alpha_composite(f.convert("RGBA").crop((f.width - 32, f.height - 32, f.width, f.height)))
            im.paste(cell.resize((32 * Z, 32 * Z), Image.NEAREST), (x + (i % 3) * 32 * Z, 16 + (i // 3) * 32 * Z))
            im.paste(cell.convert("RGB"), (x + (i % 3) * 33, 22 + 3 * 32 * Z + (i // 3) * 33))
        x += 3 * 32 * Z + 20
    d.text((x, 2), "in flight, game size", fill=(20, 20, 20))                  # east, north-east and south at game size
    fly = Image.new("RGBA", (300, 200), BG + (255,))
    for dname, pts in (("e", [(10, 20), (90, 20), (170, 20)]), ("ne", [(20, 150), (80, 90), (140, 30)]), ("s", [(230, 10), (230, 80), (230, 150)])):
        for sname, fs in sets[:2]:
            f = fs[DIRS.index(dname)].convert("RGBA")
            f = f.crop((f.width - 32, f.height - 32, f.width, f.height))
            off = 0 if sname == name else (40 if dname != "s" else 0)
            for (px, py) in pts:
                fly.alpha_composite(f, (px + (36 if (dname == "s" and sname != name) else 0), py + off))
    im.paste(fly.convert("RGB"), (x, 16))
    im.paste(fly.resize((600, 400), Image.NEAREST).convert("RGB").crop((0, 0, min(600, W - x), 3 * 32 * Z + 130 - 220)), (x, 222))
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{out or name}.png"
    im.save(path)
    print(path)
    return path


def faults(name):
    """The manner's rules that can be counted: clean tone count, a beat (grow, hold, break), nothing see-through."""
    pal, fs = load(name)
    px = [int((f[..., 3] > 0).sum()) for f in fs]
    bad = []
    if len(pal) > 9:
        bad.append(f"{len(pal)} colours (3 to 5 tones per colour, two colours at most)")
    kind = marks(name)[0]
    if kind == "missile":
        _, nine = missile(name)
        if any(int((nine[d][..., 3] > 0).sum()) < 20 for d in DIRS if d != "c"):
            bad.append("a direction with almost nothing in it")
        return px, bad
    if kind == "part":
        return px, bad
    if kind == "loop":
        if min(px) < max(px) * 0.4:
            bad.append("a loop with a frame far emptier than the rest: it would blink")
        return px, bad
    peak = px.index(max(px))
    if not (1 <= peak <= len(fs) - 2):
        bad.append(f"the fullest frame is frame {peak}: no swell before it or no break-up after it")
    if px[-1] > max(px) * 0.25:
        bad.append(f"the last frame still holds {px[-1]} px of the peak's {max(px)}: it should have broken up")
    if any(px[i] == 0 for i in range(len(px))):
        bad.append("an empty frame")
    return px, bad


def rows_for(name, beside=()):
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import fxview
    pal, fs = load(name)
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(fs):
        Image.fromarray(f).save(d / f"frame_{i:02d}.png")
    rows = [(f"{name}: drawn by hand", [Image.fromarray(f) for f in fs])]
    old = sorted((ROOT / "art" / "effects" / "output" / name).glob("frame_*.png"))
    if old:
        rows.append((f"{name}: as it is in the game today", [Image.open(f).convert("RGBA") for f in old]))
    for b in beside:
        rows.append((f"stock effect {b} (comparison only)", fxview.frames(int(b))))
    return rows


def page(out, groups, Z=3):
    """Several effects on one sheet: groups is [(name, [stock numbers])]; each row enlarged with game size under it."""
    rows = [r for name, beside in groups for r in rows_for(name, beside)]
    n = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (n * 64 * Z + 20, len(rows) * (64 * Z + 64 + 30) + 10), (150, 150, 150))
    dr = ImageDraw.Draw(im)
    y = 6
    for label, frs in rows:
        dr.text((8, y), label, fill=(0, 0, 0))
        y += 14
        for i, f in enumerate(frs):
            c = Image.new("RGBA", (64, 64), BG + (255,))
            c.alpha_composite(f, (64 - f.width, 64 - f.height))
            im.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (10 + i * 64 * Z, y))
            im.paste(c.convert("RGB"), (10 + i * 64 * Z + (64 * Z - 64) // 2, y + 64 * Z + 4))
        y += 64 * Z + 64 + 16
    im.save(OUT / f"{out}.png")
    for name, _ in groups:
        px, bad = faults(name)
        print(f"{name}: pixels per frame {px}", *("FAULT: " + b for b in bad))
    print(OUT / f"{out}.png")


def sheet(name, beside=(), out=None):
    out = out or name
    rows = rows_for(name, beside)
    pal, fs = load(name)
    Z = 4
    n = max(len(r[1]) for r in rows)
    im = Image.new("RGB", (n * 64 * Z + 20, len(rows) * (64 * Z + 64 + 30) + 10), (150, 150, 150))
    dr = ImageDraw.Draw(im)
    y = 6
    for label, frs in rows:
        dr.text((8, y), label, fill=(0, 0, 0))
        y += 14
        for i, f in enumerate(frs):
            c = Image.new("RGBA", (64, 64), BG + (255,))
            c.alpha_composite(f, (64 - f.width, 64 - f.height))
            im.paste(c.resize((64 * Z, 64 * Z), Image.NEAREST).convert("RGB"), (10 + i * 64 * Z, y))
            im.paste(c.convert("RGB"), (10 + i * 64 * Z + 96, y + 64 * Z + 4))
        y += 64 * Z + 64 + 16
    im.save(OUT / f"{out}.png")
    Z = 10                                                  # the frames alone, large, for the pixel-by-pixel look
    w = SIZE[name]
    Z = 10 if w == 32 else 6
    big = Image.new("RGB", (len(fs) * (w * Z + 8) + 8, w * Z + 16), (150, 150, 150))
    for i, f in enumerate(fs):
        c = Image.new("RGBA", (w, w), BG + (255,))
        c.alpha_composite(Image.fromarray(f).crop((64 - w, 64 - w, 64, 64)))
        big.paste(c.resize((w * Z, w * Z), Image.NEAREST).convert("RGB"), (8 + i * (w * Z + 8), 8))
    big.save(OUT / f"{out}_big.png")
    px, bad = faults(name)
    print(f"{name}: {len(fs)} frames, {len(pal)} colours, pixels per frame {px}")
    for b in bad:
        print("  FAULT:", b)
    print(OUT / f"{out}.png")
    print(OUT / f"{out}_big.png")


def _split(name):
    """The file as (head lines, [frame rows]) so one frame can be read or changed in place."""
    lines = (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    head, frames = [], []
    for ln in lines:
        if ln.startswith("# frame"):
            frames.append([])
        elif frames and ln.strip() and not ln.startswith("#"):
            frames[-1].append(ln)
        elif not frames:
            head.append(ln)
    return head, frames


def _join(name, head, frames):
    out = list(head)
    for i, rows in enumerate(frames):
        out.append(f"# frame {i}")
        out += rows
    (HERE / f"{name}.txt").write_bytes(("\n".join(out) + "\n").encode())


def text(name, n):
    """One frame's letters with a ruler, cut to where the drawing is: the picture to read before a hand pass."""
    _, frames = _split(name)
    rows = frames[n]
    ys = [y for y, r in enumerate(rows) if r.strip(".")]
    if not ys:
        print("(empty)")
        return
    x0 = min(len(r) - len(r.lstrip(".")) for r in rows if r.strip("."))
    x1 = max(len(r.rstrip(".")) for r in rows)
    x0 = max(0, x0 - 2)
    x1 = min(len(rows[0]), x1 + 2)
    print("    " + "".join(str((x // 10) % 10) for x in range(x0, x1)))
    print("    " + "".join(str(x % 10) for x in range(x0, x1)))
    for y in range(max(0, ys[0] - 1), min(len(rows), ys[-1] + 2)):
        print(f"{y:3d} " + rows[y][x0:x1])


def put(name, n, x, y, art):
    """Hand pass: write letters into frame n from (x, y); "/" starts the next row, "_" leaves a pixel as it is."""
    head, frames = _split(name)
    pal, _ = load(name)
    for dy, run in enumerate(art.split("/")):
        row = list(frames[n][y + dy])
        for dx, ch in enumerate(run):
            if ch == "_":
                continue
            if ch != "." and ch not in pal:
                raise SystemExit(f"{name}: '{ch}' is not in the palette ({''.join(pal)})")
            row[x + dx] = ch
        frames[n][y + dy] = "".join(row)
    _join(name, head, frames)


STAGE = ROOT / ".local" / "staging" / "fx_hand"
# Effects drawn but not passed by the lead yet: staged only, never installed from here (four on 2026-12-24).
# The passed hand-only effects have their rows in art/effects/paints.py HAND_ONLY.
NEW = [("ember_hit", 451, 8, 80, False), ("frost_hit", 453, 7, 80, False)]   # class basics' hits: staged for filming only
# SP3 (2026-12-25), 601 and up in this order (they began at 455 until the installed effects needed those numbers,
# 2026-12-26): every spell a look of its own; art/effects/looks_sp3.lua puts them on spells
SP3 = ["bash_star", "rend_claws", "hammer_fall", "gold_crescent", "dust_devil", "chain_yank", "dust_rush", "blood_cross",
       "iron_plates", "armour_break", "spike_guard", "stone_heave", "war_horn", "breath_rise", "war_shout", "war_shout_red",
       "cinder_heart", "cinder_burst", "sunder_rift", "cinder_rock", "sky_rock", "fire_wash", "chaos_fire", "chaos_ice",
       "chaos_bolt", "chaos_cast", "chaos_core", "twin_shafts", "volley_hit", "scatter_shafts", "recoil_blast", "hunter_mark",
       "glance_hit", "mercy_feather", "pin_shaft", "lance_wake", "true_eye", "far_shot", "squall_arrow", "net_fall",
       "star_bow", "star_fall", "root_snare", "caltrops", "wind_swirl_green", "peak_split", "world_tree", "root_flower",
       "violet_glow", "shield_wall", "stone_keep", "crossed_swords", "red_axe", "red_verdict", "thunder_maul"]
SP3_MS = {"cinder_heart": 200, "star_bow": 100, "world_tree": 130, "peak_split": 95, "root_flower": 110, "war_horn": 110}
# Fable's drawings (2026-12-25; Jay: "a session of fable needs to do all artwork. spells included"), 510 and up in this
# order; art/effects/looks_fable.lua puts them on spells. The SP3 list above was drawn by Opus and is not approved.
FABLE = [("blossom_burst", 90), ("petal_pop", 90), ("winter_flake", 80), ("winter_gale", 90), ("winter_gale_b", 90),
         ("elder_tree", 110), ("elder_crown", 110), ("gold_leaves", 100), ("root_surge", 90),
         # Floor 1 samples still waiting: the rod's hit and Rending Blow (the approved ones are in paints.py HAND_ONLY)
         ("seed_burst", 70),
         # the next samples (2026-12-26): four Ranger, two Arcanist, four Mystic
         ("recoil_blast", 70), 
         
         # the Mystic's second batch
         
         # the next samples (2026-12-26 evening): attacks big, heals small with the green health sign
         ("shield_slam", 80), 
         # the third round (2026-12-26 night)
         ("rally_pennant", 90), ("fork_arc", 70),
         # movers, small (2026-12-26 late)
         ("blink_fold", 70), ("hawk_feathers", 90),
         # the fourth round (2026-12-26 late): the spells of ours learnt by level 60 that wore only stock pictures
         ("truesight_pierce", 70), ("force_pop", 70), ("dust_kick", 90), ("caltrops_a", 100), ("caltrops_b", 100), ("caltrops_c", 100), ("war_shout", 80), ("mercy_seal", 80),
         ("tail_gust", 90), ("lance_wake", 70), ("hymn_notes", 100), ("eagle_mark", 100), ("volley_pins", 70), ("empower_flare", 90), ("force_shards_a", 70), ("force_shards_b", 70), ("force_shards_c", 70)]
NEW_MISSILES = [("lance_arrow", 101), ("ember_bolt", 102), ("violet_spark", 103), ("ice_shard", 104), ("trail_arrow", 105),
                ("thorn_dart", 106),
                # Fable's rod sample (staging only until Jay's yes); 107, 109 to 111 and 113 are installed
                ("thorn_seed", 108),
                ("recoil_bolt", 112), ("shield_rush", 114), ("arc_dart", 115)]                         # staged as nine pictures; art/effects/pack_missiles.py packs them


def _maker():
    sys.path.insert(0, str(HERE.parent))
    import make_fx
    import paints
    return make_fx, paints


def _unpack(game):
    """The packed sheets read back the way the client reads them: every 64x64 frame, in order."""
    import lzma
    m = json.loads((game / "effects.json").read_text())
    frames = []
    for sh in m["sheets"]:
        raw = (game / sh["file"]).read_bytes()
        i = 0
        while raw[i] == 0:                                  # the padded header: 70 0A FA 80 24, then the size
            i += 1
        i += 5
        while raw[i] & 0x80:
            i += 1
        bmp = lzma.decompress(raw[i + 1:], format=lzma.FORMAT_ALONE)
        off = int.from_bytes(bmp[10:14], "little")
        px = np.frombuffer(bmp[off:off + 384 * 384 * 4], np.uint8).reshape(384, 384, 4)[::-1][..., [2, 1, 0, 3]]
        for k in range(sh["count"]):
            frames.append(px[(k // 6) * 64:(k // 6) * 64 + 64, (k % 6) * 64:(k % 6) * 64 + 64])
    return m, frames


def build(out_dir, game_dir, new=False):
    """Every effect in paints.EFFECTS from its letters: frame PNGs in out_dir/<name>/, then the maker's own packing.
    new: the not-yet-installed effects too (staging only)."""
    make_fx, paints = _maker()
    sp3 = [(n, 601 + i, len(load(n)[1]), SP3_MS.get(n, 90), False) for i, n in enumerate(SP3)]
    fable = [(n, 510 + i, len(load(n)[1]), ms, False) for i, (n, ms) in enumerate(FABLE)]
    table = list(paints.EFFECTS) + list(paints.HAND_ONLY) + (NEW + sp3 + fable if new else [])
    # Other sessions' ready-made frames in the same staging pack (2026-12-26, for the shop's 96 px finishers cut into
    # tile pieces): .local/staging/fx_extra.json lists rows {"name", "id", "ms", "frames": "<folder of frame_NN.png,
    # 64 x 64>"}; staging only, ids 700 and up, never installed from here.
    extra_file = ROOT / ".local" / "staging" / "fx_extra.json"
    extra = {}
    if new and extra_file.exists():
        for e in json.loads(extra_file.read_text()):
            src = sorted((ROOT / e["frames"]).glob("frame_*.png"))
            if not src:                                    # its folder has gone (the other session moved on): skip, say so
                print(f"fx_extra: {e['name']} has no frames at {e['frames']}; left out")
                continue
            if e["id"] < 700 or any(Image.open(f).size != (64, 64) for f in src):
                raise SystemExit(f"fx_extra: {e['name']} needs 64 x 64 frame_NN.png files and an id of 700 or more")
            extra[e["name"]] = src
            table.append((e["name"], e["id"], len(src), e["ms"], False))
    for name, eid, n, ms, _ in table:
        if name in extra:
            d = out_dir / name
            d.mkdir(parents=True, exist_ok=True)
            for old in d.glob("frame_*.png"):
                old.unlink()
            for i, f in enumerate(extra[name]):
                Image.open(f).convert("RGBA").save(d / f"frame_{i:02d}.png")
            continue
        if marks(name)[0] == "missile":
            raise SystemExit(f"{name}: a missile cannot stand in for effect {eid}")
        _, fs = load(name)
        if len(fs) != n:
            raise SystemExit(f"{name}: the game shows effect {eid} in {n} frames; the letters hold {len(fs)}")
        d = out_dir / name
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("frame_*.png"):
            old.unlink()
        ims = [Image.fromarray(f) for f in fs]
        for i, im in enumerate(ims):
            im.save(d / f"frame_{i:02d}.png")
        w = 256                                             # the maker's own previews, so none keeps the old look
        sh = Image.new("RGB", (w * n, w * 2), make_fx.GREY)
        for i, im in enumerate(ims):
            sh.paste(make_fx.on(make_fx.GREY, im), (i * w, 0))
            sh.paste(make_fx.on(make_fx.DARK, im), (i * w, w))
        sh.save(d / f"{name}_sheet.png")
        g = [make_fx.on(make_fx.GREY, im) for im in ims]
        g[0].save(d / f"{name}.gif", save_all=True, append_images=g[1:], duration=ms, loop=0)
    keep = make_fx.OUT, make_fx.GAME, paints.EFFECTS
    make_fx.OUT, make_fx.GAME = out_dir, game_dir
    paints.EFFECTS = [r for r in table if r not in paints.HAND_ONLY]
    make_fx.PACK_ALL_HAND = True
    try:
        paints.EFFECTS = table
        make_fx.overview()
        paints.EFFECTS = [r for r in table if r not in paints.HAND_ONLY]
        make_fx.pack()
    finally:
        make_fx.OUT, make_fx.GAME, paints.EFFECTS = keep
        make_fx.PACK_ALL_HAND = False
    if new:                                                 # staged: every one of ours drawn over the engine's hit mark
        p = game_dir / "effects.json"
        m = json.loads(p.read_text())
        for e in m["effects"]:
            e["top"] = True
        p.write_text(json.dumps(m, indent=1))
    if new:                                                 # the missiles: nine directions each, as pictures only
        import shutil
        for d in sorted((HERE.parent / "missiles").iterdir()):   # the installed ones too, so a staged pack holds them all
            shutil.copytree(d, out_dir.parent / "missiles" / d.name, dirs_exist_ok=True)
        for name, mid in NEW_MISSILES:
            d = out_dir.parent / "missiles" / f"{mid}_{name}"
            d.mkdir(parents=True, exist_ok=True)
            _, nine = missile(name)
            for k in DIRS:
                Image.fromarray(nine[k]).save(d / f"{DIRS.index(k)}_{k}.png")
            print(f"missile {mid} {name}: nine directions staged in {d} (pictures only: art/effects/pack_missiles.py packs them for the game)")
    return table


def prove(game_dir):
    """The packed build read back and held against the letters, pixel for pixel; a strip of each built effect."""
    sys.path.insert(0, str(ROOT / "art" / "workbench"))
    import fxview
    m, frames = _unpack(game_dir)
    bad = 0
    strips = []
    for e in m["effects"]:
        if not (HERE / f"{e['name']}.txt").exists():        # another session's ready-made frames (fx_extra): no letters to prove
            continue
        _, fs = load(e["name"])
        built = frames[e["first"]:e["first"] + e["frames"]]
        same = len(built) == len(fs) and all(np.array_equal(a, b) for a, b in zip(built, fs))
        soft = any(((b[..., 3] > 0) & (b[..., 3] < 255)).any() for b in built)
        bad += (not same) or soft
        print(f"{e['id']} {e['name']}: {e['frames']} frames, {e['ms']} ms each, "
              f"{'the built frames are the letters, pixel for pixel' if same else 'THE BUILT FRAMES DIFFER FROM THE LETTERS'}"
              f"{'; SEE-THROUGH PIXELS' if soft else ''}")
        strips.append(fxview.strip([Image.fromarray(np.ascontiguousarray(b)) for b in built], zoom=2))
    W = max(s.width for s in strips)
    im = Image.new("RGB", (W, sum(s.height + 2 for s in strips)), (150, 150, 150))
    y = 0
    for s in strips:
        im.paste(s.convert("RGB"), (0, y))
        y += s.height + 2
    path = STAGE / "staged_strips.png"
    im.save(path)
    print(path)
    return bad


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "stage":                         # build the eighteen as the game takes them; installs nothing
        build(STAGE / "output", STAGE / "game", new=True)
        sys.exit(1 if prove(STAGE / "game") else 0)
    if args and args[0] == "install":                       # ON JAY'S YES ONLY (the lead runs it): into the game's own files
        if "--yes-jay-approved" not in args:
            raise SystemExit("install puts the hand effects into the game's files; the lead runs it on Jay's yes: "
                             "handfx.py install --yes-jay-approved")
        make_fx, _ = _maker()
        table = build(make_fx.OUT, make_fx.GAME)
        if prove(make_fx.GAME):
            raise SystemExit("the built frames do not match the letters: nothing more was done")
        # the one list of hand-installed effects: make_fx.py reads it and leaves those frames alone
        (HERE / "installed.json").write_text(json.dumps({"about": "effects whose game frames come from the letters in "
                                             "this folder (handfx.py install); make_fx.py leaves their frames alone",
                                             "names": [r[0] for r in table]}, indent=1) + "\n")
        print("In the game files. Next: python tools/install_effects.py client ; python tools/install_effects.py check ; "
              "then restart any open client. The server learns the new ids (419 and up) at its next build "
              "(tools/install_effects.py server, run by the build), so a restart of the server is needed too.")
        sys.exit(0)
    if args and args[0] == "text":                          # text <name> <frame>
        text(args[1], int(args[2]))
        sys.exit(0)
    if args and args[0] == "put":                           # put <name> <frame> <x> <y> <letters/next row>  (repeatable: x y art ...)
        rest = args[3:]
        for i in range(0, len(rest), 3):
            put(args[1], int(args[2]), int(rest[i]), int(rest[i + 1]), rest[i + 2])
        sys.exit(0)
    if args and args[0] == "missile":                       # missile <name> [--as <sheet>] [--beside <stock missile> ...]
        rest = args[2:]
        as_ = rest[rest.index("--as") + 1] if "--as" in rest else None
        missile_sheet(args[1], rest[rest.index("--beside") + 1:] if "--beside" in rest else [], as_)
        sys.exit(0)
    if args and args[0] == "--check":
        n = 0
        for f in sorted(HERE.glob("*.txt")):
            px, bad = faults(f.stem)
            n += len(bad)
            print(f.stem, "ok" if not bad else bad)
        sys.exit(1 if n else 0)
    if args and args[0] == "--page":                        # --page <sheet name> name:216,249 name2:53 ...
        page(args[1], [(g.split(":")[0], g.split(":")[1].split(",") if ":" in g else []) for g in args[2:]])
        sys.exit(0)
    out = None
    if "--as" in args:                                      # a new file name for the sheet (a new round keeps the old)
        i = args.index("--as")
        out = args[i + 1]
        del args[i:i + 2]
    beside = args[args.index("--beside") + 1:] if "--beside" in args else []
    sheet(args[0], beside, out)
