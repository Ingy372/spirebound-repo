#!/usr/bin/env python3
"""Put Spirebound's own spell effects (art/effects/game/, made by art/effects/make_fx.py) into the game.

  python tools/install_effects.py client [client_dir]     the game client: new sprite sheets + effect entries
  python tools/install_effects.py server <appearances.dat>  the server's copy: the effect ids, so it agrees to send them
  python tools/install_effects.py check [client_dir]      decode the installed sheets the way the client does

Missiles of our own (the thing that flies from caster to target) ride along when art/effects/game/missiles.json is
there (made by art/effects/pack_missiles.py): nine pictures each, one per direction, numbers 101 and up
(SpireMissile in spells.lua). SPIREBOUND_FX_GAME=<folder> reads the effect and missile pack from another folder
(a staging build tried on a test copy before anything is installed).

Standard library only (runs on Windows Python or WSL's python3). Safe to run again and again: the client keeps its
original appearances file untouched and gets a patched copy, rebuilt from the original every time.
Effect ids come from SpireFx in server/data-spirebound/lib/spirebound/spells.lua (401 and up).
"""
from __future__ import annotations

import json
import lzma
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME = Path(os.environ.get("SPIREBOUND_FX_GAME") or ROOT / "art" / "effects" / "game")
MISSILE_SHEET_PREFIX = "sprites-spirebound-missiles-"     # starts with SHEET_PREFIX, so the same clean-up finds them
OURS = "appearances-spirebound.dat"
SHEET_PREFIX = "sprites-spirebound-"
STATE = "spirebound_effects.json"


# ---------------------------------------------------------------- protobuf, by hand
def varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def field(num: int, value) -> bytes:
    if isinstance(value, int):
        return varint(num << 3) + varint(value)
    return varint((num << 3) | 2) + varint(len(value)) + value


def read_varint(b: bytes, i: int):
    v = s = 0
    while True:
        c = b[i]
        i += 1
        v |= (c & 0x7F) << s
        if c < 0x80:
            return v, i
        s += 7


def top_fields(b: bytes):
    i = 0
    while i < len(b):
        start = i
        key, i = read_varint(b, i)
        num, wt = key >> 3, key & 7
        if wt == 0:
            v, i = read_varint(b, i)
        elif wt == 2:
            n, i = read_varint(b, i)
            v, i = b[i:i + n], i + n
        elif wt == 5:
            v, i = b[i:i + 4], i + 4
        elif wt == 1:
            v, i = b[i:i + 8], i + 8
        else:
            raise ValueError("bad wire type")
        yield num, wt, v, b[start:i]


def effect_message(e: dict, first_sprite: int | None) -> bytes:
    """One Appearance (an effect). first_sprite None = id only (the server needs nothing else)."""
    level, color = e["light"]
    flags = field(23, field(1, level) + field(2, color)) if level else b""
    if e.get("top"):                                        # drawn over what is already on the tile. Without it the
        flags += field(39, 1)                               # client lays a new effect under the engine's own hit mark
    if first_sprite is None:
        return field(1, e["id"]) + field(3, flags)
    anim = field(2, 0) + field(4, 1) + field(5, 1)                      # not synchronised, plays once
    for _ in range(e["frames"]):
        anim += field(6, field(1, e["ms"]) + field(2, e["ms"]))
    x, y, w, h = e["box"]
    info = field(1, 1) + field(2, 1) + field(3, 1) + field(4, 1)
    for k in range(e["frames"]):
        info += field(5, first_sprite + e["first"] + k)
    info += field(6, anim) + field(7, max(w, h)) + field(8, 0) + field(9, field(1, x) + field(2, y) + field(3, w) + field(4, h))
    group = field(1, 2) + field(2, 2) + field(3, info)
    return field(1, e["id"]) + field(2, group) + field(3, flags)


def missile_message(m: dict, first_sprite: int | None) -> bytes:
    """One Appearance (a missile): nine 32x32 pictures, one per direction, in the order the client asks for them
    (north-west, north, north-east, west, centre, east, south-west, south, south-east), as Tibia's own missiles are
    written. first_sprite None = id only (the server needs nothing else)."""
    if first_sprite is None:
        return field(1, m["id"]) + field(3, b"")
    info = field(1, 3) + field(2, 3) + field(3, 1) + field(4, 1)        # a 3 x 3 pattern: the direction picks the picture
    for k in range(9):
        info += field(5, first_sprite + m["first"] + k)
    info += field(7, 32) + field(8, 0)
    for x, y, w, h in m.get("boxes", [[0, 0, 32, 32]]):
        info += field(9, field(1, x) + field(2, y) + field(3, w) + field(4, h))
    return field(1, m["id"]) + field(2, field(1, 2) + field(2, 2) + field(3, info)) + field(3, b"")


def missile_manifest() -> dict:
    """Our own missiles (art/effects/pack_missiles.py); none until the first one is packed."""
    path = GAME / "missiles.json"
    return json.loads(path.read_text()) if path.exists() else {"sheets": [], "missiles": []}


def strip_missiles(data: bytes, ids: set[int]) -> bytes:
    """the appearances file without any missile entry (field 4) whose id is one of ours"""
    out = bytearray()
    for num, wt, v, raw in top_fields(data):
        if num == 4 and next((x for n, w, x, _ in top_fields(v) if n == 1), None) in ids:
            continue
        out += raw
    return bytes(out)


def check_missile_ids(data: bytes, ours: dict) -> None:
    taken = {next((x for n, w, x, _ in top_fields(v) if n == 1), None) for num, wt, v, raw in top_fields(data) if num == 4}
    for m in ours["missiles"]:
        if m["id"] in taken:
            sys.exit(f"install_effects: missile {m['id']} ({m['name']}) is one of Tibia's own numbers; ours start at 101")


CREATURES = ROOT / "art" / "creatures" / "game"


HOUSESET = ROOT / "art" / "houseset" / "game"


def houseset_manifest() -> dict:
    """The first custom house set (art/HOUSE_SET.md, tools/make_house_set.py --sheet). Installed only once Jay has
    approved it (its "approved" flag), or into a throw-away copy of the client files with SPIRE_HOUSESET_TEST=1."""
    import os
    f = HOUSESET / "houseset.json"
    if not f.exists():
        return {}
    m = json.loads(f.read_text())
    if not m.get("approved") and os.environ.get("SPIRE_HOUSESET_TEST") != "1":
        return {}
    return m


ARMOURY = ROOT / "art" / "items" / "game"


def armoury_manifest() -> dict:
    """AR5, FB6: our own item icons (tools/make_item_icons.py --game): the nine Armoury pieces and every approved row of
    art/items/install.json, each a spare Tibia item drawn with our icon and named as ours."""
    f = ARMOURY / "items.json"
    return json.loads(f.read_text()) if f.exists() else {}


LOCAL_CREATURES = ROOT / ".local" / "creatures"


def creature_manifest() -> list:
    """the committed creatures, then any local-only ones (Q165, Jay 2026-12-21: mounts drawn on Tibia's frames go in
    for playtests on his PC only; their sheets and manifest stay in .local/creatures and are never committed)"""
    import os
    out = []
    # SPIRE_CREATURES_EXTRA: one more pack folder (a staging pack from art/npckit/install.py, tried on a throw-away
    # copy of the client before anything is installed)
    extra = [Path(os.environ["SPIRE_CREATURES_EXTRA"])] if os.environ.get("SPIRE_CREATURES_EXTRA") else []
    for folder in (CREATURES, LOCAL_CREATURES, *extra):
        f = folder / "creatures.json"
        if f.exists():
            for c in json.loads(f.read_text())["creatures"]:
                out.append(dict(c, dir=str(folder)))
    return out


def rebuild(b: bytes, fn) -> bytes:
    """the message b with each top-level field passed through fn(num, value) -> new value bytes/int, or None to keep"""
    out = bytearray()
    for num, wt, v, raw in top_fields(b):
        nv = fn(num, wt, v)
        out += raw if nv is None else field(num, nv)
    return bytes(out)


def sprite_counts(msg: bytes) -> list:
    """sprites in each frame group of an outfit (standing, walking), with one layer and four directions only"""
    out = []
    for num, wt, v, _ in top_fields(msg):
        if num == 2:
            info = next(x for n, w, x, _ in top_fields(v) if n == 3)
            d = {}
            for n, w, x, _ in top_fields(info):
                d.setdefault(n, []).append(x)
            if d.get(1) != [4] or d.get(4, [1]) != [1] or d.get(2, [1]) != [1] or d.get(3, [1]) != [1]:
                return []
            out.append(len(d.get(5, [])))
    return out


def standard_outfit(msg: bytes, first: int) -> bytes:
    """the outfit with its frame groups replaced by ours: standing (N E S W) and walking (8 steps x N E S W, 300 ms a
    step, like the rat), one layer; everything else (flags, name) kept"""
    def info(start, phases):
        b = field(1, 4) + field(2, 1) + field(3, 1) + field(4, 1)
        for k in range(4 * phases):
            b += field(5, start + k)
        if phases > 1:
            anim = field(2, 0) + field(4, 0)
            for _ in range(phases):
                anim += field(6, field(1, 300) + field(2, 300))
            b += field(6, anim)
        return b + field(7, 32)
    out = bytearray()
    for num, wt, v, raw in top_fields(msg):
        if num != 2:
            out += raw
        if num == 1:
            out += field(2, field(1, 0) + field(2, 0) + field(3, info(first, 1)))
            out += field(2, field(1, 1) + field(2, 1) + field(3, info(first + 4, 8)))
    return bytes(out)


def new_outfit(c: dict, first: int | None) -> bytes:
    """A brand-new outfit Appearance for one of our people (make_creature_sheets.NEW_LOOKS): standing + walking groups
    like standard_outfit, the drawn area of each direction, and Tibia's 8 px people shift. first None = the server's
    copy: the number, and for a look with a riding pose the two groups' pattern sizes (no sprites)."""
    if first is None:
        msg = field(1, c["new_look"])
        if c.get("mounted"):
            # The server decides from ITS copy whether an outfit may ride (Canary Game::outfitAppearanceSupportsMount:
            # a standing and a walking group, each with a pattern depth over 1). With the number alone the mount key
            # and the outfit window's mount were refused with "Sorry, not possible." (roadmap HL16).
            rows = 1 + c.get("addons", 0)
            for group in (0, 1):
                msg += field(2, field(1, group) + field(2, group) + field(3, field(1, 4) + field(2, rows) + field(3, 2)))
        return msg
    rows = 1 + c.get("addons", 0)                         # pattern rows: base, addon 1, addon 2 (Tibia's addons)
    depth = 2 if c.get("mounted") else 1                  # pattern depth: on foot, then the riding pose (as Tibia's)
    stand = c.get("stand_frames", 1)                      # over 1: it moves while standing too (as 251 of Tibia's looks do)

    def info(start, phases, ms=300):
        b = field(1, 4) + field(2, rows) + field(3, depth) + field(4, 1)
        for k in range(4 * rows * depth * phases):
            b += field(5, start + k)
        if phases > 1:
            anim = field(2, 0) + field(4, 0)
            for _ in range(phases):
                anim += field(6, field(1, ms) + field(2, ms))
            b += field(6, anim)
        b += field(7, c["size"]) + field(8, 0)
        for x, y, w, h in c["boxes"]:
            b += field(9, field(1, x) + field(2, y) + field(3, w) + field(4, h))
        return b
    msg = field(1, c["new_look"])
    msg += field(2, field(1, 0) + field(2, 0) + field(3, info(first, stand, c.get("stand_ms", 110))))
    msg += field(2, field(1, 1) + field(2, 1) + field(3, info(first + 4 * rows * depth * stand, 8)))
    sx, sy = c.get("shift", (0, 0))
    return msg + field(3, field(26, field(1, sx) + field(2, sy)) if sx or sy else b"")


def new_looks() -> list:
    """our people with a look number of their own, lowest number first (the client sizes its outfit table from the
    LAST outfit in the file, so ours must come last and in rising order)"""
    return sorted((c for c in creature_manifest() if c.get("new_look")), key=lambda c: c["new_look"])


LOCAL_LOOKS = ROOT / "art" / "creatures" / "local_looks.json"


def stand_ins() -> list:
    """the local-only creatures (art/creatures/local_looks.json) whose picture this PC does not have: the client gets
    their number as a copy of their stand_in look, so a monster the server sends is never invisible"""
    have = {c["new_look"] for c in new_looks()}
    out = []
    for c in json.loads(LOCAL_LOOKS.read_text(encoding="utf-8"))["looks"]:
        if not isinstance(c.get("stand_in"), int):
            sys.exit(f"install_effects: {c['name']} ({c['new_look']}) has no stand_in look in art/creatures/local_looks.json")
        if c["new_look"] not in have:
            out.append(c)
    return sorted(out, key=lambda c: c["new_look"])


def outfit_table(data: bytes) -> dict:
    """look number -> its outfit entry in an appearances file"""
    return {next(x for n, w, x, _ in top_fields(v) if n == 1): v for num, wt, v, _ in top_fields(data) if num == 2}


def outfit_copy(look: dict, table: dict) -> bytes:
    """the entry of the stand_in look under this creature's own number"""
    src = table.get(look["stand_in"])
    if src is None:
        sys.exit(f"install_effects: the stand_in look {look['stand_in']} of {look['name']} ({look['new_look']}) is not in the client")
    return b"".join(field(1, look["new_look"]) if num == 1 else raw for num, wt, v, raw in top_fields(src))


def strip_outfits(data: bytes, ids: set[int]) -> bytes:
    """the appearances file without any outfit entry (field 2) whose id is one of ours"""
    out = bytearray()
    for num, wt, v, raw in top_fields(data):
        if num == 2 and next((x for n, w, x, _ in top_fields(v) if n == 1), None) in ids:
            continue
        out += raw
    return bytes(out)


def check_new_ids(data: bytes, ours: list) -> None:
    top = max(next(x for n, w, x, _ in top_fields(v) if n == 1) for num, wt, v, _ in top_fields(data) if num == 2)
    if ours and ours[0]["new_look"] <= top:
        sys.exit(f"install_effects: our look numbers must be above the client's highest outfit ({top})")


def reskin_outfit(msg: bytes, first: int) -> bytes:
    """an outfit Appearance with its sprites replaced, in order, by first, first+1, ... (R22: our creature art)"""
    counter = [first]

    def info_fn(num, wt, v):
        if num == 5 and wt == 0:
            counter[0] += 1
            return counter[0] - 1
        return None

    def group_fn(num, wt, v):
        return rebuild(v, info_fn) if num == 3 else None

    def outfit_fn(num, wt, v):
        return rebuild(v, group_fn) if num == 2 else None

    return rebuild(msg, outfit_fn)


def reskin_object(msg: bytes, sprite: int) -> bytes:
    """an item (object) Appearance drawn with our one sprite instead: every frame group's sprite ids become `sprite`
    (our corpses: a 1x1 item, one sprite, no animation), its bounding square the full 64 px of our canvas"""
    def info_fn(num, wt, v):
        if num == 5:
            return sprite
        if num == 7 and wt == 0:
            return 64
        return None

    def group_fn(num, wt, v):
        return rebuild(v, info_fn) if num == 3 else None

    return rebuild(msg, lambda num, wt, v: rebuild(v, group_fn) if num == 2 else None)


def reskin_object_anim(msg: bytes, first: int, frames: int, ms: int) -> bytes:
    """An item drawn with our moving picture (the house set's fire, candles, bird; ITEM_RULES I13): its frame group
    gets `frames` sprites first, first+1, ... and an endless animation of `ms` per frame, out of step from item to item."""
    anim = field(2, 0) + field(3, 1) + field(4, 0)                       # not synchronised, random start, loops forever
    for _ in range(frames):
        anim += field(6, field(1, ms) + field(2, ms))
    info = field(1, 1) + field(2, 1) + field(3, 1) + field(4, 1)
    for k in range(frames):
        info += field(5, first + k)
    info += field(6, anim) + field(7, 64)

    def group_fn(num, wt, v):
        return info if num == 3 else None

    return rebuild(msg, lambda num, wt, v: rebuild(v, group_fn) if num == 2 else None)


def rename_object(msg: bytes, name: str, level: int | None) -> bytes:
    """AR5: an item (object) Appearance under our own name: its name (field 4) becomes `name` (the client's market
    window and item lists read it), Tibia's description (5) and its NPC sale list (flags 40) go, and the market's
    minimum level (flags 63) becomes ours."""
    def flags_fn(b: bytes) -> bytes:
        out = bytearray()
        for num, wt, v, raw in top_fields(b):
            if num == 40:
                continue
            out += field(63, level) if (num == 63 and level) else raw
        return bytes(out)
    out = bytearray()
    for num, wt, v, raw in top_fields(msg):
        if num == 5:
            continue
        if num == 4:
            out += field(4, name.encode("utf-8"))
        elif num == 3:
            out += field(3, flags_fn(v))
        else:
            out += raw
    return bytes(out)


def manifest() -> dict:
    return json.loads((GAME / "effects.json").read_text())


def strip_effects(data: bytes, ids: set[int]) -> bytes:
    """the appearances file without any effect entry (field 3) whose id is one of ours"""
    out = bytearray()
    for num, wt, v, raw in top_fields(data):
        if num == 3:
            eid = next((x for n, w, x, _ in top_fields(v) if n == 1), None)
            if eid in ids:
                continue
        out += raw
    return bytes(out)


# ---------------------------------------------------------------- client
def things_dir(client: Path) -> Path:
    d = client / "data" / "things" / "1511"
    if not (d / "catalog-content.json").exists():
        sys.exit(f"install_effects: no client files in {d} (run windows\\Install-Client.bat first)")
    return d


def install_client(client: Path) -> None:
    things = things_dir(client)
    m = manifest()
    cat_path = things / "catalog-content.json"
    catalog = json.loads(cat_path.read_text())
    state_path = things / STATE
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    app = next(c for c in catalog if c.get("type") == "appearances")
    if app["file"] != OURS:                       # a fresh client download: this is the original
        state["original"] = app["file"]
    original = state.get("original")
    if not original or not (things / original).exists():
        sys.exit("install_effects: cannot find the client's original appearances file; run windows\\Install-Client.bat")
    # sprite sheets: drop ours, put them back after the client's own last sprite
    catalog = [c for c in catalog if not str(c.get("file", "")).startswith(SHEET_PREFIX)]
    first = max(c["lastspriteid"] for c in catalog if c.get("type") == "sprite") + 1
    sid = first
    for i, sh in enumerate(m["sheets"]):
        name = f"{SHEET_PREFIX}{i}.bmp.lzma"
        (things / name).write_bytes((GAME / sh["file"]).read_bytes())
        catalog.append({"type": "sprite", "file": name, "spritetype": 3, "firstspriteid": sid,
                        "lastspriteid": sid + sh["count"] - 1, "area": 0})
        sid += sh["count"]
    creature_first, people_first, item_sprite = {}, {}, {}
    for c in creature_manifest():
        files = c.get("files", [c["file"]])               # an outfit with addons spans several 36-sprite sheets
        left = c["count"]
        for i, file in enumerate(files):
            name = f"{SHEET_PREFIX}creature-{c['name']}{'' if i == 0 else '-' + str(i + 1)}.bmp.lzma"
            (things / name).write_bytes((Path(c["dir"]) / file).read_bytes())
            n = min(36, left)
            catalog.append({"type": "sprite", "file": name, "spritetype": 3, "firstspriteid": sid + 36 * i,
                            "lastspriteid": sid + 36 * i + n - 1, "area": 0})
            left -= n
        for item, k in c.get("items", {}).items():       # our corpses: spare Tibia corpse items drawn with ours
            item_sprite[int(item)] = sid + k
        for look in c["looks"]:
            creature_first[look] = sid
        if c.get("new_look"):
            people_first[c["new_look"]] = sid
        sid += c["count"]
    hs = houseset_manifest()              # the custom house set: spare Tibia items drawn with ours
    for i, sh in enumerate(hs.get("sheets", [])):
        name = f"{SHEET_PREFIX}houseset-{i}.bmp.lzma"
        (things / name).write_bytes((HOUSESET / sh["file"]).read_bytes())
        catalog.append({"type": "sprite", "file": name, "spritetype": 3, "firstspriteid": sid + 36 * i,
                        "lastspriteid": sid + 36 * i + sh["count"] - 1, "area": 0})
    item_anim = {}
    for piece in hs.get("pieces", []):
        if piece.get("approved") is False and os.environ.get("SPIRE_HOUSESET_TEST") != "1":
            continue                      # a piece still waiting for Jay (make_house_set.PENDING): Tibia's own look stays
        if piece.get("item") and piece.get("frames", 1) > 1:
            item_anim[int(piece["item"])] = (sid + piece["sprite"], piece["frames"], piece.get("frame_ms", 180))
        elif piece.get("item"):
            item_sprite[int(piece["item"])] = sid + piece["sprite"]
    sid += 36 * len(hs.get("sheets", []))
    am = armoury_manifest()               # AR5: our own Armoury pieces, spare Tibia items drawn with our icons
    for i, sh in enumerate(am.get("sheets", [])):
        name = f"{SHEET_PREFIX}armoury-{i}.bmp.lzma"
        (things / name).write_bytes((ARMOURY / sh["file"]).read_bytes())
        catalog.append({"type": "sprite", "file": name, "spritetype": 3, "firstspriteid": sid + 36 * i,
                        "lastspriteid": sid + 36 * i + sh["count"] - 1, "area": 0})
    item_label = {}
    for piece in am.get("pieces", []):
        item_sprite[int(piece["item"])] = sid + piece["sprite"]
        if piece.get("label"):
            item_label[int(piece["item"])] = (piece["label"], piece.get("level"))
    sid += 36 * len(am.get("sheets", []))
    mm = missile_manifest()               # our own missiles: sheets of 32x32 pictures (sprite type 0, 144 to a sheet)
    missile_first = sid
    for i, sh in enumerate(mm["sheets"]):
        name = f"{MISSILE_SHEET_PREFIX}{i}.bmp.lzma"
        (things / name).write_bytes((GAME / sh["file"]).read_bytes())
        catalog.append({"type": "sprite", "file": name, "spritetype": 0, "firstspriteid": sid + 144 * i,
                        "lastspriteid": sid + 144 * i + sh["count"] - 1, "area": 0})
    sid += 144 * len(mm["sheets"])
    for old in things.glob(SHEET_PREFIX + "*"):
        if not any(c.get("file") == old.name for c in catalog):
            old.unlink()
    ids = {e["id"] for e in m["effects"]}
    people = new_looks()
    data = strip_effects((things / original).read_bytes(), ids)
    check_missile_ids(data, mm)
    missing = stand_ins()                 # local-only creatures without their picture here
    numbered = sorted(people + missing, key=lambda c: c["new_look"])
    data = strip_outfits(data, {c["new_look"] for c in numbered})
    check_new_ids(data, numbered)
    if creature_first or item_sprite or item_anim:   # our approved creatures in place of the placeholder looks
        out = bytearray()
        for num, wt, v, raw in top_fields(data):
            look = next((x for n, w, x, _ in top_fields(v) if n == 1), None) if num in (1, 2) else None
            if num == 1 and look in item_anim:
                out += field(1, reskin_object_anim(v, *item_anim[look]))
            elif num == 1 and look in item_label:     # AR5: our own Armoury piece, drawn and named as ours
                out += field(1, rename_object(reskin_object(v, item_sprite[look]), *item_label[look]))
            elif num == 1:
                out += field(1, reskin_object(v, item_sprite[look])) if look in item_sprite else raw
            elif look in creature_first and sprite_counts(v) == [4, 32]:
                out += field(2, reskin_outfit(v, creature_first[look]))
            elif look in creature_first:                       # another layout: our standard one instead
                out += field(2, standard_outfit(v, creature_first[look]))
            else:
                out += raw
        data = bytes(out)
    entries = {c["new_look"]: new_outfit(c, people_first[c["new_look"]]) for c in people}
    if missing:
        table = {**outfit_table(data), **entries}
        entries.update({c["new_look"]: outfit_copy(c, table) for c in missing})
    for look in sorted(entries):                  # our NPCs and outfits: new look numbers (roadmap 6.5), in rising order
        data += field(2, entries[look])
    for e in m["effects"]:
        data += field(3, effect_message(e, first))
    for mis in mm["missiles"]:
        data += field(4, missile_message(mis, missile_first))
    (things / OURS).write_bytes(data)
    app = next(c for c in catalog if c.get("type") == "appearances")
    app["file"] = OURS
    cat_path.write_text(json.dumps(catalog, indent=1))
    state.update({"first_sprite": first, "effects": sorted(ids), "missiles": sorted(x["id"] for x in mm["missiles"])})
    state_path.write_text(json.dumps(state, indent=1))
    if mm["missiles"]:
        print(f"install_effects: {len(mm['missiles'])} missile(s) of our own: " + ", ".join(f"{x['id']} {x['name']}" for x in mm["missiles"]))
    if missing:
        print("install_effects: no local picture, drawn as a stand-in: "
              + ", ".join(f"{c['name']} {c['new_look']} as look {c['stand_in']}" for c in missing))
    print(f"install_effects: {len(ids)} spell effects and {len(m['sheets'])} sprite sheets installed in the client "
          f"(sprites {first}-{sid - 1}); creatures: {', '.join(c['name'] for c in creature_manifest() if not c.get('new_look') and not c.get('items')) or 'none'}; corpses: {', '.join(c['name'] for c in creature_manifest() if c.get('items')) or 'none'}; "
          f"people with their own look: {', '.join(str(c['name']) + ' ' + str(c['new_look']) for c in people) or 'none'}")


def check_client(client: Path) -> None:
    """Decode every installed sheet with the same steps as the client (raw LZMA1 that must reach its end marker,
    BMP offset at byte 10), and confirm each effect id and its sprites are in the patched file."""
    things = things_dir(client)
    catalog = json.loads((things / "catalog-content.json").read_text())
    ours = [c for c in catalog if str(c.get("file", "")).startswith(SHEET_PREFIX)]
    assert ours, "no Spirebound sheets in the catalog"
    for c in ours:
        data = (things / c["file"]).read_bytes()
        i = 0
        while data[i] == 0:
            i += 1
        assert data[i:i + 5] == bytes([0x70, 0x0A, 0xFA, 0x80, 0x24]), c["file"]
        i += 5
        while data[i] & 0x80:
            i += 1
        i += 1
        assert i == 32, f"{c['file']}: header is {i} bytes, the client expects 32"
        lclppb = data[i]
        dict_size = int.from_bytes(data[i + 1:i + 5], "little")
        filt = {"id": lzma.FILTER_LZMA1, "dict_size": dict_size, "lc": lclppb % 9, "lp": (lclppb // 9) % 5, "pb": lclppb // 45}
        dec = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[filt])
        raw = dec.decompress(data[i + 13:])
        assert dec.eof, f"{c['file']}: the LZMA stream has no end marker (the client would refuse it)"
        off = int.from_bytes(raw[10:14], "little")
        assert off + 384 * 384 * 4 <= len(raw) <= 589946, f"{c['file']}: wrong picture size {len(raw)}"
    app = next(c for c in catalog if c.get("type") == "appearances")
    data = (things / app["file"]).read_bytes()
    found = {}
    for num, wt, v, raw in top_fields(data):
        if num == 3:
            d = {n: x for n, w, x, _ in top_fields(v)}
            found[d.get(1)] = d
    m = manifest()
    lo = min(c["firstspriteid"] for c in ours)
    hi = max(c["lastspriteid"] for c in ours)
    for e in m["effects"]:
        assert e["id"] in found, f"effect {e['id']} ({e['name']}) missing"
        group = next(x for n, w, x, _ in top_fields(found[e["id"]][2]) if n == 3)
        sprites = [x for n, w, x, _ in top_fields(group) if n == 5]
        assert len(sprites) == e["frames"] and all(lo <= s <= hi for s in sprites), e["name"]
    missiles = {next(x for n, w, x, _ in top_fields(v) if n == 1): v for num, wt, v, raw in top_fields(data) if num == 4}
    mm = missile_manifest()
    types = {c["firstspriteid"]: c["spritetype"] for c in ours}
    for mis in mm["missiles"]:
        v = missiles.get(mis["id"])
        assert v is not None, f"missile {mis['id']} ({mis['name']}) missing"
        sprites = [x4 for n, w, x, _ in top_fields(v) if n == 2
                   for n3, w3, i3, _ in top_fields(x) if n3 == 3 for n4, w4, x4, _ in top_fields(i3) if n4 == 5]
        assert len(sprites) == 9, f"missile {mis['id']} ({mis['name']}): {len(sprites)} pictures, nine directions wanted"
        for s in sprites:
            home = max((f for f in types if f <= s), default=None)
            assert home is not None and types[home] == 0 and lo <= s <= hi, \
                f"missile {mis['id']} ({mis['name']}): picture {s} is not in one of our 32x32 sheets"
    outfits = {}
    for num, wt, v, raw in top_fields(data):
        if num == 2:
            outfits[next(x for n, w, x, _ in top_fields(v) if n == 1)] = v
    order = [k for k in outfits]
    for c in new_looks():
        v = outfits.get(c["new_look"])
        assert v is not None, f"{c['name']}: look {c['new_look']} missing"
        rows = 1 + c.get("addons", 0)
        n_spr = [sum(1 for n4, w4, x4, _ in top_fields(i3) if n4 == 5) for n, w, x, _ in top_fields(v) if n == 2
                 for n3, w3, i3, _ in top_fields(x) if n3 == 3]
        depth = 2 if c.get("mounted") else 1
        assert n_spr == [4 * rows * depth * c.get("stand_frames", 1), 32 * rows * depth], f"{c['name']}: look {c['new_look']} has the wrong frames ({n_spr})"
        sprites = [x4 for n, w, x, _ in top_fields(v) if n == 2
                   for n3, w3, i3, _ in top_fields(x) if n3 == 3 for n4, w4, x4, _ in top_fields(i3) if n4 == 5]
        assert all(lo <= s <= hi for s in sprites), f"{c['name']}: sprites outside our sheets"
    missing = stand_ins()
    for c in missing:
        assert outfits.get(c["new_look"]) == outfit_copy(c, outfits), \
            f"{c['name']}: look {c['new_look']} is not a copy of its stand-in, look {c['stand_in']}"
    alone = {c["new_look"] for c in missing}
    local = "; ".join(f"{c['name']} {c['new_look']} " + (f"as its stand-in, look {c['stand_in']}" if c["new_look"] in alone
                      else "in its own picture") for c in json.loads(LOCAL_LOOKS.read_text(encoding="utf-8"))["looks"])
    objects = {next(x for n, w, x, _ in top_fields(v) if n == 1): v for num, wt, v, raw in top_fields(data) if num == 1}
    for c in creature_manifest():
        for item in c.get("items", {}):
            v = objects.get(int(item))
            assert v is not None, f"{c['name']}: item {item} missing"
            sprites = [x4 for n, w, x, _ in top_fields(v) if n == 2
                       for n3, w3, i3, _ in top_fields(x) if n3 == 3 for n4, w4, x4, _ in top_fields(i3) if n4 == 5]
            assert sprites and all(lo <= s <= hi for s in sprites), f"{c['name']}: item {item} does not show our corpse"
    assert order == sorted(order), "outfits are not in rising order (the client would crash on a lower one last)"
    for piece in armoury_manifest().get("pieces", []):       # AR5, FB6: every icon of ours on its item
        v = objects.get(int(piece["item"]))
        assert v is not None, f"{piece['name']}: item {piece['item']} missing"
        sprites = [x4 for n, w, x, _ in top_fields(v) if n == 2
                   for n3, w3, i3, _ in top_fields(x) if n3 == 3 for n4, w4, x4, _ in top_fields(i3) if n4 == 5]
        # an item that stacks or shimmers has a slot per pile size or frame, and each is given our one picture
        # (2026-12-23: the check wanted exactly one slot and failed the Frenzied Tusk and thirteen more that were fine)
        assert sprites and len(set(sprites)) == 1 and lo <= sprites[0] <= hi, \
            f"{piece['name']}: item {piece['item']} does not show our icon"
    print(f"install_effects check: {len(ours)} sheets decode like the client does; {len(m['effects'])} effects present; "
          f"{len(mm['missiles'])} missile(s) of our own; "
          f"{len(new_looks())} people with their own look")
    print(f"install_effects check, local-only creatures: {local or 'none'}")


# ---------------------------------------------------------------- server
TIER_FLAGS = ROOT / "art" / "items" / "server_flags.json"


def item_tier_classes(data: bytes) -> dict:
    """item id -> its tier class (flags field 48) in an appearances file; 0 when the item has none"""
    out = {}
    for num, wt, v, raw in top_fields(data):
        if num != 1:
            continue
        iid, cls = None, 0
        for n2, w2, v2, _ in top_fields(v):
            if n2 == 1:
                iid = v2
            elif n2 == 3 and w2 == 2:
                for n3, w3, v3, _ in top_fields(v2):
                    if n3 == 48 and w3 == 2:
                        cls = next((x for k, w, x, _ in top_fields(v3) if k == 1), 0)
        if iid is not None:
            out[iid] = cls
    return out


def patch_item_tiers(data: bytes, table: dict) -> bytes:
    """The server's item table with the tier class of the items in `table` set to the client's (2026-12-23: the client's
    table gives items 21348 and 21350 a tier class and Canary's does not, so the server left a byte out when it sent one
    and the client threw the whole packet away: the item never showed). Safe to run twice."""
    def flags_fn(b: bytes, cls: int) -> bytes:
        out = b"".join(raw for num, wt, v, raw in top_fields(b) if num != 48)
        return out + (field(48, field(1, cls)) if cls else b"")
    out = bytearray()
    for num, wt, v, raw in top_fields(data):
        if num == 1:
            iid = next((x for k, w, x, _ in top_fields(v) if k == 1), None)
            if iid in table:
                msg = b"".join(field(3, flags_fn(x, table[iid])) if (k == 3 and w == 2) else r
                               for k, w, x, r in top_fields(v))
                out += field(1, msg)
                continue
        out += raw
    return bytes(out)


def tier_table() -> dict:
    import json
    if not TIER_FLAGS.exists():
        return {}
    return {int(k): int(v) for k, v in json.loads(TIER_FLAGS.read_text(encoding="utf-8"))["tier_class"].items()}


def patch_server(path: Path) -> int:
    """append our effect ids to the server's appearances file (Canary only allows effects listed there)"""
    m = manifest()
    ids = {e["id"] for e in m["effects"]}
    data = strip_effects(path.read_bytes(), ids)
    data = patch_item_tiers(data, tier_table())    # the items whose tier class the client knows and Canary's file lacks
    # our people's new look numbers too: Canary refuses an NPC, monster or player outfit whose look is not listed
    people = new_looks()
    data = strip_outfits(data, {c["new_look"] for c in people})
    check_new_ids(data, people)
    for c in people:
        data += field(2, new_outfit(c, None))
    for e in m["effects"]:
        data += field(3, effect_message(e, None))
    mm = missile_manifest()                        # our own missiles: Canary sends only the missile numbers listed here
    data = strip_missiles(data, {x["id"] for x in mm["missiles"]})
    for mis in mm["missiles"]:
        data += field(4, missile_message(mis, None))
    path.write_bytes(data)
    return len(ids)


def main(argv):
    cmd = argv[0] if argv else "client"
    if cmd == "client":
        install_client(Path(argv[1]) if len(argv) > 1 else ROOT / ".local" / "client")
    elif cmd == "check":
        check_client(Path(argv[1]) if len(argv) > 1 else ROOT / ".local" / "client")
    elif cmd == "server":
        print(f"install_effects: {patch_server(Path(argv[1]))} spell effects registered with the server")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
