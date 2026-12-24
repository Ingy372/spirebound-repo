#!/usr/bin/env python3
"""FB13: run the client's SpireWords.rewrite (client/modules/game_spirebound_words/words.lua) on the lines a death can
send, with a real Lua (lua5.1 on Linux or WSL; OTClient's LuaJIT speaks 5.1), and fail if a Tibia blessing name or the
engine's line survives. Run by the boot test; also `python tools/check_client_words.py`."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / "client/modules/game_spirebound_words/words.lua"
NAMES = ("Twist Of Fate", "Wisdom Of Solitude", "Spark Of The Phoenix", "Fire Of The Suns", "Spiritual Shielding",
         "Embrace Of Tibia", "Heart Of The Mountain", "Hearth Of The Mountain", "Blood Of The Mountain", "Adventurer")
CASES = [
    ("You were blessed with Twist Of Fate, The Wisdom Of Solitude, The Spark Of The Phoenix, The Fire Of The Suns, The Spiritual "
     "Shielding, The Embrace Of Tibia, Hearth Of The Mountain, and Blood Of The Mountain.", "en",
     "You were protected by 8 blessings."),   # the engine's own line, word for word as the client received it (FB13)
    ("You were blessed with Twist Of Fate, Wisdom Of Solitude, Spark Of The Phoenix, Fire Of The Suns, Spiritual Shielding, "
     "The Embrace Of Tibia, Hearth Of The Mountain and Blood Of The Mountain.", "en", "You were protected by 8 blessings."),
    ("You were blessed with Twist Of Fate and Wisdom Of Solitude", "pt", "Você estava protegido por 2 bênçãos."),
    ("You were blessed with The Embrace Of Tibia.", "es", "Estabas protegido por 1 bendición."),
    ("You lost 415 experience.", "en", "You lost 415 experience."),
    ("You are dead.", "en", "You are dead."),
    # the engine's plain-attack line has a double space (first-hour play, 2026-12-23)
    ("A rat loses 3 hitpoints due to your  attack.", "en", "A rat loses 3 hitpoints due to your attack."),
    ("A rat loses 9 hitpoints due to your attack.", "en", "A rat loses 9 hitpoints due to your attack."),
]


def lua():
    for exe in ("lua5.1", "lua", "luajit"):
        if shutil.which(exe):
            return [exe]
    if shutil.which("wsl"):
        return ["wsl", "-u", "root", "--", "lua5.1"]
    return None


def main():
    exe = lua()
    if not exe:
        print("check_client_words: no Lua found (lua5.1, or WSL's); skipped")
        return 0
    src = WORDS.read_text(encoding="utf-8")
    lines = []
    for text, lang, _want in CASES:
        lines.append("io.write(SpireWords.rewrite(%s, %s), '\\n')" % (lua_str(text), lua_str(lang)))
    prog = src + "\n" + "\n".join(lines) + "\n"
    out = subprocess.run(exe + ["-"], input=prog.encode("utf-8"), capture_output=True)
    if out.returncode != 0:
        print("check_client_words: Lua failed:", out.stderr.decode("utf-8", "replace"))
        return 1
    got = out.stdout.decode("utf-8").splitlines()
    bad = []
    for (text, lang, want), g in zip(CASES, got):
        if g != want:
            bad.append(f"{text[:50]!r} ({lang}): got {g!r}, want {want!r}")
        if any(n in g for n in NAMES) or g.startswith("You were blessed"):
            bad.append(f"a Tibia blessing name survives: {g!r}")
    if len(got) != len(CASES):
        bad.append(f"{len(got)} answers for {len(CASES)} cases")
    if bad:
        print("check_client_words:\n  " + "\n  ".join(bad))
        return 1
    print(f"check_client_words: {len(CASES)} death lines, no Tibia blessing name left")
    return 0


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


if __name__ == "__main__":
    sys.exit(main())
