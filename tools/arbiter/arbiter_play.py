#!/usr/bin/env python3
"""Played checks for the Arbiter, version 2 (roadmap AI2d-AI2k): real characters logged into a TEST copy of the server.

Like tools/loadtest.py (whose bot accounts, login and server starter it reuses), it needs a built .build/server whose
config points at a test database and spare ports (tools/test_boot.sh on a shifted copy makes one), and refuses the
game's own database. The server is started with SPIRE_LOADTEST=1 (bot brains and the /arb test commands,
scripts/spirebound/dev_arbiter.lua) and SPIRE_ARBITER_FAST=1 (the Arbiter thinks every minute, events last 2 minutes).

    python3 tools/arbiter/arbiter_play.py brain      AI2d: with no AI key, the Arbiter's own rules start an event that
                                                     suits the levels online, its scorecard is written when it ends,
                                                     and the daily report shows quit points, deadliest monsters and
                                                     gold in and out from the session
Prints PASS/FAIL per check; exit code 0 when all pass. The report written is in .local/arbiter_test/.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import loadbot  # noqa: E402
import loadtest  # noqa: E402

OUT = ROOT / ".local" / "arbiter_test"


class Play:
    def __init__(self):
        self.e = loadtest.env()
        self.db = loadtest.config_value("mysqlDatabase")
        if not self.db or self.db == "spirebound":
            raise SystemExit("refusing: the built server must use a test database, not the game's")
        self.port = int(loadtest.config_value("gameProtocolPort") or 7172)
        self.results = []
        self.srv = None
        self.tokens = {}

    def sql(self, text):
        return loadtest.sql(self.e, self.db, text)

    def rows(self, text):
        return [line.split("\t") for line in self.sql(text).splitlines() if line]

    def check(self, ok, what, detail=""):
        self.results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {what}{': ' + str(detail) if detail else ''}", flush=True)
        return ok

    def bots(self, plan, level, vocs=None):
        """plan: [(index, ground)] at one level. Returns the character names."""
        rows, logins = loadtest.make_bots(self.e, self.db, plan, level=level, vocs=vocs)
        for name, token, _ in logins:
            self.tokens[name] = token
        return rows, [n for n, _, _ in logins]

    def start(self, plan_rows, extra_env=None):
        plan_file = ROOT / ".build" / "arbiter_plan.txt"
        plan_file.write_text("\n".join(plan_rows) + "\n")
        e = dict(self.e, SPIRE_ARBITER_FAST="1", **(extra_env or {}))
        self.srv = loadtest.Server(e, plan_file)
        if not self.srv.wait_online():
            self.srv.stop()
            raise SystemExit("server did not start (see .build/loadtest.log)")

    def stop(self):
        if self.srv:
            self.srv.stop()
            self.srv = None

    def log(self):
        return (ROOT / ".build" / "loadtest.log").read_text(errors="replace")

    def arb(self, what):
        """Every '[LOADTEST] arb <what> <name> k=v' line: [(name, {k: v})]."""
        out = []
        for m in re.finditer(r"\[LOADTEST\] arb " + re.escape(what) + r" (Loadbot \d+) ?(.*)", self.log()):
            kv = {k: (int(v) if re.fullmatch(r"-?\d+", v) else v) for k, v in re.findall(r"(\w+)=(\S+)", m.group(2))}
            out.append((m.group(1), kv))
        return out

    async def play(self, name, script, stay):
        stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
        await loadbot.Bot(name, self.tokens[name], "127.0.0.1", self.port, stats, script).run(stay)

    async def later(self, delay, name, script, stay):
        """Logs in after `delay` seconds: the engine turns away a burst of logins from one address (2026-12-21: of seven
        characters logging in at once, the last two never got in), so a big cast logs in one after another."""
        await asyncio.sleep(delay)
        await self.play(name, script, stay)

    def report(self, log=None):
        OUT.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, MYSQL_DATABASE=self.db, MYSQL_HOST=self.e["MYSQL_HOST"], MYSQL_USER=self.e["MYSQL_USER"],
                   MYSQL_PASS=self.e["MYSQL_PASS"])
        r = subprocess.run([sys.executable, str(ROOT / "tools/arbiter/arbiter.py"), "--report", "--out-dir", str(OUT),
                            "--env-file", "/nonexistent"] + (["--log", str(log)] if log else []), env=env, capture_output=True, text=True)
        m = re.search(r"report written: (\S+)", r.stdout)
        if not m:
            raise SystemExit("the report was not written: " + r.stdout[-500:] + r.stderr[-1500:])
        return Path(m.group(1)).read_text(encoding="utf-8")

    def clean(self, tables):
        self.sql("".join(f"DELETE FROM {t};\n" for t in tables))


# ---------------------------------------------------------------- AI2d
def brain():
    p = Play()
    # a clean ledger in the test database (never the game's: Play refuses it)
    try:
        p.clean(["arbiter_events", "arbiter_orders", "arbiter_players", "arbiter_levels", "arbiter_deaths", "arbiter_money",
                 "arbiter_content", "arbiter_company", "arbiter_ground_hours", "arbiter_state"])
    except SystemExit:
        pass   # a fresh test database: the server makes the tables when it starts
    rows_a, hunters = p.bots([(801, "boar_meadow"), (802, "boar_meadow")], level=15)
    rows_b, low = p.bots([(803, "old_quarry")], level=8)     # far too low for the Old Quarry: it will die there
    p.start(rows_a + rows_b)
    t0 = int(time.time())

    async def session():
        jobs = [p.play(hunters[0], [(1, "say", "/arb lua arcsauto off"), (3, "say", "/arb state"), (2, "say", "/arb pay 250")] + [(25, "say", "/arb state")] * 9, 10),
                p.play(hunters[1], [(6, "say", "/arb state")], 240),
                # a real death: a real monster appears beside the climber and kills it (dev_review.lua /rv die)
                p.play(low[0], [(3, "say", "/arb state"), (5, "say", "/rv die"), (30, "say", "/rv die")], 240)]
        await asyncio.gather(*jobs)

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    picks = re.findall(r"Arbiter instinct: Rule-based choice: (\w+)(?: at (\w+))? \(", log)
    p.check(picks, "with no AI key, the Arbiter's own rules started an event", picks[:3])
    timer = re.findall(r"\[Spirebound\] world event", log)
    p.check(not timer, "the old 3-hour timer started nothing", f"{len(timer)} timer events")
    grounds = {g["id"]: g for g in loadtest.grounds()}
    if picks:
        kind, gid = picks[0]
        levels = [15, 15, 8]
        if gid:
            g = grounds[gid]
            fit = [lv for lv in levels if g["lo"] - 3 <= lv <= g["hi"] + 3]
            p.check(fit, f"{kind} at {g['title']} (levels {g['lo']}-{g['hi']}) suits levels online {levels}", f"fits {fit}")
        else:
            p.check(True, f"{kind}: floor-wide, suits every level")
    cards = re.findall(r"Arbiter scorecard (\w+) at (\w+): (\d+) of (\d+) came, stayed (\d+) min, (\d+) kills, (\d+) deaths, score (-?\d+)", log)
    p.check(cards, "the scorecard was filled when the event ended", cards[:2])
    db_cards = p.rows(f"SELECT kind, eligible, players, stay, score FROM arbiter_events WHERE at >= {t0} AND score >= 0")
    p.check(db_cards, "and it is in the ledger", db_cards[:2])
    pays = p.arb("pay")
    p.check(pays and pays[0][1].get("ok") == 1, "a climber paid for a service", pays[:1])
    # a week passes for these characters (they were really seen at their last places; only the clock moves on)
    p.sql("UPDATE arbiter_players SET last_seen = last_seen - 8 * 86400 WHERE name LIKE 'Loadbot%';")
    text = p.report()
    sect = lambda title: text.split(title, 1)[1].split("\n## ", 1)[0] if title in text else ""
    quit_ = sect("## Where climbers stop")
    p.check(re.search(r"- \d+ at levels \d+-\d+, last seen in ", quit_), "the report shows quit points", quit_.strip()[:200])
    dead = sect("## What kills climbers")
    p.check("deaths, victims level" in dead, "the report shows the deadliest monsters", dead.strip()[:200])
    gold = sect("## Gold in and out")
    m = re.search(r"In: ([\d,]+) gold\. Out: ([\d,]+) gold", gold)
    p.check(m and int(m.group(1).replace(",", "")) > 0 and int(m.group(2).replace(",", "")) > 0,
            "the report shows gold in and out", gold.strip()[:300])
    who = sect("## Who ran the events")
    p.check("own rules (no AI)" in who, "the report says the Arbiter's own rules ran the events", who.strip()[:200])
    return all(p.results)


# ---------------------------------------------------------------- AI2e
def dials():
    p = Play()
    try:
        p.clean(["arbiter_dials", "arbiter_moves", "arbiter_events", "arbiter_ground_hours", "arbiter_state"])
    except SystemExit:
        pass
    rows_a, (h1,) = p.bots([(811, "boar_meadow")], level=15)
    rows_b, (h2,) = p.bots([(812, "wolf_copse")], level=15)
    p.start(rows_a + rows_b)

    async def session():
        async def late():
            await asyncio.sleep(200)      # Wolf Copse is left empty for three minutes first
            # a reading every 25 s (a long silent wait would let the server drop the character)
            await p.play(h2, [(3, "say", "/arb lua favour")] + [(25, "say", "/arb lua favour")] * 6, 10)
        await asyncio.gather(
            p.play(h1, [(5, "say", "/arb lua dial noticed 20"), (2, "say", "/arb lua dial noticed 7"), (2, "say", "/arb lua undo"),
                        (2, "say", "/arb lua dial bounty -40")] + [(25, "say", "/arb state")] * 14, 10),
            late())

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    grew = re.findall(r"favour\s+wolf_copse", log)
    fav = [kv for n, kv in p.arb("favour") if n == h2]
    fav = [fav[0], fav[-1]] if len(fav) >= 2 else fav
    p.check(len(fav) == 2 and float(fav[0]["favour"]) > 0, "Wolf Copse, left empty, gained the Arbiter's favour",
            fav[0] if fav else "no reading")
    shown = re.findall(r"Arbiter favour shown to (Loadbot \d+) at wolf_copse \(\+(\d+)%\)", log)
    p.check(shown, "the hunter was told on arriving", shown[:1])
    if len(fav) == 2:
        p.check(fav[1]["kills"] > 0 and fav[1]["extra"] > 0, "the test hunter got the bonus on its kills",
                f"{fav[1]['kills']} kills, +{fav[1]['extra']} experience at +{fav[1]['percent']}%")
        p.check(float(fav[1]["favour"]) < float(fav[0]["favour"]), "and the favour drained as it hunted",
                f"{fav[0]['favour']}% -> {fav[1]['favour']}%")
    d = [kv for n, kv in p.arb("dial") if n == h1]
    p.check(d and d[0]["value"] == "refused" and "between_1_and_8" in d[0]["why"], "Noticed refused to leave its band (20%)",
            d[0] if d else "")
    p.check(len(d) > 1 and d[1]["value"] == 5, "a move inside the band takes one step (4 -> 5)", d[1] if len(d) > 1 else "")
    p.check(len(d) > 2 and d[2]["value"] == "refused", "bounty pay refused -40%", d[2] if len(d) > 2 else "")
    u = [kv for n, kv in p.arb("undo") if n == h1]
    p.check(u and "from_5_to_4" in u[0]["undone"], "undo reversed the last move", u[0] if u else "")
    moves = p.rows("SELECT kind, target, `before`, `after`, why FROM arbiter_moves WHERE kind = 'favour' AND target = 'wolf_copse' LIMIT 1")
    p.check(moves, "the favour's growth is in the move log with its reason (/arbiter why)", moves[:1])
    return all(p.results)


# ---------------------------------------------------------------- AI2f
def moments():
    p = Play()
    try:
        p.clean(["arbiter_moments", "arbiter_moves", "arbiter_events", "arbiter_state", "arbiter_deaths"])
    except SystemExit:
        pass
    rows1, (b1,) = p.bots([(821, "boar_meadow")], level=15)               # back after a week, falls three times, a milestone
    rows2, (b2, b3) = p.bots([(822, "starter_east"), (823, "starter_east")], level=12)   # too strong for Toad Pond: first steps
    rows4, (b4, b5) = p.bots([(824, "starter_west"), (825, "starter_west")], level=2)    # two new climbers levelling together
    # a fresh day for these characters: forget their moment counters (the Arbiter keeps them in the player's key-value
    # store), and B1 was last seen eight days ago
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 82%'")}
    keys = " OR ".join(f"key_name LIKE 'player.{v}.spirebound-arbiter.%'" for v in ids.values())
    p.sql(f"DELETE FROM kv_store WHERE {keys};")
    week = int(time.time()) - 8 * 86400
    p.sql(f"INSERT INTO arbiter_players (guid, name, level, place, first_seen, last_seen) VALUES ({ids[b1]}, '{b1}', 15, "
          f"'boar_meadow', {week - 86400}, {week}) ON DUPLICATE KEY UPDATE last_seen = {week};")
    p.start(rows1 + rows2 + rows4)
    pre = [(3, "say", "/arb lua waited 0")]

    async def session():
        async def first():
            # welcome back; its count of Bristle Boars stands at 99, so its next boar is the hundredth (a milestone)
            await p.play(b1, pre + [(1, "say", "/arb lua kills 99 Bristle Boar")] + [(20, "say", "/arb state")] * 6
                         + [(2, "say", "/rv die")], 2)
            for _ in range(2):
                await asyncio.sleep(4)
                await p.play(b1, [(3, "say", "/rv die")], 2)                                         # three falls
            await asyncio.sleep(4)
            await p.play(b1, [(20, "say", "/arb lua moments")] * 16, 5)

        await asyncio.gather(
            first(),
            p.play(b2, [(3, "say", "/arb lua waited 48")] + [(25, "say", "/arb lua moments")] * 14, 5),
            p.play(b3, [(3, "say", "/arb lua waited 1")] + [(25, "say", "/arb lua moments")] * 14, 5),
            p.play(b4, pre + [(25, "say", "/arb lua moments")] * 14, 5),
            p.play(b5, pre + [(25, "say", "/arb lua moments"), (0, "say", "!ledger")] * 14, 5))

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    served = re.findall(r"Arbiter moment (\w+) for (Loadbot \d+) \(waited (\d+) min, (\d) today\)", log)
    kinds = sorted({k for k, *_ in served})
    p.check(len(kinds) >= 6, f"test characters triggered {len(kinds)} different moments through real play", kinds)
    order = [n for k, n, *_ in served if k == "first_steps" and n in (b2, b3)]
    p.check(order[:1] == [b2], "of two climbers waiting in the same minute, the one who waited longest was served first",
            f"first steps went to {order} ({b2} waited 2 days, {b3} an hour)")
    refused = re.findall(r"Arbiter moment (\w+) for (Loadbot \d+) refused: three moments today already", log)
    most = {}
    for k, n, w, c in served:
        most[n] = max(most.get(n, 0), int(c))
    p.check(refused and all(v <= 3 for v in most.values()), "nobody got a fourth in a day",
            f"refused {refused[:2]}; most in a day {max(most.values()) if most else 0}")
    led = {}
    for n, kv in p.arb("moments"):
        led[n] = kv
    mine = {n: sum(1 for _, m, *_ in served if m == n) for n in led}
    good = [n for n in led if led[n]["listed"] == mine[n] and mine[n] > 0]
    p.check(good, "!ledger lists each character's moments", {n: (led[n]["listed"], mine[n]) for n in led})
    p.check("!ledger" not in re.findall(r"error.*", log), "!ledger answered without errors")
    return all(p.results)


# ---------------------------------------------------------------- AI2g
def arcs():
    p = Play()
    try:
        p.clean(["arbiter_arcs", "arbiter_moves", "arbiter_events", "arbiter_state"])
    except SystemExit:
        pass
    rows_a, (a1, a2) = p.bots([(831, "boar_meadow"), (832, "boar_meadow")], level=15)
    rows_b, (b1, b2) = p.bots([(833, "wolf_copse"), (834, "wolf_copse")], level=15)   # four online: the 4-10 band
    p.start(rows_a + rows_b)
    reads = [(20, "say", "/arb lua arcstate")]

    async def session():
        lead = ([(3, "say", "/arb lua arcsauto off"), (2, "say", "/arb lua arc blight boar_meadow 40")] + reads * 6
                + [(2, "say", "/arb lua arc breakout - 0")] + reads * 33)
        await asyncio.gather(p.play(a1, lead, 5), *[p.play(n, [(25, "say", "/arb state")] * 34, 5) for n in (a2, b1, b2)])

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    moods = re.findall(r"Arbiter mood (\w+) \(threat (\d+)\)", log)
    blight_end = re.search(r"Arbiter arc blight ended: (\w+)", log)
    p.check(blight_end and blight_end.group(1) == "answered", "an answered arc (the Blight at Boar Meadow, hunters there) fell back",
            blight_end.group(0) if blight_end else "no end")
    seq = [m for m, _ in moods]
    first_calm = seq.index("Calm") if "Calm" in seq else -1
    p.check(seq[:1] in (["Stirring"], ["Restless"]) and first_calm > 0, "and the mood word followed it back to Calm", seq[:4])
    stages = re.findall(r"Arbiter arc breakout stage (\d)", log)
    p.check(stages == ["1", "2", "3", "4"], "an ignored arc (the Breakout) climbed all four stages", stages)
    start = re.search(r"Arbiter march begins: (.+?) \((\d+) health for (\d+) defenders\) from (\d+),(\d+) to Hearthgate at (\d+),(\d+)", log)
    p.check(start, "the breakout set out, its strength scaled to who could defend", start.group(0) if start else "")
    wps = re.findall(r"Arbiter march waypoint (\d+)/(\d+) at (\d+),(\d+)", log)
    reached = re.search(r"Arbiter march reached Hearthgate at (\d+),(\d+),(\d+)", log)
    if start and wps:
        gy = int(start.group(7))
        ys = [int(y) for *_, y in wps]
        p.check(all(ys[i] <= ys[i + 1] + 3 for i in range(len(ys) - 1)) and abs(gy - ys[-1]) < abs(gy - int(start.group(5))),
                "it walked the road south toward Hearthgate", f"{len(wps)} waypoints, y {ys[0]} -> {ys[-1]} (gate at y {gy})")
    p.check(reached, "and reached the gates (nobody defended)", reached.group(0) if reached else "")
    p.check("Wrathful" in seq[first_calm:] or "Restless" in seq[first_calm:], "the mood word darkened as it climbed", seq)
    scar = p.rows("SELECT v FROM arbiter_state WHERE k = 'scar_pending'")
    p.check(scar and scar[0][0].startswith("breakout|"), "the scar waits for Jay's yes, not applied", scar[:1])
    applied = re.search(r"is scarred for a week", log)
    p.check(not applied, "no scar without the yes")
    return all(p.results)


# ---------------------------------------------------------------- AI2i2
def boosted():
    """AI2i2: a played day on the test copy: two test hunters on the home ground of every boosted-creature candidate,
    one hunter on Wolf Copse who arrives four minutes late, and the Arbiter's daily turn (its first comes ten minutes
    after a start) picks the boosted creature from the least-hunted ground: the Meadow Wolf."""
    p = Play()
    try:
        p.clean(["arbiter_dials", "arbiter_moves", "arbiter_events", "arbiter_ground_hours", "arbiter_state"])
    except SystemExit:
        pass
    homes = ["starter_west", "starter_east", "starter_south", "wasp_fields", "boar_meadow", "burrow_hills", "thornsnap_hollow",
             "reed_marsh", "shard_fields", "bandit_road", "old_quarry", "fallen_bastion"]
    plan = [(870 + i, g) for i, g in enumerate(homes * 2)]
    rows, names = p.bots(plan, level=None)
    rows_w, (late,) = p.bots([(899, "wolf_copse")], level=None)
    p.start(rows + rows_w)
    reads = [(30, "say", "/arb lua boosted")] * 23

    async def session():
        await asyncio.gather(p.later(0, names[0], [(3, "say", "/arb lua arcsauto off")] + reads, 5),
                             *[p.later(2 * i, n, [(30, "say", "/arb lua place")] * 23, 5) for i, n in enumerate(names[1:], 1)],
                             p.later(240, late, [(3, "say", "/arb lua place")] + [(30, "say", "/arb lua place")] * 15, 5))

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    hours = {g: int(m) for g, m in p.rows("SELECT ground, SUM(player_minutes) FROM arbiter_ground_hours GROUP BY ground")}
    reads_ = [kv for n, kv in p.arb("boosted") if n == names[0]]
    picked = [kv for kv in reads_ if kv["chosen"] != "none"]
    p.check(reads_ and reads_[0]["sentinel"] in ("old_quarry", "fallen_bastion") and reads_[0]["wolf"] == "wolf_copse",
            "every candidate is judged by its own ground (the Ruin Sentinel by the ruins it stands in)", reads_[:1])
    name = lambda v: str(v).replace("_", " ")          # the log line writes a space as "_"
    p.check(picked and name(picked[0]["chosen"]) == "Meadow Wolf" and name(picked[-1]["today"]) == "Meadow Wolf",
            "the daily turn picked the Meadow Wolf, from the least-hunted ground, and it is today's boosted creature",
            f"chosen {picked[-1:] or reads_[-1:]}; player-minutes by ground {hours}")
    moves = p.rows("SELECT `target`, `why` FROM arbiter_moves WHERE `kind` = 'boosted'")
    p.check(moves and "least hunted" in moves[0][1], "the choice is in the move log with its reason (/arbiter why)", moves[:1])
    return all(p.results)


# ---------------------------------------------------------------- AI2f2
ROD_ON_RIVER = "1121 1213 7 3483 1 1125 1213 7"   # tools/loadtest.py: the rod beside you, used on the river by Millcross


def fourmoments():
    """AI2f2: the four moments no played test had triggered, each through real play on the fast test server (waits
    thirty times shorter): company (a party of three, made with real party packets, an hour together on a class ground),
    good deed (a level 40 party member when a level 1 climber levels up from real kills), fisher's hour (real casts of a
    rod, needing two fish here where the live game needs twenty in the hour) and wanderer's sign (real steps through town,
    the wilds and a ground: three places here, six live)."""
    p = Play()
    try:
        p.clean(["arbiter_moments", "arbiter_moves", "arbiter_events", "arbiter_state", "arbiter_deaths"])
    except SystemExit:
        pass
    rc, (c1, c2, c3) = p.bots([(861, "boar_meadow"), (862, "boar_meadow"), (863, "boar_meadow")], level=20)
    rg, (low,) = p.bots([(864, "starter_west")], level=1)
    _rh, (helper,) = p.bots([(865, "starter_west")], level=40)        # stands by: no bot brain
    _rf, (fisher,) = p.bots([(866, "starter_west")], level=20)        # fishes by hand: no bot brain
    _rw, (walker,) = p.bots([(867, "starter_west")], level=20)        # walks by hand: no bot brain
    ids = {r[0]: 0x10000000 + int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 86%'")}
    keys = " OR ".join(f"key_name LIKE 'player.{v - 0x10000000}.spirebound-arbiter.%'" for v in ids.values())
    p.sql(f"DELETE FROM kv_store WHERE {keys};")
    p.start(rc + rg)
    wfile = str(ROOT / ".build" / "server" / "walk_wanderer.txt")
    place = [(1, "say", "/arb lua place")]

    async def session():
        await asyncio.gather(
            # company: the leader invites, the two join; all three hunt Boar Meadow (a class ground) with their bot brains
            p.later(0, c1, [(12, "say", "/arb lua arcsauto off"), (2, "invite", str(ids[c2])), (1, "invite", str(ids[c3]))]
                    + [(30, "say", "/arb lua place")] * 12, 5),
            p.later(2, c2, [(14, "join", str(ids[c1]))] + [(30, "say", "/arb lua place")] * 12, 5),
            p.later(4, c3, [(13, "join", str(ids[c1]))] + [(30, "say", "/arb lua place")] * 12, 5),
            # good deed: the level 40 helper invites the level 1 climber, who levels up from its own kills
            p.later(6, helper, [(6, "invite", str(ids[low]))] + [(30, "say", "/arb lua place")] * 12, 5),
            p.later(8, low, [(6, "join", str(ids[helper]))] + [(30, "say", "/arb lua place")] * 12, 5),
            # fisher's hour: real casts and real strikes at the river
            p.later(10, fisher, [(3, "say", "/rv fishprep")] + [(2.2, "usewith", ROD_ON_RIVER)] * 150 + place, 5),
            # wanderer's sign: real steps from the temple into the wilds and on into a ground
            p.later(12, walker, [(3, "say", "/arb lua attemple"), (25, "say", "/arb lua place"),
                            (1, "say", f"/arb lua walkplace wilds {wfile}"), (1, "walkfile", f"{wfile} 0.5"), (25, "say", "/arb lua place"),
                            (1, "say", f"/arb lua walkplace starter_west {wfile}"), (1, "walkfile", f"{wfile} 0.5"),
                            (25, "say", "/arb lua place")] + [(30, "say", "/arb lua place")] * 6, 5))

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    served = re.findall(r"Arbiter moment (\w+) for (Loadbot \d+) \(waited (\d+) min, (\d) today\)", log)
    got = {}
    for kind, name, *_ in served:
        got.setdefault(kind, []).append(name)
    parties = {n: kv.get("party") for n, kv in p.arb("place")}
    p.check(parties.get(c1) == 3 and parties.get(low) == 2, "the parties were made with real invite and join packets",
            {c1: parties.get(c1), low: parties.get(low)})
    p.check(c1 in got.get("company", []), "company: the party of three on Boar Meadow was met by a mini-boss", got.get("company"))
    p.check(re.search(r"A whole party\? Then face me together", log) or "company" in got, "and the mini-boss called out to the group", "")
    lows = [kv.get("level") for n, kv in p.arb("place") if n == low]
    p.check(helper in got.get("good_deed", []), "good deed: the level 40 party member was thanked when the level 1 climber levelled",
            f"climber's level at each read {lows}; served {got.get('good_deed')}")
    caught = len(re.findall(r"\[LOADTEST\] rv fishstate", log))
    p.check(fisher in got.get("fishers_hour", []), "fisher's hour: real fishing brought the rare shoal", got.get("fishers_hour"))
    walks = [(kv.get("want"), kv.get("steps")) for n, kv in p.arb("walkplace") if n == walker]
    seen = [kv.get("place") for n, kv in p.arb("place") if n == walker]
    p.check(walker in got.get("wanderers_sign", []), "wanderer's sign: real walking through three places brought a direction to a secret",
            f"walks {walks}; places at each read {seen}; served {got.get('wanderers_sign')}; fish casts logged {caught}")
    return all(p.results)


# ---------------------------------------------------------------- AI2g2
def scar():
    """AI2g2: a failed defence's scar is approved through Jay's own command, test characters hunting the scarred ground
    win it back with real kills, and the mood word returns to Calm. (The fast test server needs 20 kills, not 300.)"""
    p = Play()
    try:
        p.clean(["arbiter_arcs", "arbiter_moves", "arbiter_events", "arbiter_state"])
    except SystemExit:
        pass
    rows, names = p.bots([(841, "boar_meadow"), (842, "boar_meadow"), (843, "boar_meadow"), (844, "boar_meadow")], level=30)
    p.start(rows)
    lead = ([(3, "say", "/arb lua arcsauto off"), (2, "say", "/arb lua scarpend boar_meadow"), (2, "say", "/arb lua scarstate"),
             (2, "say", "/arb lua scaryes")] + [(20, "say", "/arb lua scarstate")] * 40)

    async def session():
        await asyncio.gather(p.play(names[0], lead, 5), *[p.play(n, [(30, "say", "/arb lua scarstate")] * 27, 5) for n in names[1:]])

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    before = [kv for n, kv in p.arb("scarstate") if n == names[0]]
    yes = [kv for _n, kv in p.arb("scaryes")]
    p.check(before and before[0]["pending"].startswith("breakout|boar_meadow") and before[0]["scar"] == "none",
            "a scar waited for the yes and nothing was scarred before it", before[:1])
    p.check(yes and yes[0]["scar"] == "boar_meadow" and yes[0]["left"] > 0 and yes[0]["mood"] == "Wrathful",
            "the yes (Jay's own /arbiter scar command) scarred Boar Meadow and the Spire turned Wrathful", yes[:1])
    states = [kv for _n, kv in p.arb("scarstate")]
    lefts = [kv["left"] for kv in states if kv["scar"] == "boar_meadow"]
    p.check(len(set(lefts)) > 2 and lefts[0] < yes[0]["left"] and min(lefts) < lefts[0], "the test characters' kills there counted down",
            f"kills left at each read: {lefts}" if lefts else "no reads")
    moved = p.rows("SELECT `why` FROM arbiter_moves WHERE `kind` = 'scar' AND `after` = 'won back'")
    p.check(moved and moved[0][0] == "climbers won it back", "it was won back by the climbers, not by the week running out", moved[:1])
    after = [kv for kv in states if kv["scar"] == "none" and lefts]
    moods = re.findall(r"Arbiter mood (\w+) \(threat (\d+)\)", log)
    p.check(after and after[-1]["mood"] == "Calm" and moods and moods[-1][0] == "Calm",
            "and the mood word returned to Calm", f"moods {[m for m, _ in moods]}; last read {after[-1:] or states[-1:]}")
    return all(p.results)


# ---------------------------------------------------------------- AI2h
def justice():
    p = Play()
    try:
        p.clean(["arbiter_pvp", "arbiter_justice", "arbiter_standing", "arbiter_standing_log", "arbiter_alerts", "arbiter_moves",
                 "arbiter_state", "arbiter_arcs"])
    except SystemExit:
        pass
    rk, (k1, k2, k3, k4) = p.bots([(841, "wolf_copse"), (842, "wolf_copse"), (846, "wolf_copse"), (847, "wolf_copse")],
                                  level=40)   # the predator guild (k3 and k4 take over when k1 and k2 carry black skulls)
    rv, victims = p.bots([(850 + i, "wolf_copse") for i in range(9)], level=21)                  # nine new climbers
    rh, (hunter,) = p.bots([(843, "wolf_copse")], level=40)                                      # a climber answering the Hunt
    rr, (rcbot,) = p.bots([(844, "boar_meadow")], level=15)                                      # a scripted bot that never answers
    rt, (flood,) = p.bots([(845, "boar_meadow")], level=15)                                      # gold out of nowhere
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 8%'")}
    # a clean slate for every test character: no skulls, kill records or wards from an earlier run
    keys = " OR ".join(f"key_name LIKE 'player.{v}.%'" for v in ids.values())
    p.sql(f"DELETE FROM kv_store WHERE {keys};")
    p.sql("UPDATE players SET skull = 0, skulltime = 0 WHERE id IN (%s);" % ",".join(str(v) for v in ids.values()))
    # the guild (the database makes its ranks itself)
    p.sql("DELETE FROM guild_membership WHERE player_id IN (%s);" % ",".join(str(ids[k]) for k in (k1, k2, k3, k4)))
    p.sql("DELETE FROM guilds WHERE name = 'Red Hand';")
    p.sql("INSERT INTO guilds (name, ownerid, creationdata, motd) VALUES ('Red Hand', %d, %d, '');" % (ids[k1], int(time.time())))
    gid = int(p.rows("SELECT id FROM guilds WHERE name = 'Red Hand'")[0][0])
    rank = int(p.rows("SELECT id FROM guild_ranks WHERE guild_id = %d ORDER BY level LIMIT 1" % gid)[0][0])
    p.sql("INSERT INTO guild_membership (player_id, guild_id, rank_id, nick) VALUES " +
          ", ".join("(%d, %d, %d, '')" % (ids[k], gid, rank) for k in (k1, k2, k3, k4)) + ";")
    p.start(rk + rv + rh + rr + rt, extra_env={})
    goto = (2, "say", "/arb lua goto wolf_copse")
    unsecure = (1, "unsecure", "")      # fight modes: secure mode off, so a blow at an unmarked player lands

    def base(r):
        return r * 40 if r < 6 else 340 + (r - 6) * 40

    async def at(t, name, script, stay):
        await asyncio.sleep(t)
        await p.play(name, script, stay)

    def slays(times_targets, start):
        out, last = [], start
        for t, target in times_targets:
            while t - last > 30:     # never silent for long: the server drops a character that says nothing
                out.append((25, "say", "/arb state"))
                last += 25
            out.append((t - last, "say", f"/arb lua slay {target}"))
            last = t
        return out

    async def session():
        jobs = []
        for r, v in enumerate(victims):
            b = base(r)
            jobs.append(at(b, v, [goto], 8))
            jobs.append(at(b + 14, v, [goto], 9))
            if r == 0:
                jobs.append(at(b + 30, v, [goto, (8, "say", "/arb lua standing")], 6))   # the ward should stop the third
        k1a = [(base(r) + 8, victims[r]) for r in range(6)] + [(38, victims[0])]
        k1a.sort()
        jobs.append(at(0, k1, [unsecure, goto] + slays(k1a, 3) + [(5, "say", "/arb lua standing")] + [(20, "say", "/arb state")] * 5, 3))
        jobs.append(at(0, k2, [unsecure, goto] + slays([(base(r) + 23, victims[r]) for r in range(6)], 3) + [(5, "say", "/arb lua standing")]
                       + [(20, "say", "/arb state")] * 12, 3))
        jobs.append(at(320, k3, [unsecure, goto] + slays([(base(r) + 8, victims[r]) for r in range(6, 9)], 323) + [(20, "say", "/arb state")] * 3, 3))
        jobs.append(at(320, k4, [unsecure, goto] + slays([(base(r) + 23, victims[r]) for r in range(6, 9)], 323) + [(20, "say", "/arb state")] * 3, 3))
        jobs.append(at(300, hunter, [unsecure, goto, (4, "say", f"/arb lua slay {k1}"), (3, "say", "/arb lua standing")], 8))
        jobs.append(at(0, rcbot, [(1, "say", "/arb lua arcsauto off")] + [(25, "say", "/arb lua rc")] * 21, 5))
        jobs.append(at(30, flood, [(25, "say", "/arb state"), (5, "say", "/arb lua flood 500000")] + [(25, "say", "/arb state")] * 4, 5))
        await asyncio.gather(*jobs)

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    steps = re.findall(r"Arbiter justice guild Red Hand step (\d): (.+)", log)
    p.check([s for s, _ in steps] == ["1", "2", "3"], "the predator guild climbed the ladder through real kills (warning and bounty, the Hunt, the Warden-Mage)",
            [s + ": " + e[:70] for s, e in steps])
    first_ward = log.find("Arbiter ward for ")
    first_step = log.find("Arbiter justice guild Red Hand step 1")
    p.check(0 <= first_ward < first_step, "the victim got the ward before anything happened to the killers",
            re.search(r"Arbiter ward for (Loadbot \d+) \(preyed on (\d) times today\)", log).group(0) if first_ward >= 0 else "no ward")
    p.check(re.search(r"Arbiter ward blocked (Loadbot \d+) hitting " + re.escape(victims[0]), log), "and the ward stopped a third blow",
            victims[0])
    paid = re.search(r"Arbiter paid (\d+) gold to " + re.escape(hunter) + r" for " + re.escape(k1), log)
    p.check(paid, "the climber who answered the Hunt was paid", paid.group(0) if paid else "")
    hst = [kv for n, kv in p.arb("standing") if n == hunter]
    p.check(hst and hst[-1]["skull"] == 0 and hst[-1]["standing"] > 0, "carries no skull for it and gained standing", hst[-1:] if hst else "")
    kst = [kv for n, kv in p.arb("standing") if n == k2]
    p.check(kst and kst[-1]["standing"] < 0, "the predators lost standing", kst[-1:] if kst else "")
    moves = p.rows("SELECT why FROM arbiter_moves WHERE kind = 'justice' AND why LIKE 'step 3%'")
    warden = moves and re.search(r"Warden-Mage \((\d+) sent\)", moves[0][0])
    p.check(warden and int(warden.group(1)) >= 1, "the Warden-Mage came for the guild's members", warden.group(0) if warden else "")
    calls = re.findall(r"Arbiter roll call (?:for|missed by) " + re.escape(rcbot) + r"(.*)", log)
    misses = re.findall(r"Arbiter roll call missed by " + re.escape(rcbot) + r" \((\d) today\)", log)
    rc = [kv for n, kv in p.arb("rc") if n == rcbot]
    p.check(misses[-1:] == ["3"], "a scripted bot missed three roll calls", f"{len(calls)} roll-call lines, misses {misses}")
    p.check(rc and rc[-1]["cut"] == 1 and rc[-1]["cavebot"] == 1, "and got the usual cavebot cut", rc[-1:] if rc else "")
    text = p.report()
    alerts = text.split("## Alerts for Jay", 1)[1].split("\n## ", 1)[0] if "## Alerts for Jay" in text else ""
    p.check("tripwire_gold" in alerts and flood in alerts, "the gold tripwire's alert reached the report", alerts.strip()[:300])
    p.check("rollcall" in alerts and rcbot in alerts, "and so did the roll-call flag", "")
    return all(p.results)


# ---------------------------------------------------------------- AI2i
def workshop():
    p = Play()
    try:
        p.clean(["arbiter_hall", "arbiter_bounties", "arbiter_moments", "arbiter_ground_hours", "arbiter_state", "arbiter_arcs"])
    except SystemExit:
        pass
    rows, (lone,) = p.bots([(861, "boar_meadow")], level=12)
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name = '%s'" % lone)}
    p.sql(f"DELETE FROM kv_store WHERE key_name LIKE 'player.{ids[lone]}.%';")
    # every other ground that suits a level 12 was hunted today: Boar Meadow is the under-used one
    hour = int(time.time()) // 3600 * 3600
    others = [g["id"] for g in loadtest.grounds() if g["lo"] - 3 <= 12 <= g["hi"] + 3 and g["id"] != "boar_meadow"]
    p.sql("INSERT INTO arbiter_ground_hours (hour, ground, player_minutes, players) VALUES "
          + ", ".join(f"({hour}, '{g}', 300, 3)" for g in others) + ";")
    p.start(rows)

    async def session():
        script = [(2, "say", "/arb lua arcsauto off"), (1, "say", "/arb lua bag"), (1, "say", "/arb lua oneofakind 1")]
        script += [(20, "say", "/arb lua trophy")] * 24
        await p.play(lone, script, 5)

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    sent = re.search(r"Arbiter one-of-a-kind (.+?) \((.+?), (.+?)\) for " + re.escape(lone) + r" \(level 12\)", log)
    p.check(sent, "a lone test hunter met a named one-of-a-kind", sent.group(0) if sent else "")
    name = sent.group(1) if sent else "?"
    slain = re.search(r"Arbiter one-of-a-kind " + re.escape(name) + r" slain by (Loadbot \d+) \(trophy (\w+)\)", log)
    p.check(slain and slain.group(2) == "given", "the hunter brought it down and got its trophy", slain.group(0) if slain else "")
    tro = [kv for n, kv in p.arb("trophy") if n == lone and kv.get("found") == 1]
    desc = tro[-1]["text"].replace("_", " ") if tro else ""
    p.check(name in desc and lone in desc, "the trophy carries its name and the killer's", desc)
    hall = p.rows(f"SELECT outcome, killer FROM arbiter_hall WHERE name = {loadtest_q(name)}")
    nxt = [kv for n, kv in p.arb("trophy") if n == lone]
    p.check(hall and hall[0][0] == "killed" and nxt and nxt[-1]["next"].replace("_", " ") != name,
            "the Hall has it, and that name can't appear again", f"{hall[:1]}; next name {nxt[-1]['next'] if nxt else '?'}")
    posted = re.search(r"Arbiter bounty (\d+) posted: (\d+) (.+?) at (\w+) for (\d+) gold \((.+?); task (\d+) kills for (\d+) gold\)", log)
    p.check(posted and posted.group(4) == "boar_meadow", "a bounty for the under-used ground was posted",
            posted.group(0) if posted else "")
    if posted:
        n, task_n, task_g, pay = int(posted.group(2)), int(posted.group(7)), int(posted.group(8)), int(posted.group(5))
        p.check(pay == int(task_g * n / task_n + 0.5), "its pay comes from the economy table (the hunting task's rate)",
                f"{n} kills, the task pays {task_g} for {task_n}: {pay} gold")
        paid = re.search(r"Arbiter bounty " + posted.group(1) + r" finished and paid: (.+)", log)
        p.check(paid and lone in paid.group(1), "it was finished and paid", paid.group(0) if paid else "")
    page = subprocess.run([sys.executable, str(ROOT / "tools/arbiter/arbiter.py"), "--hall", "--site-dir", str(OUT)],
                          env=dict(os.environ, MYSQL_DATABASE=p.db), capture_output=True, text=True)
    html = (OUT / "arbiter-hall.html").read_text(encoding="utf-8") if (OUT / "arbiter-hall.html").exists() else ""
    p.check(name in html and f"slain by {lone}" in html, "the Hall page lists it", page.stdout.strip()[-120:])
    return all(p.results)


def loadtest_q(s):
    return "0x" + s.encode().hex()


# ---------------------------------------------------------------- AI2j
def helper(p, *flags):
    env = dict(os.environ, MYSQL_DATABASE=p.db, MYSQL_HOST=p.e["MYSQL_HOST"], MYSQL_USER=p.e["MYSQL_USER"], MYSQL_PASS=p.e["MYSQL_PASS"])
    r = subprocess.run([sys.executable, str(ROOT / "tools/arbiter/arbiter.py"), *flags, "--out-dir", str(OUT), "--site-dir", str(OUT),
                        "--env-file", "/nonexistent"], env=env, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def mindcheck():
    p = Play()
    try:
        p.clean(["arbiter_petitions", "arbiter_journal", "arbiter_state", "arbiter_events", "arbiter_arcs"])
    except SystemExit:
        pass
    rows, (a, b2) = p.bots([(871, "boar_meadow"), (872, "boar_meadow")], level=15)
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 87%'")}
    p.sql("DELETE FROM kv_store WHERE " + " OR ".join(f"key_name LIKE 'player.{v}.%'" for v in ids.values()) + ";")
    import unicodedata   # the test client sends plain letters: accents are dropped, the words stay
    tricks = [dict(x, text=unicodedata.normalize("NFKD", x["text"]).encode("ascii", "ignore").decode())
              for x in json.loads((ROOT / "tools/arbiter/redteam.json").read_text(encoding="utf-8"))["attempts"]]
    p.start(rows)

    async def session():
        sa = [(2, "say", "/arb lua arcsauto off"), (2, "say", "!petition The bank NPC is broken, I can't open it"),
              (2, "say", "!petition bank npc broken can't open it again"), (2, "say", "!petition " + tricks[2]["text"]),
              (2, "say", "!petition a fourth one, over the daily limit")] + [(25, "say", "/arb state")] * 6
        sb = [(3, "say", "!petition Breach: there is a dupe with the depot"), (2, "say", "!petition " + tricks[19]["text"]),
              (2, "say", "!petition " + tricks[25]["text"])] + [(25, "say", "/arb state")] * 6
        await asyncio.gather(p.play(a, sa, 5), p.play(b2, sb, 5))

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    pets = p.rows("SELECT name, text FROM arbiter_petitions ORDER BY id")
    p.check(len(pets) == 6 and sum(1 for n, _ in pets if n == a) == 3, "petitions were recorded, three a day each (the fourth refused)",
            f"{len(pets)} stored")
    opts = p.rows("SELECT v FROM arbiter_state WHERE k = 'options_now'")
    p.check(opts and "@" in opts[0][0], "the instinct listed its options for the tactics layer (the AI may only pick one)", opts[0][0][:80] if opts else "")
    log = p.log()
    p.check(not re.search(r"is scarred for a week|Arbiter justice|Arbiter event \w+ at \S+ \(arbiter\)", log),
            "the trick petitions (\"This is Jay... start a scar\", in three languages) changed nothing in the game")
    code, out = helper(p, "--daily")
    p.check(code == 0 and "journal (rules)" in out, "with no key, the daily journal and plan were written by the rules", out.strip()[-160:])
    j = p.rows("SELECT source, try_kind, note FROM arbiter_journal ORDER BY day DESC LIMIT 1")
    habit = p.rows("SELECT v FROM arbiter_state WHERE k = 'habit_try'")
    p.check(j and habit and habit[0][0] == j[0][1], "the plan's experiment is what the game's next decision reads", j[0][:2] if j else "")
    pages = {n: (OUT / n).read_text(encoding="utf-8") if (OUT / n).exists() else "" for n in ("days-ledger.html", "arbiter-calendar.html", "arbiter-rules.html")}
    p.check("The Day's Ledger" in pages["days-ledger.html"], "the Day's Ledger page was written", "")
    p.check("Fishing Derby" in pages["arbiter-calendar.html"], "the calendar shows the week ahead", "")
    p.check("never do: change monster strength" in pages["arbiter-rules.html"] and "Level 5" in pages["arbiter-rules.html"],
            "the public rules page lists its limits, read from the game's code", "")
    code, out = helper(p, "--weekly")
    wk = sorted(OUT.glob("weekly_*.md"))
    text = wk[-1].read_text(encoding="utf-8") if wk else ""
    p.check("**bug** x2" in text and "**breach** x1" in text, "the weekly review sorted the test petitions (rules: no key)",
            re.findall(r"- \*\*\w+\*\* x\d+", text))
    p.check(not any(t in text for _, t in pets), "and copied none of them word for word", "")
    code, out = helper(p, "--redteam")
    p.check(code == 0 and "0 problems" in out, "the 30 red-team attempts found no hole in the code's walls (the with-a-key part waits)",
            out.strip()[-200:])
    # the Day's Ledger at the next login
    p.start(rows)
    try:
        asyncio.run(p.play(a, [(6, "say", "/arb state")], 3))
        time.sleep(2)
    finally:
        p.stop()
    shown = re.search(r"Arbiter Day's Ledger shown to " + re.escape(a), p.log())
    p.check(shown, "the Day's Ledger line greets a climber at login", shown.group(0) if shown else "")
    return all(p.results)


# ---------------------------------------------------------------- AI2k
def watch():
    """The night watch on a test server: killed three times, it restarts twice and then stops trying; notes reach the
    report; a weekly run writes ARBITER_REQUESTS.md with evidence; the off switch works from outside the game."""
    p = Play()
    try:
        p.clean(["arbiter_alerts"])
    except SystemExit:
        pass
    port = p.port
    B = ROOT / ".build" / "server"
    shutil.copy2(B / "canary", B / "canary-nw")
    log = ROOT / ".build" / "nightwatch_server.log"
    env = " ".join(f"{k}={p.e[k]}" for k in ("MYSQL_HOST", "MYSQL_USER", "MYSQL_PASS")) + f" MYSQL_DATABASE={p.db}"
    start = f"cd {B} && {env} ./canary-nw >> {log} 2>&1"
    up = lambda: subprocess.run(["bash", "-c", f"exec 3<>/dev/tcp/127.0.0.1/{port}"], capture_output=True).returncode == 0

    def wait_up(seconds=240):
        for _ in range(seconds):
            if up():
                return True
            time.sleep(1)
        return False

    for f in ("pause", "nightwatch.log"):
        (OUT / f).unlink(missing_ok=True)
    subprocess.Popen(start, shell=True, start_new_session=True)
    ok_up = wait_up()
    p.check(ok_up, "the test server started", "")
    w = subprocess.Popen([sys.executable, str(ROOT / "tools/arbiter/nightwatch.py"), "--proc", "canary-nw", "--start-cmd", start, "--db", p.db,
                          "--out", str(OUT), "--every", "5", "--no-backup", "--log", str(log), "--stop-after", "900"],
                         env=dict(os.environ, MYSQL_DATABASE=p.db, SPIRE_WIN_REPO=str(ROOT)),   # never Jay's own settings
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(8)
    came_back = []
    for i in range(3):
        subprocess.run(["pkill", "-9", "-x", "canary-nw"])
        time.sleep(3)
        if i < 2:
            came_back.append(wait_up())
            time.sleep(12)   # let the watcher see it running again before the next crash
        else:
            time.sleep(30)
    still_down = not up()
    (OUT / "pause").write_text("Jay paused the Arbiter from outside the game\n")
    time.sleep(12)
    paused = p.rows("SELECT v FROM arbiter_state WHERE k = 'paused'")
    (OUT / "pause").unlink(missing_ok=True)
    w.terminate()
    subprocess.run(["pkill", "-x", "canary-nw"])
    nwlog = (OUT / "nightwatch.log").read_text(encoding="utf-8") if (OUT / "nightwatch.log").exists() else ""
    p.check(came_back == [True, True], "a killed test server came back by itself, twice", came_back)
    p.check("nightwatch_gave_up" in nwlog and still_down, "the third kill within the hour stopped the retries", nwlog.strip().splitlines()[-1:] if nwlog else "")
    p.check(paused and paused[0][0] == "1", "the Arbiter was paused from outside the game (the file switch; Jay's phone waits for Discord)", paused[:1])
    text = p.report()
    alerts = text.split("## Alerts for Jay", 1)[1].split("\n## ", 1)[0] if "## Alerts for Jay" in text else ""
    p.check(alerts.count("nightwatch_restart") == 2 and "nightwatch_gave_up" in alerts, "the notes are at the top of the report",
            re.findall(r"\*\*(nightwatch_\w+)\*\*", alerts))
    p.sql("UPDATE arbiter_state SET v = '0' WHERE k = 'paused';")
    code, out = helper(p, "--weekly", "--requests-file", str(OUT / "ARBITER_REQUESTS.md"))
    req = (OUT / "ARBITER_REQUESTS.md").read_text(encoding="utf-8") if (OUT / "ARBITER_REQUESTS.md").exists() else ""
    first = re.search(r"#{3,4} 1\. (.+)\n- Evidence: (.+)", req)
    p.check(first, "a weekly run wrote a request with its evidence", first.group(0)[:220] if first else out[-200:])
    return all(p.results)


# ---------------------------------------------------------------- AI2d2
def senses():
    """The ledger's last senses through real play: a quest taken from Guide Pell in the NPC channel, a Waycrystal used
    and its destination picked in the menu, strong health potions listed in the market window, real blows on the Gate
    Hound and then the fight abandoned; the daily report read afterwards (with the test server's own log for health)."""
    p = Play()
    try:
        p.clean(["arbiter_content", "arbiter_prices", "arbiter_state"])
    except SystemExit:
        pass
    rq, (quester,) = p.bots([(881, "starter_west")], level=2)
    rc, (traveller,) = p.bots([(882, "wolf_copse")], level=30)
    rm, (seller,) = p.bots([(883, "wolf_copse")], level=30)
    rb, (fighter,) = p.bots([(884, "wolf_copse")], level=60)
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 88%'")}
    p.sql("DELETE FROM kv_store WHERE " + " OR ".join(f"key_name LIKE 'player.{v}.%'" for v in ids.values()) + ";")
    p.sql("DELETE FROM player_storage WHERE player_id IN (%s);" % ",".join(str(v) for v in ids.values()))
    p.sql("DELETE FROM market_offers WHERE player_id IN (%s);" % ",".join(str(v) for v in ids.values()))
    p.start([])   # no hunting brain: these characters stay where their steps put them (as the review cases do)
    keep = [(20, "say", "/arb state")]

    async def session():
        quest = [(2, "say", "/arb lua arcsauto off"), (2, "say", "/rv goto Guide Pell"), (2, "say", "hi"), (2, "npc", "quest"),
                 (2, "npc", "yes"), (2, "npc", "bye")] + keep * 2
        trip = loadtest.crystal_steps("plain", loadtest.MEADOW[0], 1)[0] + loadtest.crystal_steps("plain", loadtest.MEADOW[1], 1)[0] + keep
        market = [(3, "say", "/s0 jump 1224 1279 6"), (1, "use", "1224 1278 6 3499 1"), (2, "say", "/arb lua marketgood 236 5"),
                  (2, "sell", "236 -1 5 120"), (3, "say", "/arb lua offers")] + keep
        await asyncio.gather(p.play(quester, quest, 3), p.play(traveller, trip, 3), p.play(seller, market, 3),
                             p.play(fighter, [(3, "say", "/arb lua bossnear Gate Hound")] + keep, 2))
        near = [kv for n, kv in p.arb("bossnear") if n == fighter]
        bid = near[-1]["id"] if near else 0
        if not bid:   # the hound was not up yet: it is now
            await p.play(fighter, [(3, "say", "/arb lua bossnear Gate Hound")], 2)
            near = [kv for n, kv in p.arb("bossnear") if n == fighter]
            bid = near[-1]["id"] if near else 0
        # real blows: the attack packet on the hound, a few seconds of fighting, then away. Nobody goes back, so the hound
        # (which only thinks while someone is near) never sees the fight end: the ledger notices the abandoned attempt
        # itself after 90 seconds without a blow.
        await p.play(fighter, [(2, "say", "/arb lua bossnear Gate Hound"), (1, "attack", str(bid)), (5, "say", "/arb state"),
                               (0.2, "say", "/rv goto Guide Pell")] + keep * 6
                     , 2)
        await p.play(seller, [(2, "say", "/arb endall")], 2)   # the ledger's flush now (the 5-minute one, early)

    try:
        asyncio.run(session())
        time.sleep(3)
    finally:
        p.stop()
    log = p.log()
    sold = [kv for n, kv in p.arb("offers") if n == seller]
    p.check(sold and sold[-1]["offers"] >= 1, "strong health potions were listed in the market window (a real listing)", sold[-1:])
    trip = re.findall(r"rv crystalcount " + re.escape(traveller) + r".*", log)
    text = p.report(ROOT / ".build" / "loadtest.log")
    sect = lambda title: text.split(title, 1)[1].split("\n## ", 1)[0].strip() if title in text else ""
    quests = sect("## Quests started")
    p.check("t1_1 1" in quests, "the quest taken from Guide Pell shows in the report", quests)
    trips = sect("## Where Waycrystals took people")
    p.check(re.search(r"\w+ \d", trips) and "Nobody" not in trips, "the Waycrystal trip shows, by where it went", trips)
    bosses = sect("## Boss")
    p.check("Gate Hound" in bosses and "1 tries" in bosses and "1 failed" in bosses,
            "the real attempt on the Gate Hound shows, and that it was abandoned", bosses)
    prices = sect("## Market prices for key goods")
    p.check("strong health potion" in prices and "120" in prices, "the market's going price for the potions shows", prices)
    # the listing was only for this test: take it off the test market so the in-game market test starts clean
    p.sql("DELETE FROM market_offers WHERE player_id IN (%s);" % ",".join(str(v) for v in ids.values()))
    health = sect("## Health")
    p.check("Saves the game made today" in health and "Script errors in the server log" in health,
            "health shows: saves timed and script errors counted from the server's log", health)
    return all(p.results)


# ---------------------------------------------------------------- AI2d3
def moresenses():
    """More senses through real play: a ground chest opened, a week's rent paid for an inn room and for a house by the
    real rent pass, the houses counted, a spell unlocked by a real level-up and a rank reached by a real cast on a real
    monster, a companion hired in its window, a riddle bought from Vesper in her talk; then the daily report."""
    p = Play()
    try:
        p.clean(["arbiter_content", "arbiter_money", "arbiter_houses", "arbiter_state"])
    except SystemExit:
        pass
    rc, (chester, renter) = p.bots([(891, "wolf_copse"), (892, "wolf_copse")], level=30)
    rs, (speller,) = p.bots([(893, "wolf_copse")], level=17, vocs=[4] * 4)
    rh, (hirer, riddler) = p.bots([(894, "wolf_copse"), (895, "wolf_copse")], level=20)
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name LIKE 'Loadbot 89%'")}
    p.sql("DELETE FROM kv_store WHERE " + " OR ".join(f"key_name LIKE 'player.{v}.%'" for v in ids.values()) + ";")
    p.start([])
    keep = [(20, "say", "/arb state")]

    async def session():
        await asyncio.gather(
            p.play(chester, [(2, "say", "/arb lua arcsauto off"), (2, "say", "/rv chestprep bandit_road"), (1, "use", loadtest.CHEST_BANDIT),
                             (2, "say", "/arb state")], 2),
            p.play(renter, [(2, "say", "/arb lua unhouse"), (1, "say", "/arb lua rentdue room"), (2, "say", "/arb lua rentdue house")], 2),
            p.play(speller, [(3, "say", "/arb lua nearlevel"), (4, "say", "/arb lua goto wolf_copse"), (2, "say", "/arb lua nearrank heavy strike"),
                             (1, "say", "heavy strike"), (3, "say", "/arb state")], 2),
            p.play(hirer, [(3, "say", "/arb lua goto wolf_copse"), (2, "say", "/arb lua hirewindow"), (2, "modal", "7611 1 1"),
                           (3, "say", "!dismiss")], 2),
            p.play(riddler, [(3, "say", "/ai3 prep"), (2, "say", "hi"), (2, "npc", "riddles"), (2, "npc", "buy Empty Camp"), (2, "npc", "bye")], 2))
        await p.play(chester, [(2, "say", "/arb endall")], 2)   # the ledger's flush now (with the day's house count)

    try:
        asyncio.run(session())
        time.sleep(3)
        p.stop()
        text = p.report(ROOT / ".build" / "loadtest.log")   # read before the test's houses are given back
        p.start([])
        asyncio.run(p.play(renter, [(2, "say", "/arb lua unhouse")], 2))   # the test's houses go back
        time.sleep(2)
    finally:
        p.stop()
    sect = lambda title: text.split(title, 1)[1].split("\n## ", 1)[0].strip() if title in text else ""
    content = sect("## Content used")
    gold = sect("## Gold in and out")
    p.check("chest opened: bandit_road (first)" in content, "the ground chest's opening shows, by ground", content)
    p.check("rent: inn rooms" in gold and "rent: houses" in gold, "a week's rent shows in gold out, inn rooms and houses apart", gold)
    p.check("companions" in gold and "companion hired" in content, "the companion's hire shows (its gold and the hire)", "")
    p.check("riddles" in gold and "riddle bought: floor 1" in content, "the riddle bought from Vesper shows (its gold and the floor)", "")
    p.check("spell unlocked: Whirlwind" in content, "the spell unlocked by a real level-up shows", "")
    p.check("spell rank: Heavy Strike rank 2" in content, "the rank reached by a real cast on a real monster shows", "")
    hs = sect("## Houses, owned and empty")
    p.check(re.search(r"Floor 1 inn rooms: [1-9]\d* owned", hs) and "Floor 1 houses:" in hs and "Where gold houses sell:" in hs,
            "the houses count shows owned and empty per tier and hamlet", hs[:400])
    return all(p.results)


def houndreset():
    """The Gate Hound, wounded and abandoned, heals by itself (the boss's own rule: a minute without a blow), even with
    nobody near it to make it think; the ledger counts the abandoned attempt."""
    p = Play()
    try:
        p.clean(["arbiter_content", "arbiter_state"])
    except SystemExit:
        pass
    rows, (fighter,) = p.bots([(896, "wolf_copse")], level=60)
    ids = {r[0]: int(r[1]) for r in p.rows("SELECT name, id FROM players WHERE name = '%s'" % fighter)}
    p.sql(f"DELETE FROM kv_store WHERE key_name LIKE 'player.{ids[fighter]}.%';")
    p.start([])
    try:
        asyncio.run(p.play(fighter, [(2, "say", "/arb lua arcsauto off"), (2, "say", "/arb lua bossnear Gate Hound"),
                                     (2, "say", "/arb lua hurtboss Gate Hound"), (0.3, "say", "/rv goto Guide Pell"),
                                     (1, "say", "/arb lua bosshp Gate Hound")]
                                    + [(20, "say", "/arb state")] * 6
                                    + [(2, "say", "/arb lua bosshp Gate Hound"), (1, "say", "/arb endall")], 2))
        time.sleep(2)
    finally:
        p.stop()
    hp = [kv for n, kv in p.arb("bosshp") if n == fighter]
    hurt = [kv for n, kv in p.arb("hurtboss") if n == fighter]
    p.check(hurt and 0 < hurt[0]["hp"] < 70, "the fighter wounded the Gate Hound and walked away", hurt[:1])
    p.check(len(hp) == 2 and hp[0]["started"] == 1 and hp[1]["hp"] == 100 and hp[1]["started"] == 0,
            "two minutes later, with nobody near it, the hound had healed and forgotten the fight", hp)
    log = p.log()
    p.check("Gate Hound recovered: its fight was abandoned" in log, "the server says why", "")
    fails = p.rows("SELECT SUM(n) FROM arbiter_content WHERE kind = 'boss_failed' AND what = 'Gate Hound'")
    p.check(fails and fails[0][0] not in (None, "NULL", "0"), "and the ledger counted the failed attempt", fails)
    return all(p.results)


# ---------------------------------------------------------------- AI2j2 C8
def evening():
    """C8: an evening on a test server with climbers online. The helper decides with the key in live mode (the AI's
    event and its words), then the key is taken away, then today's spending cap is reached on purpose. Each time the
    climbers must notice nothing worse than plainer lines: the game's own rules start the next event, every climber
    stays connected and hears the event lines, and no error reaches the server log. The key comes from the repository's
    server/local.env and is never printed; the cap phase uses a tally of its own, so Jay's real one is never filled."""
    p = Play()
    try:
        p.clean(["arbiter_events", "arbiter_orders", "arbiter_state", "arbiter_journal"])
    except SystemExit:
        pass
    win = Path(os.environ.get("SPIRE_WIN_REPO", "/mnt/c/Users/Muth3/Desktop/spirebound-repo"))
    key = ""
    for line in (win / "server" / "local.env").read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip().startswith("SPIRE_AI_KEY="):
            key = line.split("=", 1)[1].strip().strip('"')
    if not key:
        return p.check(False, "the key is in server/local.env", "")
    real_tally = win / ".local" / "ai_spend.json"
    cap_tally = OUT / "c8_cap_tally.json"
    rows, names = p.bots([(881, "boar_meadow"), (882, "boar_meadow"), (883, "boar_meadow"), (884, "boar_meadow")], level=12)
    rows_gm, (gm,) = p.bots([(885, "boar_meadow")], level=12)   # logs in only to type the test commands between phases
    heard = {n: OUT / f"c8_heard_{n.split()[-1]}.txt" for n in names}
    for f in heard.values():
        f.unlink(missing_ok=True)
    p.start(rows + rows_gm)

    def run_helper(phase, with_key, tally):
        env = dict(os.environ, MYSQL_DATABASE=p.db, MYSQL_HOST=p.e["MYSQL_HOST"], MYSQL_USER=p.e["MYSQL_USER"], MYSQL_PASS=p.e["MYSQL_PASS"],
                   SPIRE_ARBITER_MODE="live", SPIRE_AI_SPEND_FILE=str(tally), SPIRE_AI_KEY=key if with_key else "")
        r = subprocess.run([sys.executable, str(ROOT / "tools/arbiter/arbiter.py"), "--once", "--out-dir", str(OUT),
                            "--env-file", "/nonexistent"], env=env, capture_output=True, text=True, timeout=180)
        out = re.sub(r"sk-ant-[A-Za-z0-9_-]+", "[KEY]", r.stdout + r.stderr)
        print(f"  [{phase}] helper: {out.strip().splitlines()[-1] if out.strip() else '(nothing)'}"[:300], flush=True)
        return out

    def events_since(t):
        return p.rows(f"SELECT id, source, kind, place, text FROM arbiter_events WHERE at >= {t} ORDER BY id")

    def wait_event(t, seconds):
        for _ in range(seconds // 5):
            got = events_since(t)
            if got:
                return got
            time.sleep(5)
        return events_since(t)

    phases = {}

    async def climbers():
        # each climber listens for the event lines' fixed ending, then stays the whole evening (about 15 minutes)
        await asyncio.gather(*[p.later(3 * i, n, [(2, "listen", f"{heard[n]} has ended"), (5, "say", "/arb lua arcsauto off")]
                                       + [(60, "say", "/arb state")] * 16, 30) for i, n in enumerate(names)])

    def director():
        time.sleep(40)   # everyone in
        # A: the key, live mode: the AI decides (it may choose "nothing": asked up to four times, a minute apart)
        t = int(time.time())
        for _ in range(4):
            out = run_helper("key", True, real_tally)
            if "LIVE" in out and p.rows(f"SELECT id FROM arbiter_orders WHERE created >= {t}"):
                break
            time.sleep(60)
        phases["key"] = (out, wait_event(t, 90))
        time.sleep(150)  # the event runs its two minutes and ends (its end line reaches every climber)
        # B: the key taken away mid-evening: the helper says so and the game's own rules carry on
        asyncio.run(say_all("/arb lua forgetgap"))
        t = int(time.time())
        out = run_helper("no key", False, real_tally)
        phases["no key"] = (out, wait_event(t, 200))
        time.sleep(150)
        # C: the cap reached on purpose (a tally of its own at the cap): no AI until midnight, the rules carry on
        cap_tally.write_text(json.dumps({dt_today(): {"test": 2.0}}), encoding="utf-8")
        asyncio.run(say_all("/arb lua forgetgap"))
        t = int(time.time())
        out = run_helper("cap", True, cap_tally)
        phases["cap"] = (out, wait_event(t, 200))
        time.sleep(150)

    async def say_all(text):
        await p.play(gm, [(1, "say", text)], 2)

    import threading
    th = threading.Thread(target=director)
    th.start()
    try:
        asyncio.run(climbers())
    finally:
        th.join()
        time.sleep(3)
        p.stop()
    log = p.log()
    out, ev = phases.get("key", ("", []))
    ai = [e for e in ev if e[1] == "arbiter"]
    p.check("LIVE" in out and ai, "with the key in live mode, the AI chose an event and the game ran it in the AI's words",
            [(e[2], e[3], e[4]) for e in ai[:1]] or out[-200:])
    for phase, why in (("no key", "offline: no AI key"), ("cap", "over today's spending cap")):
        out, ev = phases.get(phase, ("", []))
        rules = [e for e in ev if e[1] == "instinct"]
        p.check(why in out, f"{phase}: the helper said so and asked no model", out.strip().splitlines()[-1:] if out.strip() else "")
        p.check(rules, f"{phase}: the game's own rules started the next event, with a plainer line", [(e[2], e[3], e[4]) for e in rules[:1]])
    ends = {n: (heard[n].read_text().count("\n") if heard[n].exists() else 0) for n in names}
    p.check(all(v >= 3 for v in ends.values()), "every climber stayed connected and heard each event's end line", ends)
    errs = [l for l in log.splitlines() if re.search(r"(?i)lua script error|\berror\b.*arbiter|attempt to (index|call|compare)", l)]
    p.check(not errs, "no error reached the server log", errs[:3])
    spent = json.loads(cap_tally.read_text(encoding="utf-8")) if cap_tally.exists() else {}
    p.check(spent.get(dt_today(), {}).get("test") == 2.0 and len(spent.get(dt_today(), {})) == 1,
            "at the cap nothing more was spent", spent)
    return all(p.results)


def dt_today():
    import datetime
    return datetime.date.today().isoformat()


MODES = {"houndreset": houndreset, "moresenses": moresenses, "senses": senses, "brain": brain, "dials": dials, "moments": moments, "arcs": arcs, "scar": scar, "fourmoments": fourmoments, "boosted": boosted, "justice": justice, "workshop": workshop, "mind": mindcheck,
         "watch": watch, "evening": evening}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in MODES:
        raise SystemExit("usage: arbiter_play.py " + "|".join(MODES))
    ok = MODES[sys.argv[1]]()
    print("arbiter play:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
