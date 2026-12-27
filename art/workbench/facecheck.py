#!/usr/bin/env python3
"""The face check (2026-12-27, after Jay sent a face back a second time: "it looks like from this point forward we may
have stopped following the art rules? at least when it comes to the faces"; the Gilded Duelist: "it doesnt look like a
tibia face").

Cuts the head out of every view that shows a face (east, south, west), at game size and enlarged, and lays it in a row
beside the same view of Tibia's outfits and our approved class outfits. Prints, for every head: the skin tones, where
the eyes are, how wide and tall the face and the head are, and whether the skin is the same colour in every view.

  python art/workbench/facecheck.py <name>=<folder with E_0.png S_0.png W_0.png, or one picture> [more ...]
         [--tibia 128 131 136] [--ours vanguard ranger arcanist mystic] [--box <name>:<view>:x,y,w,h]
  python art/workbench/facecheck.py selftest

A lone picture is taken as the east view. --box names the face by hand when the finder misses it (a mask, a beard).
Pictures go to .local/review/tools/facecheck/ only: they hold Tibia's sprites. The lines marked LOOK are for the
artist's eye, never a pass mark; SKIN DIFFERS and NO FACE FOUND are faults.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "art" / "workbench"), str(ROOT / "tools")]
OUT = ROOT / ".local" / "review" / "tools" / "facecheck"
VIEWS = ("E", "S", "W")
TIBIA = (128, 131, 136)
OURS = ("vanguard", "ranger", "arcanist", "mystic")
TIBIA_GREY = (95, 69, 114, 114)   # Tibia's outfits with grey hair and dark legs, so hair and trousers are not read as skin
SKIN_GAP = 30          # two views' middle skin colours further apart than this (RGB distance) are not one skin


def lum(c):
    return 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]


def skin_mask(a, lit=False):
    """Pixels that could be skin: warm (red over green over blue), neither grey nor pure orange, not near black, and
    not the strong yellow of blond hair or the strong brown of dark hair. lit=True keeps only skin in the light, which
    hair and leather hardly ever pass; the face is found from those and grown into its own shadow tones."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    L = 0.299 * r + 0.587 * g + 0.114 * b
    m = ((a[..., 3] > 0) & (r > g) & (g >= b) & (r - b >= 24) & (g - b >= 6) & (r - g <= 95) & (sat > 0.16) & (mx > 70)
         & ((g - b) < 1.5 * (r - g) + 4) | ((a[..., 3] > 0) & (L > 215) & (r > g) & (g > b) & (sat > 0.12)))
    return m & (sat < 0.57) & ((L >= 122) if lit else (L >= 0))


def parts(m):
    """Connected patches of a mask (touching on a side or a corner), biggest first."""
    seen, out = np.zeros_like(m, bool), []
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]:
            continue
        stack, got = [(y, x)], []
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            got.append((cy, cx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        out.append(got)
    return sorted(out, key=len, reverse=True)


def find_face(a, box=None):
    """The face of one figure: its skin patch in the upper part of the figure. Returns None when there is none."""
    op = a[..., 3] > 0
    if not op.any():
        return None
    ys, xs = np.nonzero(op)
    top, bot = ys.min(), ys.max()
    m, lit = skin_mask(a), skin_mask(a, lit=True)
    if box:
        x, y, w, h = box
        keep = np.zeros_like(m)
        keep[y:y + h, x:x + w] = True
        m &= keep
    else:
        m[top + int((bot - top) * 0.5):] = False                   # the head is in the upper half; hands are not
    lit &= m
    # eyes, mouths and brows split a face into pieces: close one-pixel gaps before the patches are counted
    grown = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grown |= np.roll(np.roll(m, dy, 0), dx, 1)
    grown &= op
    ps = parts(grown)
    if not ps:
        return None
    ps = [p for p in ps if any(lit[y, x] for y, x in p)] or ps      # a face has skin in the light, brown hair has none; a dark skin has no light either, so then any warm patch
    best = max(ps[:4], key=lambda p: sum(lit[y, x] for y, x in p) - 0.4 * (min(y for y, _ in p) - top))  # big and high up
    py, px = np.array([q[0] for q in best]), np.array([q[1] for q in best])
    sk = np.zeros_like(m)
    sk[py, px] = True
    face = sk & m
    if face.sum() < 4:
        return None
    fy, fx = np.nonzero(face)
    x0, x1, y0, y1 = fx.min(), fx.max(), fy.min(), fy.max()
    cols = a[face][:, :3].astype(int)
    tones = sorted({tuple(c) for c in cols}, key=lambda c: -sum(c))
    mid = cols.mean(axis=0)                                        # the average, so one tone more or less does not flip it
    # eyes: dark pixels inside the face's box with skin on at least two sides
    L, eyes = lum(a[..., :3].astype(float)), []
    dark = float(np.median(lum(cols.astype(float)))) * 0.5
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if op[y, x] and not face[y, x] and L[y, x] < dark:
                near = sum(face[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                           if 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1])
                sk = lambda dx, dy: 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1] and face[y + dy, x + dx]
                across = any(sk(dx, dy) and sk(-dx, -dy) for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)))
                if near >= 3 and across:                           # skin on opposite sides: an eye, not the outline
                    eyes.append((x, y))
    eyes = [e for e in eyes if e[1] <= y0 + (y1 - y0) * 0.7 + 0.5]   # a dark pixel low in the face is a mouth or a beard
    groups = []
    for e in eyes:                                                 # pixels side by side are one eye
        for g in groups:
            if any(abs(e[0] - q[0]) <= 1 and abs(e[1] - q[1]) <= 1 for q in g):
                g.append(e)
                break
        else:
            groups.append([e])
    # the head: from the top of the figure over the face down to the chin, and the opaque run through the face's middle row
    htop = min(int(np.nonzero(op[:, x])[0].min()) for x in range(x0, x1 + 1))
    row = (y0 + y1) // 2
    l, r = x0, x1
    while l > 0 and op[row, l - 1]:
        l -= 1
    while r < a.shape[1] - 1 and op[row, r + 1]:
        r += 1
    return {"box": (int(x0), int(y0), int(x1), int(y1)), "pixels": int(face.sum()), "tones": tones, "mid": tuple(int(v) for v in mid),
            "eyes": [(int(min(q[0] for q in g)), int(min(q[1] for q in g)), len(g)) for g in groups],
            "face": (int(x1 - x0 + 1), int(y1 - y0 + 1)), "head": (int(r - l + 1), int(y1 - htop + 1)), "htop": int(htop)}


def hexc(c):
    return "%02x%02x%02x" % tuple(c)


def words(f):
    if not f:
        return "NO FACE FOUND"
    x0, y0, x1, y1 = f["box"]
    eyes = ", ".join(f"({x - x0},{y - y0}){'' if n == 1 else ' x' + str(n)}" for x, y, n in f["eyes"]) or "none"
    return (f"skin {f['pixels']} px in {len(f['tones'])} tones ({' '.join(hexc(c) for c in f['tones'][:5])}{' ...' if len(f['tones']) > 5 else ''}), "
            f"average {hexc(f['mid'])}; face {f['face'][0]} x {f['face'][1]}; head {f['head'][0]} wide, {f['head'][1]} tall; "
            f"eyes (from the face's top left): {eyes}")


def load_subject(spec):
    """name=path -> {view: RGBA array}. A folder gives E, S and W; one picture is the east view."""
    name, _, p = spec.partition("=")
    p = Path(p)
    if p.is_dir():
        got = {v: np.array(Image.open(p / f"{v}_0.png").convert("RGBA")) for v in VIEWS if (p / f"{v}_0.png").exists()}
    else:
        got = {"E": np.array(Image.open(p).convert("RGBA"))}
    if not got:
        raise SystemExit(f"{spec}: no E_0.png, S_0.png or W_0.png there")
    return name, got


def references(tibia, ours):
    import construct as C
    refs = []
    for n in ours:
        d = ROOT / "art" / "output" / n / "frames"
        if d.exists():
            refs.append((f"ours {n}", {v: np.array(Image.open(d / f"{v}_0.png").convert("RGBA")) for v in VIEWS if (d / f"{v}_0.png").exists()}))
    for i in tibia:
        t = C.tibia_look(int(i), colours=TIBIA_GREY)
        refs.append((f"Tibia {i}", {v: C._canvas([np.asarray(t.frames[v][0])], 64)[0] for v in VIEWS}))
    return refs


def crop(a, f, size=20):
    """A square of the picture round the face (or the top of the figure when none was found), on plain grey."""
    if f:
        x0, y0, x1, y1 = f["box"]
        cx, cy = (x0 + x1) // 2 - 1, (y0 + y1) // 2 - 3            # the face a little below the middle, hair or hat above it
    else:
        ys, xs = np.nonzero(a[..., 3] > 0)
        cx, cy = int(xs.mean()), int(ys.min()) + size // 2
    x, y = max(0, min(a.shape[1] - size, cx - size // 2)), max(0, min(a.shape[0] - size, cy - size // 2))
    g = Image.new("RGBA", (a.shape[1], a.shape[0]), (128, 128, 128, 255))
    g.alpha_composite(Image.fromarray(a))
    return g.convert("RGB").crop((x, y, x + size, y + size))


def check(subjects, refs, boxes=None, out=None):
    """Prints the report, writes the picture, returns the list of faults."""
    boxes, faults, table = boxes or {}, [], {}
    everyone = [(n, v, True) for n, v in subjects] + [(n, v, False) for n, v in refs]
    for name, views, mine in everyone:
        for v in VIEWS:
            if v in views:
                table[name, v] = find_face(views[v], boxes.get((name, v)))
    for v in VIEWS:
        print(f"\n== facing {v} ==")
        ref = [table[n, v] for n, _, mine in everyone if not mine and table.get((n, v))]
        med = lambda k: float(np.median([k(f) for f in ref])) if ref else 0.0
        for name, views, mine in everyone:
            if v not in views:
                continue
            f = table[name, v]
            print(f"  {name:<22}{words(f)}")
            if not mine:
                continue
            if not f and v == "W" and not ref:
                print("      (Tibia's outfits show no face facing west either: the head is seen from behind)")
                continue
            if not f:
                faults.append(f"{name} {v}: NO FACE FOUND (name it with --box if it is there)")
                continue
            if ref:
                if f["pixels"] < med(lambda q: q["pixels"]) * 0.6:
                    print(f"      LOOK: {f['pixels']} px of skin against {med(lambda q: q['pixels']):.0f} in the others' middle: the face is small or covered")
                if len(f["tones"]) < min(len(q["tones"]) for q in ref):
                    print(f"      LOOK: {len(f['tones'])} skin tones; the others have {min(len(q['tones']) for q in ref)} to {max(len(q['tones']) for q in ref)}")
                want = round(med(lambda q: len(q["eyes"])))
                if v != "S" and len(f["eyes"]) > 1:
                    print(f"      LOOK: {len(f['eyes'])} eyes in a side view: facing {v} shows one eye at most (east is not south)")
                if len(f["eyes"]) != want:
                    print(f"      LOOK: {len(f['eyes'])} eye(s) found; the others show {want}")
                if abs(f["head"][1] - med(lambda q: q["head"][1])) > 3:
                    print(f"      LOOK: head {f['head'][1]} tall against {med(lambda q: q['head'][1]):.0f}")
                if abs(f["face"][0] - med(lambda q: q["face"][0])) > 2:
                    print(f"      LOOK: face {f['face'][0]} wide against {med(lambda q: q['face'][0]):.0f}")
    print("\n== the same skin in every view? ==")
    for name, views, mine in everyone:
        mids = {v: table[name, v]["mid"] for v in VIEWS if table.get((name, v))}
        if len(mids) < 2:
            print(f"  {name:<22}{'one view only' if mids else 'no face found'}")
            continue
        gap = max(float(np.linalg.norm(np.subtract(a, b))) for a in mids.values() for b in mids.values())
        line = f"  {name:<22}" + "  ".join(f"{v} {hexc(c)}" for v, c in mids.items()) + f"   furthest apart {gap:.0f}"
        if gap > SKIN_GAP:
            line += "   SKIN DIFFERS"
            if mine:
                faults.append(f"{name}: SKIN DIFFERS between views (" + ", ".join(f"{v} {hexc(c)}" for v, c in mids.items()) + ")")
        print(line)
    if out:
        Z, S, PAD = 8, 20, 6
        cw, ch = S * Z + PAD, S * Z + S + 22
        W = Image.new("RGB", (60 + cw * len(everyone), 26 + ch * len(VIEWS)), (40, 40, 46))
        d = ImageDraw.Draw(W)
        try:
            font = ImageFont.truetype("arial.ttf", 13)
        except OSError:
            font = ImageFont.load_default()
        for j, (name, views, mine) in enumerate(everyone):
            d.text((60 + j * cw + 2, 5), name[:24], font=font, fill=(255, 230, 120) if mine else "white")
            for i, v in enumerate(VIEWS):
                if v not in views:
                    continue
                c = crop(views[v], table[name, v], S)
                x, y = 60 + j * cw, 26 + i * ch
                W.paste(c, (x, y))                                 # game size first
                W.paste(c.resize((S * Z, S * Z), 0), (x, y + S + 4))
        for i, v in enumerate(VIEWS):
            d.text((6, 26 + i * ch + 40), f"facing {v}", font=font, fill="white")
        out.parent.mkdir(parents=True, exist_ok=True)
        W.save(out)
        print("\nwrote", out)
    print("\nRESULT:", "FAIL" if faults else "no fault found (now look at the picture: par with Tibia's is judged by eye)")
    for f in faults:
        print("  ", f)
    return faults


def _figure(skin, eyes, shade=None):
    """A made-up head and body for the selftest: a 9 x 7 face at (26, 12) with the eyes given."""
    a = np.zeros((64, 64, 4), np.uint8)
    a[8:40, 22:40] = (40, 60, 150, 255)                            # hood and body
    a[12:19, 26:35] = (*skin, 255)
    if shade:
        a[17:19, 26:35] = (*shade, 255)
    for x, y in eyes:
        a[y, x] = (20, 16, 16, 255)
    return a


def selftest():
    import contextlib
    import io
    skin, shade = (224, 168, 128), (186, 126, 92)
    good = {"E": _figure(skin, [(32, 14)], shade), "S": _figure(skin, [(28, 14), (32, 14)], shade), "W": _figure(skin, [(28, 14)], shade)}
    f = find_face(good["S"])
    assert f and f["box"] == (26, 12, 34, 18), f
    assert [(x, y) for x, y, _ in f["eyes"]] == [(28, 14), (32, 14)], f["eyes"]
    assert len(f["tones"]) == 2 and f["face"] == (9, 7) and f["head"] == (18, 11), f
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert check([("good", good)], [("ref", good)]) == []
        bad = dict(good, E=_figure((120, 78, 52), [(32, 14)]))      # planted: the east view in another skin
        got = check([("planted skin", bad)], [("ref", good)])
        assert len(got) == 1 and "SKIN DIFFERS" in got[0], got
        none = dict(good, S=_figure((40, 60, 150), []))            # planted: a south view with no face at all
        got = check([("planted blank", none)], [("ref", good)])
        assert any("NO FACE FOUND" in g for g in got), got
        flat = dict(good, S=_figure(skin, []))                     # planted: a flat patch with no eyes
        check([("planted flat", flat)], [("ref", good)])
    text = buf.getvalue()
    assert "0 eye(s) found; the others show 2" in text and "1 skin tones" in text, text
    print("facecheck selftest: passed (face box, eyes, tones and sizes read; a planted second skin, a blank face and a flat face are all caught)")


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    if argv[0] == "selftest":
        return selftest()
    subjects, tibia, ours, boxes, mode = [], [], [], {}, None
    for a in argv:
        if a in ("--tibia", "--ours", "--box"):
            mode = a
        elif mode == "--tibia":
            tibia.append(int(a))
        elif mode == "--ours":
            ours.append(a)
        elif mode == "--box":
            n, v, b = a.split(":")
            boxes[n, v] = tuple(int(q) for q in b.split(","))
        else:
            subjects.append(load_subject(a))
    tibia, ours = tibia or list(TIBIA), ours or list(OURS)
    if len(tibia) < 3:
        raise SystemExit("at least three Tibia outfits (the rule in art/CLAUDE.md)")
    out = OUT / ("_".join(n for n, _ in subjects) + ".png")
    faults = check(subjects, references(tibia, ours), boxes, out)
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
