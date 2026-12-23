#!/usr/bin/env python3
"""The effect viewer (PL7, 2026-12-22): every frame of any spell effect or missile the client has, by number or by the
server's name for it, and the rank looks of the signature spells laid side by side.

No session can watch a spell play, and a rank look is "the reward a player sees for hundreds of casts", so before a
rank look is called finished its three ranks are looked at here, frame by frame.

  python art/workbench/fxview.py effect 35 CONST_ME_FIREAREA SpireFx.STEEL_ARC    # frames in a row, 3x, on grass-grey
  python art/workbench/fxview.py missile CONST_ANI_SNIPERARROW 49
  python art/workbench/fxview.py ranks                                             # the 12 signature spells, rank 1/2/3
  python art/workbench/fxview.py selftest

Pictures hold the client's own (stock) effects and stay under .local/review/tools/fxview/ (never committed).
Names need .local/review/tools/fxview/consts.txt: one line of NAME=number pairs printed by a test server (the tool
says how if it is missing). Our own effects (SpireFx, ids 401 and up) are read from art/effects/output/.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / ".local" / "review" / "tools" / "fxview"
SPELLS = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "spells.lua"
BG = (96, 112, 84)
_cache = {}


def consts() -> dict:
    f = OUT / "consts.txt"
    if not f.exists():
        return {}
    return {k: int(v) for k, v in re.findall(r"(CONST_(?:ME|ANI)_\w+)=(\d+)", f.read_text(encoding="utf-8"))}


def spirefx() -> dict:
    t = SPELLS.read_text(encoding="utf-8")
    block = t[t.index("SpireFx = {"):]
    block = block[:block.index("\n}")]
    return {k: int(v) for k, v in re.findall(r"(\w+)\s*=\s*(\d+)", block)}


def things(cat: int) -> dict:
    """id -> dict(sprites, pw, ph, pd, layers, phases) for effects (cat 3) or missiles (cat 4) in the client's file."""
    if cat in _cache:
        return _cache[cat]
    from spriteview import fields, packed, THINGS
    out = {}
    for num, wt, v in fields(next(THINGS.glob("appearances-*.dat")).read_bytes()):
        if num != cat:
            continue
        tid, info = None, None
        for n2, w2, v2 in fields(v):
            if n2 == 1:
                tid = v2
            elif n2 == 2 and w2 == 2 and info is None:
                for n3, w3, v3 in fields(v2):
                    if n3 == 3 and w3 == 2:
                        info = {"sprites": [], "pw": 1, "ph": 1, "pd": 1, "layers": 1}
                        for n4, w4, v4 in fields(v3):
                            if n4 in (1, 2, 3, 4):
                                info[{1: "pw", 2: "ph", 3: "pd", 4: "layers"}[n4]] = v4
                            elif n4 == 5:
                                info["sprites"] += packed(v4) if w4 == 2 else [v4]
        if tid is not None and info and info["sprites"]:
            per = info["pw"] * info["ph"] * info["pd"] * info["layers"]
            info["phases"] = max(1, len(info["sprites"]) // per)
            out[tid] = info
    _cache[cat] = out
    return out


def resolve(word: str):
    """A number, CONST_ME_x / CONST_ANI_x or SpireFx.x -> (id, label)."""
    if word.isdigit():
        return int(word), word
    if word.startswith("SpireFx."):
        return spirefx()[word[8:]], word
    c = consts()
    if word not in c:
        raise SystemExit(f"fxview: no number known for {word}. Print the names once from a test server "
                         f"(a script that logs name=_G[name] for each) into {OUT / 'consts.txt'}.")
    return c[word], word


def frames(tid: int, cat: int = 3) -> list:
    """Every frame of a thing as RGBA pictures (missiles: the nine directions of its first frame)."""
    if cat == 3 and tid >= 401:
        name = {v: k for k, v in spirefx().items()}.get(tid, "").lower()
        fs = sorted((ROOT / "art" / "effects" / "output" / name).glob("frame_*.png"))
        if fs:
            return [Image.open(f).convert("RGBA") for f in fs]
    info = things(cat).get(tid)
    if not info:
        return []
    import spriteview as sv
    spr = _cache.setdefault("spr", sv.Sprites())
    per = info["pw"] * info["ph"] * info["pd"] * info["layers"]
    ids = info["sprites"][:per] if cat == 4 else [info["sprites"][p * per] for p in range(info["phases"])]
    return [im.convert("RGBA") for im in (spr.get(i) for i in ids) if im is not None]


def strip(fs, zoom=3, cell=None):
    cell = cell or max([64] + [max(f.size) for f in fs])
    im = Image.new("RGBA", (max(1, len(fs)) * cell, cell), BG + (255,))
    for i, f in enumerate(fs):
        im.alpha_composite(f, (i * cell + cell - f.width, cell - f.height))
    return im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).convert("RGB")


def show(words, cat):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for w in words:
        tid, label = resolve(w)
        fs = frames(tid, cat)
        rows.append((f"{label} = {tid}: {len(fs)} frame(s)", strip(fs, 2) if fs else None))
        print(rows[-1][0])
    h = sum((r[1].height if r[1] else 10) + 18 for r in rows) + 6
    sheet = Image.new("RGB", (max([400] + [r[1].width for r in rows if r[1]]) + 12, h), (150, 150, 150))
    d, y = ImageDraw.Draw(sheet), 4
    for text, im in rows:
        d.text((6, y), text, fill=(20, 20, 40))
        y += 14
        if im:
            sheet.paste(im, (6, y))
            y += im.height
        y += 4
    out = OUT / ("missiles.png" if cat == 4 else "effects.png")
    sheet.save(out)
    print("picture:", out)


# ---------------------------------------------------------------------------------------------------- rank looks
FIELD = re.compile(r"\b(cast|shoot|effect|impact2)\s*=\s*(CONST_(?:ME|ANI)_\w+|SpireFx\.\w+)")


def signature_spells():
    """[(name, [look at rank 1, 2, 3])] for every row with ranks = true; a look is {cast, shoot, effect, impact2}."""
    out = []
    for line in SPELLS.read_text(encoding="utf-8").splitlines():
        if "ranks = true" not in line or not line.lstrip().startswith("{ name"):
            continue
        name = re.search(r'name = "([^"]+)"', line).group(1)
        ev = re.search(r"evolve = \{ (\{.*?\}) \},", line)
        steps = re.findall(r"\{([^{}]*)\}", ev.group(1)) if ev else []
        base_text = line.replace(ev.group(0), "") if ev else line
        base_text = re.sub(r"gains = \{.*", "", base_text)
        look = dict(FIELD.findall(base_text))
        looks = [dict(look)]
        for s in steps[:2]:
            look = dict(look, **dict(FIELD.findall(s)))
            looks.append(dict(look))
        while len(looks) < 3:
            looks.append(dict(looks[-1]))
        out.append((name, looks))
    return out


def ranks():
    OUT.mkdir(parents=True, exist_ok=True)
    spells = signature_spells()
    rowh, sheets, lines = 64 * 2 + 30, [], []
    for name, looks in spells:
        row = Image.new("RGB", (1500, rowh * 3 + 20), (150, 150, 150))
        d = ImageDraw.Draw(row)
        d.text((6, 2), name, fill=(20, 20, 60))
        for r, look in enumerate(looks):
            y, x = 18 + r * rowh, 6
            changed = [k for k in look if r and look.get(k) != looks[r - 1].get(k)]
            text = f"rank {r + 1}: " + ", ".join(f"{k} {v.replace('CONST_', '')}" for k, v in look.items())
            d.text((x, y), text + (f"   (new at this rank: {', '.join(changed)})" if changed else ("   (no change)" if r else "")),
                   fill=(20, 20, 20) if (changed or not r) else (150, 30, 30))
            lines.append(f"{name} | {text} | {'new: ' + ', '.join(changed) if changed else ('SAME AS BEFORE' if r else 'base')}")
            for k in ("cast", "shoot", "effect", "impact2"):
                if k not in look:
                    continue
                tid, _ = resolve(look[k])
                fs = frames(tid, 4 if k == "shoot" else 3)
                if k == "shoot":
                    fs = fs[:3]
                if fs:
                    im = strip(fs[:8], 2)
                    row.paste(im, (x, y + 14))
                    d.text((x + 2, y + 16), k, fill=(255, 255, 255))
                    x += im.width + 8
        sheets.append(row)
    for i in range(0, len(sheets), 4):
        part = sheets[i:i + 4]
        page = Image.new("RGB", (1500, sum(p.height for p in part)), (150, 150, 150))
        y = 0
        for p in part:
            page.paste(p, (0, y))
            y += p.height
        page.save(OUT / f"rank_looks_{i // 4 + 1}.png")
    (OUT / "rank_looks.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"pictures: {OUT / 'rank_looks_1.png'} ... ({(len(sheets) + 3) // 4} pages)")


def selftest():
    s = signature_spells()
    assert len(s) >= 12, f"only {len(s)} signature spells read from spells.lua"
    assert all(len(l) == 3 for _, l in s)
    assert spirefx()["STEEL_ARC"] == 401
    hs = dict(s)["Heavy Strike"]
    assert hs[0].get("effect") and hs[1] != hs[0], "Heavy Strike's rank 2 look was not read"
    print("fxview selftest: ok")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == "effect":
        show(argv[1:], 3)
    elif argv[0] == "missile":
        show(argv[1:], 4)
    elif argv[0] == "ranks":
        ranks()
    elif argv[0] == "selftest":
        selftest()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
