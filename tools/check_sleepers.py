#!/usr/bin/env python3
"""No text a player can read gives a sleeper away (SP2, docs/superpowers/specs/2026-12-21-spell-progression-design.md 4).

Jay, 2026-12-21: "the player will have to be sharp and notice it. the game shouldnt point it out." A few spell unlocks
quietly make an older hunting ground the better one for a while. Which ones, and where, is written in one place only:
the design's own table, which this tool reads. It fails when, in anything a player can read (the website and wiki, NPC
talk, the game's own messages and hints, the Journal, the client's texts, the translations):

  * one of those spells is named close to the ground it wakes (within a few lines).

(The word "sleeper" itself is not looked for here: the game's own stories use it for other things. The testers' files
may not use it: tools/nightrun/spellkit.py.)

    python tools/check_sleepers.py             scan everything, list what gives one away (exit 1 if anything does)
    python tools/check_sleepers.py --selftest  the check really fails on a planted line

Also run on every built page by tools/gen_wiki.py --check and tools/gen_site.py --check.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "docs" / "superpowers" / "specs" / "2026-12-21-spell-progression-design.md"
WINDOW = 400            # characters of plain text: about a paragraph, or a few rows of a table
# everything a player can read
SOURCES = ["website/public/**/*.html", "website/public/wiki/data/*.json", "server/data-spirebound/npc/*.lua",
           "server/data-spirebound/scripts/spirebound/*.lua", "server/data-spirebound/lib/spirebound/*.lua",
           "server/data-spirebound/monster/**/*.lua", "client/modules/game_spirebound/*.lua", "client/modules/game_spelllist/*",
           "client/modules/gamelib/spells.lua", "BESTIARY.md", "FLOOR1.md"]
SKIP_WORDS = {"The", "And", "Fields"}


def pairs(text=None):
    """[(spell, [names of the ground it wakes])] from the design's table."""
    text = text or DESIGN.read_text(encoding="utf-8")
    part = text[text.index("## 4. Sleepers"):]
    part = part[:part.index("\n## 5.")]
    out = []
    for line in part.splitlines():
        m = re.match(r"\| (?:Arcanist|Mystic|Ranger|Vanguard) \| ([A-Z][A-Za-z' ]+), \d+ \|[^|]*\| \*\*([^*]+)\*\*", line)
        if m:
            names = [n for n in re.findall(r"[A-Z][a-z]+(?:[ -][A-Z][a-z]+)*", m.group(2).replace("'s", ";")) if n not in SKIP_WORDS]
            names = [re.sub(r"^The ", "", n) for n in names]
            out.append((m.group(1).strip(), [n for n in names if len(n) > 4]))
    return out


def plain(text, suffix=""):
    if suffix in (".html", ".json"):
        text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    return re.sub(r"\s+", " ", text)


def giveaways(text, table=None):
    """What in this plain text gives a sleeper away: ["<spell> is named near <ground>", ...]."""
    table = table if table is not None else pairs()
    low = text.lower()
    out = []
    for spell, grounds in table:
        for m in re.finditer(r"(?<![a-z])" + re.escape(spell.lower()) + r"(?![a-z])", low):
            near = low[max(0, m.start() - WINDOW):m.end() + WINDOW]
            for g in grounds:
                if g.lower() in near and f"{spell} is named near {g}" not in out:
                    out.append(f"{spell} is named near {g}")
    return out


def scan(root=ROOT):
    table, out = pairs(), []
    for pat in SOURCES:
        for f in sorted(root.glob(pat)):
            if f.is_file() and "/tests/" not in f.as_posix():
                for g in giveaways(plain(f.read_text(encoding="utf-8", errors="replace"), f.suffix), table):
                    out.append(f"{f.relative_to(root).as_posix()}: {g}")
    return out


def selftest() -> bool:
    table = pairs()
    ok = len(table) == 12 and all(g for _s, g in table)
    if not ok:
        print(f"check_sleepers: the design's table gave {len(table)} rows with grounds, 12 expected")
    spell, grounds = table[0]
    told = f"Tip: once you have {spell}, go back to {grounds[0]} for a few levels."
    apart = f"{spell} hits several monsters at once. " + "x " * 400 + f"{grounds[0]} is west of town."
    if not giveaways(told, table) or giveaways(apart, table) or giveaways(spell.lower().replace(" ", "") + " " + grounds[0], table):
        print("check_sleepers: the self-test did not behave (a planted tip must fail, names far apart must pass)")
        ok = False
    return ok


def main() -> int:
    if "--selftest" in sys.argv:
        good = selftest()
        print("check_sleepers selftest:", "ok" if good else "FAILED")
        return 0 if good else 1
    found = scan()
    for p in found:
        print("  " + p)
    print(f"check_sleepers: {len(pairs())} kept quiet, {len(found)} place(s) that give one away")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
