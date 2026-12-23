"""The apron hand pass through the pixel workbench (Jay, 2026-12-23: aprons read as "a box they are holding ... no
strings or details"). For one standing frame of an NPC wearing the kit apron it works out, from the render's part map:
  * the neck straps as one clean 1 px line in the strap's darkest tone where they cross the shirt;
  * the waist pinch: the apron's outline stepped in one pixel at each side of the waist, a bright tie end showing
    just outside it;
  * the hem: a light folded band on the last apron row, the outline under it.
It writes the operations as a workbench ops file and runs `bench.py edit` on the copy in art/output/<sprite>/ (so
the workbench records, checks and can undo them), then copies the frame back to .local/review/pl5/frames/<tag>/.

  python art/npckit/apronpass.py hesta_A S_0 [--dry]
"""
import json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
KIT = Path(__file__).resolve().parent
ROOT = KIT.parents[1]
WORK = ROOT / ".local" / "review" / "pl5"


def codes(sprite, frame):
    out = subprocess.run([sys.executable, str(ROOT / "art/workbench/bench.py"), "grid", sprite, frame, "--full"],
                         capture_output=True, text=True, cwd=ROOT).stdout
    m = {}
    for line in out.split("legend:")[-1].splitlines():
        g = re.match(r"\s+(\S\S)\s+.*#([0-9a-f]{6})", line)
        if g:
            m[tuple(int(g.group(2)[i:i + 2], 16) for i in (0, 2, 4))] = g.group(1)
    return m


def plan(tag, frame):
    d = frame[0]
    fr = WORK / "frames" / tag
    P = json.loads((fr / "parts.json").read_text())
    pm = np.load(fr / f"parts_{frame}.npy") if (fr / f"parts_{frame}.npy").exists() else np.load(fr / f"parts_{d}.npy")
    im = np.array(Image.open(fr / f"{frame}.png").convert("RGBA"))
    idx = {n: i for i, n in enumerate(P)}
    def mask(*names):
        return np.isin(pm, [idx[n] for n in names if n in idx])
    def lum(c):
        return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    OUT = (30, 20, 17)
    vis = im[..., 3] > 0
    # the stamped head is not the model's: nothing here may land on it
    sys.path.insert(0, str(KIT)); sys.path.insert(0, str(ROOT / "art/workbench"))
    import sketches, heads as HL
    key, vn = tag.rsplit("_", 1)
    h = sketches.S[key]["variants"][vn].get("head")
    if h:
        walk = json.loads((KIT / "walk_head_offsets.json").read_text())
        ddx, ddy = walk[d][int(frame[2:])]
        ox, oy = HL.L.ORIGIN[0] + ddx, HL.L.ORIGIN[1] + ddy
        for r, row in enumerate(HL.grid(d, h["pieces"])):
            for c, ch in enumerate(row):
                if ch != "." and 0 <= oy + r < 64 and 0 <= ox + c < 64:
                    vis[oy + r, ox + c] = False
                    for dy in (-1, 0, 1):                 # and its outline
                        for dx in (-1, 0, 1):
                            if 0 <= oy + r + dy < 64 and 0 <= ox + c + dx < 64:
                                vis[oy + r + dy, ox + c + dx] = False
    apron = mask("apron", "apron_fold") & vis
    tie = mask("tie") & vis
    torso = mask("torso", "vest")
    ed = {}
    tie &= vis
    cols = lambda m: sorted({tuple(im[y, x, :3]) for y, x in zip(*np.nonzero(m))}, key=lum)
    # 1. straps: tie pixels whose neighbours are shirt, drawn in the tie's darkest tone
    tc = cols(tie)
    if tc:
        dark = tc[0] if lum(tc[0]) > 20 else (tc[1] if len(tc) > 1 else tc[0])
        light = tc[-1]
        for y, x in zip(*np.nonzero(tie)):
            if y < 63 and (torso[y, x - 1] or torso[y, x + 1] or torso[y - 1, x] or torso[y + 1, x]):
                ed[(x, y)] = dark
    # the apron's rows
    ac = cols(apron)
    if not ac:
        return {}
    rows = [y for y in range(64) if apron[y].any()]
    widths = {y: (np.nonzero(apron[y])[0].min(), np.nonzero(apron[y])[0].max()) for y in rows}
    # 2. waist: the row where the skirt widens most from the row above (bib into skirt), stepped in, a tie end out
    best, wy = 0, None
    for y in rows[1:]:
        if y - 1 in widths:
            grow = (widths[y][1] - widths[y][0]) - (widths[y - 1][1] - widths[y - 1][0])
            if grow > best:
                best, wy = grow, y
    if wy is not None:
        x0, x1 = widths[wy]
        for x, sx in ((x0, -1), (x1, 1)):
            ed[(x, wy)] = OUT                             # the pinch: the edge steps in a pixel
            # a tie end only where it touches the figure's colour above or below (never a lone pixel)
            tx = x + sx
            touch = 0 <= tx < 64 and any(0 <= wy + q < 64 and im[wy + q, tx, 3] > 0 and tuple(im[wy + q, tx, :3]) != OUT
                                         and (tx, wy + q) not in ed for q in (-1, 1))
            if touch:
                ed[(x + sx, wy)] = light if tc else ac[-1]  # the tie end showing past the edge
                for nx, ny in ((x + 2 * sx, wy), (x + sx, wy - 1), (x + sx, wy + 1), (x + 2 * sx, wy - 1), (x + 2 * sx, wy + 1)):
                    if 0 <= nx < 64 and 0 <= ny < 64 and im[ny, nx, 3] == 0 and (nx, ny) not in ed:
                        ed[(nx, ny)] = OUT                # close the outline round the tie end
    # 3. hem: the lowest apron pixel of each column becomes a light fold, the pixel under it the outline
    hem_light = ac[min(len(ac) - 1, int(len(ac) * 0.75))]
    for x in range(64):
        ys = np.nonzero(apron[:, x])[0]
        if len(ys) and ys.max() >= rows[-1] - 3:
            y = ys.max()
            ed[(x, y)] = hem_light
            if y + 1 < 64 and not apron[y + 1, x]:
                ed[(x, y + 1)] = OUT
    return ed


def main():
    tag, which = sys.argv[1], sys.argv[2]
    sprite = "pl5hp_" + tag.lower()
    frames = [f"{d}_{i}" for d in "SENW" for i in range(9)] if which == "all" else which.split(",")
    for frame in frames:
        one(tag, sprite, frame)


def one(tag, sprite, frame):
    ed = plan(tag, frame)
    cm = codes(sprite, frame)
    ops = []
    for (x, y), c in sorted(ed.items()):
        c = tuple(int(v) for v in c)
        code = "##" if c == (30, 20, 17) else cm.get(c)
        if code is None:
            continue
        ops.append({"op": "set", "x": int(x), "y": int(y), "c": code})
    f = WORK / "apronpass" / f"{tag}_{frame}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(ops, indent=0))
    print(len(ops), "pixels planned ->", f)
    if "--dry" in sys.argv:
        return
    r = subprocess.run([sys.executable, str(ROOT / "art/workbench/bench.py"), "edit", sprite, "--frames", frame,
                        "--ops", str(f), "--note", "apron hand pass: straps as one line, waist pinch with tie ends, "
                        "a light folded hem (outline changed at the waist and the hem)"],
                       capture_output=True, text=True, cwd=ROOT)
    print(r.stdout.strip()[-900:], r.stderr.strip()[-600:])
    shutil.copy(ROOT / "art/output" / sprite / "frames" / f"{frame}.png", WORK / "frames" / tag / f"{frame}.png")


if __name__ == "__main__":
    main()
