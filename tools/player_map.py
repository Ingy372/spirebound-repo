#!/usr/bin/env python3
"""A map of Floor 1 for players: the real map (drawn with the client's sprites, like tools/maprender.py) with every
hunting ground outlined and labelled with its levels and monsters, and a dot for every monster spawn.

Usage:  python tools/player_map.py [out.png]      (default .local/player_map_floor1.png)

Uses the client's art (Jay's PC only), so the picture stays out of git; this script is the only part committed.
Reads the ground list from maps/floor1_plan.py CAMPS and the spawns from the generated spirebound-monster.xml.
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))

import maprender  # noqa: E402
import layout_floor1 as L  # noqa: E402
from floor1_plan import CAMPS, TOWN, MILLCROSS  # noqa: E402

PX = 8                      # pixels per tile
CHUNK = 100                 # tiles per render chunk (the renderer draws 32 px tiles before scaling)
COLOURS = ["#ff4040", "#ffa020", "#ffe030", "#60e060", "#30d0ff", "#4070ff", "#c060ff", "#ff60c0", "#ffffff",
           "#a0ff40", "#ff8080", "#80ffd0", "#d0a060", "#b0b0ff", "#ff3090", "#30ffa0", "#f0f0a0"]


def font(size, bold=False):
    for name in (("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def spawns():
    """[(x, y, z, monster)] for every monster in the spawn file."""
    t = (ROOT / "server" / "data-spirebound" / "world" / "spirebound-monster.xml").read_text()
    out = []
    for blk in re.finditer(r'<monster centerx="(\d+)" centery="(\d+)" centerz="(\d+)"[^>]*>(.*?)</monster>\s*(?=<monster c|</monsters)', t, re.S):
        cx, cy, cz = (int(v) for v in blk.groups()[:3])
        for name, dx, dy in re.findall(r'name="([^"]+)" x="(-?\d+)" y="(-?\d+)"', blk.group(4)):
            out.append((cx + int(dx), cy + int(dy), cz, name))
    return out


def base_map():
    m = maprender.build_map(())
    r = maprender.Renderer()
    img = Image.new("RGB", (L.SIZE * PX, L.SIZE * PX))
    tmp = ROOT / ".local" / "scratch" / "_pm_chunk.png"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    for cy in range(0, L.SIZE, CHUNK):
        for cx in range(0, L.SIZE, CHUNK):
            r.render(m, L.X0 + cx, L.Y0 + cy, CHUNK, CHUNK, L.Z, str(tmp), PX / 32, L.Z - 3)
            part = Image.open(tmp).convert("RGB")
            # the renderer adds a 2-tile margin on the right and bottom for things drawn up-left: crop to the chunk
            img.paste(part.crop((0, 0, CHUNK * PX, CHUNK * PX)), (cx * PX, cy * PX))
    return img


def wrap(head, names, per=3):
    """the monster names, a few to a line, so the labels stay narrow"""
    out = []
    for i in range(0, len(names), per):
        out.append((head if i == 0 else "    ") + ", ".join(names[i:i + per]))
    return out


def label(d, x, y, lines, fonts, fill, anchor_inside=None):
    """A dark box with the lines in it, kept on the picture."""
    w = max(d.textlength(s, font=f) for s, f in zip(lines, fonts)) + 16
    h = sum(f.size + 4 for f in fonts) + 10
    W = L.SIZE * PX
    x = max(4, min(W - w - 4, x - w / 2))
    y = max(4, min(W - h - 4, y))
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=(15, 15, 20, 215), outline=fill, width=2)
    yy = y + 6
    for s, f in zip(lines, fonts):
        d.text((x + 8, yy), s, font=f, fill=(255, 255, 255) if f is fonts[0] else (225, 225, 225))
        yy += f.size + 4


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".local" / "player_map_floor1.png"
    img = base_map().convert("RGBA")
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    sp = [s for s in spawns() if L.X0 <= s[0] < L.X0 + L.SIZE and L.Y0 <= s[1] < L.Y0 + L.SIZE]
    names = sorted({s[3] for s in sp if s[2] == L.Z})
    col = {n: COLOURS[i % len(COLOURS)] for i, n in enumerate(names)}

    def P(x, y):
        return (x - L.X0) * PX, (y - L.Y0) * PX

    for x, y, z, n in sp:                                  # a dot for every monster on the surface
        if z == L.Z:
            px, py = P(x, y)
            d.ellipse([px + 1, py + 1, px + PX - 1, py + PX - 1], fill=col[n], outline=(0, 0, 0, 255))
    big, mid, small = font(26, True), font(19, True), font(17)
    for c in CAMPS:                                        # each hunting ground: outline and its label
        x0, y0 = L.X0 + c["x"], L.Y0 + c["y"]
        a, b = P(x0, y0)
        d.rectangle([a, b, a + c["w"] * PX, b + c["h"] * PX], outline=(255, 255, 255, 230), width=3)
        here = [s for s in sp if x0 - 2 <= s[0] < x0 + c["w"] + 2 and y0 - 2 <= s[1] < y0 + c["h"] + 2]
        top = collections.Counter(s[3] for s in here if s[2] == L.Z)
        below = collections.Counter(s[3] for s in here if s[2] == L.Z + 1)
        above = collections.Counter(s[3] for s in here if s[2] < L.Z)
        lo, hi = c["levels"]
        lines = [c["title"], "levels %d-%d   %s" % (lo, hi, {"money": "good money", "xp": "good experience"}.get(c["role"], ""))]
        if top:
            lines += wrap("surface: ", [n for n, _k in top.most_common()])
        if above:
            lines += wrap("up the hill: ", [n for n, _k in above.most_common()])
        if below:
            lines += wrap("underground%s: " % (" (" + c["den"] + ")" if c.get("den") else ""), [n for n, _k in below.most_common()])
        if c["type"] in ("group", "large_group"):
            lines.append("bring a group")
        label(d, a + c["w"] * PX / 2, b + 6, lines, [mid] + [small] * (len(lines) - 1), (255, 255, 255, 255))
    tx0, ty0 = L.X0 + TOWN["x"], L.Y0 + TOWN["y"]          # the Underkeep, under the town
    under = collections.Counter(s[3] for s in sp if s[2] > L.Z and tx0 - 30 <= s[0] < tx0 + TOWN["w"] + 30
                                and ty0 - 30 <= s[1] < ty0 + TOWN["h"] + 30
                                and not any(L.X0 + c["x"] - 2 <= s[0] < L.X0 + c["x"] + c["w"] + 2
                                            and L.Y0 + c["y"] - 2 <= s[1] < L.Y0 + c["y"] + c["h"] + 2 and s[2] == L.Z + 1
                                            for c in CAMPS))
    if under:
        a, b = P(tx0, ty0 + TOWN["h"])
        lines = ["The Underkeep (deep under the town)", "way in: the drain grate in Old Well Yard (west side of town)"]
        lines += wrap("monsters: ", [n for n, _k in under.most_common()])
        label(d, a + TOWN["w"] * PX * 0.25, b - 150, lines, [mid] + [small] * (len(lines) - 1), (255, 140, 140, 255))
    for name, r_ in (("HEARTHGATE (town, depot, temple)", TOWN), ("MILLCROSS (village)", MILLCROSS)):
        a, b = P(L.X0 + r_["x"], L.Y0 + r_["y"])
        label(d, a + r_["w"] * PX / 2, b + r_["h"] * PX / 2 - 20, [name], [big], (255, 220, 120, 255))
    # the legend: one coloured dot per monster
    lx, ly = 12, L.SIZE * PX - 30 - 24 * ((len(names) + 2) // 3)
    d.rounded_rectangle([lx - 6, ly - 34, lx + 3 * 300, L.SIZE * PX - 8], 8, fill=(15, 15, 20, 225), outline=(255, 255, 255, 255))
    d.text((lx, ly - 30), "Spirebound, Floor 1: monster spawns (one dot = one monster)", font=mid, fill=(255, 255, 255))
    for i, n in enumerate(names):
        x, y = lx + (i % 3) * 300, ly + (i // 3) * 24
        d.ellipse([x, y + 4, x + 14, y + 18], fill=col[n], outline=(0, 0, 0, 255))
        d.text((x + 20, y), n, font=small, fill=(255, 255, 255))
    img = Image.alpha_composite(img, over).convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print("wrote", out, img.size, "spawns", len(sp))


if __name__ == "__main__":
    main()
