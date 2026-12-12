#!/usr/bin/env python3
"""The part match: is the INSIDE of a drawn sprite the inside of the picked camera render, part by part?

Jay, 2026-12-11, on a Fell Pony frame whose outline matched the picked render to half a percent: "it drew there the
same exact camera angle as the last ones youve sent me. the grey render does not match the angle of the horse on the
right that was drawn." The silhouette check (studio.py mask) only looks at the outline; an artist handed an outline
fills it with the side-view horse they know. This tool looks inside.

  python art/workbench/partmatch.py bake <model> --rung C --facing E --to art/studio/<name>/render_E.png
        The picked ladder render (camera.py ladder) at game size as one small map: for every pixel which part of the
        model shows there (red = part number x 8), how much light an upper-left lamp puts on that surface (green) and
        whether the surface faces up (blue). <png>.json beside it names the parts. It is our own model's render:
        no Tibia pixel in it, so it may live in the project and be the base a drawing is built from.
  python art/workbench/partmatch.py compare <studio project> [--view E] [--render <png>] [--hair 2]
        Ours (which layer shows at each pixel of the standing frame) against the render's part map: per part (head,
        neck, hair, barrel, each leg, tail) how many of our pixels fall outside the render's region for that part and
        where they fall, how much of the render's region ours leaves to another part, and whether the lit top plane
        of our body is the render's upward-facing surface. Writes a picture: the render's parts, ours, and our sprite
        with the render's boundaries drawn over it. Hair (mane, forelock, tail, ears, feather) is not on the block
        model, so pixels within --hair px of the render's region for that part are listed apart.
  python art/workbench/partmatch.py selftest

Which part a layer is: by its name (tail; hind / fore with far or near; head, ear, eye, muzzle, forelock; neck;
mane; anything else is the barrel), or as the project says in project.json under "partmatch": {"layers": {name: part}}.
The numbers are information for the artist, never a pass mark; the picture is what to look at.
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
LOCAL = REPO / ".local"
LADDER = LOCAL / "review" / "tools" / "camera" / "ladder"
OUT_BASE = LOCAL / "review" / "tools" / "partmatch"
STUDIO = REPO / "art" / "studio"
SIZE = 64
LAMP = np.array([-0.30, -0.20, 0.93])        # world: x = the way an east-facing creature looks, y = away from the
LAMP = LAMP / np.linalg.norm(LAMP)           # camera, z = up. From above and the left of the picture, a little our side
PARTS = ["head", "neck", "hair", "barrel", "near_hind", "near_fore", "far_hind", "far_fore", "tail"]
HAIR = {"hair", "tail"}
HEAD_WORDS = ("head", "snout", "nose", "ear", "eye", "jaw", "muzzle", "rim", "glint", "line")
LEG_WORDS = ("leg", "paw", "sock", "bar")
COLOUR = {"head": (226, 120, 60), "neck": (232, 196, 70), "hair": (70, 70, 90), "barrel": (120, 170, 90),
          "near_hind": (70, 150, 220), "near_fore": (150, 110, 220), "far_hind": (40, 90, 140),
          "far_fore": (90, 60, 140), "tail": (40, 40, 50)}


# ------------------------------------------------------------------------------------------------ the render's map
def _srgb_to_lin(a):
    a = a.astype(np.float64) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def bake_arrays(idp, nrm, linear, ss, place=None):
    """Raw id and normal renders (ss times game size) -> (part number, light 0..1, faces-up) at game size, placed
    against the bottom-right of the canvas as camera.py's ladder does. `place` (rows, columns) puts it where another
    frame was put instead (a walk's frames all take the standing frame's place, or the bob and the stride are lost);
    the place used is left in bake_arrays.placed, and the pixels that fell off the canvas in bake_arrays.clipped."""
    ids = np.rint(_srgb_to_lin(idp[..., 0]) * 255 / 8).astype(int)
    alpha = idp[..., 3] > 127
    n = idp.shape[0] // ss
    cover = alpha[:n * ss, :n * ss].reshape(n, ss, n, ss).mean(axis=(1, 3)) >= 0.5
    blk = np.where(alpha, ids, -1)[:n * ss, :n * ss].reshape(n, ss, n, ss).transpose(0, 2, 1, 3).reshape(n, n, -1)
    nv = _srgb_to_lin(nrm[..., :3]) * 2 - 1
    nv = nv[:n * ss, :n * ss].reshape(n, ss, n, ss, 3).mean(axis=(1, 3))
    n0 = nv @ np.array(linear, float)
    n0 /= np.linalg.norm(n0, axis=-1, keepdims=True) + 1e-9
    ys, xs = np.nonzero(cover)
    oy, ox = place if place is not None else ((SIZE - 2) - ys.max(), (SIZE - 2) - xs.max())
    bake_arrays.placed = (int(oy), int(ox))
    bake_arrays.clipped = int(sum(1 for y, x in zip(ys, xs) if not (0 <= y + oy < SIZE and 0 <= x + ox < SIZE)))
    part = np.full((SIZE, SIZE), -1)
    light = np.zeros((SIZE, SIZE))
    top = np.zeros((SIZE, SIZE), bool)
    for y, x in zip(ys, xs):
        Y, X = y + oy, x + ox
        if 0 <= Y < SIZE and 0 <= X < SIZE:
            v = blk[y, x][blk[y, x] >= 0]
            part[Y, X] = np.bincount(v).argmax() if len(v) else 0
            light[Y, X] = float(np.clip(0.5 + 0.5 * (n0[y, x] @ LAMP), 0, 1))
            top[Y, X] = n0[y, x, 2] > 0.55
    return part, light, top


def encode(part, light, top):
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    on = part >= 0
    out[..., 0] = np.where(on, np.clip(part, 0, 31) * 8, 0)
    out[..., 1] = np.where(on, np.rint(light * 255), 0)
    out[..., 2] = np.where(on & top, 255, 0)
    out[..., 3] = np.where(on, 255, 0)
    return out


def decode(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    on = a[..., 3] > 0
    return np.where(on, a[..., 0] // 8, -1), np.where(on, a[..., 1] / 255.0, 0.0), on & (a[..., 2] > 127)


def part_of_name(name):
    """A model part's name -> one of PARTS (legs are split into hind and fore by where they stand, in groups())."""
    if any(w in name for w in LEG_WORDS):
        return "far_leg" if "far" in name else "near_leg"
    if "mane" in name or "forelock" in name:
        return "hair"
    if "tail" in name or "strand" in name:
        return "tail"
    if any(w in name for w in HEAD_WORDS):
        return "head"
    if "neck" in name:
        return "neck"
    return "barrel"


def groups(part, names):
    """The render's part numbers -> a map of PARTS names ("" outside the figure)."""
    g = np.full(part.shape, "", dtype=object)
    on = part >= 0
    xs = np.nonzero(on.any(0))[0]
    mid = (xs.min() + xs.max()) / 2 if len(xs) else SIZE / 2
    barrel_x = [x for y, x in zip(*np.nonzero(on)) if part_of_name(names[part[y, x]]) == "barrel"]
    if barrel_x:
        mid = (min(barrel_x) + max(barrel_x)) / 2
    for y, x in zip(*np.nonzero(on)):
        p = part_of_name(names[part[y, x]] if part[y, x] < len(names) else "body")
        if p.endswith("_leg"):
            p = p[:-3] + ("hind" if x < mid else "fore")
        g[y, x] = p
    return g


def cmd_bake(a):
    raw = LADDER / a.model / "raw"
    if not (raw / "meta.json").exists():
        raise SystemExit(f"no ladder render of '{a.model}' at {raw} (run camera.py ladder {a.model} first)")
    meta = json.loads((raw / "meta.json").read_text())
    idp = np.array(Image.open(raw / f"{a.rung}_{a.facing}_id.png"))
    nrm = np.array(Image.open(raw / f"{a.rung}_{a.facing}_normal.png"))
    part, light, top = bake_arrays(idp, nrm, meta["rungs"][a.rung]["linear"], meta["supersample"])
    to = Path(a.to)
    to.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(encode(part, light, top)).save(to)
    legend = {"model": a.model, "rung": a.rung, "facing": a.facing, "parts": meta["parts"],
              "lamp": [round(float(v), 3) for v in LAMP],
              "how": "red = part number x 8, green = light under the lamp (0 to 255), blue = the surface faces up; "
                     "baked by art/workbench/partmatch.py from the camera ladder's render of our own model"}
    Path(str(to) + ".json").write_bytes((json.dumps(legend, indent=1) + "\n").encode())
    g = groups(part, meta["parts"])
    print(f"wrote {to} ({int((part >= 0).sum())} px) and its legend; parts showing: "
          + ", ".join(f"{p} {int((g == p).sum())}" for p in PARTS if (g == p).any())
          + f"; faces up: {int(top.sum())} px")


# ------------------------------------------------------------------------------------------------ ours
TACK_WORDS = ("tack", "saddle", "bridle", "strap", "blanket", "rein")


def part_of_layer(name, override=None):
    if override and name in override:
        return override[name]
    n = name.lower()
    if any(w in n for w in TACK_WORDS):
        return "tack"
    if "tail" in n:
        return "tail"
    if "forelock" in n or "mane" in n:
        return "hair"
    if "hind" in n:
        return "far_hind" if "far" in n else "near_hind"
    if "fore" in n:
        return "far_fore" if "far" in n else "near_fore"
    if any(w in n for w in HEAD_WORDS):
        return "head"
    if "neck" in n:
        return "neck"
    return "barrel"


def ours_maps(project_dir, view):
    """A studio project's standing frame -> (RGBA sprite, map of PARTS names by the layer showing at each pixel).
    Tack layers (a saddle cloth, straps) are left out: the animal under them is what is compared with the render;
    ours_maps.tack holds how many pixels they cover."""
    data = json.loads((project_dir / "project.json").read_text())
    override = data.get("partmatch", {}).get("layers", {})
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    g = np.full((SIZE, SIZE), "", dtype=object)
    tack = 0
    for lay in sorted(data["layers"], key=lambda l: l["z"]):
        f = project_dir / "layers" / view / f"{lay['name']}.png"
        if not f.exists():
            continue
        L = np.asarray(Image.open(f).convert("RGBA"))
        m = L[..., 3] > 0
        if part_of_layer(lay["name"], override) == "tack":
            tack += int(m.sum())
            continue
        img[m] = L[m]
        g[m] = part_of_layer(lay["name"], override)
    ours_maps.tack = tack
    return img, g


# ------------------------------------------------------------------------------------------------ the comparison
def _near(mask, r):
    out = mask.copy()
    for _ in range(r):
        grown = out.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(out, (dy, dx), (0, 1))
            if dy == 1: sh[0, :] = False
            if dy == -1: sh[-1, :] = False
            if dx == 1: sh[:, 0] = False
            if dx == -1: sh[:, -1] = False
            grown |= sh
        out = grown
    return out


def match(render, ours, hair=2):
    """Two maps of PARTS names -> {part: {render, ours, inside, outside, outside_near, falls, uncovered, lost_to}}.
    outside = our pixels of that part not on the render's region for it (for hair parts, those within `hair` px of
    it are counted in outside_near instead); falls = which render part those pixels lie on ("" = off the figure)."""
    res = {}
    for p in PARTS:
        r, o = render == p, ours == p
        if not r.any() and not o.any():
            continue
        out = o & ~r
        near = out & _near(r, hair) if p in HAIR else np.zeros_like(out)
        far = out & ~near
        falls = {}
        for q in sorted(set(render[far].tolist())):
            falls[q or "off the figure"] = int((render[far] == q).sum())
        lost = {}
        for q in sorted(set(ours[r & ~o].tolist())):
            lost[q or "left empty"] = int((ours[r & ~o] == q).sum())
        res[p] = {"render": int(r.sum()), "ours": int(o.sum()), "inside": int((o & r).sum()),
                  "outside": int(far.sum()), "outside_near": int(near.sum()), "falls": falls,
                  "uncovered": int((r & ~o).sum()), "lost_to": lost}
    return res


def top_plane(render, top, ours, img):
    """The render's upward-facing barrel against the lit plane of our barrel (pixels brighter than the middle of
    our barrel's own range)."""
    ob = ours == "barrel"
    if not ob.any():
        return None
    lum = img[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114])
    v = lum[ob]
    lo, hi = np.percentile(v, 8), np.percentile(v, 98)
    lit = ob & (lum > (lo + hi) / 2)
    rt = top & (render == "barrel")
    return {"render_top": int(rt.sum()), "render_barrel": int((render == "barrel").sum()),
            "ours_lit": int(lit.sum()), "ours_barrel": int(ob.sum()),
            "lit_on_top": int((lit & rt).sum()), "lit_off_top": int((lit & ~rt).sum()),
            "top_not_lit": int((rt & ob & ~lit).sum())}, lit


def lines(res, tp):
    out = []
    for p, r in res.items():
        name = p.replace("_", " ")
        if r["render"] == 0:
            out.append(f"{name}: ours draws {r['ours']} px; the render shows no such part at all")
            continue
        if r["ours"] == 0:
            out.append(f"{name}: the render shows {r['render']} px; ours draws none"
                       + (f" (ours has there: {_say(r['lost_to'])})" if r["lost_to"] else ""))
            continue
        t = (f"{name}: render {r['render']} px, ours {r['ours']} px; {r['outside']} px of ours outside the render's "
             f"{name}")
        if r["falls"]:
            t += f" (they lie on the render's: {_say(r['falls'])})"
        if r["outside_near"]:
            t += f"; {r['outside_near']} px more within reach of it (hair, not on the model)"
        t += f"; {r['uncovered']} px of the render's {name} not drawn as {name}"
        if r["lost_to"]:
            t += f" (ours has there: {_say(r['lost_to'])})"
        out.append(t)
    if tp:
        share_r = tp["render_top"] / max(tp["render_barrel"], 1)
        share_o = tp["ours_lit"] / max(tp["ours_barrel"], 1)
        out.append(f"top plane of the barrel: the render's faces up over {tp['render_top']} px ({share_r:.0%} of its "
                   f"barrel); ours is lit over {tp['ours_lit']} px ({share_o:.0%} of ours): {tp['lit_on_top']} px on "
                   f"the render's top, {tp['lit_off_top']} px lit where the render shows a side, {tp['top_not_lit']} "
                   f"px of the render's top left dark")
    return out


def _say(d):
    return ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1]))


def _boundaries(g):
    b = np.zeros(g.shape, bool)
    b[:, :-1] |= g[:, :-1] != g[:, 1:]
    b[:-1, :] |= g[:-1, :] != g[1:, :]
    return b


def picture(render, ours, img, zoom=8):
    def paint(g):
        a = np.full((SIZE, SIZE, 3), 128, np.uint8)
        for p, c in COLOUR.items():
            a[g == p] = c
        return Image.fromarray(a).resize((SIZE * zoom, SIZE * zoom), Image.NEAREST)

    def overlay(im):
        d = ImageDraw.Draw(im)
        for y in range(SIZE):
            for x in range(SIZE - 1):
                if render[y, x] != render[y, x + 1]:
                    d.line([((x + 1) * zoom, y * zoom), ((x + 1) * zoom, (y + 1) * zoom)], fill=(255, 255, 255))
        for y in range(SIZE - 1):
            for x in range(SIZE):
                if render[y, x] != render[y + 1, x]:
                    d.line([(x * zoom, (y + 1) * zoom), ((x + 1) * zoom, (y + 1) * zoom)], fill=(255, 255, 255))
        return im

    bg = Image.new("RGBA", (SIZE, SIZE), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(img))
    spr = bg.convert("RGB").resize((SIZE * zoom, SIZE * zoom), Image.NEAREST)
    cells = [("the render's parts", overlay(paint(render))), ("ours (by layer), the render's boundaries in white",
             overlay(paint(ours))), ("our sprite, the render's boundaries in white", overlay(spr))]
    W = Image.new("RGB", (len(cells) * (SIZE * zoom + 8) + 8, SIZE * zoom + 28), (40, 40, 40))
    d = ImageDraw.Draw(W)
    for i, (lab, im) in enumerate(cells):
        x = 8 + i * (SIZE * zoom + 8)
        d.text((x, 6), lab, fill=(230, 230, 230))
        W.paste(im, (x, 22))
    return W


def cmd_compare(a):
    pd = STUDIO / a.project
    render_png = Path(a.render) if a.render else pd / f"render_{a.view}.png"
    if not render_png.exists():
        raise SystemExit(f"no render map at {render_png} (partmatch.py bake <model> --rung .. --facing {a.view} --to it)")
    names = json.loads(Path(str(render_png) + ".json").read_text())["parts"]
    part, _light, top = decode(Image.open(render_png))
    render = groups(part, names)
    img, ours = ours_maps(pd, a.view)
    res = match(render, ours, a.hair)
    tp = top_plane(render, top, ours, img)
    text = [f"Part match: {a.project} facing {a.view} against {render_png.name} (information for the artist, never a "
            f"pass mark; hair within {a.hair} px of its part is listed apart)"]
    text += ["  " + t for t in lines(res, tp[0] if tp else None)]
    if ours_maps.tack:
        text.append(f"  tack: {ours_maps.tack} px of tack layers are left out; the animal under them is compared")
    out = OUT_BASE / a.project
    out.mkdir(parents=True, exist_ok=True)
    picture(render, ours, img).save(out / f"partmatch_{a.view}.png")
    (out / f"partmatch_{a.view}.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))
    print(f"picture: {out / f'partmatch_{a.view}.png'}")


# ------------------------------------------------------------------------------------------------ selftest
def selftest():
    ok = True

    def check(cond, what):
        nonlocal ok
        print(("  ok   " if cond else "  FAIL ") + what)
        ok = ok and bool(cond)

    # a toy figure: a barrel, a neck and head to the right, a hind and a fore leg under it, a tail
    names = ["none", "body", "head", "neck", "leg_near", "tail_base", "leg_far", "mane"]
    part = np.full((SIZE, SIZE), -1)
    part[30:45, 10:40] = 1
    part[20:35, 40:48] = 3
    part[15:25, 44:56] = 2
    part[45:60, 12:18] = 4
    part[45:60, 34:40] = 4
    part[30:44, 6:10] = 5
    light = np.where(part >= 0, 0.5, 0.0)
    top = np.zeros((SIZE, SIZE), bool)
    top[30:38, 10:40] = True
    p2, l2, t2 = decode(Image.fromarray(encode(part, light, top)))
    check((p2 == part).all() and t2.sum() == top.sum() and abs(l2[35, 20] - 0.5) < 0.01, "a baked map reads back the same")
    g = groups(part, names)
    check(g[50, 14] == "near_hind" and g[50, 36] == "near_fore", "legs are split into hind and fore by where they stand")
    check(g[20, 50] == "head" and g[30, 44] == "neck" and g[40, 8] == "tail" and g[40, 20] == "barrel",
          "model part names map to head, neck, tail and barrel")
    check(part_of_layer("far_hind") == "far_hind" and part_of_layer("near_fore") == "near_fore"
          and part_of_layer("forelock") == "hair" and part_of_layer("near_ear") == "head"
          and part_of_layer("body") == "barrel" and part_of_layer("x", {"x": "neck"}) == "neck",
          "layer names map to parts, and the project can override")
    same = match(g, g.copy())
    check(all(r["outside"] == 0 and r["uncovered"] == 0 for r in same.values()), "a copy of the render matches with nothing outside")
    ours = g.copy()                                      # a profile head: the head pushed 4 px to the right
    head = g == "head"
    ours[head] = ""
    ours[np.roll(head, 4, 1)] = "head"
    r = match(g, ours)["head"]
    check(r["outside"] == 4 * 10 and r["uncovered"] == 4 * 10 and r["falls"].get("off the figure") == 40,
          "a head pushed 4 px sideways is counted: 40 px outside, 40 px of the render's head not drawn")
    ours = g.copy()                                      # the fore leg drawn 3 px longer up into the barrel
    ours[42:45, 34:40] = "near_fore"
    r = match(g, ours)
    check(r["near_fore"]["outside"] == 18 and r["near_fore"]["falls"] == {"barrel": 18}
          and r["barrel"]["lost_to"] == {"near_fore": 18}, "a leg drawn up over the barrel is named as lying on the barrel")
    ours = g.copy()                                      # hair: a tail 1 px fuller counts apart, 4 px away does not
    ours[30:44, 5] = "tail"
    ours[30:34, 1] = "tail"
    r = match(g, ours, hair=2)["tail"]
    check(r["outside_near"] == 14 and r["outside"] == 4, "hair close to its part is listed apart from hair far from it")
    ours = g.copy()
    ours[g == "near_hind"] = ""
    ours[45:60, 20:26] = "far_hind"
    r = match(g, ours)
    check(r["far_hind"]["render"] == 0 and r["near_hind"]["ours"] == 0, "a leg the render does not show, and one ours lacks, are both reported")
    img = np.zeros((SIZE, SIZE, 4), np.uint8)
    img[g != ""] = (60, 40, 30, 255)
    img[30:34, 10:40] = (140, 100, 70, 255)             # ours lights only 4 rows of an 8-row top
    tp, _lit = top_plane(g, top, g, img)
    check(tp["render_top"] == 240 and tp["ours_lit"] == 120 and tp["top_not_lit"] == 120 and tp["lit_off_top"] == 0,
          "a top plane lit over half of the render's upward surface is measured")
    txt = "\n".join(lines(match(g, ours), tp))
    check("shows no such part" in txt and "top plane of the barrel" in txt, "the report says it in words")
    with tempfile.TemporaryDirectory() as td:            # a studio project read from its layers
        pd = Path(td) / "toy"
        (pd / "layers" / "E").mkdir(parents=True)
        lay = []
        for z, (nm, sel) in enumerate([("body", g == "barrel"), ("head", g == "head"), ("near_hind", g == "near_hind"),
                                       ("tack", g == "neck")]):
            L = np.zeros((SIZE, SIZE, 4), np.uint8)
            L[sel] = (90, 60, 40, 255)
            Image.fromarray(L).save(pd / "layers" / "E" / f"{nm}.png")
            lay.append({"name": nm, "z": float(z)})
        (pd / "project.json").write_text(json.dumps({"layers": lay}))
        im, og = ours_maps(pd, "E")
        check((og == "barrel").sum() == (g == "barrel").sum() and og[50, 14] == "near_hind" and im[35, 20, 3] == 255,
              "a studio project's layers are read as parts")
        check(not (og == "tack").any() and not og[g == "neck"].any() and ours_maps.tack == int((g == "neck").sum()),
              "tack layers are left out of the comparison and counted")
        W = picture(g, og, im)
        check(W.size[0] > SIZE * 8 * 3, "the comparison picture is drawn")
    print("selftest: " + ("ALL PASS" if ok else "FAILED"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bake")
    b.add_argument("model")
    b.add_argument("--rung", required=True)
    b.add_argument("--facing", default="E")
    b.add_argument("--to", required=True)
    c = sub.add_parser("compare")
    c.add_argument("project")
    c.add_argument("--view", default="E")
    c.add_argument("--render")
    c.add_argument("--hair", type=int, default=2)
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "bake":
        cmd_bake(a)
    elif a.cmd == "compare":
        cmd_compare(a)
    else:
        sys.exit(selftest())


if __name__ == "__main__":
    main()
