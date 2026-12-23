#!/usr/bin/env python3
"""Draws and checks Floor 3's paper plan (maps/floor3_design.py): the country, Rootwell, and two hunting grounds.
Plain colours, no game art. python tools/floor3_draw.py [folder]   (default .local/review/floor3)"""
import importlib
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "maps"), str(ROOT / "tools")]
import floor3_design as D  # noqa: E402

INK, PAPER = (28, 30, 26), (236, 232, 214)
FOREST, OPEN, ROOT_C, ROAD, WATER = (44, 74, 50), (128, 158, 92), (112, 76, 44), (206, 180, 128), (70, 112, 146)
KIND = {"training": (120, 190, 110), "class": (222, 184, 74), "mixed": (120, 170, 214), "group": (216, 116, 70),
        "large": (190, 80, 120)}


def font(size, bold=False):
    for name in (("arialbd.ttf",) if bold else ()) + ("arial.ttf",):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def line(p, q):
    n = max(abs(q[0] - p[0]), abs(q[1] - p[1]), 1) * 2
    return [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(int(n) + 1)]


def disc(cx, cy, r):
    return {(x, y) for x in range(int(cx - r) - 1, int(cx + r) + 2) for y in range(int(cy - r) - 1, int(cy + r) + 2)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.3}


def tiles(shape, w, h):
    """The open tiles of a ground's shape, in its own rectangle."""
    out = set()
    for s in shape:
        cut = s[0] == "x"
        s = s[1:] if cut else s
        t = set()
        if s[0] == "c":
            t = disc(*s[1:])
        elif s[0] == "e":
            _, cx, cy, rx, ry = s
            t = {(x, y) for x in range(w) for y in range(h) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}
        elif s[0] == "r":
            _, cx, cy, rw, rh = s
            t = {(x, y) for x in range(cx - rw // 2, cx - rw // 2 + rw) for y in range(cy - rh // 2, cy - rh // 2 + rh)}
        else:
            if s[0] == "a":
                _, cx, cy, r, width, a0, a1 = s
                pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 3)]
            else:
                _, pts, width = s
            for a, b in zip(pts, pts[1:]):
                for q in line(a, b):
                    t |= disc(q[0], q[1], width / 2)
        out = out - t if cut else out | t
    return {(x, y) for x, y in out if 0 <= x < w and 0 <= y < h}


def flood(start, cells):
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in cells and q not in seen:
                seen.add(q)
                todo.append(q)
    return seen


def overlap(a, b, gap=0):
    return a[0] < b[0] + b[2] + gap and b[0] < a[0] + a[2] + gap and a[1] < b[1] + b[3] + gap and b[1] < a[1] + a[3] + gap


def check():
    """What a builder would trip over: boxes that touch, gates no road reaches, a ground cut in two, roads through boxes."""
    bad = []
    boxes = {g["title"]: g["rect"] for g in D.GROUNDS.values()}
    boxes |= {"Rootwell": D.TOWN, "the arrival": D.ARRIVAL, "the Pass": D.PASS, "the Spire": D.SPIRE} | D.PLACES
    names = list(boxes)
    for i, a in enumerate(names):
        x, y, w, h = boxes[a]
        if x < 6 or y < 6 or x + w > 294 or y + h > 294:
            bad.append(f"{a} is too near the edge of the floor")
        bad += [f"{a} and {b} are closer than 4 tiles" for b in names[i + 1:] if overlap(boxes[a], boxes[b], 4)]
    ends = {p for r in D.ROADS.values() for p in (r[0], r[-1])}
    masks = {}
    for gid, g in D.GROUNDS.items():
        x, y, w, h = g["rect"]
        t = masks[gid] = tiles(g["shape"], w, h)
        gate = (g["gate"][0] - x, g["gate"][1] - y)
        if g["gate"] not in ends:
            bad.append(f"{g['title']}: no road ends at its gate")
        if gate not in t:
            bad.append(f"{g['title']}: the gate is not open")
        elif len(flood(gate, t)) != len(t):
            bad.append(f"{g['title']}: {len(t) - len(flood(gate, t))} open tiles cannot be walked to")
    keep = {n: b for n, b in boxes.items() if n not in ("the arrival",) and n not in D.PLACES}
    for rn, r in D.ROADS.items():
        for n, (x, y, w, h) in keep.items():
            hit = [q for a, b in zip(r, r[1:]) for q in line(a, b) if x < q[0] < x + w - 1 and y < q[1] < y + h - 1]
            if hit:
                bad.append(f"{rn} runs through {n} at {tuple(round(v) for v in hit[0])}")
    for rn, r in D.ROOTS.items():
        for n, (x, y, w, h) in boxes.items():
            if n != "Rootwell" and n != "the Spire" and any(x - 1 < q[0] < x + w and y - 1 < q[1] < y + h for a, b in zip(r, r[1:]) for q in line(a, b)):
                bad.append(f"{rn} runs through {n}")
    f2 = importlib.import_module("floor2_plan").CAMPS
    for g in D.GROUNDS.values():
        x, y, w, h = g["rect"]
        for c in f2:
            iw = min(x + w, c["x"] + c["w"]) - max(x, c["x"])
            ih = min(y + h, c["y"] + c["h"]) - max(y, c["y"])
            if iw > 0 and ih > 0 and iw * ih > 0.6 * min(w * h, c["w"] * c["h"]):
                print(f"  note: {g['title']} covers {100 * iw * ih // (c['w'] * c['h'])}% of where Floor 2 has {c['title']}")
    lx, ly, rx, ry = D.LAKE
    lake = {(x, y) for x in range(lx - rx, lx + rx + 1) for y in range(ly - ry, ly + ry + 1) if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 < 1}
    area = lambda b: {(x, y) for x in range(b[0], b[0] + b[2]) for y in range(b[1], b[1] + b[3])}
    house, jetty = area(D.PLACES["Merelight"]), area(D.JETTY[0]) | area(D.JETTY[1])
    fish = lake - house - jetty
    stand = {q for q in jetty | {(x + a, y + b) for x, y in fish for a in (-1, 0, 1) for b in (-1, 0, 1)} - lake - house
             if any((q[0] + a, q[1] + b) in fish for a in (-1, 0, 1) for b in (-1, 0, 1))}
    public = {q for q in stand if q in jetty or (q[1] >= 206 and q[0] <= 222)}       # the west and south shores
    print(f"  Lantern Mere: {len(fish)} open water tiles, {len(public)} public places to fish, Merelight {len(house & lake) / len(house):.0%} over the water")
    if len(public) < 40 or len(fish) < 60 or len(house & lake) * 3 < len(house):
        bad.append("Lantern Mere: too few places to fish, too little water, or Merelight stands too far ashore")
    if not (house | stand) <= area(D.MERE_SAFE) or any(overlap(D.MERE_SAFE, g["rect"]) for g in D.GROUNDS.values()):
        bad.append("Lantern Mere: the protected ground misses some shore or reaches into a hunting ground")
    for gid, spots in D.FOG_POCKETS.items():
        bad += [f"{D.GROUNDS[gid]['title']}: the fog pocket at {p} is not on open ground" for p in spots if p not in masks[gid]]
        g = D.GROUNDS[gid]
        gate = (g["gate"][0] - g["rect"][0], g["gate"][1] - g["rect"][1])
        bad += [f"{g['title']}: the fog pocket at {p} is in sight of the gate" for p in spots if abs(p[0] - gate[0]) <= 9 and abs(p[1] - gate[1]) <= 7]
    for n, q in D.QUEST_SPOTS.items():
        bad += [f"{n} stands inside {m}" for m, (x, y, w, h) in boxes.items() if m not in ("the arrival",) and x <= q[0] < x + w and y <= q[1] < y + h]
    ids = list(masks)
    worst = max(((like(masks[a], masks[b]), a, b) for i, a in enumerate(ids) for b in ids[i + 1:]))
    print(f"  most alike two grounds: {D.GROUNDS[worst[1]]['title']} and {D.GROUNDS[worst[2]]['title']}, {worst[0]:.0%}")
    b = D.BUILDINGS
    for i, (n, r, _k) in enumerate(b):
        bad += [f"Rootwell: {n} overlaps {m}" for m, q, _ in b[i + 1:] if overlap(r, q, 1)]
        for pts, wd in D.STREETS + [(p, 3) for p in D.TOWN_ROOTS]:
            if any(r[0] - wd / 2 + .6 < q[0] < r[0] + r[2] + wd / 2 - 1 and r[1] - wd / 2 + .6 < q[1] < r[1] + r[3] + wd / 2 - 1
                   for a, c in zip(pts, pts[1:]) for q in line(a, c)):
                bad.append(f"Rootwell: {n} stands on a street or a root")
    for gid, t in masks.items():
        print(f"  {D.GROUNDS[gid]['title']}: {len(t)} open tiles")
    return bad


def like(a, b):
    """Overlap of two shapes, each laid on its own middle, the best of eight turns."""
    def norm(t):
        cx, cy = sum(x for x, _ in t) / len(t), sum(y for _, y in t) / len(t)
        return {(round(x - cx), round(y - cy)) for x, y in t}
    a, b, best = norm(a), norm(b), 0
    for f in (1, -1):
        for _ in range(4):
            b = {(-y, x) for x, y in b}
            c = {(f * x, y) for x, y in b}
            best = max(best, len(a & c) / len(a | c))
    return best


def text(d, xy, s, size=20, fill=PAPER, bold=True, anchor="mm"):
    d.multiline_text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, align="center", stroke_width=max(2, size // 8), stroke_fill=INK, spacing=2)


def wobble(pts, rng, amp=2.0):
    out = []
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b) or 1
        n = max(2, int(L / 5))
        for i in range(n):
            t, off = i / n, 0 if i == 0 else rng.uniform(-amp, amp)
            out.append((a[0] + (b[0] - a[0]) * t - (b[1] - a[1]) / L * off, a[1] + (b[1] - a[1]) * t + (b[0] - a[0]) / L * off))
    return out + [pts[-1]]


def stroke(d, pts, S, w, col, edge=None):
    q = [(x * S + S / 2, y * S + S / 2) for x, y in pts]
    for ww, c in (((w + 1.2, edge),) if edge else ()) + ((w, col),):
        d.line(q, fill=c, width=int(ww * S), joint="curve")
        for x, y in (q[0], q[-1]):
            r = ww * S / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def country(out):
    S, rng = 6, random.Random(3)
    im = Image.new("RGB", (300 * S, 300 * S + 70), FOREST)
    d = ImageDraw.Draw(im)
    for _ in range(9000):                                                    # the forest's crowns
        x, y, r = rng.uniform(0, 300) * S, rng.uniform(0, 300) * S, rng.uniform(1, 2.6) * S
        k = rng.randint(-9, 9)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(c + k for c in FOREST), outline=tuple(c - 12 for c in FOREST))
    gx, gy, gw, gh = (v * S for v in D.GREY)
    for _ in range(260):
        x, y, r = rng.uniform(gx, gx + gw), rng.uniform(gy, gy + gh), rng.uniform(2, 6) * S
        d.ellipse((x - r, y - r / 2, x + r, y + r / 2), fill=(142 + rng.randint(-8, 8), 156, 152))
    for n, p in D.WATER.items():
        stroke(d, wobble(p, rng), S, 4, WATER, (52, 84, 100))
    lx, ly, rx, ry = D.LAKE
    d.ellipse(((lx - rx) * S, (ly - ry) * S, (lx + rx) * S, (ly + ry) * S), fill=WATER, outline=(52, 84, 100), width=S)
    for g in D.GROUNDS.values():
        x0, y0, w, h = g["rect"]
        t = tiles(g["shape"], w, h)
        ring = {(x + a, y + b) for x, y in t for a in range(-3, 4) for b in range(-3, 4) if a * a + b * b <= 10} - t
        edge = WATER if g.get("water") else (30, 52, 36)
        for q, c in [(q, edge) for q in ring] + [(q, OPEN) for q in t]:
            x, y = (x0 + q[0]) * S, (y0 + q[1]) * S
            d.rectangle((x, y, x + S - 1, y + S - 1), fill=c)
        if g.get("pond"):
            a, b, r = g["pond"]
            d.ellipse(((x0 + a - r) * S, (y0 + b - r) * S, (x0 + a + r) * S, (y0 + b + r) * S), fill=WATER)
    for p in D.ROOTS.values():
        w = wobble(p, rng, 1.5)
        for a, b in zip(w, w[1:]):
            if rng.random() < .35:
                L, s = math.dist(a, b) or 1, rng.choice((-1, 1)) * rng.uniform(4, 7)
                stroke(d, [a, (a[0] - (b[1] - a[1]) / L * s + (b[0] - a[0]), a[1] + (b[0] - a[0]) / L * s + (b[1] - a[1]))], S, 1.6, ROOT_C)
        stroke(d, w, S, 5, ROOT_C, (66, 44, 28))
    for n, p in D.ROADS.items():
        lane = n in ("the Grey Path", "Cutters' Track", "Run Lane", "Roost Path", "Fern Lane", "Shrine Path", "Watch Path")
        stroke(d, wobble(p, rng, .8), S, 1.6 if lane else 2.6, ROAD, (90, 74, 46))
    for n, (x, y, w, h) in D.PLACES.items():
        put = []
        for _ in range(1 if "Manor" in n else 400):
            bw, bh = (24, 18) if "Manor" in n else (w, h) if n == "Merelight" else (w // {"Merebank": 3}.get(n, 4) - 2, 13) if n in ("Merebank", "Shrinewalk") else (rng.randint(7, 9), rng.randint(6, 8))
            a, b = (x + 8, y + 5) if "Manor" in n else (x, y) if n == "Merelight" else (x + 1 + len(put) % 4 * (w // {"Merebank": 3}.get(n, 4)), y + 2 + len(put) % 2 * (h - 17)) if n in ("Merebank", "Shrinewalk") else (rng.randint(x + 1, x + w - bw), rng.randint(y + 1, y + h - bh))
            if any(overlap((a, b, bw, bh), q, 2) for q in put) or len(put) == {"Lampfoot": 9, "Merebank": 3, "Shrinewalk": 4}.get(n, 1):
                continue
            put.append((a, b, bw, bh))
            d.rectangle((a * S, b * S, (a + bw) * S, (b + bh) * S), fill=(150, 112, 74), outline=INK, width=2)
    x, y, w, h = D.TOWN
    d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), 9 * S, fill=(96, 122, 76), outline=(66, 44, 28), width=S)
    for r in D.TOWN_ROOTS:
        stroke(d, [(x + a, y + b) for a, b in r], S, 4, ROOT_C, (66, 44, 28))
    for _n, (a, b, bw, bh), _k in D.BUILDINGS:
        d.rectangle(((x + a) * S, (y + b) * S, (x + a + bw) * S, (y + b + bh) * S), fill=(176, 134, 86), outline=INK)
    d.polygon([((x + a) * S, (y + b) * S) for a, b in D.TRUNK], fill=(146, 98, 54), outline=INK)
    x, y, w, h = D.SPIRE
    d.rectangle((x * S, y * S, (x + w) * S, (y + h) * S), fill=(104, 108, 116), outline=INK, width=S)
    for i in range(1, 4):
        d.rectangle(((x + 9 * i) * S, (y + 7 * i) * S, (x + w - 9 * i) * S, (y + h - 7 * i) * S), outline=(70, 72, 80), width=4)
    stroke(d, [(194, 62), (204, 46), (222, 38), (240, 44)], S, 4, ROOT_C, (66, 44, 28))
    x, y, w, h = D.PASS
    d.ellipse((x * S, y * S, (x + w) * S, (y + h) * S), fill=(156, 132, 98), outline=(66, 44, 28), width=S)
    d.line((224 * S, 84 * S, 224 * S, 73 * S), fill=(156, 132, 98), width=4 * S)
    for g in D.GROUNDS.values():
        x0, y0, w, h = g["rect"]
        gx, gy = g["gate"]
        d.ellipse((gx * S - 8, gy * S - 8, gx * S + 12, gy * S + 12), fill=(255, 220, 90), outline=INK, width=2)
        text(d, ((x0 + w / 2) * S, (y0 + h / 2 - 2) * S), g["title"], 24, KIND[g["kind"]])
        text(d, ((x0 + w / 2) * S, (y0 + h / 2 + 3) * S), f"{g['kind']}, {g['levels'][0]} to {g['levels'][1]}", 17)
    for n, p in D.LANDMARKS.items():
        d.regular_polygon((p[0] * S, p[1] * S, 8), 4, fill=(250, 250, 240), outline=INK)
        text(d, (p[0] * S, p[1] * S + 17), n, 15)
    for p in D.QUEST_SPOTS.values():
        d.rectangle((p[0] * S - 5, p[1] * S - 5, p[0] * S + 5, p[1] * S + 5), fill=(250, 250, 250), outline=(60, 60, 60), width=2)
    for k, (_n, p) in D.SECRETS.items():
        d.ellipse((p[0] * S - 11, p[1] * S - 11, p[0] * S + 11, p[1] * S + 11), fill=(120, 60, 130), outline=PAPER)
        d.text((p[0] * S, p[1] * S), str(k), font=font(15, True), fill=PAPER, anchor="mm")
    text(d, (150 * S, 150 * S), "ROOTWELL", 34)
    for n, p in (("the Spire", (244, 30)), ("the Pass", (224, 100)), ("the Grey", (44, 95)), ("Lampfoot", (67, 256)),
                 ("Merebank", (262, 196)), ("Shrinewalk", (125, 285)), ("Heartwood Manor", (268, 98)), ("Lantern Mere", (212, 205)), ("Lantern Road", (70, 231))):
        text(d, (p[0] * S, p[1] * S), n, 21)
    for n, i in (("the Mire Root", 4), ("the North Root", 6), ("the South Root", 3), ("the Mere Root", 4)):
        p = D.ROOTS[n][i]
        text(d, (p[0] * S, p[1] * S), n, 15, (240, 200, 150))
    d.rectangle((0, 300 * S, 300 * S, 300 * S + 70), fill=INK)
    x = 14
    for k, c in KIND.items():
        d.rectangle((x, 300 * S + 12, x + 18, 300 * S + 30), fill=c)
        d.text((x + 24, 300 * S + 11), k, font=font(17), fill=PAPER)
        x += 110
    d.text((x + 6, 300 * S + 11), "yellow dot = a ground's gate    white diamond = landmark    purple number = secret (1 to 12)    north is up", font=font(17), fill=PAPER)
    d.text((14, 300 * S + 40), "Floor 3, Rootwell Fogwood: the plan on paper (300 x 300 tiles). Nothing here is built yet.", font=font(17, True), fill=PAPER)
    im.save(out / "01_country.png")


def town(out):
    S = 18
    x, y, w, h = D.TOWN
    im = Image.new("RGB", (w * S, h * S + 60), FOREST)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, (w - 1) * S, (h - 1) * S), 9 * S, fill=(104, 132, 82), outline=(66, 44, 28), width=S)
    for p, wd in D.STREETS:
        stroke(d, p, S, wd, (182, 160, 122), (118, 98, 68))
    for p in D.TOWN_ROOTS:
        stroke(d, p, S, 4, ROOT_C, (66, 44, 28))
    for (a, b), t in (((23, 42), 0), ((29, 21), 0), ((57, 23), 0), ((62, 45), 0), ((47, 54), 0)):   # streets pass under the roots
        stroke(d, [(a - 1.4, b), (a + 1.4, b)], S, 3.2, (214, 184, 120), INK)
    cols = {"inn": (214, 150, 88), "guild": (150, 140, 190), "shop": (206, 180, 110), "bank": (230, 206, 96), "house": (170, 126, 86), "kennel": (130, 180, 150)}
    for n, (a, b, bw, bh), k in D.BUILDINGS:
        d.rectangle((a * S, b * S, (a + bw) * S, (b + bh) * S), fill=cols[k], outline=INK, width=4)
    for p in D.BOUGHWALK:
        q = line(*p)
        for i in range(0, len(q) - 6, 12):
            d.line((q[i][0] * S, q[i][1] * S, q[i + 6][0] * S, q[i + 6][1] * S), fill=(255, 240, 170), width=5)
        a, b = p[1]
        d.ellipse(((a - 2) * S, (b - 2) * S, (a + 2) * S, (b + 2) * S), outline=(255, 240, 170), width=5)
    for n, (a, b, bw, bh), k in D.BUILDINGS:
        size = 17 if bw > 7 else 14
        words, lines = n.split(), [""]
        for q in words:
            if d.textlength((lines[-1] + " " + q).strip(), font=font(size, True)) > bw * S - 8 and lines[-1]:
                lines.append(q)
            else:
                lines[-1] = (lines[-1] + " " + q).strip()
        text(d, ((a + bw / 2) * S, (b + bh / 2) * S), "\n".join(lines), size)
    d.polygon([(a * S, b * S) for a, b in D.TRUNK], fill=(168, 118, 66), outline=INK, width=8)
    d.line((44 * S, 25 * S, 44 * S, 40 * S), fill=INK, width=5)
    d.line((29 * S, 41 * S, 44 * S, 41 * S), fill=INK, width=5)
    a, b = D.WELL
    d.ellipse(((a - 3) * S, (b - 3) * S, (a + 3) * S, (b + 3) * S), fill=WATER, outline=PAPER, width=4)
    text(d, (36.5 * S, 30 * S), "Temple of the Well", 19)
    text(d, (51 * S, 33 * S), "Depot, mail\nand bank", 21)
    text(d, (42 * S, 45 * S), "THE HOLLOW\n(Lantern Hall, stairs up)", 20)
    for i in range(4):
        q = 34 + i * 4.6
        d.ellipse((q * S - 9, 50.6 * S - 9, q * S + 9, 50.6 * S + 9), fill=(255, 150, 60), outline=INK, width=2)
    for n, (a, b) in D.GATES.items():
        d.ellipse((a * S - 16, b * S - 16, a * S + 16, b * S + 16), fill=(255, 220, 90), outline=INK, width=3)
        text(d, (min(max(a * S, 80), w * S - 80), min(max(b * S + 28, 30), h * S - 30)), n, 20, (255, 226, 130))
    d.rectangle((0, h * S, w * S, h * S + 60), fill=INK)
    d.text((14, h * S + 8), "Rootwell, ground level (84 x 76 tiles). Brown = the five great roots, streets pass under them. Orange = the Floor Beacon.", font=font(18), fill=PAPER)
    d.text((14, h * S + 32), "Pale dashes = the Boughwalk, rope bridges one level up, to four decks (circles).", font=font(18), fill=PAPER)
    im.save(out / "02_rootwell.png")


NOTES = {
    "f3_tangle": (("quiet entrance, fire, sign", (7, 24)), ("the Knot", (32, 24)), ("Hollowgrin's Seat", (57, 24))),
    "f3_mire": (("quiet landing", (64, 34)), ("the Sunk Chapel\n(dry floor, rest here)", (20, 18)), ("the Swallow: the nest,\nway down to the Rootmire", (36, 31)),
                ("the Heron Post", (39, 11)), ("Bent Willow", (17, 42))),
}


def ground(gid, out, name):
    g, S, rng = D.GROUNDS[gid], 20, random.Random(9)
    x0, y0, w, h = g["rect"]
    t = tiles(g["shape"], w, h)
    im = Image.new("RGB", (w * S, h * S + 56), FOREST)
    d = ImageDraw.Draw(im)
    near = {(x + a, y + b) for x, y in t for a in range(-4, 5) for b in range(-4, 5) if a * a + b * b <= 16}
    for y in range(h):
        for x in range(w):
            k = rng.randint(-6, 6)
            c = OPEN if (x, y) in t else (WATER if g.get("water") else (96, 66, 40)) if (x, y) in near else FOREST
            d.rectangle((x * S, y * S, x * S + S - 1, y * S + S - 1), fill=tuple(v + k for v in c))
    for a, b in D.FOG_POCKETS.get(gid, ()):
        d.ellipse(((a - 1.5) * S, (b - 1.5) * S, (a + 2.5) * S, (b + 2.5) * S), fill=(176, 188, 184), outline=(130, 142, 138), width=3)
    for n, (a, b) in NOTES[gid]:
        d.ellipse((a * S - 8, b * S - 8, a * S + 8, b * S + 8), fill=(255, 220, 90), outline=INK, width=2)
        text(d, (min(max(a * S, 130), w * S - 130), b * S - 26), n, 20)
    a, b = g["gate"][0] - x0, g["gate"][1] - y0
    text(d, (min(max(a * S, 40), w * S - 40), b * S + 44), "GATE", 22, (255, 226, 130))
    d.rectangle((2 * S, (h - 2) * S, 17 * S, (h - 2) * S + 5), fill=PAPER)
    d.text((2 * S, (h - 2) * S - 24), "one screen (15 tiles)", font=font(16, True), fill=PAPER)
    d.rectangle((0, h * S, w * S, h * S + 56), fill=INK)
    wall = "blue = water, the walls of this ground" if g.get("water") else "brown = great roots, the walls of this ground"
    d.text((12, h * S + 6), f"{g['title']}, levels {g['levels'][0]} to {g['levels'][1]} ({w} x {h} tiles)", font=font(20, True), fill=PAPER)
    d.text((12, h * S + 31), f"pale green = where you walk    {wall}" + ("    grey = fog pockets" if gid in D.FOG_POCKETS else ""), font=font(17), fill=PAPER)
    im.save(out / name)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".local" / "review" / "floor3"
    out.mkdir(parents=True, exist_ok=True)
    bad = check()
    country(out)
    town(out)
    ground("f3_tangle", out, "03_lurkfog_tangle.png")
    ground("f3_mire", out, "04_mosswallow_mire.png")
    print(f"wrote four pictures to {out}")
    for b in bad:
        print("PROBLEM:", b)
    print("RESULT:", "PASS" if not bad else f"{len(bad)} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
