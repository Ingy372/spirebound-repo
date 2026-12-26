#!/usr/bin/env python3
"""Turn an outfit's addon renders into Tibia-style addon overlays (Jay, 2026-11-25: base outfit, addon 1, addon 2).

  python art/pipeline/addon_overlay.py vanguard
  python art/pipeline/addon_overlay.py ranger --draft     (drafts <base>_n1 / <base>_n2: overlays and preview only)

For each addon model <base>_a1 / <base>_a2 (art/models/, rendered like any sprite: the whole figure WITH the addon)
this keeps only the pixels that differ from the approved base frames and writes art/output/<base>_aN/overlay/.
In the game the client draws the base, then the overlay of every addon the player owns, on top.
Also writes art/output/<base>_addons_preview.png (on plain grey) and walk_S/E/N/W_4x.gif with both addons on,
for Jay to judge. The base is never re-rendered (approved sprites are frozen).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

ART = Path(__file__).resolve().parent.parent
OUT = ART / "output"
GREY = (196, 194, 188, 255)
DIRS = ("S", "E", "N", "W")
CONF = json.loads((ART / "addons" / "addons.json").read_text(encoding="utf-8")) if (ART / "addons" / "addons.json").exists() else {}


def overlay(base: Image.Image, full: Image.Image) -> Image.Image:
    diff = ImageChops.difference(base, full).convert("RGBA")
    mask = Image.eval(diff.convert("L").point(lambda v: 255 if v else 0), lambda v: v)
    alpha_diff = ImageChops.difference(base.getchannel("A"), full.getchannel("A"))
    mask = ImageChops.lighter(mask, alpha_diff.point(lambda v: 255 if v else 0))
    out = Image.new("RGBA", full.size, (0, 0, 0, 0))
    out.paste(full, (0, 0), mask)
    return out


def addons_of(base: str, tag: str = "a") -> list[str]:
    """tag "a": the addons in the game; tag "n": drafts of new ones (<base>_n1, <base>_n2), never packed."""
    return [f"{base}_{tag}{k}" for k in (1, 2) if (OUT / f"{base}_{tag}{k}" / "frames").exists() or "hand" in CONF.get(f"{base}_{tag}{k}", {})]


# ---- the 2026-12-08 addons (Jay: "a nice a style upgrade that people chase after"): settings in art/addons/addons.json
# "keep_head": a rendered body addon is cut against the base's RAW render (art/output/<base>/bench_base), so the
#              hand-made head stored as touch-ups is never repainted by the model, and facing south, east and west no
#              addon pixel lands on the head.
# "frozen":    an approved addon whose render is older than today's base (the 2026-11 horn, grimoire and owl): its
#              stored overlay is used as it is and never rebuilt from the render.
# "cut_raw":   as keep_head, but the addon may lie over the head's edge (the owl on the shoulder): nothing is held back.
# "hand":      a headpiece drawn by hand as text patterns (art/addons/<hand>/S.helm, E.helm, N.helm; west is east
#              mirrored unless W.helm exists) and moved with the head in every frame ("shifts"); no render at all.
HEAD = {"hair", "skin", "eye", "brow", "nose", "strand"}


def _np(path):
    import numpy as np
    return np.array(Image.open(path).convert("RGBA"))


def _sprite(base, _c={}):
    if base not in _c:
        sys.path.insert(0, str(ART / "workbench"))
        import bench
        _c[base] = bench.Sprite(base)
    return _c[base]


def head_mask(base: str, key: str):
    """The hand-made head on today's frame: hair and skin inside the hair's box, and the outline round them."""
    import numpy as np
    from scipy import ndimage
    sp = _sprite(base)
    now = _np(OUT / base / "frames" / f"{key}.png")
    parts = sp.parts_of(sp.codes(now, key))
    hp = np.isin(parts, list(HEAD))
    ys, xs = np.nonzero(parts == "hair")
    box = np.zeros(hp.shape, bool)
    if len(ys):
        box[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3] = True
    hp &= box                                   # hands are skin too: keep to the head's box
    ring = ndimage.binary_dilation(hp, structure=np.ones((3, 3))) & (parts == "#") & box
    return hp | ring, parts


def render_overlay(base: str, name: str, key: str):
    import numpy as np
    full = _np(OUT / name / "frames" / f"{key}.png")
    raw_p = OUT / base / "bench_base" / f"{key}.png"
    raw = _np(raw_p if raw_p.exists() else OUT / base / "frames" / f"{key}.png")
    m = (full != raw).any(-1) & (full[..., 3] > 0)
    if key[0] != "N" and not CONF.get(name, {}).get("cut_raw"):
        m &= ~head_mask(base, key)[0]
    ov = np.zeros_like(full)
    ov[m] = full[m]
    return Image.fromarray(ov)


def _pattern(folder: Path, d: str, colour) -> dict:
    px = {}
    for ln in (folder / f"{d}.helm").read_text(encoding="utf-8").splitlines():
        if ln.lstrip().startswith("# ") or not ln.strip():
            continue
        t = ln.split()
        y, x = int(t[0]), int(t[1])
        for j, c in enumerate(t[2:]):
            if c != "--":
                px[(x + j, y)] = colour(c)
    return px


def _fit_to_frame(base, key, ov, conf, outline):
    """For a piece that replaces part of the head's own covering (the Ranger's hood thrown back: hair drawn where
    the hood was). The figure is rendered afresh in every walk frame, so its edge shifts by a pixel here and there:
    - "reveals": parts of the frame the piece must never hide (the face); its pixels there are dropped;
    - "closes": a part (the hood) that must not show beside the piece inside "close_box" (per view, x0 y0 x1 y1):
      such pixels next to the piece are painted "close_fill", or the outline colour where they are the figure's edge."""
    import numpy as np
    sp = _sprite(base)
    now = _np(OUT / base / "frames" / f"{key}.png")
    parts = sp.parts_of(sp.codes(now, key))
    if conf.get("reveals") and key[0] in conf.get("reveal_views", "SENW"):
        ov[np.isin(parts, conf["reveals"])] = 0
    if conf.get("closes"):
        boxes = conf["close_box"][key[0]]
        boxes = boxes if isinstance(boxes[0], list) else [boxes]
        fill = tuple(conf["close_fill"]) + (255,)
        solid = now[..., 3] > 0
        for _ in range(2):
            cov = ov[..., 3] > 0
            for x0, y0, x1, y1 in boxes:
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        if cov[y, x] or parts[y, x] != conf["closes"]:
                            continue
                        near = [(y + j, x + k) for j in (-1, 0, 1) for k in (-1, 0, 1) if (j or k)]
                        if not any(cov[p] and tuple(ov[p]) != outline for p in near):
                            continue
                        edge = any(not solid[y + j, x + k] for j, k in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                        ov[y, x] = outline if edge else fill
    return ov


def hand_overlays(base: str, name: str) -> dict:
    """{frame id: overlay} for a hand-drawn headpiece. Tokens: ## outline, kk the seam's darkest tone, -- nothing,
    else a letter from "tokens" (a palette ramp of the class) and a tone number."""
    import numpy as np
    conf = CONF[name]
    folder = ART / "addons" / conf["hand"]
    if conf.get("per_frame"):                      # a piece its own draw.py poses frame by frame (a flame that
        return {f"{d}_{i}": Image.open(folder / "frames" / base / f"{d}_{i}.png").convert("RGBA")       # flickers, an arm
                for d in "SENW" for i in range(9)}                                                    # that swings)
    ramps = json.loads((ART / "pipeline" / "palette.json").read_text(encoding="utf-8"))["ramps"][conf["ramps"]]
    sp = _sprite(base)
    outline = tuple(sp.rgba(sp.colour("outline")))

    def colour(tok):
        if tok == "##":
            return outline
        if tok == "kk":
            return tuple(ramps["seam"][0][:3]) + (255,)
        return tuple(ramps[conf["tokens"][tok[0]]][int(tok[1])][:3]) + (255,)

    def view(d):
        if (folder / f"{d}.png").exists():           # a picture drawn by the piece's own draw.py
            im = _np(folder / f"{d}.png")
            return {(int(x), int(y)): tuple(int(v) for v in im[y, x]) for y, x in zip(*np.nonzero(im[..., 3]))}
        return _pattern(folder, d, colour)

    pat = {d: view(d) for d in "SEN"}
    pat["W"] = (view("W") if (folder / "W.helm").exists() or (folder / "W.png").exists()
                else {(conf["mirror_w"] - x, y): c for (x, y), c in pat["E"].items()})
    out = {}
    for d in "SENW":
        sway = conf.get("sway", {}).get(d)
        for i in range(9):
            key = f"{d}_{i}"
            dx, dy = conf["shifts"][d][i] if conf.get("shifts") else (0, 0)
            if not conf.get("covers_head", True):        # a crown or crest: it sits on the head and hides none of it
                ov = np.zeros((64, 64, 4), np.uint8)
                boxes = sway if isinstance(sway, list) else [sway] if sway else []     # one box, or several (a tome, ribbons)
                for (x, y), c in pat[d].items():
                    sx, sy = next((w["shift"][i] for w in boxes if all((x >= w.get("xmin", 0), x <= w.get("xmax", 63), y >= w.get("ymin", 0), y <= w.get("ymax", 63)))), (0, 0))
                    if 0 <= y + dy + sy < 64 and 0 <= x + dx + sx < 64:
                        ov[y + dy + sy, x + dx + sx] = c
                if conf.get("reveals") or conf.get("closes"):
                    ov = _fit_to_frame(base, key, ov, conf, outline)
                out[key] = Image.fromarray(ov)
                continue
            ov = np.zeros((64, 64, 4), np.uint8)
            for (x, y), c in pat[d].items():
                sx = sy = 0
                if sway and all((x >= sway.get("xmin", 0), x <= sway.get("xmax", 63), y >= sway.get("ymin", 0), y <= sway.get("ymax", 63))):
                    sx, sy = sway["shift"][i]           # the top of a plume follows a frame late
                ov[y + dy + sy, x + dx + sx] = c
            hm, parts = head_mask(base, key)
            unc = hm & (ov[..., 3] == 0)
            if "hair_shows_below" in conf:               # her locks and braid may show under the helm; skin may not
                yy = np.arange(64)[:, None]
                unc &= np.isin(parts, ["skin", "eye", "brow", "nose"]) | (yy <= conf["hair_shows_below"] + dy)
            cov = ov[..., 3] > 0
            for y, x in zip(*np.nonzero(unc)):           # stragglers: closed into the piece (outline at its edge)
                edge = any((not hm[y + j, x + k]) and (not cov[y + j, x + k]) for j, k in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                ov[y, x] = outline if edge else colour(conf["fill"])
            out[key] = Image.fromarray(ov)
    return out


def main(base: str, tag: str = "a") -> None:
    names = addons_of(base, tag)
    label = "addons" if tag == "a" else "drafts"
    if not names:
        sys.exit(f"addon_overlay: no rendered addons for {base} (render {base}_a1 / {base}_a2 first)")
    bdir = OUT / base / "frames"
    for name in names:
        (OUT / name / "overlay").mkdir(parents=True, exist_ok=True)
        conf = CONF.get(name, {})
        if "hand" in conf:
            for key, ov in hand_overlays(base, name).items():
                ov.save(OUT / name / "overlay" / f"{key}.png")
            print(f"addon_overlay: {name}: drawn by hand (art/addons/{conf['hand']})")
            continue
        if conf.get("frozen"):                       # stored overlay kept as it is: its render is older than the base
            print(f"addon_overlay: {name}: frozen, stored overlay kept")
            continue
        if conf.get("keep_head") or conf.get("cut_raw"):
            for f in sorted(bdir.glob("*.png")):
                render_overlay(base, name, f.stem).save(OUT / name / "overlay" / f.name)
            print(f"addon_overlay: {name}: cut against the base's raw render" + (", head kept" if conf.get("keep_head") else ""))
            continue
        lost = 0
        for f in sorted(bdir.glob("*.png")):
            b = Image.open(f).convert("RGBA")
            full = Image.open(OUT / name / "frames" / f.name).convert("RGBA")
            ov = overlay(b, full)
            check = b.copy()
            check.alpha_composite(ov)
            # an overlay can only add pixels: where the addon render is empty but the base is not (an outline pixel
            # that moved), the base pixel stays. A handful is invisible; many means the addon hides part of the base.
            cb, fb = check.tobytes(), full.tobytes()
            wrong = sum(1 for i in range(0, len(cb), 4) if cb[i:i + 4] != fb[i:i + 4])
            lost += wrong
            ov.save(OUT / name / "overlay" / f.name)
        if lost > 12:
            sys.exit(f"addon_overlay: {name} would need to erase {lost} base pixels; an addon can only add on top")
        if lost:
            print(f"addon_overlay: {name}: {lost} stray base pixel(s) kept (an overlay cannot erase)")

    def dressed(fid: str, which: list[str]) -> Image.Image:
        im = Image.open(bdir / f"{fid}.png").convert("RGBA")
        for n in which:
            im.alpha_composite(Image.open(OUT / n / "overlay" / f"{fid}.png").convert("RGBA"))
        return im

    rows = [("base", [])] + [(f"addon {n[-1]}", [n]) for n in names] + ([("both", names)] if len(names) > 1 else [])
    Z, C = 4, 64
    sheet = Image.new("RGBA", (4 * C * Z, len(rows) * C * Z), GREY)
    for r, (_label, which) in enumerate(rows):
        for c, d in enumerate(DIRS):
            im = dressed(f"{d}_0", which).resize((C * Z, C * Z), Image.NEAREST)
            sheet.alpha_composite(im, (c * C * Z, r * C * Z))
    sheet.convert("RGB").save(OUT / f"{base}_{label}_preview.png")
    for d in DIRS:
        frames = []
        for k in range(1, 9):
            bg = Image.new("RGBA", (C, C), GREY)
            bg.alpha_composite(dressed(f"{d}_{k}", names))
            frames.append(bg.convert("RGB").resize((C * Z, C * Z), Image.NEAREST))
        frames[0].save(OUT / f"{base}_{label}_walk_{d}_4x.gif", save_all=True, append_images=frames[1:], duration=120, loop=0)
    print(f"addon_overlay: {base}: overlays for {', '.join(names)}; preview art/output/{base}_{label}_preview.png")


if __name__ == "__main__":
    _args = [a for a in sys.argv[1:] if a != "--draft"]
    main(_args[0] if _args else "vanguard", "n" if "--draft" in sys.argv else "a")
