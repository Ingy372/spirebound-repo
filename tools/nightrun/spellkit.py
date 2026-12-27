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
AUTOPILOT = ROOT / "client" / "modules" / "game_autopilot" / "autopilot.lua"
# (PL2 raid, 2026-12-23) the boss-fight rules the kit is played by: each line of the client that keeps one, and what
# breaks when it is lost
FIGHT_RULES = [
    ("if healthFirst then wantMana = false end",
     "below half health with a health potion, a tester drinks a mana potion (the tank died drinking mana for area spells)"),
    ("e.kind == 'taunt' and inReach",
     "the tank casts its taunt with no monster next to it (Challenge, exeta res, reaches 1 tile; the old taunt was cast 28 times at the door)"),
    ("step.ranged and fromBoss",
     "a ranged member in a boss fight steps back from whatever the boss calls in and loses the tank"),
    ("if bp and not bpOpen",
     "a tester with another container open (a Ranger's quiver) never opens its backpack and cannot see its potions"),
    ("tankAt(step.leader) or stepData.lastLp",
     "a member that lost sight of the leader does not walk to where it is or was last seen"),
]


def fight_rule_problems(src=None):
    src = src if src is not None else AUTOPILOT.read_text(encoding="utf-8")
    return [f"autopilot.lua: {why}" for line, why in FIGHT_RULES if line not in src]
BOOK = ROOT / "client" / "modules" / "gamelib" / "spells.lua"
DESIGN = ROOT / "docs" / "superpowers" / "specs" / "2026-12-21-spell-progression-design.md"
CLASSES = {1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard"}
# the kinds of spell a tester must be able to use in a fight (lib/spirebound/spells.lua "kind")
FIGHT = {"attack_target", "attack_area", "strike", "heal_self", "heal", "heal_burst", "heal_target", "heal_party", "manashield"}
CASTABLE = {"attack_target", "attack_area", "strike", "zone", "heal", "heal_last", "heal_target", "heal_party", "ally_party",
            "ally_target", "manashield"}
BUFFS = {"taunt", "party_buff", "dr_party", "dr_self", "food"}     # cast in a fight too (hands.lua k.buff, k.food)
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


def hand_kinds(text=None):
    """hands.lua's H.KIND (the game's kind -> the testers' word) and H.UNUSED (kinds the testers do not cast)."""
    text = text or HANDS.read_text(encoding="utf-8")
    k = text[text.index("H.KIND = {"):]
    k = k[:k.index("\n}")]
    u = text[text.index("H.UNUSED = {"):]
    u = u[:u.index("\n}")]
    return dict(re.findall(r"(\w+) = '(\w+)'", k)), set(re.findall(r"(\w+) = true", u))


def kind_of(desc, patterns, kind=None, kinds=None):
    """What a tester takes a spell for: its game kind through H.KIND when the spellbook gives one (hands.lua
    H.kindOf), else the line's wording."""
    d = desc.lower()
    if kind:
        k = (kinds if kinds is not None else hand_kinds()[0]).get(kind)
        if k == "zone" and "hurts whatever stands in it with " not in d:
            return "other"
        return k or "other"
    for start, kind in patterns:
        if d.startswith(start):
            return kind
    return "other"


def book(text=None):
    """The client's spellbook: name -> {level, mana, vocations, description}."""
    text = text or BOOK.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"\['([^']+)'\] = \{id = \d+, name = '[^']*', words = '([^']*)', type = '\w+', level = (\d+), mana = (\d+),"
                         r".*?vocations = \{([^}]*)\}.*?(?:kind = '(\w+)', )?description = '((?:[^'\\]|\\.)*)'\}", text):
        name, words, level, mana, vocs, kind, desc = m.groups()
        out[name] = {"words": words, "level": int(level), "mana": int(mana), "vocations": [int(v) for v in vocs.split(",") if v.strip()],
                     "kind": kind, "description": desc.replace("\\'", "'")}
    return out


def learn_level(s, cls):
    m = re.search(r"(\d+) \(" + cls + r"\)", s["description"])
    return int(m.group(1)) if m else s["level"]


def kit(voc, level, spells=None, patterns=None, kinds=None):
    """The names a tester of this class and level would put in its fight kit (hands.lua buildKit), by kind."""
    spells, patterns = spells or book(), patterns or hand_patterns()
    kinds = kinds if kinds is not None else hand_kinds()[0]
    out = {}
    for name, s in spells.items():
        became = re.search(r"At level (\d+) it becomes ", s["description"])
        if voc in s["vocations"] and learn_level(s, CLASSES[voc]) <= level and not (became and level >= int(became.group(1))):
            k = kind_of(s["description"], patterns, s.get("kind"), kinds)
            if k in CASTABLE | BUFFS:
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
    kinds, unused = hand_kinds(hands)
    bad = []
    # (2026-12-23) the testers tell a spell by the game's own kind: every kind is either one they cast or one set aside,
    # every spellbook line carries its kind, and no spell a tester class owns of a kind they cast comes out "other"
    # (Rally Cry's reworded line was read as "other" and no tester tank taunted)
    every = {r["kind"] for r in gen_spellbook.spell_rows() if not r["retired"]} | {s["kind"] for s in spells.values() if s.get("kind")}
    for kind in sorted(every):
        if kind not in kinds and kind not in unused:
            bad.append(f"spell kind '{kind}' is neither cast by the testers (hands.lua H.KIND) nor set aside (H.UNUSED)")
    for name, s in sorted(spells.items()):
        if not s.get("kind"):
            bad.append(f"{name}: the client's spellbook gives no kind (rerun tools/gen_spellbook.py)")
        elif any(v in CLASSES for v in s["vocations"]) and s["kind"] in kinds \
                and kind_of(s["description"], patterns, s["kind"], kinds) == "other" \
                and not (s["kind"] == "zone" and "with " not in s["description"]):
            bad.append(f"{name}: a {s['kind']} spell a tester class owns is filed as 'other'")
    # (Jay, 2026-12-24) the taunt is its own spell, Challenge (exeta res, level 20); Rally Cry is a party buff
    if "Challenge" not in kit(4, 60, spells, patterns, kinds).get("taunt", []):
        bad.append("Vanguard: a level 60 tester would not have Challenge (exeta res) as its taunt")
    if "Rally Cry" in kit(4, 60, spells, patterns, kinds).get("taunt", []):
        bad.append("Vanguard: Rally Cry is still read as a taunt")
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
    bad += fight_rule_problems()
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
    plant = HANDS.read_text(encoding="utf-8").replace("taunt = 'taunt', ", "")
    if not any("taunt" in p for p in problems(hands=plant)):
        print("nightrun spell kit: the self-test did not notice the taunt filed as 'other'")
        ok = False
    spells = book()
    spells["Challenge"] = dict(spells["Challenge"], kind="warcry")
    if not any("warcry" in p for p in problems(spells=spells)):
        print("nightrun spell kit: the self-test did not notice a kind the testers have not sorted")
        ok = False
    src = AUTOPILOT.read_text(encoding="utf-8")
    for line, why in FIGHT_RULES:
        if not any(why in p for p in fight_rule_problems(src.replace(line, ""))):
            print(f"nightrun spell kit: the self-test did not notice a lost fight rule ({why[:50]})")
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
