#!/usr/bin/env python3
"""The testers and the class spell clocks (SP2, docs/superpowers/specs/2026-12-21-spell-progression-design.md).

The night run's testers pick their spells the way a player does: from the client's spellbook, by what each spell's one
line says it does (client/modules/game_autopilot/hands.lua). This check fails when:

  * a fighting spell of a class's clock (attack, ground, heal, shield) has a spellbook line the testers cannot read, so
    a class would never cast part of its kit;
  * a tester would go on casting a spell the book says has become another;
  * anything the testers run on names a sleeper spell. The sleepers (design section 4) are found by playing or not at
    all: the testers get no hint, so what they measure is what a player who was told nothing would meet. The names are
    read from the design here and written nowhere else.

    python tools/nightrun/spellkit.py --selftest      (also run by night.py selftest, through coverage.py)
    python tools/nightrun/spellkit.py                 each class's fighting kit at a few levels, as the testers read it
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
HANDS = ROOT / "client" / "modules" / "game_autopilot" / "hands.lua"
BOOK = ROOT / "client" / "modules" / "gamelib" / "spells.lua"
DESIGN = ROOT / "docs" / "superpowers" / "specs" / "2026-12-21-spell-progression-design.md"
CLASSES = {1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard"}
# the kinds of spell a tester must be able to use in a fight (lib/spirebound/spells.lua "kind")
FIGHT = {"attack_target", "attack_area", "strike", "heal_self", "heal", "heal_burst", "heal_target", "heal_party", "manashield"}
CASTABLE = {"attack_target", "attack_area", "strike", "zone", "heal", "heal_last", "heal_target", "heal_party", "ally_party",
            "ally_target", "manashield"}
NEW = {"Vanguard": ["Crescent Cut", "Earthsplitter", "Tremor Stomp"], "Ranger": ["Lance Shot"],
       "Arcanist": ["Cinder Burst", "Static Field"], "Mystic": ["Springtide"]}
# everything a tester runs on or reads its orders from
TESTER_FILES = ["tools/nightrun/*.py", "tools/nightrun/*.json", "client/modules/game_autopilot/*.lua",
                "tools/autopilot_routes/night*.json"]


def hand_patterns(text=None):
    """[(the start of a spellbook line, the kind the testers take it for)], in the order hands.lua tries them."""
    text = text or HANDS.read_text(encoding="utf-8")
    body = text[text.index("function H.kindOf(s)"):]
    body = body[:body.index("\nend")]
    out = []
    for line in body.splitlines():
        kind = re.search(r"then return '(\w+)' end", line)
        for pat in re.findall(r"d:find\('\^([^']*)'\)", line):
            out.append((re.sub(r"%(.)", r"\1", pat), kind.group(1)))
    return out


def kind_of(desc, patterns):
    d = desc.lower()
    for start, kind in patterns:
        if d.startswith(start):
            return kind
    return "other"


def book(text=None):
    """The client's spellbook: name -> {level, mana, vocations, description}."""
    text = text or BOOK.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"\['([^']+)'\] = \{id = \d+, name = '[^']*', words = '([^']*)', type = '\w+', level = (\d+), mana = (\d+),"
                         r".*?vocations = \{([^}]*)\}.*?description = '((?:[^'\\]|\\.)*)'\}", text):
        name, words, level, mana, vocs, desc = m.groups()
        out[name] = {"words": words, "level": int(level), "mana": int(mana), "vocations": [int(v) for v in vocs.split(",") if v.strip()],
                     "description": desc.replace("\\'", "'")}
    return out


def learn_level(s, cls):
    m = re.search(r"(\d+) \(" + cls + r"\)", s["description"])
    return int(m.group(1)) if m else s["level"]


def kit(voc, level, spells=None, patterns=None):
    """The names a tester of this class and level would put in its fight kit (hands.lua buildKit), by kind."""
    spells, patterns = spells or book(), patterns or hand_patterns()
    out = {}
    for name, s in spells.items():
        became = re.search(r"At level (\d+) it becomes ", s["description"])
        if voc in s["vocations"] and learn_level(s, CLASSES[voc]) <= level and not (became and level >= int(became.group(1))):
            k = kind_of(s["description"], patterns)
            if k in CASTABLE:
                out.setdefault(k, []).append(name)
    return out


def sleepers(text=None):
    """The sleeper spells' names, read from the design's own table (section 4): never written down anywhere else."""
    text = text or DESIGN.read_text(encoding="utf-8")
    part = text[text.index("## 4. Sleepers"):]
    part = part[:part.index("\n## 5.")]
    names = []
    for line in part.splitlines():
        m = re.match(r"\| (?:Arcanist|Mystic|Ranger|Vanguard) \| ([A-Z][A-Za-z' ]+), \d+ \|", line)
        if m:
            names.append(m.group(1).strip())
    return names


def told(names, files=None):
    """[(file, name)] wherever something the testers run on names a sleeper spell."""
    out = []
    if files is None:
        files = {}
        for pat in TESTER_FILES:
            for f in sorted(ROOT.glob(pat)):
                if f.name != Path(__file__).name:
                    files[f.relative_to(ROOT).as_posix()] = f.read_text(encoding="utf-8", errors="replace")
    for path, text in files.items():
        low = text.lower()
        for n in names:
            if re.search(r"(?<![a-z])" + re.escape(n.lower()) + r"(?![a-z])", low):
                out.append((path, n))
        if "sleeper" in low:
            out.append((path, "the word 'sleeper'"))
    return out


def problems(spells=None, patterns=None, hands=None, files=None):
    import gen_spellbook
    spells, patterns = spells or book(), patterns or hand_patterns(hands)
    hands = hands or HANDS.read_text(encoding="utf-8")
    bad = []
    for r in gen_spellbook.spell_rows():
        fights = r["kind"] in FIGHT or (r["kind"] == "zone" and r["element"])
        if r["retired"] or r["style"] or r["lostArt"] or not fights or min(r["levels"].values()) > 60:
            continue
        s = spells.get(r["name"])
        if not s:
            bad.append(f"{r['name']}: not in the client's spellbook (rerun tools/gen_spellbook.py)")
        elif kind_of(s["description"], patterns) not in CASTABLE:
            bad.append(f"{r['name']}: the testers cannot tell what it does from its spellbook line ({s['description'][:50]})")
    for voc, cls in CLASSES.items():
        have = {n for names in kit(voc, 60, spells, patterns).values() for n in names}
        for n in NEW[cls]:
            if n not in have:
                bad.append(f"{cls}: a level 60 tester would not have {n} in its kit")
    if "Double Nock" in {n for names in kit(3, 58, spells, patterns).values() for n in names}:
        bad.append("Ranger: a level 58 tester would still cast Double Nock, which the book says has become Rapid Volley")
    if "Double Nock" not in {n for names in kit(3, 57, spells, patterns).values() for n in names}:
        bad.append("Ranger: a level 57 tester has lost Double Nock a level early")
    if "'has become'" not in hands:
        bad.append("hands.lua no longer takes \"X has become Y\" as a refusal (a tester would cast the old spell for ever)")
    names = sleepers()
    if len(names) != 12:
        bad.append(f"the design's sleeper table gave {len(names)} names, 12 expected (section 4 has changed its shape)")
    for path, n in told(names, files):
        bad.append(f"{path} names {n}: the testers are told nothing about sleepers")
    return bad


def selftest() -> bool:
    bad = problems()
    for b in bad[:12]:
        print("nightrun spell kit:", b)
    ok = not bad
    # the check really fails: a spell line the hands cannot read, and a tester file that names a sleeper
    spells = book()
    spells["Cinder Burst"] = dict(spells["Cinder Burst"], description="A spell.")
    if not any("Cinder Burst" in p for p in problems(spells=spells)):
        print("nightrun spell kit: the self-test did not notice an unreadable spell line")
        ok = False
    names = sleepers()
    if not names or not told(names, {"tools/nightrun/planted.py": "go and try " + names[0].upper() + " there"}):
        print("nightrun spell kit: the self-test did not notice a planted sleeper name")
        ok = False
    if told(names, {"tools/nightrun/planted.py": "the " + names[0].lower().replace(" ", "") + "s of spring"}):
        print("nightrun spell kit: the self-test took a different word for a sleeper name")
        ok = False
    print(f"nightrun spell kit: {len(spells)} spellbook lines read, {len(bad)} problem(s)")
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    for voc, cls in CLASSES.items():
        for lv in (10, 25, 45, 60):
            k = kit(voc, lv)
            print(f"{cls} {lv}: " + "; ".join(f"{kind} [{', '.join(sorted(v))}]" for kind, v in sorted(k.items())))
