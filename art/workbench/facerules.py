#!/usr/bin/env python3
"""The face rules, enforced (art/FACE_RULES.md; Jay, 2026-12-27: "get the face back down ... lets make sure this doesnt
happen again").

A head is TWO drawings, E and N. S is E flipped corner to corner and W is N flipped the same way, made here by the
computer, so four different faces cannot be drawn. A drawing is a square of letters, one a pixel:
  .  nothing     #  outline     1..5  hair, dark to light     a b c d  skin, dark to light     e  an eye

  python art/workbench/facerules.py check                    the stored heads (art/heads/face.py) against every rule, and the approved ones unchanged
  python art/workbench/facerules.py wears <folder> [--head noble] [--open E_0,S_0]
       every picture in the folder ({E,S,N,W}_<frame>.png) must carry the stored face, pixel for pixel, in ONE set of
       skin colours. Hair, a hood or a hat may cover the face's edge, and that is printed; an eye or more than a third
       of it covered fails. --open names pictures where the face is hidden on purpose (a closed helm).
  python art/workbench/facerules.py selftest                 planted faults, each of which must be caught
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FROZEN = {"noble": "09029b43d2f557f2", "citizen": "ad27d68025140a97"}     # heads Jay has approved: a changed pixel fails (new entries only after his yes)
SKIN, HAIR = "abcd", "12345"
LETTERS = set(".#e" + SKIN + HAIR)


def flip(rows):
    """Corner to corner: what was across is now down."""
    return ["".join(r[i] for r in rows) for i in range(len(rows[0]))]


def views(face):
    return {"E": face["E"], "S": flip(face["E"]), "N": face["N"], "W": flip(face["N"])}


def rules(face):
    """The faults of a head, [] when it keeps every rule."""
    bad = []
    if set(face) != {"E", "N"}:
        bad.append(f"R1: a head is two drawings, E and N; this has {sorted(face)} (S and W are flips, never drawn)")
    for v in "EN":
        g = face[v]
        if len({len(r) for r in g} | {len(g)}) != 1:
            return bad + [f"{v}: the grid must be square"]
        odd = set("".join(g)) - LETTERS
        if odd:
            bad.append(f"R6: {v} uses {sorted(odd)}: there is no letter for a mouth, a nose line, a brow or an eye white")
    g = np.array([list(r) for r in face["E"]])
    skin, eye = np.isin(g, list(SKIN)), g == "e"
    es = [(int(x), int(y)) for y, x in zip(*np.nonzero(eye))]
    if len(es) != 2 or es[0][0] != es[1][0] or es[1][1] - es[0][1] != 4:
        bad.append(f"R2: two eyes of one pixel, one column, 4 rows apart (three skin pixels between); found {es}")
    else:
        x, y = es[0]
        if not skin[y + 1:y + 4, x].all():
            bad.append("R2: the three pixels between the eyes must be skin")
        if not skin[y + 4, x + 1]:
            bad.append("R2: the lower eye has skin in front of it (the upper one may touch the outline)")
    n = int(skin.sum())
    if not 22 <= n <= 37:
        bad.append(f"R3: {n} skin pixels; Tibia's open faces have 22 to 37")
    f = skin | eye
    if n:
        ys, xs = np.nonzero(f)
        w, h = int(np.ptp(xs)) + 1, int(np.ptp(ys)) + 1
        if not (5 <= w <= 6 and 7 <= h <= 9):
            bad.append(f"R3: the face is {w} wide and {h} tall facing east; Tibia's are 5 to 6 by 7 to 9")
        runs = []
        for r in range(ys.min(), ys.max() + 1):
            q = np.nonzero(f[r])[0]
            runs.append(len(q))
            if len(q) and int(np.ptp(q)) + 1 != len(q):
                bad.append(f"R6: row {r} has something other than skin or an eye inside the face")
        top = int(np.argmax(runs))
        if not (runs[0] < max(runs) and runs[-1] < max(runs) and all(a <= b for a, b in zip(runs[:top], runs[1:top + 1]))
                and all(a >= b for a, b in zip(runs[top:], runs[top + 1:]))):
            bad.append(f"R4: rows of {runs} pixels: the face widens to the middle and narrows to the chin, once")
        tone = {c: i for i, c in enumerate(SKIN)}
        used = {c for c in g[skin]}
        if len(used) < 4:
            bad.append(f"R5: {len(used)} skin tones; Tibia's clean faces use 4 or 5")
        T = np.array([[tone.get(c, -1) for c in r] for r in g], float)
        mid = (T == 3)
        if len(es) == 2 and mid.any() and (np.nonzero(mid)[0].min() < es[0][1] or np.nonzero(mid)[0].max() > es[1][1] - 1):
            bad.append("R5: the lightest skin lies between the eyes, nowhere else")
        if len(es) == 2:
            m, c = T[es[0][1] + 1:es[1][1]], T[es[1][1] + 1:]
            if (c >= 0).any() and c[c >= 0].mean() >= m[m >= 0].mean():
                bad.append("R5: the face is lit between the eyes and falls into shade toward the chin")
        if T[ys.max()].max() > 1:
            bad.append("R5: the chin is in shade (tones a and b)")
    g = np.array([list(r) for r in face["N"]])
    if (g == "e").any():
        bad.append("R7: facing north and west no eye is ever seen")
    if np.isin(g, list(SKIN)).sum() > 7:
        bad.append(f"R7: {np.isin(g, list(SKIN)).sum()} skin pixels facing north and west; Tibia shows 0 to 7, a sliver of cheek")
    return bad


def frozen(heads):
    """The approved heads that are missing or no longer the ones Jay said yes to."""
    now = {n: hashlib.sha256(json.dumps(f, sort_keys=True).encode()).hexdigest()[:16] for n, f in heads.items()}
    return [f"{n}: this is not the head Jay approved (a pixel has changed)" for n, h in FROZEN.items() if now.get(n) != h]


def _match(a, cells, colours):
    """Best place of the face in picture a: (cells that fit, offset, colours used, cells that do not)."""
    best = None
    h, w = a.shape[:2]
    for oy in range(-6, h - 8):
        for ox in range(-6, w - 8):
            got = {}
            for y, x, c in cells:
                Y, X = y + oy, x + ox
                if 0 <= Y < h and 0 <= X < w and a[Y, X, 3]:
                    got.setdefault(c, {}).setdefault(tuple(int(q) for q in a[Y, X, :3]), []).append((y, x))
            if "e" not in got or len(got) < 3:
                continue
            pal = {c: colours[c] if colours else max(m, key=lambda k: len(m[k])) for c, m in got.items()}
            lum = [0.299 * pal[c][0] + 0.587 * pal[c][1] + 0.114 * pal[c][2] for c in "eabcd" if c in pal]
            if any(p >= q for p, q in zip(lum, lum[1:])):
                continue                                           # eye, a, b, c, d: each lighter than the last
            fit = sum(len(m.get(pal[c], ())) for c, m in got.items())
            if best is None or fit > best[0]:
                hit = {p for c, m in got.items() for p in m.get(pal[c], ())}
                best = (fit, (ox, oy), pal, [(y, x, c) for y, x, c in cells if (y, x) not in hit])
    return best


def wears(folder, face, hidden=()):
    bad, pal = [], None
    V = views(face)
    files = sorted(Path(folder).glob("[ESNW]_*.png"), key=lambda p: ("ESNW".index(p.name[0]), p.name))
    if {p.name[0] for p in files} != set("ESNW"):
        bad.append(f"needs all four directions; found {sorted({p.name[0] for p in files})}")
    for p in files:
        v = p.name[0]
        if v in "NW" or p.stem in hidden:
            continue
        a = np.array(Image.open(p).convert("RGBA")).astype(int)
        cells = [(y, x, c) for y, r in enumerate(V[v]) for x, c in enumerate(r) if c in SKIN + "e"]
        m = _match(a, cells, pal)
        if not m or m[0] < len(cells) * 0.4:
            bad.append(f"{p.name}: the approved face is not on this picture")
            continue
        pal = pal or (m[2] if set(m[2]) == set("eabcd") else None)
        miss = m[3]
        if any(c == "e" for *_, c in miss):
            bad.append(f"{p.name}: an eye is moved or covered")
        elif len(miss) > len(cells) / 3:
            bad.append(f"{p.name}: {len(miss)} of the face's {len(cells)} pixels are changed or covered (a third at most)")
        else:
            print(f"  {p.name}: the approved face at {m[1]}, {len(cells) - len(miss)} of {len(cells)} pixels" +
                  (f"; look at what covers {[(x, y) for y, x, _ in miss]}" if miss else ""))
    return bad


def _good():
    """A made-up head that keeps the rules (not the approved one)."""
    e = ["." * 16] * 3 + ["....#####.......", "...#33432#......", "..#3444322#.....", "..#344432bb#....", "..#344432cec#...",
                          "..#344432cddb#..", "..#344432cdccb#.", "..#344322ccdba#.", "..#334322becb#..", "...#33322bba#...",
                          "....#3322ba#....", "....######......", "." * 16]
    n = ["." * 16] * 3 + ["....#####.......", "...#33432#......", "..#3444322#.....", "..#3444322b#....", "..#3443222a#....", "..#3444322#.....",
         "..#3443221#.....", "...#33221#......", "....#####......."] + ["." * 16] * 4
    return {"E": e, "N": n}


def _paint(g, pal, size=64, at=(20, 14)):
    a = np.zeros((size, size, 4), np.uint8)
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != ".":
                a[y + at[1], x + at[0]] = (*pal[c], 255)
    return a


def selftest():
    import contextlib, copy, io, tempfile
    good = _good()
    assert rules(good) == [], rules(good)
    assert flip(flip(good["E"])) == good["E"]
    def planted(what, rule, v, y, x, c):
        f = copy.deepcopy(good)
        f[v][y] = f[v][y][:x] + c + f[v][y][x + 1:]
        got = rules(f)
        assert any(rule in q for q in got), (what, got)
    ex, ey = next((r.index("e"), y) for y, r in enumerate(good["E"]) if "e" in r)
    planted("a mouth", "R6", "E", ey + 5, ex + 1, "m")
    planted("a dark pixel in the face", "R6", "E", ey + 2, ex, "#")
    planted("one eye gone", "R2", "E", ey, ex, "c")
    planted("an eye facing north", "R7", "N", 6, 9, "e")
    planted("a light chin", "R5", "E", 13, 9, "d")
    assert any("R1" in q for q in rules({**good, "S": good["E"]})), "a third drawing"
    sys.path.insert(0, str(ROOT / "art" / "heads"))
    from face import HEADS
    moved = copy.deepcopy(HEADS)
    moved["noble"]["E"][8] = moved["noble"]["E"][8].replace("d", "c", 1)
    assert frozen(HEADS) == [] and frozen(moved), "the approved head changed"
    pal = {"#": (20, 15, 15), "e": (22, 16, 16), "a": (120, 80, 50), "b": (170, 120, 85), "c": (210, 160, 120), "d": (240, 200, 160),
           **{str(i): (40 * i, 20 * i, 10 * i) for i in range(1, 6)}}
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
        def put(**swap):
            for v, g in views(good).items():
                Image.fromarray(swap.get(v, _paint(g, pal))).save(Path(t) / f"{v}_0.png")
            return wears(t, good)
        assert put() == [], put()
        drawn = _paint(views(good)["S"], pal)                       # planted: a south face drawn by eye, eyes one pixel closer
        y, x = [(q[0], q[1]) for q in np.argwhere((drawn[..., :3] == pal["e"]).all(-1))][1]
        drawn[y, x], drawn[y, x - 1] = drawn[y, x - 1].copy(), drawn[y, x].copy()
        assert put(S=drawn), "a moved eye"
        assert put(S=_paint(views(good)["S"], {**pal, "a": (90, 90, 120), "b": (110, 110, 150), "c": (140, 140, 190), "d": (180, 180, 220)})), "another skin"
        assert put(E=np.zeros((64, 64, 4), np.uint8)), "no face"
    print("facerules selftest: passed (6 planted faults in a head, a changed approved head and 3 faults on an outfit, all caught)")


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    if argv[0] == "selftest":
        return selftest()
    sys.path.insert(0, str(ROOT / "art" / "heads"))
    from face import HEADS
    bad = frozen(HEADS)
    if argv[0] == "check":
        for n, f in HEADS.items():
            bad += [f"{n}: {b}" for b in rules(f)]
    elif argv[0] == "wears":
        head = argv[argv.index("--head") + 1] if "--head" in argv else "noble"
        hidden = argv[argv.index("--open") + 1].split(",") if "--open" in argv else ()
        if head not in FROZEN:
            bad.append(f"{head}: Jay has not approved this head yet; no outfit may wear it")
        bad += rules(HEADS[head]) + wears(argv[1], HEADS[head], hidden)
    else:
        raise SystemExit(__doc__)
    print("RESULT:", "FAIL" if bad else "ok, every rule kept")
    for b in bad:
        print("  ", b)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
