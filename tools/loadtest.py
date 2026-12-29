#!/usr/bin/env python3
"""Load tests with scripted clients (roadmap 9.2) and the Floor 1 capacity measurement (roadmap N2).

Runs on a TEST copy of the server (never the live one): it needs a built .build/server whose config already points at
a test database and spare ports (tools/test_boot.sh on a shifted copy makes one). It makes one test account and
character per bot in that database, starts the server with SPIRE_LOADTEST=1 (switches on the bot brain,
scripts/spirebound/dev_loadbot.lua), logs the bots in with tools/loadbot.py and measures.

    python3 tools/loadtest.py ramp     [--steps 10,25,50,75,100,125] [--minutes 3]
        9.2: bots spread over every Floor 1 hunting ground; per step: the server's tick lag, CPU and memory.
    python3 tools/loadtest.py addon
        6.5c: one character per class walks both of its outfit-addon quests through the real NPC (hi, outfit, yes,
        the kills, report) and the server logs which addons each owns. PASS when every class owns both addons.
    python3 tools/loadtest.py capacity [--steps 1,2,4,6,8,12] [--minutes 10] [--warmup 3]
        N2: that many bots on EVERY ground at once; per step and ground: kills per bot per hour (crowd system on).
    python3 tools/loadtest.py crowd [--only text] [--bots 50]
        C3 / CR5: each custom system with a crowd (difficulty modes, the cavebot rules, sword skills' leftovers, trading,
        the market and depot, housing, a boss room of 20, the Arbiter's events): every bot does its part at once; PASS
        when every bot's own result is right and the average tick stays under 25 ms. Results: .local/loadtest_crowd.json.
    python3 tools/loadtest.py review [--only text]
        The Floor 1 review fixes on real, logged-in characters (scripts/spirebound/dev_review.lua): each case logs a
        character in, does the real thing (dies to a real monster, hits one, loots...) and checks what the server did.

Settings: MYSQL_* from the environment or server/local.env; MYSQL_DATABASE must not be the game's database.
Results: .local/loadtest_<mode>.json and a table on screen.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import loadbot  # noqa: E402

B = ROOT / ".build" / "server"
WILDS = ROOT / "server/data-spirebound/lib/spirebound/wilds_data.lua"
CLASS_SPEED = {4: 1.0, 3: 1.3, 1: 1.2, 2: 1.2}     # tools/gen_economy.py CLASS_SPEED (S1b, measured in the client)
VOCS = [4, 3, 1, 2]                                # vanguard, ranger, arcanist, mystic


def env():
    e = dict(os.environ)
    f = ROOT / "server" / "local.env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                e.setdefault(k.strip(), v.strip().strip('"'))
    e.setdefault("MYSQL_HOST", "127.0.0.1")
    e.setdefault("MYSQL_USER", "spire")
    e.setdefault("MYSQL_PASS", "spiretest")
    return e


def config_value(key):
    m = re.search(r'^%s\s*=\s*"?([^"\n]*)"?' % key, (B / "config.lua").read_text(), re.M)
    return m.group(1).strip() if m else None


def sql(e, db, text):
    r = subprocess.run(["mysql", "-h" + e["MYSQL_HOST"], "-u" + e["MYSQL_USER"], "-p" + e["MYSQL_PASS"], db, "-N"],
                       input=text, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("database error: " + r.stderr[:400])
    return r.stdout


FLOOR1_X = 1800   # Floor 1's map lies west of this (Floors 2-10 start further east: maps/floors.py origin)


def grounds():
    """Floor 1's walled hunting grounds only (Jay, 2026-11-26: Floor 1 first; the bots must never be put on a sealed
    floor, where the floor guard sends them back to town)."""
    out = []
    for m in re.finditer(r'\{ id = "(\w+)", title = "([^"]+)", type = "(\w+)".*?lo = (\d+), hi = (\d+).*?spots = \{\s*'
                         r'\{ n = 1, loop = "\w+", x = (\d+), y = (\d+), z = (\d+)', WILDS.read_text(), re.S):
        if int(m.group(6)) >= FLOOR1_X or re.match(r"f\d+_", m.group(1)):
            continue
        out.append(dict(id=m.group(1), title=m.group(2), type=m.group(3), lo=int(m.group(4)), hi=int(m.group(5)),
                        start=(int(m.group(6)), int(m.group(7)), int(m.group(8)))))
    return out


def exp_for(level):
    return int(50 / 3 * (level ** 3 - 6 * level ** 2 + 17 * level - 12))


def make_bots(e, db, plan, level=None, vocs=None):
    """plan: list of (index, ground). Makes accounts loadbotN, characters 'Loadbot N', fresh session tokens."""
    gs = {g["id"]: g for g in grounds()}
    lines, plan_rows, logins = [], [], []
    now = int(time.time())
    for i, gid in plan:
        g = gs[gid]
        lvl = level or (g["lo"] + g["hi"]) // 2
        voc = (vocs or VOCS)[i % 4]
        dps = (4 + lvl) * CLASS_SPEED[voc]
        name = "Loadbot %03d" % i
        token = hashlib.sha256(os.urandom(16)).hexdigest()
        hexid = "0x" + hashlib.sha256(token.encode()).hexdigest().encode().hex()
        x, y, z = g["start"]
        hp = 150 + 15 * lvl
        lines.append(
            f"INSERT INTO accounts (name, email, password, type, creation) VALUES ('loadbot{i}', 'loadbot{i}@localhost', "
            f"'0000000000000000000000000000000000000000', 1, {now}) ON DUPLICATE KEY UPDATE type = 1;\n"
            f"SET @a = (SELECT id FROM accounts WHERE name = 'loadbot{i}');\n"
            f"INSERT INTO players (name, group_id, account_id, level, vocation, health, healthmax, experience, lookbody, "
            f"lookfeet, lookhead, looklegs, looktype, mana, manamax, town_id, conditions, cap, sex, posx, posy, posz) VALUES "
            f"('{name}', 1, @a, {lvl}, {voc}, {hp}, {hp}, {exp_for(lvl)}, 68, 76, 78, 58, 128, 200, 200, 1, '', 800, 1, "
            f"{x}, {y}, {z}) ON DUPLICATE KEY UPDATE account_id = @a, level = {lvl}, vocation = {voc}, health = {hp}, "
            f"healthmax = {hp}, experience = {exp_for(lvl)}, posx = {x}, posy = {y}, posz = {z};\n"
            f"DELETE FROM account_sessions WHERE account_id = @a;\n"
            f"INSERT INTO account_sessions (id, account_id, expires) VALUES ({hexid}, @a, {now + 86400});\n")
        plan_rows.append(f"{name};{gid};{dps:.1f}")
        logins.append((name, token, gid))
    sql(e, db, "".join(lines))
    return plan_rows, logins


class Server:
    def __init__(self, e, plan_file, tee=None):
        self.log = ROOT / ".build" / "loadtest.log"
        envs = dict(e, SPIRE_LOADTEST="1", SPIRE_LOADTEST_PLAN=str(plan_file))
        self.tee = None
        # its own process name: the live server's stop scripts stop every process called "canary" (pkill -x canary),
        # which shut a load test down when the live server was restarted (2026-11-26)
        shutil.copy2(B / "canary", B / "canary-loadtest")
        if tee:   # like the live server: its output also copied into a file on Windows (tools/run_server_wsl.sh)
            self.proc = subprocess.Popen(["./canary-loadtest"], cwd=B, env=envs, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.tee = subprocess.Popen(f"tee {tee} > {self.log}", shell=True, stdin=self.proc.stdout)
        else:
            self.proc = subprocess.Popen(["./canary-loadtest"], cwd=B, env=envs, stdout=open(self.log, "w"), stderr=subprocess.STDOUT)
        self.pos = 0
        self.lines = []          # (wall time, line) of every [LOADTEST] line seen
        self.cpu_last = None

    def wait_online(self, seconds=180):
        for _ in range(seconds):
            if "server online!" in self.log.read_text(errors="replace"):
                return True
            if self.proc.poll() is not None:
                return False
            time.sleep(1)
        return False

    def poll_log(self):
        with open(self.log, errors="replace") as f:
            f.seek(self.pos)
            chunk = f.read()
            self.pos = f.tell()
        t = time.time()
        for line in chunk.splitlines():
            if "[LOADTEST]" in line:
                self.lines.append((t, line))

    def sample(self):
        """CPU (% of one core since the last sample) and resident memory (MB) of the server process."""
        try:
            st = Path(f"/proc/{self.proc.pid}/stat").read_text().split()
            ticks = int(st[13]) + int(st[14])
            rss = int(Path(f"/proc/{self.proc.pid}/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 2 ** 20
        except OSError:
            return None
        now = time.time()
        cpu = None
        if self.cpu_last:
            cpu = (ticks - self.cpu_last[1]) / os.sysconf("SC_CLK_TCK") / (now - self.cpu_last[0]) * 100
        self.cpu_last = (now, ticks)
        return cpu, rss

    def stop(self):
        self.proc.send_signal(signal.SIGINT)
        try:
            self.proc.wait(30)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def lag_lines(srv, t0, t1):
    out = []
    for t, line in srv.lines:
        if t0 <= t <= t1 and " lag " in line:
            d = dict(re.findall(r"(\w+)=([\d.]+)", line))
            out.append({k: float(v) for k, v in d.items()})
    return out


def kill_totals(srv, upto):
    """The last cumulative kill count per ground seen up to time `upto`, with the bots and crowd state then."""
    out = {}
    for t, line in srv.lines:
        if t <= upto and " kills " in line:
            m = re.search(r"ground=(\w+) bots=(\d+) kills_total=(\d+) crowd=(\w+)(?: alive=(\d+))?", line)
            if m:
                out[m.group(1)] = (t, int(m.group(2)), int(m.group(3)), m.group(4), int(m.group(5) or -1))
    return out


async def watch(srv, seconds, samples):
    end = time.time() + seconds
    while time.time() < end:
        await asyncio.sleep(5)
        srv.poll_log()
        s = srv.sample()
        if s and s[0] is not None:
            samples.append((time.time(), s[0], s[1]))


async def run(mode, steps, minutes, warmup, tee=None):
    e = env()
    db = config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    port = int(config_value("gameProtocolPort") or 7172)
    gs = grounds()
    # the bot plan for the whole run, in the order bots join
    plan = []
    if mode == "ramp":
        for i in range(max(steps)):
            plan.append((i, gs[i % len(gs)]["id"]))
    else:
        i = 0
        prev = 0
        for n in steps:
            for g in gs:
                for _ in range(n - prev):
                    plan.append((i, g["id"]))
                    i += 1
            prev = n
    plan_rows, logins = make_bots(e, db, plan)
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("\n".join(plan_rows) + "\n")
    srv = Server(e, plan_file, tee)
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (see .build/loadtest.log)")
    print(f"server online (database {db}, game port {port}); {len(logins)} bots planned", flush=True)
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    tasks, samples, results = [], [], []
    started = 0
    await watch(srv, 30, samples)                 # idle baseline
    base = lag_lines(srv, 0, time.time())
    results.append(dict(bots=0, **summarise(base, samples, 0, time.time())))
    try:
        for n in steps:
            want = n if mode == "ramp" else n * len(gs)
            new = logins[started:want]
            for name, token, _gid in new:
                tasks.append(asyncio.create_task(loadbot.Bot(name, token, "127.0.0.1", port, stats).run(10 ** 6)))
                await asyncio.sleep(0.6)   # the engine blocks an address that connects more than 5 times 0.5 s apart
            started = want
            t0 = time.time()
            print(time.strftime("%H:%M:%S"), f"{want} bots joined; measuring", flush=True)
            await watch(srv, warmup * 60, samples)
            t1 = time.time()
            k0 = kill_totals(srv, t1)
            await watch(srv, (minutes - warmup) * 60, samples)
            t2 = time.time()
            k1 = kill_totals(srv, t2)
            row = dict(bots=want, online=stats["online"] - stats["failed"], failed=stats["failed"],
                       **summarise(lag_lines(srv, t1, t2), samples, t1, t2))
            if mode == "capacity":
                per = {}
                for g in gs:
                    a, b = k0.get(g["id"]), k1.get(g["id"])
                    if a and b and b[0] > a[0]:
                        hours = (b[0] - a[0]) / 3600
                        per[g["id"]] = dict(bots=b[1], kills=b[2] - a[2], kph_per_bot=round((b[2] - a[2]) / hours / max(1, b[1])),
                                            crowd=b[3], alive=b[4])
                row["grounds"] = per
            results.append(row)
            print(time.strftime("%H:%M:%S"), json.dumps(row), flush=True)
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        srv.stop()
    out = ROOT / ".local" / f"loadtest_{mode}{'_tee' if tee else ''}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(mode=mode, steps=steps, minutes=minutes, when=time.strftime("%Y-%m-%d %H:%M"),
                                   results=results, errors=stats["errors"][:20]), indent=1))
    print("results:", out)
    if stats["errors"]:
        print("client errors (first 5):", *stats["errors"][:5], sep="\n  ")


ADDON_QUESTS = {   # class -> (giver, [(target, count)] for addon 1 and addon 2); must match lib/spirebound/quests.lua
    # AD5 (2026-11-27): addon 2 of Ranger, Arcanist and Mystic is a hunt: (kind, 15, ground) brings the named target out
    4: ("Captain Dorrow", [("Moonhowl", 1), ("Granite Warden", 1)]),
    3: ("Hunter Brannoch", [("Blackthorn", 1), ("Deadeye Sorrel", 1, ("Bandit Crossbowman", 15, "smugglers_ridge"))]),
    1: ("Vesper", [("Prism Shardling", 1), ("The Page-Thief", 1, ("Hedge Hexer", 15, "bandit_road"))]),
    2: ("Fisher Corwin", [("Mossback Snapper", 1), ("Glasswing", 1, ("Field Shardling", 15, "shard_fields"))]),
}


async def addon_test():
    """6.5c end-to-end: each class earns both addons through the real NPC dialogue and kill events."""
    e = env()
    db = config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    port = int(config_value("gameProtocolPort") or 7172)
    vocs = [4, 3, 1, 2]
    plan = [(900 + i, "starter_west") for i in range(4)]
    # a fresh start every time: the test characters are deleted and made again (no quests, no addons)
    sql(e, db, "DELETE FROM players WHERE name IN ('Loadbot 900', 'Loadbot 901', 'Loadbot 902', 'Loadbot 903');")
    _rows, logins = make_bots(e, db, plan, level=26, vocs=vocs)
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("")                  # no hunting brain for these: they only follow their script
    srv = Server(e, plan_file)
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (see .build/loadtest.log)")
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    tasks = []
    for (name, token, _g), voc in zip(logins, vocs):
        giver, steps = ADDON_QUESTS[voc]
        script = [(3, "say", "/lt state")]
        for target, count, *hunt in steps:
            script += [(1, "say", "/lt goto " + giver), (2, "say", "hi"), (2, "npc", "outfit"), (2, "npc", "yes"),
                       (1, "say", "/lt state")]
            if hunt:                          # the hunt: 15 of the kind inside the ground first (they call it out)
                kind, n, ground = hunt[0]
                script += [(1, "say", f"/lt goto loop_{ground}_b"), (1, "say", f"/lt kill {kind} {n}"), (n * 0.2 + 2, "say", "/lt state")]
            script += [(1, "say", f"/lt kill {target} {count}"), (count * 0.2 + 1, "say", "/lt state")]
            script += [(1, "say", "/lt goto " + giver), (2, "say", "hi"), (2, "npc", "report"), (2, "npc", "bye"),
                       (1, "say", "/lt state")]
        tasks.append(asyncio.create_task(loadbot.Bot(name, token, "127.0.0.1", port, stats, script).run(5)))
        await asyncio.sleep(0.6)
    try:
        await asyncio.gather(*tasks)
        await asyncio.sleep(3)
    finally:
        srv.stop()
    srv.poll_log()
    final = {}
    for _t, line in srv.lines:
        m = re.search(r"state (Loadbot \d+) voc=(\d) quests=(\S*) addons=(\S*)", line)
        if m:
            final[m.group(1)] = (int(m.group(2)), m.group(3), m.group(4))
    ok = len(final) == 4 and not stats["errors"]
    for name, (voc, quests, addons) in sorted(final.items()):
        own = addons.split(",") if addons else []
        # the engine only reports outfits of the character's own sex as owned, so check the outfit it wears
        looks = {a.split("+")[0] for a in own}
        both = any(f"{lk}+1" in own and f"{lk}+2" in own for lk in looks)
        print(f"{name} (class {voc}): quests {quests or '-'}; addons {addons or 'none'} -> {'PASS' if both else 'FAIL'}")
        ok = ok and both
    if stats["errors"]:
        print("client errors:", *stats["errors"][:5], sep="\n  ")
    print("addon test:", "PASS" if ok else "FAIL")
    return ok


# ---------------------------------------------------------------- review: real characters check the Floor 1 review fixes
# Each case: name, class, level, the scripts of its logins one after another (a death ends a login), and a check over
# the "[LOADTEST] rv <what> <character> key=value ..." lines its character logged (scripts/spirebound/dev_review.lua).
def _rv(lines, what):
    return [kv for w, kv in lines if w == what]


def _check_hardcore(lines):
    before, after = _rv(lines, "before_death")[0], _rv(lines, "state")[-1]
    return after["exp"] < before["exp"], f"blessings {before['bless']}, experience {before['exp']} -> {after['exp']}"


def _check_normal(lines):
    before, after = _rv(lines, "before_death")[0], _rv(lines, "state")[-1]
    return (before["bless"] == 8 and after["exp"] == before["exp"],
            f"blessings {before['bless']}, experience {before['exp']} -> {after['exp']}")


def _check_weapon(lines):
    hits = [h["dealt"] for h in _rv(lines, "hit")]
    power = _rv(lines, "weapon")[0]["power"]
    # the test monster (a Ruin Sentinel) shrugs off 10% of physical damage, and Mastery adds a little on top of the
    # weapon, so: the armed hit must be at least the bare hit times the weapon's power
    return (len(hits) == 2 and hits[0] > 0 and power > 150 and hits[1] >= hits[0] * power / 100 - 2,
            f"a hit of 100 bare-handed deals {hits[0]}; with a maxed Stairlord's Edge (power {power}%) it deals {hits[1]}")


def _xp(lines):
    return _rv(lines, "xp")[0]["gained"]


def _check_xp_plain(lines):
    return _xp(lines) > 0, f"{_xp(lines)} experience for the kill"


def _check_xp_ratio(want, what):
    def check(lines, all_lines=None):
        base = _xp(all_lines["XP plain"])
        got = _xp(lines)
        return abs(got - base * want) <= 2, f"{got} experience against {base} plain ({what})"
    check.needs_all = True
    return check


def _check_loot(lines, all_lines=None):
    off = _s0(all_lines["CB loot, bot off"], "loot")[0]
    on = _s0(lines, "loot")[0]
    a, b = off["bag"] + off["bank"] + off["left"], on["bag"] + on["bank"] + on["left"]
    return (a > 0 and 0.3 * a <= b <= 0.7 * a,
            f"{on['kills']} Road Bandits: {b} coins with the cavebot on against {a} with it off")


_check_loot.needs_all = True

def _check_skill(lines, all_lines=None):
    old = _rv(all_lines["SK old"], "skill")[0]["tries"]
    young = _rv(lines, "skill")[0]["tries"]
    return abs(young - 2 * old) <= 2, f"1000 tries of training count as {young} at level 30 against {old} at level 55"


_check_skill.needs_all = True

XP_MONSTER = "Thornsnap"
def _world_point(name):
    m = re.search(r'\["%s"\] = Position\((\d+), (\d+), (\d+)\)' % name,
                  (ROOT / "server/data-spirebound/lib/spirebound/world_points.lua").read_text())
    return tuple(int(v) for v in m.groups())


UNDERKEEP_BOX = "%d %d %d 3515 2" % _world_point("underkeep_chest")   # the altar the map uses as the strongbox (on a carpet)


ROD_ON_RIVER = "1121 1213 7 3483 1 1125 1213 7"   # the rod lying beside you, on a river tile by the Millcross bridge


def _check_fish(lines):
    t = [r["tries"] for r in _rv(lines, "fishstate")]
    good = len(t) == 4 and t[1] > t[0] and t[2] == t[1] and t[3] > t[2]
    return good, "fishing tries: start %s, cast %s, cast again 0.7 s later %s (refused), 2.7 s later %s" % tuple((t + [None] * 4)[:4])


MEADOW = [(1250, 1052, 7), (1250, 1056, 7), (1250, 1060, 7)]   # open meadow east of the labyrinth corridor
_h = _world_point("boss_private_floor1")
BOSS_HALL = (_h[0] + 2, _h[1] + 4, _h[2])                     # inside the private boss hall
_t = _world_point("temple_hearthgate")
HEARTH_SQUARE = (_t[0] + 2, _t[1] + 2, _t[2])                # in Hearthgate, beside the Hearthstone (R10b)


def crystal_steps(mode, at, choice, iid=3251, before=()):
    x, y, z = at
    return [list(before) + [(3, "say", "/rv crystalfloor %s %d %d %d %d" % (mode, x, y, z, iid)), (1, "use", "%d %d %d %d 1" % (x - 1, y, z, iid)),
             (1, "modal", "7301 1 %d" % choice), (5, "say", "/rv crystalcount")]]


def _check_crystal(want):
    def check(lines):
        f, c = _rv(lines, "crystalfloor")[0], _rv(lines, "crystalcount")[-1]
        here = (c["x"], c["y"], c["z"])
        town = tuple(int(v) for v in f["town"].split(","))
        ground = tuple(int(v) for v in f["ground"].split(","))
        spot = tuple(int(v) for v in f["spot"].split(","))
        if want == "town":
            good = max(abs(here[0] - town[0]), abs(here[1] - town[1])) <= 2 and here[2] == town[2]
        elif want == "ground":
            good = max(abs(here[0] - ground[0]), abs(here[1] - ground[1])) <= 2 and here[2] == ground[2]
        else:                                # refused: still standing beside the crystal's tile
            good = here == (spot[0] + 1, spot[1], spot[2])
        return good, "now at %s (town %s, %s gate %s)" % (here, town, f["gid"], ground)
    return check


CHEST_BANDIT = "%d %d %d 4073 1" % _world_point("chest_bandit_road")


def _check_chest(lines):
    p, s = _rv(lines, "chestprep"), _rv(lines, "state")
    first, second = s[0]["gold"] - p[0]["gold"], s[1]["gold"] - p[1]["gold"]
    return first > 0 and 0 <= second < first, "first character +%d, second character of the account +%d (the daily refill)" % (first, second)


def _check_n5(lines):
    prep, r, q = _rv(lines, "tonightprep")[0], _rv(lines, "tonight")[0], _rv(lines, "quizask")
    gained = r["points"] - prep["points"]
    shown = all(r[k] == 1 for k in ("season", "daily", "beacon", "chronicle", "extras"))
    good = (r["pathlogin"] == 1 and r["paidtoday"] == 1 and gained >= 10 and r["gold"] > prep["gold"] and shown
            and len(q) == 2 and q[0]["asked"] == 0 and q[1]["asked"] == 1)
    return good, ("Path login goal %s (+%d points), daily reward paid %s (gold %s -> %s), Tonight: Path %s, daily %s, Beacon %s, "
                  "Chronicle %s, extras %s (%s lines); quiz on a weekday %s, on a weekend %s"
                  % (r["pathlogin"], gained, r["paidtoday"], prep["gold"], r["gold"], r["season"], r["daily"], r["beacon"],
                     r["chronicle"], r["extras"], r["lines"], q[0]["asked"] if q else "-", q[1]["asked"] if len(q) > 1 else "-"))


def _check_dg(kind, want):
    def check(lines):
        r = _rv(lines, "dg")[0]
        return r["verdict"] == want, f"{kind}: {r['verdict']} (want {want}; pvp loss {r.get('pvp_loss')}, partner loss {r.get('other_loss')}, zone {r.get('zone')})"
    return check


def _check_sk_kill(lines):
    """SK2: a monster killed with a sword in hand counts for the Twin Fang trial and for the daily goal that replaced
    "land 25 combos" (60 kills, the same 10 points); no sword skill is left in the game."""
    prep, kills = _rv(lines, "skprep")[0], _rv(lines, "skkill")
    a, b = kills[0], kills[-1]
    ok = (prep["blade"] == 1 and a["kills"] == 1 and b["kills"] == 60 and a["daily"] == 1 and a["dailydone"] == 0
          and b["dailydone"] == 1 and b["points"] - a["points"] >= 10 and b["skills"] == 0)
    return ok, (f"sword in hand: trial count {a['kills']} then {b['kills']} after 60 kills; daily goal {a['daily']} of 60, "
                f"done={b['dailydone']} with {b['points'] - a['points']} points; sword skills loaded: {b['skills']}")


def _check_sk_trial(lines):
    """SK2: 999 sword kills and the trial tile stays quiet; the 1,000th kill and it wakes the Warden; beating it makes a
    Twin Fang holder with the title and none of the three old abilities."""
    prep, t, after = _rv(lines, "skprep")[0], _rv(lines, "sktrial"), _rv(lines, "skafter")
    ok = (prep["sword"] >= 80 and t[0]["warden"] == 0 and t[0]["ontile"] == 0 and t[0]["kills"] == 999
          and t[1]["warden"] == 1 and t[1]["kills"] == 1000 and after[0]["holder"] == 0
          and after[1]["holder"] == 1 and after[1]["title"] == 1 and after[1]["abilities"] == 0)
    return ok, (f"sword skill {prep['sword']}: at {t[0]['kills']} kills Warden={t[0]['warden']} (sent back: {1 - t[0]['ontile']}); at "
                f"{t[1]['kills']} kills Warden={t[1]['warden']}; after the win holder={after[1]['holder']}, title={after[1]['title']}, "
                f"old abilities in the game: {after[1]['abilities']}")


_SP2_SPOT = [0]


def _sp2_spot():
    """The next free patch of ground for a spell case (the cases run side by side)."""
    _SP2_SPOT[0] += 1
    return _SP2_SPOT[0] - 1


def _sp2(steps, at=None):
    """SP2: one login's script. steps: ("level", n) | ("set", layout) | ("say", words[, wait]) | ("state",) | ("hurt",) | ("clear",)."""
    if at is None:                      # the cases run side by side: each gets its own patch of open ground
        at = "1246 %d 7" % (1060 + 10 * _SP2_SPOT[0])
        _SP2_SPOT[0] += 1
    out = [(3, "say", "/s0 jump " + at)]
    for st in steps:
        if st[0] == "level":
            out.append((1, "say", "/s0 level %d" % st[1]))
        elif st[0] == "set":
            out += [(1, "say", "/rv spclear"), (0.5, "say", "/rv spset " + st[1])]
        elif st[0] == "say":
            out += [(2.6, "say", st[1]), (st[2] if len(st) > 2 else 2.5, "say", "/rv spstate")]
        elif st[0] == "aimsay":         # target and cast in one breath, before the weapon's own hit can land
            out += [(2.6, "say", "/rv spaim"), (0.05, "say", st[1]), (0.3, "say", "/rv spstate")]
        elif st[0] == "hurt":
            out.append((1, "say", "/rv sphurt"))
        elif st[0] == "state":
            out.append((st[1] if len(st) > 1 else 3, "say", "/rv spstate"))
    return [out + [(1, "say", "/rv spclear")]]


def _sp2_check(expect, words):
    """expect: one dict per sp2state line, each key compared exactly, or with (lo, hi) as a range."""
    def check(lines):
        got = _rv(lines, "sp2state")
        bad = []
        for i, want in enumerate(expect):
            if i >= len(got):
                bad.append("state %d missing" % (i + 1))
                continue
            for k, v in want.items():
                g = got[i].get(k)
                ok = (v[0] <= g <= v[1]) if isinstance(v, tuple) else g == v
                if not ok:
                    bad.append("state %d: %s is %s, wanted %s" % (i + 1, k, g, v))
        for st in _rv(lines, "sp2set"):
            if st.get("clear") != st.get("of"):
                bad.append("the test spot is not open ground (%s of %s squares clear)" % (st.get("clear"), st.get("of")))
        seen = "; ".join(", ".join("%s %s" % (k, g.get(k)) for k in sorted(set(k for w in expect for k in w))) for g in got)
        return not bad, words + " [" + seen + "]" + (" BUT " + "; ".join(bad) if bad else "")
    return check


REVIEW_CASES = [
    # SP2 (2026-12-21): the class clocks through the real cast path: the character says the spell's words
    dict(name="SP2 Vanguard: Crescent Cut comes at 12 and cuts the three squares in front", voc=4, level=11, stay=4,
         logins=_sp2([("set", "front"), ("say", "crescent cut"), ("level", 12), ("say", "crescent cut")]),
         check=_sp2_check([dict(hit=0), dict(hit=3, lasthit=0)], "refused at 11; at 12 three of the four rats, not the one behind")),
    # SP3 (2026-12-25): Worldfire became Elemental Chaos; three hits a creature must add up to the one it dealt
    dict(name="SP3 Arcanist: Elemental Chaos hits the whole cluster, for 800 mana", voc=1, level=300, stay=4,
         logins=_sp2([("set", "cluster"), ("say", "worldfire", 4), ("set", "cluster"), ("say", "elemental chaos", 4)]),
         check=_sp2_check([dict(hit=(0, 1), spent=(0, 30)), dict(hit=6, spent=(800, 830))], "the old words cast nothing (the wand alone touches one rat); the new ones hit all six")),
    # Jay, 2026-12-27: the dart lands, then lightning forks over the eight tiles around it (it jumped from rat to rat before)
    dict(name="SP4 Arcanist: Arc Bolt strikes the target and everything around it, once its dart lands", voc=1, level=12, stay=4,
         logins=_sp2([("set", "cluster"), ("aimsay", "arc bolt"), ("state", 1)]),
         check=_sp2_check([dict(hit=(0, 5), mult=100), dict(lasthit=0)], "the target and the four beside it, not the far rat")),
    # Jay, 2026-12-27: Snare became Pinning Shot: an arrow that strikes and holds; the old word casts nothing
    dict(name="SP4b Ranger: Pinning Shot strikes and holds its target; the word snare is gone", voc=3, level=14, stay=4,
         logins=_sp2([("set", "single"), ("aimsay", "pinning shot"), ("set", "single"), ("aimsay", "snare")]),
         check=_sp2_check([dict(hit=1, held=1), dict(held=0)], "the shot hits and holds one rat; the old word holds nothing")),
    # Jay, 2026-12-27: with a finisher the monster stays standing until the picture strikes it dead
    dict(name="SH4 a finisher holds the fall until it strikes", voc=4, level=30, stay=4,
         logins=[[(3, "say", "/s0 jump 1246 1180 7"), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (1, "say", "/rv fin Meadow Wolf"), (8, "say", "/rv fin Field Rat"), (8, "say", "/rv fin Ember Sprite"), (8, "say", "/rv where")]],
         check=lambda lines: ((lambda r: (
             len(r) >= 2 and all(x["dead"] == 1 and 590 <= x["held"] <= 700 and x["early"] == 0 and x["moved"] == 0 and x["hurt"] == 0
                                 and (x["worth"] == 0 or (x["body"] >= 1 and x["xp"] > 0)) for x in r if x["made"]),
             "; ".join("held %(held)s ms, body early %(early)s, moved %(moved)s, hurt you %(hurt)s, body after %(body)s, xp %(xp)s" % x if x["made"] else "not made" for x in r)))
             (_rv(lines, "fin")))),
    dict(name="SP2 Vanguard: Whirlwind comes at 18 (33 before)", voc=4, level=17, stay=4,
         logins=_sp2([("set", "ring"), ("say", "whirlwind"), ("level", 18), ("say", "whirlwind")]),
         check=_sp2_check([dict(hit=0), dict(hit=8, lasthit=0)], "refused at 17; at 18 the eight rats around, not the one two steps off")),
    dict(name="SP2 Vanguard: Earthsplitter, Tremor Stomp and Hew", voc=4, level=52, stay=4,
         logins=_sp2([("set", "line"), ("say", "earthsplitter"), ("set", "ring"), ("say", "tremor stomp", 0.5),
                      ("set", "single hurt"), ("say", "heavy strike"), ("level", 53), ("say", "heavy strike"),
                      ("set", "single"), ("say", "heavy strike")]),
         check=_sp2_check([dict(hit=5, lasthit=0), dict(hit=8, held=8, lasthit=0), dict(mult=100), dict(mult=133), dict(mult=100)],
                          "the crack takes five in a row; the stomp hits and pins the eight around; Heavy Strike on a hurt rat is plain at 52, a third harder at 53, plain on a healthy one")),
    dict(name="SP2 Ranger: Piercing Shot learns Ambush at 18; Ambush Shot is gone", voc=3, level=17, stay=4,
         logins=_sp2([("set", "far"), ("say", "piercing shot"), ("level", 18), ("set", "far"), ("say", "piercing shot"), ("say", "piercing shot"),
                      ("set", "far"), ("say", "ambush shot")]),
         check=_sp2_check([dict(mult=100), dict(mult=150), dict(mult=100), dict(mult=0)],
                          "plain on an untouched rat at 17; at 18 half again on an untouched one and plain once it is hurt; 'ambush shot' casts nothing")),
    dict(name="SP2 Ranger: Lance Shot, Hobble, and Double Nock becomes Rapid Volley", voc=3, level=51, stay=4,
         logins=_sp2([("set", "line"), ("say", "lance shot"), ("set", "single"), ("say", "recoil shot", 1.2), ("say", "double nock"),
                      ("level", 52), ("set", "single"), ("say", "recoil shot", 1.2), ("level", 58), ("set", "single"), ("say", "double nock"), ("say", "rapid volley")]),
         check=_sp2_check([dict(hit=7, lasthit=0), dict(mult=100, slow=0), dict(mult=100), dict(mult=100, slow=1), dict(mult=0), dict(mult=100)],
                          "the lance takes seven in a row, not the eighth; Recoil Shot slows only from 52; Double Nock works at 51 and is refused at 58, where Rapid Volley casts")),
    dict(name="SP2 Arcanist: Cinder Burst comes at 6", voc=1, level=5, stay=4,
         logins=_sp2([("set", "cluster"), ("say", "cinder burst"), ("level", 6), ("say", "cinder burst")]),
         check=_sp2_check([dict(hit=(0, 1)), dict(hit=5, lasthit=0)], "refused at 5 (only the wand's own shot lands); at 6 the target and the four beside it, not the far rat")),
    dict(name="SP2 Arcanist: Ember Strike learns Brand at 31; Searing Brand is gone", voc=1, level=30, stay=4,
         logins=_sp2([("set", "single"), ("say", "ember strike", 1), ("level", 31), ("set", "single"), ("say", "ember strike", 1),
                      ("set", "single"), ("say", "searing brand")]),
         check=_sp2_check([dict(mult=100, burning=0), dict(mult=100, burning=1), dict(mult=0, burning=0)],
                          "at 30 the rat takes the hit and does not burn; at 31 it goes on burning; 'searing brand' casts nothing")),
    dict(name="SP2 Arcanist: Static Field and the Comet", voc=1, level=51, stay=4,
         logins=_sp2([("set", "cluster"), ("say", "static field", 4), ("set", "single"), ("say", "ember barrage"), ("level", 52), ("set", "single"), ("say", "ember barrage")]),
         check=_sp2_check([dict(hit=5, lasthit=0), dict(mult=100, finale=0, extra=0), dict(mult=100, finale=1, extra=40)],
                          "the field hurts the five standing in it; the barrage is plain at 51 and ends in a comet at 52 (40 more mana)")),
    dict(name="SP2 Mystic: Mend Other at 5, Springtide at 17, the Spike at 52", voc=2, level=4, stay=4,
         logins=_sp2([("set", "front"), ("hurt",), ("say", "mend other"), ("level", 5), ("say", "mend other"), ("level", 16), ("hurt",), ("say", "springtide"),
                      ("level", 17), ("say", "springtide"), ("level", 51), ("set", "single"), ("say", "hailshards"), ("level", 52), ("set", "single"), ("say", "hailshards")]),
         check=_sp2_check([dict(health=(1, 20)), dict(health=(21, 99999)), dict(health=(1, 20)), dict(health=(21, 99999)), dict(mult=100, finale=0, extra=0), dict(mult=100, finale=1, extra=35)],
                          "no heal for a friend at 4, one at 5; no party heal at 16, one at 17; Hailshards plain at 51, ending in a spike at 52 (35 more mana)")),
    dict(name="SP2 the mana shield: cheaper per hit at rank 2 and 3, and it warns at a quarter mana", voc=1, level=30, stay=4,
         logins=[[(3, "say", "/rv spward 0"), (1, "say", "mana ward"), (2.5, "say", "/rv spward 0"), (0.5, "say", "/rv sphit 100"),
                  (0.5, "say", "/rv spward 40"), (0.5, "say", "/rv sphit 100"), (0.5, "say", "/rv spward 250"), (0.5, "say", "/rv sphit 100"),
                  (0.5, "say", "/rv sphit 100 550"), (0.5, "say", "/rv sphit 100 1500")]],
         check=lambda lines: ((lambda w, h: (
             [x["rank"] for x in w[1:]] == [1, 2, 3] and w[1]["shield"] == 1 and h[0]["mana"] > h[1]["mana"] > h[2]["mana"] and abs(h[1]["mana"] - 0.9 * h[0]["mana"]) <= 1 and abs(h[2]["mana"] - 0.8 * h[0]["mana"]) <= 1
             and all(x["health"] == 0 for x in h) and h[3]["warned"] == 1 and h[4]["warned"] == 0,
             "a hit of 100 on the shield costs %s mana at ranks %s, no health; from 550 of 2,000 mana it warns (%s), from 1,500 it does not (%s)"
             % ([x["mana"] for x in h[:3]], [x["rank"] for x in w[1:]], h[3]["warned"], h[4]["warned"])))(_rv(lines, "spward"), _rv(lines, "sphit")))),
    dict(name="SP2 ranks: real casts are counted, the 400th Heavy Strike makes rank 2, and the list is told the next unlock", voc=4, level=12, stay=4,
         logins=[[(3, "say", "/s0 jump 1246 1180 7"), (1, "say", "/rv spset single"),
             (0.5, "say", "/rv sprank heavy strike 398"), (2.2, "say", "heavy strike"), (0.5, "say", "/rv sprank heavy strike"),
             (2.2, "say", "heavy strike"), (0.5, "say", "/rv sprank heavy strike"), (0.5, "say", "/s0 level 15"), (1, "say", "/rv sprank heavy strike"),
             (0.5, "say", "/rv spclear")]],
         check=lambda lines: ((lambda r: (
             len(r) == 4 and [(x["casts"], x["rank"]) for x in r] == [(398, 1), (399, 1), (400, 2), (400, 2)]
             and (r[0]["nextlevel"], r[0]["next"]) == (14, "Skystep") and (r[3]["nextlevel"], r[3]["next"]) == (16, "Quickstep") and r[0]["listed"] == 1,
             "casts and ranks %s; next unlock at 12: %s at %s, at 15: %s at %s"
             % ([(x["casts"], x["rank"]) for x in r], r[0]["next"], r[0]["nextlevel"], r[-1]["next"], r[-1]["nextlevel"])))(_rv(lines, "sprank")))),
    # 2026-12-22: the list showed Hearthbreaker and Ember Crown as known spells; they come from Mastery, not levels
    dict(name="SP2 the spell list: a style ability or Lost Art not yet earned is told to the list as not owned", voc=4, level=12, stay=3,
         logins=[[(3, "say", "/rv sprank heavy strike")]],
         check=lambda lines: ((lambda r: (
             len(r) == 1 and r[0]["heldstyle"] == 1 and r[0]["held"] >= 3,
             "a level 12 Vanguard without Mastery 10: %s special spells not owned, its own style ability among them: %s"
             % (r[0].get("held") if r else "?", r[0].get("heldstyle") if r else "?")))(_rv(lines, "sprank")))),
    # the exploit review's farming routes (docs/reviews/exploit-review-2026-12-22.md): a cast counts only in a real fight
    dict(name="SP2 ranks cannot be farmed: a spell cast at nothing, or on a creature that gives no experience, does not count", voc=4, level=20, stay=4,
         logins=[[(3, "say", "/s0 jump 1246 %d 7" % (1060 + 10 * _sp2_spot())), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (0.5, "say", "/rv sprank whirlwind 0"), (2.6, "say", "whirlwind"), (1, "say", "/rv sprank whirlwind"),
                  (0.5, "say", "/rv spdummy"), (0.5, "say", "/rv sprank heavy strike 0"), (2.6, "say", "heavy strike"), (1, "say", "/rv sprank heavy strike"),
                  (0.5, "say", "/rv spclear"), (0.5, "say", "/rv spset single"), (2.6, "say", "heavy strike"), (1, "say", "/rv sprank heavy strike"),
                  (0.5, "say", "/rv spclear"), (0.5, "say", "/rv spset ring"), (2.6, "say", "whirlwind"), (1, "say", "/rv sprank whirlwind"),
                  (0.5, "say", "/rv spclear")]],
         check=lambda lines: ((lambda r, d: (
             [(x["words"], x["casts"]) for x in r] == [("whirlwind", 0), ("whirlwind", 0), ("heavy_strike", 0), ("heavy_strike", 0), ("heavy_strike", 1), ("whirlwind", 1)]
             and len(d) == 1 and d[0]["made"] == 1 and d[0]["experience"] == 0,
             "Whirlwind at nothing %s; Heavy Strike on a no-experience creature %s, on a real rat %s; Whirlwind on eight rats %s (one cast, one count)"
             % (r[1]["casts"] if len(r) > 1 else "?", r[3]["casts"] if len(r) > 3 else "?", r[4]["casts"] if len(r) > 4 else "?", r[5]["casts"] if len(r) > 5 else "?")))(
                 _rv(lines, "sprank"), _rv(lines, "spdummy")))),
    dict(name="SP2 ranks cannot be farmed: the shield and a heal count nothing in the temple, and only for a monster's hit outside", voc=2, level=30, stay=4,
         logins=[[(3, "say", "/s0 jump 1232 1285 7"),
                  (1, "say", "/rv sprank mist veil 0"), (2.6, "say", "mist veil"), (1, "say", "/rv sprank mist veil"), (0.5, "say", "/rv sphit 100"), (0.5, "say", "/rv sprank mist veil"),
                  (0.5, "say", "/rv sprank mend other 0"), (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other"),
                  (0.5, "say", "/rv sphurt"), (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other"),
                  (1, "say", "/s0 jump 1246 %d 7" % (1060 + 10 * _sp2_spot())), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (0.5, "say", "/rv sphit 100"), (0.5, "say", "/rv sprank mist veil"), (0.5, "say", "/rv sphit 100"), (0.5, "say", "/rv sprank mist veil"),
                  (0.5, "say", "/rv sphit 12 0"), (0.5, "say", "/rv sprank mend other"), (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other"),
                  (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other")]],
         check=lambda lines: ((lambda r: (
             [x["casts"] for x in r if x["words"] == "mist_veil"] == [0, 0, 0, 1, 1]
             and [x["casts"] for x in r if x["words"] == "mend_other"] == [0, 0, 0, 0, 1, 1]
             and [x["pz"] for x in r] == [1] * 6 + [0] * 5,
             "Mist Veil: cast in the temple, hit there, then two monster hits outside: %s; Mend Other: on a full bar, on a self-made wound (both in the temple), "
             "before and after healing a monster's hit outside, and once more on a full bar: %s; in the temple for the first six readings: %s"
             % ([x["casts"] for x in r if x["words"] == "mist_veil"][1:], [x["casts"] for x in r if x["words"] == "mend_other"][1:], [x["pz"] for x in r])))(
                 _rv(lines, "sprank")))),
    # 2026-12-22: health a monster took stayed owed after it had grown back, so a later wound could be healed for a count
    dict(name="SP2 ranks cannot be farmed: a monster's hit that has grown back by itself leaves nothing for a heal to count", voc=2, level=30, stay=4,
         logins=[[(3, "say", "/s0 jump 1246 %d 7" % (1060 + 10 * _sp2_spot())), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (0.5, "say", "/rv sprank mend other 0"), (0.5, "say", "/rv sphit 30 0"), (0.5, "say", "/rv spfull"), (0.5, "say", "/rv spself 40"),
                  (0.5, "say", "/rv sprank mend other"), (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other"),
                  (0.5, "say", "/rv sphit 30 0"), (0.5, "say", "/rv sprank mend other"), (2.6, "say", "mend other"), (1, "say", "/rv sprank mend other")]],
         check=lambda lines: ((lambda r, s: (
             [x["casts"] for x in r] == [0, 0, 0, 0, 1] and len(s) == 1 and s[0]["health"] > 0 and r[2]["owed"] == 0 and r[3]["owed"] > 0,
             "a monster's hit, grown back, then a wound no monster made (%s health): the heal counts %s; after a new monster's hit the next heal counts %s"
             % (s[0]["health"] if s else "?", r[2]["casts"] if len(r) > 2 else "?", r[4]["casts"] if len(r) > 4 else "?")))(
                 _rv(lines, "sprank"), _rv(lines, "spself")))),
    # 2026-12-22: the rank rules between two real characters (until now by pure test only)
    dict(name="SP2 a rank gives nothing against a player, and a cast on a player counts nothing", voc=1, level=55, partner="SP2 the player who is struck", stay=3,
         logins=[[(3, "say", "/s0 jump 1278 1056 7"), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (0.5, "say", "/rv spfriend come {partner}"), (1, "say", "/s0 arm"), (1, "redfist", ""),
                  (0.5, "say", "/s0 canhit {partner}"),
                  (0.5, "say", "/rv sprank ember strike 0"), (0.5, "attack", "{partner_id}"), (0.05, "say", "ember strike"), (0.9, "say", "/rv sppvp"),
                  (0.5, "say", "/rv sprank ember strike 9000"), (2.6, "say", "ember strike"), (1.2, "say", "/rv sppvp"),
                  (0.5, "say", "/rv spfriend full {partner}")]],
         check=lambda lines: ((lambda v, c: (
             len(v) == 2 and v[0]["hits"] != "none" and v[1]["hits"] != "none" and v[0]["k"] == 100 and v[1]["k"] == 110
             and v[0]["casts"] == 0 and v[1]["casts"] == 9000 and v[1]["rank"] == 3
             and all(int(h.split(":")[1].split(">")[0]) == int(h.split(">")[1]) for h in str(v[0]["hits"]).split(","))
             and all(abs(int(h.split(":")[1].split(">")[0]) / 1.1 - int(h.split(">")[1])) <= 1 for h in str(v[1]["hits"]).split(",")),
             "may strike: %s; Ember Strike on a player at rank 1: hits %s (origin:before>after), count %s; at rank 3 (a tenth stronger): hits %s, count stays %s"
             % (c[0]["ok"] if c else "?", v[0]["hits"] if v else "?", v[0]["casts"] if v else "?", v[1]["hits"] if len(v) > 1 else "?", v[1]["casts"] if len(v) > 1 else "?")))(
                 _rv(lines, "sppvp"), _s0(lines, "canhit")))),
    dict(name="SP2 the player who is struck", voc=4, level=55, partner="SP2 a rank gives nothing against a player, and a cast on a player counts nothing", stay=2,
         logins=[[(19, "say", "/s0 hp")]],
         check=lambda lines: (len(_s0(lines, "hp")) == 1, "stood there to be struck")),
    dict(name="SP2 a heal counts for a party friend's monster wound, never for a stranger's or for a player's blow", voc=2, level=55, partner="SP2 the friend who is healed", stay=3,
         logins=[[(3, "say", "/s0 jump 1278 1076 7"), (1, "say", "/rv spset single"), (0.5, "say", "/rv spclear"),
                  (0.5, "say", "/rv spfriend come {partner}"), (0.5, "redfist", ""), (0.5, "say", "/s0 canhit {partner}"), (0.5, "say", "/rv sprank mend other 0"),
                  (0.5, "say", "/rv spfriend blow {partner}"), (2.6, "say", 'mend other "{partner}"'), (0.5, "say", "/rv sprank mend other"),
                  (0.5, "say", "/rv spfriend monster {partner}"), (2.6, "say", 'mend other "{partner}"'), (0.5, "say", "/rv sprank mend other"),
                  (0.5, "invite", "{partner_id}"), (7, "say", "/rv spfriend full {partner}"),
                  (0.5, "say", "/rv spfriend blow {partner}"),
                  (0.5, "say", "/rv spfriend monster {partner}"), (2.6, "say", 'mend other "{partner}"'), (0.5, "say", "/rv sprank mend other"),
                  (0.5, "say", "/rv spfriend full {partner}")]],
         check=lambda lines: ((lambda r, f: (
             [x["casts"] for x in r] == [0, 0, 0, 1] and len(f) == 7
             and f[1]["lost"] > 0 and (f[1]["party"], f[1]["owed"]) == (0, 0)                   # a player's blow: nothing owed
             and f[2]["lost"] > 0 and (f[2]["party"], f[2]["owed"]) == (0, f[2]["lost"])        # a stranger's monster wound
             and (f[4]["party"], f[4]["owed"]) == (1, 0)                                        # a blow inside the party
             and f[5]["lost"] > 0 and (f[5]["party"], f[5]["owed"]) == (1, f[5]["lost"])        # a party friend's monster wound
             and f[6]["missing"] == 0,
             "Mend Other on a player the healer struck (lost %s): count %s; on a stranger a monster hit: %s; on a party friend a monster hit: %s "
             "(a blow inside the party took %s health)"
             % (f[1]["lost"] if len(f) > 1 else "?", r[1]["casts"] if len(r) > 1 else "?", r[2]["casts"] if len(r) > 2 else "?",
                r[3]["casts"] if len(r) > 3 else "?", f[4]["lost"] if len(f) > 4 else "?")))(
                 _rv(lines, "sprank"), _rv(lines, "spfriend")))),
    dict(name="SP2 the friend who is healed", voc=4, level=55, partner="SP2 a heal counts for a party friend's monster wound, never for a stranger's or for a player's blow", stay=14,
         logins=[[(16, "join", "{partner_id}"), (1, "say", "/s0 hp")]],
         check=lambda lines: (len(_s0(lines, "hp")) == 1, "joined the healer's party")),
    dict(name="SP2 a Vanguard has no shield to rank: a hit costs health, never mana", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/rv spward 250"), (0.5, "say", "/rv sphit 100")]],
         check=lambda lines: ((lambda w, h: (w[0]["rank"] == 0 and h[0]["mana"] == 0 and h[0]["health"] > 0,
                                             "rank %s, the hit cost %s mana and %s health" % (w[0]["rank"], h[0]["mana"], h[0]["health"])))(_rv(lines, "spward"), _rv(lines, "sphit")))),
    dict(name="SK2 a sword kill counts for the Twin Fang trial and the daily goal", voc=4, level=30,
         logins=[[(3, "say", "/rv skprep 0"), (1, "say", "/rv skkill " + XP_MONSTER), (2, "say", "/rv skkill " + XP_MONSTER + " 59")]],
         stay=10, check=_check_sk_kill),
    dict(name="SK2 the Twin Fang trial: 999 kills refused, 1,000 wakes the Warden, the win gives no abilities", voc=4, level=300,
         logins=[[(3, "say", "/rv skprep 999 open"), (1, "say", "/rv sktrial"), (6, "say", "/rv skkill " + XP_MONSTER),
                  (2, "say", "/rv sktrial win")]], stay=8, check=_check_sk_trial),
    dict(name="B4-0 a maxed weapon really adds its damage", voc=4, level=30,
         logins=[[(3, "say", "/rv hit"), (1, "say", "/rv weapon f1_vanguard_sword 5 1"), (1, "say", "/rv hit")]],
         check=_check_weapon),
    dict(name="XP plain", voc=4, level=30, logins=[[(3, "say", "/rv mode normal"), (1, "say", "/rv xp " + XP_MONSTER)]],
         check=_check_xp_plain),
    dict(name="XP Death Game gives +50%", voc=4, level=30,
         logins=[[(3, "say", "/rv mode deathgame"), (1, "say", "/rv xp " + XP_MONSTER)]],
         check=_check_xp_ratio(1.5, "+50%")),
    dict(name="XP Hardcore gives +25%", voc=4, level=30,
         logins=[[(3, "say", "/rv mode hardcore"), (1, "say", "/rv xp " + XP_MONSTER)]],
         check=_check_xp_ratio(1.25, "+25%")),
    dict(name="XP the cavebot gives 45%", voc=4, level=30, ground="wolf_copse",  # (the starter grounds ban the cavebot: QA16)
        
         logins=[[(3, "say", "/rv mode normal"), (1, "say", "/rv bot on"), (1, "say", "/rv xp " + XP_MONSTER)]],
         check=_check_xp_ratio(0.45, "45%")),
    dict(name="SK old", voc=4, level=55, logins=[[(3, "say", "/rv skill")]],
         check=lambda lines: (_rv(lines, "skill")[0]["tries"] > 0, f"{_rv(lines, 'skill')[0]['tries']} tries at level 55")),
    dict(name="SK skills train twice as fast below level 50", voc=4, level=30, logins=[[(3, "say", "/rv skill")]],
         check=_check_skill),
    dict(name="CB loot, bot off", voc=4, level=30, ground="wolf_copse",  # (the starter grounds ban the cavebot: QA16)
         logins=[[(3, "say", "/s0 offer"), (1, "say", "/s0 loot Road Bandit 200")]], stay=40,
         check=lambda lines: ((lambda r: (r["bag"] + r["bank"] + r["left"] > 0, "%d coins from 200 Road Bandits" % (r["bag"] + r["bank"] + r["left"])))(_s0(lines, "loot")[0]))),
    dict(name="CB loot, bot on: about half the coins", voc=4, level=30, ground="wolf_copse",  # (the starter grounds ban the cavebot: QA16)
        
         logins=[[(3, "say", "/s0 offer"), (1, "say", "/rv bot on"), (1, "say", "/s0 loot Road Bandit 200")]], stay=40, check=_check_loot),

    dict(name="A8-1 a level-15 Hardcore death costs experience", voc=4, level=15, ground="starter_east",
         logins=[[(3, "say", "/rv mode hardcore"), (1, "say", "/rv die")], [(3, "say", "/rv state")]], check=_check_hardcore),
    dict(name="A8-1 a level-15 Normal death costs nothing", voc=4, level=15, ground="starter_east",
         logins=[[(3, "say", "/rv mode normal"), (1, "say", "/rv die")], [(3, "say", "/rv state")]], check=_check_normal),
    dict(name="A4-6 every Axe-Lord fighter gets 10 platinum (in the backpack since QA4)", voc=4, level=60,
         logins=[[(3, "say", "/s0 offer"), (1, "say", "/rv axelord")]], stay=4,
         check=lambda lines: (_rv(lines, "axelord")[0]["bank_gain"] >= 1000, "bank +%(bank_gain)s" % _rv(lines, "axelord")[0])),
    dict(name="I10 the Sealed Shrine's gold once per account", voc=4, level=60, logins=[[(3, "say", "/rv shrine")]], stay=4,
         check=lambda lines: (_rv(lines, "shrine")[0]["first"] == 1000 and _rv(lines, "shrine")[0]["second"] == 0,
                              "first character %(first)s gold, second %(second)s" % _rv(lines, "shrine")[0])),
    dict(name="I10 the daily reward once per account", voc=4, level=30,
         logins=[[(3, "say", "/rv dailyfresh")], [(6, "say", "/rv state")], [(3, "say", "/rv dailyalt")], [(6, "say", "/rv state")]],
         check=lambda lines: (_rv(lines, "state")[0]["gold"] > _rv(lines, "dailyfresh")[0]["gold"]
                              and _rv(lines, "state")[1]["gold"] == _rv(lines, "state")[0]["gold"],
                              "gold %s -> %s at the first login, %s after an 'other character' login" % (
                                  _rv(lines, "dailyfresh")[0]["gold"], _rv(lines, "state")[0]["gold"], _rv(lines, "state")[1]["gold"]))),
    # N5 (Q58): the login streak is the Season Path's first daily goal, everything shows on the Journal's Tonight page,
    # and the lucky climber and the Tower Quiz are weekend extras (the quiz's own step asks nothing when they are off)
    dict(name="N5 a fresh day's login pays the daily reward and the Season Path goal; Tonight shows every reward",
         voc=4, level=30,
         logins=[[(3, "say", "/rv tonightprep")],
                 [(6, "say", "/rv tonight"), (1, "say", "/rv extras off"), (1, "say", "/rv quizask"), (1, "say", "/rv extras on"),
                  (1, "say", "/rv quizask"), (1, "say", "/rv extras clear")]],
         check=_check_n5),
    dict(name="I10 the Underkeep strongbox once per account", voc=4, level=30,
         logins=[[(3, "say", "/rv boxprep fresh"), (1, "use", UNDERKEEP_BOX), (2, "say", "/rv state"),
                  (1, "say", "/rv boxprep"), (1, "use", UNDERKEEP_BOX), (2, "say", "/rv state")]], stay=3,
         check=lambda lines: (_rv(lines, "state")[0]["gold"] - _rv(lines, "boxprep")[0]["gold"] >= 800
                              and _rv(lines, "state")[1]["gold"] == _rv(lines, "boxprep")[1]["gold"],
                              "first open +%d, second (character's own day forgotten) +%d" % (
                                  _rv(lines, "state")[0]["gold"] - _rv(lines, "boxprep")[0]["gold"],
                                  _rv(lines, "state")[1]["gold"] - _rv(lines, "boxprep")[1]["gold"]))),
    dict(name="A7-1 two seconds between fishing casts", voc=4, level=30,
         logins=[[(3, "say", "/rv fishprep"), (1, "usewith", ROD_ON_RIVER), (0.2, "say", "/rv fishstate"),
                  (0.5, "usewith", ROD_ON_RIVER), (0.2, "say", "/rv fishstate"),
                  (2.5, "usewith", ROD_ON_RIVER), (0.2, "say", "/rv fishstate")]], stay=8, check=_check_fish),
    dict(name="A9 the level-9 hint says experience now comes slower", voc=4, level=12, logins=[[(3, "say", "/rv levelnine")]],
         check=lambda lines: (_rv(lines, "level9")[0]["hint"] == 1, "level %(level)s, hint %(hint)s" % _rv(lines, "level9")[0])),
    dict(name="A5-1 the Journal says the Stair Key needs a group", voc=4, level=12, logins=[[(3, "say", "/rv journal")]],
         check=lambda lines: (_rv(lines, "journal")[0]["stairkey_group_line"] == 1, "%(lines)s lines, group line %(stairkey_group_line)s" % _rv(lines, "journal")[0])),
    dict(name="S-1 a shop decoration comes back next season", voc=4, level=30,
         logins=[[(3, "say", "/rv shopon"), (1, "say", "!shop buy candelabrum"), (1, "say", "/rv newseason")],
                 [(6, "say", "/rv shopstate")]],
         check=lambda lines: (_rv(lines, "newseason")[0]["had"] == 1 and _rv(lines, "shopstate")[0]["inbox"] == 1,
                              "bought and carried %s; after the 'new season' login, %s in the Store Inbox" % (
                                  _rv(lines, "newseason")[0]["had"], _rv(lines, "shopstate")[0]["inbox"]))),
    dict(name="T4 a floor perk no longer breaks every hit", voc=4, level=30, logins=[[(3, "say", "/rv perkhit")]],
         check=lambda lines: (_rv(lines, "perkhit")[0]["executioner"] > _rv(lines, "perkhit")[0]["plain"],
                              "100 hit at 20%% health: %(plain)s plain, %(executioner)s with Executioner" % _rv(lines, "perkhit")[0])),
    dict(name="T5 PvP damage is recorded", voc=4, level=60, partner="T5 partner",
         logins=[[(1, "unsecure", ""), (5, "say", "/rv pvpdmg {partner}")]], stay=3,
         check=lambda lines: (_rv(lines, "pvpdmg")[0]["seen"] > 0 and _rv(lines, "pvpdmg")[0]["seen"] == _rv(lines, "pvpdmg")[0]["lost"],
                              "lost %(lost)s, the credit rules saw %(seen)s" % _rv(lines, "pvpdmg")[0])),
    dict(name="T5 partner", voc=4, level=60, logins=[[(1, "unsecure", ""), (1, "say", "/rv state")]], stay=12,
         check=lambda lines: (True, "partner")),
    dict(name="T6 !private refused without the Stair Key", voc=4, level=60,
         logins=[[(3, "say", "/rv privprep"), (1, "say", "!private"), (2, "say", "/rv where")]], stay=3,
         check=lambda lines: (_rv(lines, "privprep")[0]["floor2"] == 1 and _rv(lines, "where")[0]["z"] == 5,
                              "floor 2 open %(floor2)s, key %(key)s" % _rv(lines, "privprep")[0] + ", now on level %(z)s" % _rv(lines, "where")[0])),
    dict(name="T6 !private works with the Stair Key", voc=4, level=60,
         logins=[[(14, "say", "/rv privprep key"), (1, "say", "!private"), (2, "say", "/rv where"), (1, "say", "/rv floorsreset")]], stay=3,
         check=lambda lines: (_rv(lines, "where")[0]["z"] == 4,
                              "key %(key)s" % _rv(lines, "privprep")[0] + ", now on level %(z)s" % _rv(lines, "where")[0])),
    # AR1 the Armoury: an ordinary Tibia sword bought from Weaponsmith Garrick is tiered by him, through the real NPC
    dict(name="AR1 a sword bought from Garrick is tiered by Garrick", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/rv argoto"), (1, "say", "hi"), (1, "npc", "trade"), (1, "buy", "3264 1"),
                  (2, "say", "/rv arwield"), (1, "say", "/rv arstate"), (1, "npc", "upgrade"), (2, "npc", "yes"), (2, "say", "/rv arstate")]],
         check=lambda lines: (lambda w, a, b: (w["bought"] == 1 and a["item"] == 3264 and a["tier"] == 0 and b["item"] == 3264
                                               and b["tier"] == 1 and b["gear"] == "ar_3264" and b["attack"] == a["attack"] + 1
                                               and b["power"] > a["power"] and a["shards"] - b["shards"] == 3 and a["gold"] - b["gold"] == 500,
             "bought %s; in hand %s tier %s attack %s power %s -> %s tier %s attack %s power %s; shards %s -> %s, gold %s -> %s" % (
                 w["bought"], a["name"], a["tier"], a["attack"], a["power"], b["name"], b["tier"], b["attack"], b["power"],
                 a["shards"], b["shards"], a["gold"], b["gold"])))(_rv(lines, "arwield")[0], _rv(lines, "arstate")[0], _rv(lines, "arstate")[-1])),
    # AR2 the ladders in the world: each class finds a ladder piece on a monster of its ground (a real death, corpse
    # and loot callback), reads where it comes from, and drags it into the hand (the game's own level check decides)
    *[dict(name="AR2 %s finds a %s on a %s and wields it" % (who, piece, monster), voc=voc, level=level, stay=2,
           logins=[[(3, "say", "/s0 jump %d %d %d" % spot), (1, "say", "/rv arfind %s|%d|%s" % (monster, iid, roll)), (2, "say", "/rv artake"),
                    (1, "move", "%d %d %d %d 1 65535 6 0 1" % (spot[0] + 1, spot[1], spot[2], iid)), (2, "say", "/rv arworn")]],
           check=(lambda iid, words, worn, quality: lambda lines: (lambda t, w: (
               t["item"] == iid and all(x in t["look"] for x in words) and t["quality"] == quality
               and ((w["item"] == iid and w["quality"] == quality) if worn else w["item"] == 0),
               "dropped %s (%s), look: %s; in hand: %s (%s, power %s, level %s)" % (
                   t["name"], t["quality"], t["look"].replace("_", " "), w["name"], w["quality"], w["power"], w["level"])))(
               _rv(lines, "artake")[0], _rv(lines, "arworn")[0]))(iid, words, worn, quality))
      for who, voc, level, monster, piece, iid, roll, quality, words, worn, spot in [
          ("a Vanguard", 4, 30, "Bristle Boar", "katana", 3300, "0.1", "poor", ("level_8", "Bristle_Boars"), True, (1250, 1052, 7)),
          ("a Ranger", 3, 30, "Meadow Wolf", "elvish bow", 7438, "0.9", "average", ("level_13", "Meadow_Wolves"), True, (1250, 1056, 7)),
          ("an Arcanist", 1, 30, "Reed Snapper", "wand of dragonbreath", 3075, "0.9", "average", ("level_13", "Reed_Snappers"), True, (1250, 1060, 7)),
          ("a Mystic", 2, 30, "Meadow Wolf", "moonlight rod", 3070, "0.9", "average", ("level_13", "Meadow_Wolves"), True, (1252, 1052, 7)),
          ("a Vanguard", 4, 30, "The Paymaster", "spike sword", 3271, "0.1", "fine", ("level_26", "The_Paymaster"), True, (1252, 1056, 7)),
          ("a level 10 Ranger", 3, 10, "Meadow Wolf", "elvish bow", 7438, "0.9", "average", ("level_13",), False, (1252, 1060, 7))]],
    # AR2: shops price by rung: a level 1 club costs what a level 1 sabre costs
    dict(name="AR2 a club and a sabre at Garrick cost the same", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/rv argoto"), (1, "say", "hi"), (1, "npc", "trade"), (1, "say", "/rv argold"), (1, "buy", "3270 1"),
                  (2, "say", "/rv argold"), (1, "buy", "3273 1"), (2, "say", "/rv argold")]],
         check=lambda lines: (lambda g: (g[0]["gold"] - g[1]["gold"] == g[1]["gold"] - g[2]["gold"] == 35,
                                         "gold %s -> %s (club) -> %s (sabre)" % (g[0]["gold"], g[1]["gold"], g[2]["gold"])))(_rv(lines, "argold"))),
] + [
    # AR3: a level 20 of each class opens !upgrade and is shown the next rung of its ladders and where it comes from
    dict(name=f"AR3 a level 20 {who} is shown its next rung", voc=voc, level=20, stay=2,
         logins=[[(3, "say", "!upgrade"), (2, "say", "/rv arladder")]],
         check=(lambda want: lambda lines: (lambda r: (r["kinds"] >= 4 and all(w in r["nexts"] for w in want),
                                                        "%s kinds; %s" % (r["kinds"], r["nexts"].replace("_", " ")[:400])))(_rv(lines, "arladder")[0]))(want))
    for who, voc, want in [("Vanguard", 4, ("NEXT:_spike_sword_at_level_26", "two_handed_sword_at_level_22._Dropped_by_Bandit_Captains")),
                           ("Ranger", 3, ("NEXT:_royal_spear_at_level_26._Dropped_by", "NEXT:_elven_legs",
                                                       "NEXT:_hawkline_recurve_at_level_28._Dropped_by_Deadeye_Sorrel")),   # AR5
                           ("Arcanist", 1, ("NEXT:_wand_of_draconia_at_level_24._Dropped_by_Bandit_Captains", "NEXT:_spirit_cloak")),
                           ("Mystic", 2, ("NEXT:_northwind_rod_at_level_24._Dropped_by", "NEXT:_spirit_cloak"))]
] + [
    dict(name="TC1 buy an Amber Waycrystal from the Runewright", voc=4, level=30,
         logins=[[(3, "say", "/rv goto Runewright Mael"), (1, "say", "hi"), (1, "npc", "trade"), (1, "buy", "3251 1"),
                  (1, "say", "/rv crystalcount")]], stay=3,
         check=lambda lines: (_rv(lines, "crystalcount")[0]["carried"] == 1 and _rv(lines, "goto")[0]["gold"] - 150 >= 0,
                              "carried %(carried)s after buying" % _rv(lines, "crystalcount")[0])),
    # R10b, the fares between the floor towns: Hearthgate's Runewright sells the Verdant Waycrystal (the fare up), and one
    # used in Hearthgate with Floor 2 open takes the climber to Highrest (Floor 2 is sealed again afterwards: the test
    # database is shared with the boot test)
    dict(name="R10b Runewright Mael sells the Verdant Waycrystal, the fare up, and one used in Hearthgate goes to Highrest",
         voc=4, level=30, stay=3,
         logins=[[(3, "say", "/rv hlprep"), (1, "say", "/rv goto Runewright Mael"), (1, "say", "hi"), (1, "npc", "trade"),
                  (1, "buy", "11454 1"), (1, "say", "/rv crystalcount"), (1, "npc", "bye")]
                 + crystal_steps("plain", HEARTH_SQUARE, 1, 11454)[0] + [(1, "say", "/rv floorsreset")]],
         check=lambda lines: (lambda bought, went: (bought == 1 and went[0], "Verdant Waycrystals carried after buying from Mael: %s; %s"
                                                    % (bought, went[1])))(_rv(lines, "crystalcount")[0]["verdant"], _check_crystal("town")(lines))),
    dict(name="TC1 a Waycrystal to Hearthgate", voc=4, level=30, ground="wolf_copse",
         logins=crystal_steps("plain", MEADOW[0], 1), stay=3, check=_check_crystal("town")),
    dict(name="TC1 a Waycrystal to a hunting ground's gate", voc=4, level=30,
         logins=crystal_steps("plain", MEADOW[1], 2), stay=3, check=_check_crystal("ground")),
    dict(name="TC1 a Waycrystal refused in a fight", voc=4, level=30, ground="wolf_copse",
         logins=crystal_steps("fight", MEADOW[2], 1), stay=3, check=_check_crystal("stay")),
    dict(name="TC1 a Waycrystal refused in a boss room", voc=4, level=60,
         logins=crystal_steps("plain", BOSS_HALL, 1), stay=3, check=_check_crystal("stay")),
    dict(name="L1 a ground chest's first reward once per account", voc=4, level=30,
         logins=[[(3, "say", "/rv chestprep bandit_road"), (1, "use", CHEST_BANDIT), (1, "say", "/rv state"),
                  (1, "say", "/rv chestprep bandit_road alt"), (1, "use", CHEST_BANDIT), (1, "say", "/rv state")]], stay=3,
         check=lambda lines: _check_chest(lines)),
    dict(name="L2 the Well Vein's gold once per account", voc=4, level=30, logins=[[(3, "say", "/rv wellvein")]],
         check=lambda lines: (_rv(lines, "wellvein")[0]["first"] == 1000 and _rv(lines, "wellvein")[0]["second"] == 0,
                              "first character %(first)s, second %(second)s" % _rv(lines, "wellvein")[0])),
    dict(name="L3 task gold is never lost to a full backpack", voc=4, level=30, logins=[[(3, "say", "/rv taskdone")]],
         check=lambda lines: (_rv(lines, "taskdone")[0]["ok"] == 1 and _rv(lines, "taskdone")[0]["gained"] == _rv(lines, "taskdone")[0]["reward"],
                              "reward %(reward)s, arrived %(gained)s, backpack slots free %(free_slots)s" % _rv(lines, "taskdone")[0])),
    dict(name="A4-5 a boss kill after a lost fight record still credits", voc=4, level=60,
         logins=[[(3, "say", "/rv bossreload")]], stay=4,
         check=lambda lines: (_rv(lines, "bossreload")[0]["credited"] == 1 and _rv(lines, "bossreload")[0]["had_record"] == 1,
                              "had a record %(had_record)s, credited %(credited)s" % _rv(lines, "bossreload")[0])),
] + [
    # A8-2: each Death Game victim dies beside its own real partner character ("{partner}" is that character's name)
    case for kind, want in (("dragfought", "retire"), ("dragged", "saved"), ("firstvictim", "retire"), ("firstother", "saved"),
                            ("bossother", "retire"))
    for case in (
        dict(name=f"A8-2 DG {kind}: {want}", voc=4, level=60, partner=f"A8-2 partner {kind}",
             logins=[[(1, "unsecure", ""), (5, "say", "/rv dg " + kind + " {partner}")]], stay=4, check=_check_dg(kind, want)),
        dict(name=f"A8-2 partner {kind}", voc=4, level=60, logins=[[(1, "unsecure", ""), (1, "say", "/rv state")]], stay=14,
             check=lambda lines: (True, "partner")))
]


# ---------------------------------------------------------------- roadmap Step 0 (Jay's answers of 2026-11-27)
# Real characters through the game's own packets (trades, moves, attacks, party invites, NPC talk); setup and readings
# through /s0 (scripts/spirebound/dev_step0.lua). "{partner_id}" is the partner character's creature id. Run them a
# group at a time (--only "QA2", --only "QA7"...): some groups change the test world (Floor 2 open, a launch week).
def _s0(lines, what):
    return [kv for w, kv in lines if w == "s0" + what]


def _plan_coins(monster):
    """Coins a kill of this monster gives by the plain drop tables (tools/balance.py, the economy plan)."""
    import balance as b
    monsters, *_ = b.load_game()
    return b.coin_value(monsters[monster]["loot"], 1)


def _check_qa20(lines):
    r = _s0(lines, "loot")[0]
    coins = r["bag"] + r["bank"] + r["left"]
    plan = _plan_coins("Road Bandit") * r["kills"]
    return (0.75 * plan <= coins <= 1.25 * plan and r["bank"] == 0,
            f"{r['kills']} Road Bandits dropped {coins} coins ({r['bag']} into the backpack, {r['bank']} into the bank, "
            f"{r['left']} left in full bodies); the plan says {plan:.0f}")


def _check_followers(lines):
    xp = [x["gained"] for x in _s0(lines, "xp")]
    return len(xp) == 2 and xp[0] > 0 and abs(xp[1] / xp[0] - 0.45) < 0.03, f"alone {xp[0]}, following a botter {xp[1]}"


def _check_qa11(lines, want_loss):
    b0, b1 = _s0(lines, "bag")[0], _s0(lines, "bag")[-1]
    lost = (b0["bp"] - b1["bp"]) + (b0["head"] - b1["head"])
    good = (lost > 0) if want_loss else (lost == 0)
    return good and b0["mode"] == 2, "Hardcore level %s with %s blessings: backpack %s -> %s, worn pieces %s -> %s" % (
        b0["level"], b0["bless"], b0["bp"], b1["bp"], b0["head"], b1["head"])


STEP0_CASES = [
    # QA2 (Q100): each secret piece goes from one character to another through the trade window
    dict(name="QA2 trade: the giver hands over all three secret pieces", voc=4, level=30, partner="QA2 trade: the taker", stay=6,
         logins=[[(3, "say", "/s0 secrets"), (6, "trade", "65535 2 0 3014 0 {partner_id}"), (4, "accept", ""),
                  (4, "trade", "65535 8 0 3552 0 {partner_id}"), (4, "accept", ""),
                  (4, "trade", "65535 9 0 3063 0 {partner_id}"), (4, "accept", ""), (3, "say", "/s0 hold")]],
         check=lambda lines: (_s0(lines, "hold")[0]["held"] == "none", "the giver now holds: %(held)s" % _s0(lines, "hold")[0])),
    dict(name="QA2 trade: the taker", voc=4, level=30, partner="QA2 trade: the giver hands over all three secret pieces", stay=4,
         logins=[[(3, "say", "/s0 offer"), (8, "trade", "65535 1 0 3355 0 {partner_id}"), (3, "accept", ""),
                  (1, "say", "/s0 offer"), (3, "trade", "65535 1 0 3355 0 {partner_id}"), (4, "accept", ""),
                  (1, "say", "/s0 offer"), (3, "trade", "65535 1 0 3355 0 {partner_id}"), (4, "accept", ""),
                  (3, "say", "/s0 hold")]],
         check=lambda lines: (_s0(lines, "hold")[0]["held"] == "millrace_boots,shrinekeepers_pendant,wardens_signet",
                              "the taker now holds: %(held)s" % _s0(lines, "hold")[0])),
    # QA3 (Q77): a Normal death below 30 costs nothing, from 30 the standard loss
    dict(name="QA3 a level-29 Normal death costs nothing", voc=4, level=29, ground="starter_east",
         logins=[[(3, "say", "/rv mode normal"), (1, "say", "/rv die")], [(3, "say", "/rv state")]], check=_check_normal),
    dict(name="QA3 a level-31 Normal death costs the standard loss", voc=4, level=31, ground="starter_east",
         logins=[[(3, "say", "/rv mode normal"), (1, "say", "/rv die")], [(3, "say", "/rv state")]],
         check=lambda lines: (_rv(lines, "before_death")[0]["bless"] == 0 and _check_hardcore(lines)[0],
                              "blessings %s; " % _rv(lines, "before_death")[0]["bless"] + _check_hardcore(lines)[1])),
    # QA11 (Q80): Hardcore keeps the free blessings only below level 8: a level-10 death drops gear (the backpack for
    # sure, with no blessings), a level-5 death drops nothing. One real death each, on separate grounds (a second scripted
    # death would happen in the temple, where nobody can be hurt; two test characters on one tile spoil a death).
    dict(name="QA11 a level-10 Hardcore death loses gear", voc=4, level=10, ground="starter_east", stay=1,
         logins=[[(3, "say", "/rv mode hardcore"), (1, "say", "/s0 kit"), (1, "say", "/s0 bag"), (1, "say", "/rv die")], [(3, "say", "/s0 bag")]],
         check=lambda lines: _check_qa11(lines, True)),
    dict(name="QA11 a level-5 Hardcore death keeps it", voc=4, level=5, ground="starter_south", stay=1,
         logins=[[(3, "say", "/rv mode hardcore"), (1, "say", "/s0 kit"), (1, "say", "/s0 bag"), (1, "say", "/rv die")], [(3, "say", "/s0 bag")]],
         check=lambda lines: _check_qa11(lines, False)),
    # QA4 (Q76) and QA20 (Q84): looted coins land in the bag, not the bank, at the planned amount
    dict(name="QA4/QA20 coins from 300 Road Bandits stay in the backpack, at the planned amount", voc=4, level=30, stay=60,
         logins=[[(3, "say", "/s0 offer"), (1, "say", "/s0 loot Road Bandit 300")]],
         check=lambda lines: (_s0(lines, "loot")[0]["bag"] > 0 and _check_qa20(lines)[0], _check_qa20(lines)[1])),
    # QA7 (Q82): no PvP below 50 in boss rooms; two 55s may fight
    dict(name="QA7 a level 60 can't hurt a level 40 in the Axe-Lord's hall", voc=4, level=60, partner="QA7 victim 40 (hall)", stay=3,
         logins=[[(3, "say", "/s0 bossroom axe 1"), (1, "say", "/s0 arm"), (1, "redfist", ""), (1, "attack", "{partner_id}"), (2, "say", "/s0 target"), (1, "say", "/s0 canhit {partner}")]],
         check=lambda lines: (True, "attacker: target %s, rule %s" % ((_s0(lines, "target") or [{"name": "?"}])[0]["name"], (_s0(lines, "canhit") or [{"ok": "?"}])[0]["ok"]))),
    dict(name="QA7 victim 40 (hall)", voc=4, level=40, partner="QA7 a level 60 can't hurt a level 40 in the Axe-Lord's hall", stay=2,
         logins=[[(3, "say", "/s0 bossroom axe"), (16, "say", "/s0 hp")]],
         check=lambda lines: (_s0(lines, "bossroom")[0]["zone"] == "bossroom" and _s0(lines, "hp")[0]["hp"] == _s0(lines, "hp")[0]["max"],
                              "zone %s, health %s of %s" % (_s0(lines, "bossroom")[0]["zone"], _s0(lines, "hp")[0]["hp"], _s0(lines, "hp")[0]["max"]))),
    dict(name="QA7 a level 60 can't hurt a level 40 in the Gate Hound's arena", voc=4, level=60, partner="QA7 victim 40 (arena)", stay=3,
         logins=[[(3, "say", "/s0 bossroom hound 1"), (1, "say", "/s0 arm"), (1, "redfist", ""), (1, "attack", "{partner_id}"), (2, "say", "/s0 target"), (1, "say", "/s0 canhit {partner}")]],
         check=lambda lines: (True, "attacker: target %s, rule %s" % ((_s0(lines, "target") or [{"name": "?"}])[0]["name"], (_s0(lines, "canhit") or [{"ok": "?"}])[0]["ok"]))),
    dict(name="QA7 victim 40 (arena)", voc=4, level=40, partner="QA7 a level 60 can't hurt a level 40 in the Gate Hound's arena", stay=2,
         logins=[[(3, "say", "/s0 bossroom hound"), (16, "say", "/s0 hp")]],
         check=lambda lines: (_s0(lines, "hp")[0]["hp"] == _s0(lines, "hp")[0]["max"],
                              "zone %s, health %s of %s" % (_s0(lines, "bossroom")[0]["zone"], _s0(lines, "hp")[0]["hp"], _s0(lines, "hp")[0]["max"]))),
    dict(name="QA7 two level 55s can fight in the hall", voc=4, level=55, partner="QA7 victim 55 (hall)", stay=3,
         logins=[[(3, "say", "/s0 bossroom axe 1"), (1, "say", "/s0 arm"), (1, "redfist", ""), (1, "attack", "{partner_id}"), (2, "say", "/s0 target"), (1, "say", "/s0 canhit {partner}")]],
         check=lambda lines: (True, "attacker: target %s, rule %s" % ((_s0(lines, "target") or [{"name": "?"}])[0]["name"], (_s0(lines, "canhit") or [{"ok": "?"}])[0]["ok"]))),
    dict(name="QA7 victim 55 (hall)", voc=4, level=55, partner="QA7 two level 55s can fight in the hall", stay=2,
         logins=[[(3, "say", "/s0 bossroom axe"), (16, "say", "/s0 hp")]],
         check=lambda lines: (_s0(lines, "hp")[0]["hp"] < _s0(lines, "hp")[0]["max"],
                              "health %s of %s; tile %s" % (_s0(lines, "hp")[0]["hp"], _s0(lines, "hp")[0]["max"], _s0(lines, "bossroom")[0]))),
    dict(name="QA7 control: two level 55s in the open", voc=4, level=55, partner="QA7 control victim", stay=3,
         logins=[[(3, "say", "/s0 jump 1251 1056 7"), (1, "say", "/s0 arm"), (1, "redfist", ""), (1, "attack", "{partner_id}"), (2, "say", "/s0 target"), (1, "say", "/s0 canhit {partner}")]],
         check=lambda lines: (True, "attacker: target %s, rule %s" % ((_s0(lines, "target") or [{"name": "?"}])[0]["name"], (_s0(lines, "canhit") or [{"ok": "?"}])[0]["ok"]))),
    dict(name="QA7 control victim", voc=4, level=55, partner="QA7 control: two level 55s in the open", stay=2,
         logins=[[(3, "say", "/s0 jump 1250 1056 7"), (16, "say", "/s0 hp")]],
         check=lambda lines: (_s0(lines, "hp")[0]["hp"] < _s0(lines, "hp")[0]["max"], "health %(hp)s of %(max)s" % _s0(lines, "hp")[0])),
    # QA8 (Q92): !private refused while one party member lacks the Stair Key, works once all have it
    dict(name="QA8 the leader's !private: refused, then works", voc=4, level=60, partner="QA8 member", stay=3,
         logins=[[(14, "say", "/rv privprep key"), (2, "invite", "{partner_id}"), (5, "say", "!private"), (2, "say", "/s0 where"),
                  (5, "say", "!private"), (3, "say", "/s0 where"), (1, "say", "/rv floorsreset")]],
         check=lambda lines: (_s0(lines, "where")[0]["z"] == 5 and _s0(lines, "where")[1]["z"] == 4,
                              "after the first !private on level %s, after the second on level %s" % (_s0(lines, "where")[0]["z"], _s0(lines, "where")[1]["z"]))),
    dict(name="QA8 member", voc=4, level=60, partner="QA8 the leader's !private: refused, then works", stay=3,
         logins=[[(15, "say", "/rv privprep"), (3, "join", "{partner_id}"), (6, "say", "/s0 key"), (8, "say", "/s0 where")]],
         check=lambda lines: (_s0(lines, "where")[-1]["z"] == 4, "the member ended on level %s" % _s0(lines, "where")[-1]["z"])),
    # QA9 (Q86): a level 8 can't wield a tier 5 weapon (picked up from the ground into the hand); a level 30 can
    dict(name="QA9 a level 8 can't wield a tier 5 sword", voc=4, level=8, stay=2,
         logins=[[(3, "say", "/s0 jump %d %d %d" % MEADOW[0]), (1, "say", "/s0 ground f1_vanguard_sword 5"),
                  (1, "move", "%d %d %d 3264 1 65535 6 0 1" % (MEADOW[0][0] + 1, MEADOW[0][1], MEADOW[0][2])), (2, "say", "/s0 hand")]],
         check=lambda lines: (_s0(lines, "hand")[0]["gear"] == "none", "in hand: %(gear)s (level %(level)s)" % _s0(lines, "hand")[0])),
    dict(name="QA9 a level 30 can", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/s0 jump %d %d %d" % MEADOW[1]), (1, "say", "/s0 ground f1_vanguard_sword 5"),
                  (1, "move", "%d %d %d 3264 1 65535 6 0 1" % (MEADOW[1][0] + 1, MEADOW[1][1], MEADOW[1][2])), (2, "say", "/s0 hand")]],
         check=lambda lines: (_s0(lines, "hand")[0]["gear"] == "f1_vanguard_sword" and _s0(lines, "hand")[0]["tier"] == 5,
                              "in hand: %(gear)s tier %(tier)s (level %(level)s)" % _s0(lines, "hand")[0])),
    # QA12 (Q14): stepping down from Death Game takes back the bonus experience
    dict(name="QA12 stepping down at the Registrar takes back the bonus", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/rv mode deathgame"), (1, "say", "/s0 bonus 5000"), (1, "say", "/s0 goto Registrar Maelis"),
                  (1, "say", "/s0 state"), (1, "say", "hi"), (2, "npc", "step down"), (2, "npc", "normal"), (2, "npc", "yes"),
                  (2, "say", "/s0 state")]],
         check=lambda lines: ((lambda s: (s[0]["exp"] - s[1]["exp"] == 5000 and s[1]["mode"] == 1,
                                          "experience %d -> %d, mode %d -> %d" % (s[0]["exp"], s[1]["exp"], s[0]["mode"], s[1]["mode"])))(_s0(lines, "state")))),
    # QA15 (Q72): a season started: a full Boar Meadow puts out every crowd group twice
    dict(name="QA15 launch week: a full harder ground puts out twice the crowd", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/s0 launch on"), (1, "say", "/s0 crowd boar_meadow 8"), (1, "say", "/s0 launch off")]],
         check=lambda lines: ((lambda c: (c["week"] == 1 and c["monsters"] == 2 * c["spots"],
                                          "%(state)s, %(spots)s crowd spots, %(monsters)s boars out" % c))(_s0(lines, "crowd")[0]))),
    # QA16 (Q60, Q16, Q53): where the cavebot earns nothing; followers; 3 windows
    dict(name="QA16 the cavebot earns nothing in a starter ground", voc=4, level=8, ground="starter_west", stay=2,
         logins=[[(3, "say", "/s0 bot on"), (1, "say", "/s0 xp Field Rat")]],
         check=lambda lines: (_s0(lines, "xp")[0]["gained"] == 0 and _s0(lines, "xp")[0]["ban"] == "starter",
                              "gained %(gained)s (%(ban)s)" % _s0(lines, "xp")[0])),
    dict(name="QA16 the cavebot earns nothing on Floor 1 in launch week", voc=4, level=12, ground="boar_meadow", stay=2,
         logins=[[(3, "say", "/s0 launch on"), (1, "say", "/s0 bot on"), (1, "say", "/s0 xp Bristle Boar"), (1, "say", "/s0 launch off")]],
         check=lambda lines: (_s0(lines, "xp")[0]["gained"] == 0 and _s0(lines, "xp")[0]["ban"] == "launch",
                              "gained %(gained)s (%(ban)s)" % _s0(lines, "xp")[0])),
    dict(name="QA16 follower: the botting leader", voc=4, level=12, ground="boar_meadow", partner="QA16 follower: same cut as the bot", stay=10,
         logins=[[(3, "say", "/s0 bot on"), (4, "invite", "{partner_id}")]], check=lambda lines: (True, "leader")),
    dict(name="QA16 follower: same cut as the bot", voc=4, level=12, ground="boar_meadow", partner="QA16 follower: the botting leader", stay=2,
         logins=[[(3, "say", "/s0 xp Bristle Boar"), (7, "join", "{partner_id}"), (2, "say", "/s0 xp Bristle Boar")]],
         check=_check_followers),
    dict(name="QA16W windows 1", voc=4, level=8, stay=14, logins=[[(1, "say", "/s0 windows on"), (1, "say", "/s0 where")]],
         check=lambda lines: (len(_s0(lines, "where")) == 1, "in")),
    dict(name="QA16W windows 2", voc=4, level=8, stay=12, delay=3, logins=[[(1, "say", "/s0 where")]],
         check=lambda lines: (len(_s0(lines, "where")) == 1, "in")),
    dict(name="QA16W windows 3", voc=4, level=8, stay=10, delay=4, logins=[[(1, "say", "/s0 where")]],
         check=lambda lines: (len(_s0(lines, "where")) == 1, "in")),
    dict(name="QA16W windows: the 4th is sent away", voc=4, level=8, stay=4, delay=7, logins=[[(3, "say", "/s0 where")]],
         check=lambda lines: (len(_s0(lines, "where")) == 0, "the 4th window was %s" % ("sent away" if not _s0(lines, "where") else "let in"))),
    # QA17 (Q88): a Ranger gets the spear from Dorrow, fights with it and still holds it
    dict(name="QA17 a Ranger's Trailwarden Spear from Dorrow stays in hand after a fight", voc=3, level=12, stay=2,
         logins=[[(3, "say", "/s0 goto Captain Dorrow"), (1, "say", "hi"), (2, "npc", "weapon"), (2, "npc", "spear"),
                  (2, "say", "/s0 hand"), (1, "say", "/s0 spar Field Rat"), (0.5, "attackfile", "{sparfile}"), (12, "say", "/s0 spar end"),
                  (1, "say", "/s0 hand")]],
         check=lambda lines: ((lambda h, s: (h[0]["gear"] == "f1_ranger_spear" and h[1]["gear"] == "f1_ranger_spear" and s["dealt"] > 0,
                                             "given %s, dealt %s damage, still in hand: %s" % (h[0]["gear"], s["dealt"], h[1]["gear"])))(
             _s0(lines, "hand"), _s0(lines, "sparend")[0])) if _s0(lines, "sparend")[0]["dealt"] > 0 else (False, "dealt 0: %s" % _s0(lines, "sparend")[0])),
    # QA18 (Q59): with one player online, world events and the weekend rule still run; an arena event waits
    dict(name="QA18 one player online: world events run, the arena waits", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/s0 events")]],
         check=lambda lines: ((lambda e: (e["online"] == 1 and e["event"] != "none" and e["arena"] == 0 and e["weekend"] == 1,
                                          "%(online)s online: world event %(event)s, arena started %(arena)s, weekend bonus %(weekend)s" % e))(_s0(lines, "events")[0]))),
    # WA1: familiarity belongs to its fighter (A levels it, drops it and picks it up, trades it; B carries, then holds it)
    dict(name="WA1 owner: kept through drop and pick-up", voc=4, level=30, partner="WA1 new owner: carried kept, held reset", stay=6,
         logins=[[(3, "say", "/s0 jump 1250 1060 7"), (1, "say", "/s0 offer"), (1, "say", "/rv weapon f1_vanguard_sword 3 0"), (1, "say", "/s0 fam"),
                  (1, "move", "65535 6 0 3264 0 1251 1060 7 1"), (2, "move", "1251 1060 7 3264 1 65535 6 0 1"), (2, "say", "/s0 fam"),
                  (2, "trade", "65535 6 0 3264 0 {partner_id}"), (4, "accept", "")]],
         check=lambda lines: ((lambda f: (f[0]["fam"] == 10 and f[0]["mine"] == 1 and f[1]["fam"] == 10 and f[1]["where"] == "hand",
                                          "levelled: %s; after dropping and picking it up: %s" % (f[0], f[1])))(_s0(lines, "fam")))),
    dict(name="WA1 new owner: carried kept, held reset", voc=4, level=30, partner="WA1 owner: kept through drop and pick-up", stay=3,
         logins=[[(3, "say", "/s0 jump 1250 1061 7"), (1, "say", "/s0 offer"), (10, "trade", "65535 1 0 3355 0 {partner_id}"), (3, "accept", ""),
                  (3, "say", "/s0 fam"), (1, "use", "65535 3 0 2854 0"), (2, "move", "65535 64 0 3264 0 65535 6 0 1"), (2, "say", "/s0 fam"),
                  (1, "say", "/s0 xp Field Rat"), (2, "say", "/s0 fam")]],
         check=lambda lines: ((lambda f: (f[0]["where"] == "carried" and f[0]["fam"] == 10 and f[0]["mine"] == 0
                                          and f[1]["where"] == "hand" and f[1]["fam"] == 0 and f[1]["mine"] == 1 and f[2]["fam"] == 0,
                                          "carried: %s; in hand: %s; after a kill: %s" % (f[0], f[1], f[2])))(_s0(lines, "fam")))),
    # WA2: a tier 3, familiarity 5 Spirebound sword offered on the real market
    dict(name="WA2 a Spirebound weapon can't be listed and stays whole", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/s0 jump 1224 1279 6"), (1, "use", "1224 1278 6 3499 1"), (2, "say", "/s0 marketprep"), (2, "sell", "3264 0 1 1000"), (2, "say", "/s0 marketstate")]],
         check=lambda lines: ((lambda m: (m["offers"] == 0 and "storeinbox:f1_vanguard_sword:t3:f5" in m["inbox"],
                                          "moved %s; offers %s, the sword: %s" % (_s0(lines, "marketprep")[0]["moved"], m["offers"], m["inbox"])))(_s0(lines, "marketstate")[0]))),
    dict(name="WA2 control: a plain sword can be listed", voc=4, level=30, ground="wolf_copse", stay=2,
         logins=[[(3, "say", "/s0 jump 1228 1279 6"), (1, "use", "1228 1278 6 3499 1"), (2, "say", "/s0 marketprep plain"), (2, "sell", "3264 0 1 1000"), (2, "say", "/s0 marketstate")]],
         check=lambda lines: ((lambda m: (m["offers"] == 1, "offers %(offers)s, inbox %(inbox)s" % m))(_s0(lines, "marketstate")[0]))),
    # WA5: retune at Garrick, and the Axe-Lord awakens the weapon in hand (not the one in the bag)
    dict(name="WA5r retune at Garrick moves tiers minus one", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/s0 goto Weaponsmith Garrick"), (1, "say", "/s0 retuneprep"), (1, "say", "/s0 tiers"), (1, "say", "hi"),
                  (2, "npc", "retune"), (2, "npc", "yes"), (2, "say", "/s0 tiers")]],
         check=lambda lines: ((lambda t: ("f1_vanguard_axe:t3:a0:hand" in t[1]["list"] and "f1_vanguard_sword:t0:a0:bag" in t[1]["list"]
                                          and t[0]["money"] - t[1]["money"] == 1500, "before %s; after %s; paid %d" % (t[0]["list"], t[1]["list"], t[0]["money"] - t[1]["money"])))(_s0(lines, "tiers")))),
    dict(name="WA5h the Axe-Lord awakens the weapon in hand", voc=4, level=60, stay=4,
         logins=[[(3, "say", "/s0 retuneprep"), (1, "say", "/rv axelord"), (3, "say", "/s0 tiers")]],
         check=lambda lines: ((lambda t: ("f1_vanguard_axe:t1:a1:hand" in t["list"] and "f1_vanguard_sword:t4:a0:bag" in t["list"],
                                          "after the kill: %(list)s" % t))(_s0(lines, "tiers")[0]))),
    dict(name="WA5x a fighter dead at the kill: the awakening goes to their most familiar weapon", voc=4, level=60, stay=1, gap=20,
         logins=[[(3, "say", "/s0 retuneprep"), (1, "say", "/s0 famsword"), (1, "say", "/s0 bosshit"), (1, "say", "/s0 bless"), (1, "say", "/rv die")],
                 [(5, "say", "/s0 tiers")]],
         check=lambda lines: ((lambda t: ("f1_vanguard_sword:t4:a1:bag" in t["list"] and "f1_vanguard_axe:t1:a0" in t["list"],
                                          "after logging back in: %(list)s" % t))(_s0(lines, "tiers")[0]))),
    dict(name="WA5x a fighter's partner finishes the Axe-Lord", voc=4, level=60, stay=2, delay=12,
         logins=[[(3, "say", "/s0 bosskill")]], check=lambda lines: (True, "finisher")),
    # ST1: the calling, through the real game: reach Floor 2 (the letter), Dorrow's talk, both Path Trials (a few seconds
    # each on the test server), the choice window and its confirm
    dict(name="ST1 the calling: Floor 2, both trials, the choice window", voc=4, level=40, stay=3,
         logins=[[(3, "say", "/s0 trialfast 8"), (1, "say", "/s0 styleprep 12"), (1, "say", "/s0 jump 2150 1241 7"), (7, "say", "/s0 stylestate"),
                  (1, "say", "/s0 goto Captain Dorrow"), (1, "say", "hi"), (2, "npc", "calling"), (2, "npc", "bulwark"), (2, "say", "/s0 stylestate"),
                  (10, "say", "/s0 stylestate"), (1, "say", "hi"), (2, "npc", "reaver"), (11, "say", "/s0 stylestate"),
                  (1, "say", "hi"), (2, "npc", "calling"), (2, "modal", "7401 1 1"), (2, "modal", "7402 1 0"), (2, "say", "/s0 stylestate"),
                  (1, "say", "/rv floorsreset")]],
         check=lambda lines: ((lambda s: (s[0]["arrived"] == 1 and s[0]["letters"] == 1 and s[1]["intrial"] == 1 and s[1]["pit"] > 0
                                          and s[2]["trialB"] == 1 and s[2]["intrial"] == 0 and s[3]["trialR"] == 1 and s[4]["path"] == "bulwark",
                                          "on Floor 2: %s; in the first trial: %s; after it: %s; after the second: %s; after the window: %s" % tuple(
                                              "letter %(letters)s arrived %(arrived)s trial %(intrial)s pit %(pit)s B %(trialB)s R %(trialR)s path %(path)s" % x for x in s)))(_s0(lines, "stylestate")))),
    # QA19 (Q91): 12 of one guild and 12 others in the Axe-Lord's first kill: 10 of the guild are credited
    dict(name="QA19 the first Axe-Lord kill credits at most 10 of one guild", voc=4, level=60, stay=4,
         logins=[[(3, "say", "/rv floorsreset"), (1, "say", "/s0 guildfight"), (3, "say", "/s0 credit"), (1, "say", "/rv floorsreset")]],
         check=lambda lines: ((lambda c: (c["total"] == 20 and c["guild"] == 10, "%(total)s credited, %(guild)s of them from the guild" % c
                                          + "; fight %s" % _s0(lines, "guildfight")))(_s0(lines, "credit")[0]))),
    # QA21 (Q13): a started season, day 1: the Axe-Lord's hall lets you in
    dict(name="QA21 day 1 of a season: the boss hall is open", voc=4, level=60, stay=2,
         logins=[[(3, "say", "/s0 bosshall"), (6, "say", "/s0 where"), (1, "say", "/s0 launch off")]],
         check=lambda lines: (_s0(lines, "where")[0]["zone"] == "bossroom", "after 6 s still in the hall: %s" % _s0(lines, "where")[0]["zone"])),
]
def _check_qa1_skill(lines):
    st, hits = _s0(lines, "cookstate"), _s0(lines, "mealhit")
    if len(st) < 5 or len(hits) < 2:
        return False, "missing readings: %s / %s" % (st, hits)
    raised = st[0]["level"] == 0 and st[1]["level"] >= 1 and st[1]["n3578"] < st[0]["n3578"] and st[1]["n13992"] > 0
    unlocked = st[2]["level"] >= 20 and st[3]["book"] >= 2
    fed = st[4]["meal"] == "hunters_roast"
    boost = hits[1]["dealt"] > hits[0]["dealt"] > 0
    return raised and unlocked and fed and boost, (
        "Cooking %s -> %s after cooking at the camp fire (fish %s -> %s, %s Grilled Minnows); at Cooking %s the Cookbook holds %s dishes "
        "(tier 2 found); meal %s (+%s%%); a 50 energy hit did %s before eating, %s after (%s)" % (
            st[0]["level"], st[1]["level"], st[0]["n3578"], st[1]["n3578"], st[1]["n13992"], st[2]["level"], st[3]["book"],
            st[4]["meal"], st[4]["value"], hits[0]["dealt"], hits[1]["dealt"], hits))


def _check_qa1_cook(lines):
    d, st = _s0(lines, "cookdish"), _s0(lines, "cookstate")
    if not d or not st:
        return False, "missing readings: %s / %s" % (d, st)
    fine = "Fine" in d[0]["name"] and d[0]["q"] == 125
    fed = st[-1]["meal"] == "hunters_roast" and abs(float(st[-1]["value"]) - 3.5 * 1.25) < 0.01
    return fine and fed, "dish: %(name)s (quality %(q)s, by %(cook)s)" % d[0] + "; the cook's own feast meal: %(meal)s +%(value)s%%" % st[-1]


def _check_qa1_thief(lines):
    t, st = _s0(lines, "cooktile"), _s0(lines, "cookstate")
    if len(t) < 3 or not st:
        return False, "missing readings: %s / %s" % (t, st)
    for r in t:
        r["items"] = str(r["items"])
    kept = "3583" in t[1]["items"] and "3583" in t[2]["items"] and st[0]["n3583"] == 0 and st[0]["meal"] == "none"
    clean = t[0]["items"] in ("none",) or not any(str(i) in t[0]["items"].split(",") for i in (3578, 3577, 3582, 5902, 3728, 31560, 3583))
    return kept and clean, "fire tile: %s; feast tile before: %s, after the stranger tried to eat and take it: %s; stranger holds %s, meal %s" % (
        t[0]["items"], t[1]["items"], t[2]["items"], st[0]["n3583"], st[0]["meal"])


FIRE_BM = "1156 1341 7 1996 1"     # Boar Meadow's camp fire (QA1probe)
FIRE_WC = (1079, 1280, 7)          # Wolf Copse's camp fire
STEP0_CASES += [
    # QA1 (Q111): a fresh character raises Cooking at a camp fire, finds a tier-2 dish, and its meal changes damage.
    # Try window: the backpack's ingredients sorted by name (fish, ham, honeycomb, truffle); main window: ready dishes first.
    dict(name="QA1 a fresh character raises Cooking at a camp fire, unlocks a tier-2 dish, and the meal changes damage", voc=4, level=8, stay=2,
         logins=[[(3, "say", "/s0 cookfire boar_meadow"), (1, "say", "/s0 cookgive 3578 20 3582 3 5902 2 3728 2"),
                  (1, "say", "/s0 cookstate 3578 13992"), (1, "use", FIRE_BM), (1, "modal", "7501 2 0"), (1, "modal", "7502 1 1"),
                  (1, "modal", "7502 2 0")] + [(0.6, "modal", "7501 1 1")] * 9 + [
                  (1, "say", "/s0 cookstate 3578 13992"), (1, "say", "/s0 cookxp 19 3")] + [(0.6, "modal", "7501 1 1")] * 3 + [
                  (1, "say", "/s0 cookstate 3578 13992"), (1, "modal", "7501 2 0"), (1, "modal", "7502 1 2"), (1, "modal", "7502 1 3"),
                  (1, "modal", "7502 2 0"), (1, "say", "/s0 cookstate"), (1, "say", "/s0 cookxp 32"),
                  (1, "modal", "7501 2 0"), (1, "modal", "7502 1 2"), (1, "modal", "7502 1 4"), (1, "modal", "7502 2 0"),
                  (1, "say", "/s0 jump 1250 1060 7"), (1, "say", "/s0 mealhit"), (1, "use", "65535 3 0 2854 0"),
                  (1, "use", "65535 64 0 3583 0"), (1, "say", "/s0 cookstate"), (1, "say", "/s0 mealhit")]],
         check=_check_qa1_skill),
    # A cook at Cooking 40 makes a Fine tier-2 dish and sets a feast out by the Wolf Copse fire; a stranger next to it can
    # neither eat it nor pick it up (and no food ever lies on the fire)
    dict(name="QA1 a Cooking 40 cook: a Fine dish and a feast by the fire", voc=4, level=30, stay=2, partner="QA1 a stranger by the fire",
         logins=[[(3, "say", "/s0 cookfire wolf_copse"), (1, "say", "/s0 cookgive 3582 2 5902 2 3728 2"), (1, "say", "/s0 cookxp 40"),
                  (1, "use", "%d %d %d 1996 1" % FIRE_WC), (1, "modal", "7501 2 0"), (1, "modal", "7502 1 1"), (1, "modal", "7502 1 2"),
                  (1, "modal", "7502 2 0"), (1, "say", "/s0 cookdish 31560"),
                  (1, "modal", "7501 2 0"), (1, "modal", "7502 1 1"), (1, "modal", "7502 1 3"), (1, "modal", "7502 2 0"),
                  (1, "modal", "7501 3 0"), (1, "modal", "7503 1 2"), (1, "say", "/s0 jump %d %d %d" % (FIRE_WC[0] - 1, FIRE_WC[1] + 2, FIRE_WC[2])),
                  (12, "use", "%d %d %d 3583 1" % (FIRE_WC[0], FIRE_WC[1] + 1, FIRE_WC[2])), (1, "say", "/s0 cookstate")]],
         check=_check_qa1_cook),
    dict(name="QA1 a stranger by the fire", voc=4, level=30, stay=4, partner="QA1 a Cooking 40 cook: a Fine dish and a feast by the fire",
         logins=[[(3, "say", "/s0 jump %d %d %d" % (FIRE_WC[0] + 1, FIRE_WC[1] + 2, FIRE_WC[2])), (1, "say", "/s0 cookgive 3031 1"),
                  (18, "say", "/s0 cooktile %d %d %d" % FIRE_WC), (0.5, "say", "/s0 cooktile %d %d %d" % (FIRE_WC[0], FIRE_WC[1] + 1, FIRE_WC[2])),
                  (1, "use", "%d %d %d 3583 1" % (FIRE_WC[0], FIRE_WC[1] + 1, FIRE_WC[2])),
                  (1, "move", "%d %d %d 3583 1 65535 3 0 1" % (FIRE_WC[0], FIRE_WC[1] + 1, FIRE_WC[2])),
                  (1, "say", "/s0 cookstate 3583"), (1, "say", "/s0 cooktile %d %d %d" % (FIRE_WC[0], FIRE_WC[1] + 1, FIRE_WC[2]))]],
         check=_check_qa1_thief),
]
F2_NAMES = {"Horned Grazer", "Ridge Cat", "Dust Strider", "Hill Cutthroat", "Blight Wasp", "Herd Bull"}
F3_NAMES = {"Spore Bat", "Moss Crawler", "Fog Lurker", "Bark Mantis", "Lantern Wisp", "Moss Elder"}


def _check_trial_names(lines, want):
    got = [r for r in _s0(lines, "pitmonsters") if r["names"] != "none"]
    if not got:
        return False, "no monsters seen in the pit: %s" % _s0(lines, "pitmonsters")
    names = set(str(got[-1]["names"]).replace("_", " ").split(","))
    return names <= want and len(names) > 0, "level %s: the trial's waves were %s" % (got[-1]["level"], ", ".join(sorted(names)))


STEP0_CASES += [
    # ST1b Iron Bastion: a push works before it, not while it lasts
    dict(name="ST1b Iron Bastion: pushed before, not during", voc=4, level=100, stay=2, partner="ST1b the pusher",
         logins=[[(3, "say", "/s0 jump 1250 1060 7"), (1, "say", "/s0 final bulwark ironwall"), (3.5, "say", "/s0 where"),
                  (1.5, "say", "iron bastion"), (0.5, "say", "/s0 mp"), (3.5, "say", "/s0 where")]],
         check=lambda lines: ((lambda w: (w[0]["y"] == 1061 and w[1]["y"] == 1061,
                                          "after the first push (no Iron Bastion) at y %s; after the second (Iron Bastion up) at y %s" % (w[0]["y"], w[1]["y"])))(_s0(lines, "where")))),
    dict(name="ST1b the pusher", voc=4, level=100, stay=3, partner="ST1b Iron Bastion: pushed before, not during",
         logins=[[(3, "say", "/s0 jump 1251 1060 7"), (3, "move", "1250 1060 7 99 1 1250 1061 7 1"), (5, "move", "1250 1061 7 99 1 1250 1062 7 1")]],
         check=lambda lines: (True, "pusher")),
    # ST1b Hex Spread: the Spellbreaker's area spell marks at most three monsters at 10%
    dict(name="ST1b Hex Spread marks up to three monsters at 10%", voc=1, level=100, stay=2,
         logins=[[(3, "say", "/s0 jump 1246 1064 7"), (1, "say", "/s0 final stormbinder spellbreaker"), (1, "say", "/s0 pack Herd Bull 5"),
                  (0.5, "say", "/s0 mp"), (0.5, "say", "hex spread"), (1.5, "say", "/s0 packstate"), (0.1, "say", "/s0 mp"), (1, "say", "/s0 packclear")]],
         check=lambda lines: ((lambda s: (2 <= s["ten"] <= 3 and s["marks"] == s["ten"], "of five Herd Bulls in a column, %(ten)s marked at 10%% (%(marks)s marks)" % s))(_s0(lines, "packstate")[0]))),
    # ST1b Snareweaver: the bow's net holds the target; bow shots sometimes slow (a Deadeye's never do)
    dict(name="ST1b Snareweaver: Snare Net holds, bow shots slow", voc=3, level=100, stay=2,
         logins=[[(3, "say", "/s0 jump 1246 1072 7"), (1, "say", "/s0 final trapper snareweaver"), (1, "say", "/s0 pack Herd Bull 4"),
                  (1, "say", "snare net"), (1, "say", "/s0 packstate"), (1, "say", "/s0 packclear"), (1, "say", "/s0 pack Herd Bull 4"),
                  (1, "say", "/s0 rangedhits 40"), (1, "say", "/s0 packstate"), (1, "say", "/s0 packclear")]],
         check=lambda lines: ((lambda s: (s[0]["held"] == 1 and s[1]["held"] >= 1,
                                          "Snare Net: %s of 4 held; after 40 bow hits: %s of 4 slowed" % (s[0]["held"], s[1]["held"])))(_s0(lines, "packstate")))),
    dict(name="ST1b control: a Deadeye's bow shots never slow", voc=3, level=100, stay=2, ground="wolf_copse",
         logins=[[(3, "say", "/s0 jump 1246 1080 7"), (1, "say", "/s0 final marksman deadeye"), (1, "say", "/s0 pack Herd Bull 4"),
                  (1, "say", "/s0 rangedhits 40"), (1, "say", "/s0 packstate"), (1, "say", "/s0 packclear")]],
         check=lambda lines: (_s0(lines, "packstate")[0]["held"] == 0, "after 40 bow hits: %(held)s of 4 slowed" % _s0(lines, "packstate")[0])),
    # ST1b Pathfinder: a boss's marked hit waits 0.3 s longer near one; invisible monsters near one are shown
    dict(name="ST1b Pathfinder: longer boss warning, invisible monsters shown", voc=3, level=100, stay=2,
         logins=[[(3, "say", "/s0 jump 1254 1056 7"), (1, "say", "/s0 warn"), (1, "say", "/s0 invis"), (4, "say", "/s0 invis check"),
                  (1, "say", "/s0 final trapper pathfinder"), (1, "say", "/s0 warn"), (1, "say", "/s0 invis"), (4, "say", "/s0 invis check")]],
         check=lambda lines: ((lambda w, i: (w[1]["ms"] - w[0]["ms"] == 300 and i[1]["invisible"] == 1 and i[3]["invisible"] == 0,
                                             "warning %s ms -> %s ms as a Pathfinder; an invisible rat after 4 s: still invisible %s, near a Pathfinder %s" % (
                                                 w[0]["ms"], w[1]["ms"], i[1]["invisible"], i[3]["invisible"])))(_s0(lines, "warn"), _s0(lines, "invis")))),
    # ST1b Path Trial: the training waves come from the floor that fits the player's level
    dict(name="ST1b the Path Trial's waves fit a level 40 (Floor 2)", voc=4, level=40, stay=2,
         logins=[[(3, "say", "/s0 trialfast 30"), (1, "say", "/s0 styleprep 12"), (1, "say", "/s0 jump 2150 1241 7"), (7, "say", "/s0 goto Captain Dorrow"),
                  (1, "say", "hi"), (2, "npc", "calling"), (2, "npc", "bulwark"), (4, "say", "/s0 pitmonsters"), (1, "say", "/rv floorsreset")]],
         check=lambda lines: _check_trial_names(lines, F2_NAMES)),
]
STEP0_CASES += [
    # QA1b: the owner of an ordinary cabin (Wallside Longhouse 30) cooks at its kitchen oven
    dict(name="QA1b a house owner cooks at the house's oven", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/s0 houseoven 30"), (1, "say", "/s0 cookgive 3578 4"), (1, "say", "/s0 cookstate 3578 13992"),
                  (1, "use", "1133 1297 7 2535 1"), (1, "modal", "7501 2 0"), (1, "modal", "7502 1 1"), (1, "modal", "7502 2 0"),
                  (1, "modal", "7501 1 1"), (1, "say", "/s0 cookstate 3578 13992")]],
         check=lambda lines: ((lambda h, s: (h["owner"] == 1 and h["id"] == 2535 and s[1]["book"] >= 1 and s[0]["n3578"] - s[1]["n3578"] == 2,
                                             "owner %s, oven %s at (%s, %s); fish %s -> %s, Cookbook %s, Cooking %s" % (h["owner"], h["id"], h["fx"], h["fy"],
                                                 s[0]["n3578"], s[1]["n3578"], s[1]["book"], s[1]["level"])))(_s0(lines, "houseoven")[0], _s0(lines, "cookstate")))),
]


# ---------------------------------------------------------------- QA5 weapon qualities (Jay, Q105 and 2026-12-06)
# Real kills through the loot path with the dice fixed by /q5 roll (scripts/spirebound/dev_quality.lua); refine and
# salvage through Weaponsmith Garrick's own dialogue; a hand-to-hand trade through the trade window.
def _q5(lines, what):
    return [kv for w, kv in lines if w == "q5" + what]


def _q5drop(k):
    """What a kill left for its killer: still in the corpse, or already moved into the backpack by autoloot."""
    return k["corpse"] if k["corpse"] != "none" else k["new"]


QA5_CASES = [
    dict(name="QA5 Poor from a Bristle Boar's corpse", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/q5 roll chance=0 quality=0 class=0 family=0"), (1, "say", "/q5 kill Bristle Boar"), (2, "say", "/q5 state")]],
         check=lambda lines: ((lambda k: (_q5drop(k).endswith(":poor:t0") and _q5drop(k).startswith("f1_vanguard"), "left for the killer: %s (corpse %s)" % (_q5drop(k), k["corpse"])))(_q5(lines, "kill")[0]))),
    dict(name="QA5 Average from a Bristle Boar's corpse", voc=3, level=20, stay=2,
         logins=[[(3, "say", "/q5 roll chance=0 quality=0.99 class=0 family=0"), (1, "say", "/q5 kill Bristle Boar")]],
         check=lambda lines: ((lambda k: (_q5drop(k).endswith(":average:t0") and _q5drop(k).startswith("f1_ranger"), "left for the killer: %s (corpse %s)" % (_q5drop(k), k["corpse"])))(_q5(lines, "kill")[0]))),
    dict(name="QA5 Fine from a Ruin Sentinel's corpse, for another class", voc=1, level=25, stay=2,
         logins=[[(3, "say", "/q5 roll chance=0 quality=0 class=0.9 family=0"), (1, "say", "/q5 kill Ruin Sentinel")]],
         check=lambda lines: ((lambda k: (_q5drop(k).endswith(":fine:t0") and not _q5drop(k).startswith("f1_arcanist"), "an Arcanist's kill left: %s" % _q5drop(k)))(_q5(lines, "kill")[0]))),
    dict(name="QA5 nothing from an unlucky roll", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/q5 roll chance=0.999 quality=0"), (1, "say", "/q5 kill Ruin Sentinel")]],
         check=lambda lines: ((lambda k: (_q5drop(k) == "none", "left: %s" % _q5drop(k)))(_q5(lines, "kill")[0]))),
    dict(name="QA5 Average from Captain Dorrow (the quest weapon)", voc=4, level=12, stay=2,
         logins=[[(3, "say", "/s0 goto Captain Dorrow"), (1, "say", "hi"), (2, "npc", "weapon"), (2, "npc", "sword"), (2, "say", "/q5 hand")]],
         check=lambda lines: ((lambda h: (h["gear"] == "f1_vanguard_sword" and h["quality"] == "average" and h["name"] == "Average_Hearthguard_Sword",
                                          "in hand: %(name)s, %(quality)s, attack %(attack)s" % h))(_q5(lines, "hand")[0]))),
    dict(name="QA5 Masterwork from a lucky elite kill", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/q5 count 0"), (1, "say", "/q5 roll mw=0 other=0.999 family=0"), (1, "say", "/q5 kill Moonhowl")]],
         check=lambda lines: ((lambda k: (k["masterwork"] == 1 and k["count"] == 0, "came to the hunter: %(new)s; count %(before)s -> %(count)s" % k))(_q5(lines, "kill")[0]))),
    dict(name="QA5 the limit on bad luck pays out at the cap", voc=2, level=20, stay=2,
         logins=[[(3, "say", "/q5 count %d" % (__import__("gen_gear").pity_numbers()[1] - 2)),
                  (1, "say", "/q5 roll mw=0.9999 other=0.9999"), (1, "say", "/q5 kill Moonhowl"),
                  (2, "say", "/q5 roll mw=0.9999 other=0.9999"), (1, "say", "/q5 kill Moonhowl")]],
         check=lambda lines: ((lambda k: (k[0]["masterwork"] == 0 and k[1]["masterwork"] == 1 and k[1]["new"].startswith("f1_mystic") and k[1]["count"] == 0,
                                          "one short of the cap: %s (count %s); at the cap: %s (count %s -> %s)" % (k[0]["new"], k[0]["count"], k[1]["new"], k[1]["before"], k[1]["count"])))(_q5(lines, "kill")))),
    dict(name="QA5 an elite farmed far above its level gives nothing", voc=4, level=45, stay=2,
         logins=[[(3, "say", "/q5 count 0"), (1, "say", "/q5 roll mw=0 other=0"), (1, "say", "/q5 kill Moonhowl")]],
         check=lambda lines: ((lambda k: (k["masterwork"] == 0 and k["count"] == 0, "level %(level)s: came %(new)s, count %(count)s" % k))(_q5(lines, "kill")[0]))),
    dict(name="QA5 refine at Garrick: Poor to Average to Fine, then no further", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/s0 goto Weaponsmith Garrick"), (1, "say", "/q5 prep f1_vanguard_sword poor 2"), (1, "say", "/q5 state"), (1, "say", "hi"),
                  (2, "npc", "refine"), (2, "npc", "yes"), (2, "say", "/q5 hand"), (1, "npc", "refine"), (2, "npc", "yes"), (2, "say", "/q5 hand"),
                  (1, "npc", "refine"), (2, "npc", "yes"), (2, "say", "/q5 hand"), (1, "say", "/q5 state")]],
         check=lambda lines: ((lambda h, s: (h[0]["quality"] == "average" and h[1]["quality"] == "fine" and h[2]["quality"] == "fine" and h[1]["tier"] == 2
                                             and s[0]["rough"] - s[1]["rough"] == 3 and s[0]["flawless"] - s[1]["flawless"] == 3
                                             and s[0]["money"] - s[1]["money"] == 7000 and h[1]["attack"] > h[0]["attack"],
                                             "%s -> %s -> %s (attack %s -> %s); rough %s -> %s, flawless %s -> %s, paid %s; look: %s" % (
                                                 h[0]["name"], h[1]["name"], h[2]["name"], h[0]["attack"], h[1]["attack"], s[0]["rough"], s[1]["rough"],
                                                 s[0]["flawless"], s[1]["flawless"], s[0]["money"] - s[1]["money"], h[1]["look"])))(_q5(lines, "hand"), _q5(lines, "state")))),
    dict(name="QA5 salvage at Garrick: a Fine weapon for a flawless shard", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/s0 goto Weaponsmith Garrick"), (1, "say", "/q5 prep f1_vanguard_axe fine 1"), (1, "say", "/q5 state"), (1, "say", "hi"),
                  (2, "npc", "salvage"), (2, "npc", "yes"), (2, "say", "/q5 state")]],
         check=lambda lines: ((lambda s: (s[0]["weapons"] == "f1_vanguard_axe:fine:t1" and s[1]["weapons"] == "none" and s[1]["flawless"] - s[0]["flawless"] == 1,
                                          "before %s (flawless %s); after %s (flawless %s)" % (s[0]["weapons"], s[0]["flawless"], s[1]["weapons"], s[1]["flawless"])))(_q5(lines, "state")))),
    dict(name="QA5 salvage of a Masterwork asks twice", voc=4, level=20, stay=2,
         logins=[[(3, "say", "/s0 goto Weaponsmith Garrick"), (1, "say", "/q5 prep f1_vanguard_club masterwork"), (1, "say", "/q5 state"), (1, "say", "hi"),
                  (2, "npc", "salvage"), (2, "npc", "yes"), (2, "say", "/q5 state"), (1, "npc", "yes"), (2, "say", "/q5 state")]],
         check=lambda lines: ((lambda s: (s[1]["weapons"] == s[0]["weapons"] != "none" and s[2]["weapons"] == "none" and s[2]["flawless"] - s[0]["flawless"] == 2,
                                          "before %s; after the first yes %s; after the second %s (flawless %s -> %s)" % (
                                              s[0]["weapons"], s[1]["weapons"], s[2]["weapons"], s[0]["flawless"], s[2]["flawless"])))(_q5(lines, "state")))),
    dict(name="QA5 trade: the giver hands over a Fine sword at familiarity 10", voc=4, level=30, partner="QA5 trade: the taker keeps Fine, familiarity resets", stay=6,
         logins=[[(3, "say", "/s0 jump 1250 1060 7"), (1, "say", "/q5 prep f1_vanguard_sword fine 3 10"), (1, "say", "/q5 hand"),
                  (2, "trade", "65535 6 0 3264 0 {partner_id}"), (4, "accept", ""), (10, "say", "/q5 state")]],
         check=lambda lines: ((lambda h, s: (h["quality"] == "fine" and h["fam"] == 10 and h["mine"] == 1 and s["weapons"] == "none",
                                             "held %(name)s familiarity %(fam)s; " % h + "afterwards the giver has: %(weapons)s" % s))(_q5(lines, "hand")[0], _q5(lines, "state")[-1]))),
    dict(name="QA5 trade: the taker keeps Fine, familiarity resets", voc=4, level=30, partner="QA5 trade: the giver hands over a Fine sword at familiarity 10", stay=3,
         logins=[[(3, "say", "/s0 jump 1250 1061 7"), (1, "say", "/s0 offer"), (10, "trade", "65535 1 0 3355 0 {partner_id}"), (3, "accept", ""),
                  (3, "say", "/q5 state"), (1, "use", "65535 3 0 2854 0"), (2, "move", "65535 64 0 3264 0 65535 6 0 1"), (2, "say", "/q5 hand")]],
         check=lambda lines: ((lambda s, h: ("f1_vanguard_sword:fine:t3" in s["weapons"] and h["quality"] == "fine" and h["tier"] == 3 and h["fam"] == 0 and h["mine"] == 1,
                                             "received %s; in hand: %s, tier %s, familiarity %s, bonded to the taker %s" % (s["weapons"], h["name"], h["tier"], h["fam"], h["mine"])))(_q5(lines, "state")[0], _q5(lines, "hand")[0]))),
]
STEP0_CASES += QA5_CASES
REVIEW_CASES += STEP0_CASES


# ---------------------------------------------------------------- the housing ladder (roadmap HB2-HB8, DESIGN.md 7.3-7.6)
# Real characters through real packets: !shop buy, !buyhouse, !portal set, stepping onto a portal pad, !manor recall,
# !summon, !tour, !house refund. /hs (scripts/spirebound/dev_housing.lua) only sets up and reads.
def _hs(lines, what):
    return [kv for w, kv in lines if w == "hs" + what]


def _sets(n0, n1, dy=3):
    """say !portal set <i> at n0..n1 tiles east of the Hearthstone"""
    out = []
    for k, i in zip(range(n0, n1 + 1), range(1, 99)):
        out += [(1, "say", "/hs jumppt temple_hearthgate %d %d" % (k, dy)), (1, "say", "!portal set %d" % i)]
    return out


def _check_hs1(lines):
    p, w = _hs(lines, "portal")[0], _hs(lines, "where")[0]
    return (p["set"] == 1 and p["paid"] == 2 and p["bank"] == 100000 - 550 - 1700 and w["x"] == p["t1x"] and w["y"] == p["t1y"],
            "portal set %s, paid moves %s, bank %s (want 97750), travelled to (%s, %s), portal at (%s, %s)"
            % (p["set"], p["paid"], p["bank"], w["x"], w["y"], p["t1x"], p["t1y"]))


def _check_hs2(lines):
    h, p, w = _hs(lines, "house")[0], _hs(lines, "portal")[0], _hs(lines, "where")[-1]
    sign = _hs(lines, "sign")[0]
    return (sign["named"] == 1 and h["owner"] == 1 and h["mine"] == 1 and h["coins"] == 500 and p["free"] == 2 and p["paid"] == 1 and p["bank"] == 9450
            and w["x"] == p["t1x"] and w["y"] == p["t1y"],
            "plaque names the owner %s; owner %s account %s coins %s (want 500); free moves %s, paid %s, bank %s (want 9450); stepped on the pad -> (%s, %s), portal (%s, %s)"
            % (sign["named"], h["owner"], h["mine"], h["coins"], p["free"], p["paid"], p["bank"], w["x"], w["y"], p["t1x"], p["t1y"]))


def _point(name):
    """a named point from the generated world_points.lua (so a moved building never breaks a check)"""
    import re as _re
    wp = (ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "world_points.lua").read_text()
    m = _re.search(r'\["%s"\] = Position\((\d+), (\d+), (\d+)\)' % name, wp)
    return tuple(int(v) for v in m.groups())


def _check_hs3(lines):
    h, p = _hs(lines, "house")[0], _hs(lines, "portal")[0]
    ws = _hs(lines, "where")
    pad, recall, boss, again = ws[0], ws[1], ws[2], ws[3]
    locks = _hs(lines, "lock")
    sign = _hs(lines, "sign")[0]
    good = (sign["named"] == 1 and h["owner"] == 1 and p["set"] == 6 and p["count"] == 6 and pad["x"] == 1232 + 7 and pad["y"] == 1285 + 3
            and (recall["x"], recall["y"], recall["z"]) == _point("manor_portal_room")
            and (boss["x"], boss["y"], boss["z"]) == (1172, 1024, 11) and locks[-1]["locked"] == 1 and again["z"] != 11)
    return (good, "gate sign names the keeper %s; manor owner %s; %s of %s portals set; pad 6 -> (%s, %s); recall -> (%s, %s, %s); summon -> (%s, %s, %s), lock %s; "
            "second summon left them at z %s (house %s)" % (sign["named"], h["owner"], p["set"], p["count"], pad["x"], pad["y"], recall["x"], recall["y"],
                                                            recall["z"], boss["x"], boss["y"], boss["z"], locks[-1]["locked"], again["z"], again["house"]))


def _check_hs4(lines):
    d, ws = _hs(lines, "door")[0], _hs(lines, "where")
    a, b = ws[0], ws[1]
    return (a["house"] == 40 and a["touring"] == 1 and b["touring"] == 0 and (b["x"], b["y"]) == (d["x"], d["y"]),
            "on !tour: house %s touring %s; after the time: touring %s at (%s, %s), door (%s, %s)"
            % (a["house"], a["touring"], b["touring"], b["x"], b["y"], d["x"], d["y"]))


def _check_hs5(lines):
    hs = _hs(lines, "house")
    rose, high, refunded, again = hs[0], hs[1], hs[2], hs[3]
    return (rose["owner"] == 0 and high["owner"] == 1 and high["coins"] == 4000 and refunded["owner"] == 0 and refunded["coins"] == 7500
            and again["coins"] == 7500,
            "after the trade-up: Willowmere owner %s, Highcrest owner %s, coins %s (want 4000); after !house refund: owner %s, coins %s "
            "(want 7500); a second refund: coins %s" % (rose["owner"], high["owner"], high["coins"], refunded["owner"], refunded["coins"], again["coins"]))


def _check_hs6(lines):
    ws = _hs(lines, "where")
    refused, allowed = ws[0], ws[1]
    return (refused["house"] == 31 and allowed["house"] == 0 and allowed["z"] == 7,
            "third guest of a gold house: still in house %s; second guest: house %s at (%s, %s)"
            % (refused["house"], allowed["house"], allowed["x"], allowed["y"]))


def _check_hs7(lines):
    h = _hs(lines, "house")[0]
    return (h["owner"] == 1 and h["bank"] == 300000 - 260000,
            "Crownhill Mansion owner %s, bank %s (want 40000: the grand gold mansion costs 260,000)" % (h["owner"], h["bank"]))


def _check_hw1(lines):
    h, t = _hs(lines, "house")[0], _hs(lines, "tile")[0]
    return (h["owner"] == 1 and h["mine"] == 1 and t["ropes"] == 1, "Lindenhall owner %s account %s; a rope inside: %s" % (h["owner"], h["mine"], t["ropes"]))


def _check_hw2(lines):
    h, t = _hs(lines, "house")[0], _hs(lines, "tile")[0]
    return (h["owner"] == 1 and h["mine"] == 1 and t["ropes"] == 0 and h["refundable"] == 0,
            "after the season wipe, a new character on the account: owner %s, account %s, ropes left %s (want 0), refundable %s"
            % (h["owner"], h["mine"], t["ropes"], h["refundable"]))


HOUSING_CASES = [
    dict(name="HS1 a gold house's portal: set free, then 550 and 1,700 gold, and travel", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs owngold 30"), (1, "say", "/hs gold 100000")] + _sets(2, 2)
                 + [(1, "say", "/hs jumppt temple_hearthgate 3 3"), (1, "say", "!portal set 1"),
                    (1, "say", "/hs jumppt temple_hearthgate 4 3"), (1, "say", "!portal set 1"), (1, "say", "/hs portal 30"),
                    (1, "say", "/hs inside 30"), (1, "say", "!portal 1"), (2, "say", "/hs where")]],
         check=_check_hs1),
    dict(name="HS2 an estate bought for 1,500 coins: two free moves, then 550 gold, and its pad", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs coins 2000"), (1, "say", "/hs shop on"), (1, "say", "/hs gold 10000"),
                  (1, "say", "!shop buy estate_rosewater"), (1, "say", "/hs house 43"), (1, "say", "/hs sign estates_plaque")]
                 + [(1, "say", "/hs jumppt temple_hearthgate %d 3" % k) for k in (2,)] + [(1, "say", "!portal set 1")]
                 + [(1, "say", "/hs jumppt temple_hearthgate 3 3"), (1, "say", "!portal set 1"),
                    (1, "say", "/hs jumppt temple_hearthgate 4 3"), (1, "say", "!portal set 1"),
                    (1, "say", "/hs jumppt temple_hearthgate 5 3"), (1, "say", "!portal set 1"), (1, "say", "/hs portal 43"),
                    (1, "say", "/hs nextto 43 1"), (1, "walk", "s"), (2, "say", "/hs where"), (1, "say", "/hs shop off")]],
         check=_check_hs2),
    dict(name="HS3 Spire Manor: six portals, a pad, the recall from a gate, its boss room and the shared lock", voc=4, level=80, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs coins 6000"), (1, "say", "/hs shop on"), (1, "say", "!shop buy spire_manor"),
                  (1, "say", "/hs house 99"), (1, "say", "/hs sign manor_gate_sign")] + _sets(2, 7)
                 + [(1, "say", "/hs portal 99"), (1, "say", "/hs nextto 99 6"), (1, "walk", "s"), (2, "say", "/hs where"),
                    (1, "say", "/hs jumppt gate_boar_meadow 0 1"), (1, "say", "/hs peace"), (0.5, "say", "!manor recall"), (4.5, "say", "/hs where"),
                    (1, "say", "/hs lock clear"), (1, "say", "/hs inside 99"), (1, "say", "!summon Gate Hound"), (2, "say", "/hs where"),
                    (0.5, "say", "/hs lock show"), (0.5, "say", "/hs inside 99"), (1, "say", "!summon Gate Hound"), (1, "say", "/hs where"),
                    (1, "say", "/hs shop off")]],
         check=_check_hs3),
    dict(name="HS4 !tour: into an unsold estate for 5 minutes, then back at its door", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs door 40"), (3, "say", "!tour"), (1, "say", "/hs where"),
                  (1, "say", "/hs tourend"), (4, "say", "/hs where")]],
         check=_check_hs4),
    dict(name="HS5 trade up for the difference, then the 72-hour refund once a season", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs coins 9000"), (1, "say", "/hs shop on"), (1, "say", "!shop buy estate_willowmere"),
                  (1, "say", "!shop buy estate_highcrest"), (1, "say", "/hs house 38"), (1, "say", "/hs house 41"),
                  (1, "say", "!house refund"), (1, "say", "/hs house 41"), (1, "say", "!house refund"), (1, "say", "/hs house 41"),
                  (1, "say", "/hs shop off")]],
         check=_check_hs5),
    dict(name="HS6 portal guests: a gold house takes its first 2 guests, not the 3rd", voc=4, level=30, stay=2, charname="Housing Guest",
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs other 31"), (1, "say", "/hs inside 31"), (1, "say", "!portal 1"),
                  (1, "say", "/hs where"), (1, "say", "/hs guestrank 31 2"), (1, "say", "!portal 1"), (2, "say", "/hs where")]],
         check=_check_hs6),
    dict(name="HS7 a grand gold mansion bought with !buyhouse at its ladder price", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs gold 300000"), (1, "say", "/hs facedoor 6"), (1, "say", "!buyhouse"),
                  (2, "say", "/hs house 6")]],
         check=_check_hs7),
    dict(name="HS8 an estate's features: 3 mannequins, a 4-hour Open House, a dummy, a Summoning Circle with a sigil", voc=4, level=60, stay=2,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs coins 3000"), (1, "say", "/hs shop on"), (1, "say", "!shop buy estate_ashcourt"),
                  (1, "say", "/hs inside 42"), (1, "say", "!mannequin save 3"), (1, "say", "!mannequin save 4"), (1, "say", "!openhouse"),
                  (1, "say", "/hs fixtures 42"), (1, "say", "/hs sigil Gate Hound"), (1, "say", "!summon Gate Hound"), (2, "say", "/hs where"),
                  (1, "say", "/hs inside 42"), (1, "say", "/hs shop off")]],
         check=lambda lines: ((lambda f, w: (f["mq3"] == 1 and f["mq4"] == 0 and f["open"] == 4 * 3600 and f["dummy"] == 1 and f["mailbox"] == 1 and f["stands"] == 6
                                             and f["shown"] == 7 and (w["x"], w["y"], w["z"]) == (1148, 1022, 11),
                                             "mannequin 3 %s, mannequin 4 %s (refused), Open House %s s (want 14400), dummy %s, mailbox %s, %s trophy stands "
                                             "(8 trophies show as %s lines), summon -> (%s, %s, %s)"
                                             % (f["mq3"], f["mq4"], f["open"], f["dummy"], f["mailbox"], f["stands"], f["shown"], w["x"], w["y"], w["z"])))(_hs(lines, "fixtures")[0], _hs(lines, "where")[0]))),
    # HB6b (Jay, Q186: "not every house has to have a garden"): a garden estate's two planters, a gold house with none,
    # and Spire Manor's pond giving one fish a day, through the real commands
    dict(name="HS9 gardens: a garden estate's 2 planters grow and are picked, a gold house has none, the manor's pond a fish a day",
         voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs owngold 40"), (1, "say", "/hs gardenclear 40"), (1, "say", "/hs gold 1000"),
                  (1, "say", "/hs inside 40"), (1, "say", "!garden plant truffle"), (1, "say", "!garden plant herb"),
                  (1, "say", "!garden plant berry"), (1, "say", "!garden pick"), (1, "say", "/hs garden 40"),
                  (1, "say", "/hs ripen 40"), (1, "say", "!garden"), (1, "say", "!garden pick"), (1, "say", "/hs garden 40"),
                  (1, "say", "/hs owngold 30"), (1, "say", "/hs inside 30"), (1, "say", "!garden plant truffle"), (1, "say", "/hs garden 30"),
                  (1, "say", "/hs owngold 99"), (1, "say", "/hs gardenclear 99"), (1, "say", "/hs caught river_perch"),
                  (1, "say", "/hs inside 99"), (1, "say", "!pond fish"), (1, "say", "!pond stock"), (1, "say", "!pond fish"),
                  (1, "say", "!pond fish"), (1, "say", "/hs garden 99"), (1, "say", "/hs fishday 99"), (1, "say", "!pond fish"),
                  (1, "say", "/hs garden 99"), (1, "say", "/hs resetall")]],
         check=lambda lines: ((lambda g: (len(g) >= 5 and g[0]["growing"] == 2 and g[0]["bank"] == 970 and g[0]["truffle"] == 0
                                          and g[1]["truffle"] == 1 and g[1]["herb"] == 1 and g[1]["berry"] == 0 and g[1]["ripe"] + g[1]["growing"] == 0
                                          and g[2]["beds"] == 0 and g[2]["bank"] == 970
                                          and g[3]["river_perch"] == 1 and g[4]["river_perch"] == 2,
                                          "estate: %s planters, %s growing, bank %s (want 2, 2, 970: the third seed refused, nothing ripe yet); "
                                          "picked truffle %s herb %s berry %s; gold house: %s planters, bank %s; pond: %s perch, then %s after the day turned"
                                          % (g[0]["beds"], g[0]["growing"], g[0]["bank"], g[1]["truffle"], g[1]["herb"], g[1]["berry"],
                                             g[2]["beds"], g[2]["bank"], g[3]["river_perch"], g[4]["river_perch"]) if len(g) >= 5 else "only %d garden reads" % len(g)))
                              (_hs(lines, "garden")))),
    dict(name="HS10 gardens: a guest in someone else's garden estate sees the planters but cannot plant or pick",
         voc=4, level=30, stay=2, charname="Housing Guest",
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs other 40"), (1, "say", "/hs gardenclear 40"), (1, "say", "/hs gold 1000"),
                  (1, "say", "/hs inside 40"), (1, "say", "!garden"), (1, "say", "!garden plant truffle"), (1, "say", "!garden pick"),
                  (1, "say", "/hs garden 40"), (1, "say", "/hs resetall")]],
         check=lambda lines: ((lambda g: (len(g) == 1 and g[0]["growing"] == 0 and g[0]["bank"] == 1000 and g[0]["truffle"] == 0,
                                          "a guest: %s growing, bank %s (want 0 and 1000: nothing planted, nothing paid)"
                                          % (g[0]["growing"], g[0]["bank"]) if g else "no garden read"))(_hs(lines, "garden")))),
    # the season reset needs the real wipe between two runs (tools: /root/hb_wipe.sh): HW1, then the wipe, then HW2
    dict(name="HW1 before the season wipe: an estate and a rope inside", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs coins 1500"), (1, "say", "/hs shop on"), (1, "say", "!shop buy estate_lindenhall"),
                  (1, "say", "/hs drop 40"), (1, "say", "/hs tile 40"), (1, "say", "/hs house 40"), (1, "say", "/hs shop off")]],
         check=_check_hw1),
    dict(name="HW2 after the season wipe: the account keeps the estate, the rope is gone", voc=4, level=30, stay=2,
         logins=[[(4, "say", "/hs house 40"), (1, "say", "/hs tile 40"), (1, "say", "/hs seasonnext")]],
         check=_check_hw2),
]
REVIEW_CASES += HOUSING_CASES


# ---------------------------------------------------------------- HL11: Floor 2's houses (maps/floor2_houses.py), HB9's
# sale 24 hours after a floor opens and HB10's checks, on real characters through real packets (!shop buy, !buyhouse,
# !sellhouse, !portal, !manor recall, !summon). The cases share the test world, so each starts after the last ends.
def _hl11_estate(lines):
    hs, sale = _hs(lines, "house"), _hs(lines, "sale")
    before, after = hs[0], hs[1]
    return (before["owner"] == 0 and sale[0]["onsale"] == 0 and sale[1]["announced"] == 1 and sale[1]["opened"] == 1
            and sale[1]["onsale"] == 1 and after["owner"] == 1 and after["mine"] == 1 and after["coins"] == 4500,
            "a minute before the sale: Reedbank owner %s, on sale %s; after it: broadcasts announced %s opened %s, on sale %s; "
            "bought: owner %s, account %s, coins %s (want 4500)" % (before["owner"], sale[0]["onsale"], sale[1]["announced"],
                                                                   sale[1]["opened"], sale[1]["onsale"], after["owner"], after["mine"], after["coins"]))


def _hl11_manor(lines):
    h, p, sign = _hs(lines, "house")[0], _hs(lines, "portal")[0], _hs(lines, "sign")[0]
    pad, recall, boss = _hs(lines, "where")[:3]
    t = _point("temple_hearthgate")
    good = (h["owner"] == 1 and h["coins"] == 500 and sign["named"] == 1 and p["set"] == 6 and p["count"] == 6
            and (pad["x"], pad["y"]) == (t[0] + 7, t[1] + 3)
            and (recall["x"], recall["y"], recall["z"]) == _point("manor_portal_room_229")
            and (boss["x"], boss["y"], boss["z"]) == _point("manor_boss_entry_229"))
    return (good, "Hornwater Manor owner %s, coins %s (want 500); gate sign names the keeper %s; %s of %s portals set; pad 6 -> (%s, %s); "
            "recall -> (%s, %s, %s); summon -> (%s, %s, %s)" % (h["owner"], h["coins"], sign["named"], p["set"], p["count"], pad["x"], pad["y"],
                                                                recall["x"], recall["y"], recall["z"], boss["x"], boss["y"], boss["z"]))


def _hl11_move(lines):
    will, will2, reed, hay = _hs(lines, "house")[:4]
    return (will["owner"] == 1 and will["coins"] == 0 and will2["owner"] == 0 and reed["owner"] == 1 and reed["mine"] == 1
            and reed["coins"] == 0 and hay["owner"] == 0,
            "Willowmere bought (owner %s, coins %s); after Floor 2 opened: Willowmere owner %s, Reedbank owner %s account %s coins %s "
            "(the free move); a second same-price estate: Haybarn owner %s (refused)" % (will["owner"], will["coins"], will2["owner"],
                                                                                       reed["owner"], reed["mine"], reed["coins"], hay["owner"]))


def _hl11_quiet(lines):
    kept, freed, hay = _hs(lines, "house")[:3]
    q = _hs(lines, "quiet")[0]
    return (kept["owner"] == 1 and q["freed"] >= 1 and q["deed"] == "estate_garden" and freed["owner"] == 0 and hay["owner"] == 1
            and hay["coins"] == 0,
            "after !sellhouse: Mesashade owner %s (kept); 60 quiet days: freed %s, deed %s, Mesashade owner %s; the deed buys Haybarn: "
            "owner %s, coins %s" % (kept["owner"], q["freed"], q["deed"], freed["owner"], hay["owner"], hay["coins"]))


def _hl11_guest(lines):
    ws = _hs(lines, "where")
    refused, allowed = ws[0], ws[1]
    t = _point("f2_temple")
    return (refused["house"] == 30 and allowed["house"] == 0 and (allowed["x"], allowed["y"], allowed["z"]) == (t[0], t[1] + 2, t[2]),
            "a guest who has not reached Floor 2: still in house %s; once reached: house %s at (%s, %s, %s)"
            % (refused["house"], allowed["house"], allowed["x"], allowed["y"], allowed["z"]))


def _hl11_opening(lines):
    p = _hs(lines, "portal")[0]
    return (p["paid"] == 2 and p["bank"] == 100000 - 550 - 1700 and p["opening"] == 2,
            "a gold house's portal: paid moves %s, bank %s (want 97750: 550, then the floor's free move, then 1,700), "
            "opening move used for Floor %s" % (p["paid"], p["bank"], p["opening"]))


HL11_CASES = [
    dict(name="HL11 a Floor 2 estate goes on sale 24 hours after the floor opens, and is bought", voc=4, level=30, stay=4, delay=0,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs coins 6000"), (1, "say", "/hs shop on"), (1, "say", "/hs opentwo 86340"),
                  (1, "say", "!shop buy estate_reedbank"), (1, "say", "/hs house 221"), (1, "say", "/hs sale"),
                  (130, "say", "/hs sale"), (1, "say", "!shop buy estate_reedbank"), (1, "say", "/hs house 221"),
                  (1, "say", "/hs shop off"), (1, "say", "/hs sealall")]],
         check=_hl11_estate),
    dict(name="HL11 Hornwater Manor: bought, six portals, a pad, the recall to its roof and its own boss room", voc=4, level=80, stay=3,
         delay=175,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs coins 9000"), (1, "say", "/hs shop on"), (1, "say", "/hs opentwo 90000"),
                  (1, "say", "!shop buy spire_manor_2"), (1, "say", "/hs house 229"), (1, "say", "/hs sign manor_gate_sign_229")]
                 + _sets(2, 7)
                 + [(1, "say", "/hs portal 229"), (1, "say", "/hs nextto 229 6"), (1, "walk", "s"), (2, "say", "/hs where"),
                    (1, "say", "/hs jumppt gate_boar_meadow 0 1"), (1, "say", "/hs peace"), (0.5, "say", "!manor recall"),
                    (4.5, "say", "/hs where"), (1, "say", "/hs lock clear"), (1, "say", "/hs inside 229"), (1, "say", "!summon Gate Hound"),
                    (2, "say", "/hs where"), (1, "say", "/hs shop off"), (1, "say", "/hs sealall")]],
         check=_hl11_manor),
    dict(name="HL11 Ramsfold, Floor 2's grand gold mansion, bought with !buyhouse at 1,450,000", voc=4, level=30, stay=2, delay=275,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs opentwo 90000"), (1, "say", "/hs gold 1500000"), (1, "say", "/hs freehouse 227"), (1, "say", "/hs facedoor 227"),
                  (1, "say", "/hs buywhy"), (1, "say", "!buyhouse"), (2, "say", "/hs house 227"), (1, "say", "/hs sealall")]],
         check=lambda lines: ((lambda h: (h["owner"] == 1 and h["bank"] == 50000,
                                          "Ramsfold Mansion owner %s, bank %s (want 50000)" % (h["owner"], h["bank"])))(_hs(lines, "house")[0]))),
    dict(name="HL11 HB9: an estate moves free to the same grade on a newly opened floor, once", voc=4, level=30, stay=2, delay=320,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs sealall"), (1, "say", "/hs coins 1500"), (1, "say", "/hs shop on"),
                  (1, "say", "!shop buy estate_willowmere"), (1, "say", "/hs house 38"), (1, "say", "/hs opentwo 90000"),
                  (1, "say", "!shop buy estate_reedbank"), (1, "say", "/hs house 38"), (1, "say", "/hs house 221"),
                  (1, "say", "!shop buy estate_haybarn"), (1, "say", "/hs house 224"), (1, "say", "/hs shop off"), (1, "say", "/hs sealall")]],
         check=_hl11_move),
    dict(name="HL11 HB10: !sellhouse refused for a paid house, the 60-day release with its deed, the deed spent", voc=4, level=30,
         stay=2, delay=365, partner="HL11 a trade partner for !sellhouse",
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs coins 1500"), (1, "say", "/hs shop on"), (1, "say", "/hs opentwo 90000"),
                  (1, "say", "!shop buy estate_mesashade"), (1, "say", "/hs inside 223"), (1, "say", "!sellhouse {partner}"),
                  (1, "say", "/hs house 223"), (1, "say", "/hs quiet"), (1, "say", "/hs house 223"), (1, "say", "!shop buy estate_haybarn"),
                  (1, "say", "/hs house 224"), (1, "say", "/hs reset"), (1, "say", "/hs shop off"), (1, "say", "/hs sealall")]],
         check=_hl11_quiet),
    dict(name="HL11 a trade partner for !sellhouse", voc=4, level=30, stay=2, delay=360,
         logins=[[(2, "say", "/hs where")]], check=lambda lines: (True, "partner")),
    dict(name="HL11 HB10: a portal guest is refused at a floor not reached, let through once reached", voc=4, level=30, stay=2,
         delay=410, charname="Highrest Guest",
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs opentwo 90000"), (1, "say", "/hs reachedset 1"), (1, "say", "/hs otherhigh 30"),
                  (1, "say", "/hs inside 30"), (1, "say", "!portal 1"), (1, "say", "/hs where"), (1, "say", "/hs reachedset 2"),
                  (1, "say", "!portal 1"), (2, "say", "/hs where"), (1, "say", "/hs sealall")]],
         check=_hl11_guest),
    dict(name="HL11 HB10: every portal gets one free move when a floor opens", voc=4, level=30, stay=2, delay=450,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs sealall"), (1, "say", "/hs owngold 30"), (1, "say", "/hs gold 100000"),
                  (1, "say", "/hs jumppt temple_hearthgate 2 3"), (1, "say", "!portal set 1"),
                  (1, "say", "/hs jumppt temple_hearthgate 3 3"), (1, "say", "!portal set 1"), (1, "say", "/hs opentwo 90000"),
                  (1, "say", "/hs jumppt temple_hearthgate 4 3"), (1, "say", "!portal set 1"),
                  (1, "say", "/hs jumppt temple_hearthgate 5 3"), (1, "say", "!portal set 1"), (1, "say", "/hs portal 30"), (1, "say", "/hs sealall")]],
         check=_hl11_opening),
    dict(name="HL11 clean-up: every paid house free, Floor 2 sealed again on the test copy", voc=4, level=30, stay=2, delay=500,
         logins=[[(2, "say", "/hs resetall"), (1, "say", "/hs sealall"), (1, "say", "/hs shop off")]], check=lambda lines: (True, "done")),
]
REVIEW_CASES += HL11_CASES


# ---------------------------------------------------------------- Spire Manor's guest houses (housing design 9, HB11)
# One character buys the manor and lets guest house 1; another rents it, pays, sets and uses its portal, and finds the
# manor's own door shut to them (a real "use" of the door).
MANOR_DOOR = (1261, 1301, 7, 1673)      # world_points.lua HouseDoors: Spire Manor's front door


def _check_hg2(lines, everyone):
    owner = _hs(everyone.get("HG1 the manor's owner lets guest house 1 for 5,000 a week", []), "house")
    h, w = _hs(lines, "house")[0], _hs(lines, "where")
    portal, door = w[0], w[1]
    paid_owner = owner[-1]["bank"] if owner else -1
    return (h["owner"] == 1 and h["bank"] == 15000 and paid_owner == 4250 and portal["house"] == 0 and portal["x"] == 1234
            and door["house"] == 0,
            "tenant owns it %s, tenant's bank %s (want 15000), owner's bank %s (want 4250: 15%% destroyed); portal -> (%s, %s); "
            "after using the manor's door: house %s (0 = still outside)"
            % (h["owner"], h["bank"], paid_owner, portal["x"], portal["y"], door["house"]))


_check_hg2.needs_all = True

GUEST_CASES = [
    dict(name="HG1 the manor's owner lets guest house 1 for 5,000 a week", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs coins 6000"), (1, "say", "/hs shop on"), (1, "say", "!shop buy spire_manor"),
                  (1, "say", "/hs gold 0"), (1, "say", "!manor let 1 5000"), (1, "say", "/hs house 98"), (24, "say", "/hs house 99"),
                  (1, "say", "/hs shop off")]],
         check=lambda lines: ((lambda a, b: (a["owner"] == 0 and b["owner"] == 1, "guest house 1 vacant to let %s, manor owner %s, bank at the end %s"
                                             % (a["owner"] == 0, b["owner"], b["bank"])))(_hs(lines, "house")[0], _hs(lines, "house")[-1]))),
    dict(name="HG2 a tenant rents it, pays, uses its portal and can't open the manor's door", voc=4, level=30, stay=2, delay=8,
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs gold 20000"), (1, "say", "/hs door 98"), (1, "say", "!rent"),
                  (1, "say", "/hs house 98"), (1, "say", "/hs jumppt temple_hearthgate 2 3"), (1, "say", "!portal set 1"),
                  (1, "say", "/hs inside 98"), (1, "say", "!portal 1"), (2, "say", "/hs where"),
                  (1, "say", "/hs door 99"), (1, "use", "%d %d %d %d 1" % MANOR_DOOR), (2, "say", "/hs where")]],
         check=_check_hg2),
]
REVIEW_CASES += GUEST_CASES


# ---------------------------------------------------------------- housing design 10: bare gold houses, owners' own things
# HF1: the gold-coin furniture seller sells a wide range. HP1, then a server restart, then HP2: a rope thrown onto a gold
# house's floor and one put on a paid house's fixed furniture are both still there after the restart.
def _house_inside(hid):
    """the tile just inside a north-door gold house (its entry tile + 2 south), from the map's house list"""
    import re as _re
    xml = (ROOT / "server" / "data-spirebound" / "world" / "spirebound-house.xml").read_text()
    m = _re.search(r'houseid="%d" entryx="(\d+)" entryy="(\d+)" entryz="(\d+)"' % hid, xml)
    return int(m.group(1)), int(m.group(2)) + 2, int(m.group(3))


def _fixture(hid, i=0):
    import re as _re
    wp = (ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "world_points.lua").read_text()
    line = next(ln for ln in wp.splitlines() if ln.strip().startswith("[%d] = " % hid))
    fx = _re.search(r"fixtures = \{ (.*) \}", line).group(1)
    return tuple(int(v) for v in _re.findall(r"\{ (\d+), (\d+), (\d+) \}", fx)[i])


FLOOR30, FIX42 = _house_inside(30), _fixture(42)
RUG_HOUSE = 31
RUG_FLOOR = _house_inside(RUG_HOUSE)
RUG_FLOOR = (RUG_FLOOR[0], RUG_FLOOR[1] + 1, RUG_FLOOR[2])
FLOOR30 = (FLOOR30[0], FLOOR30[1] + 1, FLOOR30[2])     # one tile deeper in the house than the tile inside its door
DECOR = [(2785, "big table kit"), (2640, "picture"), (2985, "potted flower"), (872, "trophy stand"),
         (2801, "pendulum clock kit")]

DECOR_CASES = [
    dict(name="HF1 Housewright Orla sells house decor for gold: a table, a picture, a plant, a trophy stand, a clock", voc=4, level=30, stay=2,
         # bought as a player does: "hi", "trade", then the trade window's buy packet for each piece (HB17)
         logins=[[(3, "say", "/hs reset"), (1, "say", "/hs bag 50000"), (1, "say", "/hs goto Housewright Orla"), (1, "say", "hi"),
                  (1, "npc", "trade")]
                 + [step for i, _n in DECOR for step in ((1, "buy", "%d 1" % i), (1, "say", "/hs count %d" % i))]
                 + [(1, "say", "/hs bag 0")]],
         check=lambda lines: ((lambda c, b: (all(r["n"] == 1 for r in c) and len(c) == len(DECOR) and b[-1]["bag"] < 50000,
                                             ", ".join("%s %s" % (n, r["n"]) for (_i, n), r in zip(DECOR, c)) + "; gold left %s" % b[-1]["bag"]))
                              (_hs(lines, "count"), _hs(lines, "bag")))),
    dict(name="HP1 a spear on a gold house floor and one on a paid house's fixed furniture (then restart)", voc=4, level=30, stay=2,
         charname="Housing Keeper",
         # a spear thrown from the hand onto a gold house's floor and onto Ashcourt's fixed table with the real move
         # packet, as a drag does (HB17); what is checked here is that both lie there, and in HP2 that both survive a restart
         logins=[[(3, "say", "/hs resetall"), (1, "say", "/hs owngold 30"), (1, "say", "/hs gold 100000"),
                  (1, "say", "/hs jump %d %d %d" % (FLOOR30[0], FLOOR30[1] - 1, FLOOR30[2])),
                  (1, "say", "/hs hand 3277"), (1, "move", "65535 6 0 3277 0 %d %d %d 1" % FLOOR30),
                  (1, "say", "/hs coins 3000"), (1, "say", "/hs shop on"), (1, "say", "!shop buy estate_ashcourt"),
                  (1, "say", "/hs nearfix 42 0"), (1, "say", "/hs hand 3277"), (1, "move", "65535 6 0 3277 0 %d %d %d 1" % FIX42),
                  (1, "say", "/hs look %d %d %d 3277" % FLOOR30), (1, "say", "/hs look %d %d %d 3277" % FIX42), (1, "say", "/hs save"),
                  (1, "say", "/hs shop off")]],
         check=lambda lines: ((lambda l: (l[0]["n"] == 1 and l[1]["n"] == 1, "spear on the gold house floor %s, on Ashcourt's furniture %s"
                                          % (l[0]["n"], l[1]["n"])))(_hs(lines, "look")))),
    # HB18: a rug bought from Orla through the trade window arrives as a decoration kit; the owner drops it on the house
    # floor and unwraps it with the client's own Unwrap packet, and the carpet lies there
    dict(name="HB18 a crimson carpet bought from Orla is laid in a real gold house", voc=4, level=30, stay=2, charname="Rug Keeper",
         logins=[[(3, "say", "/hs owngold %d" % RUG_HOUSE), (1, "say", "/hs bag 10000"), (1, "say", "/hs goto Housewright Orla"),
                  (1, "say", "hi"), (1, "npc", "trade"), (1, "buy", "23715 1"), (1, "say", "/hs count 23398"), (1, "npc", "bye"),
                  (1, "say", "/hs jump %d %d %d" % (RUG_FLOOR[0], RUG_FLOOR[1] - 1, RUG_FLOOR[2])), (1, "use", "65535 3 0 2854 0"),
                  (2, "move", "65535 64 0 23398 0 %d %d %d 1" % RUG_FLOOR), (2, "wrap", "%d %d %d 23398 1" % RUG_FLOOR),
                  (2, "say", "/hs look %d %d %d 23715" % RUG_FLOOR), (1, "say", "/hs count 23398"), (1, "say", "/hs bag 0")]],
         check=lambda lines: ((lambda c, l, b: (c[0]["n"] == 1 and l[0]["n"] == 1 and c[-1]["n"] == 0 and b[0]["bag"] - b[-1]["bag"] == 1500,
                                                "kits after buying %s, carpet on the house floor %s, kits left %s, paid %s gold"
                                                % (c[0]["n"], l[0]["n"], c[-1]["n"], b[0]["bag"] - b[-1]["bag"])))
                              (_hs(lines, "count"), _hs(lines, "look"), _hs(lines, "bag")))),
    dict(name="HP2 after the restart both spears are still there", voc=4, level=30, stay=2, charname="Housing Keeper", keep=True,
         logins=[[(4, "say", "/hs look %d %d %d 3277" % FLOOR30), (1, "say", "/hs look %d %d %d 3277" % FIX42)]],
         check=lambda lines: ((lambda l: (l[0]["n"] == 1 and l[1]["n"] == 1, "after a restart: gold house floor %s, Ashcourt's furniture %s"
                                          % (l[0]["n"], l[1]["n"])))(_hs(lines, "look")))),
]
REVIEW_CASES += DECOR_CASES


# NF1 (Jay's first night run): neighbouring NPCs answered one "hi" together and opened two shop windows. One case per
# pair of Floor 1 and 2 NPCs in hearing of each other (scripts/spirebound/npc_pick.lua lists them from their live places;
# the server picks pair n, and says how many there are, so a case past the end passes as "no pair"):
# the character stands next to the first, facing it, says "hi" and "trade": the first must answer alone and only its
# shop may open. Then the night run's three pairs once more, saying the other one's name: that one must answer.
def _check_npc(expect):
    def check(lines):
        spot = _rv(lines, "npcspot")[0]
        if spot.get("a") == "none":
            if spot.get("named") == "yes":
                return False, "the named pair is not in hearing of each other any more (list has %s pairs)" % spot.get("of")
            return True, "no pair with this number (%s pairs on Floors 1 and 2)" % spot.get("of")
        want = spot[expect]
        greet = _rv(lines, "npcgreet")
        shops = [x["npc"] for x in _rv(lines, "npcshop")]
        ok = len(greet) == 1 and greet[0]["winner"] == want and shops == [want]
        return ok, "floor %s, %s next to %s (hearing %s): answered by %s (%s), shops opened %s" % (
            spot.get("floor", "?"), "facing" if expect == "a" else "naming the other", spot["a"], spot["b"],
            ",".join(g["winner"] for g in greet) or "nobody", ",".join(g["why"] for g in greet), ",".join(shops) or "none")
    return check


NF1_MAX = 80  # more than the pairs on Floors 1 and 2 (the server logs of=<count>; raise this if it ever passes it)
NF1_CASES = []
for _i in range(1, NF1_MAX + 1):
    NF1_CASES.append(dict(name=f"NF1 pair {_i}: the NPC you face answers alone", voc=4, level=20, delay=(_i - 1) * 6,
                          logins=[[(3, "say", f"/rv npcspot {_i}"), (1, "say", "hi"), (2, "npc", "trade"), (2, "npc", "bye")]],
                          stay=2, check=_check_npc("a")))
for _k, (_a, _b, _word) in enumerate([("Alchemist Ivo", "Tailor Quill", "quill"), ("Merchant Wenna", "Quartermaster Bryn", "bryn"),
                                      ("Weaponsmith Garrick", "Armorer Hesta", "hesta")]):
    NF1_CASES.append(dict(name=f"NF1 named: at {_a}, 'hi {_word}' gets {_b}", voc=4, level=20, delay=(NF1_MAX + _k) * 6,
                          logins=[[(3, "say", f"/rv npcspot {_a}|{_b}"), (1, "say", f"hi {_word}"), (2, "npc", "trade"),
                                   (2, "npc", "bye")]], stay=2, check=_check_npc("b")))
REVIEW_CASES += NF1_CASES


# Night run of 2026-12-23: Bounty Warden Cass answered a tester right beside Taskmaster Rhen (it faced east, towards
# her), Guildwarden Sela took greetings meant for Banker Ansel, and a conversation left open with an NPC a few tiles off
# kept every "hi" unanswered. The picker now puts the NPCs within reach first (scripts/spirebound/npc_pick.lua). Every
# banker on Floors 1 and 2 is spoken to by a real character beside it, facing straight away from it.
def _check_reach(want, balance=False):
    def check(lines):
        spots = _rv(lines, "npcnear")
        if not spots or spots[-1].get("at") == "none":
            return False, "no free tile beside %s" % want
        if spots[-1].get("stood") and spots[-1]["stood"] != spots[-1]["at"]:
            return False, "could not stand at %s (stood at %s)" % (spots[-1]["at"], spots[-1]["stood"])
        greet = _rv(lines, "npcgreet")
        last = greet[-1]["winner"].replace("_", " ") if greet else "nobody"
        told = [b for b in _rv(lines, "npcbalance") if b["npc"].replace("_", " ") == want]
        ok = last == want and (told or not balance)
        return ok, "at %s: answered by %s (%s)%s" % (spots[-1]["at"], last, greet[-1]["why"] if greet else "-",
                                                    ", balance %s gold" % told[-1]["gold"] if told else (
                                                        ", no balance" if balance else ""))
    return check


BANKERS = ["Banker Tolliver", "Banker Ansel", "Banker Roswyn", "Steward Aldous", "Banker Hollis", "Banker Odran",
           "Steward Bramwell"]
REACH_CASES = [dict(name="NR beside Taskmaster Rhen, facing Bounty Warden Cass: Rhen answers", voc=4, level=20, delay=0,
                    logins=[[(3, "say", "/rv npcat 1254 1270 7 e"), (1, "say", "hi"), (2, "npc", "bye")]], stay=2,
                    check=_check_reach("Taskmaster Rhen")),
               dict(name="NR a word left open with Guildwarden Sela does not keep Banker Ansel quiet", voc=4, level=20,
                    delay=6, logins=[[(3, "say", "/rv npcnear away Guildwarden Sela"), (1, "say", "hi"),
                                      (2, "say", "/rv npcnear n Banker Ansel"), (1, "say", "hi"), (2, "npc", "balance"),
                                      (2, "npc", "bye")]], stay=2, check=_check_reach("Banker Ansel", balance=True))]
for _k, _bank in enumerate(BANKERS):
    REACH_CASES.append(dict(name=f"NR {_bank}: beside, facing away, 'hi' and 'balance' get a balance", voc=4, level=20,
                            delay=12 + _k * 6, logins=[[(3, "say", f"/rv npcnear away {_bank}"), (1, "say", "hi"),
                                                        (2, "npc", "balance"), (2, "npc", "bye")]], stay=2,
                            check=_check_reach(_bank, balance=True)))
REVIEW_CASES += REACH_CASES


# NR6: the Arrival Yard's rat cellar fought for real (scripts/spirebound/dev_review.lua, /rv yardfight): a new
# classless level 1 with the practice club and the yard's potion holds the safe doorway. Careful (rests in the safe
# room when hurt) must never die; the careless one (stands and fights everything) shows how hard the cellar is.
def _check_yard(careful):
    def check(lines):
        r = _rv(lines, "yardfight")[0]
        detail = ("died %(died)s times, %(kills)s rats beaten, lowest health %(minhp)s, at most %(maxadj)s rats next to it, "
                  "rested %(rests)s times, drank %(potions)s potions, took %(taken)s damage in all, gained %(exp)s experience, ended at level %(level)s") % r
        return (r["died"] == 0 if careful else True), detail
    return check


NR6_CASES = [   # in offensive fight mode (full attack, the least defence): the worst case for a newcomer
    dict(name="NR6 a careful newcomer holds the cellar doorway for 4 minutes (offensive mode)", voc=1, level=1, stay=250,
         logins=[[(2, "unsecure", ""), (1, "say", "/rv yardfight 240 careful potion")]], check=_check_yard(True)),
    dict(name="NR6 a careless newcomer stands and fights for 3 minutes (offensive mode; how hard the cellar is)", voc=1,
         level=1, stay=190, delay=260, logins=[[(2, "unsecure", ""), (1, "say", "/rv yardfight 180 careless potion")]],
         check=_check_yard(False)),
    dict(name="NR6 a newcomer who stands still without fighting for 3 minutes (offensive mode, a stuck player)", voc=1,
         level=1, stay=190, delay=460, logins=[[(2, "unsecure", ""), (1, "say", "/rv yardfight 180 idle")]],
         check=_check_yard(False)),
]
REVIEW_CASES += NR6_CASES


# RW2: rewards worth keeping, seen with real characters (dev_review.lua SpireRw2). Real kills through the engine's
# loaded loot (no raised loot rate needed: a monster is beaten until its armour turns up), a party at the real Gate
# Hound whose boss death path hands each member the boss's own rows on a forced lucky roll, and a quest report at the
# real giver that hands over the quest's keepsake.
def _check_rw_armour(lines):
    r = _rv(lines, "rwarmour")
    if not r or r[0].get("made") != 1:
        return False, "no monster made"
    r = r[0]
    return r["corpse"] + r["backpack"] >= 1, "item %(item)s after %(kills)s kills: %(corpse)s in the corpse, %(backpack)s in the backpack" % r


def _check_rw_hound(lines):
    c = [x for x in _rv(lines, "rwhound") if x.get("step") == "check"]
    if not c:
        return False, "no check logged"
    c = c[0]
    items = dict(kv.split(":") for kv in c["items"].split(","))
    ok = c["aura"] == 1 and c["credited"] == 1 and all(int(n) >= 1 for n in items.values())
    return ok, "credited %s, aura %s, %s" % (c["credited"], c["aura"], ", ".join("%s %s" % kv for kv in items.items()))


RW2_CASES = [
    dict(name="RW2 Hollowfang's mammoth cape turns up in a real kill's loot", voc=4, level=30, stay=25,
         logins=[[(3, "say", "/rv rwarmour 7463 30 Hollowfang")]], check=_check_rw_armour),
    dict(name="RW2 a Bandit Lieutenant's plate armor turns up in a real kill's loot", voc=4, level=30, stay=45,
         logins=[[(3, "say", "/rv rwarmour 3357 60 Bandit Lieutenant")]], check=_check_rw_armour),
    dict(name="RW2 a party kills the Gate Hound: the leader gets its rows on a forced roll", voc=4, level=30, stay=6,
         partner="RW2 a party kills the Gate Hound: the member gets its rows too",
         logins=[[(3, "say", "/rv rwhound prep"), (3, "invite", "{partner_id}"), (4, "say", "/rv rwhound kill"),
                  (3, "say", "/rv rwhound check")]], check=_check_rw_hound),
    dict(name="RW2 a party kills the Gate Hound: the member gets its rows too", voc=4, level=30, stay=6,
         partner="RW2 a party kills the Gate Hound: the leader gets its rows on a forced roll",
         logins=[[(3, "say", "/rv rwhound prep"), (4, "join", "{partner_id}"), (6, "say", "/rv rwhound check")]], check=_check_rw_hound),
    dict(name="RW2 Bread for the Road's report at Miller Agna hands over the Millcross Stew Pot", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/rv rwquest q1_1"), (1, "say", "hi"), (2, "npc", "report"), (2, "say", "/rv rwquest check q1_1")]],
         check=lambda lines: (lambda r: (r["state"] == 3 and r["keepsake"] == 1,
                                         "quest state %(state)s, keepsake owned %(keepsake)s, carried %(carried)s" % r))(_rv(lines, "rwquestcheck")[0])),
]
REVIEW_CASES += RW2_CASES


# WA6: ascension with real characters at a GM-spawned stand-in Floor 2 boss (dev_review.lua SpireWa6): the holder with
# 95% of the damage ascends its awakened familiarity-10 Floor 1 weapon and gets the title; the partner with a small share does not.
# Then the holder lays it to rest at Weaponsmith Garrick through real talk, and the weapon in hand gains 2 levels.
def _wa6(lines, step):
    return [x for x in _rv(lines, "ascend") if x.get("step") == step]


def _check_wa6_holder(lines):
    c, r = _wa6(lines, "check"), _wa6(lines, "rested")
    if not c or not r:
        return False, "missing log lines"
    c, r, before = c[0], r[0], _wa6(lines, "prep")[0]["power"]
    page = (_wa6(lines, "page") or [{}])[0].get("onpage")
    ok = (c["ascended"] == 1 and c["name"] == "Fine_Stairlord's_Edge,_Ascended" and c["title"] == 1 and c["carved"] == 1
          and c["power"] > before and r["rested"] == 1 and r["fam"] == 5 and page == 1)
    return ok, "%s (power %.3f -> %.3f), title %s, carved %s, on the Discoveries page %s (WA8); laid to rest %s, the axe in hand now familiarity %s" % (
        c["name"].replace("_", " "), before / 1000, c["power"] / 1000, c["title"], c["carved"], page, r["rested"], r["fam"])


def _check_wa6_partner(lines):
    c, sh = _wa6(lines, "check"), _wa6(lines, "shares")
    if not c or not sh:
        return False, "missing log lines"
    parts = sorted(int(kv.split(":")[1]) for kv in sh[0]["shares"].split(",") if ":" in kv)
    small = parts[0] if len(parts) == 2 else None          # in tenths of a percent: on the list, under 10%
    return (small is not None and 0 < small < 100 and c[0]["ascended"] == 0 and c[0]["title"] == 0,
            "the partner with a small share of the damage (shares in tenths of a percent: %s): ascended %s, title %s"
            % (sh[0]["shares"], c[0]["ascended"], c[0]["title"]))


WA6_CASES = [
    dict(name="WA6 the holder ascends its weapon at a stand-in Floor 2 boss and lays it to rest", voc=4, level=40, stay=3,
         partner="WA6 the partner with a small share of the damage does not ascend",
         logins=[[(3, "say", "/rv ascend prep"), (4, "say", "/rv ascend kill {partner}"), (2, "say", "/rv ascend check"),
                  (1, "say", "/rv ascend swap"), (2, "say", "hi"), (2, "npc", "rest"), (2, "npc", "yes"), (2, "say", "/rv ascend rested")]],
         check=_check_wa6_holder),
    dict(name="WA6 the partner with a small share of the damage does not ascend", voc=4, level=40, stay=12,
         partner="WA6 the holder ascends its weapon at a stand-in Floor 2 boss and lays it to rest",
         logins=[[(3, "say", "/rv ascend prep"), (6, "say", "/rv ascend check")]], check=_check_wa6_partner),
]
REVIEW_CASES += WA6_CASES


# CH1 (Jay's playtest 2026-12-21, the Sunken Grotto: "found this. it doesnt work", the game said "sorry, not possible"):
# every ground chest opened through the game's own use packet by a real character standing next to it (dev_chests.lua):
# the first use gives the first reward, the second the 20-hour wait message; the test client notes every packet that
# carries "not possible" (loadbot "listen") and none may come.
def _ch_logins(gid):
    f = "{sparfile}.u"
    return [[(3, "say", "/ch go %s %s" % (gid, f)), (1, "listen", "{sparfile}.no not possible"), (1, "usefile", f),
             (2, "say", "/ch state %s {sparfile}.no" % gid), (1, "listen", "{sparfile}.wait fills again in about 20"),
             (1, "usefile", f), (2, "say", "/ch state %s {sparfile}.wait" % gid)]]


def _check_ch(lines):
    go, st = _rv(lines, "chgo"), _rv(lines, "chstate")
    if not go or len(st) < 2:
        return False, "no answer from the test commands (go %d, state %d)" % (len(go), len(st))
    g, a, b = go[0], st[0], st[1]
    ok = g["chest"] == 1 and g["stand"] == 1 and a["first"] == 1 and a["heard"] == 0 and b["heard"] >= 1
    return ok, ("chest on the map: %s (action id %s), a tile beside it: %s; after the first use: first reward %s, "
                "'not possible' messages %s; after the second use: the 20-hour wait message %s time(s)"
                % (g["chest"], g["aid"], g["stand"], a["first"], a["heard"], b["heard"]))


CH1_CASES = [dict(name="CH1 the %s chest opens (first reward, then the 20-hour wait)" % gid, voc=4, level=40, stay=3,
                  logins=_ch_logins(gid), check=_check_ch)
             for gid in sorted(re.findall(r'\["chest_(\w+)"\]', Path(__file__).resolve().parent.parent.joinpath(
                 "server/data-spirebound/lib/spirebound/world_points.lua").read_text()))]
# ... and the Sunken Grotto's chest once more as OTClient sends a use for an item it takes for a container (Jay's client):
# the backpack already open, so the chest asks for container slot 1
CH1_CASES.append(dict(name="CH1 the starter_east chest opens from the game client's container use", voc=4, level=40, stay=3,
                      logins=[[(3, "say", "/ch go starter_east {sparfile}.u"), (1, "say", "/ch raw starter_east {sparfile}.r"),
                               (1, "listen", "{sparfile}.no not possible"), (1, "rawfile", "{sparfile}.r"),
                               (2, "say", "/ch state starter_east {sparfile}.no"),
                               (1, "listen", "{sparfile}.wait fills again in about 20"), (1, "rawfile", "{sparfile}.r"),
                               (2, "say", "/ch state starter_east {sparfile}.wait")]], check=_check_ch))
REVIEW_CASES += CH1_CASES


# NR6(b): a new player beats a real Pen Rat (autoloot puts the cheese in the backpack), eats the cheese before reaching
# the loot gate, and the gate still opens (scripts/spirebound/tutorial.lua SpireTutorial.noteCheese; /rv yardcheese).
def _check_yard_cheese(lines):
    r = _rv(lines, "yardcheese")
    if not r:
        return False, "no result logged"
    r = r[0]
    if r.get("rat") != 1:
        return False, "no Pen Rat to beat"
    ok = r["kill"] == 1 and r["cheese"] >= 1 and r["left"] == 0 and r["gate"] == 1
    return ok, "rat beaten %(kill)s, cheese autolooted %(cheese)s, cheese left after eating %(left)s, loot gate open %(gate)s" % r


REVIEW_CASES += [dict(name="NR6b eating the autolooted cheese before the loot gate leaves the gate open", voc=1, level=1,
                      stay=8, logins=[[(2, "unsecure", ""), (1, "say", "/rv yardcheese")]], check=_check_yard_cheese)]


# The town tour (Jay, 2026-12-28): Elka speaks first, gives the tour, answers; the blue portal leads up; ten people met in a
# mixed order, Rhen asked too early once; it ends with the rats taken and the way told.
_TOUR = ["Merchant Wenna", "Banker Tolliver", "Trader Osric", "Quartermaster Bryn", "Taskmaster Rhen", "Armorer Hesta",
         "Weaponsmith Garrick", "Archivist Maren", "Priest Odran", "Captain Dorrow", "Taskmaster Rhen"]


def _check_tour(lines):
    s = _rv(lines, "tourstate")
    if len(s) < 6:
        return False, "only %d of 6 states logged" % len(s)
    arrive, took, up, early, last, end = s[:6]
    checks = {"Elka spoke first": arrive["talking"] == 1 and arrive["room"] == 1, "tour taken": took["state"] == 1,
              "portal leads up": up["room"] == 0, "Rhen waits for the rest": early["met"] == 4 and early["state"] == 1,
              "nine met before Rhen": last["met"] == 9, "done with the rats": end["state"] == 3 and end["rats"] == 1 and end["met"] == 10,
              "experience paid": end["xp"] > last["xp"]}
    bad = [k for k, v in checks.items() if not v]
    return not bad, "all right: " + ", ".join(checks) if not bad else "WRONG: %s | %s" % (", ".join(bad), s)


def _tour_steps():
    st = [(3, "say", "/rv tourroom"), (4, "say", "/rv tourstate"), (1, "npc", "tour"), (2, "npc", "yes"), (2, "npc", "money"),
          (2, "say", "/rv tourstate")] + [(1, "walk", d) for d in "nneeee"] + [(2, "say", "/rv tourstate")]
    for i, who in enumerate(_TOUR):
        if i == len(_TOUR) - 1:
            st.append((2, "say", "/rv tourstate"))
        st += [(2, "say", "/rv hlgoto " + who), (2, "say", "hi")]
        if i == 4:
            st += [(2, "say", "/rv tourstate"), (1, "npc", "bye")]
    return [st + [(2, "npc", "field rat"), (5, "say", "/rv tourstate"), (1, "npc", "ratwarren")]]


REVIEW_CASES += [dict(name="TOUR Know Your Town, from Elka's room to the rats", voc=1, level=8, stay=6, logins=_tour_steps(),
                      check=_check_tour)]


# HL8: Floor 2's economy through the real Highrest NPCs (dev_review.lua /rv econprep): a level-45 Ranger sells grazer
# horns to the Outfitter of Highrest, buys strong health potions from the Quartermaster, then has him craft onyx arrows
# from strider plumes and a slinger's cord. Prices come from the generators (tools/floor2_monsters.py, economy_floor2.py).
def _check_econ(lines):
    import economy_floor2 as e2
    start, sold, bought, made = (_rv(lines, w) for w in ("econprep", "econstate", "econstate", "econstate"))
    start, (sold, bought, made) = start[0], sold[:3]
    horn = e2.NPC_PRICE["grazer horn"]
    pot = e2.PRICE[e2.HP_POT]
    onyx = next(r for r in e2.RECIPE_ROWS if r["say"] == "onyx arrows")
    ok_sell = sold["horn"] == 0 and sold["gold"] - start["gold"] == 3 * horn
    ok_buy = bought["hppot"] - sold["hppot"] == 5 and sold["gold"] + 1000 - bought["gold"] == 5 * pot   # /rv goto adds 1,000
    ok_craft = (made["onyx"] == onyx["count"] and made["plume"] == 0 and made["cord"] == 0
                and bought["gold"] - made["gold"] == onyx["gold"])
    return (start["floortwo"] == 1 and ok_sell and ok_buy and ok_craft,
            "Floor 2 open %d; sold 3 grazer horns: gold %d -> %d (want +%d); bought 5 strong health potions: %d -> %d potions, "
            "gold %d -> %d (want -%d); crafted: %d onyx arrows, plumes %d, cord %d, gold %d -> %d (want -%d)" % (
                start["floortwo"], start["gold"], sold["gold"], 3 * horn, sold["hppot"], bought["hppot"], sold["gold"] + 1000,
                bought["gold"], 5 * pot, made["onyx"], made["plume"], made["cord"], bought["gold"], made["gold"], onyx["gold"]))


ECON_CASES = [
    dict(name="HL8 Floor 2 trade: sell a material, buy potions, craft arrows at Highrest", voc=3, level=45, stay=3,
         logins=[[(3, "say", "/rv econprep"), (2, "say", "hi"), (2, "npc", "trade"), (2, "npcsell", "12312 3"),
                  (2, "say", "/rv econstate"), (1, "npc", "bye"), (2, "say", "/rv goto Quartermaster Tavish"),
                  (2, "say", "hi"), (2, "npc", "trade"), (2, "buy", "236 5"), (2, "say", "/rv econstate"),
                  (1, "npc", "craft"), (2, "npc", "onyx arrows"), (2, "say", "/rv econstate"), (1, "npc", "bye"),
                  (1, "say", "/rv floorsreset")]],
         check=_check_econ),
]
REVIEW_CASES += ECON_CASES


# HL5: Highrest's people and the Herd Road through the real NPCs, objects, kills and bosses (dev_review.lua /rv hl*).
# A fresh character talks its way through all eight chapters, the errands to each kind of ground and the jobs, buys a
# Verdant Waycrystal, and greets every person in Highrest; the checks read the server's own record of what happened.
def _hl(npc, *words):
    """Stand by a Highrest person, greet them, say each word, say goodbye."""
    return [(2, "say", "/rv hlgoto " + npc), (1, "say", "hi")] + [(2, "npc", w) for w in words] + [(1, "npc", "bye")]


HL_STATE = (2, "say", "/rv hlstate")


def _hl_use(obj):
    return [(2, "say", "/rv hlspot " + obj), (2, "usefile", "{hlfile}"), HL_STATE]


HERD_ROAD = ([(3, "say", "/rv hlprep")]
             + _hl("Elder Odila", "quest", "yes") + _hl_use("board") + _hl("Innkeeper Morwen", "climb") + [HL_STATE]
             + _hl("Elder Odila", "report", "quest", "yes") + _hl_use("hearth")
             + _hl("Elder Odila", "report", "quest", "yes") + _hl("Ropemaker Iwan", "climb") + [HL_STATE]
             + [(2, "say", "/rv hlcarry coil pool"), (2, "usewithfile", "{hlfile}"), HL_STATE]
             + _hl("Elder Odila", "report", "quest", "yes")
             + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Herd Bull 2"), (3, "say", "/rv hlstate")]
             + _hl("Elder Odila", "report", "quest", "yes") + _hl_use("oathstone")
             + [(2, "say", "/rv loot Hill Cutthroat 2"), (3, "say", "/rv hlstate")]
             + _hl("Elder Odila", "report", "quest", "yes") + _hl_use("pack") + [(2, "say", "/rv hlkill"), HL_STATE]
             + _hl_use("pack") + _hl("Elder Odila", "report", "quest", "yes")
             + [(2, "say", "/rv hlboss Horn Brute"), (3, "say", "/rv hlstate")] + _hl("Elder Odila", "report", "quest", "yes")
             + [(2, "say", "/rv hlboss Crowned Aurochs"), (3, "say", "/rv hlstate")]
             + _hl("Elder Odila", "report", "perk", "field medic") + [HL_STATE])


def _check_herd(lines):
    rows = _rv(lines, "hlstate")
    last = rows[-1]
    chapters = ["hr%d" % i for i in range(1, 9)]
    done = all(str(last.get(c, "")).startswith("3:") for c in chapters)
    seen = {c: next((i for i, r in enumerate(rows) if str(r.get(c, "")).startswith("3:")), None) for c in chapters}
    in_order = all(seen[a] is not None and seen[b] is not None and seen[a] <= seen[b] for a, b in zip(chapters, chapters[1:]))
    good = done and in_order and last["perk"] == "field_medic" and last["walker"] == 1 and last["moot"] == 1 and last["records"] == 10
    return good, ("chapters %s; perk %s, Walker of the Herd Road %s, Keeper of the Moot %s, records kept %s of 10; "
                  "%d state lines" % (" ".join("%s=%s" % (c, last.get(c)) for c in chapters), last["perk"], last["walker"],
                                       last["moot"], last["records"], len(rows)))


HL_ERRANDS = ([(3, "say", "/rv hlprep"), (2, "say", "/rv hlgoto Runewright Tesk"), (1, "say", "hi"), (2, "npc", "trade"),
               (2, "buy", "11454 1"), (2, "npc", "bye")]   # (first, with an empty bag and 1,000 gold: 730 for the crystal)
              + _hl("Innkeeper Morwen", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Horned Grazer 15")]
              + _hl("Innkeeper Morwen", "report")
              + _hl("Armourer Brisa", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Hill Cutthroat 15")]
              + _hl("Armourer Brisa", "report")
              + _hl("Herdsman Cadoc", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Ridge Cat 10")]
              + _hl("Herdsman Cadoc", "report")
              + _hl("Winchmaster Bryce", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (3, "say", "/rv loot Stonehide Bull 12")]
              + _hl("Winchmaster Bryce", "report")
              + _hl("Runewright Tesk", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Mesa Wyrmling 8")]
              + _hl("Runewright Tesk", "report")
              + _hl("Woolfactor Petrin", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (6, "say", "/rv loot Horned Grazer 30")]
              + _hl("Woolfactor Petrin", "report")
              + _hl("Trader Gethin", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (6, "say", "/rv loot Dust Strider 30")]
              + _hl("Trader Gethin", "report")
              + _hl("Scout Lowen", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Herd Bull 3")]
              + _hl("Scout Lowen", "report")
              + _hl("Scout Lowen", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (5, "say", "/rv loot Ridge Cat 40"), (8, "say", "/rv hlstate")]   # (40 kills take 6 s)
              + _hl("Scout Lowen", "report", "quest", "yes") + [(2, "say", "/rv hlspot hearth"), (2, "say", "/rv loot Stonehide Bull 5")]
              + _hl("Scout Lowen", "report") + [HL_STATE])


def _check_errands(lines):
    last = _rv(lines, "hlstate")[-1]
    want = ["h2_downs", "h2_class_ran", "h2_ridge", "h2_canyon", "h2_roost", "q2_1", "q2_2", "q2_3", "q2_horn1", "q2_horn2"]
    good = all(last.get(k) == 3 for k in want) and last["crystal"] == 1
    return good, " ".join("%s=%s" % (k, last.get(k)) for k in want) + "; Verdant Waycrystals bought: %s" % last["crystal"]


# one thing bought from each Highrest shop that sells (Tesk's crystal is in the errands case, Rhosyn only buys: HL8),
# and 100 gold paid into Banker Hollis's bank
HL_SHOPS = [("Quartermaster Tavish", 266), ("Trader Gethin", 2920), ("Innkeeper Morwen", 3600), ("Smith Garrow", 3264),
            ("Armourer Brisa", 3355), ("Ropemaker Iwan", 3003), ("Shepherdess Nessa", 3607)]


def _check_shops(lines):
    c = _rv(lines, "hlcount")[-1]
    got = {n: c.get("c%d" % i, 0) for n, i in HL_SHOPS}
    good = all(v >= 1 for v in got.values()) and c["bank"] >= 100
    return good, "bought: " + ", ".join("%s %s" % (n, v) for n, v in got.items()) + "; bank %s" % c["bank"]


def _class_errand(voc, monster, n):
    return dict(name="HL5 Armourer Brisa's errand for class %d: %d %ss on its own ground" % (voc, n, monster), voc=voc, level=55,
                stay=3, logins=[[(3, "say", "/rv hlprep")] + _hl("Armourer Brisa", "quest", "yes")
                                + [(2, "say", "/rv hlspot hearth"), (4, "say", "/rv loot %s %d" % (monster, n))]
                                + _hl("Armourer Brisa", "report") + [HL_STATE]],
                check=lambda lines, key={1: "h2_class_arc", 2: "h2_class_mys", 4: "h2_class_van"}[voc]: (
                    _rv(lines, "hlstate")[-1].get(key) == 3, "%s=%s" % (key, _rv(lines, "hlstate")[-1].get(key))))


def _people():
    import highrest_people
    return [d["name"] for d in highrest_people.CAST.values()]


def _check_people(lines):
    said = {}
    for kv in _rv(lines, "hltalk"):
        said.setdefault(kv["npc"].replace("_", " "), set()).update([kv["word"]] if kv["handled"] == 1 else [])
    missing = [n for n in _people() if not {"climb", "highlands", "job"} <= said.get(n, set())]
    return not missing, ("%d of %d people answered 'climb', 'highlands' and 'job' themselves" % (len(_people()) - len(missing),
                                                                                              len(_people()))
                         + ("; silent: " + ", ".join(missing) if missing else ""))


def _check_bell_rest(r):
    return (r["hr4"] == "3:1" and r["rest"] == 1 and r["moot"] == 0,
            "hr4=%s, Bellringer of the Fallen %s, Keeper of the Moot %s" % (r["hr4"], r["rest"], r["moot"]))


HL5_CASES = [
    dict(name="HL5 the Herd Road from chapter 1 to the Floor 2 perk, on a fresh character", voc=3, level=58, stay=3,
         logins=[HERD_ROAD], check=_check_herd),
    dict(name="HL5 Highrest's errands (one to each kind of ground) and jobs, and a Verdant Waycrystal", voc=3, level=58,
         stay=3, delay=2, logins=[HL_ERRANDS], check=_check_errands),
    dict(name="HL5 the Herd Road's chapter 4, the other choice: the bell hung at the Fallen's Rest", voc=2, level=50, stay=3,
         delay=6, logins=[[(3, "say", "/rv hlprep"), (1, "say", "/rv hlskip 4"), (2, "say", "/rv hlspot hearth"),
                           (2, "say", "/rv loot Herd Bull 2"), (3, "say", "/rv hlspot marker"),
                           (2, "usefile", "{hlfile}"), HL_STATE] + _hl("Elder Odila", "report") + [HL_STATE]],
         check=lambda lines: _check_bell_rest(_rv(lines, "hlstate")[-1])),
    _class_errand(1, "Dust Strider", 30), _class_errand(2, "Blight Wasp", 20), _class_errand(4, "Ridge Cat", 12),
    dict(name="HL5 every Highrest shop sells, and the bank takes a deposit", voc=4, level=40, stay=3, delay=8,
         logins=[[(3, "say", "/rv hlprep")]
                 + [st for n, i in HL_SHOPS for st in [(2, "say", "/rv hlgoto " + n), (1, "say", "hi"), (2, "npc", "trade"),
                                                      (2, "buy", "%d 1" % i), (1, "npc", "bye")]]
                 + [(2, "say", "/rv hlgoto Banker Hollis"), (1, "say", "hi"), (2, "npc", "deposit 100"), (2, "npc", "yes"),
                    (1, "npc", "bye"), (2, "say", "/rv hlcount " + " ".join(str(i) for _n, i in HL_SHOPS))]],
         check=_check_shops),
    dict(name="HL5 every person in Highrest answers in their own voice", voc=1, level=40, stay=3, delay=4,
         logins=[[(3, "say", "/rv hlprep")] + [st for n in _people() for st in _hl(n, "climb", "highlands", "job")]],
         check=_check_people),
    # the test database is shared by every case: Floor 2 stays open until all of them are done, then is sealed again
    dict(name="HL5 clean-up: Floor 2 sealed again on the test copy", voc=1, level=40, stay=2, delay=480,
         logins=[[(2, "say", "/rv floorsreset")]], check=lambda lines: (True, "done")),
]
REVIEW_CASES += HL5_CASES


# HL6: Floor 2's twelve secrets found by real characters (scripts/spirebound/dev_hl6.lua). Each case sets the scene a
# few steps from the place; then the client walks there and does the thing (digs, ropes, touches, follows, steps off,
# strikes, crawls, buys, waits, holds a torch, lifts, prises) and the find must be recorded by the game's own path.
def _hl6(n, extra=None, why=""):
    def check(lines):
        prep, found = _rv(lines, "hlsixprep")[0], _rv(lines, "hlsixfound")
        last = found[-1]
        ok = prep["found"] == 0 and last["found"] == 1 and (extra(found) if extra else True)
        return ok, "f2s%d: found %d -> %d; ends at %d,%d,%d, health %d/%d, %d monsters near%s; walks %s" % (
            n, prep["found"], last["found"], last["x"], last["y"], last["z"], last["hp"], last["maxhp"], last["monsters"],
            why, ",".join(str(w["steps"]) for w in _rv(lines, "hlsixwalk")))
    return check


_W, _U = "{sparfile}.w", "{sparfile}.u"


def _walk(point, onto=False, pace=0.6):
    return [(1, "say", "/hl6 %s %s %s" % ("onto" if onto else "walk", point, _W)), (1, "walkfile", "%s %s" % (_W, pace))]


def _use(point, gap=1):
    return [(1, "say", "/hl6 use %s %s" % (point, _U)), (gap, "usefile", _U)]


def _usewith(point):
    return [(1, "say", "/hl6 open x %s" % _U), (1, "usefile", _U),
            (1, "say", "/hl6 usewith %s %s" % (point, _U)), (1, "usewithfile", _U)]


def _prep(n):
    return [(3, "say", "/hl6 prep %d x" % n)]


def _found(n, wait=2):
    return [(wait, "say", "/hl6 found %d" % n)]


HL6_CASES = [
    dict(name="HL6 1 Dry Cistern: dig the cracked flagstone, climb down", voc=4, level=60, stay=3,
         logins=[_prep(1) + _walk("secret_1") + _usewith("secret_1") + _found(1)],
         check=_hl6(1, lambda f: f[-1]["z"] == 8, " (want level 8)")),
    dict(name="HL6 2 Strider Nest: a rope on the pegs, the nest wakes, climb back down", voc=4, level=60, stay=3,
         logins=[_prep(2) + _walk("nest_foot", onto=True) + _usewith("secret_2") + _found(2) + _use("nest_rope") + _found(2)],
         check=_hl6(2, lambda f: f[0]["z"] == 6 and f[0]["monsters"] >= 3 and f[-1]["z"] == 7, " (want up on 6 with the nest awake, then back on 7)")),
    dict(name="HL6 3 Kneeling Stones: the five worn stones in order", voc=4, level=60, stay=3,
         logins=[_prep(3) + sum((_walk("kneel_%d" % k) + _use("kneel_%d" % k) for k in range(1, 6)), []) + _found(3)],
         check=_hl6(3)),
    dict(name="HL6 4 Lost Lamb: walk beside it to its herd's bones", voc=4, level=60, stay=3,
         logins=[_prep(4) + [(4, "say", "/hl6 walk lamb_dell " + _W), (1, "walkfile", _W + " 1.3")] + _found(4, 6)],
         check=_hl6(4)),
    dict(name="HL6 5 Rotten Lip: step out past the warning, fall into the pool", voc=4, level=60, stay=3,
         logins=[_prep(5) + _walk("secret_5", onto=True) + _found(5)],
         check=_hl6(5, lambda f: f[-1]["z"] == 7 and f[-1]["hp"] < f[-1]["maxhp"], " (want down on 7 and hurt)")),
    dict(name="HL6 6 Bone Chime: strike it three times, the listener comes", voc=4, level=60, stay=3,
         logins=[_prep(6) + _walk("secret_6") + _use("secret_6") + _use("secret_6") + _use("secret_6") + _found(6, 5)],
         check=_hl6(6, lambda f: f[-1]["monsters"] >= 1, " (want the listener)")),
    dict(name="HL6 7 Hollow Bull: crawl in through the bone pile, the wasps wake", voc=4, level=60, stay=3,
         logins=[_prep(7) + _walk("bull_outside", onto=True) + _use("secret_7") + _found(7)],
         check=_hl6(7, lambda f: f[-1]["monsters"] >= 2, " (want the wasps)")),
    dict(name="HL6 8 Barn Pedlar: buy a torch behind the barn", voc=4, level=60, stay=3,
         logins=[_prep(8) + _walk("pedlar") + [(2, "say", "hi"), (2, "npc", "trade"), (2, "buy", "2920 1")] + _found(8)],
         check=_hl6(8)),
    dict(name="HL6 9 Blazed Firs: follow the blazes, wait at the last", voc=4, level=60, stay=3,
         logins=[_prep(9) + sum((_walk("blaze_%d" % k) + _use("blaze_%d" % k) for k in range(1, 6)), []) + _found(9, 11)],
         check=_hl6(9)),
    dict(name="HL6 10 Herd Pictures: down beside the falls, a torch to the wall", voc=4, level=60, stay=3,
         logins=[_prep(10) + _walk("grotto_stair", onto=True) + _walk("secret_10") + _use("secret_10") + _found(10)],
         check=_hl6(10, lambda f: f[-1]["z"] == 8, " (want level 8)")),
    dict(name="HL6 11 Fallen Colours: lift the fallen tent", voc=4, level=60, stay=3,
         logins=[_prep(11) + _walk("secret_11") + _use("secret_11") + _found(11)],
         check=_hl6(11)),
    dict(name="HL6 12 Creaking Plank: count the planks, prise up the third", voc=4, level=60, stay=3,
         logins=[_prep(12) + _walk("secret_12", onto=True) + [(1, "walk", "e")] + _use("secret_12") + _found(12)],
         check=_hl6(12)),
    # last: close the floors again (Floor 2 was opened for the cases; the test database is shared)
    dict(name="HL6 last: the floors closed again", voc=4, level=60, stay=2, delay=150,
         logins=[[(3, "say", "/hl6 reset x")]],
         check=lambda lines: (_rv(lines, "hlsixreset")[0]["floortwo"] == 0, "Floor 2 open: %d" % _rv(lines, "hlsixreset")[0]["floortwo"])),
]
REVIEW_CASES += HL6_CASES


# HL10: Floor 2's mounts on real characters (scripts/spirebound/dev_mounts.lua, lib/spirebound/mounts.lua). A fresh
# character plays The First Saddle from Stablehand Wyn to riding out (the halter from Ropemaker Iwan, three calm oat-cake
# offerings a minute apart at the week's herd, the pony led home and spooked on the way, the saddle, the mount key);
# another checks every riding rule (design section 9), and a second character on its account finds the mount there.
def _m(lines, what):
    return _rv(lines, what)


def _hl10_quest(lines):
    st = _m(lines, "hl10state")
    prep = _m(lines, "hl10prep")[0]
    stages = [r["stage"] for r in st]
    offers = list(dict.fromkeys(r["offers"] for r in st if r["stage"] in ("herd", "lead")))
    after = [r for r in st if r["stage"] == "lead"]
    spook, calm = (after[1], after[2]) if len(after) >= 3 else ({"ledspeed": -1}, {"ledspeed": -1})
    end = st[-1]
    rode = [r for r in st if r["riding"] == 1 and r["settled"] == 1]
    stalls = _m(lines, "hl10stalls")[-1]
    good = (prep["open"] == 1 and "halter" in stages and "herd" in stages and "lead" in stages and end["stage"] == "done"
            and offers[:4] == [0, 1, 2, 3] and spook["ledspeed"] <= 5 and calm["ledspeed"] > 50
            and end["has1"] + end["owned"] >= 2 and end["title"] == 1 and bool(rode) and rode[-1]["bonus"] == 10
            and rode[-1]["speed"] == rode[-1]["base"] + 10 and stalls["stalls"] >= 1 and stalls["riding"] == 0)
    return good, ("stages %s; offers seen %s; spooked pony speed %s, calm %s; end: stage %s, mounts owned %s, has the dun "
                  "%s, title %s; riding %s (speed %s on base %s, bonus %s); stable doors %s, signs %s; in the stable: %s of "
                  "your mounts in the stalls, riding %s"
                  % ("->".join(dict.fromkeys(stages)), offers, spook["ledspeed"], calm["ledspeed"], end["stage"], end["owned"],
                     end["has1"], end["title"], rode[-1]["riding"] if rode else 0, rode[-1]["speed"] if rode else "-",
                     rode[-1]["base"] if rode else "-", rode[-1]["bonus"] if rode else "-", prep["doors"], prep["signs"],
                     stalls["stalls"], stalls["riding"]))


def _hl10_rules(lines):
    tagged = [(k, kv) for k, kv in lines if k.startswith("hl10")]
    marks = [kv for k, kv in tagged if k == "hl10state"]
    # the script logs a state after each step, in this order:
    names = ["mounted", "hit", "refused", "remounted", "attacked", "under", "town", "lab", "boss_town", "boss"] + \
        ["speed_%d" % i for i in range(1, 8)]
    got = dict(zip(names, marks))
    calf = _m(lines, "hl10calf")[-1]
    trail = _m(lines, "hl10trail")[-1]
    scan = _m(lines, "hl10scan")[-1]
    sl = _m(lines, "hl10speedlevel")[-1]
    speeds = [got["speed_%d" % i]["speed"] - got["speed_%d" % i]["base"] for i in range(1, 8) if "speed_%d" % i in got]
    checks = {
        "riding gives +10 once settled": got["mounted"]["riding"] == 1 and got["mounted"]["speed"] == got["mounted"]["base"] + 10,
        "a hit puts you on foot": got["hit"]["riding"] == 0 and got["hit"]["speed"] == got["hit"]["base"],
        "no mounting within 10 s of a blow": got["refused"]["riding"] == 0 and got["refused"]["lock"] > 0,
        "on again after 10 s": got["remounted"]["riding"] == 1,
        "attacking puts you on foot": got["attacked"]["riding"] == 0,
        "no riding underground": got["under"]["riding"] == 0 and got["under"]["z"] == 8,
        "riding in town": got["town"]["riding"] == 1,
        "off in the labyrinth": got["lab"]["riding"] == 0,
        "off in a boss hall": got["boss"]["riding"] == 0 and got["boss_town"]["riding"] == 1,
        "every mount the same speed": len(speeds) == 7 and set(speeds) == {10},
        "trail meal and mount: the larger counts": trail["bonus"] == max(0, 10 - trail["trail"]) and trail["speed"] == trail["base"] + max(10, trail["trail"]),
        "labyrinths covered": scan["lab1walk"] > 50 and scan["lab2walk"] > 50 and scan["lab1open"] == 0 and scan["lab2open"] == 0,
        "a level is 1 speed (riding = 10 levels)": sl["base2"] - sl["base"] == 1 and sl["level2"] == sl["level"] + 1,
        "calf: a miss waits, the limit gives it, owners never roll, the longest wait wins": calf["miss"] == "none" and calf["waited"] == 1
            and calf["pity"] != "none" and calf["again"] == "none" and calf["share"] == "B" and calf["has7"] == 1,
    }
    bad = [k for k, v in checks.items() if not v]
    return not bad, ("%d of %d rules hold%s; speeds over base per mount %s; labyrinth tiles walkable/rideable %s/%s and "
                     "%s/%s; trail %s -> bonus %s" % (len(checks) - len(bad), len(checks), ("; FAILED: " + ", ".join(bad)) if bad else "",
                                                       speeds, scan["lab1walk"], scan["lab1open"], scan["lab2walk"], scan["lab2open"],
                                                       trail["trail"], trail["bonus"]))


def _hl10_alt(lines):
    st = _m(lines, "hl10state")
    first, last = st[0], st[-1]
    good = first["has1"] == 1 and first["owned"] >= 1 and last["riding"] == 1 and last["speed"] == last["base"] + 10
    return good, "second character of the account: has the dun pony %s (account owns %s), rides %s at speed %s on base %s" % (
        first["has1"], first["owned"], last["riding"], last["speed"], last["base"])


_S = (1, "say", "/hl10 state")
_CAKE = [(2, "say", "/hl10 goto meadow"), (1, "say", "/hl10 cake {sparfile}"), (2, "say", "/hl10 state")]
FIRST_SADDLE = ([(3, "say", "/hl10 prep"), (2, "say", "/hl10 goto wyn"), (1, "say", "hi"), (2, "npc", "first saddle"),
                 (2, "npc", "yes"), (1, "npc", "bye"), _S,
                 (2, "say", "/hl10 goto iwan"), (1, "say", "hi"), (2, "npc", "trade"), (2, "buy", "3003 1"), (2, "npc", "halter"),
                 (2, "npc", "yes"), (1, "npc", "bye"), _S]
                + _CAKE + [(50, "say", "/hl10 state")] + _CAKE + [(50, "say", "/hl10 state")] + _CAKE
                + [(2, "say", "/hl10 prowl"), (3, "say", "/hl10 state"), (1, "say", "/hl10 calm"), (3, "say", "/hl10 state"),
                   (2, "say", "/hl10 goto nearhome"),
                   (1, "say", "/hl10 walkwyn {sparfile}"), (1, "walkfile", "{sparfile} 0.7"), (4, "say", "/hl10 state"),
                   (1, "say", "hi"), (2, "npc", "saddle"), (1, "npc", "bye"), _S,
                   (3, "say", "/hl10 ride"), (4, "say", "/hl10 state"), (1, "walk", "s"), (1, "walk", "s"), (2, "say", "/hl10 state"),
                   (1, "say", "/hl10 goto stable"), (3, "say", "/hl10 stalls")])

_ON, _OFF = (3, "say", "/hl10 ride"), (1, "mount", "0")   # on: the mount shown (the game's mount path); off: the mount key        # (the engine refuses the mount key within 3 s of the last press)
RIDING_RULES = ([(3, "say", "/hl10 prep"), (1, "say", "/hl10 grant all"),
                 (1, "say", "/hl10 goto town"),
                 _ON, (4, "say", "/hl10 state"),                                                         # mounted
                 (1, "say", "/hl10 hitme"), (1, "say", "/hl10 state"),                                   # hit
                 _ON, (2, "say", "/hl10 state"),                                                         # refused
                 (11, "say", "/hl10 ride"), (4, "say", "/hl10 state"),                                          # remounted
                 (1, "say", "/hl10 roe {sparfile}"), (1, "attackfile", "{sparfile}"), (2, "say", "/hl10 state"),   # attacked
                 (1, "attack", "0"), (12, "say", "/hl10 goto under"), _ON, (2, "say", "/hl10 state"),   # under
                 (1, "say", "/hl10 goto town"), _ON, (4, "say", "/hl10 state"),                          # town
                 (1, "say", "/hl10 goto lab1"), (3, "say", "/hl10 state"),                               # lab
                 (1, "say", "/hl10 goto town"), (11, "say", "/hl10 calm"), _ON, (4, "say", "/hl10 state"),                          # boss_town
                 (1, "say", "/hl10 goto boss"), (3, "say", "/hl10 state"),                               # boss
                 (1, "say", "/hl10 goto town"), (11, "say", "/hl10 calm")]
                + [st for key in ("fell_pony_dun", "fell_pony_grulla", "fell_pony_red", "grazer_yearling", "hornwater_steer",
                                  "chime_hart", "crowned_calf")
                   for st in [(3, "say", "/hl10 ride " + key), (4, "say", "/hl10 state"), _OFF]]           # speed_1..7
                + [_ON, (4, "say", "/hl10 trail"), (3, "say", "/hl10 calf"), (1, "say", "/hl10 scan"), (1, "say", "/hl10 speedlevel")])

HL10_CASES = [
    dict(name="HL10 The First Saddle on a fresh character, from Wyn to riding out", voc=3, level=40, stay=3,
         logins=[FIRST_SADDLE], check=_hl10_quest),
    dict(name="HL10 the riding rules (design 9)", voc=4, level=50, stay=3, delay=4, logins=[RIDING_RULES], check=_hl10_rules),
    dict(name="HL10 a second character on the same account has the mount", voc=1, level=45, stay=3, delay=150,
         same_account="HL10 the riding rules (design 9)",
         logins=[[(3, "say", "/hl10 state"), (1, "say", "/hl10 goto town"), _ON,
                  (4, "say", "/hl10 state")]], check=_hl10_alt),
    dict(name="HL10 clean-up: Floor 2 sealed again on the test copy", voc=1, level=40, stay=2, delay=330,
         logins=[[(2, "say", "/rv floorsreset")]], check=lambda lines: (True, "done")),
]
REVIEW_CASES += HL10_CASES


# ---------------------------------------------------------------- SH1: the Spire Shop's catalogue and tokens (design
# docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md). Real characters through real packets: !shop buy,
# !shop gift, !shop return, the trade window, using a token, !dice. /sh1 (scripts/spirebound/dev_shop.lua) only sets up
# and reads. One of each kind is bought with test coins (houses are bought through the same command in the HL11 cases).
def _sh(lines, what):
    return [kv for w, kv in lines if w == "sh1" + what]


SH1_BUYS = ["outfit_gilded_duelist", "mount_emberstag", "tack_parade", "aura_snow", "trail_sparks", "finisher_glass",
            "namecolour_amber", "rod_glowing", "piece_study_globe", "set_hearthside", "mannequin", "staff_doorkeeper",
            "service_new_face", "memorial_epitaph", "mastery_respec", "starter_set", "fa_bundle",
            "supporter_patron"]   # the last is refused: given, never sold
SH1_SPENT = 1000 + 800 + 1500 + 2500 + 600 + 600 + 400 + 600 + 300 + 400 + 150 + 600 + 150 + 500 + 200 + 200 + 500 + 300 + 3240


def _check_sh1_buyer(lines):
    tok, st, owns = _sh(lines, "token"), _sh(lines, "state"), _sh(lines, "owns")[0]
    want = 100000 - SH1_SPENT
    good = (tok[0]["held"] == 0 and st[0]["coins"] == want and st[0]["tokens"] == 11 and st[0]["pieces"] == 9
            and st[0]["credits"] == 3 and st[0]["respec"] == 1 and st[1]["coins"] == want + 600 and st[1]["tokens"] == 10
            and tok[1]["held"] == 1 and tok[1]["state"] == "sealed" and tok[2]["held"] == 1 and tok[2]["state"] == "sealed"
            and owns["owns"] == 1 and st[2]["tokens"] == 9 and st[2]["owned"] == 1
            and st[3]["banner"] == 1 and st[3]["coins"] == want + 600 - 800 and st[3]["credits"] == 4)
    return (good, "after the trade the giver holds %s raven tokens; after one of each kind: coins %s (want %s), tokens %s (11), "
            "house pieces %s (9), credits %s (3), respec scrolls %s; returned aura: coins %s (+600), tokens %s; trail aged 73 h "
            "and returned: still held %s, %s; the Fortune Hall refused the finisher token: held %s, %s; opened the outfit: owns %s, "
            "tokens %s, looks %s; next login the guild banner: guild has %s, coins %s, credits %s"
            % (tok[0]["held"], st[0]["coins"], want, st[0]["tokens"], st[0]["pieces"], st[0]["credits"], st[0]["respec"],
               st[1]["coins"], st[1]["tokens"], tok[1]["held"], tok[1]["state"], tok[2]["held"], tok[2]["state"], owns["owns"],
               st[2]["tokens"], st[2]["owned"], st[3]["banner"], st[3]["coins"], st[3]["credits"]))


def _check_sh1_taker(lines):
    tok, owns = _sh(lines, "token"), _sh(lines, "owns")[0]
    good = (tok[0]["held"] == 1 and tok[0]["holder"] == "me" and owns["owns"] == 1 and tok[1]["held"] == 1
            and tok[1]["gift"] == 1 and tok[1]["state"] == "sealed")
    return (good, "took the raven wings token in the trade window: held %s, holder %s; opened it: owns %s; the gift: held %s, "
            "a gift %s, %s after its own !shop return was refused" % (tok[0]["held"], tok[0]["holder"], owns["owns"],
                                                                     tok[1]["held"], tok[1]["gift"], tok[1]["state"]))


def _check_sh1_heir(lines):
    st, owns, tok = _sh(lines, "state")[0], _sh(lines, "owns")[0], _sh(lines, "token")[0]
    good = st["season"] == 2 and st["pieces"] == 9 and st["tokens"] == 9 and owns["owns"] == 1 and tok["held"] == 1 and tok["state"] == "sealed"
    return (good, "season %s, the first character on the account: house pieces back %s (9), unopened tokens back %s (9), "
            "the opened outfit still owned %s, the Emberstag token %s %s" % (st["season"], st["pieces"], st["tokens"],
                                                                         owns["owns"], tok["held"], tok["state"]))


SH1_CASES = [
    dict(name="SH1 the buyer: one of each kind, a token traded, one returned, one refused, the Fortune Hall refuses one",
         voc=4, level=30, stay=3, delay=0, partner="SH1 the taker: a traded token opened, a gift arrives",
         logins=[[(3, "say", "/sh1 reset"), (1, "say", "/sh1 coins 100000"), (1, "say", "/sh1 guild"),
                  (1, "say", "!shop buy wings_raven"), (1, "say", "/sh1 pack wings_raven"), (1, "use", "65535 3 0 2854 0"), (1, "say", "/sh1 meet {partner}"),
                  (1, "trade", "65535 64 0 6498 0 {partner_id}"), (4, "accept", ""), (3, "say", "/sh1 token wings_raven"),
                  (1, "say", "!shop gift aura_gold_motes {partner}, Happy climbing")]
                 + [(1, "say", "!shop buy " + b) for b in SH1_BUYS]
                 + [(1, "say", "/sh1 state"), (1, "say", "!shop return aura_snow"), (1, "say", "/sh1 state"),
                    (1, "say", "/sh1 age trail_sparks 73"), (1, "say", "!shop return trail_sparks"), (1, "say", "/sh1 token trail_sparks"),
                    (1, "say", "/sh1 hall"), (1, "say", "!dice spire token high"),
                    (1, "say", "/sh1 token finisher_glass"), (1, "say", "/sh1 pack outfit_gilded_duelist"),
                    (1, "use", "65535 64 0 6498 0"), (2, "say", "/sh1 owns outfit_gilded_duelist"), (1, "say", "/sh1 state")],
                 [(3, "say", "!shop buy guild_banner"), (1, "say", "/sh1 state"), (1, "say", "/sh1 seasonnext")]],
         check=_check_sh1_buyer),
    dict(name="SH1 the taker: a traded token opened, a gift arrives", voc=4, level=30, stay=4, delay=0,
         partner="SH1 the buyer: one of each kind, a token traded, one returned, one refused, the Fortune Hall refuses one",
         logins=[[(3, "say", "/sh1 reset"), (1, "say", "/sh1 offer"), (8, "trade", "65535 1 0 3355 0 {partner_id}"),
                  (3, "accept", ""), (3, "say", "/sh1 token wings_raven"), (1, "say", "/sh1 pack wings_raven"), (1, "use", "65535 3 0 2854 0"),
                  (1, "use", "65535 64 0 6498 0"), (2, "say", "/sh1 owns wings_raven"), (1, "say", "!shop return aura_gold_motes"),
                  (1, "say", "/sh1 token aura_gold_motes")]],
         check=_check_sh1_taker),
    dict(name="SH1 a new season: the account's next character gets the house pieces and tokens back, keeps the opened look",
         voc=4, level=30, stay=2, delay=120, same_account="SH1 the buyer: one of each kind, a token traded, one returned, one refused, the Fortune Hall refuses one",
         logins=[[(5, "say", "/sh1 state"), (1, "say", "/sh1 owns outfit_gilded_duelist"), (1, "say", "/sh1 token mount_emberstag"),
                  (1, "say", "/sh1 reset")]],
         check=_check_sh1_heir),
]
REVIEW_CASES += SH1_CASES


# ---------------------------------------------------------------- SH3: Spire Shop services and house staff. Real
# characters through real packets: !shop buy, !service, !staff, talking to each staff member (and asking each for a
# bank, a depot and a trade), a visitor greeted and written in the guest book. /sh1 only sets up and reads.
SH3_BUYS = ["service_change_sex", "service_new_face", "service_character_slot", "service_depot_chest", "service_guild_name",
            "service_house_move", "service_name_change", "staff_cook", "staff_doorkeeper", "staff_bard", "staff_gardener",
            "staff_livery", "staff_outfit_bard"]
SH3_RENAMED = "Odessa Thorne"


def _sh3_db(query):
    try:
        return sql(env(), config_value("mysqlDatabase"), query)
    except (Exception, SystemExit) as err:  # noqa: BLE001  (reported in the case's line)
        return "error: %s" % err


def _check_sh3_owner(lines):
    st, looks, ex, mp = _sh(lines, "state")[0], _sh(lines, "look"), _sh(lines, "extras"), _sh(lines, "movepair")[0]
    houses, staff, kit = _sh(lines, "house"), _sh(lines, "staff"), _sh(lines, "kitchen")[0]
    dish, flowers, banks, refusals = _sh(lines, "dish")[0], _sh(lines, "flowers")[0], _sh(lines, "bank"), _sh(lines, "refusals")[0]
    book, guild = _sh(lines, "book")[0], _sh(lines, "guildname")[0]
    renamed = _sh3_db("SELECT COUNT(*) FROM players WHERE name = '%s';" % SH3_RENAMED).strip()
    held = _sh3_db("SELECT COUNT(*) FROM spirebound_name_holds WHERE new_name = '%s' AND `until` > UNIX_TIMESTAMP();" % SH3_RENAMED).strip()
    good = (st["credits"] == 13 and looks[0]["sex"] != looks[1]["sex"] and looks[0]["look"] != looks[1]["look"]
            and looks[2]["face"] == 1 and ex[0]["slots"] == 1 and ex[0]["limit"] == 11 and ex[1]["chests"] == 1
            and ex[1]["indepot"] == 1 and mp["a"] > 0 and houses[0]["mine"] == 0 and houses[0]["ropes"] == 0
            and houses[1]["mine"] == 1 and houses[1]["ropes"] == 1 and staff[0]["records"] == 4 and staff[0]["live"] == 4
            and staff[0]["credits"] == 0 and staff[1]["records"] == 4 and staff[1]["credits"] == 0
            and staff[2]["bardoutfit"] == 1 and staff[2]["livery"] == 1 and kit["fire"] == 1
            and dish["ingredients"] == kit["ingredients"] - dish["recipe"]
            and flowers["red"] == 2 and flowers["white"] == 0 and banks[0]["bank"] == banks[1]["bank"] == 5000
            and banks[0]["money"] == banks[1]["money"] and refusals["n"] >= 16 and book["n"] >= 1
            and guild["name"] == "Order_of_the_Lantern" and renamed == "1" and held == "1")
    return (good, "credits after buying %s (13); sex %s -> %s, look %s -> %s; face %s; extra slots %s (limit %s); chests %s, in the "
            "depot %s; moved from house %s (now mine %s, ropes %s) to %s (mine %s, ropes %s); staff placed %s, standing %s, "
            "credits left %s; the cook moved: %s records, credits %s; Bard's outfit %s, livery %s; the cook cooked (ingredients %s -> %s, "
            "dishes %s -> %s, a burnt one is still cooked); "
            "beds red %s white %s; bank %s -> %s, money %s -> %s; refusals of bank/depot/trade %s; guest book %s (%s); guild %s; "
            "renamed in the database %s, old name held %s"
            % (st["credits"], looks[0]["sex"], looks[1]["sex"], looks[0]["look"], looks[1]["look"], looks[2]["face"], ex[0]["slots"],
               ex[0]["limit"], ex[1]["chests"], ex[1]["indepot"], houses[0]["id"], houses[0]["mine"], houses[0]["ropes"], houses[1]["id"],
               houses[1]["mine"], houses[1]["ropes"], staff[0]["records"], staff[0]["live"], staff[0]["credits"], staff[1]["records"],
               staff[1]["credits"], staff[2]["bardoutfit"], staff[2]["livery"], kit["ingredients"], dish["ingredients"], kit["have"],
               dish["have"], flowers["red"],
               flowers["white"], banks[0]["bank"], banks[1]["bank"], banks[0]["money"], banks[1]["money"], refusals["n"], book["n"],
               book["names"], guild["name"], renamed, held))


def _check_sh3_visitor(lines):
    banks, refusals = _sh(lines, "bank"), _sh(lines, "refusals")[0]
    good = banks[0]["bank"] == banks[1]["bank"] == 5000 and banks[0]["money"] == banks[1]["money"] and refusals["n"] >= 8
    return (good, "a visitor asked every staff member for a bank, a deposit, a trade and a depot: bank %s -> %s, money %s -> %s, "
            "refused %s times" % (banks[0]["bank"], banks[1]["bank"], banks[0]["money"], banks[1]["money"], refusals["n"]))


_ASK = [(1, "npc", "trade"), (1, "npc", "deposit 1000"), (1, "npc", "balance"), (1, "npc", "depot")]


def _talk(kind, extra=()):
    """face one staff member (only the NPC you face answers hi), greet, ask for a bank, a deposit, a balance and a depot,
    then the member's own work, then goodbye"""
    return [(1, "say", "/sh1 faceto " + kind), (1, "say", "hi")] + _ASK + list(extra) + [(1, "npc", "bye")]
SH3_CASES = [
    dict(name="SH3 the owner: every service and staff member bought and used", voc=4, level=30, stay=3, delay=0,
         partner="SH3 a visitor: greeted, written in the guest book, refused a bank, a depot and a trade",
         logins=[[(0.5, "say", "/sh1 temple"), (2, "say", "/sh1 reset"), (1, "say", "/sh1 coins 100000"), (1, "say", "/sh1 guild")],
                 [(3, "say", "/sh1 gold 5000")]
                 + [(1, "say", "!shop buy " + b) for b in SH3_BUYS]
                 + [(1, "say", "/sh1 state"), (1, "say", "/sh1 look"), (1, "say", "!service sex"), (1, "say", "/sh1 look"),
                    (1, "say", "!service face 1"), (1, "say", "/sh1 look"), (1, "say", "!service slot"), (1, "say", "/sh1 extras"),
                    (1, "say", "!service chest"), (1, "say", "/sh1 extras"), (1, "say", "/sh1 movepair {hlfile}"),
                    (1, "rawfile", "{hlfile}"), (2, "say", "/sh1 house a"), (1, "say", "/sh1 house b"),
                    (1, "say", "/sh1 inside"), (1, "say", "!staff place cook"), (1, "say", "!staff place doorkeeper"),
                    (1, "say", "!staff place bard"), (1, "say", "!staff place gardener"), (1, "say", "/sh1 invite {partner}"), (1, "say", "/sh1 staff"),
                    (1, "say", "!staff place cook"), (1, "say", "/sh1 staff"), (1, "say", "!staff outfit bard"),
                    (1, "say", "!staff livery"), (1, "say", "/sh1 staff"), (1, "say", "/sh1 bank"), (1, "say", "/sh1 faceto cook"), (1, "say", "/sh1 kitchen {hlfile}"),
                    ] + _talk("cook", [(1, "rawfile", "{hlfile}")]) + _talk("doorkeeper", [(1, "npc", "book")])
                 + _talk("bard", [(1, "npc", "tune 2")]) + _talk("gardener", [(1, "npc", "red")])
                 + [(1, "say", "/sh1 dish"),
                    (1, "say", "/sh1 flowers"), (1, "say", "/sh1 bank"), (25, "say", "/sh1 refusals"), (1, "say", "/sh1 book"),
                    (1, "say", "!service guildname Order of the Lantern"), (1, "say", "/sh1 guildname"),
                    (1, "say", "!service name " + SH3_RENAMED)]],
         check=_check_sh3_owner),
    dict(name="SH3 a visitor: greeted, written in the guest book, refused a bank, a depot and a trade", voc=4, level=30, stay=3,
         delay=75, charname="Shop Visitor", partner="SH3 the owner: every service and staff member bought and used",
         logins=[[(1, "say", "/sh1 temple"), (1, "say", "/sh1 gold 5000"), (1, "say", "/sh1 bank"), (1, "say", "/sh1 meet {partner}")]
                 + _talk("doorkeeper", [(1, "npc", "withdraw 100"), (1, "npc", "sell")]) + _talk("bard")
                 + [(2, "say", "/sh1 bank"), (60, "say", "/sh1 refusals")]],
         check=_check_sh3_visitor),
]
REVIEW_CASES += SH3_CASES


# ---------------------------------------------------------------- SH6 (server half): a Memorial place dressed and shown
# in the game and on the website, a guild banner with an emblem pack, supporter rewards and titles from coins bought.
def _sh6_site():
    """the website's snapshot of the test database (the live site is built from the same function)"""
    import site_snapshot
    e, db = env(), config_value("mysqlDatabase")
    return site_snapshot.snapshot(lambda q: [line.split("\t") for line in sql(e, db, q + ";").splitlines() if line])


def _check_sh6(lines):
    mem, ban, pur = _sh(lines, "memorial"), _sh(lines, "banner"), _sh(lines, "purchase")
    try:
        snap = _sh6_site()
    except (Exception, SystemExit) as err:  # noqa: BLE001
        snap = {"memorial": [], "characters": [], "error": str(err)}
    me = next((m for m in snap.get("memorial", []) if m.get("stone")), {})
    titled = [c["name"] for c in snap.get("characters", []) if "Patron" in c.get("titles", [])]
    good = (mem[0]["credits"] == 1 and mem[1]["stone"] == 1 and mem[1]["epitaph"] == 1 and mem[1]["candles"] == 1
            and mem[1]["statue"] == 1 and me.get("stone") == "black marble" and "Climbed higher" in me.get("epitaph", "")
            and ban[0]["emblem"] == "none" and ban[1]["emblem"] == "wolf" and ban[1]["packs"] == 1
            and pur[0]["given"] == 1 and pur[0]["patron"] == 1 and pur[0]["mine"] == 1 and pur[0]["loyal"] == "Supporter"
            and pur[1]["given"] == 1 and pur[1]["mantle"] == 1 and len(titled) >= 1)
    return (good, "a rude epitaph refused (epitaph credits left %s); the Memorial line: stone %s, epitaph %s, candles %s, statue %s; "
            "the website's Memorial: %s; banner before the emblem pack %s, after %s (packs %s); 2,500 coins: rewards %s, Patron on "
            "the account %s and the character %s, loyalty %s; 10,000: rewards %s, Mantle %s; website characters titled Patron: %s %s"
            % (mem[0]["credits"], mem[1]["stone"], mem[1]["epitaph"], mem[1]["candles"], mem[1]["statue"], me or "none",
               ban[0]["emblem"], ban[1]["emblem"], ban[1]["packs"], pur[0]["given"], pur[0]["patron"], pur[0]["mine"], pur[0]["loyal"],
               pur[1]["given"], pur[1]["mantle"], titled, snap.get("error", "")))


SH6_CASES = [
    dict(name="SH6 a Memorial place dressed, a guild banner, supporter rewards", voc=4, level=30, stay=3, delay=0,
         logins=[[(0.5, "say", "/sh1 temple"), (2, "say", "/sh1 reset"), (1, "say", "/sh1 coins 100000"), (1, "say", "/sh1 guild")],
                 [(3, "say", "!shop buy grave_marble"), (1, "say", "!shop buy memorial_epitaph"), (1, "say", "!shop buy memorial_candles"),
                  (1, "say", "!shop buy memorial_statue"), (1, "say", "!gravestone epitaph what a shithead"), (1, "say", "/sh1 memorial"),
                  (1, "say", "!gravestone stone marble"), (1, "say", "!gravestone epitaph Climbed higher than most."),
                  (1, "say", "!gravestone candles"), (1, "say", "!gravestone statue"), (1, "say", "/sh1 retire"),
                  (1, "say", "/sh1 memorial"), (1, "say", "!shop buy guild_banner"), (1, "say", "!guildbanner azure gilt wolf"),
                  (1, "say", "/sh1 banner"), (1, "say", "!shop buy guild_emblems"), (1, "say", "!guildbanner azure gilt wolf"),
                  (1, "say", "/sh1 banner"), (1, "say", "/sh1 purchase 2500"), (1, "say", "/sh1 purchase 7500")]],
         check=_check_sh6),
]
REVIEW_CASES += SH6_CASES


# ---------------------------------------------------------------- SH2: the shop window's server side through the real
# packets a client's window sends (open, a category, try on, walk out of town, buy). The window itself is driven in the
# real client by tools/autopilot.py shop_window.
def _win(a, extra=""):
    return (1, "say", '/sh1 win {hlfile} {"t":"shopwin","a":"%s"%s}' % (a, extra))


def _check_sh2(lines):
    w = _sh(lines, "worn")
    good = (w[0]["trying"] == "none" and w[1]["trying"] == "outfit_gilded_duelist" and w[1]["look"] == 132 and w[1]["cond"] == 1
            and w[2]["trying"] == "none" and w[2]["look"] == w[0]["look"] and w[2]["zone"] != "town"
            and w[3]["trying"] == "none" and w[3]["look"] == w[0]["look"] and w[3]["zone"] == "town"
            and w[4]["coins"] == w[0]["coins"] - 1500 and w[4]["tokens"] == w[0]["tokens"] + 1
            and w[5]["mount"] == 372 and w[5]["speed"] == w[0]["speed"])
    return (good, "before: look %s, trying %s; tried on the Gilded Duelist: look %s, trying %s; walked out of town (%s): look %s, "
            "trying %s; tried again the same day: trying %s; bought it in the window: coins %s -> %s, tokens %s -> %s; a mount tried "
            "on: mount %s, speed %s (was %s)" % (w[0]["look"], w[0]["trying"], w[1]["look"], w[1]["trying"], w[2]["zone"], w[2]["look"],
                                                w[2]["trying"], w[3]["trying"], w[0]["coins"], w[4]["coins"], w[0]["tokens"], w[4]["tokens"],
                                                w[5]["mount"], w[5]["speed"], w[0]["speed"]))


SH2_CASES = [
    dict(name="SH2 the window: open, try on in town, lose it on leaving, buy", voc=4, level=30, stay=3, delay=0,
         logins=[[(0.5, "say", "/sh1 temple"), (2, "say", "/sh1 reset"), (1, "say", "/sh1 coins 10000")],
                 [(3, "say", "/sh1 temple"), (1, "say", "/sh1 townedge {sparfile}"), (1, "say", "/sh1 worn"),
                  _win("open"), (1, "rawfile", "{hlfile}"), _win("cat", ',"cat":"outfits"'), (1, "rawfile", "{hlfile}"),
                  _win("tryon", ',"id":"outfit_gilded_duelist"'), (1, "rawfile", "{hlfile}"), (2, "say", "/sh1 worn"),
                  (1, "walkfile", "{sparfile} 0.8"), (3, "say", "/sh1 worn"), (1, "say", "/sh1 temple"),
                  _win("tryon", ',"id":"outfit_gilded_duelist"'), (1, "rawfile", "{hlfile}"), (2, "say", "/sh1 worn"),
                  _win("buy", ',"id":"outfit_gilded_duelist"'), (1, "rawfile", "{hlfile}"), (2, "say", "/sh1 worn"),
                  _win("tryon", ',"id":"mount_emberstag"'), (1, "rawfile", "{hlfile}"),
                  (2, "say", "/sh1 worn")]],
         check=_check_sh2),
]
REVIEW_CASES += SH2_CASES


# FG1: Hearthgate's own Company Board (scripts/spirebound/company.lua, map point company_board; dev_nightq.lua /nq). A
# character stands by the board, answers the board's window before opening it (nothing happens: the window is not
# open), then right-clicks the board as the client does and lists itself through the window's buttons.
def _check_fg1(lines):
    prep = _rv(lines, "nqboardprep")[0]
    before, after = _rv(lines, "nqboard")[:2]
    ok = (prep["board"] == 1 and prep["stood"] == 1 and before["listed"] == 0 and after["listed"] == 1
          and after["content"] == prep["first"] and after["note"] == 1)
    return ok, ("board at the point %(board)s, stood beside it %(stood)s; " % prep
                + "answering an unopened window listed %s; after using the board and its buttons: listed %s for %s "
                  "(want %s), note %s" % (before["listed"], after["listed"], after["content"], prep["first"], after["note"]))


FG1_CASES = [dict(name="FG1 Hearthgate's Company Board opens the board when used", voc=4, level=20, stay=3,
                  logins=[[(3, "say", "/nq boardprep {sparfile}"), (1, "modal", "7601 2 0"), (1, "say", "/nq boardstate"),
                           (1, "usefile", "{sparfile}"), (2, "modal", "7601 2 0"), (2, "modal", "7602 1 1"),
                           (2, "modal", "7603 1 1"), (2, "say", "/nq boardstate")]],
                  check=_check_fg1)]
REVIEW_CASES += FG1_CASES


# NR15 (1): the halter line reaches the client. The third oat cake through the game's own path (dev_nightq.lua /nq
# saddle, then dev_mounts.lua's goto and cake); the test client decrypts what the server sends and notes each packet
# that carries "halter on" (loadbot "listen"), and the server reads that note back (/nq heard). The line always left the
# server; OTClient lost it because the packet before it in the same bundle (the led pony made the player's summon) was
# described wrongly when the pony hid its health: "hidden" (05) followed by the player's own id, which OTClient never
# reads. /nq heard also looks for those bytes in the packet (wrong=1) and logs whether the led pony hides its health.
_NR15_HEARD = "{sparfile}.listen"


def _check_nr15_halter(lines):
    prep = _rv(lines, "nqsaddle")[0]
    heard = _rv(lines, "nqheard")[0]
    st = _rv(lines, "hl10state")[-1]
    ok = (prep["stage"] == "herd" and st["stage"] == "lead" and heard["packets"] >= 1 and heard["wrong"] == 0
          and heard["hidden"] == 0)
    return ok, ("before: stage %s, offers %s; after the third cake: stage %s; packets with the halter line the client got: "
                "%s; in them a summon described as hidden with its master's id (what OTClient cannot read): %s; the led pony "
                "hides its health: %s" % (prep["stage"], prep["offers"], st["stage"], heard["packets"], heard["wrong"],
                                         heard["hidden"]))


NR15_CASES = [dict(name="NR15 the halter line reaches the client on the third oat cake", voc=3, level=40, stay=3,
                   logins=[[(3, "say", "/nq saddle " + _NR15_HEARD), (1, "listen", _NR15_HEARD + " halter on"),
                            (2, "say", "/hl10 goto meadow"), (2, "say", "/hl10 cake {sparfile}"), (3, "say", "/hl10 state"),
                            (1, "say", "/nq heard " + _NR15_HEARD), (1, "say", "/nq boxclear")]],
                   check=_check_nr15_halter)]
REVIEW_CASES += NR15_CASES


# NR15 (2): grazing ponies never box a player in (scripts/spirebound/floor2_herds.lua H.makeWay, once a second). A
# character leading its pony home stands against the rocks at 2264,1257 (where the night tester was trapped for ten
# minutes) with herd ponies of all three coats on every free tile round it; another, gentling the Dun herd in the open,
# keeps its ponies close (they only step aside for it when it is hemmed in).
def _check_nr15_box(lines):
    box, st = _rv(lines, "nqbox")[0], _rv(lines, "nqboxstate")[-1]
    ok = box["ponies"] >= 3 and box["free"] <= 2 and st["stepped"] >= 1 and st["free"] > box["free"] and st["near"] < box["ponies"]
    return ok, ("leading at %(x)s,%(y)s: %(ponies)s ponies round, %(free)s free tiles; " % box
                + "after four seconds: %(stepped)s stepped aside, %(free)s free tiles, %(near)s ponies still next to you" % st)


def _check_nr15_gentle(lines):
    box, st = _rv(lines, "nqbox")[0], _rv(lines, "nqboxstate")[-1]
    ok = box["ponies"] >= 1 and box["free"] > 2 and st["stepped"] == 0
    return ok, ("gentling at %(x)s,%(y)s with %(ponies)s Dun ponies beside you and %(free)s free tiles; " % box
                + "after four seconds %(stepped)s stepped aside (want 0: they stay within the oat cake's reach)" % st)


NR15_BOX_CASES = [
    dict(name="NR15 herd ponies step aside for a player leading a pony home", voc=4, level=45, stay=2,
         logins=[[(3, "say", "/nq box lead"), (4, "say", "/nq boxstate"), (1, "say", "/nq boxclear")]], check=_check_nr15_box),
    dict(name="NR15 the herd being gentled stays close", voc=1, level=45, stay=2, delay=2,
         logins=[[(3, "say", "/nq box gentle"), (4, "say", "/nq boxstate"), (1, "say", "/nq boxclear"),
                  (12, "say", "/rv floorsreset")]], check=_check_nr15_gentle),
]
REVIEW_CASES += NR15_BOX_CASES


# HB19: the manor's banners in the owner's colours (scripts/spirebound/manor.lua SpireManor.hangBanners). A character
# owns Spire Manor (banners red) and changes its outfit to a blue body through the real outfit window packet: the great
# hall's banners hang in blue. Then the manor loses its owner (red) and the same character becomes owner again
# with the banners left red: within the minute's pass they are blue again (a new owner). (The test client's second
# login rejoins the same session, so the login trigger is not what this case sees.)
def _check_hb19(lines):
    m = _rv(lines, "nqmanor")
    own = next(r for r in m if r["what"] == "own")
    st = [r for r in m if r["what"] == "state"]
    clear = next(r for r in m if r["what"] == "clear")
    red, blue = ",".join(["red"] * 3), ",".join(["blue"] * 3)   # three banners on the hall's west wall (2026-12-23)
    ok = (own["owner"] == 1 and own["banners"] == red and st[0]["body"] == 88
          and st[0]["banners"] == blue and clear["banners"] == red
          and st[1]["banners"] == red and st[2]["owner"] == 1 and st[2]["banners"] == blue)
    return ok, ("owner %s, banners %s; after a blue outfit: body %s, banners %s; no owner: %s; owner again, at once %s, "
                "a minute later %s" % (own["owner"], own["banners"], st[0]["body"], st[0]["banners"], clear["banners"],
                                       st[1]["banners"], st[2]["banners"]))


HB19_CASES = [dict(name="HB19 the manor's banners take the owner's outfit colour", voc=4, level=30, stay=2,
                   logins=[[(3, "say", "/nq manor own {sparfile}"), (1, "rawfile", "{sparfile}"), (2, "say", "/nq manor state"),
                            (1, "say", "/nq manor clear"), (1, "say", "/nq manor ownonly"), (1, "say", "/nq manor state"),
                            (62, "say", "/nq manor state"), (1, "say", "/nq manor clear")]],
                   check=_check_hb19)]
REVIEW_CASES += HB19_CASES


# BT3: the friends' beta welcome line (lib/spirebound/beta.lua, scripts/spirebound/beta.lua). Run with the switch on
# for this test copy only: SPIRE_BETA=1 SPIRE_BETA_WIPE="Monday 5 January" python3 tools/loadtest.py review --only BT3.
# A real login listens (loadbot "listen") for every packet that carries "Spirebound beta"; the line must arrive once,
# with the wipe date, !rules and !report.
_BT3_HEARD = "/tmp/bt3_heard_%d.txt" % os.getpid()


def _check_bt3(lines):
    if os.environ.get("SPIRE_BETA") != "1":
        return False, "the test copy was not started with SPIRE_BETA=1 (the beta switch is off)"
    try:
        rows = Path(_BT3_HEARD).read_text().splitlines()
    except OSError:
        rows = []
    texts = [bytes.fromhex(r.split()[1]).decode("latin-1", "replace") for r in rows if len(r.split()) == 2]
    date = os.environ.get("SPIRE_BETA_WIPE") or "when the beta ends"
    good = [x for x in texts if date in x and "!rules" in x and "!report bug" in x]
    return len(good) == 1, "%d packet(s) carried the beta line, %d with the date (%s), !rules and !report bug" % (
        len(texts), len(good), date)


BT3_CASES = [dict(name="BT3 a real login reads the beta welcome line (wipe date, !rules, !report)", voc=4, level=30, stay=8,
                  logins=[[(1, "listen", _BT3_HEARD + " Spirebound beta"), (8, "say", "hello")]], check=_check_bt3)]
REVIEW_CASES += BT3_CASES


# QA23 (Q140): task and quest kills count for a party member only if they would share the experience. A real party of
# four level-30s and a level-10 (the engine's invite and join), all on the Meadow Wolf task, round one tough wolf: the
# leader and a level-30 mate fight it; the level-10 hits it for a few seconds, then stops; a level-30 stands idle beside
# it. Only the leader and the mate count the kill (the old rule counted everyone within reach).
_QA23_WOLF = str(ROOT / ".build" / "server" / "qa23_wolf.txt")


def _check_qa23(lines, everyone):
    rows = {}
    for name, got in everyone.items():
        if name.startswith("QA23"):
            st = [kv for k, kv in got if k == "nqqa23" and kv["what"] == "state"]
            if st:
                rows[st[-1]["role"]] = st[-1]
    want = {"lead": 1, "mate": 1, "low": 0, "idle": 0}
    ok = (set(rows) == set(want) and all(rows[r]["kills"] == k for r, k in want.items())
          and all(rows[r]["sameparty"] == 1 and 0 <= rows[r]["dist"] <= 2 for r in rows) and rows["lead"]["wolfalive"] == 0
          and rows["low"]["active"] == 1 and rows["idle"]["active"] == 0)
    return ok, "; ".join("%s (level %s, in the party %s, %s tiles from the leader, active %s): %s kill(s)" % (
        r, rows[r]["level"], rows[r]["sameparty"], rows[r]["dist"], rows[r]["active"], rows[r]["kills"])
        for r in ("lead", "mate", "low", "idle") if r in rows) + (
        "; wolf dead %s" % (1 - rows["lead"]["wolfalive"]) if "lead" in rows else "")


_check_qa23.needs_all = True
_QA23_STATE = (1, "say", "/nq party state")
QA23_CASES = [
    dict(name="QA23 party kill credit: the leader and an active mate count, a low and an idle member do not", voc=4, level=30,
         stay=2, logins=[[(3, "say", "/nq party lead"), (5, "say", "/nq party wolf " + _QA23_WOLF), (4, "attackfile", _QA23_WOLF),
                          (24, "say", "/nq party state")]], check=_check_qa23),
    dict(name="QA23 mate", voc=4, level=30, stay=2,
         logins=[[(4, "say", "/nq party join mate"), (6, "attackfile", _QA23_WOLF), (25, "say", "/nq party state")]],
         check=lambda lines: (True, "see the first QA23 case")),
    dict(name="QA23 low", voc=4, level=10, stay=2,
         logins=[[(4, "say", "/nq party join low"), (6, "attackfile", _QA23_WOLF), (3, "attack", "0"),
                  (22, "say", "/nq party state")]], check=lambda lines: (True, "see the first QA23 case")),
    dict(name="QA23 idle", voc=4, level=30, stay=2,
         logins=[[(4, "say", "/nq party join idle"), (31, "say", "/nq party state")]], check=lambda lines: (True, "see the first QA23 case")),
]
REVIEW_CASES += QA23_CASES


# KL1 and KL2 (2026-12-24): a party of three loses its leader mid-hunt and the other two kill a Meadow Wolf, which both a
# hunting task and Tempered in the Field ask for. Both must be credited in both, the member who joined first must lead,
# they must share the experience, and the other must be able to leave. Run one at a time: --only "KL1 client gone".
#   client gone   the leader's client drops out in a fight, the character left standing is killed, and the leader logs in
#                 again later: a new character to the engine, in no party (found in the Bullrun Canyon hunts)
#   no leader     the same, with the leader already gone from memory, as the engine has it some minutes later ("settle")
#   death screen  the leader dies and sits on the death screen: keeps the lead for two minutes, then it goes on
#   logged out, left   the engine's own hand-over
def _check_kl(way):
    def check(lines, everyone):
        got = {r: [kv for k, kv in everyone.get("KL1 %s: %s" % (way, r), []) if k == "nqqa23" and kv["what"] in ("state", "leave")]
               for r in ("killer", "mate")}
        lead = [kv for k, kv in lines if k == "nqqa23"]
        if not lead or not got["killer"] or len(got["mate"]) < 2:
            return False, "missing log lines"
        k, m = got["killer"][-1], [kv for kv in got["mate"] if kv["what"] == "state"]
        fought, after = m[-2], m[-1]
        ok = (max(kv["members"] for kv in lead) == 2 and all(
            b["party"] == 1 and b["boss"] == "killer" and b["members"] == 1 and b["wolfalive"] == 0 and b["kills"] == 1
            and b["quest"] == 1 and b["shared"] == 1 for b in (k, fought)) and after["party"] == 0)
        if way == "client gone":
            ok = ok and lead[-1]["what"] == "state" and lead[-1]["party"] == 0
        if way == "death screen":
            early = [kv for kv in got["killer"] if kv["what"] == "state"][1]   # a minute after the death
            ok = ok and early["boss"] == "lead" and early["members"] == 2
        return ok, "; ".join("%s: led by %s, %s beside the leader, task kills %s, quest kills %s, shares experience %s" % (
            r, b["boss"], b["members"], b["kills"], b["quest"], b["shared"]) for r, b in (("killer", k), ("mate", fought))) + (
            "; the mate could leave: %s; the old leader's last line: in a party %s" % (1 - after["party"], lead[-1]["party"]))
    check.needs_all = True
    return check


for _way in ("client gone", "no leader", "death screen", "logged out", "left"):
    _wolf = str(ROOT / ".build" / "server" / ("kl1_%s.txt" % _way.replace(" ", "_")))
    _dies = _way in ("client gone", "no leader", "death screen")
    _lead = [(3, "say", "/nq party lead"), (8, "say", "/nq party fight" if _dies else "/nq party state")]
    _lead += [(1, "say", "/nq party leave")] if _way == "left" else []
    _lead += [(1, "say", "/nq party calm"), (0.1, "logout", "")] if _way == "logged out" else []
    _wait = 135 if _way == "death screen" else 14
    REVIEW_CASES += [
        dict(name="KL1 %s: the leader goes, the first to join leads on" % _way, voc=4, level=30, gap=14,
             stay=200 if _way == "death screen" else 1, check=_check_kl(_way),
             logins=[_lead] + ([[(20, "say", "/nq party state")]] if _way == "client gone" else [])),
        dict(name="KL1 %s: killer" % _way, voc=4, level=30, stay=8, check=lambda lines: (True, "see the case above"),
             logins=[[(5, "say", "/nq party join killer"), (8, "say", "/nq party settle" if _way == "no leader" else "/nq party state"),
                      (2, "say", "/nq party killlead" if _dies else "/nq party state")]
                     + ([(60, "say", "/nq party state")] if _way == "death screen" else [])
                     + [(_wait - (60 if _way == "death screen" else 0), "say", "/nq party wolf " + _wolf), (2, "attackfile", _wolf),
                        (25, "say", "/nq party state")]]),
        dict(name="KL1 %s: mate" % _way, voc=4, level=30, stay=2, check=lambda lines: (True, "see the case above"),
             logins=[[(5, "say", "/nq party join mate"), (10 + _wait + 3, "attackfile", _wolf), (24, "say", "/nq party state"),
                      (3, "say", "/nq party leave"), (1, "say", "/nq party state")]]),
    ]


# 6.3 / 6.3b: Hearthgate's people answer in the player's language (tools/i18n_npc_floor1.py, lib/spirebound/i18n.lua).
# A character picks Portuguese, another Spanish, with !language; each greets Merchant Wenna, and the test client notes
# the packets that carry her greeting in that language, accents included (the client gets them as Latin-1 bytes).
def _check_lang(lines):
    heard = _rv(lines, "nqheard")[0]
    return heard["packets"] >= 1, "packets with Merchant Wenna's greeting in the chosen language: %s" % heard["packets"]


def _lang_case(lang, words):
    f = "{sparfile}.listen"
    return dict(name="6.3 Merchant Wenna greets in %s" % lang, voc=4, level=20, stay=2,
                logins=[[(3, "say", "/nq forget " + f), (1, "say", "!language " + lang), (1, "listen", f + " " + words),
                         (1, "say", "/rv goto Merchant Wenna"), (2, "say", "hi"), (2, "npc", "bye"),
                         (1, "say", "/nq heard " + f), (1, "say", "!language en")]],
                check=_check_lang)


LANG_CASES = [_lang_case("pt", "Cordas, pás, comida"), _lang_case("es", "Cuerdas, palas, comida")]
REVIEW_CASES += LANG_CASES


# CR5 part 3: item copying through the trade window, with two real characters (scripts/spirebound/dev_cr5.lua). The giver
# offers a bag with a marked Hearthguard Sword and 100 gold, the taker a rope; the taker accepts, then the giver, whose
# connection closes at the moment the trade goes through. Afterwards the sword exists exactly once and no gold appeared or vanished,
# and the database already holds the trade for both (so a crash right after can't undo one side and copy the items).
def _cr5(lines, step):
    return [x for x in _rv(lines, "cr5") if x.get("step") == step]


def _check_cr5_trade(lines, everyone):
    g = everyone["CR5 trade: the giver logs out the moment the trade goes through"]
    t = everyone["CR5 trade: the taker"]
    gp, tp = _cr5(g, "prep")[0], _cr5(t, "prep")[0]
    gc, tc = _cr5(g, "count")[-1], _cr5(t, "count")[-1]
    db = _cr5(t, "db")[0]
    marks = gc["marks"] + tc["marks"]
    gold_before = gp["gold"] + tp["gold"] + gp["bank"] + tp["bank"]
    gold_after = gc["gold"] + tc["gold"] + gc["bank"] + tc["bank"]
    ok = marks == 1 and tc["marks"] == 1 and gold_before == gold_after and db["myswords"] == 1 and db["otherswords"] == 0
    return ok, ("marked swords: giver %s, taker %s (want 1 in all, with the taker); gold %s before, %s after; "
                "database right after the trade: taker %s sword(s), giver %s (coins and bank counted)" % (gc["marks"], tc["marks"], gold_before,
                                                                               gold_after, db["myswords"], db["otherswords"]))


_check_cr5_trade.needs_all = True
CR5_CASES = [
    dict(name="CR5 trade: the giver logs out the moment the trade goes through", voc=4, level=30, stay=0.3, gap=4,
         partner="CR5 trade: the taker",
         logins=[[(3, "say", "/cr5 prep giver"), (1, "use", "65535 3 0 2854 0"), (5, "trade", "65535 64 0 2853 0 {partner_id}"), (5, "accept", "")],
                 [(3, "say", "/cr5 count")]],
         check=_check_cr5_trade),
    dict(name="CR5 trade: the taker", voc=4, level=30, stay=3, partner="CR5 trade: the giver logs out the moment the trade goes through",
         logins=[[(3, "say", "/cr5 prep taker"), (1, "say", "/cr5 meet {partner}"), (1, "use", "65535 3 0 2854 0"), (5, "trade", "65535 64 0 3003 0 {partner_id}"),
                  (2, "accept", ""), (2, "say", "/cr5 dbcount {partner}"), (6, "say", "/cr5 count")]],
         check=lambda lines, everyone=None: (True, "see the giver's case")),
]
CR5_CASES[1]["check"].needs_all = True
# CR5 part 3, decoration kits (HB17/HB18): a guest in someone else's house buys a rug, drops the kit on that house's floor
# and sends the client's Unwrap: the rug must not be laid (only the owner furnishes a house), and the kit is not lost.
# CR5 open item O8, the client half: a character walks into each sealed gate with the client's own arrow-key steps (a
# fresh test world: no boss has fallen, so every seal is in place) and must stay on its side (on sealed Floor 2 the floor
# guard sends it straight back to the temple, which counts too).
CR5_SEALS = ["gate_pass_1", "gate_pass_2", "gate_floor2", "f2_gate_pass_1", "f2_gate_pass_2"]


def _check_cr5_seals(lines):
    seals, checks = _cr5(lines, "seal"), _cr5(lines, "sealcheck")
    rows = ["%s: sealed %s, placed beside it %s, onto it %s, %s" % (s["point"], s["sealed"], s["placed"], c["onseal"],
            "sent back to the temple (Floor 2 is sealed)" if c["home"] else ("moved" if c["moved"] else "stayed put"))
            for s, c in zip(seals, checks)]
    ok = len(seals) == len(CR5_SEALS) == len(checks) and all(
        s["sealed"] == 1 and s["placed"] == 1 and c["onseal"] == 0 and (c["moved"] == 0 or c["home"] == 1) for s, c in zip(seals, checks))
    return ok, "; ".join(rows)


CR5_CASES.append(dict(name="CR5 walking into every sealed gate leaves the character on its side", voc=4, level=60, stay=2,
                      logins=[[st for p in CR5_SEALS for st in [(2, "say", "/cr5 seal %s {sparfile}" % p), (1, "walkfile", "{sparfile} 0.5"),
                                                               (1, "say", "/cr5 sealcheck %s" % p)]]],
                      check=_check_cr5_seals))
# CR5 O3 case 2: the giver dies with the trade window open, before accepting (the taker has accepted): nothing changes
# hands, and the sword is still the giver's (level 15: the young blessings keep a death's items).
def _check_cr5_death(lines, everyone):
    g = everyone["CR5 O3 a trade partner dies before accepting"]
    t = everyone["CR5 O3 the trade partner who accepted"]
    gc, tc = _cr5(g, "count")[-1], _cr5(t, "count")[-1]
    dbt = _cr5(t, "db")[-1]
    ok = gc["marks"] == 1 and tc["marks"] == 0 and dbt["myswords"] == 0 and dbt["otherswords"] == 1
    return ok, ("after the death: giver %s marked sword(s), taker %s; database: giver %s, taker %s" % (
        gc["marks"], tc["marks"], dbt["otherswords"], dbt["myswords"]))


_check_cr5_death.needs_all = True
CR5_CASES += [
    dict(name="CR5 O3 a trade partner dies before accepting", voc=4, level=15, stay=1, partner="CR5 O3 the trade partner who accepted",
         logins=[[(3, "say", "/cr5 prep giver"), (1, "say", "/cr5 field"), (1, "use", "65535 3 0 2854 0"),
                  (6, "trade", "65535 64 0 2853 0 {partner_id}"), (8, "say", "/rv die")],
                 [(4, "say", "/cr5 count")]],
         check=_check_cr5_death),
    dict(name="CR5 O3 the trade partner who accepted", voc=4, level=15, stay=3, partner="CR5 O3 a trade partner dies before accepting",
         logins=[[(3, "say", "/cr5 prep taker"), (3, "say", "/cr5 meet {partner}"), (1, "use", "65535 3 0 2854 0"),
                  (5, "trade", "65535 64 0 3003 0 {partner_id}"), (2, "accept", ""), (6, "say", "/cr5 count"),
                  (8, "say", "/cr5 dbcount {partner}")]],
         check=lambda lines, everyone=None: (True, "see the case of the one who died")),
]
CR5_CASES[-1]["check"].needs_all = True


# CR5 O3 case 4: two characters of one account online at once (the engine allows two), one deposits 500 into the
# account vault at one banker while the other then withdraws all of it at another: the vault never pays out more than
# went in, and the database holds both bank balances and the vault at once, so a crash can't undo one side.
def _check_cr5_vault(lines, everyone):
    a = everyone["CR5 O3 two characters of one account at the vault: the depositor"]
    b = everyone["CR5 O3 two characters of one account at the vault: the withdrawer"]
    da, db_ = _cr5(a, "vaultdb")[-1], _cr5(b, "vaultdb")[-1]
    total = da["bank"] + db_["bank"] + db_["vault"]
    saved = da["dbbank"] == da["bank"] and db_["dbbank"] == db_["bank"] and db_["dbvault"] == db_["vault"]
    ok = da["bank"] == 500 and db_["bank"] == 1500 and db_["vault"] == 0 and total == 2000 and saved
    return ok, ("depositor bank %s (database %s), withdrawer bank %s (database %s), vault %s (database %s); "
                "gold in all %s of 2,000" % (da["bank"], da["dbbank"], db_["bank"], db_["dbbank"], db_["vault"], db_["dbvault"], total))


_check_cr5_vault.needs_all = True
CR5_CASES += [
    dict(name="CR5 O3 two characters of one account at the vault: the depositor", voc=4, level=30, stay=8,
         logins=[[(3, "say", "/cr5 vaultprep 0 Banker Tolliver"), (1, "say", "hi"), (2, "npc", "vault deposit 500"),
                  (8, "say", "/cr5 vaultdb")]],
         check=_check_cr5_vault),
    dict(name="CR5 O3 two characters of one account at the vault: the withdrawer", voc=4, level=30, stay=3,
         same_account="CR5 O3 two characters of one account at the vault: the depositor",
         logins=[[(4, "say", "/cr5 vaultprep keep Banker Ansel"), (1, "say", "hi"), (3, "npc", "vault withdraw all"),
                  (4, "say", "/cr5 vaultdb")]],
         check=lambda lines, everyone=None: (True, "see the depositor's case")),
]
CR5_CASES[-1]["check"].needs_all = True

# CR5 O3 case 6: an owner leaves a gold house with a marked sword lying on its floor. The house is handed back at once and
# the sword goes to the leaver's depot inbox (Canary's own way left it in the house for the next buyer, even after the
# restart); the second run checks it is still there once after a restart, like HP1/HP2:
#   loadtest.py review --only "CR5 O3 an owner leaves"   then   loadtest.py review --only "CR5 after the restart"
LEAVE_HOUSE = 31
LEAVE_FLOOR = (lambda p: (p[0], p[1] + 1, p[2]))(_house_inside(LEAVE_HOUSE))
CR5_CASES += [
    dict(name="CR5 O3 an owner leaves a gold house with a sword on its floor", voc=4, level=30, stay=2, charname="House Leaver",
         logins=[[(3, "say", "/hs owngold %d" % LEAVE_HOUSE), (1, "say", "/cr5 prep giver"),
                  (1, "say", "/hs jump %d %d %d" % (LEAVE_FLOOR[0], LEAVE_FLOOR[1] - 1, LEAVE_FLOOR[2])), (1, "use", "65535 3 0 2854 0"),
                  (2, "move", "65535 64 0 2853 0 %d %d %d 1" % LEAVE_FLOOR), (2, "say", "/hs look %d %d %d 2853" % LEAVE_FLOOR),
                  (1, "say", "!leavehouse"), (2, "say", "/cr5 count"), (1, "say", "/hs look %d %d %d 2853" % LEAVE_FLOOR),
                  (1, "say", "/hs house %d" % LEAVE_HOUSE)]],
         # (a bag left on that floor by an earlier run goes to the depot too: every bag there holds one marked sword)
         check=lambda lines: ((lambda l, c, h: (l[0]["n"] >= 1 and c[-1]["marks"] == l[0]["n"] and l[-1]["n"] == 0 and h[0]["owner"] == 0,
                                                "bag with the sword on the house floor %s; after !leavehouse: on the floor %s, swords "
                                                "held anywhere (the depot's inbox included) %s, house owner %s" % (
                                                    l[0]["n"], l[-1]["n"], c[-1]["marks"], "nobody" if h[0]["owner"] == 0 else "still set")))
                              (_hs(lines, "look"), _cr5(lines, "count"), _hs(lines, "house")))),
    dict(name="CR5 after the restart: the left house's sword waits in the depot, once", voc=4, level=30, stay=2, charname="House Leaver",
         keep=True,
         logins=[[(4, "say", "/cr5 count"), (1, "say", "/hs look %d %d %d 2853" % LEAVE_FLOOR), (1, "say", "/hs house %d" % LEAVE_HOUSE),
                  (1, "say", "/cr5 dbcount House Leaver")]],
         check=lambda lines: ((lambda c, l, h, d: (c[-1]["marks"] >= 1 and c[-1]["marks"] == d[0]["myswords"] and l[0]["n"] == 0 and h[0]["owner"] == 0,
                                                   "marked swords %s (database %s), still on the floor %s, house owner now %s" % (
                                                       c[-1]["marks"], d[0]["myswords"], l[0]["n"], "nobody" if h[0]["owner"] == 0 else "someone")))
                              (_cr5(lines, "count"), _hs(lines, "look"), _hs(lines, "house"), _cr5(lines, "db")))),
]

GUEST_RUG_HOUSE = 33
GUEST_RUG_FLOOR = (lambda p: (p[0], p[1] + 1, p[2]))(_house_inside(GUEST_RUG_HOUSE))
CR5_CASES.append(dict(
    name="CR5 a guest can't lay a rug in someone else's house", voc=4, level=30, stay=2, charname="Rug Guest",
    logins=[[(3, "say", "/hs other %d" % GUEST_RUG_HOUSE), (1, "say", "/hs bag 10000"), (1, "say", "/hs goto Housewright Orla"),
             (1, "say", "hi"), (1, "npc", "trade"), (1, "buy", "23715 1"), (1, "npc", "bye"),
             (1, "say", "/hs jump %d %d %d" % (GUEST_RUG_FLOOR[0], GUEST_RUG_FLOOR[1] - 1, GUEST_RUG_FLOOR[2])),
             (1, "use", "65535 3 0 2854 0"), (2, "move", "65535 64 0 23398 0 %d %d %d 1" % GUEST_RUG_FLOOR),
             (2, "wrap", "%d %d %d 23398 1" % GUEST_RUG_FLOOR), (2, "say", "/hs look %d %d %d 23715" % GUEST_RUG_FLOOR),
             (1, "say", "/hs look %d %d %d 23398" % GUEST_RUG_FLOOR), (1, "say", "/hs count 23398")]],
    check=lambda lines: ((lambda l, c: (l[0]["n"] == 0 and l[1]["n"] + c[-1]["n"] == 1,
                                        "carpet laid in the other's house %s; the kit still there: %s on the floor, %s carried"
                                        % (l[0]["n"], l[1]["n"], c[-1]["n"])))(_hs(lines, "look"), _hs(lines, "count")))))
REVIEW_CASES += CR5_CASES


# CR7 (O3 case 5, cut from CR5 2026-12-21): a parcel into the depot while its owner has the market open. The seller
# stands at Hearthgate's depot with one Hearthguard Sword in the depot inbox and the market open, and lists a sword
# four times, a second apart; the sender drops a parcel holding another Hearthguard Sword into a mailbox in the
# middle of it (the client's own move onto the mailbox). Both log out (saved), the seller logs in again: the two swords
# exist exactly once each, between the seller's depot and the market, in the game and in the database, and the
# sender holds none. (Whether the second listing takes the parcel's sword or is refused, the count must stay 2.)
def _check_cr7(lines, everyone):
    s = everyone["CR7 the parcel and the open market: the seller"]
    d = everyone["CR7 the parcel and the open market: the sender"]
    prep, pp = _cr5(s, "mktprep"), _cr5(d, "parcelprep")
    c = _cr5(s, "mktcount")
    if not (prep and pp and c):
        return False, "missing steps: seller prep %d, sender prep %d, count %d" % (len(prep), len(pp), len(c))
    sent = _cr5(d, "sent")
    prep, pp, c = prep[0], pp[0], c[-1]
    left = bool(sent) and sent[-1]["held"] == 0
    ok = (prep["inbox"] == 1 and prep["held"] == 1 and prep["offered"] == 0 and pp["mailbox"] > 0 and pp["first"] == 3503
          and c["offered"] >= 1 and c["parcels"] >= 1 and c["held"] + c["offered"] == 2 and c["dbmine"] + c["offered"] == 2
          and c["dbother"] == 0 and left)
    return ok, ("before: seller %s sword(s), sender's parcel at the front %s, mailbox %s, the parcel left: %s; after: seller holds %s, on the market %s, "
                "parcels in the inbox %s; database: seller %s, sender %s (want held + market = 2 in the game and in the database, "
                "sender 0)" % (prep["held"], pp["first"], pp["mailbox"], "yes" if left else "no", c["held"], c["offered"], c["parcels"], c["dbmine"], c["dbother"]))


_check_cr7.needs_all = True
CR7_CASES = [
    dict(name="CR7 the parcel and the open market: the seller", voc=4, level=30, stay=4, gap=4,
         partner="CR7 the parcel and the open market: the sender",
         logins=[[(3, "say", "/cr5 mktprep"), (4, "sell", "3264 0 1 1000"), (1, "sell", "3264 0 1 1000"),
                  (1, "sell", "3264 0 1 1000"), (1, "sell", "3264 0 1 1000")],
                 [(3, "say", "/cr5 mktcount {partner}")]],
         check=_check_cr7),
    dict(name="CR7 the parcel and the open market: the sender", voc=4, level=30, stay=2,
         partner="CR7 the parcel and the open market: the seller",
         logins=[[(3, "say", "/cr5 parcelprep {partner} {sparfile}.m"), (1, "use", "65535 3 0 2854 0"),
                  (3.5, "rawfile", "{sparfile}.m"), (0.2, "say", "/cr5 sent")]],
         check=lambda lines, everyone=None: (True, "see the seller's case")),
]
CR7_CASES[1]["check"].needs_all = True
REVIEW_CASES += CR7_CASES


async def review_test(only=None):
    e = env()
    db = config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    port = int(config_value("gameProtocolPort") or 7172)
    cases = [c for c in REVIEW_CASES if not only or only.lower() in c["name"].lower()]
    names = []
    for i, c in enumerate(cases):
        c["index"] = 920 + i
        c["char"] = "Loadbot %03d" % c["index"]
        names.append(c["char"])
    renamed = [c["charname"] for c in cases if c.get("charname") and not c.get("keep")]
    kept = {c["char"] for c in cases if c.get("keep")}           # a case that goes on with the character of an earlier run
    sql(e, db, "DELETE FROM players WHERE name IN (%s);" % ", ".join("'%s'" % n for n in [n for n in names if n not in kept] + renamed + ["''"]))
    tokens = {}
    for c in cases:   # one at a time: each has its own level and class
        _rows, logins = make_bots(e, db, [(c["index"], c.get("ground", "starter_west"))], level=c["level"], vocs=[c["voc"]] * 4)
        tokens[c["char"]] = logins[0][1]
        if c.get("charname"):   # a letters-only name (the engine refuses names with digits on house lists)
            if c.get("keep"):   # the earlier run's character, still there: drop the fresh copy, keep the old one
                sql(e, db, "DELETE FROM players WHERE name = '%s' AND EXISTS (SELECT 1 FROM (SELECT id FROM players WHERE name = '%s') k);"
                    % (c["char"], c["charname"]))
            else:
                sql(e, db, "UPDATE players SET name = '%s' WHERE name = '%s';" % (c["charname"], c["char"]))
            names[names.index(c["char"])] = c["charname"]
            tokens[c["charname"]] = tokens.pop(c["char"])
            c["char"] = c["charname"]
    for c in cases:   # HL10: a second character on an earlier case's account (logs in with that account's session)
        other = next((x for x in cases if x["name"] == c.get("same_account")), None)
        if other:
            sql(e, db, "UPDATE players SET account_id = (SELECT a FROM (SELECT account_id AS a FROM players WHERE name = '%s') k) "
                "WHERE name = '%s';" % (other["char"], c["char"]))
            tokens[c["char"]] = tokens[other["char"]]
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("")
    srv = Server(e, plan_file)
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (see .build/loadtest.log)")
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}

    by_name = {x["name"]: x["char"] for x in cases}
    # a character's creature id is 0x10000000 + its database id (Canary's Player::setID): what trades, attacks and party
    # invites address
    ids = {}
    for row in sql(e, db, "SELECT name, id FROM players WHERE name IN (%s);" % ", ".join("'%s'" % n for n in names)).splitlines():
        n, guid = row.rsplit("\t", 1)
        ids[n] = 0x10000000 + int(guid)

    async def play(c):
        await asyncio.sleep(c.get("delay", 0))
        for script in c["logins"]:
            sparfile = str(ROOT / ".build" / "server" / ("spar_" + re.sub(r"\W", "_", c["char"]) + ".txt"))
            hlfile = str(ROOT / ".build" / "server" / ("hl_" + re.sub(r"\W", "_", c["char"]) + ".txt"))   # HL5
            script = [(d, k, t.replace("{sparfile}", sparfile).replace("{hlfile}", hlfile)) for d, k, t in script]
            if c.get("partner"):
                partner = by_name.get(c["partner"], "nobody")
                script = [(d, k, t.replace("{partner}", partner).replace("{partner_id}", str(ids.get(partner, 0))))
                          for d, k, t in script]
            await loadbot.Bot(c["char"], tokens[c["char"]], "127.0.0.1", port, stats, script).run(c.get("stay", 3))
            await asyncio.sleep(c.get("gap", 3))   # how long the character stays logged out between its logins

    try:
        tasks = []
        for c in cases:
            tasks.append(asyncio.create_task(play(c)))
            await asyncio.sleep(0.7)
        await asyncio.gather(*tasks)
        await asyncio.sleep(2)
    finally:
        srv.stop()
    for err in stats.get("errors", [])[:10]:   # (FB1) a test character dropped before its script ended: say why
        print("  bot dropped:", err)
    srv.poll_log()
    seen = {}
    for _t, line in srv.lines:
        m = re.search(r"\[LOADTEST\] rv (\w+) (Loadbot \d+|Housing Guest|Housing Keeper|Highrest Guest|Shop Visitor|Rug Keeper|Rug Guest|House Leaver|House Visitor|Guest Byname)(.*)", line)
        if m:
            kv = {k: (int(v) if re.fullmatch(r"-?\d+", v) else v) for k, v in re.findall(r"(\w+)=(\S+)", m.group(3))}
            seen.setdefault(m.group(2), []).append((m.group(1), kv))
    ok = True
    for c in cases:
        try:
            mine = seen.get(c["char"], [])
            if getattr(c["check"], "needs_all", False):
                good, detail = c["check"](mine, {x["name"]: seen.get(x["char"], []) for x in REVIEW_CASES if "char" in x})
            else:
                good, detail = c["check"](mine)
        except (IndexError, KeyError) as err:
            good, detail = False, "missing log lines (%r): %s" % (err, seen.get(c["char"], []))
        ok = ok and good
        print(f"{'PASS' if good else 'FAIL'}  {c['name']}: {detail}")
    if stats["errors"]:
        print("client notes:", *stats["errors"][:8], sep="\n  ")
    print("review test:", "PASS" if ok else "FAIL")
    return ok


# ------------------------------------------------------------------------------------------------ CR5 crowd tests
# C3 (docs/CHALLENGE_READINESS.md): every custom system with a crowd. Each scenario logs its bots in one after another
# (the engine refuses an address that connects faster), then every bot does its part at about the same moment, through
# the same real packets and test commands the review cases use. A scenario passes when every bot's own result is right
# and the server's tick stayed inside C1's limit (average under 25 ms), with no crash.
#   python3 tools/loadtest.py crowd [--only text] [--bots 50]
CROWD_JOIN_GAP = 0.6
CROWD_LAG_LIMIT_MS = 25


def _crowd_split(seen, want):
    """bot index -> that bot's own lines; want = the number of bots"""
    return [seen.get("Loadbot %03d" % (CROWD_BASE + i), []) for i in range(want)]


CROWD_BASE = 600


def _crowd_mode(i):
    return ("normal", "hardcore")[i % 2]


def _crowd_check_modes(per):
    bad, hard, norm = [], 0, 0
    for i, lines in enumerate(per):
        good = (_check_hardcore if _crowd_mode(i) == "hardcore" else _check_normal)(lines)[0]
        hard += _crowd_mode(i) == "hardcore"
        norm += _crowd_mode(i) == "normal"
        if not good:
            bad.append(i)
    return not bad, "%d Hardcore deaths cost experience and %d Normal deaths cost nothing, all at once%s" % (
        hard, norm, "" if not bad else "; wrong for bots %s" % bad[:8])


def _crowd_check_cavebot(per):
    on, off, missing = [], [], 0
    for i, lines in enumerate(per):
        r = _s0(lines, "loot")
        if not r:
            missing += 1
            continue
        coins = r[0]["bag"] + r[0]["bank"] + r[0]["left"]
        (on if i % 2 else off).append(coins)
    a = sum(off) / max(1, len(off))
    b = sum(on) / max(1, len(on))
    good = not missing and a > 0 and 0.3 * a <= b <= 0.7 * a
    return good, "cavebot off: %.0f coins a bot (%d bots), on: %.0f (%d bots), no result from %d" % (a, len(off), b, len(on), missing)


def _crowd_check_sword(per):
    bad = [i for i, lines in enumerate(per) if not _check_sk_kill(lines)[0]]
    return not bad, "%d bots each counted a sword kill for the trial and the daily goal at once%s" % (
        len(per) - len(bad), "" if not bad else "; wrong for bots %s" % bad[:8])


def _crowd_check_market(per):
    offers, bad = 0, []
    for i, lines in enumerate(per):
        m = _s0(lines, "marketstate")
        if m and m[0]["offers"] == 1:
            offers += 1
        else:
            bad.append(i)
    return not bad, "%d of %d bots listed a sword on the market at once%s" % (offers, len(per), "" if not bad else "; failed: %s" % bad[:8])


def _crowd_check_housing(per):
    owners, bad, charged_wrong = {}, [], []
    for i, lines in enumerate(per):
        f, o = _hs(lines, "facegold"), _hs(lines, "goldowner")
        if not f or not o:
            bad.append(i)
            continue
        hid, mine = o[-1]["hid"], o[-1]["mine"]
        paid = f[0]["bank"] - o[-1]["bank"]
        owners.setdefault(hid, []).append((i, mine, paid))
    double = [h for h, xs in owners.items() if sum(m for _i, m, _p in xs) != 1]
    for h, xs in owners.items():
        for i, mine, paid in xs:
            if (mine and paid <= 0) or (not mine and paid != 0):
                charged_wrong.append(i)
    good = not bad and not double and not charged_wrong
    shared = sum(1 for xs in owners.values() if len(xs) > 1)
    return good, ("%d houses bought with !buyhouse at once (%d of them wanted by two bots at the same moment): every house has "
                  "exactly one owner%s, only owners paid%s%s" % (len(owners), shared, "" if not double else " EXCEPT %s" % double[:6],
                  "" if not charged_wrong else " EXCEPT bots %s" % charged_wrong[:6], "" if not bad else "; no result from %s" % bad[:6]))


def _crowd_check_boss(per):
    kills = [x for x in _rv(per[0], "rwhound") if x.get("step") == "kill"]
    party = kills[0]["party"] if kills else 0
    first = per[:min(8, len(per))]
    bad = [i for i, lines in enumerate(first) if not _check_rw_hound(lines)[0]]
    others = [lines for lines in per[8:]]
    stray = [8 + i for i, lines in enumerate(others)
             if [x for x in _rv(lines, "rwhound") if x.get("step") == "check" and x.get("credited") == 1]]
    # (the death itself lands a moment after the kill line; a fighter of another party whom the hound hit has taken part:
    # damage taken counts towards boss credit, so those may be credited too)
    good = bool(kills) and party == len(first) and not bad
    return good, ("%d fighters in the room in parties of 8, 8 and 4; the Gate Hound fell to the first party of %s: %d of %d "
                  "got the boss credit, the aura and its rows; of the other parties, %d got credit (the hound had hit them)%s" % (
                      len(per), party, len(first) - len(bad), len(first), len(stray), "" if not bad else "; missing for %s" % bad))


def _crowd_check_arbiter(per):
    thinks = [kv for lines in per for w, kv in lines if w == "arbthink"]
    states = [kv for lines in per for w, kv in lines if w == "arbstate"]
    started = [t for t in thinks if t.get("kind") not in (None, "none")]
    online = max((s.get("online", 0) for s in states), default=0)
    good = bool(started) and online >= len(per) - 2
    return good, "with %d online, the Arbiter started %s (%s)" % (
        online, ", ".join("%s at %s" % (t["kind"], t["ground"]) for t in started) or "nothing",
        "; ".join(str(t.get("why", "")) for t in thinks if t.get("kind") in (None, "none"))[:160])


def _crowd_market_script(i, n, ids):
    return [[(3, "say", "/s0 nearlocker %d {file}" % i), (1, "usefile", "{file}"), (2, "say", "/s0 marketprep plain"),
             (2, "sell", "3264 0 1 1000"), (3, "say", "/s0 marketstate")]]


def _crowd_boss_script(i, n, ids):
    """20 fighters in the Gate Hound's room in parties of at most 8 (the game's cap): 8, 8 and 4; the first party kills it"""
    lead = (i // 8) * 8
    if i == lead:
        steps = [(3, "say", "/rv rwhound prep")]
        for k in range(lead + 1, min(n, lead + 8)):
            steps.append((0.3, "invite", str(ids[k])))
        if i == 0:
            steps.append((10, "say", "/rv rwhound kill"))
            return [steps + [(6, "say", "/rv rwhound check")]]
        return [steps + [(16, "say", "/rv rwhound check")]]
    return [[(3, "say", "/rv rwhound prep"), (3 + 0.3 * 8 + 2, "join", str(ids[lead])), (18, "say", "/rv rwhound check")]]


def _crowd_trade_script(i, n, ids):
    """pairs: bot 2k gives a bag with a marked sword and 100 gold to bot 2k+1, who gives a rope back, all pairs at once"""
    if i % 2 == 0:
        partner = ids[i + 1] if i + 1 < n else 0
        return [[(3, "say", "/cr5 prep giver"), (1, "say", "/rv spread wolf_copse %d" % i), (1, "use", "65535 3 0 2854 0"),
                 (6, "trade", "65535 64 0 2853 0 %d" % partner), (5, "accept", ""), (4, "say", "/cr5 count")]]
    return [[(3, "say", "/cr5 prep taker"), (3, "say", "/cr5 meet Loadbot %03d" % (CROWD_BASE + i - 1)), (1, "use", "65535 3 0 2854 0"),
             (6, "trade", "65535 64 0 3003 0 %d" % ids[i - 1]), (2, "accept", ""), (4, "say", "/cr5 count")]]


def _crowd_check_trade(per):
    good_pairs, bad = 0, []
    for k in range(0, len(per) - 1, 2):
        g, t = per[k], per[k + 1]
        try:
            gp, tp = _cr5(g, "prep")[0], _cr5(t, "prep")[0]
            gc, tc = _cr5(g, "count")[-1], _cr5(t, "count")[-1]
        except IndexError:
            bad.append(k // 2)
            continue
        before = gp["gold"] + tp["gold"] + gp["bank"] + tp["bank"]
        after = gc["gold"] + tc["gold"] + gc["bank"] + tc["bank"]
        if gc["marks"] + tc["marks"] == 1 and tc["marks"] == 1 and before == after:
            good_pairs += 1
        else:
            bad.append(k // 2)
    return not bad, "%d of %d trades at the same moment went through whole: each sword once, with its taker, no gold made or lost%s" % (
        good_pairs, len(per) // 2, "" if not bad else "; wrong for pairs %s" % bad[:8])


CROWD_CASES = [
    dict(name="crowd: difficulty modes, everyone dies at once", voc=4, level=15, ground="wolf_copse", stay=4,
         script=lambda i, n, ids: [[(3, "say", "/rv spread wolf_copse %d" % i), (1, "say", "/rv mode " + _crowd_mode(i)), (1, "say", "/rv die")],
                                   [(3, "say", "/rv state")]],
         check=_crowd_check_modes),
    dict(name="crowd: the cavebot rules, half the crowd botting", voc=4, level=80, ground="wolf_copse", stay=90,
         script=lambda i, n, ids: [[(3, "say", "/rv spread wolf_copse %d" % i), (1, "say", "/s0 offer")] + ([(1, "say", "/rv bot on")] if i % 2 else [])
                                   + [(1, "say", "/s0 loot Road Bandit 40 2000")]],   # a kill every 2 seconds, each bot
         check=_crowd_check_cavebot),
    dict(name="crowd: sword skills, every bot's kill counts", voc=4, level=80, ground="wolf_copse", stay=75,
         script=lambda i, n, ids: [[(3, "say", "/rv spread wolf_copse %d" % i), (1, "say", "/rv skprep 0"), (1, "say", "/rv skkill " + XP_MONSTER),
                                    (2, "say", "/rv skkill " + XP_MONSTER + " 59 1000")]],
         check=_crowd_check_sword),
    dict(name="crowd: trading, 25 trades at once", voc=4, level=80, ground="wolf_copse", stay=4,
         script=_crowd_trade_script, check=_crowd_check_trade),
    dict(name="crowd: the market, everyone lists at the depot", voc=4, level=30, ground="wolf_copse", stay=4,
         script=_crowd_market_script, check=_crowd_check_market),
    dict(name="crowd: housing, everyone buys a gold house with !buyhouse", voc=4, level=30, stay=3,
         script=lambda i, n, ids: [[(3, "say", "/hs gold 400000"), (1, "say", "/hs facegold %d free" % (i % max(1, n * 3 // 4) + 1)),
                                    (2, "say", "!buyhouse"), (3, "say", "/hs goldowner %s" % "{hid}")]],
         check=_crowd_check_housing),
    dict(name="crowd: a boss room of 20, the Gate Hound", voc=4, level=30, stay=8, bots=20,
         script=_crowd_boss_script, check=_crowd_check_boss),
    dict(name="crowd: the Arbiter's events with the crowd hunting", voc=4, level=30, stay=6, hunt=True,
         script=lambda i, n, ids: [[(20, "say", "/arb state")] + ([(2, "say", "/arb think"), (8, "say", "/arb think"), (8, "say", "/arb endall")]
                                                                   if i == n - 1 else [(18, "say", "/arb state")])],
         check=_crowd_check_arbiter),
]


async def crowd_test(only=None, bots=50):
    e = env()
    db = config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    port = int(config_value("gameProtocolPort") or 7172)
    cases = [c for c in CROWD_CASES if not only or only.lower() in c["name"].lower()]
    report, ok_all = [], True
    for c in cases:
        n = min(bots, c.get("bots", bots))
        names = ["Loadbot %03d" % (CROWD_BASE + i) for i in range(n)]
        sql(e, db, "DELETE FROM players WHERE name IN (%s);" % ", ".join("'%s'" % x for x in names))
        # rewards an earlier run left waiting for these names (a fighter offline at a kill) would arrive at login
        sql(e, db, "DELETE FROM kv_store WHERE key_name LIKE 'spirebound-gear-pending.Loadbot 6%%' "
                   "OR key_name LIKE 'spirebound-boss-pending.Loadbot 6%%';")
        plan_rows, logins = make_bots(e, db, [(CROWD_BASE + i, c.get("ground", "starter_west")) for i in range(n)],
                                      level=c["level"], vocs=[c["voc"]] * 4)
        ids = []
        rows = sql(e, db, "SELECT name, id FROM players WHERE name IN (%s);" % ", ".join("'%s'" % x for x in names)).splitlines()
        by = {r.rsplit("\t", 1)[0]: 0x10000000 + int(r.rsplit("\t", 1)[1]) for r in rows if "\t" in r}
        ids = [by.get(x, 0) for x in names]
        plan_file = ROOT / ".build" / "loadtest_plan.txt"
        plan_file.write_text("\n".join(plan_rows) + "\n" if c.get("hunt") else "")
        srv = Server(e, plan_file)
        if not srv.wait_online():
            srv.stop()
            raise SystemExit("server did not start (see .build/loadtest.log)")
        stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
        samples = []

        async def play(i, name, token):
            scripts = c["script"](i, n, ids)
            for k, script in enumerate(scripts):
                # everyone acts together: the first bots wait for the last to log in (and log in again one by one, as
                # the engine refuses an address that connects too fast)
                d, kind, text = script[0]
                script = [(d + (n - 1 - i) * CROWD_JOIN_GAP, kind, text)] + script[1:]
                await _crowd_bot(srv, name, token, port, stats, script, c.get("stay", 3))
                await asyncio.sleep(3 + i * CROWD_JOIN_GAP)

        t0 = time.time()
        watcher = asyncio.create_task(watch(srv, 10 ** 6, samples))
        try:
            tasks = []
            for i, (name, token, _gid) in enumerate(logins):
                tasks.append(asyncio.create_task(play(i, name, token)))
                await asyncio.sleep(CROWD_JOIN_GAP)
            await asyncio.gather(*tasks)
            await asyncio.sleep(12)   # one more lag line after the last bot leaves
        finally:
            watcher.cancel()
            alive = srv.proc.poll() is None
            srv.stop()
        t1 = time.time()
        srv.poll_log()
        seen = {}
        for _t, line in srv.lines:
            m = re.search(r"\[LOADTEST\] (rv|arb) (\w+) (Loadbot \d+)(.*)", line)   # (/cr5's lines are "rv cr5 ...")
            if m:
                kv = {k: (int(v) if re.fullmatch(r"-?\d+", v) else v) for k, v in re.findall(r"(\w+)=(\S+)", m.group(4))}
                seen.setdefault(m.group(3), []).append(((m.group(1) if m.group(1) == "arb" else "") + m.group(2), kv))
        per = _crowd_split(seen, n)
        try:
            good, detail = c["check"](per)
        except (IndexError, KeyError) as err:
            good, detail = False, "missing log lines (%r)" % (err,)
        lag = summarise(lag_lines(srv, t0, t1), samples, t0, t1)
        within = alive and lag["lag_avg_ms"] is not None and lag["lag_avg_ms"] < CROWD_LAG_LIMIT_MS
        passed = good and within
        ok_all = ok_all and passed
        print("%s  %s (%d bots): %s | tick lag avg %s ms, worst %s ms, %s beats over 100 ms, CPU %s%% avg (%s%% max), %s MB%s" % (
            "PASS" if passed else "FAIL", c["name"], n, detail, lag["lag_avg_ms"], lag["lag_max_ms"], lag["late_over_100ms"],
            lag["cpu_avg_pct"], lag["cpu_max_pct"], lag["mem_mb"], "" if alive else " (SERVER STOPPED)"), flush=True)
        if stats["errors"]:
            print("  client notes:", *stats["errors"][:4], sep="\n    ")
        report.append(dict(name=c["name"], bots=n, passed=passed, detail=detail, **lag))
    out = ROOT / ".local" / "loadtest_crowd.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(when=time.strftime("%Y-%m-%d %H:%M"), results=report), indent=1))
    print("crowd test:", "PASS" if ok_all else "FAIL")
    return ok_all


async def _crowd_bot(srv, name, token, port, stats, script, stay):
    """run one login; "{hid}" in a step is the house this bot faced (its own hsfacegold line, read from the log), "{file}"
    a file of this bot's own that the server writes and a later step reads"""
    own = str(ROOT / ".build" / "server" / ("crowd_" + re.sub(r"\W", "_", name) + ".txt"))
    script = [(d, k, t.replace("{file}", own)) for d, k, t in script]
    if any("{hid}" in t for _d, _k, t in script):
        head = [x for x in script if "{hid}" not in x[2]]
        tail = [x for x in script if "{hid}" in x[2]]
        bot = loadbot.Bot(name, token, "127.0.0.1", port, stats, head)
        task = asyncio.create_task(bot.run(sum(d for d, _k, _t in tail) + stay + 4))
        await asyncio.sleep(sum(d for d, _k, _t in head) + 4)
        srv.poll_log()
        hid = None
        for _t, line in srv.lines:
            m = re.search(r"\[LOADTEST\] rv hsfacegold %s .*hid=(\d+)" % re.escape(name), line)
            if m:
                hid = m.group(1)
        for d, k, t in tail:
            await asyncio.sleep(d)
            if bot.writer:
                bot.say(t.replace("{hid}", hid or "0"))
        await task
        return
    for attempt in range(3):   # a login the engine refuses or times out (a crowd relogging after deaths) is tried again
        bot = loadbot.Bot(name, token, "127.0.0.1", port, stats, script)
        await bot.run(stay)
        if bot.state != "failed":
            return
        stats["failed"] -= 1
        stats["errors"][-1] += " (tried again)"
        await asyncio.sleep(5)


def summarise(lag, samples, t0, t1):
    win = [s for s in samples if t0 <= s[0] <= t1]
    cpu = [s[1] for s in win]
    rss = [s[2] for s in win]
    return dict(lag_avg_ms=round(sum(x.get("lag_avg_ms", 0) for x in lag) / len(lag), 1) if lag else None,
                lag_max_ms=max((x.get("lag_max_ms", 0) for x in lag), default=None),
                late_over_100ms=int(sum(x.get("late_over_100ms", 0) for x in lag)),
                monsters=int(lag[-1]["monsters"]) if lag else None,
                cpu_avg_pct=round(sum(cpu) / len(cpu)) if cpu else None, cpu_max_pct=round(max(cpu)) if cpu else None,
                mem_mb=round(max(rss)) if rss else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["ramp", "capacity", "addon", "review", "crowd"])
    ap.add_argument("--bots", type=int, default=50, help="crowd: how many bots (a boss room uses 20)")
    ap.add_argument("--only", help="review: only the cases whose name contains this")
    ap.add_argument("--steps")
    ap.add_argument("--minutes", type=float)
    ap.add_argument("--warmup", type=float)
    ap.add_argument("--tee", help="also copy the server's output into this file (e.g. on /mnt/c, like the live server)")
    a = ap.parse_args()
    if a.mode == "review":
        sys.exit(0 if asyncio.run(review_test(a.only)) else 1)
    if a.mode == "crowd":
        sys.exit(0 if asyncio.run(crowd_test(a.only, a.bots)) else 1)
    if a.mode == "addon":
        sys.exit(0 if asyncio.run(addon_test()) else 1)
    steps = [int(x) for x in (a.steps or ("10,25,50,75,100,125" if a.mode == "ramp" else "1,2,4,6,8,12")).split(",")]
    minutes = a.minutes or (3 if a.mode == "ramp" else 10)
    warmup = a.warmup if a.warmup is not None else (0.5 if a.mode == "ramp" else 3)
    asyncio.run(run(a.mode, steps, minutes, warmup, a.tee))


if __name__ == "__main__":
    main()
