#!/usr/bin/env python3
"""The Arbiter's night watch (roadmap AI2k; design docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.9, 7b;
Jay's answer Q132): a small watcher beside the game server.

Every 30 seconds it checks that the server is running. If it crashed (it was not stopped on purpose: the stop script
stops the watcher first), it backs the world up and starts the server again, the same safe way the start script does,
and writes a note (an alert at the top of the Arbiter's daily report). Three crashes within an hour and it stops trying
and says so clearly. It also watches errors piling up in the server's log, whether the nightly backup happened, and the
database growing oddly.

Alerts and notes go to the report (the arbiter_alerts table) and, once Jay makes a Discord webhook address
(SPIRE_DISCORD_WEBHOOK in the git-ignored server/local.env), to his phone. With a Discord bot token as well
(SPIRE_DISCORD_BOT_TOKEN, SPIRE_DISCORD_CHANNEL, SPIRE_DISCORD_OWNER), Jay can pause and resume the Arbiter from his
phone with "!arbiter pause" / "!arbiter resume" in that private channel (challenge item C9). Without Discord the same
switch is a file: touch .local/arbiter/pause (remove it to resume).

    python3 tools/arbiter/nightwatch.py                  run beside the server (tools/run_server_wsl.sh starts it)
    python3 tools/arbiter/nightwatch.py --selftest       checks with a pretend server, database and Discord
Options for tests: --proc NAME (process to watch, default canary), --start-cmd CMD (how to start it again),
--port N, --every SECONDS, --no-backup.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIN_REPO = os.environ.get("SPIRE_WIN_REPO", "/mnt/c/Users/Muth3/Desktop/spirebound-repo")


def env_settings(paths):
    """Settings from the environment, then the git-ignored local.env files (secrets never go in git)."""
    out = {}
    for f in paths:
        p = Path(f)
        if p.exists():
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    out.setdefault(k.strip(), v.strip().strip('"'))
    for k in ("SPIRE_DISCORD_WEBHOOK", "SPIRE_DISCORD_BOT_TOKEN", "SPIRE_DISCORD_CHANNEL", "SPIRE_DISCORD_OWNER"):
        if os.environ.get(k):
            out[k] = os.environ[k]
    return out


# ---------------------------------------------------------------- the rules (pure)
SAVE_AFTER = 12   # minutes after the save's warnings end that a stop still counts as the save (it closes at about 06:05)


def save_window(config_text):
    """The engine's daily server save as (start, end) in local minutes after midnight, read from config.lua's text
    (roadmap NR13). Canary closes the server every morning when globalServerSaveShutdown is on: it warns for
    globalServerSaveNotifyDuration minutes from globalServerSaveTime, then saves and shuts down. The window runs from the
    save time to the end of the warnings plus SAVE_AFTER minutes. Missing settings take Canary's defaults (06:00, 5,
    true); None when the save does not shut the server down. The end can pass midnight (more than 1440)."""
    def setting(key):
        m = re.search(rf'^[ \t]*{key}[ \t]*=[ \t]*"?([^"\n-]*?)"?[ \t]*(?:--.*)?$', config_text or "", re.M)
        return m.group(1).strip() if m else None

    if (setting("globalServerSaveShutdown") or "true").lower() == "false":
        return None
    hh, mm = ((setting("globalServerSaveTime") or "06:00").split(":") + ["0"])[:2]
    try:
        start = int(hh) * 60 + int(mm)
        notify = int(setting("globalServerSaveNotifyDuration") or 5)
    except ValueError:
        start, notify = 6 * 60, 5
    return start, start + notify + SAVE_AFTER


def read_save_window(paths):
    """save_window() from the first config.lua that exists, else Canary's defaults."""
    for f in paths:
        p = Path(f)
        if p.exists():
            return save_window(p.read_text(encoding="utf-8", errors="ignore"))
    return save_window("")


class Watch:
    """The watcher's memory and decisions; everything outside (processes, database, Discord) is passed in.
    save is the daily server save's window from save_window() (None: no daily save closes the server)."""

    def __init__(self, max_crashes=3, window=3600, save=(6 * 60, 6 * 60 + 5 + SAVE_AFTER)):
        self.crashes = []          # times of restarts
        self.gave_up = False
        self.max_crashes, self.window = max_crashes, window
        self.save, self.save_day = save, None

    def in_save(self, now):
        """The local day of the save if `now` falls in its window, else None (a window past midnight counts for the
        day it started)."""
        if not self.save:
            return None
        start, end = self.save
        lt = time.localtime(now)
        if (lt.tm_hour * 60 + lt.tm_min - start) % 1440 > end - start:
            return None
        return time.strftime("%Y-%m-%d", time.localtime(now - start * 60))

    def on_down(self, now):
        """The server is down and was not stopped on purpose. Returns "save" (the daily server save closed it: restart,
        not a crash; once a day), "restart", "give_up" (once), or "wait"."""
        if self.gave_up:
            return "wait"
        day = self.in_save(now)
        if day and day != self.save_day:
            self.save_day = day
            return "save"
        self.crashes = [t for t in self.crashes if now - t < self.window]
        self.crashes.append(now)
        if len(self.crashes) >= self.max_crashes:   # the third crash within the hour: stop trying
            self.gave_up = True
            return "give_up"
        return "restart"


def errors_piling(lines_last_10min, limit=50):
    return lines_last_10min > limit


def backup_late(newest_backup_time, now, hours=26):
    return newest_backup_time is None or now - newest_backup_time > hours * 3600


def db_growing_oddly(size_now, size_day_ago, factor=1.5, floor_mb=50):
    return size_day_ago is not None and size_now > floor_mb * 2 ** 20 and size_now > size_day_ago * factor


def discord_commands(messages, owner, after_id):
    """From Discord channel messages (newest first, as the API gives them), the owner's !arbiter pause/resume newer
    than after_id, oldest first. Anyone else's messages are ignored."""
    out = []
    for m in reversed(messages):
        if int(m.get("id", 0)) <= int(after_id or 0):
            continue
        if str(m.get("author", {}).get("id")) != str(owner):
            continue
        text = m.get("content", "").strip().lower()
        if text in ("!arbiter pause", "!arbiter resume"):
            out.append((m["id"], text.split()[1]))
    return out


# ---------------------------------------------------------------- the outside world
def sql(query, db):
    r = subprocess.run(["mysql", "-h" + os.environ.get("MYSQL_HOST", "127.0.0.1"), "-u" + os.environ.get("MYSQL_USER", "spire"),
                        db, "-N", "-B", "-e", query], capture_output=True, text=True, timeout=20,
                       env={**os.environ, "MYSQL_PWD": os.environ.get("MYSQL_PASS", "spiretest")})
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return [line.split("\t") for line in r.stdout.splitlines() if line]


def q(s):
    return "0x" + s.encode("utf-8").hex() if s else "''"


def alert(db, kind, evidence, log, poster=None):
    """A note for Jay: the report's top (arbiter_alerts) and his phone (Discord) when there is an address."""
    log(f"ALERT {kind}: {evidence}")
    try:
        sql(f"INSERT INTO arbiter_alerts (at, kind, name, evidence) VALUES ({int(time.time())}, {q(kind)}, 'night watch', "
            f"{q(evidence[:250])})", db)
    except RuntimeError as e:
        log(f"(could not write the alert to the database: {e})")
    if poster:
        poster(f"Spirebound night watch: {kind}: {evidence}")


def discord_poster(webhook):
    if not webhook:
        return None

    def post(text):
        req = urllib.request.Request(webhook, data=json.dumps({"content": text[:1900]}).encode(),
                                     headers={"Content-Type": "application/json", "User-Agent": "spirebound-nightwatch"})
        try:
            urllib.request.urlopen(req, timeout=10).read()
        except OSError:
            pass   # the phone is a bonus: the report still has the note
    return post


def discord_reader(token, channel):
    if not (token and channel):
        return None

    def read():
        req = urllib.request.Request(f"https://discord.com/api/v10/channels/{channel}/messages?limit=20",
                                     headers={"Authorization": f"Bot {token}", "User-Agent": "spirebound-nightwatch"})
        try:
            return json.loads(urllib.request.urlopen(req, timeout=10).read())
        except (OSError, ValueError):
            return []
    return read


LIVE_DIR = os.environ.get("SPIRE_LIVE_DIR", "/root/sb")


def running(proc):
    """Is the LIVE server up? Only a process named proc whose program is in the live copy's folder counts: a session's
    test copy (also ./canary) once kept a crashed live server looking up (2026-12-22, beside the live-only stop)."""
    out = subprocess.run(["pgrep", "-x", proc], capture_output=True, text=True).stdout.split()
    for pid in out:
        try:
            if os.readlink(f"/proc/{pid}/exe").startswith(LIVE_DIR.rstrip("/") + "/"):
                return True
        except OSError:
            pass
    return False


def newest_backup(folder):
    files = sorted(Path(folder).glob("spirebound_*.sql*"), key=lambda p: p.stat().st_mtime) if Path(folder).exists() else []
    return files[-1].stat().st_mtime if files else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--proc", default="canary")
    ap.add_argument("--start-cmd", default=f"setsid bash {WIN_REPO}/tools/run_server_wsl.sh {WIN_REPO}")
    ap.add_argument("--db", default=os.environ.get("MYSQL_DATABASE", "spirebound"))
    ap.add_argument("--log", default=f"{WIN_REPO}/.local/server.log")
    ap.add_argument("--out", default=f"{WIN_REPO}/.local/arbiter")
    ap.add_argument("--every", type=int, default=30)
    ap.add_argument("--no-backup", action="store_true")
    ap.add_argument("--stop-after", type=int, default=0, help="tests: stop watching after this many seconds")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    def log(msg):
        line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
        print(line, flush=True)
        with open(out / "nightwatch.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    cfg = env_settings([f"{WIN_REPO}/server/local.env", ROOT / "server" / "local.env"])
    post = discord_poster(cfg.get("SPIRE_DISCORD_WEBHOOK"))
    read = discord_reader(cfg.get("SPIRE_DISCORD_BOT_TOKEN"), cfg.get("SPIRE_DISCORD_CHANNEL"))
    save = read_save_window([f"{WIN_REPO}/.build/server/config.lua", ROOT / ".build" / "server" / "config.lua"])
    w = Watch(save=save)
    started = time.time()
    last_daily, last_discord = 0, None
    pause_file = out / "pause"
    log(f"night watch starts: watching {a.proc} every {a.every} s (Discord: {'on' if post else 'no address yet'}; daily save: "
        + (f"{save[0] // 60:02d}:{save[0] % 60:02d} to {save[1] // 60 % 24:02d}:{save[1] % 60:02d}" if save else "does not close the server") + ")")
    seen_up = running(a.proc)
    restart_at = None
    while not a.stop_after or time.time() - started < a.stop_after:
        time.sleep(a.every)
        now = time.time()
        try:
            if running(a.proc):
                seen_up, restart_at = True, None
            elif seen_up or (restart_at and now - restart_at > 600):   # down, or a restart that never came up
                what = w.on_down(now)
                if what == "save":
                    log(f"the daily server save closed the server at {dt.datetime.now():%H:%M}, as it does every morning; backed up "
                        "and started again (not counted as a crash)")
                if what in ("save", "restart"):
                    if what == "restart":
                        alert(a.db, "nightwatch_restart", f"the server stopped by itself at {dt.datetime.now():%H:%M}; backed up and "
                              f"started again ({len(w.crashes)} in the last hour)", log, post)
                    if not a.no_backup:
                        subprocess.run(["bash", f"{WIN_REPO}/tools/db_wsl.sh", "backup", WIN_REPO], capture_output=True, timeout=300)
                    subprocess.Popen(a.start_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                    seen_up, restart_at = False, now   # wait until it is seen running again before counting the next crash
                elif what == "give_up":
                    alert(a.db, "nightwatch_gave_up", f"the server crashed {w.max_crashes} times within an hour; the night watch stopped "
                          "restarting it. It needs a person: look at .local/server.log.", log, post)
            # the game's own alerts (tripwires, roll-call flags) go to Jay's phone too, once there is an address (C5)
            if post:
                for aid, kind, name, evidence in sql("SELECT id, kind, name, evidence FROM arbiter_alerts WHERE sent = 0 AND name <> 'night watch' "
                                                     "ORDER BY id LIMIT 10", a.db):
                    post(f"Spirebound: {kind} {name}: {evidence}")
                    sql(f"UPDATE arbiter_alerts SET sent = 1 WHERE id = {int(aid)}", a.db)
            # the off switch from outside the game (C9): a file now, Jay's phone once Discord is set up
            want = None
            if pause_file.exists():
                want = "1"
            if read:
                for mid, cmd in discord_commands(read(), cfg.get("SPIRE_DISCORD_OWNER"), last_discord):
                    last_discord, want = mid, "1" if cmd == "pause" else "0"
                    if cmd == "resume" and pause_file.exists():
                        pause_file.unlink()
            if want is not None:
                rows = sql("SELECT v FROM arbiter_state WHERE k = 'paused'", a.db)
                if (rows[0][0] if rows else "0") != want:
                    sql(f"INSERT INTO arbiter_state (k, v) VALUES ('paused', {q(want)}) ON DUPLICATE KEY UPDATE v = VALUES(v)", a.db)
                    alert(a.db, "arbiter_paused" if want == "1" else "arbiter_resumed", "switched from outside the game", log, post)
            # once an hour: errors, the backup, the database's size
            if now - last_daily > 3600:
                last_daily = now
                try:
                    tail = subprocess.run(["tail", "-n", "4000", a.log], capture_output=True, text=True).stdout.splitlines()
                    # (the engine writes its dates year-day-month: read them as dates, never compare them as text)
                    cut = time.time() - 600
                    recent = [l for l in tail if "[error]" in l and (engine_time(l[1:20]) or 0) >= cut]
                    if errors_piling(len(recent)):
                        alert(a.db, "nightwatch_errors", f"{len(recent)} errors in the server log in 10 minutes", log, post)
                except OSError:
                    pass
                if backup_late(newest_backup(f"{WIN_REPO}/backups"), now):
                    alert(a.db, "nightwatch_backup", "no backup in more than 26 hours", log, post)
        except Exception as e:  # noqa: BLE001  the watcher itself must never stop on an error
            log(f"error: {type(e).__name__}: {e}")
    log("night watch stops (test run over)")


def engine_time(stamp):
    """Canary's log date as Unix time, or None. It writes year-day-month: "2026-06-12 23:17:31" is 6 December (until
    2026-12-07 the hourly error check compared these as year-month-day text and could miss a pile of errors)."""
    try:
        return time.mktime(time.strptime(stamp[:19], "%Y-%d-%m %H:%M:%S"))
    except ValueError:
        return None


def selftest_save():
    """NR13: the daily server save is not a crash (local times, so it passes in any time zone)."""
    def at(day, hh, mm):
        return time.mktime((2026, 12, day, hh, mm, 0, 0, 0, -1))
    assert save_window("") == (360, 377), "Canary's defaults: 06:00, five minutes of warnings, shuts down"
    canary = 'globalServerSaveNotifyMessage = true\nglobalServerSaveNotifyDuration = 5\nglobalServerSaveCleanMap = false\n' \
             'globalServerSaveClose = false\nglobalServerSaveShutdown = true\nglobalServerSaveTime = "06:00:00"\n'
    assert save_window(canary) == (360, 377)
    assert save_window('globalServerSaveTime = "04:30:00"\nglobalServerSaveNotifyDuration = 10\n') == (270, 292)
    assert save_window(canary.replace("Shutdown = true", "Shutdown = false")) is None
    w = Watch(save=save_window(canary))
    assert w.on_down(at(20, 6, 5)) == "save" and w.crashes == [], "06:05 is the save, not a crash"
    assert w.on_down(at(20, 6, 9)) == "restart" and len(w.crashes) == 1, "a second stop the same morning counts"
    assert w.on_down(at(21, 6, 5)) == "save" and len(w.crashes) == 1, "the next morning's save again"
    w = Watch(save=(360, 377))
    assert [w.on_down(at(20, 6, 5)), w.on_down(at(20, 6, 30)), w.on_down(at(20, 6, 50))] == ["save", "restart", "restart"] \
        and not w.gave_up, "the save and two crashes are not three crashes"
    w = Watch(save=None)
    assert [w.on_down(at(20, 6, 5)), w.on_down(at(20, 6, 10))] == ["restart", "restart"]
    assert w.on_down(at(20, 6, 15)) == "give_up", "no save that shuts down: every stop counts"
    w = Watch(save=(23 * 60 + 55, 23 * 60 + 55 + 17))
    assert w.on_down(at(20, 0, 5)) == "save", "a window past midnight"


def selftest():
    assert engine_time("2026-06-12 23:17:31") == time.mktime((2026, 12, 6, 23, 17, 31, 0, 0, -1)), "6 December, not 12 June"
    assert engine_time("garbage") is None
    w = Watch(save=None)
    t = 1_000_000
    assert [w.on_down(t), w.on_down(t + 600)] == ["restart"] * 2
    assert w.on_down(t + 1200) == "give_up" and w.on_down(t + 1900) == "wait", "the third crash in an hour: it stops trying"
    w2 = Watch(save=None)
    assert [w2.on_down(t), w2.on_down(t + 2000), w2.on_down(t + 4000), w2.on_down(t + 6000)] == ["restart"] * 4, "spread out: keeps going"
    selftest_save()
    assert errors_piling(51) and not errors_piling(10)
    assert backup_late(None, t) and backup_late(t - 27 * 3600, t) and not backup_late(t - 3600, t)
    assert db_growing_oddly(200 * 2 ** 20, 100 * 2 ** 20) and not db_growing_oddly(60 * 2 ** 20, 50 * 2 ** 20)
    msgs = [{"id": "105", "author": {"id": "9"}, "content": "!arbiter resume"},
            {"id": "104", "author": {"id": "7"}, "content": "!arbiter pause"},
            {"id": "103", "author": {"id": "9"}, "content": "!Arbiter Pause"},
            {"id": "101", "author": {"id": "9"}, "content": "!arbiter pause"}]
    assert discord_commands(msgs, "9", "102") == [("103", "pause"), ("105", "resume")], "only the owner, only new ones"
    sent = []
    poster = sent.append
    alert_log = []
    real_sql = globals()["sql"]
    globals()["sql"] = lambda query, db: (_ for _ in ()).throw(RuntimeError("no database in the self-test"))
    try:
        alert("x", "nightwatch_restart", "the server stopped by itself", alert_log.append, poster)
    finally:
        globals()["sql"] = real_sql
    assert sent and sent[0].startswith("Spirebound night watch: nightwatch_restart") and any("could not write" in l for l in alert_log)
    s = env_settings([])
    assert isinstance(s, dict)
    print("nightwatch selftest: OK (three crashes an hour, the daily save is not a crash, health checks, Discord commands and posts, faked)")


if __name__ == "__main__":
    main()
