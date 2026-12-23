#!/usr/bin/env python3
"""Floor 1's hidden mini-bosses fought by real characters at the level docs/gm/floor1_minibosses.md gives them (roadmap
PL2, 2026-12-23), in the real game client on a test server of its own, never Jay's.

    python tools/miniboss_play.py client                         make .local/client_mb (once)
    python tools/miniboss_play.py fight tusk Vanguard [--level 15] [--seconds 240]
    python tools/miniboss_play.py fight tusk Vanguard,Mystic --level 12        a small group
    python tools/miniboss_play.py batch solo|pair               every fight of the list, two at a time (never over ten
                                                                clients on the PC); results in .local/mb/results.txt

The server: /root/sbmb (tools/raid_server.sh with its own names, ports 7971/7972/8980, database spirebound_mb), with one
script more that writes the boss's health to the server log and lets it wake again after 5 seconds, not 1 to 3 hours.
The character: what the night testers count as a real player of the level (nightrun/prove.py real_player: health, mana,
Armoury pieces, its hunting trip's potions; 10 health potions more for a caster), skills by SKILLS, and Floor 1's class
quest weapon and armour at tier 1 below level 18, 2 below 25, 3 from there (--gear 0: without them). It walks onto the
secret's tile, the boss wakes, and no test command touches either of them after that.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in ("tools", "maps", "tools/nightrun"):
    sys.path.insert(0, str(ROOT / _p))
os.environ["SPIRE_CLIENT_SET"] = "mb"
import autopilot as AP  # noqa: E402
AP.LOGIN_PORT, AP.GAME_PORT = 8980, 7972

START = threading.Lock()
DB, LOG, OUT = "spirebound_mb", ROOT / ".local/mb/server.log", ROOT / ".local/mb/fights"
BOSS = {"tusk": ("Old Tusk", "secret_s2", 15), "fang": ("Hollowfang", "secret_s9", 18),
        "briar": ("Briar Mother", "secret_s11", 20), "warden": ("Drowned Warden", "secret_s10", 28)}
TEAM = {"Vanguard": ("mbv", "Pilot Vanguard", "autopilot"), "Ranger": ("mbr", "Pilot Scout", "autopilot2"),
        "Arcanist": ("mba", "Pilot Sage", "autopilot2"), "Mystic": ("mbm", "Pilot Healer", "autopilot3")}
# Estimates between what the self-playing testers had trained at levels 12 to 30 (night database, 2026-12-23)
SKILLS = {"Vanguard": {12: (45, 40, 3), 20: (52, 47, 4), 30: (56, 51, 4)}, "Ranger": {12: (50, 10, 9), 20: (57, 10, 12), 30: (60, 10, 13)},
          "Arcanist": {12: (10, 18, 26), 20: (10, 20, 33), 30: (10, 20, 39)}, "Mystic": {12: (10, 18, 23), 20: (10, 20, 28), 30: (10, 20, 36)}}
MAIN = {"Vanguard": "skill_sword", "Ranger": "skill_dist", "Arcanist": "skill_fist", "Mystic": "skill_fist"}


def sql(q):
    r = subprocess.run(["wsl", "-u", "root", "--", "mysql", "-h127.0.0.1", "-uspire", "-pspiretest", DB, "-N", "-e", q],
                       capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"))
    if r.returncode:
        raise SystemExit("miniboss_play: database: " + r.stderr[:300])
    return r.stdout


def play(*args):
    """tools/claude_play.py on this server's ports (its own process, so nothing shared is changed)."""
    code = ("import sys;sys.path[:0]=['tools','maps'];import autopilot as A;A.LOGIN_PORT,A.GAME_PORT=8980,7972;"
            "import claude_play as C;sys.exit(C.main(sys.argv[1:]))")
    return [sys.executable, "-c", code, *args]


def skills(cls, level):
    marks = sorted(SKILLS[cls])
    lo, hi = max(m for m in marks if m <= level), min(m for m in marks if m >= level)
    f = 0 if lo == hi else (level - lo) / (hi - lo)
    return [round(a + (b - a) * f) for a, b in zip(SKILLS[cls][lo], SKILLS[cls][hi])]


def ready(cls, level):
    import client as NC
    import prove
    old = NC.wsl
    NC.wsl = lambda cmd, timeout=900: old(cmd.replace("spirebound_night", DB), timeout)
    name = TEAM[cls][1]
    try:
        out = prove.real_player(name, cls, level)
    finally:
        NC.wsl = old
    pid = sql(f"SELECT id FROM players WHERE name='{name}'").strip()
    main, shield, magic = skills(cls, level)
    sql(f"DELETE FROM kv_store WHERE key_name LIKE 'player.{pid}.%troph%'; "
        f"UPDATE players SET {MAIN[cls]}={main}, skill_shielding={shield}, maglevel={magic} WHERE id={pid};")
    return out


def near(planner, spot):
    """A tile five or six steps from the spot that really walks to it."""
    best = None
    for dx in range(-7, 8):
        for dy in range(-7, 8):
            p = (spot[0] + dx, spot[1] + dy, spot[2])
            if max(abs(dx), abs(dy)) < 4:
                continue
            path = planner.path(p, spot, lim=60)
            if path and (best is None or len(path) < best[0]):
                best = (len(path), p)
    if not best:
        raise SystemExit("miniboss_play: no way to the spot")
    return best[1]


def fight(boss, classes, level, seconds, gear=-1):
    name, point, solo = BOSS[boss]
    level = level or solo
    wp = AP.world_points()
    spot = wp[point]
    start = near(AP.Planner(wp), spot)
    OUT.mkdir(parents=True, exist_ok=True)
    tier = gear if gear >= 0 else 1 if level < 18 else 2 if level < 25 else 3
    with START:
        for c in classes:
            print("\n".join(ready(c, level)), flush=True)
    plans = {}
    for i, c in enumerate(classes):
        tag = TEAM[c][0]
        st = [{"do": "say", "text": "/pilot give 266, 10"}] if c in ("Arcanist", "Mystic") else []
        st += [{"do": "say", "text": "/pilot gearreset"}, {"do": "watch", "seconds": 2}]   # trophies of earlier fights
        st += [{"do": "say", "text": f"/pilot gear {tier} 1"}, {"do": "watch", "seconds": 2}] if tier else []
        st += [{"do": "inventory"}, {"do": "jump", "to": list(start)}, {"do": "watch", "seconds": 3}]
        if len(classes) > 1:
            st.append({"do": "party", "invite": [TEAM[x][1] for x in classes[1:]], "share": True, "seconds": 60} if i == 0
                      else {"do": "party", "join": TEAM[classes[0]][1], "seconds": 60})
        if i == 0:
            st += [{"do": "walk", "to": list(spot), "fight": False, "timeout": 40},
                   {"do": "chase", "boss": name, "seconds": seconds, "home": list(spot)} if c == "Vanguard"
                   else {"do": "hunt", "seconds": seconds, "radius": 9}]
        else:
            st.append({"do": "assist", "leader": TEAM[classes[0]][1], "seconds": seconds, "ranged": c != "Vanguard", "radius": 9, "leash": 5})
        plans[tag] = st
    size = LOG.stat().st_size
    windows = []
    with START:                                          # one start at a time: they share run.json
        before = our_windows()
        for c in classes:
            tag, who, acc = TEAM[c]
            subprocess.run(play("start", "--as", tag, "--char", who, "--account", acc), cwd=ROOT, capture_output=True, timeout=300)
        windows = our_windows() - before
    procs = [subprocess.Popen(play("party", json.dumps({t: s}), "--noshot"), cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
             for t, s in plans.items()]
    dead, seen, end = None, False, time.time() + seconds + 200
    while time.time() < end:                             # over when the boss fell, everybody fell, or the time is up
        time.sleep(4)
        t = new(size)
        seen = seen or f"[mb] {name} " in t
        if seen and (all(f"DEATH at" in client_log(TEAM[c][0]) for c in classes) or quiet(t, name)):
            break
        if all(p.poll() is not None for p in procs):
            break
    for c in classes:
        subprocess.run(play("stop", "--as", TEAM[c][0]), cwd=ROOT, capture_output=True, timeout=120)
    for p in procs:
        if p.poll() is None:
            p.kill()
    stamp = dt.datetime.now().strftime("%H%M%S")
    stem = f"{boss}_{'-'.join(classes)}_{level}_{stamp}"
    (OUT / f"{stem}_server.txt").write_text(new(size), encoding="utf-8")
    for c in classes:
        (OUT / f"{stem}_{c}.txt").write_text(client_log(TEAM[c][0]), encoding="utf-8")
    line = result(new(size), name, classes, level) + f"; quest gear tier {tier} [{stem}]"
    print(line, flush=True)
    with open(ROOT / ".local/mb/results.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")
    for c in classes:                                    # out of the game before its next kit is written, or it saves over it
        for _ in range(35):
            last = re.findall(re.escape(TEAM[c][1]) + r" has logged (in|out)", new(size))
            if "DEATH at" in client_log(TEAM[c][0]) or (last and last[-1] == "out"):
                break
            time.sleep(3)
    for pid in windows & our_windows():                  # "stop" leaves the window open: close the ones this fight opened
        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True)


def our_windows():
    """Process ids of the game clients started from .local/client_mb, nobody else's."""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Process otclient -ErrorAction SilentlyContinue | "
                        "Where-Object { $_.Path -like '*\\.local\\client_mb\\*' } | ForEach-Object { $_.Id }"], capture_output=True, text=True)
    return set(r.stdout.split())


def clients():
    """Game clients open on this PC. The raid tests need eight at once: while any of theirs is open, there is no room."""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Process otclient -ErrorAction SilentlyContinue).Path"],
                       capture_output=True, text=True).stdout.lower()
    return 99 if "client_raid" in r else r.count("otclient.exe")


SOLO = [(b, [c], 0) for c, b in [(c, b) for i in range(4) for c, b in
        zip(TEAM, list(BOSS)[i:] + list(BOSS)[:i])]]
PAIR = [("tusk", ["Vanguard", "Mystic"], 12), ("fang", ["Ranger", "Arcanist"], 14), ("fang", ["Vanguard", "Mystic"], 14),
        ("tusk", ["Ranger", "Arcanist"], 12), ("briar", ["Vanguard", "Mystic"], 16), ("briar", ["Ranger", "Arcanist"], 16),
        ("warden", ["Vanguard", "Mystic", "Ranger"], 22)]


def batch(jobs, seconds):
    """Two fights at a time, never the same character or the same boss twice at once, never over three
    clients of ours (the lead, 2026-12-23: the party runs need the room) and never over ten on the PC."""
    busy, left, lock, ours = set(), list(jobs), threading.Lock(), [0]

    def worker():
        while True:
            with lock:
                if not left:
                    return
                job = next((j for j in left if not ({j[0], *j[1]} & busy) and ours[0] + len(j[1]) <= 3
                            and clients() + len(j[1]) <= 10), None)
                if job:
                    left.remove(job)
                    ours[0] += len(job[1])
                    busy.update({job[0], *job[1]})
            if not job:
                time.sleep(10)
                continue
            try:
                fight(job[0], job[1], job[2], seconds)
            except BaseException as e:                   # one broken fight never stops the rest
                print("miniboss_play:", job, "broke:", repr(e)[:300], flush=True)
            finally:
                with lock:
                    ours[0] -= len(job[1])
                    busy.difference_update({job[0], *job[1]})
    ts = [threading.Thread(target=worker) for _ in range(2)]
    for x in ts:
        x.start()
        time.sleep(5)
    for x in ts:
        x.join()


def new(size):
    with open(LOG, "rb") as f:
        f.seek(size)
        return f.read().decode("utf-8", "replace")


def client_log(tag):
    f = next((f for b in AP.write_dirs() for f in b.rglob(f"autopilot_log_{tag}.txt")), None)
    return f.read_text(encoding="utf-8", errors="replace") if f else ""


ROW = re.compile(r"\[(\d+-\d+-\d+ \d+:\d+:\d+)\.\d+\].*\[mb\] (.+?) hp=(\d+) max=(\d+) target=(.*?) \| (.+?) lvl=\d+ hp=(-?\d+)/(\d+) mana=(\d+)")


def rows(t, name):
    return [(dt.datetime.strptime(m[1], "%Y-%d-%m %H:%M:%S"), int(m[3]), int(m[4]), m[5], m[6], int(m[7]), int(m[8])) for m in ROW.finditer(t) if m[2] == name]


def quiet(t, name):
    """The boss was hurt and has not been seen for 14 seconds."""
    r = rows(t, name)
    return bool(r) and r[-1][1] < r[-1][2] and (dt.datetime.now() - r[-1][0]).total_seconds() > 14


def result(t, name, classes, level):
    r = rows(t, name)
    if not r:
        return f"RESULT {name}, {'+'.join(classes)} level {level}: the boss never woke"
    hurt = [x for x in r if x[1] < x[2]]
    out = []
    for c in classes:
        log = client_log(TEAM[c][0])
        mine = [x for x in r if x[4] == TEAM[c][1]]
        used = lambda kind: len(re.findall(r"Using (?:one of|the last) (?:\d+ )?%s potion" % kind, log))   # noqa: E731
        hurt_by = sum(int(x) for x in re.findall(r"You lose (\d+) hitpoint", log))
        out.append(f"{c}: {'DIED' if 'DEATH at' in log else 'lived'}, lowest {min(100 * x[5] // x[6] for x in mine) if mine else '?'}%, "
                   f"{used('health')} health and {used('mana')} mana potions, {hurt_by} damage taken")
    all_dead = all("DEATH at" in client_log(TEAM[c][0]) for c in classes)
    won = bool(re.search(rf"Trophy:|loot of (the )?{re.escape(name)}", "".join(client_log(TEAM[c][0]) for c in classes), re.I))
    sec = (r[-1][0] - hurt[0][0]).total_seconds() + 2 if hurt else 0
    return (f"RESULT {name}, {'+'.join(classes)} level {level}: {'KILLED' if won else 'lost' if all_dead else 'UNDECIDED'} in about {sec:.0f} s "
            f"(boss last seen at {100 * r[-1][1] // r[-1][2]}%); " + "; ".join(out))


def main(argv):
    if argv[:1] == ["client"]:
        import raid_play as RP
        print(RP.make_client("mb"))
        init = AP.CLIENT / "init.lua"
        init.write_text(init.read_text(encoding="utf-8").replace('["127.0.0.1"] = { port = 8680,', '["127.0.0.1"] = { port = 8980,'), encoding="utf-8")
        return 0
    if argv[:1] == ["batch"]:
        batch({"solo": SOLO, "pair": PAIR}[argv[1]], 420)
        return 0
    if argv[:1] != ["fight"]:
        print(__doc__)
        return 2

    def opt(k, d):
        return int(argv[argv.index(k) + 1]) if k in argv else d
    fight(argv[1], argv[2].split(","), opt("--level", 0), opt("--seconds", 300), opt("--gear", -1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
