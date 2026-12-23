#!/usr/bin/env python3
"""The publish check for the exported wiki (tools/wiki_export.py): fails on anything that must not go on a public
site. A second wall, independent of the wiki builder's own hiding (tools/gen_wiki.py), run over every file of the copy:

  * secrets and unreleased things: every name the wiki builder hides (secrets, secret places, hidden monsters, NPCs,
    items, quests, floors not open yet), the free words in data/wiki_secrets.json, every secret's name in the game's
    secret lists, and the names of Floors 3 to 10 and their towns;
  * dev and GM commands: every command the game gives only to staff or test scripts, and any "/word" command at all
    (players' commands start with "!");
  * account and server addresses: IP addresses, localhost, the game's ports, e-mail addresses, Windows and Linux
    paths, the repository, and the owner's name;
  * pictures: every picture must be our own art, listed in PICTURES.txt; no Tibia picture may be left in the copy.

    python tools/wiki_publish_check.py [DIR]      # default .local/wiki_site/
    python tools/wiki_publish_check.py --selftest # a clean site passes, every planted leak is caught
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / ".local" / "wiki_site"
LIB = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
SCRIPTS = ROOT / "server" / "data-spirebound" / "scripts"
sys.path.insert(0, str(ROOT / "tools"))

ADDRESS = [
    (r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "an IP address"),
    (r"\blocalhost\b", "localhost"),
    (r"(?<![\d.,])(?:7171|7172|8080|8095|8096|3306)(?![\d.,])", "a server port"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "an e-mail address"),
    (r"\b[A-Za-z]:\\\\?[\w ]+\\", "a Windows path"),
    (r"/(?:root|mnt|home|etc|var)/\w", "a Linux path"),
    (r"local\.env|config\.lua|\.toml\b", "a server settings file"),
    (r"github\.com|spirebound-repo|Ingy372|Muth3", "the repository or a user name"),
    (r"\bJay\b|Lindemuth", "the owner's name"),
    (r"\bapi/ask\b", "the game service's address"),
]


def visible(text: str, name: str) -> str:
    """The words a reader can see (and the attributes a page shows on hover), without tags."""
    if name.endswith((".html", ".svg")):
        text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
        attrs = " ".join(re.findall(r'(?:alt|title|placeholder|content)="([^"]*)"', text))
        text = re.sub(r"<[^>]+>", " ", text) + " " + attrs
        return html.unescape(text)
    return text


def forbidden_names() -> dict:
    """name -> why it must not be public."""
    out = {}
    try:
        import gen_wiki
        w = gen_wiki.Wiki()
        for kind, rows in w.hidden.items():
            for n, why in rows:
                if not n.startswith("item ") and len(n) > 3:
                    out[n] = f"hidden by the wiki builder ({kind}: {why})"
        for n in w.secret_words():
            if len(n) > 3:
                out[n] = "a secret word (data/wiki_secrets.json or a secret)"
        for n in w.locked_words():          # a floor the public copy does not show: its name, town and all on it
            out.setdefault(n, "on a floor the public site does not show (Jay, 2026-12-23)")
    except Exception as e:  # noqa: BLE001  the check still runs on the files below
        print("wiki_publish_check: the wiki builder's hidden list did not load:", e)
    flags = json.loads((ROOT / "data" / "wiki_secrets.json").read_text(encoding="utf-8"))
    for kind, v in flags.get("hide", {}).items():
        for n in v if isinstance(v, list) else []:
            if isinstance(n, str) and len(n) > 3:
                out.setdefault(n, f"listed in data/wiki_secrets.json ({kind})")
    for f in ("secrets.lua", "floor_content.lua", "floor1_adventure.lua", "floor2_secrets.lua"):
        p = LIB / f
        if p.exists():
            for m in re.finditer(r'\{\s*id\s*=\s*"((?:f\d+)?s\d+)"[^\n]*?\bname\s*=\s*"([^"]+)"', p.read_text(encoding="utf-8")):
                out.setdefault(m.group(2), f"a secret ({f} {m.group(1)})")
    # every floor the public copy does not show (data/wiki_secrets.json "released_floors"): its name too (Jay,
    # 2026-12-23: a floor stays hidden until it is unlocked; the website shows the others to accounts that reached them)
    fl = (LIB / "floors.lua").read_text(encoding="utf-8")
    shown = set(flags.get("released_floors", [1]))
    for n, name in re.findall(r'\[(\d+)\]\s*=\s*"([^"]+)"', fl):
        if int(n) not in shown:
            out.setdefault(name, f"the name of Floor {n}, not shown")
    return out


def staff_commands() -> dict:
    """command word -> why: the game's staff (gamemaster/god) commands and every test script's commands."""
    out = {}
    for p in SCRIPTS.rglob("*.lua"):
        t = p.read_text(encoding="utf-8", errors="replace")
        dev = p.name.startswith("dev_") or 'os.getenv("SPIRE_LOADTEST")' in t or "SPIRE_DEV" in t
        for m in re.finditer(r'TalkAction\("([^"]+)"', t):
            word = m.group(1)
            group = re.search(r':groupType\("(\w+)"\)', t[m.end():m.end() + 8000])
            if dev or (group and group.group(1) != "normal"):
                out[word] = f"{'a test script' if dev else group.group(1)} command ({p.name})"
    return out


def _near(text, m, n=40):
    return " ".join(text[max(0, m.start() - n):m.end() + n].split())


def check(folder: Path = DEFAULT, quiet: bool = False) -> bool:
    folder = Path(folder)
    names = forbidden_names()
    cmds = staff_commands()
    pats = [(re.compile(r"(?<![\w'])%s(?![\w'])" % re.escape(n), re.I), n, why) for n, why in names.items()]
    problems = []
    try:                                    # a phrase tying something to a floor not shown ("(floor 2)", "Floor 2's town")
        import gen_wiki
        wk = gen_wiki.Wiki()
        floor_phrase, teasers = wk.locked_floor_phrase, gen_wiki.TEASER_PAGES
    except Exception as e:  # noqa: BLE001
        print("wiki_publish_check: the wiki builder did not load, floor phrases not checked:", e)
        floor_phrase, teasers = (lambda t: None), {}
    files = [p for p in folder.rglob("*") if p.is_file()]
    for p in files:
        rel = p.relative_to(folder).as_posix()
        if rel == "PICTURES.txt":
            continue
        if p.suffix.lower() in (".png", ".gif", ".jpg", ".jpeg", ".webp"):
            continue
        try:
            raw = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{rel}: not a text file and not a picture")
            continue
        text = visible(raw, p.name)
        for rx, n, why in pats:
            m = rx.search(text)
            if m:
                problems.append(f"{rel}: names {n!r} ({why}): ...{_near(text, m)}...")
        hit = floor_phrase(text) if p.name not in teasers else None
        if hit:
            problems.append(f"{rel}: names something of a floor the public site does not show ({hit!r})")
        for word, why in cmds.items():
            if re.search(r"(?<![\w/.])%s(?![\w])" % re.escape(word), text):
                problems.append(f"{rel}: shows {word} ({why})")
        for m in re.finditer(r"(?<![\w/.<:\"'=-])/[a-z]{2,}\b(?![./])", text):
            problems.append(f"{rel}: shows a slash command {m.group(0)!r}: ...{_near(text, m, 30)}...")
        for rx, why in ADDRESS:
            target = raw if p.suffix in (".js", ".css", ".json") else text
            m = re.search(rx, target)
            if m:
                problems.append(f"{rel}: {why} {m.group(0)!r}")
        if p.suffix == ".html":   # every link and picture stays inside the copy
            for ref in re.findall(r'(?:href|src)="([^"#?]+)', raw):
                if re.match(r"[a-z]+:", ref):
                    if not ref.startswith(("mailto:",)) or True:
                        problems.append(f"{rel}: a link out of the copy {ref!r}")
                    continue
                base = folder if '<base href="../">' in raw else p.parent
                if not (base / ref).resolve().exists():
                    problems.append(f"{rel}: a broken link {ref!r}")
    # pictures: each one listed as ours, and no Tibia picture left
    listed = {}
    pl = folder / "PICTURES.txt"
    if pl.exists():
        for line in pl.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0] in ("ours", "tibia"):
                listed[parts[1]] = parts[0]
    else:
        problems.append("PICTURES.txt is missing")
    for p in files:
        rel = p.relative_to(folder).as_posix()
        if p.suffix.lower() in (".png", ".gif", ".jpg", ".jpeg", ".webp"):
            if listed.get(rel) != "ours":
                problems.append(f"{rel}: a picture that is not listed as our own art")
    seen = sorted(set(problems))
    if not quiet:
        for x in seen:
            print("  " + x)
        print(f"wiki_publish_check: {len(files)} files, {len(names)} hidden names, {len(cmds)} staff and test commands checked: "
              f"{len(seen)} problem(s)")
    return not seen


def selftest() -> bool:
    """A clean little site passes; each planted leak is caught on its own."""
    import tempfile
    names = forbidden_names()
    secret = next(n for n, why in names.items() if "secret" in why)
    cmds = staff_commands()
    gm = next(iter(cmds))
    plants = {"secret": f"<p>The {secret} is here.</p>", "command": f"<p>Type {gm} now.</p>", "slash": "<p>Say /goto x</p>",
              "address": "<p>Connect to 192.168.1.20</p>", "mail": "<p>Write to someone@example.org</p>",
              "owner": "<p>Ask Jay.</p>", "floor": "<p>Floor 7 is Glasswater Marsh.</p>", "floor item": "<p>Buy a planted waycrystal (floor 2) here.</p>", "link": '<p><a href="nowhere.html">x</a></p>',
              "outside": '<p><a href="https://example.org/">x</a></p>', "picture": None}
    ok = True
    for kind in [None] + list(plants):
        d = Path(tempfile.mkdtemp(prefix="wpc_"))
        body = "<p>Wolves roam the Boar Meadow.</p>" + (plants[kind] or "" if kind else "")
        (d / "index.html").write_text(f"<html><body>{body}</body></html>", encoding="utf-8")
        (d / "PICTURES.txt").write_text("ours   ok.png   test\n", encoding="utf-8")
        (d / "ok.png").write_bytes(b"\x89PNG")
        if kind == "picture":
            (d / "tibia.png").write_bytes(b"\x89PNG")
        passed = check(d, quiet=True)
        if passed != (kind is None):
            print(f"wiki_publish_check selftest: {'a clean site failed' if kind is None else 'the planted ' + kind + ' was MISSED'}")
            ok = False
    print("wiki_publish_check selftest:", "OK (a clean site passes; 11 planted leaks each caught)" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    sys.exit(0 if check(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT) else 1)
