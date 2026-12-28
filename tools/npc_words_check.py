"""Every {word} an NPC highlights must be a word that NPC hears.

(2026-12-28, found by the guided play test: Ascendant Veyra said "climbers may be {promoted} here" and listened for
"promot". The game's word check, MsgContains, hears whole words only, so nobody could be promoted; {marks}, {cooking}
and {blessings} were silent in the same way.) This lists a highlighted word that holds a word the NPC listens for but is
not itself heard: a half word, or a plural, given to MsgContains.

    python tools/npc_words_check.py            the check (run by tools/test_boot.sh)
    python tools/npc_words_check.py --plant    proves it catches a half word
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# words that only happen to hold another word: heard another way
FINE = {("registrar.lua", "normal"): "the modes are matched by their own names"}


def deaf_words(text, name=""):
    """Pure: the highlighted words in an NPC's script that it does not hear, with the word that was meant."""
    code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("--"))
    heard = {k.lower() for k in re.findall(r'MsgContains\(\s*[^,()]+(?:\(\))?\s*,\s*"([^"]+)"', code)}
    loose = {k.lower() for k in re.findall(r':find\(\s*"([a-z ]+)"', code)}
    out = []
    for word in sorted({w.lower() for w in re.findall(r"\{([A-Za-z][A-Za-z '-]{1,30})\}", code)}):
        if (name, word) in FINE or any(k in word for k in loose):
            continue
        if any(re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", word) for k in heard):
            continue
        # "say {bounty} <amount> <name>": a click on the word says it alone, and that needs an answer too
        if re.search(r"\{" + re.escape(word) + r"\} <", code, re.I) and not re.search(
                r'(lower|msg) == "' + re.escape(word) + r'"|match\("\^%s\*' + re.escape(word[:-1]), code):
            out.append((word, word + " <...>"))
            continue
        half = sorted(k for k in heard if k in word)
        if half:
            out.append((word, half[0]))
    return out


def main():
    if "--plant" in sys.argv:
        got = deaf_words('say("be {promoted}, or see the {board}") MsgContains(msg, "promot") MsgContains(msg, "board")')
        print("caught:", got)
        more = deaf_words('say("say {found} <name>") local n = msg:match("^found%s+(.+)$")')
        print("caught:", more)
        return 0 if got == [("promoted", "promot")] and more == [("found", "found <...>")] else 1
    bad = 0
    files = sorted(glob.glob(os.path.join(HERE, "server", "data-spirebound", "npc", "**", "*.lua"), recursive=True))
    for path in files:
        with open(path, encoding="utf-8") as f:
            for word, half in deaf_words(f.read(), os.path.basename(path)):
                bad += 1
                print(f"{os.path.basename(path)}: says {{{word}}} but listens only for '{half}'")
    print(f"npc words: {len(files)} people, {bad} highlighted word(s) not heard")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
