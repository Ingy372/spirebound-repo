"""Self-test of the pixel workbench (python art/workbench/bench.py selftest).

Covers every point of docs/superpowers/specs/2026-12-06-pixel-workbench-design.md section 12 on small made-up
sprites in a temporary folder (the real repo is never touched): the grid round trip, every operation, anchoring
through 1 and 2 pixel moves, survival of a re-render, stale detection, each lint fault when planted, the frozen
refusal, and that no edit path reads from .local/artref.
"""
from __future__ import annotations

import builtins
import io
import json
import os
import shutil
import tempfile
import traceback
from pathlib import Path

import numpy as np
from PIL import Image

OUTLINE = (30, 20, 17)
RAMPS = {
    "body": [(40 + 20 * t, 50 + 20 * t, 120 + 15 * t) for t in range(8)],
    "head": [(120 + 15 * t, 80 + 12 * t, 60 + 8 * t) for t in range(8)],
    "arm": [(30 + 10 * t, 100 + 18 * t, 40 + 8 * t) for t in range(8)],
    "eye": [(18, 11, 10)],
}
BODY_T, HEAD_T, ARM_T = [1, 3, 5, 7], [3, 5, 7], [3, 5]


def figure(d, f, head_dx=0, head_dy=0, head_tone=None):
    """A small made-up figure: body, a head that bobs, an arm that swings, a dark outline round everything."""
    parts = np.full((64, 64), "", object)
    tone = np.zeros((64, 64), int)
    for y in range(30, 50):
        for x in range(26, 38):
            parts[y, x], tone[y, x] = "body", BODY_T[((x - 26) // 3) % 4]
    bob = f % 2
    for y in range(20 + bob + head_dy, 29 + bob + head_dy):
        for x in range(28 + head_dx, 36 + head_dx):
            parts[y, x] = "head"
            tone[y, x] = head_tone if head_tone is not None else HEAD_T[((x - 28 - head_dx) // 3) % 3]
    swing = (f % 3) - 1 if f else 0
    for y in range(31 + swing, 45 + swing):
        for x in range(39, 42):
            parts[y, x], tone[y, x] = "arm", ARM_T[(y // 4) % 2]
    img = np.zeros((64, 64, 4), np.uint8)
    for y, x in zip(*np.nonzero(parts != "")):
        img[y, x] = (*RAMPS[parts[y, x]][tone[y, x]], 255)
    fig = parts != ""
    pad = np.pad(fig, 1)
    ring = ~fig & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    img[ring] = (*OUTLINE, 255)
    if d == "W":
        img = img[:, ::-1].copy()
    return img


def render(root, name, **kw):
    """Stand-in for a render: writes fresh frames the way pixelize.py does."""
    fd = root / "art" / "output" / name / "frames"
    fd.mkdir(parents=True, exist_ok=True)
    for d in "NESW":
        for f in range(9):
            Image.fromarray(figure(d, f, **kw), "RGBA").save(fd / f"{d}_{f}.png")


def build_world(root):
    (root / "art" / "pipeline").mkdir(parents=True)
    pal = {"shared": {"outline": list(OUTLINE)},
           "ramps": {n: {p: [list(c) for c in r] for p, r in RAMPS.items()} for n in ("benchtest", "benchtwo")}}
    (root / "art" / "pipeline" / "palette.json").write_text(json.dumps(pal))
    (root / "art" / "APPROVED.txt").write_text("# frozen\nsomething_else\n")
    for name in ("benchtest", "benchtwo", "benchanchor", "benchsmooth"):
        out = root / "art" / "output" / name
        out.mkdir(parents=True)
        meta = {"name": name, "parts": ["none", "body", "head", "arm", "eye"], "walk_frames": 8,
                "palette": "benchtwo" if name == "benchtwo" else "benchtest", "order": list("NESW"),
                "rules": {"finish": "pixel", "tones": [1, 3, 5, 7]}}
        (out / "meta.json").write_text(json.dumps(meta))
        render(root, name)
    ref = root / ".local" / "artref"
    ref.mkdir(parents=True)
    rng = np.random.default_rng(1)
    sheet = np.zeros((256, 576, 4), np.uint8)
    sheet[..., :3] = rng.integers(0, 255, (256, 576, 3))
    sheet[..., 3] = 255
    Image.fromarray(sheet, "RGBA").save(ref / "ref_knight.png")


def run(B):
    real = B.ROOT
    tmp = Path(tempfile.mkdtemp(prefix="bench_selftest_"))
    results = []

    def check(label, ok, detail=""):
        results.append((label, bool(ok)))
        print(f"  {'PASS' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail and not ok else ""))

    def refused(fn, *a, **k):
        try:
            fn(*a, **k)
        except B.Refused as err:
            return str(err)
        return None

    def rgb_at(name, key, x, y):
        a = np.array(Image.open(B.OUT / name / "frames" / f"{key}.png").convert("RGBA"))
        return tuple(int(v) for v in a[y, x])

    def col(part, t):
        return (*RAMPS[part][t], 255)

    quiet = io.StringIO()
    try:
        B.set_root(tmp)
        build_world(tmp)
        sp = B.Sprite("benchtest")
        L = sp.part_letter
        print("bench selftest (made-up sprites in a temporary folder)")

        # -------------------------------------------------- reading
        base = sp.current()
        check("a clean made-up sprite has no lint faults", not B.lint_all(sp, base),
              str(B.lint_all(sp, base)[:3]))
        ok = True
        for k, img in base.items():
            cells = B.parse_grid(B.grid_text(sp, k, img, full=True))
            codes = np.full((64, 64), B.EMPTY, object)
            for (x, y), c in cells.items():
                codes[y, x] = c
            ok &= len(cells) == 64 * 64 and np.array_equal(sp.encode(codes), img)
        check("grid -> text -> grid is exact on every frame (36 frames)", ok)
        g = B.grid_text(sp, "S_0", base["S_0"])
        check("the grid has rulers and a legend naming parts and colours",
              "  x| " in g and "legend:" in g and "body tone 1" in g and "#" + B.hexrgb(RAMPS["body"][1]) in g)

        # -------------------------------------------------- grid -> edit -> grid
        b7 = L["body"] + "7"
        B.make_edit(sp, "S_0", [{"op": "set", "x": 27, "y": 32, "c": b7}], "grid round trip")
        sp = B.Sprite("benchtest")
        after = sp.current()["S_0"]
        c_before = B.parse_grid(B.grid_text(sp, "S_0", base["S_0"], full=True))
        c_after = B.parse_grid(B.grid_text(sp, "S_0", after, full=True))
        diff = [p for p in c_before if c_before[p] != c_after[p]]
        check("set one pixel: the grid shows exactly that code there and nothing else changed",
              diff == [(27, 32)] and c_after[27, 32] == b7, str(diff))
        B.main(["undo", "benchtest"])
        sp = B.Sprite("benchtest")
        check("undo gives back the rendered frames exactly",
              all(np.array_equal(sp.current()[k], base[k]) for k in base))
        lines = B.grid_text(sp, "S_0", base["S_0"]).splitlines()
        xs = [int(t) for t in lines[1].split("|")[1].split()]
        for i, ln in enumerate(lines):
            if ln.startswith(" 40|"):
                toks = ln.split("|")[1].split()
                toks[xs.index(30)] = L["body"] + "0"
                lines[i] = " 40| " + " ".join(toks)
        gp = tmp / "edited_grid.txt"
        gp.write_text("\n".join(lines))
        with _redirect(quiet):
            rc = B.main(["edit", "benchtest", "--frames", "S_0", "--grid", str(gp), "--note", "grid file test (tones)"])
        check("edit --grid: a cell changed in the text grid is drawn exactly",
              rc == 0 and rgb_at("benchtest", "S_0", 30, 40) == col("body", 0))
        B.main(["undo", "benchtest"])

        # -------------------------------------------------- every operation
        def op_test(label, frames, ops, note, test):
            s = B.Sprite("benchtest")
            try:
                B.make_edit(s, frames, ops, note)
            except B.Refused as err:
                check(label, False, str(err)[:200])
                return
            s = B.Sprite("benchtest")
            cur = s.current()
            check(label, test(s, cur))
            with _redirect(quiet):
                B.main(["undo", "benchtest"])

        op_test("set", "S_1", [{"op": "set", "x": 30, "y": 41, "c": "body:7"}], "op test",
                lambda s, c: tuple(c["S_1"][41, 30]) == col("body", 7))
        op_test("line", "S_1", [{"op": "line", "x0": 27, "y0": 35, "x1": 34, "y1": 35, "c": L["body"] + "5"}],
                "op test", lambda s, c: all(tuple(c["S_1"][35, x]) == col("body", 5) for x in range(27, 35)))
        op_test("rect (filled and outline only)", "S_1",
                [{"op": "rect", "x": 27, "y": 40, "w": 3, "h": 2, "c": "body:7"},
                 {"op": "rect", "x": 30, "y": 42, "w": 4, "h": 4, "c": "body:1", "fill": False}], "op test",
                lambda s, c: all(tuple(c["S_1"][y, x]) == col("body", 7) for y in (40, 41) for x in (27, 28, 29))
                and tuple(c["S_1"][42, 30]) == col("body", 1) and tuple(c["S_1"][43, 31]) == tuple(base["S_1"][43, 31]))
        op_test("fill (flood)", "S_1", [{"op": "fill", "x": 26, "y": 31, "c": "body:0"}], "op test",
                lambda s, c: int((c["S_1"] == np.array(col("body", 0), np.uint8)).all(-1).sum()) == 60)
        op_test("replace inside a region", "S_1",
                [{"op": "replace", "x": 26, "y": 30, "w": 12, "h": 5, "from": "body:3", "to": "body:5"}], "op test",
                lambda s, c: not (c["S_1"][30:35, 26:38] == np.array(col("body", 3), np.uint8)).all(-1).any()
                and (c["S_1"][35:50, 26:38] == np.array(col("body", 3), np.uint8)).all(-1).any())
        op_test("shift a region by whole pixels", "S_1",
                [{"op": "shift", "x": 39, "y": 31, "w": 3, "h": 14, "dx": 0, "dy": 1}], "op test (outline, gap)",
                lambda s, c: c["S_1"][31, 40, 3] == 0 and tuple(c["S_1"][45, 40]) == tuple(base["S_1"][44, 40]))
        s = B.Sprite("benchtest")
        B.make_edit(s, "S_3", [{"op": "set", "x": 27, "y": 31, "c": "body:7"}], "source for the copy test")
        op_test("copy from another frame of the same sprite", "S_1",
                [{"op": "copy", "from": "S_3", "x": 27, "y": 31, "w": 1, "h": 1, "to_x": 30, "to_y": 40}],
                "op test", lambda s, c: tuple(c["S_1"][40, 30]) == col("body", 7))
        B.main(["undo", "benchtest"])
        s = B.Sprite("benchtest")
        B.make_edit(s, "E_2", [{"op": "set", "x": 30, "y": 40, "c": "body:7"}], "source for the mirror test")
        s = B.Sprite("benchtest")
        eL, eT, eR, eB = s.bbox(s.base()["E_2"])
        wL, wT, wR, wB = s.bbox(s.base()["W_2"])
        op_test("mirror east onto west", "W_2", [{"op": "mirror", "from": "E"}], "op test",
                lambda s, c: tuple(c["W_2"][40, wL + (eR - 30)]) == col("body", 7)
                and np.array_equal(c["W_2"], c["E_2"][:, ::-1]))
        B.main(["undo", "benchtest"])
        op_test("erase", "S_1", [{"op": "erase", "x": 30, "y": 40}], "op test (gap, outline)",
                lambda s, c: c["S_1"][40, 30, 3] == 0)
        op_test("an edit on a whole direction reaches all nine frames", "N",
                [{"op": "set", "x": 30, "y": 41, "c": "body:7"}], "op test",
                lambda s, c: all(tuple(c[f"N_{f}"][41, 30]) == col("body", 7) for f in range(9)))

        # -------------------------------------------------- colours only from the sprite's own ramps
        s = B.Sprite("benchtest")
        check("a colour that is not in the sprite's ramps is refused",
              refused(B.make_edit, s, "S_1", [{"op": "set", "x": 30, "y": 40, "c": "#ff00ff"}], "x") and
              refused(B.make_edit, s, "S_1", [{"op": "set", "x": 30, "y": 40, "c": "body:9"}], "x"))
        with _redirect(quiet):
            rc2 = B.main(["palette", "add", "benchtest", "ff00ff", "--reason", "self-test glow"])
        s = B.Sprite("benchtest")
        check("palette add (with a reason) makes a new colour usable as +0",
              rc2 == 0 and s.colour("+0") == "extra:0" and not refused(
                  B.make_edit, s, "S_1", [{"op": "set", "x": 30, "y": 40, "c": "+0"}], "extra colour test (a lone stray pixel)")
              and rgb_at("benchtest", "S_1", 30, 40) == (255, 0, 255, 255))
        B.main(["undo", "benchtest"])

        # -------------------------------------------------- the guard
        def planted(kind, change, keys=("S_0",)):
            s = B.Sprite("benchtest")
            fr = {k: v.copy() for k, v in s.base().items()}
            change(fr)
            got = {f[0] for f in B.lint_all(s, {k: fr[k] for k in fr}, list(keys))}
            check(f"lint catches a planted {kind}", kind in got, str(got))

        def put(key, x, y, c):
            return lambda fr: fr[key].__setitem__((y, x), np.array(c, np.uint8))

        planted("stray", put("S_0", 30, 40, col("arm", 3)))
        planted("gap", put("S_0", 25, 35, col("body", 5)))
        planted("off-ramp", put("S_0", 30, 40, (1, 2, 3, 255)))

        def five_tones(fr):
            fr["S_0"][40, 30] = col("body", 0)
            fr["S_0"][40, 31] = col("body", 0)
        planted("tones", five_tones)
        planted("crossing", put("S_0", 38, 35, col("body", 5)))

        def unmirrored(fr):                 # the west view's head and arm painted as body
            w = fr["W_1"]
            for c in RAMPS["head"] + RAMPS["arm"]:
                w[(w[..., :3] == np.array(c)).all(-1) & (w[..., 3] > 0)] = col("body", 5)
        planted("mirror", unmirrored, ("E_1", "W_1"))
        s = B.Sprite("benchtest")
        r1 = refused(B.make_edit, s, "S_4", [{"op": "set", "x": 24, "y": 40, "c": "body:5"}], "make it wider")
        r2 = refused(B.make_edit, s, "S_4", [{"op": "set", "x": 24, "y": 40, "c": "body:5"}],
                     "make it wider (outline, gap and stray meant)")
        check("an edit that changes the outline is refused unless its note says so",
              r1 and "outline" in r1 and r2 is None, f"{r1} / {r2}")
        B.main(["undo", "benchtest"])
        s = B.Sprite("benchtest")
        r = refused(B.make_edit, s, "S_4", [{"op": "set", "x": 30, "y": 40, "c": "arm:3"}], "an arm pixel")
        check("an edit that adds a stray pixel is refused, naming the fault", r and "stray" in r, str(r))

        # -------------------------------------------------- anchoring, re-render, stale
        sa = B.Sprite("benchanchor")
        o0 = sa.origin("S_0", "head")
        B.make_edit(sa, "S", [{"op": "set", "x": o0[0] + 2, "y": o0[1] + 3, "c": "eye:0"}],
                    "an eye on the head", anchor="head")

        def eyes_follow(dx, dy):
            s = B.Sprite("benchanchor")
            ok = True
            for f in range(9):
                hx, hy = 28 + dx, 20 + (f % 2) + dy
                ok &= rgb_at("benchanchor", f"S_{f}", hx + 2, hy + 3) == col("eye", 0)
            return ok and not s.compose()[1]

        check("an anchored edit follows the head through the bob of the walk (9 frames)", eyes_follow(0, 0))
        render(tmp, "benchanchor")
        with _redirect(quiet):
            B.main(["apply", "benchanchor"])
        check("a touch-up survives a re-render (render, then apply)", eyes_follow(0, 0))
        for dx, dy, label in ((1, 0, "1 pixel"), (0, 2, "2 pixels")):
            render(tmp, "benchanchor", head_dx=dx, head_dy=dy)
            with _redirect(quiet):
                B.main(["apply", "benchanchor"])
            check(f"after the model moves the head {label}, the eye follows it", eyes_follow(dx, dy))
        with _redirect(quiet):
            B.main(["apply", "benchanchor"])
        check("apply twice in a row changes nothing (the base is kept)", eyes_follow(0, 2))
        render(tmp, "benchanchor", head_tone=0)
        buf = io.StringIO()
        with _redirect(buf):
            B.main(["apply", "benchanchor"])
        s = B.Sprite("benchanchor")
        stale = s.compose()[1]
        pics = list((B.BENCH_OUT / "benchanchor").glob("stale_edit*_S_*.png"))
        check("a changed underlay is reported stale, with a picture, and not applied",
              len(stale) == 9 and "STALE" in buf.getvalue() and len(pics) == 9
              and rgb_at("benchanchor", "S_0", 30, 23) == col("head", 0))

        # -------------------------------------------------- frozen
        ap = tmp / "art" / "APPROVED.txt"
        ap.write_text(ap.read_text() + "benchtest\n")
        s = B.Sprite("benchtest")
        r = refused(B.make_edit, s, "S_1", [{"op": "set", "x": 30, "y": 41, "c": "body:7"}], "frozen?")
        with _redirect(quiet):
            ra = B.main(["undo", "benchtest"])
        os.environ["FORCE"] = "1"
        try:
            r2 = refused(B.make_edit, B.Sprite("benchtest"), "S_1",
                         [{"op": "set", "x": 30, "y": 41, "c": "body:7"}], "Jay asked")
            with _redirect(quiet):
                B.main(["undo", "benchtest"])
        finally:
            del os.environ["FORCE"]
        ap.write_text("# frozen\nsomething_else\n")
        check("a frozen sprite is refused (edit and undo) unless FORCE=1",
              r and "frozen" in r and ra == 1 and r2 is None, f"{r} {ra} {r2}")

        # -------------------------------------------------- the style book
        s = B.Sprite("benchtest")
        o = s.origin("S_0", "head")
        e = B.make_edit(s, "S,E", [{"op": "set", "x": o[0] + 2, "y": o[1] + 3, "c": "eye:0"}],
                        "eye for the book", anchor="head")
        with _redirect(quiet):
            r_nojay = B.main(["book", "add", "no_jay", "--sprite", "benchtest", "--edits", str(e["id"]),
                              "--rule", "x", "--jay", " "])
            rc = B.main(["book", "add", "test_eye", "--sprite", "benchtest", "--edits", str(e["id"]),
                         "--rule", "Eyes are one dark pixel, two down from the hair line.",
                         "--jay", "self-test words", "--piece"])
            B.main(["book", "list"])
            ru = B.main(["book", "use", "test_eye", "benchtwo", "--note", "self-test"])
        bd = B.BOOK_DIR / "test_eye"
        ok = rc == 0 and r_nojay == 1 and ru == 0 and (bd / "entry.json").exists() and \
            all((bd / f"{w}_{z}x.png").exists() for w in ("before", "after") for z in (6, 1)) and \
            "test_eye" in B.BOOK_MD.read_text(encoding="utf-8")
        check("book add keeps before/after, the ops, the rule and Jay's words (and needs his words)", ok)
        check("book use places an approved piece on another figure, following its head",
              all(rgb_at("benchtwo", f"{d}_{f}", 28 + 2, 20 + f % 2 + 3) == col("eye", 0)
                  for d in "SE" for f in range(9)))

        # -------------------------------------------------- nothing reads Tibia's art
        opened = []
        real_open, real_io, real_img = builtins.open, io.open, Image.open

        def spy(fn):
            def w(f, *a, **k):
                opened.append(str(f))
                return fn(f, *a, **k)
            return w
        builtins.open, io.open, Image.open = spy(real_open), spy(real_io), spy(real_img)
        try:
            with _redirect(quiet):
                s = B.Sprite("benchtest")
                B.make_edit(s, "S_1", [{"op": "copy", "from": "S_3", "x": 27, "y": 31, "w": 2, "h": 2,
                                        "to_x": 30, "to_y": 40}], "copy for the spy")
                B.make_edit(B.Sprite("benchtest"), "W_1", [{"op": "mirror", "from": "E"}], "mirror for the spy")
                B.main(["apply", "benchtest"])
                B.main(["undo", "benchtest"])
                B.main(["undo", "benchtest"])
                B.main(["book", "use", "test_eye", "benchtwo", "--note", "spy"])
                B.main(["undo", "benchtwo"])
                B.main(["grid", "benchtest", "S_0"])
                B.main(["lint", "benchtest"])
        finally:
            builtins.open, io.open, Image.open = real_open, real_io, real_img
        artref = str((tmp / ".local" / "artref").resolve()).lower()
        bad = [p for p in opened if artref in str(Path(p).resolve()).lower()]
        s = B.Sprite("benchtest")
        r_a = refused(B.make_edit, s, "S_1", [{"op": "copy", "from": "../../.local/artref/ref_knight", "x": 0,
                                               "y": 0, "w": 4, "h": 4, "to_x": 30, "to_y": 40}], "x")
        r_b = refused(B.make_edit, s, "S_1", [{"op": "copy", "from": "ref_knight.png", "x": 0, "y": 0, "w": 4,
                                               "h": 4, "to_x": 30, "to_y": 40}], "x")
        r_c = refused(B.load_png, tmp / ".local" / "artref" / "ref_knight.png")
        check("no edit, apply, undo, book or grid path opens .local/artref; copying from it is refused",
              opened and not bad and r_a and r_b and r_c, f"{bad[:3]} {r_a} {r_b} {r_c}")

        # -------------------------------------------------- tone smoothing (`smooth`)
        name = "benchsmooth"
        frames_before = {k: v.copy() for k, v in B.Sprite(name).current().items()}
        r_none = refused(B.cmd_smooth, _Args(name=name, parts="", strength=0.5))
        r_str = refused(B.cmd_smooth, _Args(name=name, parts="body", strength=0))
        r_part = refused(B.cmd_smooth, _Args(name=name, parts="tail", strength=0.5))
        check("smooth refuses to run without parts, without a strength, or on a part the sprite lacks",
              r_none and r_str and r_part, f"{r_none} {r_str} {r_part}")
        with _redirect(quiet):
            rc = B.cmd_smooth(_Args(name=name, parts="body", strength=0.8))
        sp2 = B.Sprite(name)
        same = all(np.array_equal(frames_before[k], v) for k, v in sp2.current().items())
        check("without --apply smooth only writes the before | after preview",
              rc == 0 and same and not sp2.touch["edits"] and (B.BENCH_OUT / name / "smooth_preview.png").exists())
        r_note = refused(B.cmd_smooth, _Args(name=name, parts="body", strength=0.8, apply=True))
        check("storing a smoothing needs a note", r_note)
        with _redirect(quiet):
            rc = B.cmd_smooth(_Args(name=name, parts="body", strength=0.8, apply=True, note="soften the body"))
        sp2 = B.Sprite(name)
        after = sp2.current()
        bt = lambda img: {tuple(int(v) for v in c) for c in img[(sp2.base_parts("S_0") == "body") & (img[..., 3] > 0)][:, :3]}
        before_t, after_t = bt(frames_before["S_0"]), bt(after["S_0"])
        ring = np.all(frames_before["S_0"][..., :3] == OUTLINE, axis=-1) & (frames_before["S_0"][..., 3] > 0)
        check("smoothing stores an edit and gives the body more tone steps", rc == 0 and len(sp2.touch["edits"]) == 1
              and len(after_t) > len(before_t), f"{len(before_t)} -> {len(after_t)}")
        check("every colour it writes is one of the part's own ramp tones",
              after_t <= {tuple(c) for c in RAMPS["body"]})
        check("the outline and the other parts are untouched",
              np.array_equal(after["S_0"][ring], frames_before["S_0"][ring])
              and all(np.array_equal(after[k][sp2.base_parts(k) != "body"], frames_before[k][sp2.base_parts(k) != "body"])
                      for k in ("S_0", "E_3")))
        moved = B.smooth_frame(sp2, "S_2", frames_before["S_2"], ["body"], 0.8)
        check("the same body gives the same result in every frame (nothing flickers)",
              np.array_equal(moved[30:50, 26:38], after["S_2"][30:50, 26:38])
              and np.array_equal(after["S_0"][30:50, 26:38], after["S_4"][30:50, 26:38]))
        render(tmp, name)
        with _redirect(quiet):
            B.main(["apply", name])
        check("a re-render gets the smoothing back, computed from the new pixels",
              np.array_equal(B.Sprite(name).current()["S_0"], after["S_0"]))
        dith = B.smooth_frame(sp2, "S_0", frames_before["S_0"], ["body"], 1.0, dither="edges")
        check("dither=edges stays inside the ramp and off the outline",
              bt(dith) <= {tuple(c) for c in RAMPS["body"]} and np.array_equal(dith[ring], frames_before["S_0"][ring]))

        # -------------------------------------------------- the looking commands run
        with _redirect(quiet):
            rcs = [B.main(["compare", "benchtest", "--ref", "ref_knight.png"]),
                   B.main(["motion", "benchtest", "S"]), B.main(["sheet", "benchtest"]),
                   B.main(["show", "benchtest", "S_0"]), B.main(["history", "benchanchor"]),
                   B.main(["lint", "benchtest"])]
        od = B.BENCH_OUT / "benchtest"
        check("compare, motion, sheet, show, history and lint run and write their pictures",
              rcs == [0] * 6 and all((od / n).exists() for n in ("compare_ref_knight.png", "motion_S.png",
                                                                  "benchtest_sheet.png", "walk_S_4x.gif",
                                                                  "show_S_0.png")), str(rcs))
        m = B.motion_pair(figure("S", 1), figure("S", 2))
        check("motion counts what appeared, vanished and stayed", m["appeared"] > 0 and m["vanished"] > 0
              and m["stayed"] > 0 and 0 < m["share"] < 1)
    except Exception:
        traceback.print_exc()
        results.append(("the self-test ran to the end", False))
    finally:
        B.set_root(real)
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [r for r in results if not r[1]]
    print(f"{len(results) - len(failed)} of {len(results)} checks passed" + ("" if failed else ": ALL PASS"))
    return 1 if failed else 0


class _Args:
    """Stand-in for the parsed command line of `smooth`."""

    def __init__(self, **kw):
        self.frames, self.gradient, self.light, self.dither = "all", 1.5, None, "none"
        self.include_edge, self.apply, self.note = False, False, None
        self.__dict__.update(kw)


class _redirect:
    """Send print output somewhere else for a moment."""

    def __init__(self, buf):
        self.buf = buf

    def __enter__(self):
        import sys
        self.old = sys.stdout
        sys.stdout = self.buf

    def __exit__(self, *a):
        import sys
        sys.stdout = self.old
