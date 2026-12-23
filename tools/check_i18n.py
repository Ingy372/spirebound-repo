#!/usr/bin/env python3
"""Checks the Portuguese and Spanish tables (roadmap 6.3 / 6.3b; tools/gen_i18n.py, tools/i18n_npc_floor1.py and i18n_npc_floor2.py).

  * every translation keeps the English line's {keywords} (players type them in English) and its marks;
  * no English line is written twice;
  * every fixed line of an NPC file listed as done (i18n_npc_floor1.DONE) has a translation, so a changed English line
    can't quietly lose its translation;
  * the Lua tables on disk are the ones the generator writes now.
Prints how many of all NPCs' fixed lines are translated. Exit 1 on a problem.

    python tools/check_i18n.py [--missing <npc file name>]   (--missing lists that NPC's lines still in English)
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
NPC = ROOT / "server" / "data-spirebound" / "npc"

# a whole string literal handed to the player: setMessage(..., "x"), text = "x", say("x", ...) (not "x" .. more)
LINE = re.compile(r'(?:setMessage\(MESSAGE_\w+,\s*|text\s*=\s*|:say\()"((?:[^"\\]|\\.)*)"\s*[,)]'
                  r'|^local [A-Z_]+ = "((?:[^"\\]|\\.)*)"\s*$', re.M)
TABLE = re.compile(r"local [A-Z_]+ = \{\n(.*?)\n\}", re.S)
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')
KEYWORD = re.compile(r"\{[^}]+\}")
MARK = re.compile(r"\|PLAYERNAME\||<\d+>")


def lines_of(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"npcConfig\.voices\s*=\s*\{.*?\n\}", "", text, flags=re.S)   # voices go to everyone, in English
    text = re.sub(r'(?m)^\s*--[^\n]*$', "", text)            # comment lines (tables keep notes in them)
    found = [m.group(1) or m.group(2) for m in LINE.finditer(text)]
    for block in TABLE.finditer(text):   # tables of lines the script picks from (TIPS, LINES...)
        found += [m.group(1) for m in STRING.finditer(block.group(1)) if len(m.group(1).split()) >= 3]
    out = []
    for t in found:
        t = t.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        if t.strip() and not t[0].isspace() and t not in out:   # (" ..." is the tail of a longer line)
            out.append(t)
    return out


def lua_to_regex(pattern: str) -> re.Pattern:
    out, i = "", 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("(.-)", i):
            out += "(.*?)"
            i += 4
        elif c == "%" and i + 1 < len(pattern):
            out += re.escape(pattern[i + 1])
            i += 2
        elif c == "^" and i == 0:
            out += "^"
            i += 1
        elif c == "$" and i == len(pattern) - 1:
            out += "$"
            i += 1
        else:
            out += re.escape(c)
            i += 1
    return re.compile(out, re.S)


def tables():
    import importlib
    import gen_i18n
    importlib.reload(gen_i18n)
    exact = {r[0] for r in gen_i18n.EXACT}
    rules = [lua_to_regex(r[0]) for r in gen_i18n.RULES]
    return gen_i18n, exact, rules


def _known(text: str, exact, rules) -> bool:
    return text in exact or any(r.match(text) for r in rules)


def sentences(text: str) -> list[str]:
    """The library's split (SpireI18n.sentences): after . ! or ? and a space."""
    out, start = [], 0
    for m in re.finditer(r"[.!?] ", text):
        out.append(text[start:m.start() + 1])
        start = m.end()
    return out + [text[start:]]


def translated(line: str, exact, rules) -> bool:
    if line in exact:
        return True
    sample = line.replace("|PLAYERNAME|", "Ana Lima")   # the library fills the name in before the line is sent
    sample = re.sub(r"#[a-z_]+#", "12", sample)           # SpireFacts.fill puts the level in (lib/spirebound/facts.lua)
    if _known(sample, exact, rules):
        return True
    parts = sentences(sample)   # a line built of known parts, as SpireI18n.translate tries it
    if not 2 <= len(parts) <= 16:
        return False
    ok = [True] + [False] * len(parts)
    for i in range(1, len(parts) + 1):
        ok[i] = any(ok[j] and _known(" ".join(parts[j:i]), exact, rules) for j in range(i))
    return ok[-1]


def problems() -> list[str]:
    import gen_i18n as F   # both floors' rows and done lists (tools/i18n_npc_floor1.py, i18n_npc_floor2.py)
    out = []
    seen = set()
    for en, pt, es in F.NPC_ROWS:
        if en in seen:
            out.append(f"written twice: {en[:70]}")
        seen.add(en)
        for lang, tr in (("pt", pt), ("es", es)):
            if sorted(KEYWORD.findall(en)) != sorted(KEYWORD.findall(tr)):
                out.append(f"{lang}: the keywords differ from the English in: {en[:70]}")
            if sorted(set(MARK.findall(en))) != sorted(set(MARK.findall(re.sub(r"<t(\d+)>", r"<\1>", tr)))):
                out.append(f"{lang}: the marks differ from the English in: {en[:70]}")
    _g, exact, rules = tables()
    for name in F.NPC_DONE:
        path = NPC / f"{name}.lua"
        if not path.exists():
            out.append(f"{name}: listed as done, but there is no such NPC file")
            continue
        for line in lines_of(path):
            if not translated(line, exact, rules):
                out.append(f"{name}: no translation for: {line[:90]}")
    return out


def coverage():
    _g, exact, rules = tables()
    total = done = 0
    for path in sorted(NPC.glob("*.lua")):
        for line in lines_of(path):
            total += 1
            done += translated(line, exact, rules)
    return done, total


ENGLISH_THOUSANDS = re.compile(r"\d,\d{3}(?!\d)")


def number_problems(files):
    """Portuguese and Spanish write 4.950, not 4,950 (2026-12-23, seen in the client in Miller Agna's offer). Numbers the
    game fills in are changed by SpireI18n.numbers, which SpireI18n.translate runs on every translated line; this makes sure
    that is still so, and that no translation writes a fixed number the English way."""
    out = []
    lib = (ROOT / "server/data-spirebound/lib/spirebound/i18n.lua").read_text(encoding="utf-8")
    if "function SpireI18n.numbers" not in lib or "SpireI18n.numbers(lang, out)" not in lib:
        out.append("SpireI18n.translate no longer runs SpireI18n.numbers: Portuguese and Spanish would show 4,950")
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            strings = re.findall(r'"((?:[^"\\]|\\.)*)"', line)
            if len(strings) >= 2 and ENGLISH_THOUSANDS.search(strings[-1]):
                out.append(f"{f.name}:{n}: a number written the English way in a translation: {strings[-1][:80]!r}")
    return out


def main():
    if "--missing" in sys.argv:
        name = sys.argv[sys.argv.index("--missing") + 1]
        _g, exact, rules = tables()
        for line in lines_of(NPC / f"{name.removesuffix('.lua')}.lua"):
            if not translated(line, exact, rules):
                print(line)
        return
    probs = problems()
    files = [ROOT / "server/data-spirebound/lib/spirebound" / f"i18n_{lang}.lua" for lang in ("pt", "es")]
    before = [f.read_bytes() if f.exists() else b"" for f in files]
    fresh = subprocess.run([sys.executable, str(ROOT / "tools" / "gen_i18n.py")], capture_output=True, text=True)
    stale = [f.read_bytes() if f.exists() else b"" for f in files] != before
    if fresh.returncode or stale:
        probs.append("the Lua tables differ from what tools/gen_i18n.py writes now (run it and commit both)")
    probs += number_problems(files)
    for p in probs:
        print("PROBLEM:", p)
    done, total = coverage()
    print(f"check_i18n: {done} of {total} fixed NPC lines translated into Portuguese and Spanish; {len(probs)} problems")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
