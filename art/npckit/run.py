"""Render PL5 sketches: python run.py [key[_V] ...]  (PL5_TABLE=monsters for the human monsters).
Temporary art/output/pl5sk_* and art/models/pl5sk_*.blend are removed after their frames are copied to
.local/review/pl5/frames/. Heads come from the library (stamped after pixelize); props named in a variant's
"front" list are rendered again on their own and laid over the head (the held-prop layer)."""
import shutil, subprocess, sys
from pathlib import Path
KIT = Path(__file__).resolve().parent
WORK = KIT.parents[1] / ".local" / "review" / "pl5"   # frames, sheets and leg poses (local only)
ROOT = KIT.parents[1]
sys.path.insert(0, str(KIT))
import sketches, npkpal  # noqa
import numpy as np
from PIL import Image
sys.path.insert(0, str(ROOT / "art" / "workbench"))
import heads as HL
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def render(name, key, vn, extra):
    """Blender + pixelize one variant (extra: a python dict literal merged into it). Returns the frames folder."""
    (KIT / f"{name}.py").write_text(
        "import npckit, sketches\n"
        f"_v = dict(sketches.S[{key!r}]['variants'][{vn!r}]); _v.update({extra})\n"
        f"globals().update(npckit.module_globals({key!r}, {vn!r}, _v))\nNAME = PALETTE = {name!r}\n")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-expr", f"import sys; sys.path.insert(0, r'{KIT}')",
                        "--python", str(ROOT / "art/pipeline/render_creature.py"), "--", name],
                       cwd=ROOT, capture_output=True, text=True)
    errs = [l for l in r.stdout.splitlines() + r.stderr.splitlines() if "Error" in l or "Traceback" in l or 'File "' in l]
    if errs:
        return None, "RENDER FAILED:\n  " + "\n  ".join(errs[-8:])
    code = ("import sys; sys.path.insert(0, r'%s'); sys.path.insert(0, r'%s'); import pixelize, npkpal, sketches;"
            "pixelize.PALETTE['ramps'][%r] = npkpal.palette(sketches.S[%r]['variants'][%r]['colours']);"
            "import pxsave; pxsave.Creature(%r).run()") % (ROOT / "art/pipeline", KIT, name, key, vn, name)
    r2 = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    if r2.returncode:
        return None, "PIXELIZE FAILED: " + r2.stderr[-800:]
    return ROOT / "art/output" / name / "frames", None


def cleanup(name):
    shutil.rmtree(ROOT / "art/output" / name, ignore_errors=True)
    for b in (ROOT / "art/models").glob(f"{name}.blend*"):
        b.unlink()


# where the head sits in each walk frame relative to standing, measured from the model's own head (probe renders of
# the man build with and without it): the bob lifts it a pixel at the two passing frames
import json
WALK = json.loads((KIT / "walk_head_offsets.json").read_text())


def stamp_heads(dst, v, front_dir=None):
    h = v["head"]
    for f in sorted(dst.glob("?_*.png")):
        d, k = f.stem.split("_")
        dx, dy = WALK[d][int(k)]
        ox, oy = HL.L.ORIGIN[0] + dx, HL.L.ORIGIN[1] + dy
        a = np.array(Image.open(f).convert("RGBA"))
        HL.stamp(a, d, h["pieces"], origin=(ox, oy), hair=h.get("hair", "brown"), skin=h.get("skin", "fair"),
                 hat=h.get("hat", "linen"), feather=h.get("feather", "white"))
        if front_dir is not None and d in "SE" and (front_dir / f.name).exists():
            fr = np.array(Image.open(front_dir / f.name).convert("RGBA"))
            for r, row in enumerate(HL.grid(d, h["pieces"])):
                for c, ch in enumerate(row):
                    y, x = oy + r, ox + c
                    if ch != "." and 0 <= y < 64 and 0 <= x < 64 and fr[y, x, 3] > 0:
                        a[y, x] = fr[y, x]
        Image.fromarray(a).save(f)


def glow_core(dst):
    """A lit pane reads by its bright core (lead, 2026-12-23, on lanterns that read dark): a glow pixel with glow on
    all four sides becomes near-white, so a lantern or lamp shows a white-hot centre inside its amber pane."""
    P = json.loads((dst / "parts.json").read_text())
    if "glow" not in P:
        return
    gi = P.index("glow")
    for f in sorted(dst.glob("?_*.png")):
        d, k = f.stem.split("_")
        pf = dst / f"parts_{d}_{k}.npy"
        if not pf.exists():
            continue
        g = np.load(pf) == gi
        core = g.copy()
        core[1:, :] &= g[:-1, :]; core[:-1, :] &= g[1:, :]; core[:, 1:] &= g[:, :-1]; core[:, :-1] &= g[:, 1:]
        core[0, :] = core[-1, :] = False; core[:, 0] = core[:, -1] = False
        if core.any():
            a = np.array(Image.open(f).convert("RGBA"))
            a[core & (a[:, :, 3] > 0)] = (255, 252, 232, 255)
            Image.fromarray(a).save(f)


want = sys.argv[1:]
out = WORK / "frames"
for key, npc in sketches.S.items():
    for vn, v in npc["variants"].items():
        tag = f"{key}_{vn}"
        if want and key not in want and tag not in want:
            continue
        name = f"pl5sk_{key}_{vn}".lower()
        src, err = render(name, key, vn, "{}")
        if err:
            print(tag, err); cleanup(name); continue
        dst = out / tag
        dst.mkdir(parents=True, exist_ok=True)
        for f in list(src.glob("*.png")) + list(src.glob("parts*")):
            shutil.copy(f, dst / f.name)
        cleanup(name)
        # "views": a different set of props in some directions (Rhen's horn hides behind him facing east, so the
        # east view carries the bow alone); those directions' frames and part map come from a second render
        for dirs, change in v.get("views", {}).items():
            vname = name + "_v"
            vsrc, err = render(vname, key, vn, repr(change))
            if err:
                print(tag, "view layer:", err)
            else:
                for d in dirs:
                    for f in list(vsrc.glob(f"{d}_*.png")) + list(vsrc.glob(f"parts_{d}.npy")):
                        shutil.copy(f, dst / f.name)
            cleanup(vname)
        front_dir = None
        if v.get("front") and "head" in v:
            fname = name + "_f"
            fsrc, err = render(fname, key, vn, repr({"only": v["front"]}))
            if err:
                print(tag, "front layer:", err)
            else:
                front_dir = dst / "front"
                front_dir.mkdir(exist_ok=True)
                for f in fsrc.glob("?_*.png"):
                    shutil.copy(f, front_dir / f.name)
            cleanup(fname)
        glow_core(dst)
        if "head" in v and not v["head"].get("skip"):
            stamp_heads(dst, v, front_dir)
        print(tag, "ok")
for f in KIT.glob("pl5sk_*.py"):
    f.unlink()
