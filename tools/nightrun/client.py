"""The night run's game clients (design 10): a copy of the test client in .local/client_night that talks only to the
night server (login service 8580, game 7572), keeps its own settings folder (%APPDATA%/otcr/otclient_night) and runs
the autopilot module in "fair" live mode (client/modules/game_autopilot/hands.lua): no test commands, no AI.

One client per tester tag (vanguard, ranger, arcanist, mystic). The planner sends a batch of steps; the client plays
them and writes its state (position, health, bag, spells used, frames per second...) when the batch is done.
"""
from __future__ import annotations

import json
import os
import shutil
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_CLIENT = ROOT / ".local" / "client"
CLIENT = ROOT / ".local" / "client_night"
NAME = "otclient_night"
LOGIN_PORT, GAME_PORT = 8580, 7572
PASSWORD = "spirebound"      # the public LOCAL test accounts (server/sql/dev_accounts.sql)
OUT = ROOT / ".local" / "nightrun"


def write_dir() -> Path:
    base = Path(os.environ.get("APPDATA", "")) / "otcr" / NAME
    return base / NAME if (base / NAME).exists() or not base.exists() else base   # OTClient nests it once more


FROZEN = None    # NR9: the exported commit a night run plays (a Windows path), or None for today's working folder


def sync_art() -> int:
    """(r13b-floor, 2026-12-24) the night client was copied once and kept its 21 December art while the test client's
    was rebuilt: 1,141 unknown effect and missile numbers in one night, and a client that meets an effect it does not
    have loses the rest of that server message (moves, health), which froze a Vanguard for good mid-fight. Before every
    run the test client's data folder (appearances, sprites, sounds) is copied over wherever a file differs, and the
    two appearances-spirebound.dat files must then match. Returns the number of files copied."""
    src, dst, n = SRC_CLIENT / "data", CLIENT / "data", 0
    if not src.exists():
        return 0
    for f in src.rglob("*"):
        if f.is_file():
            t = dst / f.relative_to(src)
            if not t.exists() or t.stat().st_size != f.stat().st_size or t.stat().st_mtime < f.stat().st_mtime:
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, t)
                n += 1
    for a in src.glob("things/*/appearances-spirebound.dat"):
        b = dst / a.relative_to(src)
        if not b.exists() or b.read_bytes() != a.read_bytes():
            raise SystemExit(f"nightrun: the night client's {a.relative_to(src)} does not match the test client's")
    return n


def setup(force: bool = False) -> str:
    """Copy the test client once and point it at the night server (with the client modules of the frozen commit
    when a night run has one)."""
    if not SRC_CLIENT.exists():
        raise SystemExit("nightrun: the test client is not installed (.local/client)")
    if force and CLIENT.exists():
        shutil.rmtree(CLIENT)
    if not CLIENT.exists():
        shutil.copytree(SRC_CLIENT, CLIENT, ignore=shutil.ignore_patterns("*.pdb", "*.ilk", "*.log"))
    sync_art()
    init = CLIENT / "init.lua"
    t = init.read_text(encoding="utf-8")
    t = t.replace('["127.0.0.1"] = { port = 8080,', f'["127.0.0.1"] = {{ port = {LOGIN_PORT},')
    t = t.replace('g_app.setCompactName("otclient");', f'g_app.setCompactName("{NAME}");')
    if f"port = {LOGIN_PORT}" not in t or NAME not in t:
        raise SystemExit("nightrun: could not point the night client at the night server (init.lua changed?)")
    init.write_text(t, encoding="utf-8")
    shutil.copytree(Path(FROZEN or ROOT) / "client" / "modules", CLIENT / "modules", dirs_exist_ok=True)
    # 30 frames a second (design 10: cool and quiet); the autopilot module also sets it
    return str(CLIENT)


def files(tag):
    return f"autopilot_state_{tag}.json", f"autopilot_cmd_{tag}.json", f"autopilot_log_{tag}.txt"


def path(tag, i):
    return write_dir() / files(tag)[i]


def running_pids():
    """The night clients' process ids (by their folder), and every other game client (Jay's)."""
    ps = ("Get-Process otclient -ErrorAction SilentlyContinue | ForEach-Object { \"$($_.Id)|$($_.Path)|$($_.MainWindowTitle)\" }")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    night, other = [], []
    for ln in r.stdout.splitlines():
        if "|" not in ln:
            continue
        pid, exe, _title = (ln.split("|", 2) + [""])[:3]
        (night if "client_night" in exe.lower() else other).append((int(pid), exe))
    return night, other


def in_game(clients, netstat):
    """Pure: is one of these (pid, exe) Jay's client, logged in to a game server? His is .local/client itself (or one
    outside .local); the copies beside it (client_fx, client_raid ...) are test clients. Until 2026-12-28 everything under
    .local counted as a test client, so a night began 3 minutes after he had been playing with his game still open. A client
    left at its login screen has no line to a game server and does not hold a night up."""
    his = {pid for pid, exe in clients
           if ".local" not in exe.lower() or re.search(r"[\\/]\.local[\\/]client[\\/]", exe.lower())}
    return any(int(m[2]) in his and m[1] == "7172"
               for m in re.finditer(r"TCP\s+\S+\s+\S+:(\d+)\s+ESTABLISHED\s+(\d+)", netstat))


def jay_playing() -> bool:
    """Jay's own client is open and in the game (in_game)."""
    _, other = running_pids()
    if not other:
        return False
    return in_game(other, subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout)


def jay_selftest() -> bool:
    line = "  TCP    127.0.0.1:50000    127.0.0.1:%d    ESTABLISHED    %d\n"
    his, fx = (10, r"C:\x\.local\client\otclient.exe"), (11, r"C:\x\.local\client_fx\otclient.exe")
    ok = (in_game([his, fx], line % (7172, 10)) and not in_game([his, fx], line % (7172, 11))
          and not in_game([his], line % (8080, 10)) and not in_game([his], "") and in_game([(12, r"D:\game\otclient.exe")], line % (7172, 12)))
    print("nightrun jay's client:", "ok" if ok else "FAILED: it does not tell Jay's logged-in game from the rest")
    return ok


# night.py run/party --watch: the testers' windows stay on screen, normal size, at 30 frames a second (a night run hides
# them off screen at 10 a second so Jay's PC stays light)
WATCH = False

LIVE = []        # every client this program started (the guided test closes its own when it has to stop)


class StartLock:
    """One client at a time reads the run file, across programs too (2026-12-28: the guided test starts its client while a
    roaming run may be restarting one of its own). A lock older than five minutes was left by a program that ended."""

    def __enter__(self):
        self.f = OUT / "client_start.lock"
        OUT.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                os.close(os.open(self.f, os.O_CREAT | os.O_EXCL))
                return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - self.f.stat().st_mtime > 300:
                        self.f.unlink(missing_ok=True)
                except OSError:
                    pass
                time.sleep(1)

    def __exit__(self, *_):
        self.f.unlink(missing_ok=True)


class Client:
    """One night-run game client in live mode."""

    def __init__(self, tag, character, account):
        self.tag, self.character, self.account = tag, character, account
        self.seq = 0
        self.proc = None
        self.state = None

    def ended(self):
        log = path(self.tag, 2)
        if not log.exists():
            return None
        for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()[-40:]:
            if " DONE " in ln or ln.rstrip().endswith("DONE"):
                return ln.strip()
        return None

    def start(self, timeout=240):
        if self not in LIVE:
            LIVE.append(self)
        with StartLock():
            return self._start(timeout)

    def _start(self, timeout):
        self.keep_log()
        for i in range(3):
            path(self.tag, i).unlink(missing_ok=True)
        run = CLIENT / "modules" / "game_autopilot" / "run.json"
        plan = {"name": f"nightrun_{self.tag}", "account": f"{self.account}@localhost", "password": PASSWORD,
                "character": self.character, "exit": True, "live": True, "fair": True, "home": False,
                "tag": self.tag, "log": files(self.tag)[2], "steps": []}
        if WATCH:   # (Jay, 2026-12-22: "i need to examine that system and try it") a window on screen at 30 a second
            plan.update(hide=False, fps=30)
        run.write_text(json.dumps(plan), encoding="utf-8")
        self.proc = subprocess.Popen([str(CLIENT / "otclient.exe")], cwd=str(CLIENT), stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        self.seq = 0
        try:
            s = self.wait(timeout)
        finally:
            run.unlink(missing_ok=True)       # read: Jay's own client must never start the autopilot
        return s

    def keep_log(self):
        """Add this client's log to the run's copy before a new client starts (NR16: the deaths a client saw were lost
        with its log when it was restarted, so only the last client's deaths had a place)."""
        f, keep = path(self.tag, 2), getattr(self, "keep", None)
        if keep and f.exists():
            with open(keep, "ab") as out:
                out.write(f.read_bytes())
            f.unlink(missing_ok=True)

    def alive(self):
        return self.proc is not None and self.proc.poll() is None

    def read(self):
        f = path(self.tag, 0)
        if not f.exists():
            return None
        try:
            # (2026-12-28) in Spanish or Portuguese the game sends accented letters one byte each: never a reason to stop
            s = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (json.JSONDecodeError, OSError):
            return None
        return s if s.get("seq") == self.seq else None

    def wait(self, limit=900):
        end = time.time() + limit
        while time.time() < end:
            e = self.ended()
            if e:
                raise ClientGone(f"{self.tag}: the client stopped: {e}")
            if self.proc is not None and self.proc.poll() is not None:
                raise ClientGone(f"{self.tag}: the client closed (exit {self.proc.returncode})")
            s = self.read()
            if s:
                time.sleep(1.5)                      # the screenshot is written just after the state
                self.state = s
                return s
            time.sleep(0.5)
        raise ClientStuck(f"{self.tag}: no answer for {limit} s")

    def send(self, steps):
        self.seq += 1
        path(self.tag, 1).write_text(json.dumps({"seq": self.seq, "steps": steps}), encoding="utf-8")

    def play(self, steps, limit=1200):
        self.send(steps)
        return self.wait(limit)

    def stop(self):
        try:
            path(self.tag, 1).write_text(json.dumps({"seq": self.seq + 1, "stop": True}), encoding="utf-8")
        except OSError:
            pass
        if self.proc is not None:
            try:
                self.proc.wait(150)          # a night client plays on until the game lets it log out (up to 2 min)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    def kill(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()

    def log_lines(self, last=4000):
        f = path(self.tag, 2)
        return f.read_text(encoding="utf-8", errors="replace").splitlines()[-last:] if f.exists() else []


class ClientGone(Exception):
    pass


class ClientStuck(Exception):
    pass


def wsl(cmd: str, timeout=900):
    """Run a command in WSL as root (the night server lives there)."""
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    return subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", cmd], capture_output=True, text=True, env=env,
                          timeout=timeout)


def sql(query: str):
    r = wsl(f"mysql -h127.0.0.1 -uspire -pspiretest spirebound_night -N -e \"{query}\" 2>/dev/null")
    return [ln.split("\t") for ln in r.stdout.splitlines() if ln.strip()]


def server(action: str) -> str:
    """start | stop | status | wipe the night server (tools/nightrun/sbnight.sh)."""
    src = "/mnt/c/Users/Muth3/Desktop/spirebound-repo/tools/nightrun/sbnight.sh"
    env = ""
    if FROZEN:
        rel = Path(FROZEN).resolve().relative_to(ROOT)
        env = f"NIGHT_SRC=/mnt/c/Users/Muth3/Desktop/spirebound-repo/{rel.as_posix()} "
    r = wsl(f"tr -d '\\r' < {src} > /root/sbnight.sh && {env}bash /root/sbnight.sh {action}", timeout=1800)
    return (r.stdout.strip().splitlines() or [r.stderr.strip()])[-1]


COIN_VALUE = {3031: 1, 3035: 100, 3043: 10000}


def server_records(chars: dict, since: float, until: float | None = None, snapshot: bool = True) -> dict:
    """The run's own counts from the night server's database (design 14.7: one source for deaths, levels and gold):
    per tester its deaths in [since, until] (time, level, killer) and, with snapshot, its level, experience and gold
    (bank plus coins carried) now. chars: tag -> character name."""
    out = {}
    until = until or time.time()
    for tag, name in chars.items():
        safe = name.replace("'", "")
        rec = {"name": name, "deaths": []}
        for t_, lvl, killer in sql(f"SELECT d.time, d.level, d.killed_by FROM player_deaths d JOIN players p ON p.id = d.player_id "
                                   f"WHERE p.name = '{safe}' AND d.time >= {int(since)} AND d.time <= {int(until)} ORDER BY d.time"):
            rec["deaths"].append([int(t_), int(lvl), killer])
        if snapshot:
            row = sql(f"SELECT level, experience, balance FROM players WHERE name = '{safe}'")
            if row:
                rec["level"], rec["experience"], rec["bank"] = int(row[0][0]), int(row[0][1]), int(row[0][2])
                coins = sql(f"SELECT itemtype, SUM(count) FROM player_items WHERE player_id = (SELECT id FROM players WHERE "
                            f"name = '{safe}') AND itemtype IN (3031, 3035, 3043) GROUP BY itemtype")
                rec["coins"] = sum(COIN_VALUE[int(i)] * int(n) for i, n in coins)
                rec["gold"] = rec["bank"] + rec["coins"]
        out[tag] = rec
    return out
