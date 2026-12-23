#!/usr/bin/env python3
"""The traffic board: a sign-in sheet for Claude sessions sharing this folder (and Jay's PC).

Design: docs/superpowers/specs/2026-12-06-traffic-board-and-records-checker-design.md section 4.

    python tools/board.py join "what I am doing"     # sign in; prints your short name and everyone's claims
    python tools/board.py claim maps/** map-build    # file patterns or the PC's single things
    python tools/board.py release [thing...]         # all of yours when none named
    python tools/board.py leave
    python tools/board.py status
    python tools/board.py check <file>...            # exit 1 if someone else claims one of them
    python tools/board.py next question              # reserves the next free question number
    python tools/board.py next task TB               # reserves the next free task name with that prefix
    python tools/board.py can-restart-live           # exit 0 = yes; exit 1 = no, and why
    python tools/board.py snapshot [--only DIR]... [--keep FILE]... -- python tools/maprender.py ...
    python tools/board.py mktemp [label]             # a registered temporary folder (outside the repo)
    python tools/board.py safe-remove <folder> [--yes-i-looked]
    python tools/board.py --selftest

Who you are: `--as NAME`, else the SPIRE_SESSION environment variable, else the Claude session id the app sets.
The PC's single things: live-server, test-server (/root/sbtest), night-server (/root/sbnight), client (a game
client window), map-build (the generated map and its data files), art-render:<name>.

The sheet lives at <git common dir>/spire_board.json (never committed; shared by every worktree). Every update takes
a short lock. Claims not renewed for 3 hours are stale and stop blocking; after 24 hours they are removed. Any board
command by a session renews its claims.

Never creates a link or junction. Standard library only; Windows Python, WSL Python, Git Bash and PowerShell.
"""
import argparse
import contextlib
import datetime
import fnmatch
import json
import os
import re
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
STALE = 3 * 3600
EXPIRE = 24 * 3600
KEEP_NUMBERS = 7 * 24 * 3600
LOCK_TIMEOUT = 20.0
LOCK_STALE = 30.0
SAFE_REMOVE_LIMIT = 200
# The three record files every session ticks into. A claim on one is meant for the minute it takes to write it
# (2026-12-23: one session held all three for hours and two others could not tick finished work). Held longer
# than RECORD_HOLD, such a claim no longer blocks: the next claim takes it over with a warning, and status says so.
RECORD_FILES = ("ROADMAP.md", "ROADMAP_DONE.md", "PROGRESS.md")
RECORD_HOLD = 10 * 60
THINGS = ("live-server", "test-server", "night-server", "client", "map-build")
SNAP_PREFIX = "spire_snapshot_"
TEMP_PREFIX = "spire_temp_"


# ---------------------------------------------------------------- places

def git(*args, cwd=None):
    """Run git (trusting this folder, as WSL sees Windows files as someone else's). Returns stdout or None."""
    try:
        out = subprocess.run(["git", "-c", "safe.directory=*"] + list(args), cwd=cwd or HERE,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def repo_root():
    if os.environ.get("SPIRE_REPO"):
        return os.path.abspath(os.environ["SPIRE_REPO"])
    top = git("rev-parse", "--show-toplevel")
    return os.path.abspath(top) if top else os.path.dirname(HERE)


def common_dir(root=None):
    root = root or repo_root()
    d = git("rev-parse", "--git-common-dir", cwd=root)
    if not d:
        return os.path.join(root, ".git")
    return d if os.path.isabs(d) else os.path.abspath(os.path.join(root, d))


def sheet_path():
    if os.environ.get("SPIRE_BOARD"):
        return os.path.abspath(os.environ["SPIRE_BOARD"])
    return os.path.join(common_dir(), "spire_board.json")


def local_dir(root=None):
    """The real client files: SPIRE_LOCAL, else this checkout's .local, else the main checkout's."""
    if os.environ.get("SPIRE_LOCAL"):
        return os.path.abspath(os.environ["SPIRE_LOCAL"])
    root = root or repo_root()
    mine = os.path.join(root, ".local")
    if os.path.isdir(mine):
        return mine
    main = os.path.join(os.path.dirname(common_dir(root)), ".local")
    return main if os.path.isdir(main) else mine


# ---------------------------------------------------------------- the sheet, under a lock

@contextlib.contextmanager
def locked_sheet(write=True):
    path = sheet_path()
    lock = path + ".lock"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    t0 = time.time()
    fd = None
    while fd is None:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, ("%d %f" % (os.getpid(), time.time())).encode())
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(lock) > LOCK_STALE:
                    os.remove(lock)  # left behind by a crashed command
                    continue
            except OSError:
                pass
            if time.time() - t0 > LOCK_TIMEOUT:
                raise SystemExit("The board is locked (%s). Try again in a moment." % lock)
            time.sleep(0.03)
    try:
        data = load(path)
        tidy(data)
        yield data
        if write:
            tmp = path + ".%d.tmp" % os.getpid()
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1, sort_keys=True)
            for attempt in range(50):
                try:
                    os.replace(tmp, path)
                    break
                except PermissionError:  # Windows: a reader has it open for a moment
                    time.sleep(0.05)
            else:
                raise SystemExit("Could not save the board (%s)." % path)
    finally:
        os.close(fd)
        try:
            os.remove(lock)
        except OSError:
            pass


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    data.setdefault("sessions", {})
    data.setdefault("reserved", {"questions": [], "tasks": {}})
    data["reserved"].setdefault("questions", [])
    data["reserved"].setdefault("tasks", {})
    data.setdefault("temp_dirs", [])
    data.setdefault("log", [])
    return data


def tidy(data, now=None):
    now = now or time.time()
    for name in list(data["sessions"]):
        if now - data["sessions"][name].get("seen", 0) > EXPIRE:
            note(data, name, "removed after 24 hours without a word")
            del data["sessions"][name]
    data["reserved"]["questions"] = [r for r in data["reserved"]["questions"] if now - r["at"] < KEEP_NUMBERS]
    for p in list(data["reserved"]["tasks"]):
        data["reserved"]["tasks"][p] = [r for r in data["reserved"]["tasks"][p] if now - r["at"] < KEEP_NUMBERS]
        if not data["reserved"]["tasks"][p]:
            del data["reserved"]["tasks"][p]
    data["temp_dirs"] = [t for t in data["temp_dirs"] if os.path.exists(t["path"])]
    data["log"] = data["log"][-60:]


def note(data, who, what):
    data["log"].append({"at": time.time(), "who": who, "what": what})


# ---------------------------------------------------------------- who am I

def session_id():
    return os.environ.get("SPIRE_SESSION") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""


def whoami(data, as_name):
    if as_name:
        return as_name if as_name in data["sessions"] else None
    sid = session_id()
    if sid:
        if sid in data["sessions"]:
            return sid
        for name, s in data["sessions"].items():
            if s.get("id") == sid:
                return name
    return None


def need_me(data, as_name):
    me = whoami(data, as_name)
    if not me:
        raise SystemExit("You are not on the board yet: run  python tools/board.py join \"what you are doing\"  "
                         "first (or pass --as NAME).")
    data["sessions"][me]["seen"] = time.time()  # any command renews the claims
    return me


def short_name(data, what):
    words = [w for w in re.findall(r"[a-z0-9]+", what.lower()) if w not in ("the", "a", "an", "and", "of", "to", "for", "in", "on")]
    base = "-".join(words[:2]) or "session"
    name, k = base, 2
    while name in data["sessions"]:
        name, k = "%s-%d" % (base, k), k + 1
    return name


# ---------------------------------------------------------------- claims

def norm_thing(thing, root):
    t = thing.strip()
    if t in THINGS or t.startswith("art-render:"):
        return t
    t = t.replace("\\", "/")
    if os.path.isabs(t) or re.match(r"^[A-Za-z]:/", t):
        try:
            rel = os.path.relpath(os.path.abspath(t), root).replace("\\", "/")
            if not rel.startswith(".."):
                t = rel
        except ValueError:
            pass
    while t.startswith("./"):
        t = t[2:]
    return t


def is_file_claim(t):
    return not (t in THINGS or t.startswith("art-render:"))


def glob_match(path, pattern):
    """'**' matches across folders, '*' and '?' within one name."""
    rx = ""
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            rx += "(?:.*/)?"
            i += 3
            continue
        if pattern.startswith("**", i):
            rx += ".*"
            i += 2
            continue
        rx += "[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c)
        i += 1
    return re.fullmatch(rx, path) is not None


def literal_prefix(p):
    m = re.search(r"[*?\[]", p)
    return p if not m else p[:m.start()]


def overlaps(a, b):
    if is_file_claim(a) != is_file_claim(b):
        return False
    if not is_file_claim(a):
        return a == b
    if a == b:
        return True
    wa, wb = literal_prefix(a) != a, literal_prefix(b) != b
    if not wa and not wb:  # two plain paths: same, or one is a folder holding the other
        return a.rstrip("/") == b.rstrip("/") or b.startswith(a.rstrip("/") + "/") or a.startswith(b.rstrip("/") + "/")
    if not wa:
        return glob_match(a, b) or literal_prefix(b).startswith(a.rstrip("/") + "/")
    if not wb:
        return glob_match(b, a) or literal_prefix(a).startswith(b.rstrip("/") + "/")
    pa, pb = literal_prefix(a), literal_prefix(b)  # two patterns: be careful, say yes when their roots meet
    return pa.startswith(pb) or pb.startswith(pa)


def active(s, now=None):
    return (now or time.time()) - s.get("seen", 0) <= STALE


def ago(t, now=None):
    d = max(0, int((now or time.time()) - t))
    if d < 90:
        return "%d s ago" % d
    if d < 5400:
        return "%d min ago" % (d // 60)
    return "%.1f h ago" % (d / 3600.0)


def clock(t):
    return datetime.datetime.fromtimestamp(t).strftime("%H:%M")


def long_held(c, now=None):
    """A claim on one of the record files held longer than RECORD_HOLD (it no longer blocks)."""
    return c["thing"] in RECORD_FILES and (now or time.time()) - c["since"] > RECORD_HOLD


def holders(data, thing, me=None, now=None, long_out=None):
    """Active claims by others that overlap this thing: list of (session, claim). Record-file claims held too
    long are left out (and put in long_out, if given)."""
    out = []
    for name, s in data["sessions"].items():
        if name == me or not active(s, now):
            continue
        for c in s.get("claims", []):
            if overlaps(thing, c["thing"]):
                if long_held(c, now):
                    if long_out is not None:
                        long_out.append((name, c))
                    continue
                out.append((name, c))
    return out


# ---------------------------------------------------------------- commands

def cmd_join(a):
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if a.as_name and not me:
            me = a.as_name
        if not me:
            me = short_name(data, a.what)
        s = data["sessions"].setdefault(me, {"claims": [], "joined": time.time()})
        s["what"] = a.what
        s["id"] = session_id() or s.get("id", "")
        s["seen"] = time.time()
        s["cwd"] = os.getcwd()
        note(data, me, "joined: " + a.what)
        print("You are '%s' on the board." % me)
        if not session_id():
            print("(No session id in the environment: pass  --as %s  to every board command.)" % me)
        show(data, me)


def show(data, me=None):
    now = time.time()
    others = [(n, s) for n, s in sorted(data["sessions"].items())]
    if not others:
        print("Nobody is on the board.")
    for name, s in others:
        tag = " (you)" if name == me else ""
        state = "" if active(s, now) else "  [STALE: no longer blocks]"
        print("- %s%s: %s  (last heard %s)%s" % (name, tag, s.get("what", ""), ago(s.get("seen", 0), now), state))
        for c in s.get("claims", []):
            extra = "  forced: %s" % c["force"] if c.get("force") else ""
            if long_held(c, now):
                extra += "  [record file held over %d minutes: no longer blocks; release it]" % (RECORD_HOLD // 60)
            print("    holds %s since %s%s" % (c["thing"], clock(c["since"]), extra))
    if data["temp_dirs"]:
        print("Registered temporary folders:")
        for t in data["temp_dirs"]:
            print("    %s (%s, %s)" % (t["path"], t.get("by", "?"), ago(t["at"], now)))


def cmd_status(a):
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if me:
            data["sessions"][me]["seen"] = time.time()
        show(data, me)


def cmd_claim(a):
    root = repo_root()
    with locked_sheet() as data:
        me = need_me(data, a.as_name)
        mine = data["sessions"][me].setdefault("claims", [])
        refused = 0
        for raw in a.things:
            t = norm_thing(raw, root)
            if any(c["thing"] == t for c in mine):
                print("You already hold %s." % t)
                continue
            gone = []
            hit = holders(data, t, me, long_out=gone)
            for name, c in gone:
                print("WARNING %s: '%s' has held it since %s (%s), longer than the %d minutes a record file is held; "
                      "taken over" % (t, name, clock(c["since"]), ago(c["since"]), RECORD_HOLD // 60))
                note(data, me, "took over %s from %s (held %s, record files are held at most %d minutes)"
                     % (t, name, ago(c["since"]), RECORD_HOLD // 60))
                data["sessions"][name]["claims"] = [x for x in data["sessions"][name].get("claims", []) if x is not c]
            if hit and not a.force:
                refused += 1
                for name, c in hit:
                    s = data["sessions"][name]
                    print("REFUSED %s: '%s' holds %s since %s (%s), doing: %s" %
                          (t, name, c["thing"], clock(c["since"]), ago(c["since"]), s.get("what", "")))
                continue
            claim = {"thing": t, "since": time.time()}
            if hit:
                claim["force"] = a.force
                note(data, me, "forced %s over %s: %s" % (t, ", ".join(n for n, _ in hit), a.force))
                print("FORCED %s over %s (reason recorded: %s)" % (t, ", ".join(n for n, _ in hit), a.force))
            else:
                print("Claimed %s." % t)
            if t in RECORD_FILES:
                print("  (a record file: write it and release it within %d minutes, or the next claim takes it over)"
                      % (RECORD_HOLD // 60))
            mine.append(claim)
        if refused:
            print("Refused %d. Wait, work on something else, or ask; --force \"reason\" overrides." % refused)
    return 2 if refused else 0


def cmd_release(a):
    root = repo_root()
    with locked_sheet() as data:
        me = need_me(data, a.as_name)
        mine = data["sessions"][me].setdefault("claims", [])
        if not a.things:
            print("Released everything (%d)." % len(mine))
            del mine[:]
        else:
            for raw in a.things:
                t = norm_thing(raw, root)
                before = len(mine)
                mine[:] = [c for c in mine if c["thing"] != t]
                print(("Released %s." if len(mine) < before else "You did not hold %s.") % t)
    return 0


def cmd_leave(a):
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if me:
            del data["sessions"][me]
            note(data, me, "left")
            print("'%s' left the board; its claims are released." % me)
        else:
            print("You were not on the board.")
    return 0


def cmd_check(a):
    root = repo_root()
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if me:
            data["sessions"][me]["seen"] = time.time()
        bad = 0
        for raw in a.files:
            t = norm_thing(raw, root)
            for name, c in holders(data, t, me):
                bad += 1
                print("CLAIMED %s: '%s' holds %s since %s (%s)" % (t, name, c["thing"], clock(c["since"]), ago(c["since"])))
        if not bad:
            print("None of these is claimed by anyone else.")
    return 1 if bad else 0


def _read(root, name):
    try:
        with open(os.path.join(root, name), "rb") as f:
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def cmd_next(a):
    root = repo_root()
    with locked_sheet() as data:
        me = need_me(data, a.as_name)
        now = time.time()
        if a.kind == "question":
            text = _read(root, "QUESTIONS.md")
            used = [int(n) for n in re.findall(r"^### Q(\d+)", text, re.M)]
            used += [r["n"] for r in data["reserved"]["questions"]]
            n = max(used or [0]) + 1
            data["reserved"]["questions"].append({"n": n, "by": me, "at": now})
            note(data, me, "took Q%d" % n)
            print("Q%d" % n)
            return 0
        prefix = (a.prefix or "").strip()
        if not re.fullmatch(r"[A-Za-z]{1,6}", prefix):
            raise SystemExit("Give a task prefix of letters, e.g.  next task TB")
        text = _read(root, "ROADMAP.md") + "\n" + _read(root, "ROADMAP_DONE.md")
        used = [int(n) for n in re.findall(r"(?<![A-Za-z0-9])%s(\d+)(?![0-9.])" % re.escape(prefix), text)]
        used += [r["n"] for r in data["reserved"]["tasks"].get(prefix, [])]
        n = max(used or [0]) + 1
        data["reserved"]["tasks"].setdefault(prefix, []).append({"n": n, "by": me, "at": now})
        note(data, me, "took %s%d" % (prefix, n))
        print("%s%d" % (prefix, n))
        return 0


def players_online():
    """Players on the live server from its status port: a number, 0 if the server is off, or None if unknown."""
    host = os.environ.get("SPIRE_STATUS_HOST", "127.0.0.1")
    port = int(os.environ.get("SPIRE_STATUS_PORT", "7171"))
    try:
        s = socket.create_connection((host, port), timeout=3)
    except OSError:
        return 0, "the live server is not running"
    try:
        s.settimeout(4)
        body = b"\xff\xffinfo"
        s.sendall(struct.pack("<H", len(body)) + body)
        data = b""
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            data += chunk
    except OSError:
        pass
    finally:
        s.close()
    m = re.search(rb'<players online="(\d+)"', data)
    if not m:
        return None, "the live server did not say who is online (try again in a few seconds)"
    n = int(m.group(1))
    return n, "%d player(s) logged in" % n


def cmd_can_restart_live(a):
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if me:
            data["sessions"][me]["seen"] = time.time()
        reasons = []
        for thing in ("live-server", "map-build"):
            for name, c in holders(data, thing, me):
                why = "uses the live server" if thing == "live-server" else "is building the map (it may be half built)"
                reasons.append("'%s' %s: holds %s since %s (%s)" % (name, why, thing, clock(c["since"]), ago(c["since"])))
    n, said = players_online()
    if n is None:
        reasons.append(said)
    elif n > 0:
        reasons.append("%s on the live server" % said)
    if reasons:
        print("NO, do not restart the live server:")
        for r in reasons:
            print("  - " + r)
        return 1
    print("YES: nobody holds live-server or map-build, and %s." % ("nobody is logged in" if n == 0 and "not" not in said else said))
    return 0


# ---------------------------------------------------------------- links, junctions, safe removal

REPARSE = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT: junctions and symlinks on Windows


def is_link(path):
    try:
        st = os.lstat(path)
    except OSError:
        return False
    if stat.S_ISLNK(st.st_mode):
        return True
    if getattr(st, "st_file_attributes", 0) & REPARSE:
        return True
    isj = getattr(os.path, "isjunction", None)
    return bool(isj and isj(path))


def links_inside(top, limit=20):
    found = []
    for d, dirs, files in os.walk(top, followlinks=False):
        for name in dirs + files:
            p = os.path.join(d, name)
            if is_link(p):
                found.append(p)
                if len(found) >= limit:
                    return found
        dirs[:] = [x for x in dirs if not is_link(os.path.join(d, x))]
    return found


def remove_tree(top):
    """Delete a folder we have checked. A link met on the way is removed itself, never followed."""
    for entry in os.scandir(top):
        p = entry.path
        if is_link(p):
            try:
                os.rmdir(p)  # a directory junction or link: only the link goes
            except OSError:
                os.unlink(p)
        elif entry.is_dir(follow_symlinks=False):
            remove_tree(p)
        else:
            try:
                os.unlink(p)
            except PermissionError:
                os.chmod(p, stat.S_IWRITE)
                os.unlink(p)
    os.rmdir(top)


def inside(path, parent):
    try:
        rel = os.path.relpath(path, parent)
    except ValueError:
        return False
    return rel == "." or not (rel.startswith("..") or os.path.isabs(rel))


def same_path(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def safe_remove_reasons(path, data, root, yes):
    """Why this folder must not be removed (empty list = fine), plus its file count."""
    reasons = []
    if not os.path.lexists(path):
        return ["it does not exist"], 0
    if is_link(path):
        return ["it is itself a link or junction (remove the link only, by hand, after checking where it points)"], 0
    if not os.path.isdir(path):
        return ["it is not a folder"], 0
    registered = any(same_path(path, t["path"]) for t in data["temp_dirs"])
    real = os.path.realpath(path)
    parts = [p for p in re.split(r"[\\/]+", os.path.abspath(path)) if p]
    in_temp = inside(path, tempfile.gettempdir()) and not same_path(path, tempfile.gettempdir())
    if len(parts) < (2 if registered or in_temp else 3):
        reasons.append("it is too near the top of the disk")
    home = os.path.expanduser("~")
    if same_path(path, home) or same_path(path, tempfile.gettempdir()):
        reasons.append("it is a home or temp root folder")
    if not registered:
        mains = [root, os.path.dirname(common_dir(root))]
        for m in mains:
            for base, label in ((os.path.join(m, ".local"), ".local"), (os.path.join(m, "backups"), "backups"),
                                (m, "the repository")):
                if inside(path, base) or inside(real, base):
                    reasons.append("it is inside %s (%s)" % (label, base))
                    break
            if inside(m, path) or inside(m, real):
                reasons.append("the repository is inside it")
    parent = os.path.dirname(os.path.abspath(path))
    try:
        beside = [e.path for e in os.scandir(parent) if not same_path(e.path, path) and is_link(e.path)]
    except OSError:
        beside = []
    if beside:
        reasons.append("it sits beside a link or junction: %s" % ", ".join(beside[:3]))
    found = links_inside(path)
    if found:
        reasons.append("it contains a link or junction: %s" % ", ".join(found[:3]))
    count = 0
    for d, dirs, files in os.walk(path, followlinks=False):
        count += len(files)
    if count > SAFE_REMOVE_LIMIT and not yes:
        reasons.append("it holds %d files (more than %d): look inside, then add --yes-i-looked" % (count, SAFE_REMOVE_LIMIT))
    return reasons, count


def cmd_safe_remove(a):
    root = repo_root()
    path = os.path.abspath(a.folder)
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        reasons, count = safe_remove_reasons(path, data, root, a.yes_i_looked)
        if reasons:
            print("REFUSED to remove %s:" % path)
            for r in reasons:
                print("  - " + r)
            return 1
        print("Removing %s (%d files):" % (path, count))
        entries = sorted(os.listdir(path))
        for e in entries[:15]:
            print("    " + e + ("/" if os.path.isdir(os.path.join(path, e)) else ""))
        if len(entries) > 15:
            print("    ... and %d more" % (len(entries) - 15))
        remove_tree(path)
        data["temp_dirs"] = [t for t in data["temp_dirs"] if not same_path(t["path"], path)]
        note(data, me or "?", "removed " + path)
        print("Removed.")
    return 0


def make_temp(prefix, label, data, me):
    path = tempfile.mkdtemp(prefix=prefix + (re.sub(r"[^A-Za-z0-9]+", "_", label) + "_" if label else ""))
    data["temp_dirs"].append({"path": path, "by": me or "?", "at": time.time()})
    return path


def cmd_mktemp(a):
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        path = make_temp(TEMP_PREFIX, a.label or "", data, me)
    print(path)
    return 0


# ---------------------------------------------------------------- snapshot

def export_commit(root, dest, only=()):
    """Copy the last commit's files into dest (a tar stream from git, unpacked here: copies, never links)."""
    head = git("rev-parse", "HEAD", cwd=root)
    if not head:
        raise SystemExit("Could not read the last commit in %s." % root)
    cmd = ["git", "-c", "safe.directory=*", "archive", "--format=tar", head]
    if only:
        cmd += ["--"] + [o.replace("\\", "/") for o in only]
    proc = subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE)
    skipped = 0
    files = 0
    with tarfile.open(fileobj=proc.stdout, mode="r|") as tf:
        for m in tf:
            name = m.name.replace("\\", "/")
            if name.startswith("/") or ".." in name.split("/") or re.match(r"^[A-Za-z]:", name):
                skipped += 1
                continue
            target = os.path.join(dest, *name.split("/"))
            if m.isdir():
                os.makedirs(target, exist_ok=True)
            elif m.isfile():
                os.makedirs(os.path.dirname(target), exist_ok=True)
                src = tf.extractfile(m)
                with open(target, "wb") as out:
                    shutil.copyfileobj(src, out)
                if m.mode & 0o111:
                    os.chmod(target, 0o755)
                files += 1
            else:
                skipped += 1  # links in the commit are not recreated
    if proc.wait() != 0:
        raise SystemExit("git archive failed.")
    return head, files, skipped


def cmd_snapshot(a):
    root = repo_root()
    command = list(a.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        raise SystemExit("Give the command to run, e.g.  board.py snapshot -- python tools/maprender.py "
                         ".local/scratch/look.png 100 100 20 15")
    local = local_dir(root)
    with locked_sheet() as data:
        me = whoami(data, a.as_name)
        if me:
            data["sessions"][me]["seen"] = time.time()
        snap = make_temp(SNAP_PREFIX, "", data, me)
    code = 1
    try:
        head, files, skipped = export_commit(root, snap, a.only)
        # the map's walk test reads the appearances file from <repo>/.local (maps/wilds.py): copy that one file in
        client = os.path.join(local, "client")
        if os.path.isdir(client):
            for d, dirs, fs in os.walk(client):
                dirs[:] = [x for x in dirs if not is_link(os.path.join(d, x))]
                for f in fs:
                    if fnmatch.fnmatch(f, "appearances-*.dat"):
                        rel = os.path.relpath(os.path.join(d, f), local)
                        dst = os.path.join(snap, ".local", rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        shutil.copyfile(os.path.join(d, f), dst)
        print("Snapshot of %s (%d files%s) in %s" % (head[:8], files, ", %d links skipped" % skipped if skipped else "", snap))
        env = dict(os.environ)
        env["SPIRE_LOCAL"] = local
        env["SPIRE_SNAPSHOT"] = head
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        if command[0] in ("python", "python3", "py"):
            command[0] = sys.executable
        code = subprocess.call(command, cwd=snap, env=env)
        for k in a.keep:
            src = os.path.join(snap, k)
            if os.path.isfile(src):
                out = os.path.join(local, "scratch", "snapshot")
                os.makedirs(out, exist_ok=True)
                shutil.copyfile(src, os.path.join(out, os.path.basename(k)))
                print("Kept %s as %s" % (k, os.path.join(out, os.path.basename(k))))
            else:
                print("(--keep %s: no such file was made)" % k)
    finally:
        cleanup_snapshot(snap)
    return code


def cleanup_snapshot(snap):
    """Remove only the folder this snapshot created: a registered spire_snapshot_ folder in the temp area."""
    with locked_sheet() as data:
        ok = (os.path.basename(snap).startswith(SNAP_PREFIX) and inside(snap, tempfile.gettempdir())
              and any(same_path(snap, t["path"]) for t in data["temp_dirs"]) and not is_link(snap))
        if not ok:
            print("Left %s in place (it is not the snapshot folder this command made)." % snap)
            return
        remove_tree(snap)
        data["temp_dirs"] = [t for t in data["temp_dirs"] if not same_path(t["path"], snap)]


# ---------------------------------------------------------------- self-test

def make_junction(link, target):
    """Only for the self-test: a junction (Windows) or symlink (elsewhere) between two throwaway folders."""
    if os.name == "nt":
        try:
            import _winapi
            _winapi.CreateJunction(target, link)
            return
        except (ImportError, AttributeError, OSError):
            subprocess.run(["cmd", "/c", "mklink", "/J", link, target], capture_output=True, check=True)
            return
    os.symlink(target, link)


def selftest(real_render=True):
    me_py = os.path.abspath(__file__)
    base = tempfile.mkdtemp(prefix="spire_board_selftest_")
    sheet = os.path.join(base, "sheet", "spire_board.json")
    env = dict(os.environ)
    env.update({"SPIRE_BOARD": sheet, "SPIRE_STATUS_PORT": "1", "SPIRE_STATUS_HOST": "127.0.0.1"})
    env.pop("SPIRE_SESSION", None)
    env.pop("CLAUDE_CODE_SESSION_ID", None)
    results = []

    def run(*args, extra_env=None, cwd=None):
        e = dict(env)
        e.update(extra_env or {})
        p = subprocess.run([sys.executable, me_py] + list(args), env=e, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return p.returncode, p.stdout + p.stderr

    def start(*args):
        return subprocess.Popen([sys.executable, me_py] + list(args), env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")

    def ok(cond, name, detail=""):
        results.append((bool(cond), name, detail))

    def edit_sheet(fn):
        with open(sheet, encoding="utf-8") as f:
            d = json.load(f)
        fn(d)
        with open(sheet, "w", encoding="utf-8") as f:
            json.dump(d, f)

    try:
        for n in ("alpha", "beta", "gamma"):
            run("--as", n, "join", "self-test " + n)
        # 1. two processes claiming the same thing at once: exactly one wins
        procs = [start("--as", n, "claim", "test-server") for n in ("alpha", "beta")]
        outs = [(p.wait(), p.stdout.read()) for p in procs]
        wins = [o for o in outs if o[0] == 0]
        ok(len(wins) == 1, "two processes claiming test-server at once: exactly one gets it", repr(outs))
        # 2. an overlapping claim is refused, with who and since when; --force overrides and is recorded
        run("--as", "alpha", "claim", "maps/**")
        c, out = run("--as", "beta", "claim", "maps/floor1_plan.py")
        ok(c == 2 and "alpha" in out and "since" in out, "an overlapping file claim is refused and says who", out)
        c, out = run("--as", "gamma", "claim", "art/pipeline/pixelize.py")
        ok(c == 0, "a claim that overlaps nobody is granted", out)
        c, out = run("--as", "beta", "check", "maps/layout_floor1.py", "tools/board.py")
        ok(c == 1 and "maps/layout_floor1.py" in out and "tools/board.py" not in out.split("CLAIMED")[-1].split(":")[0],
           "check names the claimed file only", out)
        c, out = run("--as", "beta", "claim", "maps/scenery.py", "--force", "self-test override")
        ok(c == 0 and "FORCED" in out, "--force overrides and records the reason", out)
        # 2b. a record file held over 10 minutes no longer blocks: the next claim takes it over with a warning
        run("--as", "alpha", "claim", "ROADMAP.md")
        c, out = run("--as", "beta", "claim", "ROADMAP.md")
        ok(c == 2, "a fresh claim on a record file still blocks", out)
        edit_sheet(lambda d: [x.__setitem__("since", time.time() - 11 * 60)
                              for x in d["sessions"]["alpha"]["claims"] if x["thing"] == "ROADMAP.md"])
        c, out = run("status")
        ok("no longer blocks" in out, "status marks a record file held over 10 minutes", out)
        c, out = run("--as", "beta", "check", "ROADMAP.md")
        ok(c == 0, "check does not count a record file held over 10 minutes", out)
        c, out = run("--as", "beta", "claim", "ROADMAP.md")
        ok(c == 0 and "WARNING" in out and "taken over" in out, "a record file held over 10 minutes is taken over", out)
        c, out = run("--as", "gamma", "claim", "ROADMAP.md")
        ok(c == 2 and "beta" in out, "after the takeover the new holder blocks as usual", out)
        run("--as", "beta", "release", "ROADMAP.md")
        # 3. a stale claim no longer blocks; an expired one is removed
        edit_sheet(lambda d: d["sessions"]["alpha"].__setitem__("seen", time.time() - 4 * 3600))
        c, out = run("--as", "gamma", "claim", "maps/wilds.py")
        ok(c == 0, "a claim not renewed for 3 hours is stale and no longer blocks", out)
        c, out = run("status")
        ok("STALE" in out, "status shows the stale claim as stale", out)
        edit_sheet(lambda d: d["sessions"]["alpha"].__setitem__("seen", time.time() - 25 * 3600))
        c, out = run("status")
        ok("alpha" not in out, "a claim silent for 24 hours is removed", out)
        # 4. numbers are never handed out twice, even when asked at the same moment
        repo = os.path.join(base, "repo")
        os.makedirs(repo)
        with open(os.path.join(repo, "QUESTIONS.md"), "w") as f:
            f.write("## Open\n### Q7. x\n## Answered\n### Q12. y\n")
        with open(os.path.join(repo, "ROADMAP.md"), "w") as f:
            f.write("- [ ] **TB1 x**\n- [ ] **TB3b y**\n")
        with open(os.path.join(repo, "ROADMAP_DONE.md"), "w") as f:
            f.write("- [x] **TB4 z**\n")
        e2 = dict(env, SPIRE_REPO=repo)
        procs = [subprocess.Popen([sys.executable, me_py, "--as", n, "next", "question"], env=e2,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                 for n in ("beta", "gamma", "beta", "gamma", "beta", "gamma")]
        got = sorted(p.communicate()[0].strip() for p in procs)
        ok(got == ["Q13", "Q14", "Q15", "Q16", "Q17", "Q18"], "six sessions asking at once get six different "
           "question numbers after the highest in the file", repr(got))
        t1 = run("--as", "beta", "next", "task", "TB", extra_env={"SPIRE_REPO": repo})[1].strip()
        t2 = run("--as", "gamma", "next", "task", "TB", extra_env={"SPIRE_REPO": repo})[1].strip()
        ok((t1, t2) == ("TB5", "TB6"), "task names continue after the highest in both roadmap files, never twice",
           repr((t1, t2)))
        # 5. can-restart-live says no while map-build is held, yes when it is released
        c, out = run("--as", "beta", "claim", "map-build")
        c, out = run("can-restart-live")
        ok(c == 1 and "map-build" in out and "beta" in out, "can-restart-live says no while map-build is claimed", out)
        run("--as", "beta", "release", "map-build")
        c, out = run("can-restart-live")
        ok(c == 0 and out.startswith("YES"), "can-restart-live says yes once map-build is released (server off)", out)
        run("--as", "gamma", "claim", "live-server")
        c, out = run("can-restart-live")
        ok(c == 1 and "live-server" in out, "can-restart-live says no while live-server is claimed", out)
        # 6. safe-remove: a junction inside (between two throwaway folders), one beside, the repository, big folders
        play = os.path.join(base, "play")
        a_dir, b_dir = os.path.join(play, "a"), os.path.join(play, "b_target")
        os.makedirs(os.path.join(a_dir, "sub"))
        os.makedirs(b_dir)
        with open(os.path.join(b_dir, "keep.txt"), "w") as f:
            f.write("must survive")
        make_junction(os.path.join(a_dir, "sub", "j"), b_dir)
        c, out = run("safe-remove", a_dir)
        ok(c == 1 and "contains a link or junction" in out and os.path.exists(os.path.join(b_dir, "keep.txt")),
           "safe-remove refuses a folder with a junction inside, and the target is untouched", out)
        side = os.path.join(base, "side")
        os.makedirs(os.path.join(side, "plain"))
        make_junction(os.path.join(side, "j2"), b_dir)
        c, out = run("safe-remove", os.path.join(side, "plain"))
        ok(c == 1 and "beside a link" in out, "safe-remove refuses a folder sitting beside a junction", out)
        c, out = run("safe-remove", os.path.join(side, "j2"))
        ok(c == 1 and "itself a link" in out and os.path.exists(os.path.join(b_dir, "keep.txt")),
           "safe-remove refuses the junction itself", out)
        for link in (os.path.join(a_dir, "sub", "j"), os.path.join(side, "j2")):  # the links only; the target stays
            os.unlink(link) if os.path.islink(link) else os.rmdir(link)
        ok(os.path.exists(os.path.join(b_dir, "keep.txt")), "removing the test junctions left their target alone")
        real_root = repo_root()
        c, out = run("safe-remove", os.path.join(real_root, "tools"))
        ok(c == 1 and "repository" in out and os.path.exists(me_py), "safe-remove refuses a folder in the repository", out)
        probe = os.path.join(local_dir(real_root), "scratch", "board_selftest_probe_%d" % os.getpid())
        os.makedirs(probe)
        try:
            c, out = run("safe-remove", probe)
            ok(c == 1 and ".local" in out and os.path.isdir(probe), "safe-remove refuses a folder under .local", out)
        finally:
            os.rmdir(probe)
        big = os.path.join(base, "big", "many")
        os.makedirs(big)
        for i in range(SAFE_REMOVE_LIMIT + 5):
            open(os.path.join(big, "f%d" % i), "w").close()
        c, out = run("safe-remove", big)
        ok(c == 1 and "--yes-i-looked" in out and os.path.exists(big), "safe-remove refuses a big folder without "
           "--yes-i-looked", out)
        c, out = run("safe-remove", big, "--yes-i-looked")
        ok(c == 0 and not os.path.exists(big), "safe-remove removes it after --yes-i-looked, listing it first", out)
        c, out = run("--as", "beta", "mktemp", "probe")
        tmpdir = out.strip().splitlines()[-1]
        c, out = run("safe-remove", tmpdir)
        ok(c == 0 and not os.path.exists(tmpdir), "safe-remove removes a registered temporary folder", out)
        # 7. snapshot: the last commit runs while the working copy is broken (a throwaway repository)
        small = os.path.join(base, "small")
        os.makedirs(os.path.join(small, "maps"))
        os.makedirs(os.path.join(small, "tools"))
        with open(os.path.join(small, "maps", "plan.py"), "w") as f:
            f.write("SIZE = 5\n")
        with open(os.path.join(small, "tools", "show.py"), "w") as f:
            f.write("import os, sys\nsys.path.insert(0, 'maps')\nimport plan\nprint('plan size', plan.SIZE, "
                    "'local', os.environ.get('SPIRE_LOCAL'))\n")
        for args in (["init", "-q"], ["add", "-A"],
                     ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
            subprocess.run(["git", "-c", "safe.directory=*"] + args, cwd=small, capture_output=True)
        with open(os.path.join(small, "maps", "plan.py"), "w") as f:
            f.write("SIZE = (  # half-edited by another session\n")
        direct = subprocess.run([sys.executable, "tools/show.py"], cwd=small, capture_output=True, text=True)
        c, out = run("snapshot", "--", "python", "tools/show.py", extra_env={"SPIRE_REPO": small})
        leftovers = [p for p in os.listdir(tempfile.gettempdir()) if p.startswith(SNAP_PREFIX)]
        with open(sheet, encoding="utf-8") as f:
            snaps_left = [t for t in json.load(f)["temp_dirs"] if SNAP_PREFIX in t["path"]]
        ok(direct.returncode != 0 and c == 0 and "plan size 5" in out and "local" in out and not snaps_left,
           "snapshot runs the last commit while the working plan is broken, then removes only its folder",
           out + direct.stderr[-200:] + repr(leftovers))
        # 8. the same with the real map renderer, when this PC has the client files
        if real_render:
            ok_real, detail = real_snapshot_render(run, base)
            if ok_real is None:
                print("SKIP  the real map render (no client files on this PC: %s)" % detail)
            else:
                ok(ok_real, "snapshot renders a real map region from the last commit while maps/floor1_plan.py is "
                   "broken in a scratch working folder", detail)
    finally:
        if not links_inside(base):
            remove_tree(base)
        else:
            print("Left %s for a look: it still holds a link." % base)
    bad = 0
    for good, name, detail in results:
        print(("PASS  " if good else "FAIL  ") + name)
        if not good:
            bad += 1
            print("      " + detail.replace("\n", "\n      ")[:1500])
    print("Self-test: %d of %d passed." % (len(results) - bad, len(results)))
    return 1 if bad else 0


def real_snapshot_render(run, base):
    """A scratch worktree of the last commit with a broken maps/floor1_plan.py: the plain renderer must fail there
    and the snapshot must draw. The real maps/floor1_plan.py is never touched."""
    root = repo_root()
    local = local_dir(root)
    if not os.path.isdir(os.path.join(local, "client")):
        return None, local
    wt = os.path.join(base, "scratch_worktree")
    if git("worktree", "add", "--detach", wt, "HEAD", cwd=root) is None:
        return False, "could not make a scratch worktree"
    try:
        plan = os.path.join(wt, "maps", "floor1_plan.py")
        with open(plan, "ab") as f:
            f.write(b"\nTHIS IS A HALF-FINISHED EDIT (\n")
        out_png = os.path.join(local, "scratch", "board_selftest_snapshot.png")
        if os.path.exists(out_png):
            os.remove(out_png)
        env = dict(os.environ, SPIRE_LOCAL=local)
        direct = subprocess.run([sys.executable, "tools/maprender.py", out_png, "1000", "1000", "12", "10"],
                                cwd=wt, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        c, out = run("snapshot", "--",
                     "python", "tools/maprender.py", ".local/scratch/board_selftest_snapshot.png",
                     "1000", "1000", "12", "10", cwd=wt, extra_env={"SPIRE_REPO": wt})
        made = os.path.exists(out_png)
        good = direct.returncode != 0 and c == 0 and made
        return good, "direct exit %s (%s); snapshot exit %s; picture made: %s\n%s" % (
            direct.returncode, direct.stderr.strip().splitlines()[-1:] if direct.stderr else "", c, made, out[-800:])
    finally:
        git("worktree", "remove", "--force", wt, cwd=root)
        git("worktree", "prune", cwd=root)


# ---------------------------------------------------------------- main

def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--selftest" in argv:
        return selftest(real_render="--quick" not in argv)
    ap = argparse.ArgumentParser(prog="board.py", description="The traffic board for sessions sharing this folder.")
    ap.add_argument("--as", dest="as_name", help="your board name (else SPIRE_SESSION or the app's session id)")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("join")
    p.add_argument("what")
    p.set_defaults(fn=cmd_join)
    p = sub.add_parser("claim")
    p.add_argument("things", nargs="+")
    p.add_argument("--force", metavar="REASON")
    p.set_defaults(fn=cmd_claim)
    p = sub.add_parser("release")
    p.add_argument("things", nargs="*")
    p.set_defaults(fn=cmd_release)
    sub.add_parser("leave").set_defaults(fn=cmd_leave)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    p = sub.add_parser("check")
    p.add_argument("files", nargs="+")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("next")
    p.add_argument("kind", choices=["question", "task"])
    p.add_argument("prefix", nargs="?")
    p.set_defaults(fn=cmd_next)
    sub.add_parser("can-restart-live").set_defaults(fn=cmd_can_restart_live)
    p = sub.add_parser("snapshot")
    p.add_argument("--only", action="append", default=[], help="export only this folder (repeatable; faster)")
    p.add_argument("--keep", action="append", default=[], help="copy this file out to .local/scratch/snapshot/")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p.set_defaults(fn=cmd_snapshot)
    p = sub.add_parser("mktemp")
    p.add_argument("label", nargs="?")
    p.set_defaults(fn=cmd_mktemp)
    p = sub.add_parser("safe-remove")
    p.add_argument("folder")
    p.add_argument("--yes-i-looked", action="store_true")
    p.set_defaults(fn=cmd_safe_remove)
    a = ap.parse_args(argv)
    if not getattr(a, "fn", None):
        ap.print_help()
        return 0
    return a.fn(a) or 0


if __name__ == "__main__":
    sys.exit(main())
