#!/usr/bin/env python3
"""Finish item icons made with the creature pipeline (art/ITEM_RULES.md) and build the review sheet.

  sh art/pipeline/render.sh item_<name>        # first: Blender render + pixel cleanup
  python tools/make_item_icons.py              # every art/models/item_*.py that has been rendered
  python tools/make_item_icons.py item_inn_tankard item_plains_map
  python tools/make_item_icons.py --game       # AR5, FB6: every approved icon of ours as client sheets (the Armoury's
                                               # nine and each "approved": true row of art/items/install.json)
  python tools/make_item_icons.py --check      # the install list: missing icons, two icons on one item
  python tools/make_item_icons.py --selftest   # one non-Armoury icon through a throw-away copy of the client files

For each item: takes the east view's standing frame, centres the item on a 32x32 tile (Tibia items sit in the
middle of their tile, a pixel or two low-right) and writes art/output/<name>/icon.png and icon_4x.png.
Review sheet: ART_FOR_JAY/items_review.png, each item at 4x beside the Grok version (if any) and the closest Tibia
item, then all of them at real size on grass. The Tibia items are drawn from the client files on this PC for
comparison only (ART_FOR_JAY/ and .local/ are git-ignored; never commit, ship or trace them).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art" / "output"
BG = (196, 194, 188)

# our item -> the closest Tibia item (id in the 15.11 client), compared side by side, never copied
LOOKALIKES = {
    "item_briarguard_sabre": 3273,          # sabre
    "item_copsewood_bow": 3350,             # bow
    "item_wand_of_ember_script": 3071,      # wand of inferno
    "item_thornward_rod": 3066,             # snakebite rod
    "item_millrace_boots": 3552,            # leather boots
    "item_shrinekeepers_pendant": 3025,     # ancient amulet
    "item_wardens_signet": 31592,           # signet ring
    "item_inn_tankard": 32072,              # beer mug
    "item_brass_spyglass": 9616,            # bejeweled ship's telescope
    "item_plains_map": 5090,                # treasure map
    "item_message_bottle": 5802,            # message in a bottle
}


def icon(name: str, nudge=(1, 1)) -> Image.Image | None:
    f = OUT / name / "frames" / "E_0.png"
    if not f.exists():
        return None
    im = Image.open(f).convert("RGBA")
    box = im.getbbox()
    if not box:
        return None
    item = im.crop(box)
    if item.width > 32 or item.height > 32:
        print(f"  warning: {name} is {item.width}x{item.height} px: bigger than its 32x32 tile (shrink SIZE)")
    tile = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    x = max(0, min(32 - item.width, (32 - item.width) // 2 + nudge[0]))
    y = max(0, min(32 - item.height, (32 - item.height) // 2 + nudge[1]))
    tile.paste(item, (x, y), item)
    tile.save(OUT / name / "icon.png")
    tile.resize((128, 128), Image.Resampling.NEAREST).save(OUT / name / "icon_4x.png")
    return tile


def tibia_items(ids):
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from spriteview import Sprites, load_items
        items, spr = load_items(), Sprites()
        out = {}
        for i in ids:
            it = items.get(i)
            if it and it["sprites"]:
                out[i] = (it["name"], spr.get(it["sprites"][0]).convert("RGBA"))
        return out
    except Exception as e:                       # no client files on this machine: sheet without Tibia items
        print(f"  (no Tibia reference items: {e})")
        return {}


def grok_version(name):
    f = ROOT / "ART_FOR_JAY" / "grok_out" / f"{name}.png"
    return Image.open(f).convert("RGBA") if f.exists() else None


def big(im, z=4):
    return im.resize((im.width * z, im.height * z), Image.Resampling.NEAREST)


def sheet(rows, path):
    Z = 4
    cw, ch = 3 * 32 * Z + 70, 32 * Z + 34
    cols = 2
    nrows = (len(rows) + cols - 1) // cols
    grass_f = ROOT / ".local" / "artref" / "ground.png"
    grass = Image.open(grass_f).convert("RGBA").crop((0, 0, 32, 32)) if grass_f.exists() else Image.new("RGBA", (32, 32), (70, 120, 50, 255))
    strip_h = 32 * 2 + 70
    img = Image.new("RGB", (cols * cw + 20, nrows * ch + 40 + strip_h), BG)
    d = ImageDraw.Draw(img)
    d.text((10, 8), "Each item: ours (Claude, pipeline)  |  Grok + clean-up  |  closest Tibia item.  4x.  "
                    "Bottom: real size on grass (ours / Tibia).  Tibia and Grok shown for comparison only.", fill=(40, 34, 30))
    for n, (name, ours, grok, tib) in enumerate(rows):
        x, y = 10 + (n % cols) * cw, 30 + (n // cols) * ch
        for k, im in enumerate((ours, grok, tib[1] if tib else None)):
            if im is not None:
                b = big(im, Z)
                img.paste(b, (x + k * (32 * Z + 20), y), b)
        d.text((x, y + 32 * Z + 4), name.replace("item_", "").replace("_", " "), fill=(20, 60, 30))
        if tib:
            d.text((x + 2 * (32 * Z + 20), y + 32 * Z + 4), tib[0], fill=(100, 40, 30))
    sy = nrows * ch + 40
    d.text((10, sy), "real size: top row ours, bottom row the Tibia item", fill=(40, 34, 30))
    for n, (name, ours, grok, tib) in enumerate(rows):
        for k, im in enumerate((ours, tib[1] if tib else None)):
            g = grass.copy()
            if im is not None:
                g.alpha_composite(im.crop((0, 0, 32, 32)))
            img.paste(g, (10 + n * 36, sy + 16 + k * 36))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    print(f"wrote {path.relative_to(ROOT)}")


# ------------------------------------------------------------------ our own item icons in the game (AR5, FB6)
GAME = ROOT / "art" / "items" / "game"
INSTALL = ROOT / "art" / "items" / "install.json"      # FB6: the one list of every other icon of ours and the item it takes over


def install_rows(everything=False):
    """FB6: the rows of art/items/install.json that go into the game: only rows with "approved": true (Jay has said the
    batch looks good and the lead has judged its fit), or every row for the self-test's throw-away copy."""
    import json
    rows = json.loads(INSTALL.read_text(encoding="utf-8"))["rows"] if INSTALL.exists() else []
    return [r for r in rows if everything or r.get("approved") is True]


def check_rows(rows=None, armoury=None):
    """Problems that would put the wrong picture on something: returns (errors, notes). An error: a row with no finished
    32x32 icon, or two installed pieces on one Tibia item (the item is drawn once, so both would get one picture, and so
    would every ordinary use of it: each custom item needs a spare item of its own before it is approved)."""
    import json
    import re
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_gear
    every = json.loads(INSTALL.read_text(encoding="utf-8"))["rows"] if INSTALL.exists() else []
    rows = install_rows() if rows is None else rows
    armoury = {iid: v[0] for iid, v in gen_gear.OWN_PIECES.items()} if armoury is None else armoury
    errors, notes, seen = [], [], dict(armoury)
    for r in rows:
        f = OUT / r["icon"] / "icon.png"
        if not f.exists():
            errors.append(f"{r['icon']}: no finished icon at {f.relative_to(ROOT)}")
        elif Image.open(f).size != (32, 32):
            errors.append(f"{r['icon']}: icon.png is not 32x32")
        if r["item"] in seen:
            errors.append(f"{r['icon']}: item {r['item']} is already drawn as {seen[r['item']]}; give it a spare item of its own")
        seen[r["item"]] = r["icon"]
    waiting = {}
    for r in every:
        if r.get("approved") is not True:
            waiting.setdefault(r["item"], []).append(r["icon"])
    for iid, names in sorted(waiting.items()):
        if len(names) > 1 or iid in seen:
            notes.append(f"item {iid} is shared by {', '.join(names)}{' and an installed piece' if iid in seen else ''}: "
                         "each needs a spare item of its own before it is approved")
    lua = ""
    for f in (ROOT / "server" / "data-spirebound").rglob("*.lua"):
        lua += f.read_text(encoding="utf-8", errors="replace")
    for r in rows:
        n = len(re.findall(rf"(?<![\w.]){r['item']}(?![\w.])", lua))
        if n > 4:
            notes.append(f"{r['icon']}: item {r['item']} appears {n} times in the server's files; make sure no ordinary thing uses it")
    errors += wire_errors()
    return errors, notes


def wire_tables():
    """(client, server) tier classes by item id, or None when this PC has not both files (the client's own item table,
    and the built server's)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import install_effects as fx
    ours = ROOT / ".local" / "client" / "data" / "things" / "1511" / "appearances-spirebound.dat"   # what the client reads
    srv = ROOT / ".build" / "server" / "data" / "items" / "appearances.dat"
    if not ours.exists() or not srv.exists():
        return None
    return fx.item_tier_classes(ours.read_bytes()), fx.item_tier_classes(srv.read_bytes())


def wire_errors(tables=None, listed=None):
    """An item is sent with one byte more when it has a tier class, and the client reads that byte when ITS table says
    so. Where the two tables differ the client throws the whole packet away and the item never shows (found in the real
    client 2026-12-23 on items 21348 and 21350). Every such item must stand in art/items/server_flags.json, which the
    server build writes into the server's table."""
    sys.path.insert(0, str(ROOT / "tools"))
    import install_effects as fx
    tables = wire_tables() if tables is None else tables
    if tables is None:
        return []
    listed = fx.tier_table() if listed is None else listed
    cl, sv = tables
    out = []
    for iid in sorted(cl):
        if iid in sv and cl[iid] != sv[iid] and listed.get(iid) != cl[iid]:
            out.append(f"item {iid}: the client reads tier class {cl[iid]}, the server sends {sv[iid]}; add it to "
                       "art/items/server_flags.json or the item will never show in the client")
    return out


def write_game_sheet(out: Path = GAME, rows=None):
    """Our own item icons as client sprite sheets and one manifest (art/items/game/), which tools/install_effects.py
    reads: each listed Tibia item is drawn with our icon and named as ours. First the nine Armoury pieces
    (tools/gen_gear.py OWN_PIECES, AR5), then every approved row of art/items/install.json (FB6), 36 icons a sheet.
    Reads the finished icon.png only, never re-renders it (the icons are the approved pictures)."""
    import json
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_gear
    from make_creature_sheets import cip_sheet
    rows = install_rows() if rows is None else rows
    errors, notes = check_rows(rows)
    if errors:
        raise SystemExit("make_item_icons: " + "; ".join(errors))
    out.mkdir(parents=True, exist_ok=True)
    pieces = []
    for iid, (name, *_rest) in sorted(gen_gear.OWN_PIECES.items()):
        lp = next(p for p in gen_gear.ladder_pieces() if p["item"] == iid)
        pieces.append({"name": name, "item": iid, "label": lp["name"], "level": lp["level"]})
    for r in rows:
        pieces.append({"name": r["icon"], "item": int(r["item"]), **({"label": r["label"]} if r.get("label") else {}),
                       **({"batch": r["batch"]} if r.get("batch") else {})})
    sheets = []
    for old in list(out.glob("items_*.bmp.lzma")) + list(out.glob("items_*.png")):
        old.unlink()
    for s in range(0, len(pieces), 36):
        sheet_img = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        for k, pc in enumerate(pieces[s:s + 36]):
            ic = Image.open(OUT / pc["name"] / "icon.png").convert("RGBA")
            if ic.size != (32, 32):
                raise SystemExit(f"{pc['name']}/icon.png is {ic.size}, not 32x32")
            cell = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            cell.paste(ic, (32, 32))                   # a 1x1 item is drawn on the bottom-right tile of its 64 px cell
            sheet_img.paste(cell, ((k % 6) * 64, (k // 6) * 64))
            pc["sprite"] = s + k
        n = s // 36
        (out / f"items_{n}.bmp.lzma").write_bytes(cip_sheet(sheet_img))
        sheet_img.save(out / f"items_{n}.png")
        sheets.append({"file": f"items_{n}.bmp.lzma", "count": len(pieces[s:s + 36])})
    (out / "items.json").write_bytes((json.dumps({"sheets": sheets, "pieces": pieces}, indent=1) + "\n").encode("utf-8"))
    print(f"make_item_icons: {len(pieces)} icons of ours ({len(gen_gear.OWN_PIECES)} Armoury, {len(rows)} from install.json) "
          f"in {len(sheets)} sheet(s), {out}")
    for n in notes:
        print("  note:", n)


def client_errors():
    """The install step's last check: today's whole install list goes into a throw-away copy of the client's files and
    is read back as the client reads it (tools/install_effects.py check). Jay's client is not touched. [] when this PC
    has no client files."""
    import json
    import shutil
    import tempfile
    sys.path.insert(0, str(ROOT / "tools"))
    import install_effects as fx
    real = ROOT / ".local" / "client" / "data" / "things" / "1511"
    if not (real / "catalog-content.json").exists():
        return []
    with tempfile.TemporaryDirectory() as tmp:
        things = Path(tmp) / "client" / "data" / "things" / "1511"
        things.mkdir(parents=True)
        cat = json.loads((real / "catalog-content.json").read_text())
        state = json.loads((real / "spirebound_effects.json").read_text()) if (real / "spirebound_effects.json").exists() else {}
        app = next(c for c in cat if c.get("type") == "appearances")["file"]
        for f in {"catalog-content.json", "spirebound_effects.json", app, state.get("original", app)}:
            if (real / f).exists():
                shutil.copy(real / f, things / f)
        import contextlib
        import io
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                fx.install_client(Path(tmp) / "client")
                fx.check_client(Path(tmp) / "client")
        except AssertionError as e:
            return [f"installed in a copy of the client files, the check fails: {e}"]
    return []


def selftest():
    """FB6's proof: one icon that is not an Armoury piece goes the whole way into a throw-away copy of the client files and
    is read back the way the client reads it. Jay's own client files are not touched (checked)."""
    import hashlib
    import json
    import lzma
    import shutil
    import tempfile
    sys.path.insert(0, str(ROOT / "tools"))
    real = ROOT / ".local" / "client" / "data" / "things" / "1511"
    errors, _ = check_rows([{"icon": "item_agnas_wreath", "item": 3605}, {"icon": "item_tams_pendant", "item": 3605}])
    assert any("already drawn" in e for e in errors), "two icons on one item were not refused"
    import install_effects as fx
    obj = lambda iid, fl: fx.field(1, fx.field(1, iid) + fx.field(3, fl))
    dat = obj(7, fx.field(18, 1)) + obj(8, fx.field(18, 1) + fx.field(48, fx.field(1, 2)))
    assert fx.item_tier_classes(dat) == {7: 0, 8: 2}
    assert wire_errors(({7: 1, 8: 2}, fx.item_tier_classes(dat)), {}), "a tier class the server lacks was not caught"
    fixed = fx.patch_item_tiers(dat, {7: 1})
    assert fx.item_tier_classes(fixed) == {7: 1, 8: 2} and fx.patch_item_tiers(fixed, {7: 1}) == fixed
    assert not wire_errors(({7: 1, 8: 2}, fx.item_tier_classes(fixed)), {})
    errors, _ = check_rows([{"icon": "item_no_such_icon", "item": 3605}])
    assert any("no finished icon" in e for e in errors), "a row with no icon was not refused"
    assert install_rows() == [r for r in install_rows(True) if r.get("approved") is True]
    if not (real / "catalog-content.json").exists():
        print("make_item_icons selftest: ok (rules only: no client files on this machine)")
        return
    def digest():
        return hashlib.sha256(b"".join((real / f).read_bytes() for f in ("catalog-content.json", "appearances-spirebound.dat")
                                       if (real / f).exists())).hexdigest()
    before = digest()
    row = {"icon": "item_agnas_wreath", "item": 3605, "label": "Agna's wreath", "batch": "selftest"}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        things = tmp / "client" / "data" / "things" / "1511"
        things.mkdir(parents=True)
        cat = json.loads((real / "catalog-content.json").read_text())
        state = json.loads((real / "spirebound_effects.json").read_text()) if (real / "spirebound_effects.json").exists() else {}
        app = next(c for c in cat if c.get("type") == "appearances")["file"]
        for f in {"catalog-content.json", "spirebound_effects.json", app, state.get("original", app)}:
            if (real / f).exists():
                shutil.copy(real / f, things / f)
        write_game_sheet(tmp / "game", [row])
        import install_effects as fx
        fx.ARMOURY = tmp / "game"
        fx.install_client(tmp / "client")
        fx.check_client(tmp / "client")
        m = json.loads((tmp / "game" / "items.json").read_text())
        pc = next(p for p in m["pieces"] if p["name"] == row["icon"])
        cat2 = json.loads((things / "catalog-content.json").read_text())
        sheet = next(c for c in cat2 if "armoury" in str(c.get("file", "")) and
                     c["firstspriteid"] + 36 > c["firstspriteid"] + pc["sprite"] % 36 and c["file"].endswith(f"armoury-{pc['sprite'] // 36}.bmp.lzma"))
        sprite_id = sheet["firstspriteid"] + pc["sprite"] % 36
        data = (things / fx.OURS).read_bytes()
        obj = next(v for num, wt, v, raw in fx.top_fields(data) if num == 1
                   and next((x for n, w, x, _ in fx.top_fields(v) if n == 1), None) == row["item"])
        sprites = [x4 for n, w, x, _ in fx.top_fields(obj) if n == 2 for n3, w3, i3, _ in fx.top_fields(x) if n3 == 3
                   for n4, w4, x4, _ in fx.top_fields(i3) if n4 == 5]
        assert sprites == [sprite_id], f"item {row['item']} is drawn with sprites {sprites}, not ours ({sprite_id})"
        name = next(x for n, w, x, _ in fx.top_fields(obj) if n == 4)
        assert name == row["label"].encode(), f"the client would call it {name!r}"
        raw = (things / sheet["file"]).read_bytes()                 # decode the sheet as the client does
        i = 0
        while raw[i] == 0:
            i += 1
        i += 5
        while raw[i] & 0x80:
            i += 1
        i += 1
        lclppb = raw[i]
        filt = {"id": lzma.FILTER_LZMA1, "dict_size": int.from_bytes(raw[i + 1:i + 5], "little"), "lc": lclppb % 9,
                "lp": (lclppb // 9) % 5, "pb": lclppb // 45}
        bmp = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[filt]).decompress(raw[i + 13:])
        import io
        pic = Image.open(io.BytesIO(bmp)).convert("RGBA")
        k = pc["sprite"] % 36
        got = pic.crop(((k % 6) * 64 + 32, (k // 6) * 64 + 32, (k % 6) * 64 + 64, (k // 6) * 64 + 64))
        want = Image.open(OUT / row["icon"] / "icon.png").convert("RGBA")
        same = sum(1 for a, b in zip(got.getdata(), want.getdata()) if (a == b) or (a[3] == 0 and b[3] == 0))
        assert same == 1024, f"only {same} of 1024 pixels of the installed sprite are our icon"
        assert len(m["pieces"]) == len(__import__("gen_gear").OWN_PIECES) + 1
    assert digest() == before, "the self-test changed Jay's own client files"
    print(f"make_item_icons selftest: ok ({row['icon']} installed in a copy of the client files as item {row['item']}, "
          f"sprite {sprite_id}, named \"{row['label']}\", all 1024 pixels ours; two icons on one item refused; Jay's client untouched)")


def main():
    if sys.argv[1:] == ["--game"]:
        write_game_sheet()
        return
    if sys.argv[1:] == ["--selftest"]:
        selftest()
        return
    if sys.argv[1:] == ["--check"]:
        errors, notes = check_rows()
        errors += client_errors()
        for n in notes:
            print("note:", n)
        for e in errors:
            print("ERROR:", e)
        print(f"make_item_icons check: {len(install_rows())} approved rows of {len(install_rows(True))}, {len(errors)} error(s)")
        raise SystemExit(1 if errors else 0)
    names = sys.argv[1:] or sorted(p.stem for p in (ROOT / "art" / "models").glob("item_*.py") if p.stem != "item_kit")
    tib = tibia_items([LOOKALIKES[n] for n in names if n in LOOKALIKES])
    rows = []
    for n in names:
        ic = icon(n)
        if ic is None:
            print(f"  {n}: not rendered yet (sh art/pipeline/render.sh {n})")
            continue
        rows.append((n, ic, grok_version(n), tib.get(LOOKALIKES.get(n))))
        print(f"  {n}: icon.png")
    if rows:
        sheet(rows, ROOT / "ART_FOR_JAY" / "items_review.png")


if __name__ == "__main__":
    main()
