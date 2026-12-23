#!/usr/bin/env python3
"""BT4: the friends' bug reports and the gamemaster log, out of the game and into the records.

Players say `!report <name>, <what happened>` in the game (for a bug: `!report bug, the yard door does not open`).
The game keeps the open reports and the last 500 gamemaster actions in its database (kv_store keys
"spirebound-reports.open" and "spirebound-gmlog.entries", lib/spirebound/moderation.lua). This tool reads them (it
only reads: the database is never changed) and adds every report and GM action it has not written before to
docs/playtests/beta/reports.md, newest run at the bottom, each report as an unticked line. The next session after
each beta evening runs it, copies the bugs into PLAYTEST.md and ticks them here.

    python tools/beta_reports.py                    the live game's database (read only)
    python tools/beta_reports.py --db spirebound_test_bt4 --out .local/scratch/reports.md   a test copy
    python tools/beta_reports.py --anon             friends' names written as Player A, B...; the key stays in
                                                    .local/beta_report_names.json (this PC only)
    python tools/beta_reports.py --dry              print what would be added, write nothing
    python tools/beta_reports.py --selftest
    python3 tools/beta_reports.py --prove           BT4's proof on a built test copy (Linux): a real character's
                                                    !report, read back into .local/bt4_proof_reports.md

On Windows the database is reached through WSL (Ubuntu, as root), as the other tools do. Settings: MYSQL_HOST,
MYSQL_USER, MYSQL_PASS (the local test login by default).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from site_snapshot import as_list, decode  # noqa: E402  (Canary's KV values, decoded by hand)

OUT = ROOT / "docs" / "playtests" / "beta" / "reports.md"
NAMES = ROOT / ".local" / "beta_report_names.json"
TEST_NAMES = ("loadbot", "pilot", "autopilot", "grok", "claude", "fresh", "night", "raid", "test")
HEAD = """# Beta reports

What friends reported with `!report` during the beta, and what the gamemasters did, read from the game by
`python tools/beta_reports.py` (roadmap BT4). Each run adds only what is new. A session that runs it copies each bug
into `PLAYTEST.md` (or makes it a task) and ticks it here. Reports by test characters are marked (test).
"""


def sql_runner(db: str):
    host = os.environ.get("MYSQL_HOST", "127.0.0.1")
    user = os.environ.get("MYSQL_USER", "spire")
    pw = os.environ.get("MYSQL_PASS", "spiretest")
    base = ["mysql", "-h" + host, "-u" + user, db, "-N", "-B"]
    if os.name == "nt":
        base = ["wsl", "-d", "Ubuntu", "-u", "root", "--", "env", "MYSQL_PWD=" + pw] + base
        env = None
    else:
        env = {**os.environ, "MYSQL_PWD": pw}

    def sql(query: str):
        r = subprocess.run(base + ["-e", query], capture_output=True, text=True, timeout=30, env=env)
        if r.returncode != 0:
            raise SystemExit("database error: " + r.stderr.strip()[:400])
        return [line.split("\t") for line in r.stdout.splitlines() if line]
    return sql


def read_game(sql) -> tuple[list[dict], list[dict]]:
    """The open reports and the GM log, as lists of dicts (oldest first)."""
    got = {}
    for key, hexval in sql("SELECT key_name, HEX(value) FROM kv_store WHERE key_name IN "
                           "('spirebound-reports.open', 'spirebound-gmlog.entries')"):
        got[key] = decode(bytes.fromhex(hexval))
    reports = [r for r in as_list(got.get("spirebound-reports.open")) if isinstance(r, dict)]
    log = [e for e in as_list(got.get("spirebound-gmlog.entries")) if isinstance(e, dict)]
    return reports, log


STABLE = ("about", "from", "t", "text")   # PL14: a report's number, state and answer change; its id must not


def _id(kind: str, d: dict) -> str:
    keys = [k for k in sorted(d) if kind != "r" or k in STABLE]
    raw = json.dumps([kind] + [str(d.get(k, "")) for k in keys], ensure_ascii=False)
    return hashlib.sha1(raw.encode("utf8")).hexdigest()[:12]


def is_test(name: str) -> bool:
    return str(name or "").lower().replace(" ", "").startswith(TEST_NAMES)


class Names:
    """--anon: each real name becomes Player A, Player B... the same way every run (the key is kept in .local)."""

    def __init__(self, path: Path | None):
        self.path = path
        self.key = json.loads(path.read_text(encoding="utf8")) if path and path.exists() else {}

    def __call__(self, name: str) -> str:
        name = str(name or "")
        if not self.path or not name or is_test(name) or name.lower() in ("bug", "bugs", "a bug"):
            return name
        if name not in self.key:
            n = len(self.key)
            self.key[name] = "Player " + (chr(65 + n) if n < 26 else str(n + 1))
        return self.key[name]

    def save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.key, indent=1, ensure_ascii=False), encoding="utf8")


def clean(text) -> str:
    """One line of plain text: no markdown or HTML a player could slip into the records."""
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    return t.replace("<", "&lt;").replace(">", "&gt;").replace("|", "/").replace("`", "'")


def when(t) -> str:
    try:
        return time.strftime("%d %b %H:%M", time.localtime(float(t)))
    except (TypeError, ValueError, OverflowError):
        return "?"


def new_lines(text: str, reports, log, name, now=None) -> tuple[list[str], int, int]:
    """The section to add to the file: only reports and GM actions whose id is not in it yet."""
    seen = set(re.findall(r"<!-- id:(\w+) -->", text))
    rep, gm = [], []
    for r in sorted(reports, key=lambda r: float(r.get("t") or 0)):
        i = _id("r", r)
        if i in seen:
            continue
        test = " (test)" if is_test(r.get("from")) else ""
        num = ("#%s " % clean(r.get("id"))) if r.get("id") else ""
        state = state_text(r, name)
        rep.append("- [ ] %s%s, **%s**%s about **%s**: %s%s <!-- id:%s -->"
                   % (num, when(r.get("t")), clean(name(r.get("from"))), test, clean(name(r.get("about"))), clean(r.get("text")),
                      state, i))
    for e in sorted(log, key=lambda e: float(e.get("t") or 0)):
        i = _id("g", e)
        if i in seen or is_test(e.get("gm")):        # the in-game tests' own TestGM lines are left out
            continue
        gm.append("- %s, %s %s %s %s <!-- id:%s -->" % (when(e.get("t")), clean(name(e.get("gm"))), clean(e.get("action")),
                                                        clean(name(e.get("target"))), clean(e.get("detail")), i))
    if not rep and not gm:
        return [], 0, 0
    out = ["", "## Read %s" % time.strftime("%Y-%m-%d %H:%M", time.localtime(now or time.time())), ""]
    out += (["**Reports (%d new):**" % len(rep), ""] + rep + [""]) if rep else ["No new reports.", ""]
    counts = {s: sum(1 for r in reports if str(r.get("state") or "open") == s) for s in ("open", "answered", "closed")}
    out += ["In the game now: %d open, %d answered, %d closed (a GM answers with `/reports answer <n>, <text>` and closes "
            "with `/reports close <n>`; each answer and close is in the gamemaster actions)." % (counts["open"], counts["answered"],
                                                                                              counts["closed"]), ""]
    if gm:
        out += ["**Gamemaster actions (%d new):**" % len(gm), ""] + gm + [""]
    return out, len(rep), len(gm)


def state_text(r: dict, name) -> str:
    """PL14: " (open)", " (answered by X: ...)" or " (closed)" as the report stood when it was read."""
    s = str(r.get("state") or "open")
    if s == "answered":
        return " (answered by %s: %s)" % (clean(name(r.get("by"))), clean(r.get("answer")))
    return " (%s)" % clean(s)


def run(sql, out: Path, anon: bool, dry: bool, now=None) -> tuple[int, int]:
    reports, log = read_game(sql)
    text = out.read_text(encoding="utf8") if out.exists() else HEAD
    name = Names(NAMES if anon else None)
    lines, nr, ng = new_lines(text, reports, log, name, now)
    if lines and not dry:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes((text.rstrip("\n") + "\n" + "\n".join(lines).rstrip("\n") + "\n").encode("utf8"))
        name.save()
    elif lines:
        print("\n".join(lines))
    return nr, ng


def selftest():
    import struct
    import tempfile

    def wrap(num, payload: bytes) -> bytes:
        n, size = len(payload), b""
        while True:
            size += bytes([(n & 0x7F) | (0x80 if n > 0x7F else 0)])
            n >>= 7
            if not n:
                break
        return bytes([(num << 3) | 2]) + size + payload

    def text(s):
        return wrap(1, s.encode())

    def num(d):
        return bytes([(3 << 3) | 1]) + struct.pack("<d", d)

    def table(pairs):
        return wrap(5, b"".join(wrap(1, wrap(1, k.encode()) + wrap(2, v)) for k, v in pairs))

    def rep(t, f, a, w):
        return table([("t", num(t)), ("from", text(f)), ("about", text(a)), ("text", text(w))])

    state = {"reports": [rep(1795000000, "Mira Vale", "bug", "the yard door | <b>will</b> not open")],
             "log": [table([("t", num(1795000100)), ("gm", text("Gm Owner")), ("action", text("muted")),
                            ("target", text("Tom Reed")), ("detail", text("60 minutes"))])]}

    def fake(q):
        assert q.startswith("SELECT key_name") and "DELETE" not in q.upper() and "UPDATE" not in q.upper()
        return [["spirebound-reports.open", table([(str(i + 1), r) for i, r in enumerate(state["reports"])]).hex()],
                ["spirebound-gmlog.entries", table([(str(i + 1), e) for i, e in enumerate(state["log"])]).hex()]]

    global NAMES
    with tempfile.TemporaryDirectory() as d:
        out, NAMES = Path(d) / "reports.md", Path(d) / "names.json"
        assert run(fake, out, False, False, now=1795000200) == (1, 1), "first run: one report and one GM action"
        body = out.read_text(encoding="utf8")
        assert body.startswith("# Beta reports") and "**Mira Vale** about **bug**" in body, body
        assert "<b>" not in body and "&lt;b&gt;" in body and "door / " in body, "a player cannot slip markup into the file"
        assert run(fake, out, False, False) == (0, 0) and out.read_text(encoding="utf8") == body, "nothing new: unchanged"
        state["reports"].append(rep(1795003600, "Loadbot 920", "bug", "a test report from a test character"))
        assert run(fake, out, False, False) == (1, 0), "only the new report is added"
        body = out.read_text(encoding="utf8")
        assert body.count("## Read") == 2 and "**Loadbot 920** (test)" in body and body.count("Mira Vale") == 1
        state["reports"] = [rep(1795007200, "Tom Reed", "Mira Vale", "kept blocking the cave")]
        out2 = Path(d) / "anon.md"
        assert run(fake, out2, True, False) == (1, 1)
        anon = out2.read_text(encoding="utf8")
        assert "Tom Reed" not in anon and "Mira Vale" not in anon and "Gm Owner" not in anon, anon
        assert "**Player A** about **Player B**" in anon and json.loads(NAMES.read_text())["Tom Reed"] == "Player A"
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            assert run(fake, Path(d) / "dry.md", False, True) == (1, 1) and not (Path(d) / "dry.md").exists(), "--dry writes nothing"
        state["log"].append(table([("t", num(1795009000)), ("gm", text("TestGM")), ("action", text("muted")),
                                   ("target", text("Bad Guy")), ("detail", text("60 minutes"))]))
        assert run(fake, out2, True, False) == (0, 0), "the in-game tests' TestGM lines are left out"
        # PL14: a report's state and answer change without it being written again; a new one shows its number and state
        old = state["reports"][0]
        state["reports"] = [table([("t", num(1795007200)), ("from", text("Tom Reed")), ("about", text("Mira Vale")),
                                   ("text", text("kept blocking the cave")), ("id", num(4)), ("state", text("closed"))]),
                            table([("t", num(1795010000)), ("from", text("Ann Lee")), ("about", text("bug")), ("text", text("the well")),
                                   ("id", num(5)), ("state", text("answered")), ("by", text("Gm Owner")), ("answer", text("fixed"))])]
        assert old is not None and run(fake, out2, False, False) == (1, 0), "the closed one was written before; only #5 is new"
        body = out2.read_text(encoding="utf8")
        assert "#5 " in body and "(answered by Gm Owner: fixed)" in body and "1 answered, 1 closed" in body, body
    print("beta_reports selftest: OK")


PROOF_TEXT = "the BT4 proof, sent by a real character on a test copy"


def prove(out: Path) -> bool:
    """BT4's Done-when on a TEST copy (Linux, a built .build/server on a test database, as tools/loadtest.py review
    needs): a character logs in through the real game packets and says !report; then this tool reads the database
    and the report must be in the file it writes."""
    import asyncio
    import loadtest
    db = loadtest.config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: --prove runs only on a test copy (the built server must use a test database)")
    result = {}

    def check(_lines):
        nr, _ng = run(sql_runner(db), out, False, False)
        body = out.read_text(encoding="utf8") if out.exists() else ""
        good = PROOF_TEXT in body and "about **bug**" in body
        result["good"] = good
        return good, "%d new report(s) written to %s; the proof's line %s" % (nr, out, "is there" if good else "is MISSING")
    loadtest.REVIEW_CASES.append(dict(name="BT4 a bug report reaches the records", voc=4, level=8, stay=4,
                                      logins=[[(3, "say", "!report bug, " + PROOF_TEXT)]], check=check))
    return asyncio.run(loadtest.review_test(only="BT4")) and result.get("good", False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--prove", action="store_true", help="BT4's proof on a built test copy (Linux only)")
    ap.add_argument("--db", default=os.environ.get("MYSQL_DATABASE", "spirebound"))
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--anon", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if a.prove:
        sys.exit(0 if prove(a.out if a.out != OUT else ROOT / ".local" / "bt4_proof_reports.md") else 1)
    nr, ng = run(sql_runner(a.db), a.out, a.anon, a.dry)
    where = a.out if a.dry is False else "(not written: --dry)"
    print("beta reports: %d new report(s), %d new gamemaster action(s) from database %s -> %s" % (nr, ng, a.db, where))
    if nr:
        print("Next: copy each bug into PLAYTEST.md (or make it a task) and tick it in the file.")


if __name__ == "__main__":
    main()
