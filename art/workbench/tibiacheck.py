#!/usr/bin/env python3
"""The Tibia check: is the camera Tibia's? (2026-12-29).

Why: on 2026-12-28 the lead turned Jay's words about four shop OBJECTS on a slant into a rule that every PERSON stands
straight up. Tibia's people all lean. Four outfits were drawn against Tibia's camera, each with a head made for a leaning
body stamped on an upright one, so it read as lying on its side; and the Heron King was drawn "true south", straight up,
when Jay had asked for the flamingo's camera. Every check passed, because the checks held the wrong rule. This one holds
no rule of ours: it measures the picture and the same view of real Tibia looks, and compares.

  python art/workbench/tibiacheck.py person <E|S|W|N>=<picture> [...] [--tibia 128,130,146]
  python art/workbench/tibiacheck.py creature <E|S|W|N>=<picture> [...] --tibia <look id of its closest creature>
  python art/workbench/tibiacheck.py --selftest

lean: from the middle of the feet to the middle of the figure's top third, degrees from straight up, + to the left.
  person    must lie inside what 54 of Tibia's people do in that view (LEAN, measured 2026-12-29).
  creature  must lie within 14 degrees of the named Tibia creature in the same view.
It writes a row (ours beside Tibia's, same view, same size) under .local/review/tools/tibiacheck/ and a .json beside it. A PASS only says the camera is Tibia's: look at the row before sending.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "art/workbench"), str(ROOT / "tools")]
OUT = ROOT / ".local/review/tools/tibiacheck"
LEAN = {"E": (16, 44), "S": (20, 44), "W": (16, 44), "N": (12, 46)}
NEAR = 14
PEOPLE = "128,130,146"


def lean(a):
    ys, xs = np.nonzero(a[..., 3] > 0)
    y0, y1 = ys.min(), ys.max()
    top, feet = ys < y0 + (y1 - y0 + 1) / 3, ys > y1 - 4
    return round(float(np.degrees(np.arctan2(xs[feet].mean() - xs[top].mean(), ys[feet].mean() - ys[top].mean()))))


def judge(kind, view, ours, refs):
    if kind == "person":
        lo, hi = LEAN[view]
        return lo <= ours <= hi, f"Tibia's people facing {view}: {lo} to {hi}"
    return any(abs(ours - r) <= NEAR for r in refs), f"Tibia's own facing {view}: {', '.join(map(str, refs))} (within {NEAR})"


def run(kind, views, ids):
    import construct as C
    rows, ok = [], True
    for v, p in views:
        a = np.array(Image.open(p).convert("RGBA"))
        refs = [(i, C.tibia_look(i).frames[v][0]) for i in ids]
        good, why = judge(kind, v, lean(a), [lean(r) for _, r in refs])
        ok &= good
        print(f"  {'ok  ' if good else 'FAIL'} {v}: ours leans {lean(a)} degrees; {why}   {p}")
        rows.append([("ours " + v, a)] + [(f"Tibia {i} {v}", r) for i, r in refs])
    k, w, h = 4, 280, 290
    sheet = Image.new("RGB", (w * max(map(len, rows)), h * len(rows)), (120, 120, 120))
    d = ImageDraw.Draw(sheet)
    for y, row in enumerate(rows):
        for x, (name, a) in enumerate(row):
            im = Image.fromarray(a).convert("RGBA")
            im = im.crop(im.getbbox())
            im = im.resize((im.width * k, im.height * k), 0)
            sheet.paste(im, (x * w + 10, y * h + h - 6 - im.height), im)
            d.text((x * w + 8, y * h + 4), name, fill="white")
    OUT.mkdir(parents=True, exist_ok=True)
    pics = {str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(Path(p).read_bytes()).hexdigest() for _, p in views}
    name = hashlib.sha256("".join(pics.values()).encode()).hexdigest()[:10]
    sheet.save(OUT / f"{name}.png")
    (OUT / f"{name}.json").write_text(json.dumps({"ok": bool(ok), "kind": kind, "tibia": ids, "pictures": pics,
                                                  "row": f".local/review/tools/tibiacheck/{name}.png"}, indent=1))
    print("row to look at:", OUT / f"{name}.png")
    print(f"RESULT: {'PASS' if ok else 'FAIL: not Tibia camera'}")
    return 0 if ok else 1


def selftest():
    assert judge("person", "E", 30, [])[0] and not judge("person", "E", 9, [])[0]
    assert judge("creature", "S", 40, [44])[0] and not judge("creature", "S", 0, [44])[0]
    a = np.zeros((64, 64, 4), np.uint8)
    a[10:60, 30:36] = 255
    assert lean(a) == 0
    b = np.zeros((64, 64, 4), np.uint8)
    for y in range(10, 60):
        b[y, y - 6:y] = 255
    assert 40 <= lean(b) <= 50
    print("tibiacheck selftest ok")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if not argv or argv[0] not in ("person", "creature"):
        raise SystemExit(__doc__)
    ids = argv[argv.index("--tibia") + 1] if "--tibia" in argv else (PEOPLE if argv[0] == "person" else None)
    if not ids:
        raise SystemExit("name the closest Tibia creature: --tibia <look id>")
    views = [tuple(x.split("=", 1)) for x in argv[1:] if x[:2] in ("E=", "S=", "W=", "N=")]
    if not views:
        raise SystemExit("give at least one picture, as E=<picture>")
    return run(argv[0], views, [int(i) for i in ids.split(",")])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
