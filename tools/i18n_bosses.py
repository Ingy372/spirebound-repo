#!/usr/bin/env python3
"""Portuguese and Spanish for the bosses' yells (the telegraphed mechanics, design
docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md), and the sweep that finds a yell still in English.

A boss yells through SpireBoss.yell(boss, "text") or a telegraph's yell = "text" (lib/spirebound/bosses.lua), which
sends every listener the line in their own language. ROWS are merged into tools/gen_i18n.py's tables like
tools/i18n_moderation.py's rows (names stay English, Q159).

    python tools/i18n_bosses.py sweep      every yell written in the scripts has a row here; exit 1 if one has none
    python tools/i18n_bosses.py selftest   plants an untranslated yell and proves the sweep reports it
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [ROOT / "server/data-spirebound/scripts/spirebound", ROOT / "server/data-spirebound/lib/spirebound"]

ROWS = [
    # the Axe-Lord of the Stair
    ("Come closer!", "Cheguem mais perto!", "¡Acercaos!"),
    ("Stand back from the blade!", "Afastem-se da lâmina!", "¡Apartaos de la hoja!"),
    ("Down the stair!", "Escada abaixo!", "¡Escalera abajo!"),
]
ITEMS = []

YELL = re.compile(r'(?:SpireBoss\.yell\(\s*[^,]+,\s*|\byell\s*=\s*(?:[^",\n]*\band\s+)?)"((?:[^"\\]|\\.)+)"')


def yells(texts: dict[str, str] | None = None) -> dict[str, list[str]]:
    """{yell text: [files]} for every literal yell in the scripts (texts: {file name: source} for the selftest)."""
    if texts is None:
        texts = {}
        for d in SCRIPTS:
            for f in sorted(d.rglob("*.lua")):
                if "tests" in f.parts or f.name.startswith("i18n_"):
                    continue
                texts[f.name] = f.read_text(encoding="utf-8", errors="replace")
    out: dict[str, list[str]] = {}
    for name, src in texts.items():
        src = re.sub(r"^\s*--.*$", "", src, flags=re.M)   # comments name the form, not a yell
        for m in YELL.finditer(src):
            out.setdefault(m.group(1).replace('\\"', '"'), []).append(name)
    return out


def sweep(texts=None, rows=None) -> list[str]:
    have = {r[0] for r in (ROWS if rows is None else rows)}
    return [f"{t!r} ({', '.join(sorted(set(fs)))})" for t, fs in sorted(yells(texts).items()) if t not in have]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "sweep"
    if cmd == "selftest":
        bad = sweep({"planted.lua": 'SpireBoss.yell(boss, "Planted yell!")\nSpireBoss.telegraph(id, { yell = "Kept yell!" })\nx = { yell = w == 0 and "Planted two!" or nil }'},
                    rows=[("Kept yell!", "x", "y")])
        assert bad == ["'Planted two!' (planted.lua)", "'Planted yell!' (planted.lua)"], bad
        assert all(len(r) == 3 and r[1] and r[2] for r in ROWS), "every row has Portuguese and Spanish"
        print("i18n_bosses selftest: ok (the planted yell was reported, the translated one was not)")
        return 0
    found = yells()
    bad = sweep()
    for b in bad:
        print("untranslated yell:", b)
    print(f"i18n_bosses: {len(found)} yells, {len(bad)} untranslated")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
