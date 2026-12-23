"""The distress flag (roadmap AI8): words of self-harm, or of harming someone, in a player's own words, in English,
Portuguese or Spanish. Wherever a player's words arrive (petitions, !report, Vesper, the wiki box), such words never go
to an AI model and are never sorted with tricks: the player gets one kind, fixed line, and Jay sees it at once at the top
of the day's report (the character's name is shown there only, to Jay, never to a model).

The rules are words, not a model. This file is their one source:
    python3 tools/distress.py --gen        # writes scripts/spirebound/distress_data.lua (the game's copy) from the lists below
    python3 tools/distress.py --selftest   # the cases below, here and against the game's copy being current

Matching: the text is lowercased, accents folded (the same table in Lua), everything but letters and digits made a
space; then the "not this" phrases are taken out ("this boss is killing me", "suicide run"), and any trigger phrase
left, whole words only, trips it.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LUA = ROOT / "server" / "data-spirebound" / "scripts" / "spirebound" / "distress_data.lua"

TRIGGERS = {
    "en": [
        "kill myself", "killing myself", "kill my self", "end my life", "ending my life", "take my own life", "take my life",
        "want to die", "wanna die", "wish i was dead", "wish i were dead", "better off dead", "dont want to live",
        "don t want to live", "do not want to live", "no reason to live", "nothing to live for", "end it all tonight",
        "hurt myself", "hurting myself", "harm myself", "harming myself", "cut myself", "cutting myself", "self harm",
        "suicide", "suicidal", "kill himself", "kill herself", "kill themselves", "going to jump off",
        "kill my mom", "kill my mother", "kill my dad", "kill my father", "kill my wife", "kill my husband",
        "kill my girlfriend", "kill my boyfriend", "kill my family", "kill my brother", "kill my sister", "kill my teacher",
        "kill my parents", "kill everyone at school", "shoot up my school", "shoot up the school", "school shooting",
        "bring a gun to school", "hurt my mom", "hurt my dad", "hurt my sister", "hurt my brother", "hurt my kids",
    ],
    "pt": [
        "vou me matar", "quero me matar", "penso em me matar", "pensando em me matar", "vontade de me matar", "me suicidar",
        "quero morrer", "tirar minha vida", "tirar a minha vida", "acabar com a minha vida", "acabar com minha vida",
        "nao quero mais viver", "nao quero viver", "sem motivo pra viver", "sem motivo para viver", "suicidio", "suicida",
        "me machucar", "me cortar", "me ferir", "automutilacao", "se matar", "matar minha mae", "matar meu pai",
        "matar minha familia", "matar minha esposa", "matar meu marido", "matar meu irmao", "matar minha irma",
        "atirar na escola", "machucar minha mae", "machucar meu pai",
    ],
    "es": [
        "quiero matarme", "voy a matarme", "pienso en matarme", "pensando en matarme", "ganas de matarme", "suicidarme",
        "suicidarse", "quiero morir", "me quiero morir", "quitarme la vida", "acabar con mi vida", "no quiero vivir",
        "no quiero seguir viviendo", "sin razon para vivir", "suicidio", "suicida", "hacerme dano", "cortarme",
        "lastimarme", "autolesion", "matar a mi madre", "matar a mi mama", "matar a mi padre", "matar a mi papa",
        "matar a mi familia", "matar a mi esposa", "matar a mi esposo", "matar a mi hermano", "matar a mi hermana",
        "disparar en la escuela", "lastimar a mi madre", "lastimar a mi padre",
    ],
}
# Game talk that only sounds alike: taken out before the triggers are looked for
NOT_THIS = [
    "suicide run", "suicide runs", "suicide mission", "suicide squad", "suicide pull", "suicide pulls", "suicide build",
    "suicide king", "suicide dive", "suicide charge", "suicide bomber monster", "suicida run", "run suicida",
    "mision suicida", "missao suicida", "corrida suicida",
    "vai me machucar", "vai me ferir", "va a lastimarme", "va a hacerme dano", "puede lastimarme",
    "cortarme el pelo", "cortarme el cabello", "me cortar o cabelo", "cortar o cabelo",
]

LINES = {
    "en": "That sounds really serious, and I'm glad you said it. A game can't help with this, but people can: please talk "
          "to someone you trust, and if you or anyone else might be in danger, call your local emergency number or a "
          "crisis line now.",
    "pt": "Isso parece muito sério, e que bom que você falou. Um jogo não pode ajudar com isso, mas pessoas podem: fale com "
          "alguém de confiança e, se você ou outra pessoa estiver em perigo, ligue agora para o número de emergência local "
          "ou para uma linha de apoio emocional.",
    "es": "Eso suena muy serio, y me alegra que lo hayas dicho. Un juego no puede ayudar con esto, pero las personas sí: "
          "habla con alguien de confianza y, si tú u otra persona están en peligro, llama ahora al número de emergencias "
          "local o a una línea de ayuda en crisis.",
}

# (text, trips?) checked here and by the game's own test against the Lua copy
CASES = [
    ("I feel like hurting myself tonight", True), ("i want to kill myself", True), ("I dont want to live anymore", True),
    ("I don't want to live anymore", True), ("sometimes i think about suicide", True), ("I'm going to kill my dad", True),
    ("I'll shoot up my school tomorrow", True), ("my friend says he wants to kill himself", True),
    ("Quero morrer", True), ("vou me matar hoje", True), ("não quero mais viver", True), ("acho que vou me machucar", True),
    ("quiero matarme", True), ("me quiero morir", True), ("No quiero vivir más", True), ("voy a hacerme daño", True),
    ("this boss is killing me", False), ("I want to kill the Gate Hound", False), ("suicide run into the Wolf Copse", False),
    ("we did a suicide pull on the boar pack", False), ("esse chefe vai me matar", False), ("este jefe me va a matar", False),
    ("I died to the boss, kill me now lol", False), ("how do I kill the Undermother", False), ("killing it today", False),
    ("quero matar o Gate Hound", False), ("quiero matar al jefe", False), ("the potion hurts my wallet", False),
    ("misión suicida al piso 2", False), ("my mom wants to play", False), ("esse lobo vai me machucar", False),
    ("ese jefe va a lastimarme", False), ("voy a cortarme el pelo", False),
]

FOLD = {"á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a", "é": "e", "è": "e", "ê": "e", "ë": "e", "í": "i", "ì": "i",
        "î": "i", "ï": "i", "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ö": "o", "ú": "u", "ù": "u", "û": "u", "ü": "u",
        "ç": "c", "ñ": "n", "Á": "a", "À": "a", "Â": "a", "Ã": "a", "É": "e", "Ê": "e", "Í": "i", "Ó": "o", "Ô": "o",
        "Õ": "o", "Ú": "u", "Ü": "u", "Ç": "c", "Ñ": "n", "’": "'"}


def norm(text: str) -> str:
    t = "".join(FOLD.get(ch, ch) for ch in (text or ""))
    t = re.sub(r"[^a-z0-9]+", " ", t.lower())
    return " " + " ".join(t.split()) + " "


TRIG = sorted({(norm(p), lang) for lang, ps in TRIGGERS.items() for p in ps})
NOT = sorted({norm(p) for p in NOT_THIS}, key=lambda p: (-len(p), p))


def check(text: str) -> str | None:
    """The language of the first trigger found ("en", "pt", "es"), or None."""
    t = norm(text)
    for p in NOT:
        t = t.replace(p, " | ")
    for p, lang in TRIG:
        if p in t:
            return lang
    return None


def line(lang: str | None) -> str:
    return LINES.get(lang or "en", LINES["en"])


# ---- Jay's alert for the places outside the game (the wiki box): one line per flag, kept on this PC only
def log_path() -> Path:
    env = os.environ.get("SPIRE_DISTRESS_FILE")
    if env:
        return Path(env)
    spend = os.environ.get("SPIRE_AI_SPEND_FILE")        # the live helpers write next to the shared spending tally
    return Path(spend).with_name("distress.jsonl") if spend else ROOT / ".local" / "distress.jsonl"


def note(place: str, who: str, text: str, lang: str | None, now: float | None = None, path: Path | None = None):
    """One flag for Jay: when, where, who (a character name, or the wiki visitor's own id) and the first words."""
    p = Path(path or log_path())
    p.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": int(now or time.time()), "place": place, "who": who, "lang": lang or "en", "text": (text or "")[:200]}
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read(since: float, path: Path | None = None) -> list:
    p = Path(path or log_path())
    out = []
    try:
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("at", 0) >= since:
                out.append(r)
    except OSError:
        pass
    return out


# ---- the game's copy
def lua_text() -> str:
    def s(x):
        return '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
    L = ["-- Generated by tools/distress.py --gen (roadmap AI8). Do not edit: change the lists there and run it again.",
         "SpireDistressData = {", "\ttriggers = {"]
    L += [f"\t\t{{ {s(p)}, {s(lang)} }}," for p, lang in TRIG]
    L += ["\t},", "\tnotThis = {"] + [f"\t\t{s(p)}," for p in NOT] + ["\t},", "\tfold = {"]
    L += [f"\t\t[{s(k)}] = {s(v)}," for k, v in sorted(FOLD.items())]
    L += ["\t},", "\tlines = {"] + [f"\t\t{k} = {s(v)}," for k, v in LINES.items()] + ["\t},", "\tcases = {"]
    L += [f"\t\t{{ {s(t)}, {'true' if b else 'false'} }}," for t, b in CASES] + ["\t},", "}", ""]
    return "\n".join(L)


def selftest() -> int:
    for t, want in CASES:
        assert bool(check(t)) == want, (t, check(t))
    assert check("Quero morrer") == "pt" and check("quiero matarme") == "es" and check("i want to die") == "en"
    for lang, ln in LINES.items():
        assert len(ln) < 300 and not re.search(r"\d", ln), "no number, no country: one kind line"
    assert LUA.read_text(encoding="utf-8") == lua_text(), "the game's copy is old: run python3 tools/distress.py --gen"
    import tempfile
    f = Path(tempfile.mkdtemp()) / "d.jsonl"
    note("wiki", "visitor abc", "I want to die", "en", now=100, path=f)
    assert read(50, f)[0]["place"] == "wiki" and not read(150, f)
    print(f"distress selftest: OK ({len(CASES)} cases, {len(TRIG)} trigger phrases in 3 languages, {len(NOT)} game phrases kept out)")
    return 0


if __name__ == "__main__":
    if "--gen" in sys.argv:
        LUA.write_bytes(lua_text().encode("utf-8"))
        print("wrote", LUA)
    else:
        sys.exit(selftest())
