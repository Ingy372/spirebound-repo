#!/usr/bin/env python3
"""Assemble a runnable Spirebound server in .build/server/ (Linux) from:

  1. the pinned Canary release binary (server/PINS.env),
  2. Canary's core data/ folder, config.lua.dist and schema.sql at the pinned tag,
  3. our datapack server/data-spirebound/,
  4. our core overrides server/core-overrides/ (copied over data/),
  5. config.lua = config.lua.dist + server/config-overrides.lua.

Third-party files (Canary binary, core data with appearances.dat) are
downloaded into .cache/ and never committed (.cache/ and .build/ are git-ignored).

Usage: python3 tools/build_server.py [--offline]
Database settings: env MYSQL_HOST/USER/PASS/DATABASE, or server/local.env.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
BUILD = ROOT / ".build" / "server"


def read_env(path: Path) -> dict[str, str]:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


PINS = read_env(ROOT / "server" / "PINS.env")
TAG = PINS["CANARY_TAG"]


def fetch(url: str, dest: Path, offline: bool) -> Path:
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    if offline:
        sys.exit(f"missing {dest} and --offline given")
    print(f"downloading {url}")
    CACHE.mkdir(exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    urllib.request.urlretrieve(url, tmp)
    tmp.rename(dest)
    return dest


def core_data_tgz(offline: bool) -> Path:
    """Canary's data/, config.lua.dist, schema.sql at the pinned tag (sparse clone)."""
    dest = CACHE / f"canary-{TAG.lstrip('v')}-data.tgz"
    if dest.exists():
        return dest
    if offline:
        sys.exit(f"missing {dest} and --offline given")
    work = CACHE / "canary-src"
    if work.exists():
        shutil.rmtree(work)
    git = ["git", "-c", "advice.detachedHead=false"]
    subprocess.check_call(git + ["clone", "-q", "--depth", "1", "--branch", TAG, "--filter=blob:none",
                                 "--sparse", PINS["CANARY_GIT"], str(work)])
    subprocess.check_call(["git", "-C", str(work), "sparse-checkout", "set", "--no-cone",
                           "/data/", "/data-canary/", "/config.lua.dist", "/schema.sql", "/LICENSE"])
    with tarfile.open(dest, "w:gz") as t:
        for name in ("LICENSE", "config.lua.dist", "schema.sql", "data", "data-canary"):
            t.add(work / name, arcname=name)
    shutil.rmtree(work)
    return dest


def apply_overrides(dist: str, overrides_path: Path, values: dict[str, str]) -> str:
    out = dist
    for raw in overrides_path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("--") or "=" not in line:
            continue
        key, val = (s.strip() for s in line.split("=", 1))
        for k, v in values.items():
            val = val.replace(f"@{k}@", v)
        if key.startswith("+"):  # a setting that does not exist in config.lua.dist: append it
            out += f"\n{key[1:]} = {val}\n"
            continue
        pat = re.compile(rf"^{re.escape(key)}\s*=.*$", re.M)
        if not pat.search(out):
            sys.exit(f"config override '{key}' is not a setting in Canary's config.lua.dist")
        out = pat.sub(lambda _m: f"{key} = {val}", out, count=1)
    return out


# Canary's core files name Tibia's vocations; ours have Spirebound names (server/core-overrides/XML/vocations.xml).
VOCATION_RENAMES = [  # longest first
    ("master sorcerer", "high arcanist"), ("elder druid", "elder mystic"), ("royal paladin", "far warden"),
    ("elite knight", "blade warden"), ("sorcerer", "arcanist"), ("druid", "mystic"), ("paladin", "ranger"), ("knight", "vanguard"),
]


def rename_vocations(text: str, pattern: str) -> str:
    """Rename vocation names only inside matches of `pattern` (vocation attributes / vocation(...) calls)."""
    def fix(m):
        chunk = m.group(0)
        for old, new in VOCATION_RENAMES:
            chunk = re.sub(old, lambda mm, new=new: new.title() if mm.group(0)[0].isupper() else new, chunk, flags=re.I)
        return chunk
    return re.sub(pattern, fix, text)


def patch_core(build: Path) -> None:
    items = build / "data" / "items" / "items.xml"
    text = rename_vocations(items.read_text(encoding="utf-8"), r'key="vocation" value="[^"]*"')
    # Starter mage weapons (wand of vortex, snakebite rod) must be usable from level 1: a new Arcanist or
    # Mystic would otherwise fist-fight up to level 6 (playtest 2026-11-11).
    for item_id in (3074, 3066):
        text = re.sub(r'(<item id="%d"[^>]*>.*?<attribute key="level" value=")\d+(")' % item_id, r"\g<1>1\g<2>", text, count=1, flags=re.S)
    # QA17 (Q88): the Rangers' Trailwarden Spear is built on the hunting spear (3347, used nowhere else). Like every
    # Tibia spear it returns to the hand after a throw unless it breaks; with no break chance it is never lost, and
    # the barracks weapon is for level 10 (our tier levels, gear_level.lua, do the rest).
    text, n = re.subn(r'(<item id="3347"[^>]*>.*?)\s*<attribute key="breakChance" value="\d+"/>(.*?</item>)', r"\g<1>\g<2>", text, count=1, flags=re.S)
    text, n2 = re.subn(r'(<item id="3347"[^>]*>.*?<attribute key="level" value=")\d+(")', r"\g<1>1\g<2>", text, count=1, flags=re.S)
    if n != 1 or n2 != 1:
        raise SystemExit("the hunting spear (3347) is not as expected in items.xml")
    # ST1: off-hand blades are built on the silver dagger (3290, used nowhere else). As a weapon the engine would refuse
    # it next to the main weapon; as a plain item it sits in the shield hand and our scripts give it its attack
    # (lib/spirebound/offhand.lua).
    text, n3 = re.subn(r'(<item id="3290"[^>]*>)(.*?)(</item>)', lambda m: m.group(1) + re.sub(r'\s*<attribute key="(weaponType|attack|defense|script)"[^>]*?/>', "", re.sub(r'\s*<attribute key="script"[^>]*>.*?</attribute>', "", m.group(2), flags=re.S)) + m.group(3), text, count=1, flags=re.S)
    if n3 != 1:
        raise SystemExit("the silver dagger (3290) is missing from items.xml")
    # AR1 the Armoury (tools/gen_gear.py -> data/armoury_items.json): Tibia's own weapons and armour fitted to one
    # ladder: attack, defence and element of melee weapons, attack of thrown weapons and ammunition, the level to wield
    # where Tibia has one (our own level check, lib/spirebound/gear_level.lua, covers the rest), and the few armour
    # values the ladder needs changed.
    import json
    for item_id, e in json.loads((ROOT / "data" / "armoury_items.json").read_text(encoding="utf-8")).items():
        m = re.search(r'<item id="%s"[^>]*>.*?</item>' % item_id, text, flags=re.S)
        if not m:
            raise SystemExit(f"armoury item {item_id} is missing from items.xml")
        body = m.group(0)
        for key in ("attack", "defense", "armor", "level"):
            if key in e:
                body, n = re.subn(r'(<attribute key="%s" value=")\d+(")' % key, r"\g<1>%d\g<2>" % e[key], body, count=1)
                if n != 1 and key != "level":
                    raise SystemExit(f"armoury item {item_id} has no {key} in items.xml")
        if "element" in e:
            body, n = re.subn(r'(<attribute key="element%s" value=")\d+(")' % e["element"][0], r"\g<1>%d\g<2>" % e["element"][1], body, count=1)
            if n != 1:
                raise SystemExit(f"armoury item {item_id} has no {e['element'][0]} element in items.xml")
        if "description" in e:   # AR2: kind, level and where it comes from (a tiered piece writes its own)
            head, rest = body.split(">", 1)
            rest = re.sub(r'\s*<attribute key="description"[^>]*/>', "", rest, count=1)
            body = head + ">" + f'\n\t\t<attribute key="description" value="{e["description"]}"/>' + rest
        text = text[:m.start()] + body + text[m.end():]
    # FB6: a custom piece that wears our own icon stands on a spare Tibia item (an item is drawn once in the client).
    # The spare keeps its number, name and picture and takes the WHOLE entry of the item the piece stood on before
    # (tools/gen_gear.py SPARE_LIKE -> data/item_spares.json), as the Armoury left it above: no play number rides in
    # on an icon (lead, 2026-12-23).
    for spare, like in json.loads((ROOT / "data" / "item_spares.json").read_text(encoding="utf-8")).items():
        src = re.search(r'<item id="%s"[^>]*>(.*?</item>)' % like, text, flags=re.S)
        dst = re.search(r'(<item id="%s"[^>]*>)(.*?</item>)' % spare, text, flags=re.S)
        if not src or not dst:
            raise SystemExit(f"spare item {spare} or the item it copies ({like}) is missing from items.xml")
        body = re.sub(r'\s*<attribute key="description"[^>]*/>', "", src.group(1), count=1)
        text = text[:dst.start()] + dst.group(1) + body + text[dst.end():]
    # Spirebound's own item names (tools/gen_gear.py -> data/item_renames.json): Hearth Shards and other tokens
    renames = json.loads((ROOT / "data" / "item_renames.json").read_text(encoding="utf-8"))
    # other generators keep their own file (data/item_renames_<name>.json, e.g. tools/gen_adventure.py), so two
    # sessions never edit the same one; an id named twice is a mistake
    for extra in sorted((ROOT / "data").glob("item_renames_*.json")):
        more = json.loads(extra.read_text(encoding="utf-8"))
        twice = sorted(set(more) & set(renames))
        if twice:
            raise SystemExit(f"{extra.name} renames items another file already renames: {', '.join(twice)}")
        renames.update(more)
    for item_id, r in renames.items():
        def fix(m, r=r):
            body = re.sub(r'<attribute key="description"[^>]*/>\s*', "", m.group(2))
            name, plural, desc = r["name"], r["plural"], r["description"]
            return (f'<item id="{item_id}" article="{r.get("article", "a")}" name="{name}" plural="{plural}">'
                    f'\n\t\t<attribute key="description" value="{desc}"/>' + body)
        text, n = re.subn(r'(<item id="%s"[^>]*>)(.*?</item>)' % item_id, fix, text, count=1, flags=re.S)
        if n != 1 and r.get("add"):     # a Tibia item with no entry of its own (the custom house set's spare items)
            entry = (f'\t<item id="{item_id}" article="a" name="{r["name"]}" plural="{r["plural"]}">\n'
                     f'\t\t<attribute key="description" value="{r["description"]}"/>\n\t</item>\n')
            text, n = re.subn(r"(</items>)", lambda m: entry + m.group(1), text, count=1)
        if n != 1:
            raise SystemExit(f"item {item_id} to rename is missing from items.xml")
    # where each Floor 1 material drops (tools/gen_material_sources.py -> data/item_descriptions.json)
    descs = json.loads((ROOT / "data" / "item_descriptions.json").read_text(encoding="utf-8"))
    for item_id, desc in descs.items():
        def add(m, desc=desc):
            body = re.sub(r'<attribute key="description"[^>]*/>\s*', "", m.group(2))
            return m.group(1) + f'\n\t\t<attribute key="description" value="{desc}"/>' + body
        text, n = re.subn(r'(<item id="%s"[^>]*>)(.*?</item>)' % item_id, add, text, count=1, flags=re.S)
        if n != 1:
            raise SystemExit(f"material {item_id} is missing from items.xml")
    items.write_text(text, encoding="utf-8")
    for folder in ("runes", "weapons"):
        for f in (build / "data" / "scripts" / folder).rglob("*.lua"):
            f.write_text(rename_vocations(f.read_text(encoding="utf-8"), r"vocation\([^)]*\)"), encoding="utf-8")
    # Tibia's spells (and their incantations) are replaced by Spirebound's own (data-spirebound/scripts/spirebound/spells)
    shutil.rmtree(build / "data" / "scripts" / "spells", ignore_errors=True)
    # WA2: the market item is Spirebound's own (scripts/spirebound/market_guard.lua keeps our gear off the market)
    (build / "data" / "scripts" / "actions" / "objects" / "market.lua").unlink(missing_ok=True)
    # BT1 (the lead, 2026-12-22): banking needs a banker (Jay's Q76), so Canary's own !deposit, !withdraw and !transfer
    # (they work anywhere) are cut out of its bank commands; only !balance stays. Canary's !refill (silver tokens for
    # Tibia rings), !reward (an exercise weapon), !flask and !hiddenshop have no place here and go too.
    talk = build / "data" / "scripts" / "talkactions" / "player"
    bank = talk / "bank.lua"
    text = bank.read_text(encoding="utf-8")
    cut = text.find('local deposit = TalkAction("!deposit")')
    if cut < 0 and 'TalkAction("!deposit")' in text:
        raise SystemExit("bank.lua: Canary's !deposit is no longer where the build expects it")
    if cut >= 0:
        text = text[:cut].rstrip() + "\n-- (Spirebound: !deposit, !withdraw and !transfer removed by tools/build_server.py; bankers only, Q76)\n"
        bank.write_text(text, encoding="utf-8")
    for name in ("refill.lua", "reward.lua", "flask.lua", "hidden_npc_sell_shop_items.lua"):
        (talk / name).unlink(missing_ok=True)
    # PL14: Spirebound's own /ban and /unban (scripts/spirebound/moderation.lua) follow the punishment ladder, need a
    # reason and write the GM log; Canary's (any number of days, broadcast to everyone, no GM log) would take the word first
    for name in ("ban.lua", "unban.lua"):
        (build / "data" / "scripts" / "talkactions" / "gm" / name).unlink(missing_ok=True)
    # Canary's store window (its gamestore module, Tibia's coin shop) never opens: the Spire Shop has its own window
    # (scripts/spirebound/shop_window.lua) and is off until launch (SpireShop.ENABLED)
    mods = build / "data" / "modules" / "modules.xml"
    text, n = re.subn(r'\s*<module type="recvbyte" byte="\d+"[^>]*script="gamestore/gamestore\.lua"\s*/>', "", mods.read_text(encoding="utf-8"))
    if n == 0 and "gamestore/gamestore.lua" in text:
        raise SystemExit("modules.xml: Canary's store module lines are no longer where the build expects them")
    mods.write_text(text, encoding="utf-8")
    # QA1: ovens are cooking stations (scripts/spirebound/cooking.lua opens the cooking window); Canary's on/off switch
    # for them would take the use first
    dt = build / "data" / "scripts" / "actions" / "items" / "decay_to.lua"
    text, n = re.subn(r"\n\t\[25(3[5-9]|4[0-2])\] = 25\d\d,[^\n]*", "", dt.read_text(encoding="utf-8"))
    if n != 8:
        raise SystemExit(f"decay_to.lua: expected the 8 oven lines, found {n}")
    dt.write_text(text, encoding="utf-8")
    # The barrier (magic wall) rune is the Arcanist's PvP tool (DESIGN 6.7, Jay 2026-11-17): only Arcanists may use it
    mw = build / "data" / "scripts" / "runes" / "magic_wall.lua"
    text = mw.read_text(encoding="utf-8")
    if "rune:vocation(" not in text:
        text = text.replace("rune:register()", 'rune:vocation("arcanist;true", "high arcanist;true")\nrune:register()')
        mw.write_text(text, encoding="utf-8")
    # Spirebound's own spell effects (art/effects): the server only sends effects listed in its appearances file
    import install_effects
    n = install_effects.patch_server(build / "data" / "items" / "appearances.dat")
    print(f"spell effects: {n} Spirebound effects registered")
    register_local_looks(build / "data" / "items" / "appearances.dat")
    # the class outfits (own look numbers, art/creatures/game): locked, each class is given its own by
    # scripts/spirebound/class_outfits.lua. Each sex has its own body (Jay approved the other gender 2026-11-26).
    # Canary: type 0 = female, 1 = male.
    outfits = build / "data" / "XML" / "outfits.xml"
    text = outfits.read_text(encoding="utf-8")
    by_sex = {1: ((2001, "Vanguard"), (2002, "Ranger"), (2007, "Arcanist"), (2008, "Mystic")),
              0: ((2005, "Vanguard"), (2006, "Ranger"), (2003, "Arcanist"), (2004, "Mystic"))}
    ours = "".join(f'\t<outfit type="{sex}" looktype="{look}" name="{name}" premium="no" unlocked="no" enabled="yes" />\n'
                   for sex in (0, 1) for look, name in by_sex[sex])
    if 'looktype="2001"' not in text:
        outfits.write_text(text.replace("</outfits>", ours + "</outfits>"), encoding="utf-8")
    print("class outfits: 8 Spirebound outfits listed (4 classes x 2 sexes)")


def register_local_looks(path: Path) -> None:
    """The look numbers of the local-only creatures (Q165, Q199: drawn on Tibia's figures, so their pictures stay in
    .local/creatures on Jay's PC). No server copy has .local, and Canary refuses a monster whose look number it does
    not know, so the numbers alone are committed in art/creatures/local_looks.json and written in here."""
    import json
    import install_effects as fx
    looks = json.loads((ROOT / "art" / "creatures" / "local_looks.json").read_text(encoding="utf-8"))["looks"]
    committed = json.loads((ROOT / "art" / "creatures" / "game" / "creatures.json").read_text(encoding="utf-8"))["creatures"]
    clash = {c["new_look"] for c in committed if c.get("new_look")} & {c["new_look"] for c in looks}
    if clash:
        raise SystemExit(f"art/creatures/local_looks.json: look numbers {sorted(clash)} are used twice")
    data = fx.strip_outfits(path.read_bytes(), {c["new_look"] for c in looks})
    for c in sorted(looks, key=lambda c: c["new_look"]):
        data += fx.field(2, fx.new_outfit(c, None))
    path.write_bytes(data)
    print("local-only creatures: " + ", ".join(f"{c['name']} {c['new_look']}" for c in looks))


def patch_foods(build: Path) -> None:
    import json
    # PL6: a spare that stands in for a food eats as that food (Canary's food list is by item number, so the copied
    # entry alone would leave a Hearth Minnow feeding like the corncob whose number it took)
    foods = build / "data" / "scripts" / "actions" / "items" / "foods.lua"
    ftext = foods.read_text(encoding="utf-8")
    for spare, like in json.loads((ROOT / "data" / "item_spares.json").read_text(encoding="utf-8")).items():
        src = re.search(r'^\t\[%s\] = (\{[^}]*\}),' % like, ftext, flags=re.M)
        if not src:
            continue
        line = "\t[%s] = %s, -- Spirebound: eats as item %s" % (spare, src.group(1), like)
        ftext, n = re.subn(r'^\t\[%s\] = \{[^}]*\},.*$' % spare, lambda m: line, ftext, count=1, flags=re.M)
        if n != 1:
            ftext, n = re.subn(r'^(\t\[%s\] = \{[^}]*\},.*)$' % like, lambda m: m.group(1) + "\n" + line, ftext, count=1, flags=re.M)
        if n != 1:
            raise SystemExit(f"foods.lua: could not give spare {spare} the food line of {like}")
    foods.write_text(ftext, encoding="utf-8")


def main(argv: list[str]) -> None:
    offline = "--offline" in argv
    CACHE.mkdir(exist_ok=True)
    zip_path = fetch(PINS["CANARY_LINUX_ZIP"], CACHE / f"canary-{TAG.lstrip('v')}-linux.zip", offline)
    tgz = core_data_tgz(offline)

    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(BUILD)
    (BUILD / "canary").chmod(0o755)
    with tarfile.open(tgz) as t:
        t.extractall(BUILD, filter="data") if sys.version_info >= (3, 12) else t.extractall(BUILD)

    patch_core(BUILD)

    # our datapack + core overrides
    shutil.copytree(ROOT / "server" / "data-spirebound", BUILD / "data-spirebound")
    ov = ROOT / "server" / "core-overrides"
    for f in ov.rglob("*"):
        if f.is_file():
            dst = BUILD / "data" / f.relative_to(ov)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
    patch_foods(BUILD)           # after the overrides: the food list is one of them

    # Spirebound's experience and skill factors hook into the engine's own Player:onGainExperience / onGainSkillTries
    # (the EventCallback versions are ignored by Canary 3.6.1): lib/spirebound/hooks.lua
    events = BUILD / "data" / "events" / "scripts" / "player.lua"
    patch = (ROOT / "server" / "core-patches" / "player_events_append.lua").read_text(encoding="utf-8")
    text = events.read_text(encoding="utf-8")
    if "function Player:onGainExperience" not in text or "function Player:onGainSkillTries" not in text:
        raise SystemExit("core data changed: Player:onGainExperience / onGainSkillTries not found in events/scripts/player.lua")
    events.write_text(text + "\n" + patch, encoding="utf-8")
    # Player:onLoseExperience ships switched off; Spirebound's death rules set the loss through it (2026-12-23)
    xml = BUILD / "data" / "events" / "events.xml"
    xt = xml.read_text(encoding="utf-8")
    off = '<event class="Player" method="onLoseExperience" enabled="0" />'
    if off not in xt and 'method="onLoseExperience" enabled="1"' not in xt:
        raise SystemExit("core data changed: Player onLoseExperience not found in events/events.xml")
    xml.write_text(xt.replace(off, off.replace('enabled="0"', 'enabled="1"')), encoding="utf-8")

    # map: our generated map is part of the datapack (tools/mapgen.py); Canary's sample map only as a fallback
    world = BUILD / "data-spirebound" / "world"
    if (world / "spirebound.otbm").exists():
        print("map: Spirebound map (tools/mapgen.py)")
    else:
        shutil.copy2(BUILD / "data-canary" / "world" / "canary.otbm", world / "spirebound.otbm")
        for k in ("monster", "npc", "house", "zones"):
            shutil.copy2(world / f"spirebound-{k}.xml", world / f"canary-{k}.xml")
        print("map: TEMPORARY stand-in (Canary test map)")
    shutil.rmtree(BUILD / "data-canary")

    env = read_env(ROOT / "server" / "local.env")
    values = {k: os.environ.get(k, env.get(k, d)) for k, d in
              (("MYSQL_HOST", "127.0.0.1"), ("MYSQL_USER", "spire"), ("MYSQL_PASS", ""), ("MYSQL_DATABASE", "spirebound"))}
    cfg = apply_overrides((BUILD / "config.lua.dist").read_text(), ROOT / "server" / "config-overrides.lua", values)
    (BUILD / "config.lua").write_text(cfg)
    print(f"built {BUILD}")


if __name__ == "__main__":
    main(sys.argv[1:])
