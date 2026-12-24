#!/usr/bin/env python3
"""Portuguese and Spanish for the bosses' yells (the telegraphed mechanics, design
docs/superpowers/specs/2026-12-23-boss-mechanics-floors-1-2-design.md), and the sweep that finds a yell still in English.

A boss yells through SpireBoss.yell(boss, "text") or a telegraph's yell = "text" (lib/spirebound/bosses.lua), which
sends every listener the line in their own language. ROWS are merged into tools/gen_i18n.py's tables like
tools/i18n_moderation.py's rows (names stay English, Q159: the Gate Hound is the Gate Hound in every language).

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
    ("Guards! To me!", "Guardas! A mim!", "¡Guardias! ¡A mí!"),
    ("Enough! Face the blade!", "Chega! Encarem a lâmina!", "¡Basta! ¡Enfrentad la hoja!"),
    # the Gate Hound
    ("The Gate Hound howls!", "O Gate Hound uiva!", "¡El Gate Hound aúlla!"),
    ("The Gate Hound crouches to spring!", "O Gate Hound se agacha para saltar!", "¡El Gate Hound se agazapa para saltar!"),
    ("Fire wells up round the Gate Hound!", "Fogo brota ao redor do Gate Hound!", "¡El fuego brota alrededor del Gate Hound!"),
    ("The Gate Hound calls its pack!", "O Gate Hound chama sua matilha!", "¡El Gate Hound llama a su manada!"),
    # the Horn Brute
    ("The Horn Brute lowers its horns at <1>!", "O Horn Brute abaixa os chifres para <1>!", "¡El Horn Brute baja los cuernos hacia <1>!"),
    ("The Horn Brute rears up! Spread out!", "O Horn Brute empina! Espalhem-se!", "¡El Horn Brute se encabrita! ¡Separaos!"),
    ("The Horn Brute crashes into the rock and staggers!", "O Horn Brute bate na rocha e cambaleia!", "¡El Horn Brute choca contra la roca y se tambalea!"),
    ("The Horn Brute bellows! The herd comes running!", "O Horn Brute berra! A manada vem correndo!", "¡El Horn Brute brama! ¡La manada llega corriendo!"),
    ("The Horn Brute paws the ground! Get in close!", "O Horn Brute raspa o chão! Cheguem perto!", "¡El Horn Brute patea el suelo! ¡Acercaos!"),
    ("The Sluice Warden drags the water back! Get in close!", "O Sluice Warden puxa a água de volta! Cheguem perto!", "¡El Sluice Warden arrastra el agua de vuelta! ¡Acercaos!"),
    ("Old Tusk lowers his tusks!", "Old Tusk abaixa as presas!", "¡Old Tusk baja los colmillos!"),
    ("Hollowfang crouches to pounce!", "Hollowfang se agacha para saltar!", "¡Hollowfang se agacha para saltar!"),
    ("The Briar Mother's thorns rise! Get in close!", "Os espinhos da Briar Mother se erguem! Cheguem perto!", "¡Las espinas de la Briar Mother se alzan! ¡Acercaos!"),
    ("The Drowned Warden calls the tide! Get in close!", "O Drowned Warden chama a maré! Cheguem perto!", "¡El Drowned Warden llama a la marea! ¡Acercaos!"),
    ("Ironpurse scatters caltrops!", "Ironpurse espalha estrepes!", "¡Ironpurse esparce abrojos!"),
    ("The Unfinished starts to come apart! Get away!", "O Unfinished começa a se desfazer! Afastem-se!", "¡El Unfinished empieza a deshacerse! ¡Alejaos!"),
    ("Greymane howls!", "Greymane uiva!", "¡Greymane aúlla!"),
    ("The Hive Regent sends out the swarm!", "A Hive Regent solta o enxame!", "¡La Hive Regent suelta el enjambre!"),
    ("Scarback whistles for an ambush!", "Scarback assobia para uma emboscada!", "¡Scarback silba para una emboscada!"),
    ("The Old Bellwether lowers its head!", "O Old Bellwether abaixa a cabeça!", "¡El Old Bellwether baja la cabeza!"),
    ("Sunscale flares! Get in close!", "Sunscale brilha em chamas! Cheguem perto!", "¡Sunscale resplandece! ¡Acercaos!"),
    ("Silt boils up under your feet!", "O lodo ferve sob os seus pés!", "¡El limo hierve bajo vuestros pies!"),
    ("The crown's shadow spreads! Get in close!", "A sombra da coroa se espalha! Cheguem perto!", "¡La sombra de la corona se extiende! ¡Acercaos!"),
    ("The Horn Brute's eyes go red!", "Os olhos do Horn Brute ficam vermelhos!", "¡Los ojos del Horn Brute se vuelven rojos!"),
    # the Crowned Aurochs
    ("The Crowned Aurochs lowers its crown at <1>!", "O Crowned Aurochs abaixa a coroa para <1>!", "¡El Crowned Aurochs baja la corona hacia <1>!"),
    ("The Crowned Aurochs bellows for its herd! While they stand, it cannot be hurt as easily.",
     "O Crowned Aurochs berra por sua manada! Enquanto ela estiver de pé, ele não pode ser ferido tão facilmente.",
     "¡El Crowned Aurochs brama llamando a su manada! Mientras sigan en pie, no se le puede herir tan fácilmente."),
    ("The herd stampedes from the west! Find a clear row!", "A manada dispara do oeste! Achem uma fileira livre!", "¡La manada estampida desde el oeste! ¡Buscad una fila libre!"),
    ("The herd stampedes from the north! Find a clear lane!", "A manada dispara do norte! Achem uma coluna livre!", "¡La manada estampida desde el norte! ¡Buscad un carril libre!"),
    ("The crown cracks! The Crowned Aurochs goes wild!", "A coroa racha! O Crowned Aurochs enlouquece!", "¡La corona se agrieta! ¡El Crowned Aurochs enloquece!"),
    ("The cracked crown splits the ground! Step in behind the ring!", "A coroa rachada parte o chão! Entrem atrás do anel!", "¡La corona agrietada parte el suelo! ¡Entrad tras el anillo!"),
    # the Underkeep
    ("The Sluice Warden opens the sluice!", "O Sluice Warden abre a comporta!", "¡El Sluice Warden abre la compuerta!"),
    ("The Drain Matron spits drain sickness at <1>!", "A Drain Matron cospe a doença do dreno em <1>!", "¡La Drain Matron escupe la enfermedad del desagüe a <1>!"),
]
ITEMS = []

YELL = re.compile(r'(?:SpireBoss\.yell\(\s*[^,]+,\s*|\byell\s*=\s*(?:[^",\n]*\band\s+)?)"((?:[^"\\]|\\.)+)"')


# the Floor 1 and 2 boss scripts: every monster yell in them (boss:say(..., TALKTYPE_MONSTER_YELL)), as the players read it
BOSS_FILES = ("bosses_floor1.lua", "bosses_floor2.lua", "underkeep_bosses.lua", "boss_one_mech.lua")
SAY = re.compile(r'\bsay\(\s*((?:[^()]|\([^()]*\))+?),\s*TALKTYPE_MONSTER_YELL\s*\)', re.S)
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')


def spoken(expr: str) -> list[str]:
    """The lines a say() argument can produce: literals kept, anything else a mark <1>, <2>...;
    'cond and "A" or "B"' gives both; a table of literals indexed ({ "A", "B" })[i] gives each."""
    expr = expr.strip()
    m = re.fullmatch(r'\(\{(.*)\}\)\[[^\]]+\]', expr, re.S)
    if m:
        return [x.replace('\\"', '"') for x in LIT.findall(m.group(1))]
    m = re.fullmatch(r'[^"]*?\band\s+(".*?")\s+or\s+(".*")', expr, re.S)
    if m:
        return spoken(m.group(1)) + spoken(m.group(2))
    out, n = [], 0
    for part in re.split(r'\.\.', expr):
        part = part.strip()
        lm = re.fullmatch(LIT.pattern, part)
        if lm:
            out.append(lm.group(1).replace('\\"', '"'))
        else:
            n += 1
            out.append(f"<{n}>")
    return ["".join(out)] if out and any(not x.startswith("<") for x in out) else []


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
        if name in BOSS_FILES or name == "planted.lua":
            for m in SAY.finditer(src):
                for line in spoken(m.group(1)):
                    out.setdefault(line, []).append(name)
    return out


def sweep(texts=None, rows=None) -> list[str]:
    have = {r[0] for r in (ROWS if rows is None else rows)}
    return [f"{t!r} ({', '.join(sorted(set(fs)))})" for t, fs in sorted(yells(texts).items()) if t not in have]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "sweep"
    if cmd == "selftest":
        bad = sweep({"planted.lua": 'SpireBoss.yell(boss, "Planted yell!")\nSpireBoss.telegraph(id, { yell = "Kept yell!" })\nx = { yell = w == 0 and "Planted two!" or nil }\nboss:say("Planted " .. who .. " three!", TALKTYPE_MONSTER_YELL)'},
                    rows=[("Kept yell!", "x", "y")])
        assert bad == ["'Planted <1> three!' (planted.lua)", "'Planted two!' (planted.lua)", "'Planted yell!' (planted.lua)"], bad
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
