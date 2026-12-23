#!/usr/bin/env python3
"""The lineup check: a crowd of NPC (or any) looks side by side, and which of them are too alike to tell apart.
Built 2026-12-23 for PL5 (the 59 NPCs of Floors 1 and 2) after the lead sent back the first thirty NPC sketches: "all
thirty share one pose and one brown lower half, and the options for an NPC differ by a hat colour, so there is
nothing for him to pick between". A player knows an NPC by its outline first, then its colours; this measures both.

  python art/workbench/lineup.py check <spec> [<spec> ...] [--classes default|none|<spec,...>] [--dirs SE]
                                       [--name <run name>]
  python art/workbench/lineup.py selftest

A <spec> is a look (its standing frames <D>_0.png) or many:
  ours:<name>             art/output/<name>/frames
  dir:<folder>            a folder holding S_0.png, E_0.png ...
  glob:<pattern>          every folder matching the pattern (e.g. glob:.local/review/pl5/frames/*)

What it measures, per pair of looks, in the directions asked for (default south and east):
  outline   how much of the two outlines does NOT overlap, after the best shift of up to 2 pixels: the pixels inside one
            outline and not the other, over the pixels inside either (0 = the same outline, 1 = nothing shared).
  colour    how far apart the colours are, band by band (top: head and hat; middle: body; bottom: legs and boots), as the
            mean colour difference (CIE76 delta E; about 10 is "clearly different", under 5 "the same").

What it flags
1. OUTLINES TOO ALIKE   two looks whose outline difference is under 0.10: the same silhouette, whatever the colours.
2. SAME LOOK            outline under 0.17 and colour under 12: one look in two colourings (a hat colour apart).
   (Calibrated on our class outfits, which Jay approved as four different looks: the closest two classes are 0.17
   apart in outline and 17 in colour; a class's two genders 0.03 and 3.)
3. BORROWS A CLASS LOOK an NPC within those limits of a class outfit (base or addon, either gender) or of Vesper (coat
                        and wide hat): NPCs never wear a class's look (OUTFIT_RULES O20).
4. LOWER HALVES ALIKE   more than 40% of the lineup within delta E 10 of one leg colour (the figure's 68-90% height
                        band, under the body and above the soles): the "one brown lower half" fault, named.
Looks named <npc>_<option> (pl5 sketches: ketta_A, ketta_B ...) are grouped: pairs inside one NPC's options come first,
since its options must differ for Jay to have anything to pick between.
Each look also gets its nearest neighbour and both numbers, so a crowd can be tuned before anything is flagged.

The numbers are information for the artist and the lead, never a pass mark: two NPCs of the same job in different
towns share their job's dress by design (lead, 2026-12-23), so a SAME LOOK between them is expected as long as each
has its town colour and one piece of its own; say so when reporting. Text goes to the screen and a .txt; the picture
(each flagged pair overlaid: red only in the first, blue only in the second, grey in both) goes under
.local/review/tools/lineup/ only, since a lineup may include Tibia looks.
"""
from __future__ import annotations

import argparse
import glob as globmod
import itertools
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / ".local" / "review" / "tools" / "lineup"
OUTLINE_MIN, LOOK_OUTLINE, LOOK_COLOUR, LOWER_DE, LOWER_SHARE, SHIFT = 0.10, 0.17, 12.0, 10.0, 0.40, 2
CLASSES = ["vanguard", "vanguard_f", "arcanist", "arcanist_m", "mystic", "mystic_m", "ranger", "ranger_f"]


# ================================================================ loading
def expand(spec):
    """[(label, folder)] for one spec."""
    if spec.startswith("ours:"):
        n = spec[5:]
        return [(n, ROOT / "art" / "output" / n / "frames")]
    if spec.startswith("dir:"):
        p = Path(spec[4:])
        return [(p.name, p)]
    if spec.startswith("glob:"):
        return [(Path(p).name, Path(p)) for p in sorted(globmod.glob(spec[5:])) if Path(p).is_dir()]
    p = Path(spec)
    if p.is_dir():
        return [(p.name, p)]
    raise SystemExit(f"lineup: cannot read {spec!r} (ours:<name>, dir:<folder> or glob:<pattern>)")


def class_specs(arg):
    if arg == "none":
        return []
    if arg == "default":
        out = []
        for c in CLASSES:
            for suf in ("", "_a1", "_a2"):
                if (ROOT / "art" / "output" / f"{c}{suf}" / "frames").is_dir():
                    out.append(f"ours:{c}{suf}")
        if (ROOT / "art" / "output" / "vesper" / "frames").is_dir():
            out.append("ours:vesper")
        return out
    return arg.split(",")


def load(folder, dirs):
    frames = {}
    for d in dirs:
        f = Path(folder) / f"{d}_0.png"
        if not f.exists():
            raise SystemExit(f"lineup: {f} is missing")
        frames[d] = np.asarray(Image.open(f).convert("RGBA"), dtype=np.uint8)
    return frames


# ================================================================ measures
def _lab(rgb):
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def mask(fr):
    return fr[..., 3] > 0


def bands(fr):
    """Lab colour of the top, middle and bottom bands of the figure (by its own height): the median of the lit pixels,
    so the dark outline and boot soles every figure shares do not make all lower halves alike."""
    m = mask(fr)
    ys = np.nonzero(m.any(1))[0]
    if len(ys) == 0:
        return np.zeros((3, 3))
    y0, y1 = ys[0], ys[-1] + 1
    cuts = [y0, y0 + (y1 - y0) * 0.30, y0 + (y1 - y0) * 0.68, y0 + (y1 - y0) * 0.90]
    lab = _lab(fr[..., :3])
    out = []
    for i in range(3):
        sel = m.copy()
        sel[: int(round(cuts[i]))] = False
        sel[int(round(cuts[i + 1])):] = False
        v = lab[sel]
        lit = v[v[:, 0] >= 15]                             # leave out the outline and the deepest shade
        out.append(np.median(lit, 0) if len(lit) else (v.mean(0) if len(v) else np.zeros(3)))
    return np.array(out)


def _shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out


def outline_diff(a, b):
    """(difference 0..1, best dx, dy) of two masks."""
    best = (2.0, 0, 0)
    for dx in range(-SHIFT, SHIFT + 1):
        for dy in range(-SHIFT, SHIFT + 1):
            s = _shift(b, dx, dy)
            u = np.logical_or(a, s).sum()
            if u:
                d = np.logical_xor(a, s).sum() / u
                if d < best[0]:
                    best = (d, dx, dy)
    return best


def compare(fa, fb, dirs):
    o = [outline_diff(mask(fa[d]), mask(fb[d]))[0] for d in dirs]
    c = [float(np.linalg.norm(bands(fa[d]) - bands(fb[d]), axis=1).mean()) for d in dirs]
    return float(np.mean(o)), float(np.mean(c))


# ================================================================ the check
def run(npcs, classes, dirs, name=None, out_dir=None, quiet=False):
    """npcs, classes: {label: frames}. Returns (report lines, findings list)."""
    lines, findings = [], []
    say = lines.append
    say(f"LINEUP CHECK: {len(npcs)} looks, {len(classes)} class looks, directions {''.join(dirs)}")
    say(f"(outline difference: 0 = same silhouette; colour: delta E, ~10 = clearly different)")
    pairs = {}
    for a, b in itertools.combinations(npcs, 2):
        pairs[(a, b)] = compare(npcs[a], npcs[b], dirs)
    cls = {(a, c): compare(npcs[a], classes[c], dirs) for a in npcs for c in classes}
    # 1 and 2: pairs inside one NPC's options first
    grp = lambda k: k.rsplit("_", 1)[0] if "_" in k else k
    for (a, b), (o, c) in sorted(pairs.items(), key=lambda kv: (grp(kv[0][0]) != grp(kv[0][1]), kv[1][0])):
        if o < OUTLINE_MIN:
            findings.append(("OUTLINES TOO ALIKE", a, b, o, c))
        elif o < LOOK_OUTLINE and c < LOOK_COLOUR:
            findings.append(("SAME LOOK", a, b, o, c))
    # 3
    for (a, k), (o, c) in sorted(cls.items(), key=lambda kv: kv[1][0]):
        if o < OUTLINE_MIN or (o < LOOK_OUTLINE and c < LOOK_COLOUR):
            findings.append(("BORROWS A CLASS LOOK", a, k, o, c))
    # 4
    lows = {k: np.mean([bands(f[d])[2] for d in dirs], 0) for k, f in npcs.items()}
    lower = None
    if len(lows) >= 3:
        best = max(lows, key=lambda k: sum(np.linalg.norm(lows[k] - lows[j]) < LOWER_DE for j in lows))
        share = [j for j in lows if np.linalg.norm(lows[best] - lows[j]) < LOWER_DE]
        if len(share) / len(lows) > LOWER_SHARE:
            lower = share
            findings.append(("LOWER HALVES ALIKE", best, None, len(share) / len(lows), None))
    say("")
    if not findings:
        say("No flags.")
    for kind, a, b, o, c in findings:
        if kind == "LOWER HALVES ALIKE":
            say(f"{kind}: {len(lower)} of {len(lows)} looks share one bottom-band colour ({o:.0%}): " + ", ".join(lower))
        else:
            inside = kind != "BORROWS A CLASS LOOK" and grp(a) == grp(b)
            say(f"{kind}{' (one NPC)' if inside else ''}: {a} ~ {b}  (outline {o:.3f}, colour {c:.1f})")
    say("")
    say("Nearest neighbour of each look (outline, colour), and its nearest class look:")
    for a in npcs:
        near = [(pairs.get((a, b)) or pairs.get((b, a)), b) for b in npcs if b != a]
        nb = min(near, key=lambda x: x[0][0]) if near else None
        nc = min(((cls[(a, k)], k) for k in classes), key=lambda x: x[0][0]) if classes else None
        t = f"  {a:<28}"
        if nb:
            t += f" {nb[1]:<26} {nb[0][0]:.3f} {nb[0][1]:5.1f}"
        if nc:
            t += f"   class {nc[1]:<14} {nc[0][0]:.3f} {nc[0][1]:5.1f}"
        say(t)
    flagged = [f for f in findings if f[2] is not None]
    say("")
    say(f"RESULT: {len(findings)} flag(s)" + ("" if findings else " - every look reads apart"))
    if out_dir is not None and (flagged or npcs):
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = name or "lineup"
        (out_dir / f"{stem}.txt").write_text("\n".join(lines) + "\n")
        _picture(out_dir / f"{stem}.png", flagged, {**npcs, **classes}, dirs)
        say(f"report: {out_dir / (stem + '.txt')}")
        say(f"picture: {out_dir / (stem + '.png')}")
    if not quiet:
        print("\n".join(lines))
    return lines, findings


def _picture(path, flagged, looks, dirs, z=3):
    rows = flagged[:40]
    W = 64 * z
    cols = 2 * len(dirs) + len(dirs)
    im = Image.new("RGB", (cols * (W + 4) + 8, max(1, len(rows)) * (W + 18) + 8), (128, 128, 128))
    dr = ImageDraw.Draw(im)
    if not rows:
        dr.text((8, 8), "no flagged pairs", fill=(255, 255, 255))
    for r, (kind, a, b, o, c) in enumerate(rows):
        y = 8 + r * (W + 18)
        dr.text((8, y), f"{kind}: {a} ~ {b}  outline {o:.3f} colour {c:.1f}", fill=(255, 255, 255))
        x = 8
        for d in dirs:
            for k in (a, b):
                sp = Image.fromarray(looks[k][d]).resize((W, W), Image.NEAREST)
                im.paste(sp, (x, y + 14), sp)
                x += W + 4
        for d in dirs:
            ma, mb = mask(looks[a][d]), mask(looks[b][d])
            _, dx, dy = outline_diff(ma, mb)
            mb = _shift(mb, dx, dy)
            ov = np.full((64, 64, 3), 128, np.uint8)
            ov[ma & mb] = (200, 200, 200)
            ov[ma & ~mb] = (220, 40, 40)
            ov[mb & ~ma] = (40, 80, 230)
            im.paste(Image.fromarray(ov).resize((W, W), Image.NEAREST), (x, y + 14))
            x += W + 4
    im.save(path)


# ================================================================ selftest
def _fig(body=(140, 90, 60), legs=(90, 60, 30), extra=None, hat=None):
    """A 64x64 test figure: head, body, legs, plus an optional extra block (a prop) and a hat colour."""
    f = np.zeros((64, 64, 4), np.uint8)
    f[14:22, 28:36] = (*(hat or (230, 180, 140)), 255)
    f[22:40, 25:39] = (*body, 255)
    f[40:56, 27:37] = (*legs, 255)
    if extra:
        y0, y1, x0, x1 = extra
        f[y0:y1, x0:x1] = (200, 200, 60, 255)
    return {"S": f, "E": f.copy()}


def selftest():
    ok = True

    def expect(cond, what):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + what)
        ok = ok and cond

    base = _fig()
    hatonly = _fig(hat=(40, 120, 200))
    prop = _fig(extra=(4, 40, 40, 46))                   # a tall pole beside the body
    pack = _fig(body=(40, 110, 60), legs=(40, 40, 120), extra=(20, 44, 14, 25))
    classlook = _fig(body=(200, 200, 210), legs=(30, 30, 40), extra=(10, 30, 18, 24))
    near_class = {k: v.copy() for k, v in classlook.items()}
    near_class["S"] = near_class["S"].copy()
    near_class["S"][54:56, 27:37] = 0                     # two rows shorter: still the class's look
    _, f = run({"base": base, "hatonly": hatonly}, {}, "SE", quiet=True)
    expect(any(k in ("OUTLINES TOO ALIKE", "SAME LOOK") and {a, b} == {"base", "hatonly"} for k, a, b, *_ in f),
           "two looks a hat colour apart are flagged")
    _, f = run({"base": base, "prop": prop}, {}, "SE", quiet=True)
    expect(not any(k in ("OUTLINES TOO ALIKE", "SAME LOOK") for k, *_ in f), "a tall pole beside the body reads apart")
    _, f = run({"base": base, "pack": pack}, {}, "SE", quiet=True)
    expect(not f, "a pack and different colours read apart")
    _, f = run({"copy": near_class, "pack": pack}, {"vanguard": classlook}, "SE", quiet=True)
    expect(any(k == "BORROWS A CLASS LOOK" and a == "copy" for k, a, *_ in f), "an NPC in a class's look is flagged")
    expect(not any(k == "BORROWS A CLASS LOOK" and a == "pack" for k, a, *_ in f), "an NPC of its own is not")
    brown = [_fig(body=(30 + 40 * i, 90, 160 - 30 * i), extra=(4 + 3 * i, 30, 40 + i, 46 + i)) for i in range(4)]
    _, f = run({f"b{i}": x for i, x in enumerate(brown)}, {}, "SE", quiet=True)
    expect(any(k == "LOWER HALVES ALIKE" for k, *_ in f), "four looks with one brown lower half are flagged")
    mixed = [_fig(body=(30 + 40 * i, 90, 160 - 30 * i), legs=lg) for i, lg in
             enumerate([(90, 60, 30), (30, 40, 120), (130, 130, 140), (40, 100, 40)])]
    _, f = run({f"m{i}": x for i, x in enumerate(mixed)}, {}, "SE", quiet=True)
    expect(not any(k == "LOWER HALVES ALIKE" for k, *_ in f), "four looks with their own leg colours are not")
    with tempfile.TemporaryDirectory() as td:
        _, f = run({"base": base, "hatonly": hatonly}, {}, "SE", name="t", out_dir=Path(td), quiet=True)
        expect((Path(td) / "t.png").exists() and (Path(td) / "t.txt").exists(), "writes its report and picture")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("specs", nargs="+")
    c.add_argument("--classes", default="default")
    c.add_argument("--dirs", default="SE")
    c.add_argument("--name", default=None)
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        return selftest()
    dirs = list(a.dirs)
    npcs = {lab: load(f, dirs) for s in a.specs for lab, f in expand(s)}
    classes = {lab: load(f, dirs) for s in class_specs(a.classes) for lab, f in expand(s)}
    _, findings = run(npcs, classes, dirs, name=a.name or "lineup", out_dir=OUT_BASE)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
