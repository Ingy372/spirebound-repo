"""Checks that every level a player reads matches the level the game really uses (Floor 1 review gap 6,
docs/reviews/floor1-content-inventory-2026-12-07.md: the Journal said PvP protection lasts to level 50 while the rule
says 20, the letter said first spells at 8 while they come at 1, and more).

Each FACT reads the real number from the file that sets the rule. Each CLAIM is a sentence pattern that states that
number; every NPC line, letter, Journal line, server message, website page and the website/wiki generators are
searched for it, and a stated number that differs from the real one fails the check. Texts that write #name# get
their number from lib/spirebound/facts.lua when shown; the names they use must exist there.

  python tools/check_stated_numbers.py           report, exit 1 on a wrong number
  python tools/check_stated_numbers.py --list    also print every stated level the claims did not cover
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "server" / "data-spirebound"


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def number(rel, pattern):
    m = re.search(pattern, read(rel))
    if not m:
        raise SystemExit(f"check_stated_numbers: cannot find {pattern!r} in {rel}")
    return int(m.group(1))


def climb(key, field):
    m = re.search(r'key = "' + key + r'"[^\n]*?' + field + r" = (\d+)", read("server/data-spirebound/lib/spirebound/climb.lua"))
    if not m:
        raise SystemExit(f"check_stated_numbers: climb step {key} has no {field}")
    return int(m.group(1))


def first_heals():
    """Each path's first healing spell's level (SP2: every class has its own): {"A": 4, "M": 2, "R": 4, "V": 3}."""
    best = {}
    for line in read("server/data-spirebound/lib/spirebound/spells.lua").splitlines():
        m = re.search(r'voc = \{ ([AMRV]) \}, level = (\d+),.*kind = "heal_(?:self|target)"', line)
        if m and "style =" not in line and "lostArt" not in line:
            v, lvl = m.group(1), int(m.group(2))
            best[v] = min(best.get(v, lvl), lvl)
    return best


def first_heal():
    """The level by which every path has a healing spell (the worst of the four paths' first heals)."""
    return max(first_heals().values())


def facts():
    lua = "server/data-spirebound/lib/spirebound/"
    return {
        "pvp": number(lua + "pvp.lua", r"NEWBIE_LEVEL = (\d+)"),
        "pvp_opt_out": number(lua + "arbiter.lua", r"OPT_OUT_LEVEL = (\d+)"),
        "free_death": number(lua + "difficulty.lua", r"FREE_DEATH_LEVEL = (\d+)"),
        "priest_heal": number(lua + "facts.lua", r"PRIEST_HEAL_LEVEL = (\d+)"),
        "promotion": number(lua + "facts.lua", r"PROMOTION_LEVEL = (\d+)"),
        "house": number("server/config-overrides.lua", r"houseBuyLevel = (\d+)"),
        "weapon": number(lua + "gear.lua", r"MAIN_LEVEL = (\d+)"),
        "first_attack": 1,
        "first_heal": first_heal(),
        "heal_vanguard": first_heals()["V"], "heal_ranger": first_heals()["R"],
        "heal_arcanist": first_heals()["A"], "heal_mystic": first_heals()["M"],
        "bandits": climb("iron2", "level"),
        "gate_level": climb("gate_hound", "level"),
        "gate_party": climb("gate_hound", "party"),
        "axe_level": climb("axe_lord", "level"),
        "axe_party": climb("axe_lord", "party"),
        "oath": number(lua + "oathroom.lua", r"O\.LEVEL = (\d+)"),
        "fc1": number(lua + "first_climb.lua", r'id = "fc1", level = (\d+)'),
        "deathbound": number(lua + "deathgame.lua", r"DEATHBOUND_LEVEL = (\d+)"),
        "camp": number("tools/gen_teasers.py", r"MIN_LEVEL = (\d+)"),
    }


S = r"[^.!?\"<>\n]"  # inside one sentence
CLAIMS = [
    ("pvp", rf"(?:protected|protection){S}{{0,40}}?below level (\d+)"),
    ("pvp", rf"below level (\d+){S}{{0,30}}(?:are protected|cannot attack players|can't attack)"),
    ("free_death", rf"below level (\d+){S}{{0,40}}(?:costs? (?:you )?nothing|nothing lost|spared|lose nothing|no experience)"),
    ("free_death", rf"nothing below level (\d+)"),
    ("free_death", rf"below level (\d+) on the Normal"),
    ("free_death", rf"[Ff]rom level (\d+)(?: on)?,? (?:a death|it) costs"),
    ("free_death", rf"From (\d+): the standard"),
    ("free_death", rf"^Level (\d+): from now on a death costs"),
    ("priest_heal", rf"heals?{S}{{0,30}}free{S}{{0,15}}(?:below|until) level (\d+)"),
    ("house", rf"[Hh]ouses?{S}{{0,60}}level (\d+)"),
    ("house", rf"[Ll]evel (\d+){S}{{0,50}}buy a house"),
    ("promotion", rf"[Ll]evel (\d+){S}{{0,30}}promot"),
    ("promotion", rf"^Level (\d+)! You can be promoted"),
    ("house", rf"^Level (\d+)!{S}*buy a house"),
    ("promotion", rf"[Pp]romot\w*{S}{{0,12}}at level (\d+)"),
    ("weapon", rf"(?:Dorrow|barracks){S}{{0,40}}level (\d+)"),
    ("weapon", rf"Reach level (\d+) and see him at Hearthgate's north gate"),
    ("weapon", rf"[Ll]evel (\d+){S}{{0,30}}(?:ask me for a \{{weapon|real weapon|get your weapon)"),
    # (SP2) the Registrar names each path's own first heal; every other line means "by this level every path has one"
    ("heal_vanguard", rf"second wind to heal{S}{{0,20}}from level (\d+)"),
    ("heal_ranger", rf"field dressing to heal{S}{{0,20}}from level (\d+)"),
    ("heal_arcanist", rf"mending spark to heal{S}{{0,20}}from level (\d+)"),
    ("heal_mystic", rf"dewfall to heal{S}{{0,20}}from level (\d+)"),
    ("first_heal", rf"(?<!second wind to )(?<!field dressing to )(?<!mending spark to )(?<!dewfall to )heal\w*{S}{{0,30}}(?:at|from|by) level (\d+)"),
    ("first_heal", rf"^Level (\d+)! You have learned your first healing"),
    ("first_heal", rf"At level (\d+) you learn %s, which heals"),
    ("bandits", rf"Bandits{S}{{0,40}}before level (\d+)"),
    ("gate_level", rf"Gate Hound{S}{{0,60}}level (\d+)"),
    ("gate_level", rf"[Ll]evel (\d+){S}{{0,60}}Gate Hound"),
    ("gate_party", rf"party of (\d+){S}{{0,40}}Gate Hound"),
    ("gate_party", rf"bring (\d+) or more to face the Gate Hound"),
    ("gate_party", rf"Gate Hound{S}{{0,30}}\((\d+) or more"),
    ("axe_party", rf"party of (\d+){S}{{0,30}}(?:up the Floor 1 labyrinth|Axe-Lord)"),
    ("oath", rf"(?:[Ff]our|4) climbers of level (\d+)"),
    ("fc1", rf"[Ff]rom level (\d+), Archivist Maren"),
    ("deathbound", rf"^Level (\d+) on the Death Game"),
    ("camp", rf"Come back at level (\d+), climber\. The camp"),
]

# Where players read text: NPCs, Lua messages, the website and its generators
SKIP = ("i18n_", "_data.lua", "/tests/", "world_points.lua")


def sources():
    files = list((DATA / "npc").glob("*.lua"))
    files += list((DATA / "lib" / "spirebound").glob("*.lua"))
    files += list((DATA / "scripts").rglob("*.lua"))
    files += [ROOT / "tools" / "gen_site.py", ROOT / "tools" / "wiki_systems.py"]
    files += list((ROOT / "website" / "public").glob("*.html"))
    return [f for f in files if not any(s in f.as_posix() for s in SKIP)]


def strings(path):
    """(line number, text) of each piece of player text: Lua and Python string literals, or HTML text."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".html":
        for n, line in enumerate(text.splitlines(), 1):
            for piece in re.split(r"<[^>]+>", line):
                if piece.strip():
                    yield n, piece
        return
    for n, line in enumerate(text.splitlines(), 1):
        code = line.split("--", 1)[0] if path.suffix == ".lua" and not re.search(r"\"[^\"]*--", line) else line
        if path.suffix == ".py" and code.lstrip().startswith("#"):
            continue
        for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', code):
            yield n, m.group(1)


def first_climb_problems(where):
    """The archivist's "Come back at level N" must name a chapter's real starting level."""
    rel = "server/data-spirebound/lib/spirebound/first_climb.lua"
    text = read(rel)
    levels = {int(x) for x in re.findall(r'\{ id = "fc\d", level = (\d+),', text)}
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"Come back (?:when you reach|at) level (\d+)", line):
            if int(m.group(1)) not in levels:
                out.append(f"{rel}:{n}: says level {m.group(1)}, but no First Climb chapter starts there ({sorted(levels)})")
    return out


def check(list_uncovered=False):
    real = facts()
    problems, uncovered, checked = [], [], 0
    for path in sources():
        rel = path.relative_to(ROOT).as_posix()
        for n, s in strings(path):
            for name in re.findall(r"#([a-z_]+)#", s):
                if name not in real:
                    problems.append(f"{rel}:{n}: #{name}# is not a fact in lib/spirebound/facts.lua")
            covered = set()
            for fact, pattern in CLAIMS:
                for m in re.finditer(pattern, s):
                    said = int(next(g for g in m.groups() if g))
                    covered.add(m.start())
                    checked += 1
                    if said != real[fact]:
                        problems.append(f"{rel}:{n}: says {said} for {fact}, the game uses {real[fact]}: \"{s[:110]}\"")
            if list_uncovered and re.search(r"[Ll]evel \d+", s) and not covered:
                uncovered.append(f"{rel}:{n}: {s[:120]}")
    problems += first_climb_problems(None)
    return problems, uncovered, checked


def selftest():
    good = 'say("Players below level 20 are protected")'
    m = re.search(CLAIMS[1][1], good)
    assert m and m.group(1) == "20", "the PvP claim pattern reads the stated level"
    assert not re.search(CLAIMS[1][1], "the priest heals below level 50"), "a heal line is no PvP claim"
    assert facts()["pvp"] > 0
    print("check_stated_numbers selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    problems, uncovered, checked = check("--list" in sys.argv)
    for line in uncovered:
        print("not checked:", line)
    for p in problems:
        print("WRONG:", p)
    print(f"stated numbers: {checked} checked, {len(problems)} wrong")
    sys.exit(1 if problems else 0)
