#!/usr/bin/env python3
"""Builds the Spirebound wiki (an OSRS-style player wiki) into website/public/wiki/ from the game's own data files.

Nothing on the wiki is typed by hand except the plain-language explanations around the numbers: monsters, loot,
spawns, items, NPC shops, quests, spells, floors, hunting grounds, houses and the mechanics' numbers are all read
from the server's files every time this runs. Design and the list of sources: docs/design/wiki.md.

Secrets never go on the wiki (data/wiki_secrets.json + every secret in lib/spirebound/secrets.lua + anything that
only exists in a secret place or is never spawned by the map). Only floors in `released_floors` are covered.

Usage:  python tools/gen_wiki.py            writes website/public/wiki/ (and prints what it hid)
        python tools/gen_wiki.py --assets   rewrites only wiki.css and search.js (the search and "Ask the Arbiter" boxes)
        python tools/gen_wiki.py --check    builds into a temporary folder; fails on a broken link, a page without
                                            its version line, or any hidden (secret) name in the output
Item pictures and Tibia placeholder sprites come from the client files on Jay's PC (.local/client); they are
written to website/public/wiki/img/, which is git-ignored (CipSoft art never goes in git). Our own creature art
(website/public/img/stand_*.png) is used for monsters and NPCs that have it.
"""
from __future__ import annotations

import collections
import datetime
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))

import lua_data as L  # noqa: E402
import wiki_systems  # noqa: E402
import check_sleepers  # noqa: E402
import floor1_plan as P  # noqa: E402
from floors import FLOORS  # noqa: E402

DATA = ROOT / "server" / "data-spirebound"
LIB = DATA / "lib" / "spirebound"
PUBLIC = ROOT / "website" / "public"
SECRETS_FILE = ROOT / "data" / "wiki_secrets.json"
X0, Y0, SURFACE = 1000, 1000, 7          # maps/layout_floor1.py: plan coordinates -> world coordinates
GAME_MASTER = "the Arbiter"              # the tower's AI game master (docs/design/ai-roadmap.md)

VOC = {1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard"}
VOC_ORDER = [4, 3, 1, 2]
WEAPON_USERS = {"sword": "Vanguard", "axe": "Vanguard", "club": "Vanguard", "distance": "Ranger", "ammunition": "Ranger",
                "wand": "Arcanist"}       # rods are wands in items.xml; their names tell them apart (see item_users)
ELEMENT = {"PHYSICAL": "Physical", "ENERGY": "Energy", "EARTH": "Earth", "FIRE": "Fire", "LIFEDRAIN": "Life drain",
           "MANADRAIN": "Mana drain", "DROWN": "Drowning", "ICE": "Ice", "HOLY": "Holy", "DEATH": "Death",
           "HEALING": "Healing"}
CAMP_TYPE = {"training": "Training ground (safe, for beginners)", "class": "Class ground", "mixed": "Mixed ground",
             "group": "Group ground (3 to 4 players)", "large_group": "Large group ground (4 to 8 players)",
             "large": "Large group ground (4 to 8 players)"}
SPELL_KIND = {"attack_target": "Attack, one target", "attack_area": "Attack, area", "heal_self": "Healing, yourself",
              "heal_party": "Healing, your party", "heal_target": "Healing, a friend", "heal_zone": "Healing, an area",
              "light": "Utility: light", "find_person": "Utility: find a player", "haste": "Support: speed",
              "party_haste": "Support: party speed", "dr_self": "Support: less damage taken", "dr_party":
              "Support: party takes less damage", "root": "Control: hold a target", "slow_area": "Control: slow an area",
              "snare_ring": "Control: snare ring", "riposte": "Support: strike back", "trail_dash": "Attack: fire trail dash",
              "conjure": "Utility: make an item", "cure": "Healing: cure",
              "taunt": "Control: challenge the monsters near you"}


# --------------------------------------------------------------------------------------------- small helpers
def e(s) -> str:
    return html.escape(str(s))


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-") or "x"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def num(v, default=0):
    return v if isinstance(v, (int, float)) else default


def plural(n, word, many=None):
    return f"{n:,} {word if n == 1 else (many or word + 's')}"


def version() -> dict:
    def git(*a):
        # the live copy (/root/sb) is rsynced without .git but may hold an old one: the real repository wins when named
        for where in (os.environ.get("SPIRE_WIN_REPO"), ROOT):
            if not where or not Path(where, ".git").exists():
                continue
            try:
                out = subprocess.run(["git", "-c", f"safe.directory={Path(where).as_posix()}", *a], cwd=where,
                                     capture_output=True, text=True, timeout=20).stdout.strip()
            except OSError:
                out = ""
            if out:
                return out
        return ""
    return {"commit": git("rev-parse", "--short", "HEAD") or "unknown",
            "date": git("log", "-1", "--format=%cs") or datetime.date.today().isoformat(),
            "built": datetime.date.today().isoformat()}


def chance_text(c: int) -> str:
    pct = c / 1000
    if pct >= 100:
        return "Always"
    word = "Common" if pct >= 25 else "Uncommon" if pct >= 5 else "Rare" if pct >= 1 else "Very rare"
    one_in = round(100 / pct) if pct > 0 else 0
    return f"{word} ({pct:g}%, about 1 in {one_in:,})" if pct < 25 else f"{word} ({pct:g}%)"


# --------------------------------------------------------------------------------------------- secrets / released
def load_flags() -> dict:
    f = json.loads(read(SECRETS_FILE)) if SECRETS_FILE.exists() else {}
    f.setdefault("released_floors", [1])
    f.setdefault("hide", {})
    for k in ("monsters", "npcs", "areas", "items", "quests", "spells", "words"):
        f["hide"].setdefault(k, [])
    f.setdefault("reveal", [])
    f.setdefault("auto_words", ["secret", "hidden", "puzzle", "riddle", "underkeep"])
    return f


def low(xs) -> set:
    return {x.lower() for x in xs}


# --------------------------------------------------------------------------------------------- readers
def read_items_xml() -> dict:
    """id -> {name, plural, article, attrs{}} from the server's items.xml (if found) + our renames."""
    cands = [os.environ.get("SPIRE_ITEMS_XML", ""), ROOT / "server" / "build" / "data" / "items" / "items.xml",
             ROOT / "server" / "data" / "items" / "items.xml", ROOT / ".local" / "scratch" / "ref" / "items.xml",
             ROOT / ".build" / "server" / "data" / "items" / "items.xml"]
    path = next((Path(c) for c in cands if c and Path(c).is_file()), None)
    items = {}
    if path:
        text = read(path)
        for m in re.finditer(r'<item\s+([^>]*?)(/)?>(?(2)|(.*?)</item>)', text, re.S):
            head = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            if "id" in head:
                ids = [int(head["id"])]
            elif "fromid" in head:
                ids = list(range(int(head["fromid"]), int(head["toid"]) + 1))
            else:
                continue
            attrs = {}
            for k, v in re.findall(r'<attribute key="([^"]+)" value="([^"]*)"', m.group(3) or ""):
                attrs.setdefault(k.lower(), v)
            for i in ids:
                items[i] = {"name": head.get("name", ""), "plural": head.get("plural", ""),
                            "article": head.get("article", ""), "attrs": attrs}
    renames = {}
    for f in sorted((ROOT / "data").glob("item_renames*.json")):
        renames.update(json.loads(read(f)))
    for k, r in renames.items():
        it = items.setdefault(int(k), {"name": "", "plural": "", "article": "a", "attrs": {}})
        it["name"], it["plural"], it["custom"] = r["name"], r.get("plural", ""), True
        it["attrs"] = dict(it["attrs"], description=r.get("description", ""))
    descs = json.loads(read(ROOT / "data" / "item_descriptions.json")) if (ROOT / "data" / "item_descriptions.json").exists() else {}
    for k, d in descs.items():
        items.setdefault(int(k), {"name": "", "plural": "", "article": "a", "attrs": {}})["attrs"]["description"] = d
    return items


def read_monsters() -> dict:
    out = {}
    for f in sorted((DATA / "monster").rglob("*.lua")):
        t = read(f)
        m = re.search(r'Game\.createMonsterType\("([^"]+)"\)', t)
        if not m:
            continue
        name = m.group(1)
        mm = re.match(r"f(\d+)_", f.name)
        floor = int(mm.group(1)) if mm else (1 if f.parent.name == "floor1" else 0)
        a = L.assignments(t, "monster.")
        out[name] = {"name": name, "floor": floor, "file": f.relative_to(ROOT).as_posix(), **a}
    return out


def read_bosses() -> dict:
    out = {}
    for f in (DATA / "scripts" / "spirebound").glob("bosses_floor*.lua"):
        t = read(f)
        fl = re.search(r"local FLOOR\s*=\s*(\d+)", t)
        for m in re.finditer(r'SpireBoss\.register\("([^"]+)",\s*\{(.{0,300}?)kind\s*=\s*"(\w+)"', t, re.S):
            out[m.group(1)] = {"kind": m.group(3), "floor": int(fl.group(1)) if fl else 1}
    return out


def read_spawns(path: Path, tag: str) -> list:
    t = read(path)
    out = []
    for blk in re.finditer(r'<%s centerx="(\d+)" centery="(\d+)" centerz="(\d+)"[^>]*>(.*?)</%s>\s*(?=<%s c|</%ss)' % (tag, tag, tag, tag),
                           t, re.S):
        cx, cy, cz = (int(v) for v in blk.groups()[:3])
        for name, dx, dy, rest in re.findall(r'name="([^"]+)" x="(-?\d+)" y="(-?\d+)"([^/]*)/>', blk.group(4)):
            st = re.search(r'spawntime="(\d+)"', rest)
            out.append((cx + int(dx), cy + int(dy), cz, name, int(st.group(1)) if st else 0))
    return out


def read_npcs() -> dict:
    out = {}
    for f in sorted((DATA / "npc").glob("*.lua")):
        t = read(f)
        m = re.search(r'local npcName\s*=\s*"([^"]+)"', t)
        if not m:
            continue
        name = m.group(1)
        cfg = L.assignments(t, "npcConfig.")
        greet = re.search(r'setMessage\(MESSAGE_GREET,\s*"((?:\\.|[^"\\])*)"', t)
        jobs = re.search(r'addKeyword\(\{\s*"job"\s*\}.*?text\s*=\s*"((?:\\.|[^"\\])*)"', t)
        mm = re.match(r"floor(\d+)_", f.name)
        out[name] = {"name": name, "file": f.name, "floor": int(mm.group(1)) if mm else 1,
                     "description": cfg.get("description") if isinstance(cfg.get("description"), str) else "",
                     "outfit": cfg.get("outfit") if isinstance(cfg.get("outfit"), dict) else {},
                     "shop": [s for s in L.array(cfg.get("shop")) if isinstance(s, dict)],
                     "greet": L._unquote('"' + greet.group(1) + '"') if greet else "",
                     "job": L._unquote('"' + jobs.group(1) + '"') if jobs else ""}
    return out


def lua_table(file: str, marker: str, env=None):
    return L.table_after(read(LIB / file), marker, env)


def lua_num(file: str, pattern: str, default=None):
    m = re.search(pattern, read(LIB / file))
    if not m:
        return default
    try:
        return L.value_at(m.group(1), 0)
    except ValueError:
        return default


# AI5: said in the records, because the AI helper called the map's levels floors or could not say where a boss is
BOSS_PLACE = {"Bramblejaw": "The Proving, the trial right after the Arrival Yard. You fight him alone, and you cannot die there.",
              "Gate Hound": "the Pass, in front of the labyrinth", "Axe-Lord of the Stair": "his hall at the top of the labyrinth"}
MANOR_NPCS = {"Housekeeper Mirelle"}
MANOR_ONLY = "Spire Manor's owner and guests (she works inside the manor)"


def blessing_numbers() -> dict:
    """The temple's blessings: the engine's price per blessing (data/libs/systems/blessing.lua, read from the local
    engine build when it is there), the young characters' free ones (config-overrides.lua) and Hardcore's item rule."""
    eng = ROOT / ".build" / "server" / "data" / "libs" / "systems" / "blessing.lua"
    t = read(eng) if eng.exists() else ""
    def g(pat, default):
        m = re.search(pat, t)
        return int(m.group(1)) if m else default
    cfg = read(ROOT / "server" / "config-overrides.lua")
    m = re.search(r"adventurersBlessingLevel\s*=\s*(\d+)", cfg)
    return {"low_level": g(r"if level <= (\d+) then", 30), "low_cost": g(r"if level <= \d+ then\s+cost = (\d+)", 2000),
            "high_level": g(r"elseif level >= (\d+) then", 120),
            "high_base": g(r"enhanced and \d+ or (\d+)\s+local multiplier", 20000),
            "high_step": g(r"local multiplier = enhanced and \d+ or (\d+)\s+cost = base_cost", 75),
            "mid_step": g(r"local multiplier = enhanced and \d+ or (\d+)\s+cost = multiplier \* \(level - \d+\)", 200),
            "mid_from": g(r"cost = multiplier \* \(level - (\d+)\)", 20),
            "hardcore_free_below": (int(m.group(1)) + 1) if m else 8,
            "count": 5, "hardcore_drop_percent": int(num(lua_num("difficulty.lua", r"ITEM_DROP_BASE\s*=\s*(\d+)", 10)))}


def blessings_html(free, b) -> str:
    return ("<h2>Blessings</h2><p>Blessings soften the price of death: with them you lose less experience and keep your "
            "items. Say <code>!bless</code> anywhere, except in a fight, to buy all " + str(b["count"]) + "; you pay only for the ones you lack, from your "
            "backpack and the bank. The temple priest sells them too.</p><ul>"
            f"<li><b>Normal</b> characters get every blessing free below level {free}, and again after each death. At level "
            f"{free} the free ones are taken back (ones you bought are kept).</li>"
            f"<li><b>Hardcore</b> and <b>Death Game</b> characters get them free only below level {b['hardcore_free_below']}. On "
            "Hardcore, blessings can take away at most half of what you would lose, and every equipped item has an extra "
            f"{b['hardcore_drop_percent']}% chance to drop; each blessing takes a fifth of that chance away.</li></ul>"
            + "<table class=\"wikitable\"><thead><tr><th>Your level</th><th>Price of one blessing</th><th>All "
            + str(b["count"]) + "</th></tr></thead><tbody>"
            f"<tr><td>up to {b['low_level']}</td><td>{b['low_cost']:,} gold</td><td>{b['low_cost'] * b['count']:,} gold</td></tr>"
            f"<tr><td>{b['low_level'] + 1} to {b['high_level'] - 1}</td><td>{b['mid_step']} gold x (level - {b['mid_from']})"
            f"</td><td>at level 50: {b['mid_step'] * (50 - b['mid_from']) * b['count']:,} gold</td></tr>"
            f"<tr><td>{b['high_level']} and up</td><td>{b['high_base']:,} gold + {b['high_step']} x (level - {b['high_level']})"
            f"</td><td>at level {b['high_level']}: {b['high_base'] * b['count']:,} gold</td></tr></tbody></table>")


def look_art() -> dict:
    """lookType -> our own art's name, when website/public/img/stand_<name>.png exists."""
    t = read(ROOT / "tools" / "make_creature_sheets.py")
    out = {}
    for dict_name in ("CREATURES", "NEW_LOOKS"):
        m = re.search(r"^%s = \{" % dict_name, t, re.M)
        if not m:
            continue
        depth, i = 0, m.end() - 1
        for i in range(m.end() - 1, len(t)):          # the dict's closing brace
            depth += {"{": 1, "}": -1}.get(t[i], 0)
            if depth == 0:
                break
        for name, val in re.findall(r'"(\w+)":\s*(\[[\d, ]*\]|\d+)', t[m.end():i]):
            for look in re.findall(r"\d+", val):
                if (PUBLIC / "img" / f"stand_{name}.png").exists():
                    out.setdefault(int(look), name)
    return out


# --------------------------------------------------------------------------------------------- places
def areas() -> list:
    """Floor 1's named places: [{id, title, kind, rect(world x0,y0,x1,y1), ...}] (towns, hunting grounds, apex)."""
    out = []
    for c in P.CAMPS + [P.APEX]:
        # each ground's own layout per map level (maps/floor1_plan.py DESIGNS: name and box = dx, dy, w, h from its corner):
        # the tunnels under a ground and its hilltops reach past its surface outline
        boxes = {}
        for z, lv in (P.DESIGNS.get(c.get("design"), {}).get("levels") or {}).items():
            if isinstance(lv, dict) and lv.get("box"):
                bx, by, bw, bh = lv["box"]
                boxes[z] = (lv.get("name", ""), (X0 + c["x"] + bx, Y0 + c["y"] + by, X0 + c["x"] + bx + bw, Y0 + c["y"] + by + bh))
        out.append(dict(c, rect=(X0 + c["x"], Y0 + c["y"], X0 + c["x"] + c["w"], Y0 + c["y"] + c["h"]), kind="ground", floor=1,
                        boxes=boxes))
    # places known only by their named map points (lib/spirebound/world_points.lua, written by tools/mapgen.py)
    pts = {k: (int(x), int(y), int(z)) for k, x, y, z in
           re.findall(r'\["(\w+)"\] = Position\((\d+), (\d+), (\d+)\)', read(LIB / "world_points.lua"))}
    for pid, title, prefixes, margin, zs, text in (
            ("labyrinth", "The Labyrinth", ("lab", "axe_lord_spawn"), 10, (4, 5, 6, 7),
             "The maze behind the pass. Its guards get tougher on every level up, and the floor boss waits at the top."),
            ("arrival_yard", "The Arrival Yard", ("tutorial", "proving"), 12, (7, 8, 9),
             "Where every new climber starts: a short guided start with the rats in the old granary's cellar and the Proving.")):
        near = [v for k, v in pts.items() if k.startswith(prefixes)]
        if near:
            out.append(dict(id=pid, title=title, kind="special", floor=1, zs=zs, note=text,
                            rect=(min(v[0] for v in near) - margin, min(v[1] for v in near) - margin,
                                  max(v[0] for v in near) + margin, max(v[1] for v in near) + margin)))
    for tid, t, title in (("hearthgate", P.TOWN, "Hearthgate"), ("millcross", P.MILLCROSS, "Millcross")):
        out.append(dict(id=tid, title=title, kind="town", floor=1, rect=(X0 + t["x"], Y0 + t["y"], X0 + t["x"] + t["w"], Y0 + t["y"] + t["h"])))
    return out


def level_word(z) -> str:
    return "surface" if z == SURFACE else "underground" if z > SURFACE else "upstairs"


def place_of(x, y, z, places) -> tuple:
    """(place id, 'surface'/'underground'/'upstairs') for a world position, or (None, ...) in open country."""
    level = level_word(z)
    for p in places:                                      # a ground's own layout on this level comes first
        if p["kind"] == "special" and z in p["zs"]:
            x0, y0, x1, y1 = p["rect"]
            if x0 <= x < x1 and y0 <= y < y1:
                return p["id"], level
        if z in p.get("boxes", {}):
            x0, y0, x1, y1 = p["boxes"][z][1]
            if x0 <= x < x1 and y0 <= y < y1:
                return p["id"], level
    for p in places:
        if p["kind"] == "special" or (p.get("boxes") and z != SURFACE):
            continue                                      # a ground with a plan per level is only where its plan says
        x0, y0, x1, y1 = p["rect"]
        if x0 - 2 <= x < x1 + 2 and y0 - 2 <= y < y1 + 2:
            if p["kind"] == "town" and z > SURFACE:
                return "under_town", level                # under the towns: the Underkeep (a secret)
            return p["id"], level
    if z > SURFACE:
        return "unmapped_underground", level              # underground and on no plan: treated as secret (the Underkeep's wings)
    return None, level


# --------------------------------------------------------------------------------------------- the model

# rewards worth keeping (2026-12-07): the thing each quest gives to keep, from tools/floor1_rewards.py
import floor1_rewards as _rewards  # noqa: E402
KEEPS = _rewards.QUESTS


def keepsake_items() -> dict:
    """keepsake id -> its item, from the game's reward table (scripts/spirebound/reward_data.lua): PL6 moved several onto
    items of their own with our pictures (2026-12-24), so the game's numbers win over tools/floor1_rewards.py."""
    t = read(DATA / "scripts" / "spirebound" / "reward_data.lua")
    return {k: int(v) for k, v in re.findall(r'\{ id = "(\w+)", name = "[^"]*", item = (\d+)', t)}


def keep_text(keep):
    if keep["kind"] == "keepsake":
        iid = keepsake_items().get(keep["id"])
        icon = f'<img class="icon" src="wiki/img/i{iid}.png" alt="" loading="lazy">' if iid in ICONS else ""
        return "the keepsake " + icon + e(_rewards.KEEPSAKES[keep["id"]]["name"]) + " (for your house)"
    if keep["kind"] == "title":
        return f'the title "{e(keep["title"])}"'
    if keep["kind"] == "aura":
        return "the aura " + e(_rewards.AURAS[keep["id"]]["name"])
    return "a " + e(keep["name"])


def _chimney_ready() -> bool:
    """HB14: the chimney line goes in once the piece is in the game: its entry in the house set's manifest loses its
    "approved": false when Jay says yes (tools/make_house_set.py PENDING)."""
    f = Path(__file__).resolve().parent.parent / "art" / "houseset" / "game" / "houseset.json"
    try:
        m = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    piece = next((p for p in m.get("pieces", []) if p.get("name") == "house_chimney"), None)
    return bool(m.get("approved") and piece and (piece.get("approved", True) or os.environ.get("SPIRE_HOUSESET_TEST") == "1"))

def floor_areas() -> list:
    """Floors.areas from the game (lib/spirebound/client_link.lua and floor_content.lua): (floor, x1, y1, x2, y2)."""
    pat = r"floor = (\d+), x1 = (\d+), y1 = (\d+), x2 = (\d+), y2 = (\d+)"
    return [tuple(map(int, m)) for f in ("client_link.lua", "floor_content.lua") for m in re.findall(pat, read(LIB / f))]


def floor_at(x: int, y: int) -> int:
    """The floor a map spot is on (0 when it is on none), as Floors.at does in the game."""
    for fl, x1, y1, x2, y2 in floor_areas():
        if x1 <= x <= x2 and y1 <= y <= y2:
            return fl
    return 0


class Wiki:
    def __init__(self, released=None):
        self.ver = version()
        self.flags = load_flags()
        # the floors this copy of the wiki shows: the public copy shows data/wiki_secrets.json's "released_floors"
        # (Floor 1); a floor pack (build_packs) shows floors 1 to n, for accounts with a character who reached floor n
        self.released = set(released) if released else set(self.flags["released_floors"])
        self.reveal = low(self.flags["reveal"])
        self.hidden = collections.defaultdict(list)          # kind -> [names], for the report and the leak check
        self.items = read_items_xml()
        self.places = areas()
        self.place_by_id = {p["id"]: p for p in self.places}
        self.art = look_art()
        self.pages = {}                                      # file name -> (title, body, kind)
        self.records = []                                    # the data behind the pages (wiki.json)
        self.search = []
        self.load()

    # ---- hiding
    def hide(self, kind: str, name: str, why: str):
        if name.lower() in self.reveal:
            return False
        self.hidden[kind].append((name, why))
        return True

    def secret_words(self) -> set:
        words = set(self.flags["hide"]["words"])
        for s in self.secrets:
            if s["name"].lower() not in self.reveal:
                words.add(s["name"])
        return words

    def mentioned(self, name: str) -> bool:
        if name.lower() in low(self.flags["hide"]["monsters"] + self.flags["hide"]["npcs"]) or name in self.secret_words():
            return False
        return re.search(r"\b%s\b" % re.escape(name.lower()), self.public_text) is not None

    def scrub(self, text) -> str:
        """Text with every sentence that names a secret or a hidden thing taken out."""
        if not isinstance(text, str) or not text:
            return ""
        names = self.secret_words() | {n for k in ("monsters", "npcs", "items", "unreleased") for n, _w in self.hidden[k]}
        names |= {x for n, f in FLOORS.items() if n not in self.released for x in (f["name"], f["town"])}
        parts = re.split(r"(?<=[.!?])\s+", text)
        keep = [s for s in parts if not any(re.search(r"\b%s\b" % re.escape(n), s, re.I) for n in names if len(n) > 3)
                and not self.locked_floor_phrase(s)]
        return " ".join(keep)

    def looks_secret(self, *texts) -> str | None:
        blob = " ".join(t for t in texts if isinstance(t, str)).lower()
        for w in self.flags["auto_words"]:
            if re.search(r"\b%s\b" % re.escape(w.lower()), blob):
                return w
        for w in self.secret_words():
            if re.search(r"\b%s\b" % re.escape(w.lower()), blob):
                return w
        return None

    # ---- loading everything
    def load(self):
        f = self.flags["hide"]
        self.secrets = [s for s in L.array(lua_table("secrets.lua", "SpireSecrets.list =")) if isinstance(s, dict)]
        bosses = read_bosses()
        mons = read_monsters()
        npcs = read_npcs()
        qt = lua_table("quests.lua", "SpireQuests = ")
        quest_list = [q for q in L.array(qt.get("list") if isinstance(qt, dict) else []) if isinstance(q, dict) and isinstance(q.get("name"), str)]
        known = {q.get("id") for q in quest_list}
        quest_list += [q for q in wiki_systems.extra_quests() if q.get("id") not in known]
        sp = lua_table("spells.lua", "SpireSpells.list =", {"A": 1, "M": 2, "R": 3, "V": 4})
        # what the game says openly (released NPCs' words, quest texts, spells): a name it mentions is not a secret,
        # unless it is listed as one; this keeps quest NPCs, bounty targets and summons on the wiki
        public = [n["greet"] + " " + n["job"] for n in npcs.values() if n["floor"] in self.released]
        public += [" ".join(str(q.get(k, "")) for k in ("giver", "target", "offer", "step", "report"))
                   for q in quest_list if num(q.get("floor"), 1) in self.released
                   and q["name"].lower() not in low(f["quests"]) and not self.looks_secret(q["name"], q.get("offer"), q.get("step"))]
        public += [str(s.get("monster", "")) for s in L.array(sp) if isinstance(s, dict)]
        self.public_text = " ".join(public).lower()
        spawns = read_spawns(DATA / "world" / "spirebound-monster.xml", "monster")
        npc_spawns = read_spawns(DATA / "world" / "spirebound-npc.xml", "npc")

        # monsters: where they spawn
        where = collections.defaultdict(collections.Counter)
        respawn = collections.defaultdict(list)
        for x, y, z, name, st in spawns:
            pid, _level = place_of(x, y, z, self.places)
            where[name][(pid, z)] += 1
            respawn[name].append(st)
        hidden_places = {"under_town", "unmapped_underground"} | {a for a in f["areas"]}
        self.monsters = {}
        for name, m in mons.items():
            boss = bosses.get(name)
            if m["floor"] not in self.released:
                self.hidden["unreleased"].append((name, f"Floor {m['floor']} is not open"))
                continue
            if name.lower() in low(f["monsters"]) and self.hide("monsters", name, "listed in data/wiki_secrets.json"):
                continue
            w = where.get(name, collections.Counter())
            visible = {k: v for k, v in w.items() if k[0] not in hidden_places}
            if not boss and not visible:
                why = "spawns only in a secret place" if w else "never placed on the map (scripted, rare or hidden)"
                if (w or not self.mentioned(name)) and self.hide("monsters", name, why):
                    continue
            word = self.looks_secret(name, m.get("description"))
            if word and self.hide("monsters", name, f"name looks like a secret ({word})"):
                continue
            m["where"] = visible
            m["respawn"] = sorted(set(respawn.get(name, [])))
            m["boss"] = boss
            m["elite"] = name in P.ELITES
            self.monsters[name] = m

        # NPCs (townsfolk walk around town; their starting spot is in lib/spirebound/townsfolk.lua)
        npc_where, npc_pos = {}, {}
        for name, x, y, z in re.findall(r'name = "([^"]+)", near = Position\((\d+), (\d+), (\d+)\)', read(LIB / "townsfolk.lua")):
            npc_where[name] = place_of(int(x), int(y), int(z), self.places)
            npc_pos[name] = (int(x), int(y), int(z))
        for x, y, z, name, _st in npc_spawns:
            npc_where.setdefault(name, place_of(x, y, z, self.places))
            npc_pos.setdefault(name, (x, y, z))
        # Highrest's people that the start-up script places (lib/spirebound/highrest_people.lua: a named world point,
        # or a spot near one or near a position), not the map's spawn file
        points = {k: (int(x), int(y), int(z)) for k, x, y, z in re.findall(
            r'\["(\w+)"\]\s*=\s*Position\((\d+),\s*(\d+),\s*(\d+)\)', read(LIB / "world_points.lua"))}
        for line in read(LIB / "highrest_people.lua").splitlines():
            m = re.match(r'\s*\["([^"]+)"\]\s*=\s*\{', line)
            if not m or m.group(1) in npc_pos:
                continue
            pt = re.search(r'\b(?:point|nearPoint)\s*=\s*"(\w+)"', line)
            near = re.search(r'\bnear\s*=\s*\{\s*(\d+),\s*(\d+),\s*(\d+)\s*\}', line)
            pos = points.get(pt.group(1)) if pt else (tuple(map(int, near.groups())) if near else None)
            if pos:
                npc_where[m.group(1)] = place_of(*pos, self.places)
                npc_pos[m.group(1)] = pos
        self.npcs = {}
        for name, n in npcs.items():
            if name in npc_pos and floor_at(*npc_pos[name][:2]):     # where they stand wins over the file name
                n["floor"] = floor_at(*npc_pos[name][:2])               # (Highrest's people are in highrest_*.lua)
            if n["floor"] not in self.released:
                self.hidden["unreleased"].append((name, f"Floor {n['floor']} NPC"))
                continue
            if name.lower() in low(f["npcs"]) and self.hide("npcs", name, "listed in data/wiki_secrets.json"):
                continue
            if name not in npc_where and not self.mentioned(name):
                if self.hide("npcs", name, "not standing anywhere on the map (scripted or hidden)"):
                    continue
            pid, level = npc_where.get(name, (None, "surface"))
            if pid in hidden_places and self.hide("npcs", name, "stands in a secret place"):
                continue
            word = self.looks_secret(name, n["description"])
            if word and self.hide("npcs", name, f"text looks like a secret ({word})"):
                continue
            n["place"], n["level"] = pid, level
            n["near"] = self.town_near(*npc_pos[name]) if pid is None and name in npc_pos else None
            self.npcs[name] = n

        # quests
        self.quests = {}
        for q in quest_list:
            if num(q.get("floor"), 1) not in self.released:
                self.hidden["unreleased"].append((q["name"], f"Floor {q.get('floor')} quest"))
                continue
            if q["name"].lower() in low(f["quests"]) and self.hide("quests", q["name"], "listed in data/wiki_secrets.json"):
                continue
            word = self.looks_secret(q["name"], q.get("offer"), q.get("step"), q.get("report"))
            if word and self.hide("quests", q["name"], f"text looks like a secret ({word})"):
                continue
            self.quests[q["id"]] = q
        hidden_monster_names = {n for n, _w in self.hidden["monsters"]} | {n for n, _w in self.hidden["unreleased"]}
        for qid, q in list(self.quests.items()):
            if q.get("target") in hidden_monster_names and self.hide("quests", q["name"], f"its target ({q['target']}) is secret"):
                del self.quests[qid]

        # spells (sword skills are shelved: legacy/sword_skills)
        self.spells = []
        for s in L.array(sp):
            if not isinstance(s, dict) or not isinstance(s.get("name"), str):
                continue
            if s["name"].lower() in low(f["spells"]) and self.hide("spells", s["name"], "listed in data/wiki_secrets.json"):
                continue
            if s.get("retired"):            # SP2: folded into another spell (its row stays for the spell ids)
                continue
            if s.get("lostArt") and num(s.get("lostArt")) not in self.released:
                self.hidden["unreleased"].append((s["name"], f"lost art of Floor {s.get('lostArt')}"))
                continue
            self.spells.append(s)

        # houses
        self.houses = []
        hx = read(DATA / "world" / "spirebound-house.xml")
        # HB6b (Jay, Q186: "not every house has to have a garden"): planters by the house's tier
        lib = DATA / "lib" / "spirebound"
        tier_of = dict(re.findall(r'\[(\d+)\]\s*=\s*\{\s*tier\s*=\s*"(\w+)"', read(lib / "world_points.lua")))
        m = re.search(r"PLANTERS\s*=\s*\{([^}]*)\}", read(lib / "garden.lua"))
        planters = {k: int(v) for k, v in re.findall(r"(\w+)\s*=\s*(\d+)", m.group(1))} if m else {}
        for h in re.finditer(r"<house ([^>]*)/>", hx):
            a = dict(re.findall(r'(\w+)="([^"]*)"', h.group(1)))
            pid, _lvl = place_of(int(a["entryx"]), int(a["entryy"]), int(a["entryz"]), self.places)
            town = self.place_by_id.get(pid, {}).get("title") if pid in ("hearthgate", "millcross") else None
            if not town:
                for p in self.places:
                    if p["kind"] == "town":
                        x0, y0, x1, y1 = p["rect"]
                        if x0 - 40 <= int(a["entryx"]) < x1 + 40 and y0 - 40 <= int(a["entryy"]) < y1 + 40:
                            town = p["title"]
            if not town:
                continue                                          # a house of a sealed floor's town
            self.houses.append(dict(name=a["name"], town=town, size=int(a.get("size", 0)), beds=int(a.get("beds", 0)),
                                    rent=int(a.get("rent", 0)), guildhall=a.get("guildhall") == "true",
                                    garden=planters.get(tier_of.get(a.get("houseid", ""), ""), 0)))

        # items: only those that appear in visible content
        self.item_use = collections.defaultdict(lambda: {"dropped": [], "sold": [], "bought": [], "reward": []})
        for name, m in self.monsters.items():
            for l in L.array(m.get("loot")):
                if isinstance(l, dict) and isinstance(l.get("id"), int):
                    self.item_use[l["id"]]["dropped"].append((name, num(l.get("chance")), num(l.get("maxCount"), 1)))
        for name, n in self.npcs.items():
            for s in n["shop"]:
                cid = s.get("clientId")
                if not isinstance(cid, int):
                    continue
                if num(s.get("buy")) > 0:
                    self.item_use[cid]["sold"].append((name, s["buy"]))
                if num(s.get("sell")) > 0:
                    self.item_use[cid]["bought"].append((name, s["sell"]))
                if not self.items.get(cid, {}).get("name") and isinstance(s.get("itemName"), str):
                    self.items.setdefault(cid, {"name": s["itemName"], "plural": "", "article": "a", "attrs": {}})["name"] = s["itemName"]
        for qid, q in self.quests.items():
            r = q.get("reward") if isinstance(q.get("reward"), dict) else {}
            for it in L.array(r.get("items")):
                if isinstance(it, list) and it and isinstance(it[0], int):
                    self.item_use[it[0]]["reward"].append((qid, it[1] if len(it) > 1 else 1))
        for iid in list(self.item_use):
            it = self.items.get(iid)
            name = (it or {}).get("name") or ""
            if not name:
                self.hidden["items"].append((f"item {iid}", "no name in the item files"))
                del self.item_use[iid]
                continue
            if name.lower() in low(f["items"]) and self.hide("items", name, "listed in data/wiki_secrets.json"):
                del self.item_use[iid]
                continue
            word = self.looks_secret(name)
            if word and self.hide("items", name, f"name looks like a secret ({word})"):
                del self.item_use[iid]
                continue
            # an item named for a floor this copy does not show ("verdant waycrystal (floor 2)"), even when a Floor 1 NPC
            # sells it: nothing of a locked floor is shown (Jay, 2026-12-23)
            fl = re.search(r"\bfloor (\d+)\b", name, re.I)
            if fl and int(fl.group(1)) not in self.released and self.hide("items", name, f"named for Floor {fl.group(1)}"):
                del self.item_use[iid]
                continue
            # an item named after a monster the wiki keeps back ("Hornguard's Helm Horn"): kept back with it
            gone = next((m for m in hidden_monster_names if len(m) > 3 and re.search(r"\b%s\b" % re.escape(m), name, re.I)), None)
            if gone and self.hide("items", name, f"named after {gone}, which the wiki keeps back"):
                del self.item_use[iid]
                continue
            # a material of a floor not open yet ("Dropped on Floor 2 by ..."), only bought by an NPC: not on the wiki
            u = self.item_use[iid]
            fl = re.search(r"\bon Floor (\d+)\b", (it or {}).get("attrs", {}).get("description", ""))
            if fl and int(fl.group(1)) not in self.released and not (u["dropped"] or u["sold"] or u["reward"]):
                self.hidden["items"].append((name, f"a Floor {fl.group(1)} item"))
                del self.item_use[iid]
        # several item ids can share a name (e.g. two "gold coin"s): one page per name
        self.item_pages = {}
        for iid in sorted(self.item_use):
            nm = self.items[iid]["name"]
            self.item_pages.setdefault(nm.lower(), iid)

    # ---- links
    def link_monster(self, name):
        return f'<a href="wiki/{self.mfile(name)}">{e(name)}</a>' if name in self.monsters else e(name)

    def link_npc(self, name):
        return f'<a href="wiki/npc-{slug(name)}.html">{e(name)}</a>' if name in self.npcs else e(name)

    def link_item(self, iid, text=None):
        it = self.items.get(iid, {})
        nm = it.get("name", f"item {iid}")
        if nm.lower() in self.item_pages:
            return f'<a href="wiki/{self.ifile(iid)}">{e(text or nm)}</a>'
        return e(text or nm)

    def link_quest(self, qid):
        q = self.quests.get(qid)
        return f'<a href="wiki/quest-{slug(q["name"])}.html">{e(q["name"])}</a>' if q else e(qid)

    def town_near(self, x, y, z, reach=60):
        """A town within `reach` tiles of a surface spot outside every place (the waiting quarter, the Stair Camp's road)."""
        if z != SURFACE:
            return None
        best = None
        for p in self.places:
            if p["kind"] == "town":
                x0, y0, x1, y1 = p["rect"]
                d = max(x0 - x, 0, x - x1 + 1) + max(y0 - y, 0, y - y1 + 1)   # steps outside its edge
                if d <= reach and (best is None or d < best[0]):
                    best = (d, p["id"])
        return best[1] if best else None

    def link_place(self, pid):
        p = self.place_by_id.get(pid)
        if not p:
            return "the open country"
        return f'<a href="wiki/area-{slug(p["id"])}.html">{e(p["title"])}</a>'

    def mfile(self, name):
        return f"monster-{slug(name)}.html"

    def ifile(self, iid):
        return f"item-{slug(self.items[self.item_pages[self.items[iid]['name'].lower()]]['name'])}.html"

    def where_label(self, pid, z) -> str:
        """'underground: The Warren', 'up the hill: Oak Ridge', 'surface' ... for a place and map level."""
        if pid == "labyrinth":
            return f"maze level {SURFACE + 1 - z}"
        word = {"surface": "surface", "upstairs": "up the hill", "underground": "underground"}[level_word(z)]
        if z > SURFACE + 1:
            word = "deep underground"
        name = self.place_by_id.get(pid, {}).get("boxes", {}).get(z, ("",))[0]
        title = self.place_by_id.get(pid, {}).get("title", "")
        return f"{word}: {name}" if name and name.lower() != title.lower() else word

    def item_icon(self, iid):
        return f'<img class="icon" src="wiki/img/i{iid}.png" alt="" loading="lazy">' if iid in ICONS else ""

    def creature_img(self, outfit):
        look = outfit.get("lookType") if isinstance(outfit, dict) else None
        name = self.art.get(look)
        if name:
            return f'<img class="portrait" src="img/stand_{name}.png" alt="">'
        f = creature_file(outfit)
        return f'<img class="portrait" src="wiki/img/{f}" alt="">' if f in CREATURES else ""

    # ---- pages
    def add(self, fname, title, body, kind, record=None, words=""):
        self.pages[fname] = (title, body, kind)
        self.search.append({"t": title, "k": kind, "u": "wiki/" + fname, "w": words})
        if record is not None:
            self.records.append(dict(record, page="wiki/" + fname, kind=kind, title=title))

    def infobox(self, title, rows, img=""):
        trs = "".join(f"<tr><th>{e(k)}</th><td>{v}</td></tr>" for k, v in rows if v not in (None, ""))
        return f'<aside class="infobox"><div class="ib-title">{e(title)}</div>{img}<table>{trs}</table></aside>'

    def table(self, head, rows, cls="wikitable"):
        if not rows:
            return "<p><i>None.</i></p>"
        h = "".join(f"<th>{e(x)}</th>" for x in head)
        b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
        return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

    def first_fall_html(self, floor=None) -> str:
        """FB8 and Q191: what a floor boss's first fall gives its fighters (scripts/spirebound/first_kill.lua)."""
        fk = read(DATA / "scripts" / "spirebound" / "first_kill.lua")
        bosses = {int(k): v for k, v in re.findall(r'\[(\d+)\] = "([^"]+)"', re.search(r"F\.BOSS = \{([^}]*)\}", fk).group(1))}
        shown = int(re.search(r"F\.NAMES_SHOWN = (\d+)", fk).group(1))
        if floor is not None and floor not in bosses:
            return ""
        return ("<h2>The first fall</h2><p>Everyone credited with a floor boss's <b>first</b> kill gets a <b>First Fall Trophy</b> "
                "of that boss in their store inbox: engraved with the boss, the date and the fighters' names (the first "
                f"{shown}, then how many others), bound to its owner, and made to stand in a house. The climber who struck the "
                "last blow also gets a <b>Last Blow Shard</b>, bound to them: at the Weaponsmith it stands in for all the shards "
                "of one tier-up of that floor's gear (the gold is still paid). Climbers who were offline get theirs at their "
                "next login.</p>")

    def boss_mechs(self) -> dict:
        """Every warned boss mechanic, read from the boss scripts by tools/balance.py (the same reader BALANCE.md uses):
        boss -> [(mechanic, answer, warning, damage, level 30, level 50)]. The answers name the marks by what they mean."""
        if getattr(self, "_mechs", None) is None:
            sys.path.insert(0, str(ROOT / "tools"))
            import balance
            self._mechs = collections.OrderedDict()
            for line in balance.boss_mechanics_lines():
                c = [x.strip() for x in line.strip().strip("|").split("|")] if line.startswith("| ") else []
                if len(c) != 7 or c[0] == "Boss" or "?" in (c[3], c[4]):
                    continue
                answer = re.sub(r"\bthe orange within", "the fanged tiles within", c[2])
                answer = re.sub(r"\boff the orange(?=,|$)", "off the fangs", answer)
                answer = re.sub(r"\bon the teal(?=,|$| next)", "on the light", answer)
                answer = answer.replace("orange", "fanged").replace("teal", "lit")
                self._mechs.setdefault(c[0], []).append((c[1], answer, c[3], c[4], c[5], c[6]))
        return self._mechs

    def boss_mechanics_html(self, name) -> str:
        rows = self.boss_mechs().get(name)
        if not rows:
            return ""
        return ("<h2>Mechanics</h2><p>What it warns before it lands, and how to answer. Red fangs on a tile mean leave it; "
                'pale mint light means stand there (see <a href="wiki/mech-boss-mechanics.html">boss mechanics</a>).</p>'
                + self.table(["Mechanic", "Answer", "Warning", "Damage if ignored"], [[e(a), e(b), e(c), e(d)] for a, b, c, d, *_ in rows]))

    def build_boss_mechanics(self):
        """FB21 (Jay, 2026-12-23: "things to dodge, times to move in closer to the boss, times to move away"): the marks
        every boss uses, and each boss the wiki shows with its mechanics. Hidden and secret bosses are counted, never named."""
        bl = read(LIB / "bosses.lua")
        least = int(re.search(r"MIN_WARN_MS\s*=\s*(\d+)", bl).group(1)) / 1000
        pf_ms, pf_range = (int(x) for x in re.search(r"PATHFINDER_WARN_MS, SpireBoss\.PATHFINDER_RANGE = (\d+), (\d+)", bl).groups())
        fx = read(LIB / "spells.lua")
        danger = re.search(r"BOSS_DANGER\s*=\s*(\d+)", fx)
        safe = re.search(r"BOSS_SAFE\s*=\s*(\d+)", fx)
        if not (danger and safe):
            raise ValueError("spells.lua: the boss marks (BOSS_DANGER, BOSS_SAFE) are not named")
        mechs = self.boss_mechs()
        shown = [b for b in mechs if b in self.monsters]
        kept = len([b for b in mechs if b not in self.monsters])
        body = ("<p>Every boss on the open floors warns its big blows before they land. Read the floor and move.</p>"
                "<h2>The two marks</h2><ul>"
                "<li><b>Red fangs</b> snapping shut on a tile: that tile is about to be hit. <b>Leave it.</b></li>"
                "<li><b>A round lump of pale mint light</b> on a tile: the safe place. <b>Stand on it</b>: when a boss lays safe "
                "marks, everyone who is not on one is hit.</li></ul>"
                f"<p>The marks are drawn on every tile they cover and drawn again each second until the blow lands, so a glance "
                f"away does not cost you. The boss also shouts what is coming. No warning is shorter than {least:g} seconds: two "
                "seconds when a step or two is enough, three when you must cross three or four tiles. While a big blow is "
                "winding up, the boss lands no ordinary hits. A Ranger of the Pathfinder style standing within "
                f"{pf_range} tiles of a marked tile gives everyone {pf_ms / 1000:g} seconds more.</p>"
                "<p>The three answers: <b>dodge</b> (step off the fangs), <b>close in</b> (the light lies right next to the boss) "
                "and <b>get away</b> (the fangs cover the tiles around him). Some bosses also call helpers: kill those first.</p>"
                "<p>The damage below is one blow taken at its worst, before the enrage timer.</p>")
        for b in shown:
            body += f"<h2>{self.link_monster(b)}</h2>" + self.table(
                ["Mechanic", "Answer", "Warning", "Damage if ignored"], [[e(a), e(x), e(c), e(d)] for a, x, c, d, *_ in mechs[b]])
        if kept:
            body += (f"<p>The keepers below the towns and the hidden beasts have one warned trick each too ({kept} more "
                     "bosses). Those you find for yourself.</p>")
        self.add("mech-boss-mechanics.html", "Boss mechanics", body, "Mechanic",
                 {"marks": {"leave": "red fangs on the tile", "stand": "pale mint light on the tile"}, "least_warning_seconds": least,
                  "pathfinder_extra_seconds": pf_ms / 1000,
                  "bosses": {b: [dict(zip(("mechanic", "answer", "warning", "damage"), r[:4])) for r in mechs[b]] for b in shown}},
                 "boss mechanics marks warning dodge fangs safe light circle telegraph move")

    def build_monsters(self):
        rows = []
        for name in sorted(self.monsters):
            m = self.monsters[name]
            hp, xp = num(m.get("maxHealth") or m.get("health")), num(m.get("experience"))
            levels = [self.place_by_id[pid]["levels"] for (pid, _l) in m["where"] if pid in self.place_by_id and "levels" in self.place_by_id[pid]]
            band = f"{min(l[0] for l in levels)}-{max(l[1] for l in levels)}" if levels else ""
            kind = ("Floor boss" if m["boss"] and m["boss"]["kind"] == "floor" else "Field boss" if m["boss"] else
                    "Elite" if m["elite"] else "Monster")
            defs = m.get("defenses") if isinstance(m.get("defenses"), dict) else {}
            # elements: Canary percent > 0 = takes less (resists), < 0 = takes more (weak)
            res = []
            for el in L.array(m.get("elements")):
                if isinstance(el, dict) and num(el.get("percent")):
                    t = ELEMENT.get(str(el.get("type", "")).replace("COMBAT_", "").replace("DAMAGE", ""), str(el.get("type")))
                    p = el["percent"]
                    res.append(f"{t} {'+' if p > 0 else ''}{p}% ({'resists' if p > 0 else 'weak'})")
            imm = [str(i.get("type")) for i in L.array(m.get("immunities")) if isinstance(i, dict) and i.get("condition")]
            # abilities
            abil = []
            for a in L.array(m.get("attacks")):
                if not isinstance(a, dict):
                    continue
                lo, hi = abs(num(a.get("minDamage"))), abs(num(a.get("maxDamage")))
                nm = a.get("name", "attack")
                if nm == "melee":
                    abil.append(f"Melee hit, {lo:g}-{hi:g} damage")
                else:
                    el = ELEMENT.get(str(a.get("type", "")).replace("COMBAT_", "").replace("DAMAGE", ""), "")
                    rng = f", range {a['range']}" if isinstance(a.get("range"), int) else ""
                    area = ", area" if a.get("radius") or a.get("length") else ""
                    dmg = f"{lo:g}-{hi:g} damage" if hi else ""
                    label = nm if nm != "combat" else (el + " attack" if el else "special attack")
                    extra = ", ".join(x for x in [el if nm != "combat" else "", dmg] if x)
                    abil.append(f"{label.capitalize()}{' (' + extra + ')' if extra else ''}{rng}{area}")
            for d in [v for k, v in defs.items() if isinstance(k, int)]:
                if isinstance(d, dict):
                    if d.get("name") == "speed":
                        abil.append("Speeds itself up")
                    elif d.get("name") in ("healing", "heal") or str(d.get("type", "")).endswith("HEALING"):
                        abil.append(f"Heals itself ({abs(num(d.get('minDamage'))):g}-{abs(num(d.get('maxDamage'))):g})")
                    elif d.get("name") == "invisible":
                        abil.append("Turns invisible")
                    elif d.get("name"):
                        abil.append(str(d["name"]).capitalize())
            # spawns
            places = collections.Counter()
            for (pid, z), n in m["where"].items():
                places[(pid, z)] += n
            spawn_rows = [[self.link_place(pid) if pid else ("The open country" if z == SURFACE else "A cave in the open country"),
                           e(self.where_label(pid, z)), str(n)]
                          for (pid, z), n in sorted(places.items(), key=lambda kv: -kv[1])]
            loot = []
            for l in sorted([l for l in L.array(m.get("loot")) if isinstance(l, dict) and l.get("id") in self.item_use],
                            key=lambda l: -num(l.get("chance"))):
                cnt = num(l.get("maxCount"), 1)
                loot.append([self.item_icon(l["id"]) + self.link_item(l["id"]), f"1-{cnt}" if cnt > 1 else "1", chance_text(num(l.get("chance")))])
            respawn = m["respawn"]
            rs = (f"{min(respawn)} s" if min(respawn) == max(respawn) else f"{min(respawn)}-{max(respawn)} s") if respawn else ""
            box = self.infobox(name, [
                ("Type", kind), ("Floor", f'<a href="wiki/floor-{m["floor"]}.html">Floor {m["floor"]}</a>'
                                  if m["floor"] == 1 else f'Floor {m["floor"]}'),   # (Floor 2 has no overview page yet)
                ("Hunting levels", band), ("Health", f"{hp:,}"), ("Experience", f"{xp:,}"),
                ("Speed", num(m.get("speed")) or ""), ("Armour", num(defs.get("armor")) or ""), ("Defence", num(defs.get("defense")) or ""),
                ("Respawn", rs)], self.creature_img(m.get("outfit")))
            desc = m.get("description") if isinstance(m.get("description"), str) else ""
            boss_text = ""
            if m["boss"]:
                boss_text = (f"<p>This is the <b>floor boss</b> of Floor {m['floor']}. It waits at the top of the "
                             + ("labyrinth. " if m["floor"] == 1 else "floor. ") +
                             'The first time anyone kills it, the next floor opens for everyone (see <a href="wiki/mech-floor-unlocks.html">floor unlocks</a>).</p>'
                             + self.first_fall_html(m["floor"])
                             if m["boss"]["kind"] == "floor" else
                             "<p>This is a <b>field boss</b>: it guards the only pass to the "
                             + ("labyrinth. Once it falls, the labyrinth door stays open " if m["floor"] == 1 else
                                "floor boss's ground. Once it falls, the way on stays open ") +
                             '(see <a href="wiki/mech-floor-unlocks.html">floor unlocks</a>).</p>')
            body = (box + f"<p><b>{e(name)}</b> ({e(desc)}) is a {kind.lower()} on Floor {m['floor']}.</p>" + boss_text +
                    "<h2>Combat</h2><ul>" + "".join(f"<li>{e(a)}</li>" for a in abil) + "</ul>"
                    + f"<p><b>Elements:</b> {e(', '.join(res)) if res else 'no resistances or weaknesses'}.</p>"
                    + (f"<p><b>Immune to:</b> {e(', '.join(imm))}.</p>" if imm else "")
                    + "<h2>Where it lives</h2>" + (self.table(["Place", "Level", "Spawn points"], spawn_rows) if spawn_rows else
                                                   "<p>It appears through the boss fight itself, not on the open map.</p>")
                    + self.boss_mechanics_html(name)
                    + (wiki_systems.boss_rewards_html(self, name) if m["boss"] else "")
                    + "<h2>Drops</h2>" + self.table(["Item", "Amount", "Chance"], loot))
            rec = {"name": name, **({"where": BOSS_PLACE[name]} if name in BOSS_PLACE else {}),
                   **({"mechanics": [dict(zip(("mechanic", "answer", "warning", "damage"), r[:4])) for r in self.boss_mechs()[name]]}
                      if name in self.boss_mechs() else {}), "type": kind, "floor": m["floor"], "health": hp, "experience": xp, "hunting_levels": band,
                   "abilities": abil, "elements": res, "immunities": imm,
                   "spawns": [{"place": self.place_by_id.get(pid, {}).get("title", "open country"), "level": self.where_label(pid, lv), "points": n}
                              for (pid, lv), n in places.items()],
                   "drops": [{"item": self.items[l["id"]]["name"], "chance_percent": num(l.get("chance")) / 1000,
                              "max": num(l.get("maxCount"), 1)}
                             for l in L.array(m.get("loot")) if isinstance(l, dict) and l.get("id") in self.item_use]}
            self.add(self.mfile(name), name, body, "Monster", rec, f"{kind} {desc}")
            rows.append([self.link_monster(name), kind, band, f"{hp:,}", f"{xp:,}"])
        bosses = [r for r in rows if "boss" in r[1]]
        self.add("monsters.html", "Monsters and bosses",
                 "<p>Every creature you can meet on the open floors, generated from the game's own monster files. "
                 "Experience is before the experience stage multiplier.</p>"
                 + ("<h2>Bosses</h2>" + self.table(["Name", "Type", "Levels", "Health", "Experience"], bosses) if bosses else "")
                 + "<h2>All creatures</h2>" + self.table(["Name", "Type", "Levels", "Health", "Experience"], rows), "List")

    def item_users(self, it) -> str:
        a = it["attrs"]
        wt = a.get("weapontype", "")
        if wt == "wand" and "rod" in it["name"].lower():
            return "Mystic"
        if wt in WEAPON_USERS:
            return WEAPON_USERS[wt]
        if wt == "shield":
            return "Vanguard (shields), anyone"
        return ""

    def build_items(self):
        # AR3: a ladder piece's description is the game's own look text (kind, class, level, where it comes from),
        # never Tibia's lore line; the wiki's hidden bosses are worded "a rare foe"
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_gear as g
        rare = {n for n, _ in self.hidden["monsters"]} | self.secret_words()
        loot = g.all_loot()
        for p in g.ladder_pieces():
            if p["item"] and p["item"] in self.items:
                self.items[p["item"]]["attrs"]["description"] = g.description_text(p, loot, rare)
        rows = []
        for key, iid in sorted(self.item_pages.items()):
            it = self.items[iid]
            same = [i for i in self.item_use if self.items[i]["name"].lower() == key]
            use = {"dropped": [], "sold": [], "bought": [], "reward": []}
            for i in same:
                for k in use:
                    use[k] += self.item_use[i][k]
            a = it["attrs"]
            weight = f"{int(a['weight']) / 100:g} oz" if a.get("weight", "").isdigit() else ""
            best_sell = max((p for _n, p in use["bought"]), default=0)
            box = self.infobox(it["name"], [
                ("Attack", a.get("attack")), ("Defence", a.get("defense")), ("Extra defence", a.get("extradef")),
                ("Armour", a.get("armor")), ("Range", a.get("range")), ("Slot", a.get("slottype", "").replace("-", " ")),
                ("Weapon", a.get("weapontype")), ("Weight", weight), ("Used by", self.item_users(it)),
                ("NPCs pay", f"{best_sell:,} gold" if best_sell else "")],
                f'<img class="portrait" src="wiki/img/i{iid}.png" alt="">' if iid in ICONS else "")
            desc = self.scrub(a.get("description", ""))
            dropped = [[self.link_monster(n), f"1-{c}" if c > 1 else "1", chance_text(ch)] for n, ch, c in sorted(use["dropped"], key=lambda x: -x[1])]
            sold = [[self.link_npc(n), f"{p:,} gold"] for n, p in sorted(use["sold"], key=lambda x: x[1])]
            bought = [[self.link_npc(n), f"{p:,} gold"] for n, p in sorted(use["bought"], key=lambda x: -x[1])]
            reward = [[self.link_quest(q), str(c)] for q, c in use["reward"]]
            body = (box + f"<p><b>{e(it['name'])}</b>" + (f": {e(desc)}" if desc else ".") + "</p>"
                    + "<h2>Dropped by</h2>" + self.table(["Monster", "Amount", "Chance"], dropped)
                    + "<h2>Sold by</h2>" + self.table(["NPC", "Price"], sold)
                    + "<h2>Bought by</h2>" + self.table(["NPC", "Pays"], bought)
                    + ("<h2>Reward from</h2>" + self.table(["Quest", "Amount"], reward) if reward else ""))
            rec = {"name": it["name"], "description": desc, "attack": a.get("attack"), "defense": a.get("defense"),
                   "armor": a.get("armor"), "weight_oz": weight, "used_by": self.item_users(it),
                   "dropped_by": [{"monster": n, "chance_percent": ch / 1000} for n, ch, _c in use["dropped"]],
                   "sold_by": [{"npc": n, "price": p, **({"only_for": MANOR_ONLY} if n in MANOR_NPCS else {})} for n, p in use["sold"]],
                   "bought_by": [{"npc": n, "pays": p} for n, p in use["bought"]],
                   "reward_from": [self.quests[q]["name"] for q, _c in use["reward"]]}
            self.add(self.ifile(iid), it["name"], body, "Item", rec, desc)
            rows.append([self.item_icon(iid) + self.link_item(iid), e(a.get("weapontype") or a.get("slottype") or ""),
                         f"{best_sell:,}" if best_sell else ""])
        self.add("items.html", "Items", "<p>Every item that monsters drop, NPCs sell or buy, or quests give.</p>"
                 + self.table(["Item", "Kind", "NPCs pay (gold)"], rows), "List")

    def build_npcs(self):
        rows = []
        for name in sorted(self.npcs):
            n = self.npcs[name]
            place = (self.link_place(n["place"]) if n["place"] else
                     "just outside " + self.link_place(n["near"]) if n.get("near") else "the open country")
            if n["level"] != "surface":
                place += f" ({n['level']})"
            gives = [q for q in self.quests.values() if q.get("giver") == name]
            greet = self.scrub(re.sub(r"[{}]", "", n["greet"]).replace("|PLAYERNAME|", "climber"))
            gone = {h.lower() for h, _w in self.hidden["items"]}     # hidden items stay off the shop tables too
            shop = [s for s in n["shop"] if str(s.get("itemName") or self.items.get(s.get("clientId"), {}).get("name") or "").lower() not in gone]
            sells = [[self.item_icon(s["clientId"]) + self.link_item(s["clientId"], s.get("itemName")), f"{s['buy']:,} gold"]
                     for s in shop if num(s.get("buy")) > 0 and isinstance(s.get("clientId"), int)]
            buys = [[self.item_icon(s["clientId"]) + self.link_item(s["clientId"], s.get("itemName")), f"{s['sell']:,} gold"]
                    for s in shop if num(s.get("sell")) > 0 and isinstance(s.get("clientId"), int)]
            box = self.infobox(name, [("Job", e(n["description"])), ("Where", place), ("Floor", "1")], self.creature_img(n["outfit"]))
            body = (box + f"<p><b>{e(name)}</b> is {e(n['description'] or 'a resident')} {'' if place.startswith('just outside') else 'in '}{place}.</p>"
                    + (f'<blockquote>"{e(greet)}"</blockquote>' if greet else "")
                    + (f"<p>{e(self.scrub(n['job'].replace('{', '').replace('}', '')))}</p>" if self.scrub(n["job"]) else "")
                    + ("<h2>Quests</h2><ul>" + "".join(f"<li>{self.link_quest(q['id'])}</li>" for q in gives) + "</ul>" if gives else "")
                    + ("<h2>Sells</h2>" + self.table(["Item", "Price"], sells) if sells else "")
                    + ("<h2>Buys</h2>" + self.table(["Item", "Pays"], buys) if buys else ""))
            rec = {"name": name, "job": n["description"], **({"only_for": MANOR_ONLY} if name in MANOR_NPCS else {}),
                   "where": self.place_by_id.get(n["place"] or n.get("near"), {}).get("title", "open country")
                   + (" (just outside)" if not n["place"] and n.get("near") else ""),
                   "greeting": greet, "quests": [q["name"] for q in gives],
                   "sells": [{"item": s.get("itemName"), "price": s["buy"]} for s in shop if num(s.get("buy")) > 0],
                   "buys": [{"item": s.get("itemName"), "pays": s["sell"]} for s in shop if num(s.get("sell")) > 0]}
            self.add(f"npc-{slug(name)}.html", name, body, "NPC", rec, n["description"])
            rows.append([self.link_npc(name), e(n["description"]), place, "yes" if n["shop"] else ""])
        self.add("npcs.html", "NPCs", self.table(["Name", "Job", "Where", "Shop"], rows), "List")

    def build_quests(self):
        rows = []
        for qid, q in self.quests.items():
            r = q.get("reward") if isinstance(q.get("reward"), dict) else {}
            rew = []
            if num(r.get("exp")):
                rew.append(f"{r['exp']:,} experience")
            if q.get("kind") == "chapter" and q.get("chapter") == max((x.get("chapter", 0) for x in self.quests.values()), default=0):
                rew.append('the choice of a Floor 1 perk (see <a href="wiki/mech-style.html">floor perks</a>)')
            if num(r.get("gold")):
                rew.append(f"{r['gold']:,} gold")
            if isinstance(r.get("title"), str):
                rew.append(f'the title "{e(r["title"])}"')
            if r.get("temper"):
                rew.append("your weapon tempered one tier stronger")
            if r.get("gear"):
                rew.append("a piece of Spirebound gear")
            if isinstance(r.get("addonName"), str):
                rew.append(f"the {e(re.sub(r'^the ', '', r['addonName']))} outfit addon")
            keep = KEEPS.get(qid)   # rewards worth keeping (tools/floor1_rewards.py): one thing to keep per quest
            if keep:
                rew.append(keep_text(keep))
            for it in L.array(r.get("items")):
                if isinstance(it, list) and it and isinstance(it[0], int) and it[0] in self.item_use:
                    rew.append(f"{it[1] if len(it) > 1 else 1}x {self.link_item(it[0])}")
            req = []
            if num(q.get("minLevel")):
                req.append(f"level {q['minLevel']}")
            if isinstance(q.get("requires"), str):
                req.append(f"finish {self.link_quest(q['requires'])} first")
            if q.get("requiresWeapon"):
                req.append("a Spirebound weapon below tier 2")
            count = num(q.get("count"), 1)
            if isinstance(q.get("steps"), list) and q["steps"]:
                middle = [re.sub(r"%d of (\d+)", r"\1 in all", s) for s in q["steps"] if isinstance(s, str)]
            else:
                step = q.get("step") if isinstance(q.get("step"), str) else ""
                middle = [step.replace("%d of %d", f"0 of {count}").replace("(%d of %d)", "")]
            steps = [s for s in [f"Talk to {self.link_npc(q['giver'])} and accept: <i>{e(self.scrub(q.get('offer', '')))}</i>" if q.get("giver") else ""]
                     + [e(self.scrub(s)) for s in middle] + [e(self.scrub(q.get("report", "")))] if s]
            target = (f"<p><b>Target:</b> {count} x {self.link_monster(q['target'])}</p>"
                      if isinstance(q.get("target"), str) and q.get("kind") != "chapter" else "")
            box = self.infobox(q["name"], [("Floor", f'<a href="wiki/floor-1.html">Floor {q.get("floor", 1)}</a>'),
                                           ("Given by", self.link_npc(q.get("giver", "")) if q.get("giver") else ""),
                                           ("Kind", QUEST_KIND.get(q.get("kind")) or ("Side quest" if q.get("side") else "Quest"))])
            body = (box + "<h2>Requirements</h2>" + ("<ul>" + "".join(f"<li>{x}</li>" for x in req) + "</ul>" if req else "<p>None.</p>")
                    + target + "<h2>Steps</h2><ol>" + "".join(f"<li>{s}</li>" for s in steps) + "</ol>"
                    + "<h2>Rewards</h2>" + ("<ul>" + "".join(f"<li>{x}</li>" for x in rew) + "</ul>" if rew else "<p>None listed.</p>"))
            rec = {"name": q["name"], "giver": q.get("giver"), "floor": q.get("floor", 1), "requirements": [re.sub("<[^>]+>", "", x) for x in req],
                   "target": q.get("target"), "count": count, "steps": [re.sub("<[^>]+>", "", html.unescape(s)) for s in steps],
                   "rewards": [re.sub("<[^>]+>", "", html.unescape(x)) for x in rew]}
            self.add(f"quest-{slug(q['name'])}.html", q["name"], body, "Quest", rec, f"{q.get('giver', '')} {q.get('target', '')}")
            rows.append([self.link_quest(qid), self.link_npc(q.get("giver", "")) if q.get("giver") else "",
                         f"{q['minLevel']}+" if num(q.get("minLevel")) else ""])
        self.add("quests.html", "Quests", "<p>Every quest shows its next step in the client's quest log too. "
                 "Floor 1's story is <b>The First Climb</b>, eight chapters from Archivist Maren at the Monument.</p>"
                 + self.table(["Quest", "Given by", "Level"], rows), "List")

    def spell_unlock(self, s, voc):
        if s.get("style") == 1:
            return "Mastery 10 of your class"
        if s.get("style") == 2:
            return f"Mastery 10 on the {str(s.get('path', '')).replace('_', ' ').title()} path"
        if s.get("style") == 3:
            return f"Mastery 10 in the {str(s.get('final', '')).replace('_', ' ').title()} style"
        if s.get("lostArt"):
            return "taught by a story quest"
        lv = s.get("level")
        if isinstance(lv, dict):
            lv = lv.get(voc)
        return f"level {lv}" if lv is not None else ""

    def ranks_note(self, voc):
        """SP2: how spells grow by being cast, with the game's own numbers (lib/spirebound/spell_ranks.lua)."""
        casts = lua_table("spell_ranks.lua", "\tCASTS =")
        bonus = lua_table("spell_ranks.lua", "BONUS =")
        ward_casts = lua_table("spell_ranks.lua", "WARD_CASTS =")
        ward_cost = lua_table("spell_ranks.lua", "WARD_COST =")
        c, b, wc, wk = L.array(casts), L.array(bonus), L.array(ward_casts), L.array(ward_cost)
        out = ("<h2>Ranks</h2><p>A few spells grow the more you fight with them. A cast counts when it does its job in a real fight: an "
               "attack that hurts a monster worth experience, a heal that gives back health a monster took. Nothing counts in "
               "a safe zone, on other players or on summons, and a rank adds nothing to damage against players. "
               "Each path has three signature spells: after "
               f"{num(c[0]):,} casts one reaches rank 2 ({num(b[1]) * 100:g}% stronger, with a bigger look), after {num(c[1]):,} "
               f"casts rank 3 ({num(b[2]) * 100:g}% stronger, bigger again). The spell list in the game shows each one's count, "
               "and the next spell you will learn, greyed out with its level.</p>")
        if voc in (1, 2):
            out += (f"<p>Your mana shield grows too (a cast counts once the shield has taken a monster's hit): after {num(wc[0])} casts each point of damage it takes costs {num(wk[1]):g} mana "
                    f"instead of 1, after {num(wc[1])} casts {num(wk[2]):g}. It warns you when a quarter of your mana is left.</p>")
        return out

    def build_spells(self):
        index = []
        for voc in VOC_ORDER:
            vname = VOC[voc]
            rows, recs = [], []
            mine = [s for s in self.spells if s.get("voc") == "all" or (isinstance(s.get("voc"), list) and voc in s["voc"])]

            def order(s):
                lv = s.get("level")
                lv = lv.get(voc, 999) if isinstance(lv, dict) else num(lv, 999)
                return (num(s.get("style"), 0), lv)
            for s in sorted(mine, key=order):
                el = ELEMENT.get(str(s.get("element", "")).replace("COMBAT_", "").replace("DAMAGE", ""), "")
                many = [ELEMENT.get(str(x).replace("COMBAT_", "").replace("DAMAGE", ""), "") for x in L.array(s.get("elements"))]
                if many:                    # SP3: a spell of several elements deals an equal share in each
                    el = ", ".join(many[:-1]) + " and " + many[-1]
                kind = SPELL_KIND.get(s.get("kind"), str(s.get("kind", "")).replace("_", " ").capitalize())
                unlock = self.spell_unlock(s, voc)
                later = []                  # SP2: what a spell learns, becomes or grows into
                for g in (s.get("gains") or []):
                    if isinstance(g, dict):
                        later.append(f"At level {num(g.get('level'))} it learns <b>{e(str(g.get('name', '')))}</b>: {e(str(g.get('text', '')))}.")
                if s.get("untilLevel") and s.get("becomes"):
                    later.append(f"At level {num(s.get('untilLevel'))} it becomes {e(str(s.get('becomes')))}.")
                if s.get("kind") == "taunt" and s.get("hold"):   # Challenge (exeta res), the Vanguard's challenge
                    later.append(f"Every monster {'next to you' if s.get('radius') == 1 else 'within ' + num(s.get('radius')) + ' tiles'} walks to you and attacks only you for "
                                 f"{num(s.get('hold'))} s; cast it again before that ends to keep them. It never touches players or companions.")
                if s.get("kind") == "banner" and s.get("radius") and s.get("pct"):   # Q193: a team buff only, it calls no monster
                    later.append(f"Plants a war banner for {num(s.get('duration'))} s: you and your party take {num(s.get('pct'))}% less damage "
                                 f"while you stand within {num(s.get('radius'))} tiles of it. It calls no monsters.")
                if s.get("ranks") is True:
                    later.append("Grows by being cast (see ranks below).")
                elif s.get("ranks") == "ward":
                    later.append("Its shield grows by being cast (see ranks below).")
                rows.append([f'<span id="{slug(s["name"])}"></span><b>{e(s["name"])}</b>', f"<code>{e(s.get('words', ''))}</code>",
                             e(unlock), str(num(s.get("mana")) or ""), f"{num(s.get('cd')):g} s" if num(s.get("cd")) else "",
                             e(kind + (f" ({el})" if el else "")), " ".join(later)])
                recs.append({"name": s["name"], "words": s.get("words"), "unlock": unlock, "mana": s.get("mana"),
                             "cooldown_seconds": s.get("cd"), "effect": kind, "element": el})
            body = (f"<p>Spells the <b>{vname}</b> learns. Spells unlock by themselves at their level: no trainer and no gold. "
                    "Abilities marked with Mastery are learned through the class's weapon mastery, not by level alone.</p>"
                    + self.table(["Spell", "Words", "Unlock", "Mana", "Cooldown", "Effect", "Later"], rows)
                    + self.ranks_note(voc))
            self.add(f"spells-{slug(vname)}.html", f"{vname} spells", body, "Spells",
                     {"vocation": vname, "spells": recs}, " ".join(r["name"] for r in recs))
            index.append(f'<li><a href="wiki/spells-{slug(vname)}.html">{vname} spells</a> ({len(rows)})</li>')
        self.add("spells.html", "Spells", "<ul>" + "".join(index) + "</ul>", "List")

    def build_places(self):
        for p in self.places:
            if p["kind"] == "town":
                npcs = sorted(n for n, v in self.npcs.items() if v["place"] == p["id"])
                houses = [h for h in self.houses if h["town"] == p["title"]]
                body = (f"<p><b>{e(p['title'])}</b> is a town on Floor 1. Towns are <b>safe zones</b>: nobody can attack anyone "
                        'inside (see <a href="wiki/mech-pvp.html">PvP</a>).</p>'
                        + "<h2>People</h2>" + ("<ul>" + "".join(f"<li>{self.link_npc(n)} ({e(self.npcs[n]['description'])})</li>" for n in npcs) + "</ul>")
                        + f'<h2>Houses</h2><p>{len(houses)} houses. See <a href="wiki/houses.html">Houses</a>.</p>')
                self.add(f"area-{slug(p['id'])}.html", p["title"], body, "Town",
                         {"name": p["title"], "floor": 1, "npcs": npcs, "houses": len(houses)})
                continue
            if p["kind"] == "special":
                here = collections.Counter()
                for name, m in self.monsters.items():
                    for (pid, z), n in m["where"].items():
                        if pid == p["id"]:
                            here[name] += n
                body = (f"<p>{e(p['note'])}</p><h2>Monsters</h2>"
                        + self.table(["Monster", "Spawn points"], [[self.link_monster(n), str(c)] for n, c in here.most_common()]))
                self.add(f"area-{slug(p['id'])}.html", p["title"], body, "Area",
                         {"name": p["title"], "floor": 1, "about": p["note"], "monsters": dict(here)})
                continue
            mons = collections.defaultdict(collections.Counter)
            for name, m in self.monsters.items():
                for (pid, z), n in m["where"].items():
                    if pid == p["id"]:
                        mons[z][name] += n
            lo, hi = p["levels"]
            kind = CAMP_TYPE.get(p["type"], p["type"])
            if p.get("cls"):
                kind += f" (made for the {p['cls']})"
            sections = ""
            for z in sorted(mons, key=lambda z: (z != SURFACE, z < SURFACE, abs(z - SURFACE))):
                head = self.where_label(p["id"], z)
                sections += f"<h3>{e(head[0].upper() + head[1:])}</h3>" + self.table(["Monster", "Spawn points"], [[self.link_monster(n), str(c)] for n, c in mons[z].most_common()])
            box = self.infobox(p["title"], [("Floor", '<a href="wiki/floor-1.html">Floor 1</a>'), ("Levels", f"{lo}-{hi}"),
                                            ("Ground", e(kind)), ("Good for", e(P.ROLE_TEXT.get(p.get("role"), ""))),
                                            ("PvP zone", e({"guarded": "Guarded (town guards protect you)", "open": "Open"}.get(p.get("zone"), "Contested" if p["id"].startswith("apex") else p.get("zone", ""))))])
            body = box + f"<p>{e(self.scrub(p.get('note', '')))}</p><h2>Monsters</h2>" + (sections or "<p><i>None listed.</i></p>")
            rec = {"name": p["title"], "floor": 1, "levels": f"{lo}-{hi}", "ground_type": kind, "good_for": P.ROLE_TEXT.get(p.get("role"), ""),
                   "note": self.scrub(p.get("note", "")), "monsters": {self.where_label(p["id"], lv): dict(c) for lv, c in mons.items()}}
            self.add(f"area-{slug(p['id'])}.html", p["title"], body, "Area", rec, " ".join(n for c in mons.values() for n in c))
        # houses
        hrows = [[e(h["name"]), e(h["town"]), str(h["size"]), str(h["beds"]), f"{h['garden']} planters" if h.get("garden") else "-",
                  f"{h['rent']:,}"] for h in self.houses]
        furnished = ("<p>The estates, the manors" + (", the guest houses and Floor 2's mansions" if 2 in self.released else " and the guest houses")
                     + " come furnished with the Spire's own "
                     "house set. Each has a fieldstone hearth, and smoke curls up from its chimney on the roof above, so you "
                     "can pick out the furnished houses from the street.</p>") if _chimney_ready() else ""
        pieces = house_set_pieces()
        if furnished and pieces:
            furnished += ("<h2>The Spire's house set</h2><p>The furnished houses are dressed with pieces of their own, made "
                          "for the Spire and found nowhere else. Look at one in the game to read it.</p>"
                          + self.table(["", "Piece", "What it is"], [
                              [f'<img class="icon" src="wiki/img/h{p["item"]}.png" alt="" loading="lazy">' if p["item"] in HOUSE_PICS else "",
                               f"<b>{e(p['name'][:1].upper() + p['name'][1:])}</b>", e(p["text"])] for p in pieces]))
        self.add("houses.html", "Houses", "<p>Houses you can own on the open floors. Rent is in gold. "
                 "Houses do things: see the house ladder in the game's guide. Not every house has a garden: the estates, the "
                 "grand gold mansions and Spire Manor do (<code>!garden</code>).</p>" + furnished
                 + self.table(["House", "Town", "Size (tiles)", "Beds", "Garden", "Rent"], hrows),
                 "List", {"houses": self.houses})

    def build_floors(self):
        grounds = sorted([p for p in self.places if p["kind"] == "ground"], key=lambda p: p["levels"])
        bosses = {m["boss"]["kind"]: n for n, m in self.monsters.items() if m["boss"]}
        g_rows = [[self.link_place(p["id"]), f"{p['levels'][0]}-{p['levels'][1]}", e(CAMP_TYPE.get(p["type"], p["type"]))] for p in grounds]
        names = lua_table("floors.lua", "Floors = ")
        fnames = names.get("names", {}) if isinstance(names, dict) else {}
        body = ("<p><b>Hearthgate Plains</b> is the first floor of the Spire, open from the start. Two towns, "
                f"{self.link_place('hearthgate')} and {self.link_place('millcross')}, and hunting grounds for levels 1 to about 35.</p>"
                "<h2>Bosses</h2><ul>"
                + (f"<li>Field boss: {self.link_monster(bosses['field'])}, guarding the pass</li>" if "field" in bosses else "")
                + (f"<li>Floor boss: {self.link_monster(bosses['floor'])}, at the top of the labyrinth</li>" if "floor" in bosses else "")
                + '</ul><p>How the next floor opens: <a href="wiki/mech-floor-unlocks.html">floor unlocks</a>.</p>'
                + "<h2>Hunting grounds</h2>" + self.table(["Ground", "Levels", "Type"], g_rows))
        self.add("floor-1.html", f"Floor 1: {fnames.get(1, 'Hearthgate Plains')}", body, "Floor",
                 {"floor": 1, "name": fnames.get(1), "open": True, "grounds": [p["title"] for p in grounds],
                  "field_boss": bosses.get("field"), "floor_boss": bosses.get("floor")})
        rows = [[f'<a href="wiki/floor-1.html">1</a>', e(fnames.get(1, "")), "1-35", "Open"]]
        for n in sorted(FLOORS):
            if n not in self.released:       # a floor this copy does not show is not named at all (Jay, 2026-12-23)
                continue
            f = FLOORS[n]
            rows.append([str(n), e(f["name"]), f"{f['band'][0]}-{f['band'][1]}", "Open"])
        self.add("floors.html", "The floors", "<p>The Spire has ten floors. Floor 1 is open from the start; every other floor "
                 "opens for the whole server the first time someone kills the floor boss below it. Level bands are hunting targets, not doors.</p>"
                 + self.table(["Floor", "Name", "Levels", "State"], rows) + self.climb(), "List",
                 {"floors": [{"floor": 1, "name": fnames.get(1), "open": True}] +
                  [{"floor": n, "name": FLOORS[n]["name"], "levels": list(FLOORS[n]["band"]), "open": True}
                   for n in sorted(FLOORS) if n in self.released]})

    def climb(self) -> str:
        """The plain line for the floors this copy does not show (no names, no numbers beyond the open ones)."""
        if all(n in self.released for n in FLOORS):
            return ""
        return ('<p class="wiki-climb"><b>Climb to see more.</b> A floor appears on the wiki once a character on your '
                "account has reached it.</p>")

    def locked_floor_phrase(self, text: str):
        """The first phrase that ties something to a floor this copy does not show: "Floor 2's town", "a Floor 2 hunting
        ground", "(floor 2)". A bare floor number ("Stand on Floor 2", "Floor 2 opens when ...") is not one: the game
        says those on Floor 1 itself."""
        for m in re.finditer(r"\bfloor (\d+)(?:'s\b|\)| (?:hunting ground|town|monster|boss|quest|item|map|ground|mansion|house)s?\b)",
                             text or "", re.I):
            if int(m.group(1)) not in self.released:
                return m.group(0)
        return None

    def locked_words(self) -> set:
        """Every name this copy must never show: the floors it does not show (their names and towns) and everything on
        them (the monsters, people, quests and spells left out as 'unreleased')."""
        # (things on no floor at all, "Floor 0": scripted visitors such as the Warden-Mage, stay as the public copy has them)
        words = {n for n, why in self.hidden["unreleased"] if "Floor 0 " not in why}
        for n, f in FLOORS.items():
            if n not in self.released:
                words |= {f["name"], f["town"]}
        return {x for x in words if len(x) > 3}

    def build_mechanics(self):
        d = lambda pat, default=None: lua_num("difficulty.lua", pat, default)  # noqa: E731
        xp = lua_table("difficulty.lua", "Difficulty.xpBonus = ") or {}
        loot = lua_table("difficulty.lua", "Difficulty.lootBonus = ") or {}
        loss = lua_table("difficulty.lua", "Difficulty.deathXpLossMultiplier = ") or {}
        free = d(r"FREE_DEATH_LEVEL\s*=\s*(\d+)", 30)
        pct = lambda v: f"+{round(num(v) * 100)}%" if num(v) else "none"  # noqa: E731
        modes = [["Normal", pct(xp.get(1)), pct(loot.get(1)), f"normal (nothing lost below level {free})", "No"],
                 ["Hardcore", pct(xp.get(2)), pct(loot.get(2)), f"{loss.get(2, 1.5):g} times the normal loss", "No"],
                 ["Death Game", pct(xp.get(3)), pct(loot.get(3)), "the character is gone for good", "Yes"]]
        self.add("mech-difficulty.html", "Difficulty modes",
                 "<p>You pick a difficulty when you make a character. Harder modes give more experience and loot, and punish death harder. "
                 "You can pick any mode at the start, and later only ever move <b>down</b> (Death Game to Hardcore to Normal), never up.</p>"
                 + self.table(["Mode", "Extra experience", "Extra loot", "When you die", "Dying deletes the character"], modes),
                 "Mechanic", {"modes": [dict(zip(["mode", "extra_experience", "extra_loot", "death", "deletes_character"], r)) for r in modes],
                              "move_down_only": True,   # "changing" says it in words: the AI helper read the flag backwards
                              "changing": "You may step down to a milder mode (Death Game to Hardcore, Hardcore to Normal) in town at any time; it costs the extra experience the harder mode gave you. You can never move up to a harder mode."}, "Normal Hardcore Death Game")
        dg_share = round(num(lua_num("deathgame.lua", r"at least (\d+)% of max health", 15)))
        dg_window = round(num(lua_num("deathgame.lua", r"in the last (\d+) s", 60)))
        bl = blessing_numbers()
        self.add("mech-death.html", "Death",
                 f"<p>When you die you lose some experience and may drop items, like in classic Tibia.</p><ul>"
                 f"<li><b>Normal</b> characters below <b>level {free}</b> lose nothing when they die.</li>"
                 f"<li><b>Hardcore</b> characters lose {loss.get(2, 1.5):g} times the normal amount.</li>"
                 "<li><b>Death Game</b> characters are deleted when they die. Their names go on the Memorial "
                 "(<code>!memorial</code>). Only a fair death counts: if another player (not your party, guild or IP) did "
                 f"{dg_share}% of your health in damage in the last {dg_window} seconds, or dragged the monster onto you, "
                 "you are not deleted.</li></ul>"
                 + blessings_html(free, bl) +
                 '<p>See <a href="wiki/mech-difficulty.html">difficulty modes</a>.</p>', "Mechanic",
                 {"in_words": [   # AI5: the bare numbers made the AI helper say that every character is deleted when it dies
                     f"A Normal character below level {free} loses nothing when it dies: no experience, no skills, no items.",
                     f"A Normal character of level {free} or higher loses some experience and skill progress when it dies, and without "
                     "blessings may drop items. The character is kept.",
                     f"A Hardcore character loses {loss.get(2, 1.5):g} times as much, at any level, and may drop items; blessings take away at "
                     "most half of the loss. The character is kept.",
                     "Only Death Game characters are deleted. Death Game characters are deleted when the Spire kills them; a death "
                     "that another player caused does not delete them.",
                     f"Blessings, bought with !bless, make the loss smaller. Normal characters have them free below level {free}."],
                  "free_death_below_level": free, "hardcore_loss_multiplier": loss.get(2),
                  "deleted_when_it_dies": {"Normal": "no", "Hardcore": "no", "Death Game": "yes"}, "blessings": bl}, "die lose dying penalty")
        self.build_beginner(free)
        pv = lambda pat, default=None: lua_num("pvp.lua", pat, default)  # noqa: E731
        newbie = pv(r"NEWBIE_LEVEL\s*=\s*(\d+)", 50)
        new_time = pv(r"NEW_PLAY_TIME\s*=\s*([\d *]+)", 7200)
        rng = pv(r"LEVEL_RANGE\s*=\s*([\d.]+)", 0.7)
        red = [pv(r"RED_DAY\s*=\s*(\d+)"), pv(r"RED_WEEK\s*=\s*(\d+)"), pv(r"RED_MONTH\s*=\s*(\d+)")]
        black = [pv(r"BLACK_DAY\s*=\s*(\d+)"), pv(r"BLACK_WEEK\s*=\s*(\d+)")]
        bm = read(DATA / "scripts" / "spirebound" / "blood_marks.lua")
        def bnum(k):     # "30 * 60" or "15": a whole number, multiplied out
            m = re.search(r"\b%s\s*=\s*(\d+(?:\s*\*\s*\d+)*)\s*," % k, bm)
            if not m:
                raise ValueError(f"blood_marks.lua: {k} moved")
            out = 1
            for x in m.group(1).split("*"):
                out *= int(x)
            return out
        wares = re.findall(r'\{ key = "\w+", name = "([^"]+)", cost = (\d+)', bm)
        blood = ("<h2>Blood Marks</h2><p>Each floor's apex spawn is <b>Contested</b> ground (the Deadzones keep its rules). A kill "
                 "there gives no skull, and each fighter with a real share of the kill earns one <b>Blood Mark</b>. The victim drops "
                 f"more: each loose thing in their backpack has a {bnum('DROP_CHANCE')}% chance to fall into the corpse, on top of the "
                 "usual loss; Spirebound pieces, named keepsakes and Last Blow Shards stay with them.</p>"
                 "<p>No mark for killing a guildmate, a party member, someone you partied with today, someone on your own connection, "
                 f"someone more than {bnum('LEVEL_GAP')} levels below you, or the same climber again within "
                 f"{bnum('REPEAT') // 60} minutes. Marks belong to the character and cannot be traded.</p>"
                 f"<p>Spend them at {self.link_npc('Bounty Warden Cass')} in Hearthgate (say <i>marks</i>, <i>wares</i>, then "
                 "<i>buy</i> and the ware):</p>"
                 + self.table(["Ware", "Blood Marks"], [[e(nm), c] for nm, c in wares]))
        self.add("mech-pvp.html", "PvP, cursors and safe zones",
                 "<p>Players can fight each other outside towns, with protections for weaker and newer players.</p>"
                 "<h2>Safe zones</h2><p>Towns, depots and houses are safe: nobody can attack anyone there. <b>Boss rooms</b> are free of "
                 "player fights too: nobody can hurt another player in one, by any means, though you can still heal each other. "
                 "Everywhere else PvP is possible.</p>"
                 "<h2>Who is protected</h2><ul>"
                 f"<li>Below <b>level {newbie}</b> you cannot attack or be attacked.</li>"
                 f"<li>A new character's first <b>{round(num(new_time) / 3600)} hours</b> of play are protected at any level.</li>"
                 f"<li>You cannot start a fight with someone below <b>{round(num(rng) * 100)}%</b> of your level, except in Contested zones.</li></ul>"
                 "<h2>Cursors</h2><p>Every player has a coloured cursor: <b>green</b> for peaceful players, <b>orange</b> for someone who attacked "
                 "another player recently, and <b>red</b> for a murderer. Murderers get no service from town NPCs.</p>"
                 f"<p>Unjust kills turn you red at {red[0]} in a day, {red[1]} in a week or {red[2]} in a month, and black at {black[0]} in a day or {black[1]} in a week.</p>"
                 + blood,
                 "Mechanic", {"safe_zones": "towns, depots and houses", "no_pvp": "boss rooms", "no_pvp_below_level": newbie,
                              "new_character_protection_hours": round(num(new_time) / 3600), "level_range_percent": round(num(rng) * 100),
                              "red_after_unjust_kills": {"day": red[0], "week": red[1], "month": red[2]},
                              "black_after_unjust_kills": {"day": black[0], "week": black[1]}}, "cursor skull green orange red")
        cb_xp = lua_num("cavebot.lua", r"XP\s*=\s*([\d.]+)", 0.45)
        cb_loot = lua_num("cavebot.lua", r"LOOT\s*=\s*([\d.]+)", 0.5)
        cb_linger = lua_num("cavebot.lua", r"LINGER\s*=\s*([\d *]+)", 600)
        self.add("mech-cavebot.html", "The cavebot",
                 "<p>Spirebound's client has a built-in cavebot (it walks and hunts for you). Using it is allowed, but it costs you:</p><ul>"
                 f"<li>You get <b>{round(num(cb_xp) * 100)}%</b> of the normal experience and <b>{round(num(cb_loot) * 100)}%</b> of the normal loot.</li>"
                 "<li>No secrets, rare rewards or boss rooms while it is on.</li>"
                 f"<li>The penalty lasts <b>{round(num(cb_linger) / 60)} minutes</b> after you switch it off.</li></ul>"
                 "<p>Auto-targeting on its own costs nothing.</p>", "Mechanic",
                 {"in_words": [f"The cavebot walks and hunts for you, and that costs you: while it is on you get only {round(num(cb_xp) * 100)}% of the "
                               f"normal experience and {round(num(cb_loot) * 100)}% of the normal loot, and no secrets, rare rewards or boss rooms.",
                               f"The penalty lasts {round(num(cb_linger) / 60)} minutes more after you switch it off. Auto-targeting alone costs nothing."],
                  "experience_percent": round(num(cb_xp) * 100), "loot_percent": round(num(cb_loot) * 100),
                  "lingers_minutes": round(num(cb_linger) / 60)}, "bot botting")
        b = lambda pat, default=None: lua_num("bosses.lua", pat, default)  # noqa: E731
        cap = b(r"ROOM_CAP\s*=\s*(\d+)", 20)
        window = b(r"CREDIT_WINDOW\s*=\s*(\d+)", 90)
        lock = b(r"LOCKOUT\s*=\s*([\d *]+)", 72000)
        self.add("mech-floor-unlocks.html", "Floor unlocks",
                 "<p>The Spire is shared: floors open for <b>everyone</b>.</p><ol>"
                 "<li>Each floor has a <b>field boss</b> guarding the pass. Once anyone kills it, the labyrinth behind it stays open.</li>"
                 f"<li>At the top of the labyrinth waits the <b>floor boss</b>. Up to {cap} players fit in its room.</li>"
                 "<li>The first time anyone kills a floor boss, the next floor opens for the whole server with an announcement, "
                 "and the names of the fighters are carved on the Monument in Hearthgate.</li></ol>"
                 + self.first_fall_html() +
                 f"<p><b>Credit:</b> anyone who hit the boss (or healed someone who did) in the last {window} seconds. "
                 f"After the first kill the boss can be fought again from a portal, once per character every {round(num(lock) / 3600)} hours.</p>",
                 "Mechanic", {"in_words": [   # AI5: how the climb goes on, never what waits there
                     "A floor opens for every player on the server at once, the first time anyone defeats the floor boss below it. "
                     "Nobody unlocks a floor alone, and there is no level or price to pay.",
                     "So Floor 2 opens for everyone when the Axe-Lord of the Stair, Floor 1's boss, is defeated for the first time.",
                     "The way to him: defeat the Gate Hound, the field boss at the Pass, which opens the labyrinth; make the Stair Key "
                     "(the quest The Stair Key: help defeat the Gate Hound and the Stonehorn Ram, and finish Hunter Brannoch's Iron for "
                     "the Stair); then fight the Axe-Lord at the top of the labyrinth with a party."],
                  "room_cap": cap, "credit_window_seconds": window, "repeat_lockout_hours": round(num(lock) / 3600)},
                 "boss labyrinth monument")
        self.build_qualities()
        ladders = self.build_ladders()
        groups = collections.OrderedDict()
        for grp, f, t in [("Start here", "beginner-guide.html", "Beginner guide"), ("Your character", "mech-difficulty.html", "Difficulty modes"), ("Your character", "mech-death.html", "Death"),
                          ("Your character", "mech-weapon-qualities.html", "Weapon qualities"),
                          ("Fighting", "mech-pvp.html", "PvP, cursors and safe zones"), ("Fighting", "mech-cavebot.html", "The cavebot"),
                          ("The Spire", "mech-floor-unlocks.html", "Floor unlocks"),
                          ("The Spire", "mech-boss-mechanics.html", "Boss mechanics")] + ladders + wiki_systems.Pages(self).build_all():
            groups.setdefault(grp, []).append((f, t))
        self.add("mechanics.html", "Mechanics", "".join(
            f"<h2>{e(g)}</h2><ul>" + "".join(f'<li><a href="wiki/{f}">{e(t)}</a></li>' for f, t in sorted(items, key=lambda x: x[1])) + "</ul>"
            for g, items in groups.items()) + '<p>Every chat command: <a href="wiki/commands.html">player commands</a>.</p>', "List")

    def build_beginner(self, free):
        """The beginner guide (Jay, 2026-12-11: a tester "is going to be functioning solely off information from the
        wiki ... add a beginner guide to it as well"). The hunting ladder and the numbers are read from the game's
        files; the words around them are written here."""
        guide = (LIB / "hunting_guide.lua").read_text(encoding="utf-8")
        camps = re.findall(r'\{ id = "(\w+)", title = "([^"]+)", lo = (\d+), hi = (\d+), role = "[^"]*", zone = "[^"]*", '
                           r'kind = "([^"]+)", monsters = \{([^}]*)\}, where = "([^"]+)"', guide)
        rows = []
        for cid, title, lo, hi, kind, mons, where in camps:
            page = "area-" + cid.replace("_", "-") + ".html"
            name = f'<a href="wiki/{page}">{e(title)}</a>' if page in self.pages else e(title)
            rows.append([f"{lo}-{hi}", name, e(", ".join(re.findall(r'"([^"]+)"', mons))), e(kind[:1].upper() + kind[1:]),
                         e(where[:1].upper() + where[1:])])
        company = (LIB / "company.lua").read_text(encoding="utf-8")
        gate_party = (re.search(r"gate_party or (\d+)", company) or [0, "3"])[1]
        gate_level = (re.search(r"gate_level or (\d+)", company) or [0, "24"])[1]
        link = lambda f, t: f'<a href="wiki/{f}">{t}</a>' if f in self.pages else t  # noqa: E731
        body = (
            "<p>New to Spirebound? This page takes you from your first step to your first boss. Everything else on the "
            "wiki goes deeper; this is the order to do things in.</p>"
            "<h2>1. Your first ten minutes</h2><ol>"
            "<li><b>The Arrival Yard.</b> You wake in a walled yard in Hearthgate with no class yet. Follow the stone "
            "path. It teaches walking, fighting and looting, one step at a time.</li>"
            "<li><b>Registrar Maelis</b> stands at the end of the path. Say <code>hi</code> to her. She asks you to pick "
            f"a <b>path</b> (your class) and a {link('mech-difficulty.html', 'difficulty')}. You can move down a "
            "difficulty later, never up, so pick Normal if you are unsure.</li>"
            "<li><b>The Proving.</b> She sends you to a hall under the yard. Try your new spells on a few rats, then step "
            "into the big pink portal and fight Bramblejaw alone. When the ground under you smokes red, step off it. You "
            "cannot die here: if you lose, you are pulled out to try again.</li>"
            "<li><b>Hearthgate.</b> Winning sends you into town with a little gold and a letter. Read the letter "
            "(or say <code>!guide</code>) for your first steps.</li></ol>"
            "<h2>2. The four paths</h2>"
            + self.table(["Path", "Plays like", "Weapons", "What it is good at"], [
                [link("spells-vanguard.html", "Vanguard"), "Tibia's knight", "Sword, axe or club, with a shield", "Takes the hits at the front"],
                [link("spells-ranger.html", "Ranger"), "Tibia's paladin", "Bow, crossbow or thrown spears", "Damage from a distance, a little healing"],
                [link("spells-arcanist.html", "Arcanist"), "Tibia's sorcerer", "Wand", "Area damage and big spells"],
                [link("spells-mystic.html", "Mystic"), "Tibia's druid", "Rod", "Healing, support and nature damage"]])
            + "<p>Spells are never bought. You learn them by yourself as you level; say <code>!spells</code> to read "
            "your list, and say a spell's words to cast it. Every path gets a healing spell by level 4 (the Mystic at 2, the Vanguard at 3).</p>"
            "<h2>3. How to fight</h2><ul>"
            "<li><b>Attack</b> by clicking a monster's name in the Battle List (Ctrl+B opens it), or right-click the "
            "monster and choose Attack. Your weapon then strikes by itself, about every two seconds.</li>"
            f"<li><b>{link('spells.html', 'Spells')}</b> sit on the action bar at the bottom of the screen: click one or "
            "press its key, or say its words. Attack spells hit harder than your weapon and cost mana; a healing spell "
            "comes at level 4.</li>"
            "<li><b>Loot</b> by opening the body of what you killed.</li>"
            "<li><b>Talk to people</b> by saying <code>hi</code>, then one of the words they offer. Say <code>trade</code> "
            "to a shopkeeper to buy and sell.</li>"
            "<li><b>Gold:</b> every 100 gold coins you carry turn into one platinum coin by themselves (and 100 platinum into one crystal coin), so looting never stops at a bag full of gold; right-clicking a stack still changes it by hand.</li>"
            "<li><b>Arcanists and Mystics</b> live on mana: heal with your healing spell and carry mana potions, not "
            "health potions. Both learn a mana shield at level 7 (Mana Ward for the Arcanist, Mist Veil for the Mystic): cheap to cast, and damage takes your mana before your health.</li>"
            f"<li><b>Dying</b> costs a Normal character nothing below level {free}. See {link('mech-death.html', 'death')}.</li></ul>"
            "<h2>4. Where to hunt</h2>"
            "<p>Say <code>!hunt</code> at any time and the game tells you the best ground for your level and how to walk "
            "there. The first three grounds are guarded training grounds right outside the town gates. The gate of every "
            "ground is quiet; it gets harder the deeper you go.</p>"
            + self.table(["Levels", "Ground", "Monsters", "Who it suits", "How to get there"], rows)
            + f"<p>More about each ground: {link('floor-1.html', 'Floor 1')}.</p>"
            "<h2>5. What to do at each level</h2>"
            + self.table(["Level", "Do this"], [
                ["1-4", "Hunt in the Ratwarren, west of town. The first levels come fast."],
                ["4", "By now you have your healing spell. Archivist Maren at the Monument in the plaza starts the story of the "
                      "First Climb, a quest chain that runs the whole floor."],
                ["5", "Visit the shops along Hearthgate's north wall: Armorer Hesta, Weaponsmith Garrick, Alchemist Ivo "
                      "(potions) and Fletcher Tamsin (arrows). Banker Tolliver keeps your gold safe."],
                ["8", "New spells. Say <code>!spells</code>."],
                ["9", "Experience slows down from here (each kill gives less than half of what it did). That is normal. "
                      "Move to a harder ground."],
                ["10", "Captain Dorrow at the north gate gives every path its own class weapon, and paid jobs. Hunter "
                       "Brannoch in the Hunters' Hall and Miller Agna in Millcross have jobs too. Taskmaster Rhen gives "
                       f"{link('mech-tasks.html', 'hunting tasks')}."],
                ["10+", f"Make your class weapon stronger with Hearth Shards at Weaponsmith Garrick. See {link('mech-gear.html', 'gear')}."],
                ["20", "You can be promoted at the Ascendancy in Hearthgate, and you can buy a "
                       f"{link('mech-housing.html', 'house')}."],
                [f"{gate_level}", f"With {gate_party} or more players, face the Gate Hound at the Pass. Its fall opens the "
                                  f"labyrinth, and beyond it the floor boss. See {link('mech-floor-unlocks.html', 'floor unlocks')} "
                                  f"and {link('mech-parties.html', 'parties')}."]])
            + "<h2>6. Things worth knowing early</h2><ul>"
            "<li>Press <b>J</b> for your Journal: quests, tasks and every chat command with a click.</li>"
            f"<li>{link('commands.html', 'Commands')} you will use most: <code>!hunt</code>, <code>!spells</code>, "
            "<code>!guide</code>, <code>!upgrade</code>.</li>"
            f"<li>The world hides secrets off the roads. They are not on this wiki. {link('mech-finds.html', 'What you can find')}.</li>"
            f"<li>Playing with a friend is safer and faster; the best grounds need a group. {link('mech-parties.html', 'Parties')}.</li>"
            f"<li>Other players can only attack you under the rules on {link('mech-pvp.html', 'PvP, cursors and safe zones')}.</li></ul>")
        self.add("beginner-guide.html", "Beginner guide", body, "Guide",
                 {"first_steps": ["Arrival Yard: follow the stone path", "Registrar Maelis: pick a path and a difficulty",
                                  "The Proving: beat Bramblejaw alone (you cannot die there)", "Hearthgate: read the letter, say !guide"],
                  "hunting_ladder": [{"levels": f"{lo}-{hi}", "ground": t, "where": w} for _c, t, lo, hi, _k, _m, w in camps],
                  "free_death_below_level": free, "gate_hound": {"level": int(gate_level), "party": int(gate_party)}},
                 "beginner guide new player start first steps tutorial how to play getting started")

    def build_qualities(self):
        """QA5: each class weapon's four strengths and where each quality drops. The drop pace and the limit on bad
        luck stay off the wiki (spec 7), and so do the hidden beasts' names (they are only called "hidden beasts")."""
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_gear as g
        words = {q: (g.QUALITY_WORD[q] or "Average") for q in g.QUALITIES}
        voc = {g.VANGUARD: "Vanguard", g.RANGER: "Ranger", g.ARCANIST: "Arcanist", g.MYSTIC: "Mystic"}
        rows, recs = [], []
        for wid, name, fl, v, fam, src, _base, _awake in g.WEAPONS:
            if fl != 1:
                continue                                     # Floor 1 only, like the rest of the wiki
            power = {q: round((g.quality_power(1, 0, 0, False, q) - 1) * 100) for q in g.QUALITIES}
            atk = (g.MELEE_STATS.get(1) if fam in g.MELEE_FAMILIES else g.SPEAR_STATS.get(1) if fam == "spear" else None)
            cells = [f"+{power[q]}%" + (f" (attack {g.melee_attack(atk[0], 0, q)})" if atk else "") for q in g.QUALITIES]
            rows.append([e(name), voc[v], "rare" if src == "drop" else "class weapon"] + cells)
            recs.append({"weapon": name, "class": voc[v], "rare": src == "drop",
                         "damage_bonus_at_tier_0": {words[q]: power[q] for q in g.QUALITIES},
                         "attack_at_tier_0": {words[q]: g.melee_attack(atk[0], 0, q) for q in g.QUALITIES} if atk else None})
        tops = g.elite_tops()
        elites = ", ".join(self.link_monster(n) for n in sorted(tops))
        hard = sorted(n for n, k in g.quality_monsters().items() if k == "hard")
        easy = sorted(n for n, k in g.quality_monsters().items() if k == "easy")
        refine = {q: g.refine_cost(q) for q in g.QUALITIES}
        def cost(q):
            grade, n, gold = refine[q]
            return f"{n} {grade} Hearth Shards and {gold:,} gold"
        salv = "; ".join(f"{words[q]}: {n} {grade} Hearth Shard{'s' if n > 1 else ''}" for q, (grade, n) in g.SALVAGE.items())
        body = ("<p>Every Spirebound class weapon (the ones Captain Dorrow gives, and the rare named weapons) has one of four "
                "<b>qualities</b>. The quality is one word in front of the name and one number on the weapon's strength. "
                "Armour, shields and ordinary shop weapons have no quality.</p><ul>"
                f"<li><b>Poor</b>: {round((1 - g.QUALITY['poor']) * 100)}% weaker. Still better than any ordinary shop weapon.</li>"
                "<li><b>Average</b>: the weapon as it is. Captain Dorrow's weapon and every replacement are Average.</li>"
                f"<li><b>Fine</b>: {round((g.QUALITY['fine'] - 1) * 100)}% stronger.</li>"
                f"<li><b>Masterwork</b>: {round((g.QUALITY['masterwork'] - 1) * 100)}% stronger. Never made by any smith.</li></ul>"
                "<p>The quality never changes by itself: it stays through trades, the depot, death and restarts, like the tier. "
                "Tiers still matter more: Masterwork is worth about three tiers, so an Average weapon at tier 5 "
                "beats a Masterwork one at tier 2. A weapon that changes hands keeps its quality, but its familiarity starts again "
                "with the new owner.</p>"
                "<h2>Strength of each weapon at tier 0</h2>"
                + self.table(["Weapon", "Class", "Kind"] + [words[q] for q in g.QUALITIES], rows)
                + "<h2>Where each quality drops</h2><ul>"
                f"<li><b>Poor and Average</b>: the ordinary monsters of the hunting grounds from level {g.QUALITY_FROM_LEVEL} up: "
                + ", ".join(self.link_monster(n) for n in easy + hard) + ".</li>"
                f"<li><b>Fine</b>: the harder grounds and their caves: " + ", ".join(self.link_monster(n) for n in hard)
                + ". The rare named weapons always come Fine (or Masterwork).</li>"
                f"<li><b>Masterwork</b>: only the floor's dangerous creatures: the elites ({elites}), the "
                + self.link_monster("Gate Hound") + ", the " + self.link_monster("Axe-Lord of the Stair")
                + ", the hidden beasts and the Arbiter's one-of-a-kind monsters. Everyone who fought one has their own chance. "
                "An elite hunted far above its level gives none.</li></ul>"
                "<p>Half the weapons that drop are for your own class; the rest are for the other classes, and are worth trading "
                "or selling to another player.</p>"
                "<h2>At the Weaponsmith</h2><ul>"
                f"<li><b>Refine</b> (say <i>refine</i> to Weaponsmith Garrick, weapon in hand): Poor to Average for {cost('poor')}; "
                f"Average to Fine for {cost('average')}. It never fails, and the tier and familiarity stay. He cannot make Masterwork.</li>"
                f"<li><b>Salvage</b> (say <i>salvage</i>): break a weapon down for shards. {salv}. The tier is lost "
                "(retune it into another weapon first). For a Masterwork he asks twice.</li></ul>")
        self.add("mech-weapon-qualities.html", "Weapon qualities", body, "Mechanic",
                 {"qualities": {words[q]: g.QUALITY[q] for q in g.QUALITIES}, "weapons": recs,
                  "drops": {"poor_average": easy + hard, "fine": hard, "masterwork": sorted(tops) + list(g.MASTERWORK_BOSSES) + ["hidden beasts", "one-of-a-kind monsters"]},
                  "refine": {words[q]: {"grade": refine[q][0], "shards": refine[q][1], "gold": refine[q][2]} for q in g.QUALITIES if refine[q]},
                  "salvage": {words[q]: {"grade": gr, "shards": n} for q, (gr, n) in g.SALVAGE.items()}},
                 "quality poor average fine masterwork refine salvage weapon")

    def ladder_items(self) -> set:
        """The pieces the class ladders list on the floors this copy shows: their pictures are drawn even when the piece
        has no page of its own (Floor 2's class pieces stand on spare items that nothing sells or drops)."""
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_gear as g
        return {r["item"] for r in g.ladder_rows(rare={n for n, _ in self.hidden["monsters"]} | self.secret_words())
                if r["item"] and r["floor"] in self.released}

    def build_ladders(self):
        """AR3: each class's ladders, one table per kind: every rung on Floor 1 with its level and where it comes from
        (shops, monsters, the class's own quest pieces). Read from tools/gen_gear.py, the same rows as the game's
        "Next upgrade" window; hidden beasts are never named (gen_gear words them as "a hidden beast")."""
        sys.path.insert(0, str(ROOT / "tools"))
        import gen_gear as g
        voc = [(g.VANGUARD, "Vanguard"), (g.RANGER, "Ranger"), (g.ARCANIST, "Arcanist"), (g.MYSTIC, "Mystic")]
        kinds = ["sword", "axe", "club", "bow", "crossbow", "thrown", "arrow", "bolt", "wand", "rod",
                 "helmet", "body", "legs", "boots", "shield", "spellbook"]
        title = {"sword": "Swords", "axe": "Axes", "club": "Clubs", "bow": "Bows", "crossbow": "Crossbows", "thrown": "Thrown weapons",
                 "arrow": "Arrows", "bolt": "Bolts", "wand": "Wands", "rod": "Rods", "helmet": "Head", "body": "Body", "legs": "Legs",
                 "boots": "Feet", "shield": "Shields", "spellbook": "Spellbooks"}
        rung_word = {"starter": "Starter", "common": "Common", "uncommon": "Uncommon", "rare": "Rare", "quest": "Your class's own",
                     "named": "Rare named"}
        order = {"starter": 1, "common": 2, "quest": 3, "uncommon": 4, "named": 5, "rare": 6}
        rows_all = g.ladder_rows(rare={n for n, _ in self.hidden["monsters"]} | self.secret_words())
        index, out = [], []
        for v, vname in voc:
            mine = [r for r in rows_all if v in r["classes"] and r["floor"] in self.released]   # the floors this copy shows
            shown = sorted({r["floor"] for r in mine}) or [1]
            on = f"Floor {shown[0]}" if len(shown) == 1 else "Floors " + ", ".join(map(str, shown[:-1])) + f" and {shown[-1]}"
            body = [f"<p>Every {vname} weapon and armour piece on {on}, from the first shop piece to the rare drops, "
                    "kind by kind. Each step up the ladder is a little stronger and asks a little more of you: a higher level, "
                    "a harder ground, or a lucky drop. In the game, <code>!upgrade</code> (the Journal's Upgrade tab) shows the "
                    "best piece for your level in each kind and the next rung, with where it comes from.</p>"
                    '<p>Every weapon and armour piece also takes tiers and has a quality: see '
                    '<a href="wiki/mech-gear.html">gear</a> and <a href="wiki/mech-weapon-qualities.html">weapon qualities</a>.</p>']
            rec = {"class": vname, "kinds": {}}
            for k in kinds:
                for two in (False, True):
                    rs = [r for r in mine if r["kind"] == k and (r["hands"] == 2) == two]
                    if k not in ("sword", "axe", "club") and two:
                        continue
                    if k not in ("sword", "axe", "club"):
                        rs = [r for r in mine if r["kind"] == k]
                    if not rs:
                        continue
                    rs.sort(key=lambda r: (r["floor"], r["level"], order.get(r["rung"], 0), r["name"]))
                    head = ("Two-handed " + title[k].lower()) if two else title[k]
                    trs = []
                    for r in rs:
                        name = (self.item_icon(r["item"]) + self.link_item(r["item"], r["name"])) if r["item"] and r["item"] in self.items else e(r["name"])
                        where = e(r["where"])          # AR5: every rung is a real item
                        extra = " (used up as you fight)" if r["usedUp"] else ""
                        row = [str(r["level"]), name + extra, rung_word.get(r["rung"], r["rung"]), where]
                        trs.append(row if len(shown) == 1 else [str(r["floor"])] + row)
                    cols = ["Level", "Piece", "Rung", "Where it comes from"]
                    body.append(f"<h2>{e(head)}</h2>" + self.table(cols if len(shown) == 1 else ["Floor"] + cols, trs))
                    rec["kinds"][head] = [{"level": r["level"], "name": r["name"], "rung": r["rung"],
                                           "where": r["where"]} for r in rs]
            fname = f"ladder-{slug(vname)}.html"
            self.add(fname, f"{vname} ladder", "".join(body), "Mechanic", rec,
                     f"ladder upgrade {vname.lower()} weapons armour next rung where drops")
            index.append(("Your character", fname, f"{vname} ladder"))
        return index

    def build_home(self):
        counts = collections.Counter(k for _t, _b, k in self.pages.values())
        body = (f"<p>Welcome to the Spirebound wiki. Every page here is generated from the game's own data, so it matches "
                "the game exactly. Secrets are not on the wiki: those you find yourself, or buy from the Info Broker.</p>"
                + self.climb() +
                '<div class="wiki-grid">'
                + "".join(f'<a class="wiki-tile" href="wiki/{f}"><b>{t}</b><span>{s}</span></a>' for f, t, s in [
                    ("beginner-guide.html", "Beginner guide", "new here? start with this"),
                    ("floors.html", "The floors", "ten floors, one open" if len(self.released) <= 1 else f"ten floors, {len(self.released)} shown"),
                    ("floor-1.html", "Floor 1", "Hearthgate Plains"),
                    ("monsters.html", "Monsters", f"{counts['Monster']} creatures"),
                    ("items.html", "Items", f"{counts['Item']} items"),
                    ("npcs.html", "NPCs", f"{counts['NPC']} people"),
                    ("quests.html", "Quests", f"{counts['Quest']} quests"),
                    ("spells.html", "Spells", "four vocations"),
                    ("houses.html", "Houses", f"{len(self.houses)} houses"),
                    ("mechanics.html", "Mechanics", "how things work"),
                    ("commands.html", "Commands", "every ! command")])
                + '</div><h2>Every page, A to Z</h2><noscript><p>Search needs JavaScript; this list has every page.</p></noscript>'
                '<ul id="wiki-all" class="wiki-all">'
                + "".join(f'<li data-k="{e(s["k"])}"><a href="{e(s["u"])}">{e(s["t"])}</a> <span class="k">{e(s["k"])}</span></li>'
                          for s in sorted(self.search, key=lambda s: s["t"].lower())) + "</ul>")
        self.pages["index.html"] = ("Spirebound Wiki", body, "Home")


ICONS: set = set()
CREATURES: set = set()
QUEST_KIND = {"chapter": "Story chapter", "outfit": "Outfit quest", "escort": "Escort", "collect": "Collection",
              "deliver": "Delivery", "key": "Key quest", "oath": "Group quest"}


def creature_file(outfit) -> str:
    """The file name of a borrowed look's picture: c<look>[_head_body_legs_feet].png"""
    if not isinstance(outfit, dict) or not isinstance(outfit.get("lookType"), int):
        return ""
    cols = [outfit.get(k) for k in ("lookHead", "lookBody", "lookLegs", "lookFeet")]
    tail = "_" + "_".join(str(c) for c in cols) if all(isinstance(c, int) for c in cols) and any(cols) else ""
    return f"c{outfit['lookType']}{tail}.png"


def render_creatures(outfits, out: Path) -> set:
    """W1b(b): monsters and NPCs on a borrowed Tibia look get its standing picture (facing you), drawn from the client's
    files on Jay's PC into the git-ignored wiki/img/. Without the client files: whatever pictures are already there."""
    out.mkdir(parents=True, exist_ok=True)
    have = {p.name for p in out.glob("c*.png")}
    want = {creature_file(o): o for o in outfits if creature_file(o)}
    todo = {f: o for f, o in want.items() if f not in have}
    if not todo:
        return have
    try:
        import spriteview
        import art_refs
        if not spriteview.THINGS.is_dir():
            return have
        sprites = spriteview.Sprites()
        looks = {}
        data = next(spriteview.THINGS.glob("appearances-*.dat")).read_bytes()
        needed = {o["lookType"] for o in todo.values()}
        for num_, _wt, v in spriteview.fields(data):
            if num_ != 2:
                continue
            oid, first = None, None
            for n2, _w2, v2 in spriteview.fields(v):
                if n2 == 1:
                    oid = v2
                elif n2 == 2 and first is None:
                    for n3, _w3, v3 in spriteview.fields(v2):
                        if n3 == 3:
                            info, spr = {}, []
                            for n4, w4, v4 in spriteview.fields(v3):
                                if n4 == 5:
                                    spr += spriteview.packed(v4) if w4 == 2 else [v4]
                                elif w4 == 0:
                                    info[n4] = v4
                            first = (info, spr)
            if oid in needed and first:
                looks[oid] = first
    except Exception as ex:  # noqa: BLE001  no client files or no Pillow: keep the pictures already drawn
        print(f"wiki: no creature pictures drawn ({ex.__class__.__name__})")
        return have
    for f, o in todo.items():
        got = looks.get(o["lookType"])
        if not got:
            continue
        info, spr = got
        width, layers = info.get(1, 1), info.get(4, 1)
        idx = (min(2, width - 1)) * layers                  # standing, facing south (towards you), base look
        if idx >= len(spr):
            continue
        im = sprites.get(spr[idx])
        if im is None:
            continue
        im = im.convert("RGBA")
        cols = [o.get(k) for k in ("lookHead", "lookBody", "lookLegs", "lookFeet")]
        if layers > 1 and all(isinstance(c, int) for c in cols) and idx + 1 < len(spr):
            try:
                im = art_refs.tint(im, sprites.get(spr[idx + 1]), cols)
            except Exception:  # noqa: BLE001  no numpy: the grey look
                pass
        im.crop(im.getbbox() or (0, 0, im.width, im.height)).save(out / f)
        have.add(f)
    return have


def own_icons(ids, out: Path) -> set:
    """AR5: our own nine Armoury pieces wear our approved icons (art/output/<icon>/icon.png), never the spare Tibia
    item's picture underneath (tools/gen_gear.py OWN_PIECES). Always written, so they are on the site without client files."""
    import shutil
    import gen_gear as g
    done = set()
    pieces = {iid: icon for iid, (icon, *_rest) in g.OWN_PIECES.items()}
    # FB6: every approved row of the install list too (art/items/install.json), as the client draws them
    import json
    rows = json.loads((ROOT / "art" / "items" / "install.json").read_text(encoding="utf-8"))["rows"]
    pieces.update({r["item"]: r["icon"] for r in rows if r.get("approved")})
    for iid, icon in pieces.items():
        src = ROOT / "art" / "output" / icon / "icon.png"
        if iid in ids and src.exists():
            out.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out / f"i{iid}.png")
            done.add(iid)
    return done


def render_icons(ids, out: Path) -> set:
    """Item pictures from the client's files (Jay's PC only). Returns the ids drawn."""
    own = own_icons(set(ids), out)
    ids = [i for i in ids if i not in own]
    try:
        import spriteview
        if not spriteview.THINGS.is_dir():
            return {int(p.stem[1:]) for p in out.glob("i*.png") if p.stem[1:].isdigit()}
        items, sprites = spriteview.load_items(), spriteview.Sprites()
    except Exception as ex:  # noqa: BLE001  no client files or no Pillow: the pictures already drawn, if any
        print(f"wiki: no item pictures drawn ({ex.__class__.__name__})")
        return {int(p.stem[1:]) for p in out.glob("i*.png") if p.stem[1:].isdigit()}
    out.mkdir(parents=True, exist_ok=True)
    done = set(own)
    for iid in ids:
        it = items.get(iid)
        if not it or not it["sprites"]:
            continue
        f = out / f"i{iid}.png"
        if not f.exists():
            spr = sprites.get(it["sprites"][0])
            if spr is None:
                continue
            spr.save(f)
        done.add(iid)
    return done


# --------------------------------------------------------------------------------------------- output
WIKI_CSS = """
.wiki-search{display:flex;gap:6px;margin:0 0 12px}.wiki-search input{flex:1;padding:6px 8px;border-radius:6px;border:1px solid #5a4a30;background:#120e0a;color:#f1e6cf}
.wiki-search button{padding:6px 12px}.wiki-results{list-style:none;margin:0 0 12px;padding:0}.wiki-results li{padding:3px 0}
.wiki-results .k,.wiki-all .k{opacity:.6;font-size:.85em}
.infobox{float:right;width:270px;margin:0 0 12px 16px;border:1px solid #5a4a30;border-radius:8px;background:rgba(0,0,0,.25);font-size:.92em}
.infobox .ib-title{font-weight:bold;text-align:center;padding:6px;border-bottom:1px solid #5a4a30}
.infobox table{width:100%;border-collapse:collapse}.infobox th{text-align:left;padding:3px 8px;width:42%;opacity:.8}.infobox td{padding:3px 8px}
.infobox .portrait{display:block;margin:8px auto;image-rendering:pixelated;max-width:128px}
.wikitable{border-collapse:collapse;width:100%;margin:6px 0 14px;font-size:.93em}.wikitable th,.wikitable td{border:1px solid #4a3c26;padding:4px 7px;text-align:left;vertical-align:middle}
.wikitable th{background:rgba(255,200,120,.08)}img.icon{width:24px;height:24px;vertical-align:middle;margin-right:4px;image-rendering:pixelated}
.wiki-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:10px 0 16px}
.wiki-tile{display:block;padding:10px;border:1px solid #5a4a30;border-radius:8px;text-decoration:none}.wiki-tile span{display:block;opacity:.7;font-size:.85em}
.wiki-all{columns:2 260px}.wiki-ver{margin-top:18px;font-size:.8em;opacity:.65}
@media (max-width:700px){.wikitable,.box-body table{display:block;max-width:100%;overflow-x:auto}.infobox{float:none;width:auto;max-width:100%;margin:0 0 12px}code,.wiki-ver,li,p,td{overflow-wrap:anywhere}img{max-width:100%;height:auto}}
.wiki-crumbs{font-size:.85em;margin:0 0 8px;opacity:.85}
.wiki-account{font-size:.85em;margin:4px 0 10px;opacity:.85}.wiki-climb{border-left:3px solid #8a6d3b;padding:6px 10px;margin:10px 0}
body.wiki .layout{grid-template-columns:210px minmax(0,1fr)}body.wiki .side{display:none}
@media (max-width:980px){body.wiki .layout{grid-template-columns:1fr}}
@media(max-width:640px){.infobox{float:none;width:auto;margin:0 0 12px}}
.ask-box{margin:0 0 14px;padding:8px 10px;border:1px solid #5a4a30;border-radius:8px;background:rgba(0,0,0,.2)}
.ask-title{font-weight:bold;margin:0 0 6px}.ask-form{display:flex;gap:6px}
.ask-form input{flex:1;padding:6px 8px;border-radius:6px;border:1px solid #5a4a30;background:#120e0a;color:#f1e6cf}
.ask-answer p{margin:8px 0 4px;font-style:italic}.ask-links{font-size:.88em;opacity:.85}.ask-box.resting{opacity:.75}
"""

SEARCH_JS = r"""// The wiki's search box: our own script, no outside services. Reads wiki/data/search.json.
(function(){
  var box=document.getElementById('wiki-q'), list=document.getElementById('wiki-results'), data=null;
  if(!box)return;
  function load(cb){ if(data)return cb(); var x=new XMLHttpRequest(); x.open('GET','wiki/data/search.json');
    x.onload=function(){ try{data=JSON.parse(x.responseText);}catch(e){data=[];} cb(); }; x.send(); }
  function show(q){ q=q.trim().toLowerCase(); list.innerHTML=''; if(!q)return;
    var words=q.split(/\s+/), hits=[];
    data.forEach(function(d){ var hay=(d.t+' '+d.k+' '+d.w).toLowerCase(), ok=words.every(function(w){return hay.indexOf(w)>=0;});
      if(ok)hits.push([d.t.toLowerCase().indexOf(q)===0?0:d.t.toLowerCase().indexOf(q)>=0?1:2,d]); });
    hits.sort(function(a,b){return a[0]-b[0]||a[1].t.localeCompare(b[1].t);});
    hits.slice(0,25).forEach(function(h){ var li=document.createElement('li'), a=document.createElement('a');
      a.href=h[1].u; a.textContent=h[1].t; li.appendChild(a); var s=document.createElement('span'); s.className='k';
      s.textContent=' '+h[1].k; li.appendChild(s); list.appendChild(li); });
    if(!hits.length){ var li=document.createElement('li'); li.textContent='Nothing found.'; list.appendChild(li); } }
  box.addEventListener('input',function(){ load(function(){show(box.value);}); });
  document.getElementById('wiki-form').addEventListener('submit',function(ev){ ev.preventDefault();
    load(function(){ show(box.value); var a=list.querySelector('a'); if(a&&list.children.length===1)location.href=a.href; }); });
  var m=location.search.match(/[?&]q=([^&]*)/); if(m){ box.value=decodeURIComponent(m[1].replace(/\+/g,' ')); load(function(){show(box.value);}); }
})();

// "Ask the Arbiter" (roadmap AI1): a box under the search on every page. The answers come from POST api/ask
// (tools/login_server.py + tools/ask_arbiter.py). Without that service or an AI key, the box says the Arbiter rests.
(function(){
  var after=document.getElementById('wiki-results');
  if(!after||document.getElementById('ask-arbiter'))return;
  var REST='The Arbiter is resting. The wiki\'s pages still hold every record: try the search box above.';
  var ERR='The Arbiter cannot be reached just now. Try again in a little while.';
  var box=document.createElement('div'); box.id='ask-arbiter'; box.className='ask-box';
  box.innerHTML='<div class="ask-title">Ask the Arbiter</div><form class="ask-form"><input id="ask-q" type="text" maxlength="300" '+
    'placeholder="Ask about a monster, an item, a quest..." autocomplete="off"><button class="btn small" type="submit">Ask</button></form>'+
    '<div class="ask-answer" aria-live="polite"></div>';
  after.parentNode.insertBefore(box, after.nextSibling);
  var q=box.querySelector('input'), btn=box.querySelector('button'), out=box.querySelector('.ask-answer');
  function say(text, links){ out.textContent=''; var p=document.createElement('p'); p.textContent=text; out.appendChild(p);
    var ok=(links||[]).filter(function(l){ return l&&/^wiki\/[a-z0-9_-]+\.html$/.test(l.url); });
    if(!ok.length)return;
    var d=document.createElement('div'); d.className='ask-links'; d.appendChild(document.createTextNode('From the wiki: '));
    ok.forEach(function(l,i){ if(i)d.appendChild(document.createTextNode(', ')); var a=document.createElement('a');
      a.href=l.url; a.textContent=l.title; d.appendChild(a); });
    out.appendChild(d); }
  function rest(msg){ q.disabled=true; btn.disabled=true; box.className='ask-box resting'; say(msg||REST); }
  var x=new XMLHttpRequest(); x.open('GET','api/ask');
  x.onload=function(){ try{ var s=JSON.parse(x.responseText); if(s.online!==true)rest(s.message); else if(s.max_question_chars)q.maxLength=s.max_question_chars; }catch(e){ rest(); } };
  x.onerror=function(){ rest(); }; x.send();
  box.querySelector('form').addEventListener('submit',function(ev){ ev.preventDefault(); var text=q.value.trim(); if(!text||btn.disabled)return;
    btn.disabled=true; say('The Arbiter reads the ledger...');
    var y=new XMLHttpRequest(); y.open('POST','api/ask'); y.setRequestHeader('Content-Type','application/json');
    y.onload=function(){ btn.disabled=false; try{ var r=JSON.parse(y.responseText); if(r.status==='offline')rest(r.answer); else say(r.answer, r.links); }catch(e){ say(ERR); } };
    y.onerror=function(){ btn.disabled=false; say(ERR); };
    y.send(JSON.stringify({question:text, who:who()})); });
  // this browser's own random id: friends behind one address each get their own daily count (tools/ask_arbiter.py)
  function who(){ try{ var w=localStorage.getItem('arbiter-who'); if(!w||!/^[A-Za-z0-9]{16,40}$/.test(w)){
    w=''; var c='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    for(var i=0;i<24;i++){ w+=c.charAt(Math.floor(Math.random()*c.length)); } localStorage.setItem('arbiter-who',w); }
    return w; }catch(e){ return ''; } }
})();
"""


def frame(w: Wiki, fname: str, title: str, body: str, kind: str) -> str:
    import gen_site
    crumbs = '<div class="wiki-crumbs"><a href="wiki/index.html">Wiki</a>' + (f" &rsaquo; {e(kind)}" if kind not in ("Home",) else "") + "</div>"
    search = ('<form id="wiki-form" class="wiki-search" action="wiki/index.html" method="get">'
              '<input id="wiki-q" name="q" type="search" placeholder="Search the wiki: a monster, an item, an NPC..." autocomplete="off">'
              '<button class="btn small" type="submit">Search</button></form><ul id="wiki-results" class="wiki-results"></ul>')
    ver = (f'<div class="wiki-ver">Generated from game version {e(w.ver["commit"])} ({e(w.ver["date"])}) on {e(w.ver["built"])}. '
           "Every number on this page comes from the game's own files.</div>")
    page = gen_site.page("wiki/" + fname, title, crumbs + search + "<!--wiki-account-->" + body + '<div style="clear:both"></div>' + ver)
    page = page.replace("<head>", '<head><base href="../">', 1)
    page = page.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="wiki/wiki.css">', 1)
    page = page.replace("<body>", '<body class="wiki">', 1)
    return page.replace("</body>", '<script src="wiki/search.js"></script></body>', 1)


def house_set_pieces() -> list:
    """The Spire's house set pieces a player can name (HB12 and the ten of 2026-12-24): item, name, plural, text, and the
    sprite on our own sheets (art/houseset/game/houseset.json; names from data/item_renames_houseset.json). Floor tiles
    and rug pieces are left out: they are parts of a floor, not pieces."""
    base = ROOT / "art" / "houseset" / "game"
    try:
        man = json.loads((base / "houseset.json").read_text(encoding="utf-8"))
        names = json.loads((ROOT / "data" / "item_renames_houseset.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not man.get("approved"):
        return []
    out = []
    for p in man.get("pieces", []):
        nm = names.get(str(p.get("item")))
        if not p["name"].startswith("house_") or p.get("approved") is False or not isinstance(nm, dict):
            continue
        out.append({"item": p["item"], "sprite": p["sprite"], "name": nm["name"], "text": nm.get("description", "")})
    return out


def house_set_picture(sprite: int):
    """A house set piece's first frame, cut from our own sheet (64 px cells, six to a row, 36 to a sheet: make_house_set.py)
    and trimmed to what is drawn. Our own art, so the exported site keeps it (wiki_export.py asks here)."""
    from PIL import Image
    sheet = Image.open(ROOT / "art" / "houseset" / "game" / f"house_set_{sprite // 36}.png").convert("RGBA")
    k = sprite % 36
    cell = sheet.crop(((k % 6) * 64, (k // 6) * 64, (k % 6) * 64 + 64, (k // 6) * 64 + 64))
    box = cell.getbbox()
    return cell.crop(box) if box else cell


def house_set_pictures(out: Path) -> set:
    done = set()
    try:
        for p in house_set_pieces():
            out.mkdir(parents=True, exist_ok=True)
            house_set_picture(p["sprite"]).save(out / f"h{p['item']}.png")
            done.add(p["item"])
    except Exception as ex:  # noqa: BLE001  no Pillow: the house set is listed without pictures
        print(f"wiki: no house set pictures ({ex.__class__.__name__})")
    return done


HOUSE_PICS = set()


def build(out: Path, released=None) -> Wiki:
    global ICONS, CREATURES, HOUSE_PICS
    w = Wiki(released)
    fish = {int(x) for x in re.findall(r"\[(\d+)\] = \d+", re.search(r"SpireFishing\.OWN = \{([^}]*)\}", read(LIB / "fishing.lua")).group(1))}
    ICONS = render_icons(sorted(set(w.item_use) | w.ladder_items() | fish | set(keepsake_items().values())), out / "img")
    HOUSE_PICS = house_set_pictures(out / "img")
    CREATURES = render_creatures([m.get("outfit") for m in w.monsters.values() if not w.art.get((m.get("outfit") or {}).get("lookType"))]
                                 + [n["outfit"] for n in w.npcs.values() if not w.art.get(n["outfit"].get("lookType"))], out / "img")
    w.build_monsters()
    w.build_boss_mechanics()
    w.build_items()
    w.build_npcs()
    w.build_quests()
    w.build_spells()
    w.build_places()
    w.build_floors()
    w.build_mechanics()
    w.build_home()
    out.mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(exist_ok=True)
    for old in out.glob("*.html"):
        old.unlink()
    for fname, (title, body, kind) in w.pages.items():
        (out / fname).write_text(frame(w, fname, title, body, kind), encoding="utf-8")
    write_assets(out)
    (out / "data" / "search.json").write_text(json.dumps(w.search, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "data" / "wiki.json").write_text(json.dumps(
        {"version": w.ver, "game_master": GAME_MASTER, "note": "Generated by tools/gen_wiki.py from the game's data. Secret content is never included.",
         "records": w.records}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    for f in sorted((out / "img").glob("*")) if (out / "img").is_dir() else []:
        if f.is_file() and f.name not in pictures_used(out):     # a picture no page of this copy shows (a locked
            f.unlink()                                          # floor's creature, an old build's item) is not served
    return w


def pictures_used(out: Path) -> set:
    """The picture files this copy's pages, search index and records point to."""
    if getattr(pictures_used, "_for", None) != (out, len(list(out.glob("*.html")))):
        refs = set()
        for f in list(out.glob("*.html")) + list((out / "data").glob("*.json")) + [out / "search.js", out / "wiki.css"]:
            if f.is_file():
                refs |= set(re.findall(r"img/([\w.-]+\.(?:png|gif|svg|jpg))", read(f)))
        pictures_used._for, pictures_used._refs = (out, len(list(out.glob("*.html")))), refs
    return pictures_used._refs


# pages that name a higher floor's feature on purpose, because the game itself says it on Floor 1 (no name of anything
# on that floor: the feature only, "mounts (Floor 2)")
TEASER_PAGES = {"mech-stair-camp.html": "the Stair Camp's teasers: what a higher floor will bring, as its keepers tell Floor 1"}


def check(out: Path, w: Wiki) -> list:
    problems = []
    site = out.parent
    words = set()
    for kind in ("monsters", "npcs", "quests", "items", "spells"):
        words |= {n for n, _why in w.hidden[kind] if not n.startswith("item ")}
    words |= w.secret_words()
    words |= w.locked_words()          # the floors this copy does not show, and everything on them
    pats = [(x, re.compile(r"\b%s\b" % re.escape(x), re.I)) for x in sorted(words) if len(x) > 3]
    locked = sorted({slug(x) for x in w.locked_words()} - {""})     # a locked name in a link or picture address
    for f in sorted(out.glob("*.html")) + [out / "data" / "search.json", out / "data" / "wiki.json"]:
        text = read(f)
        if f.suffix == ".html":
            if "Generated from game version" not in text:
                problems.append(f"{f.name}: no version line")
            for href in re.findall(r'(?:href|src)="([^"#?]+)', text):
                hit = next((x for x in locked if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(x), href.lower())), None)
                fl = re.search(r"floor-(\d+)(?![0-9])", href.lower())
                if not hit and fl and int(fl.group(1)) not in w.released:
                    hit = f"floor-{fl.group(1)}"
                if hit:
                    problems.append(f"{f.name}: a link names a locked floor's '{hit}' ({href})")
                if href.startswith(("http:", "https:", "mailto:")):
                    problems.append(f"{f.name}: outside link {href}")
                elif not (site / href).exists() and not href.startswith(("img/", "wiki/img/")) and href not in wiki_systems.LIVE_PAGES:
                    if not (PUBLIC / href).exists():
                        problems.append(f"{f.name}: broken link {href}")
        plain = re.sub(r"<[^>]+>", " ", html.unescape(text))
        hit = w.locked_floor_phrase(plain) if f.name not in TEASER_PAGES else None
        if hit:
            problems.append(f"{f.name}: names something of a floor this copy does not show ('{hit}')")
        for x, pat in pats:
            if pat.search(plain):
                problems.append(f"{f.name}: secret or hidden name '{x}' appears")
        for g in check_sleepers.giveaways(re.sub(r"\s+", " ", plain)):     # SP2: nothing a player reads pairs these
            problems.append(f"{f.name}: {g} (docs/superpowers/specs/2026-12-21-spell-progression-design.md 4: the game never points it out)")
    for f in sorted((out / "img").glob("*")) if (out / "img").is_dir() else []:
        if f.is_file() and f.name not in pictures_used(out):
            problems.append(f"img/{f.name}: a picture no page of this copy shows (it may belong to a locked floor)")
    problems += wiki_systems.coverage_problems({f.name for f in out.glob("*.html")})
    return problems


PACKS = ROOT / ".local" / "wiki_floors"     # the floor packs: never committed, never on a public site


def pack_top() -> int:
    """The highest floor a pack is built for: the highest floor the game can open (the friends test's
    lib/spirebound/scope.lua MAX_FLOOR while FRIENDS_TEST is on, else every launch floor)."""
    t = read(LIB / "scope.lua")
    if re.search(r"FRIENDS_TEST\s*=\s*true", t):
        m = re.search(r"MAX_FLOOR\s*=\s*(\d+)", t)
        return int(m.group(1)) if m else 2
    return max(FLOORS)


def pack_floors(base: set) -> list:
    return [n for n in range(2, pack_top() + 1) if n not in base]


def build_packs(base: set, root: Path = PACKS) -> dict:
    """One whole wiki per floor n (floors 1 to n shown) for the login service (tools/login_server.py), which serves an
    account the pack of the highest floor any of its characters has reached. Returns {n: Wiki}."""
    import shutil
    out = {}
    for n in pack_floors(base):
        d = root / str(n) / "wiki"
        if (PUBLIC / "wiki" / "img").is_dir():
            shutil.copytree(PUBLIC / "wiki" / "img", d / "img", dirs_exist_ok=True)
        out[n] = build(d, base | set(range(1, n + 1)))
    root.mkdir(parents=True, exist_ok=True)
    (root / "packs.json").write_text(json.dumps({"floors": sorted(out), "base": sorted(base)}), encoding="utf-8")
    return out


def check_levels(base_out: Path, base: Wiki, packs: dict, root: Path) -> list:
    """Every copy is checked with its own locked names; on top, the public copy must not name anything that only a
    floor pack shows (search index, links and pictures included)."""
    problems = check(base_out, base)
    for n, w in packs.items():
        problems += [f"floor {n} pack: {p}" for p in check(root / str(n) / "wiki", w)]
    return problems


def plant_proof(out: Path, w: Wiki) -> list:
    """Plants a locked floor's name in a page, a link, the search index and the records, and an unused picture,
    into a copy of a built wiki: check() must catch every one. Returns what it missed."""
    import shutil
    locked = sorted(x for x in w.locked_words() if re.fullmatch(r"[A-Za-z' -]{4,}", x))
    if not locked:
        return []
    name = next((x for x in locked if x in {f["town"] for f in FLOORS.values()}), locked[0])
    d = out.parent / "plant"
    shutil.copytree(out, d / "wiki")
    page = d / "wiki" / "index.html"
    t = read(page)
    page.write_text(t.replace("</body>", f"<p>Welcome to {name}.</p></body>", 1), encoding="utf-8")
    items = d / "wiki" / "items.html"
    locked_n = next((n for n in sorted(FLOORS) if n not in w.released), None)
    if locked_n:
        items.write_text(read(items).replace("</body>", f"<p>a planted waycrystal (floor {locked_n})</p></body>", 1), encoding="utf-8")
    guide = d / "wiki" / "beginner-guide.html"
    guide.write_text(read(guide).replace("</body>", f'<a href="wiki/{slug(name)}.html">go</a></body>', 1), encoding="utf-8")
    for j in ("search.json", "wiki.json"):
        f = d / "wiki" / "data" / j
        f.write_text(read(f).replace('"', f'"{name} ', 1) if j == "wiki.json" else read(f)[:-1] + f',"{name}"]', encoding="utf-8")
    (d / "wiki" / "img").mkdir(exist_ok=True)
    (d / "wiki" / "img" / "planted.png").write_bytes(b"x")
    found = check(d / "wiki", w)
    want = {"index.html": "appears", "beginner-guide.html": "a link names", "search.json": "appears", "items.html": "names something",
            "wiki.json": "appears", "img/planted.png": "picture"}
    return [f"the check missed a planted leak in {k}" for k, v in want.items()
            if not any(p.startswith(k + ":") and v in p for p in found)]


def report(w: Wiki):
    print(f"wiki: {len(w.pages)} pages ({len(w.monsters)} monsters, {len(w.item_pages)} items, {len(w.npcs)} NPCs, "
          f"{len(w.quests)} quests, {len(w.spells)} spells), version {w.ver['commit']}")
    for kind in ("monsters", "npcs", "quests", "items", "spells"):
        if w.hidden[kind]:
            print(f"  hidden {kind}: " + "; ".join(f"{n} ({why})" for n, why in w.hidden[kind]))
    print(f"  hidden secrets: {', '.join(sorted(w.secret_words()))}")
    print(f"  left out (floors not open yet): {len(w.hidden['unreleased'])} things")


def write_assets(out: Path):
    (out / "wiki.css").write_text(WIKI_CSS.strip() + "\n", encoding="utf-8")
    (out / "search.js").write_text(SEARCH_JS, encoding="utf-8")


def main() -> int:
    if "--assets" in sys.argv:          # only wiki.css and search.js (no pictures or game files needed)
        write_assets(PUBLIC / "wiki")
        print("wiki: wrote wiki.css and search.js")
        return 0
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "wiki"
            if (PUBLIC / "wiki" / "img").is_dir():
                import shutil
                shutil.copytree(PUBLIC / "wiki" / "img", out / "img")
            w = build(out)
            report(w)
            packs = build_packs(w.released, Path(d) / "floors")
            problems = check_levels(out, w, packs, Path(d) / "floors")
            problems += plant_proof(out, w)             # proof the check still catches a locked floor's name
            print(f"  floor packs checked: {', '.join(str(n) for n in packs) or 'none'}")
        print(f"wiki check: {len(problems)} problems")
        for p in problems[:80]:
            print("  " + p)
        return 1 if problems else 0
    packs = build_packs(set(load_flags()["released_floors"]))    # first: they start from the public pictures
    out = PUBLIC / "wiki"
    w = build(out)
    report(w)
    print(f"wiki: wrote {out}")
    print(f"wiki: floor packs {', '.join(str(n) for n in packs) or 'none'} in {PACKS} (served to accounts that reached them)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
