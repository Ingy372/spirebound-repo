#!/usr/bin/env python3
"""The records checker: keeps QUESTIONS.md and the roadmap honest.

Design: docs/superpowers/specs/2026-12-06-traffic-board-and-records-checker-design.md section 5.
Run before every commit, next to the name check:

    python tools/check_records.py            # errors and warnings, exit 1 if any error
    python tools/check_records.py --fix      # make the safe corrections, then check again
    python tools/check_records.py --waiting  # exactly what is waiting on Jay right now
    python tools/check_records.py --selftest # every rule fails on a planted fault, passes on a clean sample

Standard library only. Works under Windows Python, WSL Python, Git Bash and PowerShell.
Files keep their own line endings (the records use CRLF).
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

QUESTIONS = "QUESTIONS.md"
ROADMAP = "ROADMAP.md"
DONE = "ROADMAP_DONE.md"
PROGRESS = "PROGRESS.md"
CLAUDE = "CLAUDE.md"
LEGACY = os.path.join("tools", "records_legacy.json")
PROGRESS_LIMIT = 30 * 1024
WARN_SHOW = 12  # warnings shown per kind unless --all

# A question heading: "### Q122. Title" (Q95b, Q63b style suffixes allowed).
Q_HEAD = re.compile(r"^### (Q\d+[a-z]?)\b")
Q_REF = re.compile(r"(?<![A-Za-z0-9_/.-])Q(\d+[a-z]?)(?![A-Za-z0-9_])")
# A task line: "- [ ] **TF1 Title** ...", "- [x] **R0 / 1.21 ...**"
TASK = re.compile(r"^\s*- \[(.)\] \*\*(.+?)\*\*")
TASK_NAME = re.compile(r"^(?:[A-Z][A-Za-z0-9.]{0,7}|\d+(?:\.\d+)*[a-z]?\d?)$")
# A line that settles a question. Checked after removing "- " and "*".
SETTLED = re.compile(
    r"^(?:\(?(?:Closed|Settled|Decided|Answered)\b"
    r"|Claude's call\b"
    r"|Jay \(\d{4}-\d\d-\d\d"
    r"|\(Moved here\b[^)]*answered)", re.I)
ANSWER = re.compile(r"^Jay'?s answer\b[^:]*:(.*)$", re.I)
STILL_OPEN = re.compile(r"\bstill open\b", re.I)
WAITS_ON = re.compile(
    r"\b(?:wait(?:s|ing)?|depends?|on hold)\s+(?:on|for|until)\s+"
    r"(?:Jay's answers?\s+(?:to\s+)?)?((?:Q\d+[a-z]?)(?:\s*(?:,|and|or|-|–|to)\s*Q\d+[a-z]?)*)", re.I)
WAITS_ON_TASK = re.compile(
    r"\b(?:wait(?:s|ing)?|on hold)\s+(?:on|for|until)\s+(?:task\s+)?\*{0,2}([A-Z]{1,5}\d+[a-z]?\d?)\b")


# ---------------------------------------------------------------- reading

def read(root, name):
    """Return (text with \\n line ends, newline used) or (None, None) if missing."""
    path = os.path.join(root, name)
    if not os.path.exists(path):
        return None, None
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def write(root, name, text, nl):
    with open(os.path.join(root, name), "wb") as f:
        f.write(text.replace("\n", nl).encode("utf-8"))


def clean(line):
    s = line.strip()
    if s.startswith("- "):
        s = s[2:]
    return s.replace("*", "").strip()


def parse_questions(text):
    """List of dicts: id, section, start, end (line indexes, end exclusive), title, settled, answer, still_open."""
    lines = text.split("\n")
    out = []
    section = ""
    cur = None

    def close(i):
        if cur is not None:
            cur["end"] = i

    for i, line in enumerate(lines):
        if line.startswith("## "):
            close(i)
            cur = None
            section = line[3:].strip()
            continue
        m = Q_HEAD.match(line)
        if m or line.startswith("### ") or line.strip() == "---":
            close(i)
            cur = None
        if m:
            cur = {"id": m.group(1), "section": section, "start": i, "end": len(lines),
                   "title": line[4:].strip(), "settled": False, "answer": "", "still_open": False}
            if re.search(r"\.\s*Answered\b", line):
                cur["settled"] = True
            out.append(cur)
            continue
        if cur is None:
            continue
        c = clean(line)
        a = ANSWER.match(c)
        if a:
            body = a.group(1).strip()
            if body:
                cur["answer"] = body
                cur["settled"] = True
                if STILL_OPEN.search(body):
                    cur["still_open"] = True
        elif SETTLED.match(c):
            cur["settled"] = True
            if STILL_OPEN.search(c):
                cur["still_open"] = True
        elif STILL_OPEN.search(c) and c.lower().startswith("still open"):
            cur["still_open"] = True
    close(len(lines))
    return out


def task_names(head):
    names = []
    for part in head.split(" / "):
        tok = part.strip().split()[0] if part.strip() else ""
        tok = tok.rstrip(":,.;")
        if tok and TASK_NAME.match(tok) and (any(ch.isdigit() for ch in tok) or tok.isupper()):
            names.append(tok)
    return names


def parse_tasks(text, fname):
    out = []
    for i, line in enumerate(text.split("\n")):
        m = TASK.match(line)
        if not m:
            continue
        out.append({"file": fname, "line": i + 1, "mark": m.group(1), "head": m.group(2),
                    "names": task_names(m.group(2)), "text": line})
    return out


def heading_of(lines, idx):
    for j in range(idx, -1, -1):
        if lines[j].startswith("## "):
            return lines[j]
    return None


# ---------------------------------------------------------------- checks

def tracked_files(root):
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=60)
        if out.returncode == 0:
            return set(p.strip() for p in out.stdout.splitlines() if p.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    found = set()
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", ".local", "node_modules", "__pycache__")]
        for f in files:
            found.add(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    return found


PATHY = re.compile(r"^[A-Za-z0-9_.\-]+(?:[/\\][A-Za-z0-9_.\-<>*]*)+/?$|^[A-Za-z0-9_\-]+\.(?:md|py|json|lua|ps1|bat|sh|txt|xml|otbm|png|gif|csv|toml|yml|yaml|html|js|css|blend|cfg)$")


_ALL_FILES = {}


def all_names(root):
    """Every file and folder name on disk (cached), for bare names like `house_cat_4x.gif`."""
    if root not in _ALL_FILES:
        names = set()
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules", "__pycache__")]
            names.update(dirs)
            names.update(files)
        _ALL_FILES[root] = names
    return _ALL_FILES[root]


def path_exists(root, p, tracked, dirs):
    p = p.replace("\\", "/").rstrip("/")
    if any(ch in p for ch in "<>*"):
        return True  # a pattern, not a file
    first = p.split("/")[0]
    if "/" in p and not os.path.exists(os.path.join(root, first)) and first not in dirs:
        return True  # not a path inside the repository (a GitHub name, a server folder...)
    if "/" not in p and p in all_names(root):
        return True
    if os.path.exists(os.path.join(root, p)):
        return True
    if p in tracked or p in dirs:
        return True
    suffix = "/" + p
    for t in tracked:
        if t.endswith(suffix):
            return True
    for d in dirs:
        if d.endswith(suffix):
            return True
    return False


def backtick_paths(text):
    for m in re.finditer(r"`([^`\n]+)`", text):
        s = m.group(1).strip()
        if " " in s or s.startswith(("/", "!", "~", "http", "-", ".")) or ":" in s:
            continue
        if PATHY.match(s):
            yield s


def run_checks(root):
    """Return list of (level, kind, message). level is 'error' or 'warning'."""
    found = []

    def err(kind, msg):
        found.append(("error", kind, msg))

    def warn(kind, msg):
        found.append(("warning", kind, msg))

    qtext, _ = read(root, QUESTIONS)
    rtext, _ = read(root, ROADMAP)
    dtext, _ = read(root, DONE)
    for name, t in ((QUESTIONS, qtext), (ROADMAP, rtext), (DONE, dtext)):
        if t is None:
            err("missing", "%s is missing." % name)
    if qtext is None or rtext is None or dtext is None:
        return found

    legacy = {"tasks": [], "questions": []}
    ltext, _ = read(root, LEGACY)
    if ltext:
        try:
            data = json.loads(ltext)
            legacy["tasks"] = [x["name"] if isinstance(x, dict) else x for x in data.get("tasks", [])]
            legacy["questions"] = [x["name"] if isinstance(x, dict) else x for x in data.get("questions", [])]
        except (ValueError, KeyError, TypeError):
            err("legacy", "%s is not valid JSON." % LEGACY)

    # --- questions: open/answered and doubled numbers
    qs = parse_questions(qtext)
    qids = {}
    for q in qs:
        qids.setdefault(q["id"], []).append(q)
        sec = q["section"].lower()
        if sec.startswith("open"):
            if q["settled"] and not q["still_open"]:
                err("open-answered", "%s is in the open list but already has an answer: move it to Answered "
                    "(--fix does this), or if Jay's reply keeps it open add a line '- **Still open:** why'." %
                    q["id"])
        elif sec.startswith("answered"):
            if not q["settled"]:
                err("answered-empty", "%s is in the answered list but has no answer from Jay (nor a 'Closed' "
                    "or 'Claude's call' line): move it back to Open or add the answer." % q["id"])
            elif q["still_open"]:
                err("answered-open", "%s is in the answered list but its answer says it is still open." % q["id"])
    for qid, lst in qids.items():
        if len(lst) > 1:
            lines = ", ".join(str(q["start"] + 1) for q in lst)
            if qid in legacy["questions"]:
                warn("double-legacy", "%s is used %d times (lines %s of %s); allowed as an old double." %
                     (qid, len(lst), lines, QUESTIONS))
            else:
                err("double-question", "%s is used %d times (lines %s of %s): renumber the newer one and "
                    "every reference to it." % (qid, len(lst), lines, QUESTIONS))

    # --- tasks
    tasks = parse_tasks(rtext, ROADMAP) + parse_tasks(dtext, DONE)
    names = {}
    for t in tasks:
        for n in t["names"]:
            names.setdefault(n, []).append(t)
        if t["file"] == ROADMAP and t["mark"].lower() == "x":
            err("ticked-open", "%s line %d: '%s' is ticked but still in %s: move it to %s (--fix does this)." %
                (ROADMAP, t["line"], short(t["head"]), ROADMAP, DONE))
        if t["file"] == DONE and t["mark"].lower() != "x":
            err("unticked-done", "%s line %d: '%s' is not ticked but sits in %s: move it back to %s or tick it." %
                (DONE, t["line"], short(t["head"]), DONE, ROADMAP))
    for n, lst in names.items():
        if len(lst) > 1:
            where = ", ".join("%s:%d" % (t["file"], t["line"]) for t in lst)
            if n in legacy["tasks"]:
                warn("double-legacy", "Task name %s is used %d times (%s); allowed as an old double." %
                     (n, len(lst), where))
            else:
                err("double-task", "Task name %s is used %d times (%s): rename the newer one "
                    "(python tools/board.py next task <PREFIX> gives a free name)." % (n, len(lst), where))

    # --- pointers to questions that do not exist
    known = set(qids)
    for fname, text in ((QUESTIONS, qtext), (ROADMAP, rtext), (DONE, dtext)):
        seen = set()
        for i, line in enumerate(text.split("\n"), 1):
            for m in Q_REF.finditer(line):
                qid = "Q" + m.group(1)
                if qid in known or (qid, fname) in seen:
                    continue
                seen.add((qid, fname))
                err("bad-pointer", "%s line %d points at %s, which does not exist in %s." %
                    (fname, i, qid, QUESTIONS))

    # --- warnings: tasks waiting on answered questions / dropped tasks
    answered = {q["id"] for q in qs if q["section"].lower().startswith("answered")}
    dropped = set()
    for line in rtext.split("\n") + dtext.split("\n"):
        m = re.match(r"^\s*-\s+\*\*([A-Z]{1,5}\d+[a-z]?\d?)\b[^*]*\bdropped\b", line)
        if m:
            dropped.add(m.group(1))
    for t in tasks:
        if t["file"] != ROADMAP or t["mark"].lower() == "x":
            continue
        for m in WAITS_ON.finditer(t["text"]):
            for qn in re.findall(r"Q\d+[a-z]?", m.group(1)):
                if qn in answered:
                    warn("unblocked", "%s line %d: '%s' waits on %s, which Jay has answered: this may be "
                         "unblocked." % (ROADMAP, t["line"], short(t["head"]), qn))
        for m in WAITS_ON_TASK.finditer(t["text"]):
            if m.group(1) in dropped:
                warn("dropped", "%s line %d: '%s' is on hold for %s, which was dropped." %
                     (ROADMAP, t["line"], short(t["head"]), m.group(1)))

    # --- warnings: files named in backticks that do not exist
    tracked = tracked_files(root)
    dirs = set()
    for p in tracked:
        parts = p.split("/")
        for k in range(1, len(parts)):
            dirs.add("/".join(parts[:k]))
    ctext, _ = read(root, CLAUDE)
    sources = [(ROADMAP, rtext), (QUESTIONS, qtext)]
    if ctext:
        filemap = ctext.split("## File map", 1)[1] if "## File map" in ctext else ""
        sources.append((CLAUDE + " file map", filemap))
    for fname, text in sources:
        seen = set()
        for p in backtick_paths(text):
            if p in seen:
                continue
            seen.add(p)
            if not path_exists(root, p, tracked, dirs):
                warn("missing-file", "%s names `%s`, which does not exist." % (fname, p))

    # --- warnings: PROGRESS.md size
    ppath = os.path.join(root, PROGRESS)
    if os.path.exists(ppath) and os.path.getsize(ppath) > PROGRESS_LIMIT:
        warn("progress-size", "%s is %d KB (over 30 KB): move entries older than a few days to "
             "PROGRESS_ARCHIVE.md (rule 4)." % (PROGRESS, os.path.getsize(ppath) // 1024))

    # --- warnings: a Jay task whose Done when does not say what Jay does
    for t in tasks:
        if t["file"] != ROADMAP or t["mark"].lower() == "x" or "\U0001F9D1" not in t["text"]:
            continue
        m = re.search(r"Done when[^:]*:(.*)", t["text"])
        if not m or "Jay" not in m.group(1):
            warn("jay-task", "%s line %d: '%s' needs Jay (\U0001F9D1) but its 'Done when' does not say what Jay "
                 "has to do." % (ROADMAP, t["line"], short(t["head"])))
    return found


def short(s, n=60):
    s = s.strip()
    return s if len(s) <= n else s[: n - 3].rstrip() + "..."


# ---------------------------------------------------------------- --fix

def raw_lines(root, name):
    """Lines that keep their own ending ('...\\r' for CRLF lines), and the ending new lines should get."""
    path = os.path.join(root, name)
    if not os.path.exists(path):
        return None, ""
    with open(path, "rb") as f:
        lines = f.read().decode("utf-8").split("\n")
    crlf = sum(1 for l in lines if l.endswith("\r"))
    return lines, ("\r" if crlf and crlf * 2 >= len(lines) - 1 else "")


def raw_write(root, name, lines):
    with open(os.path.join(root, name), "wb") as f:
        f.write("\n".join(lines).encode("utf-8"))


def fix(root, today=None):
    """Safe corrections only. Returns a list of plain-English lines saying what was done.
    Each line keeps its own line ending (some records mix CRLF and LF)."""
    today = today or datetime.date.today().isoformat()
    done = []
    # 1. answered questions out of the open list (text kept as is, put at the top of Answered)
    lines, qcr = raw_lines(root, QUESTIONS)
    if lines is not None:
        qs = parse_questions("\n".join(l.rstrip("\r") for l in lines))
        move = [q for q in qs if q["section"].lower().startswith("open") and q["settled"] and not q["still_open"]]
        if move:
            ans_at = next((i for i, l in enumerate(lines) if l.startswith("## ") and
                           l[3:].strip().lower().startswith("answered")), None)
            if ans_at is not None:
                blocks = []
                for q in sorted(move, key=lambda q: q["start"], reverse=True):
                    block = lines[q["start"]:q["end"]]
                    while block and not block[-1].strip():
                        block.pop()
                    blocks.insert(0, block)
                    del lines[q["start"]:q["end"]]
                    done.append("Moved %s from the open list to Answered (its text unchanged)." % q["id"])
                ans_at = next(i for i, l in enumerate(lines) if l.startswith("## ") and
                              l[3:].strip().lower().startswith("answered"))
                insert = ans_at + 1
                while insert < len(lines) and not lines[insert].strip():
                    insert += 1
                new = []
                for b in blocks:
                    new.extend(b + [qcr])
                lines[insert:insert] = new
                raw_write(root, QUESTIONS, lines)
    # 2. ticked tasks out of ROADMAP.md, under the same step heading in ROADMAP_DONE.md
    rlines, _ = raw_lines(root, ROADMAP)
    dlines, dcr = raw_lines(root, DONE)
    if rlines is not None and dlines is not None:
        moved = []
        for i in range(len(rlines) - 1, -1, -1):
            m = TASK.match(rlines[i])
            if m and m.group(1).lower() == "x":
                moved.insert(0, (heading_of(rlines, i), rlines[i]))
                del rlines[i]
        for head, line in reversed(moved):  # each goes just under its heading, so the last goes first
            key = step_key(head)
            at = None
            for j, l in enumerate(dlines):
                if l.startswith("## ") and step_key(l) == key:
                    at = j
                    break
            if at is None:
                top = next((j for j, l in enumerate(dlines) if l.strip() == "---"), 0)
                title = (head or "## Other").split(" (Jay")[0].rstrip()
                dlines[top + 1:top + 1] = [dcr, "%s (%s)%s" % (title.rstrip("\r"), today, dcr)]
                at = top + 2
            dlines.insert(at + 1, line.rstrip("\r") + dcr)
            done.append("Moved ticked task '%s' to %s." % (short(TASK.match(line).group(2)), DONE))
        if moved:
            raw_write(root, ROADMAP, rlines)
            raw_write(root, DONE, dlines)
    return done


def step_key(head):
    if not head:
        return ""
    h = head[3:].strip()
    h = re.split(r"\s+[—-]\s+", h, maxsplit=1)[0]
    return h.strip().lower()


# ---------------------------------------------------------------- --waiting

def waiting(root):
    out = []
    qtext, _ = read(root, QUESTIONS)
    rtext, _ = read(root, ROADMAP)
    if qtext:
        lines = qtext.split("\n")
        open_qs = [q for q in parse_questions(qtext) if q["section"].lower().startswith("open")]
        out.append("Open questions for Jay (%d), from %s:" % (len(open_qs), QUESTIONS))
        for q in open_qs:
            out.append("")
            out.append("  " + q["title"])
            for l in lines[q["start"] + 1:q["end"]]:
                c = clean(l)
                if re.match(r"^(?:My )?recommendation\b|^Assumed until you answer", c, re.I):
                    out.append("    " + c)
                elif ANSWER.match(c) and ANSWER.match(c).group(1).strip():
                    out.append("    So far: " + c)
    if rtext:
        jay = [t for t in parse_tasks(rtext, ROADMAP) if t["mark"].lower() != "x" and "\U0001F9D1" in t["text"]]
        out.append("")
        out.append("Roadmap tasks that need Jay (%d), from %s:" % (len(jay), ROADMAP))
        for t in jay:
            m = re.search(r"Done when[^:]*:(.*)", t["text"])
            dw = (" Done when:" + short(m.group(1), 160)) if m else ""
            out.append("  - %s%s" % (short(t["head"], 90), dw))
    return "\n".join(out)


# ---------------------------------------------------------------- output

def report(found, show_all=False):
    errors = [f for f in found if f[0] == "error"]
    warnings = [f for f in found if f[0] == "warning"]
    for _, _, msg in errors:
        print("ERROR   " + msg)
    per = {}
    for _, kind, msg in warnings:
        per.setdefault(kind, []).append(msg)
    for kind, msgs in per.items():
        shown = msgs if show_all else msgs[:WARN_SHOW]
        for msg in shown:
            print("warning " + msg)
        if len(msgs) > len(shown):
            print("warning ... and %d more like this (--all shows them)." % (len(msgs) - len(shown)))
    print("Records: %d error(s), %d warning(s)." % (len(errors), len(warnings)))
    return len(errors)


# ---------------------------------------------------------------- --selftest

CLEAN = {
    QUESTIONS: (
        "# Questions for Jay\r\n\r\n## Open\r\n\r\n"
        "### Q3. Something still open (2026-12-06)\r\n- **Recommendation:** yes.\r\n- **Jay's answer:**\r\n\r\n"
        "### Q4. Talked about, still open (2026-12-06)\r\n- **Recommendation:** no.\r\n"
        "- **Jay's answer (2026-12-06):** \"need to talk\" Still open until we talk.\r\n\r\n"
        "---\r\n\r\n## Answered\r\n\r\n"
        "### Q2. A settled one (2026-12-05)\r\n- **Recommendation:** yes.\r\n"
        "- **Jay's answer (2026-12-05):** \"yes\"\r\n\r\n"
        "### Q1. Closed by Claude (2026-12-01)\r\n- Jay's answer:\r\n- **Claude's call (2026-12-02):** kept.\r\n"),
    ROADMAP: (
        "# Roadmap\r\n\r\n## Step 1 — First\r\n"
        "- [ ] **A1 Build a thing** (Q3): `tools/check_records.py`. Done when: it works.\r\n"
        "- [ ] **A2 \U0001F9D1 Jay plays it** Done when: Jay writes OK in PLAYTEST.md.\r\n"
        "- [~] **A3 Half done** waits on Q3. Done when: done.\r\n"),
    DONE: (
        "# Done\r\n\r\n---\r\n\r\n## Step 1 — First (2026-12-01)\r\n"
        "- [x] **A0 The start** (Q2). Done when: started.\r\n"),
    PROGRESS: "# Progress\r\n\r\nsmall\r\n",
    CLAUDE: "# Claude\r\n\r\n## File map\r\n\r\n| `tools/` | tools |\r\n",
    LEGACY: '{"tasks": [], "questions": []}\n',
}


def _sample(tmp, changes=None):
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(os.path.join(tmp, "tools"))
    files = dict(CLEAN)
    files.update(changes or {})
    for name, text in files.items():
        if text is None:
            continue
        with open(os.path.join(tmp, name), "wb") as f:
            f.write(text.encode("utf-8"))
    with open(os.path.join(tmp, "tools", "check_records.py"), "w") as f:
        f.write("# sample\n")
    return tmp


def selftest():
    base = tempfile.mkdtemp(prefix="spire_rc_selftest_")
    results = []

    def case(name, changes, expect_kind, level="error"):
        root = _sample(os.path.join(base, "s"), changes)
        found = run_checks(root)
        kinds = [(lv, k) for lv, k, _ in found]
        ok = (level, expect_kind) in kinds if expect_kind else not [k for k in kinds if k[0] == "error"] and not kinds
        results.append((ok, name, found))

    def sub(name, old, new):
        assert old in CLEAN[name], (name, old)
        return {name: CLEAN[name].replace(old, new, 1)}

    try:
        case("clean sample has no errors or warnings", {}, None)
        case("answered question left in the open list",
             sub(QUESTIONS, "- **Jay's answer:**\r\n", "- **Jay's answer:** \"yes\"\r\n"), "open-answered")
        case("question in the answered list with no answer",
             sub(QUESTIONS, "- **Jay's answer (2026-12-05):** \"yes\"\r\n", "- **Jay's answer:**\r\n"),
             "answered-empty")
        case("same question number twice", sub(QUESTIONS, "### Q1. Closed", "### Q2. Closed"), "double-question")
        case("same task name twice across the two files", sub(DONE, "**A0 The start", "**A1 The start"),
             "double-task")
        case("old double in the allow-list is only a warning",
             dict(list(sub(DONE, "**A0 The start", "**A1 The start").items()) +
                  [(LEGACY, '{"tasks": [{"name": "A1", "why": "test"}], "questions": []}\n')]),
             "double-legacy", "warning")
        case("ticked task still in ROADMAP.md", sub(ROADMAP, "- [ ] **A1", "- [x] **A1"), "ticked-open")
        case("unticked task in ROADMAP_DONE.md", sub(DONE, "- [x] **A0", "- [ ] **A0"), "unticked-done")
        case("pointer to a question that does not exist", sub(ROADMAP, "(Q3)", "(Q99)"), "bad-pointer")
        case("task waiting on an answered question",
             sub(ROADMAP, "waits on Q3.", "waits on Q2."), "unblocked", "warning")
        case("task on hold for a dropped task",
             {ROADMAP: CLEAN[ROADMAP] + "- **A9 dropped (2026-12-06).**\r\n- [ ] **A4 Later** on hold for A9. "
              "Done when: x.\r\n"}, "dropped", "warning")
        case("file named in backticks that does not exist",
             sub(ROADMAP, "`tools/check_records.py`", "`tools/no_such_tool.py`"), "missing-file", "warning")
        case("PROGRESS.md over 30 KB", {PROGRESS: "# Progress\r\n" + "x" * (31 * 1024)}, "progress-size",
             "warning")
        case("Jay task whose Done when does not say what Jay does",
             sub(ROADMAP, "Done when: Jay writes OK in PLAYTEST.md.", "Done when: it is OK."), "jay-task",
             "warning")

        # --fix moves the answered question and the ticked task, keeps CRLF, and leaves a clean record
        root = _sample(os.path.join(base, "s"), dict(
            list(sub(QUESTIONS, "- **Jay's answer:**\r\n", "- **Jay's answer:** \"yes\"\r\n").items()) +
            list(sub(ROADMAP, "- [ ] **A1", "- [x] **A1").items())))
        did = fix(root, "2026-12-06")
        after = run_checks(root)
        q, _ = read(root, QUESTIONS)
        with open(os.path.join(root, QUESTIONS), "rb") as f:
            raw = f.read()
        ok = (len(did) == 2 and not [x for x in after if x[0] == "error"]
              and q.index("### Q3.") > q.index("## Answered") and b"\r\n" in raw and b"\n\n" not in raw.replace(b"\r\n", b"R"))
        results.append((ok, "--fix moves an answered question and a ticked task, keeping the text and CRLF", after))

        # --waiting lists the open questions with their recommendation and the Jay task
        root = _sample(os.path.join(base, "s"))
        w = waiting(root)
        ok = "Q3." in w and "Recommendation: yes." in w and "A2" in w and "Q2." not in w
        results.append((ok, "--waiting lists open questions with recommendations and Jay's tasks", w))
    finally:
        shutil.rmtree(base, ignore_errors=True)

    bad = 0
    for ok, name, found in results:
        print(("PASS  " if ok else "FAIL  ") + name)
        if not ok:
            bad += 1
            print("      got: %r" % (found,))
    print("Self-test: %d of %d passed." % (len(results) - bad, len(results)))
    return 1 if bad else 0


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="Check QUESTIONS.md and the roadmap files.")
    ap.add_argument("--fix", action="store_true", help="make the safe corrections, then check")
    ap.add_argument("--waiting", action="store_true", help="print what is waiting on Jay right now")
    ap.add_argument("--selftest", action="store_true", help="run the self-test")
    ap.add_argument("--all", action="store_true", help="show every warning")
    ap.add_argument("--root", default=REPO, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if a.selftest:
        return selftest()
    if a.waiting:
        print(waiting(a.root))
        return 0
    if a.fix:
        for line in fix(a.root) or ["Nothing safe to fix."]:
            print("fixed   " + line)
    return 1 if report(run_checks(a.root), a.all) else 0


if __name__ == "__main__":
    sys.exit(main())
