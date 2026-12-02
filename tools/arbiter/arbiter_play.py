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
import os
import re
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

    def bots(self, plan, level):
        """plan: [(index, ground)] at one level. Returns the character names."""
        rows, logins = loadtest.make_bots(self.e, self.db, plan, level=level)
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

    def report(self):
        OUT.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, MYSQL_DATABASE=self.db, MYSQL_HOST=self.e["MYSQL_HOST"], MYSQL_USER=self.e["MYSQL_USER"],
                   MYSQL_PASS=self.e["MYSQL_PASS"])
        r = subprocess.run([sys.executable, str(ROOT / "tools/arbiter/arbiter.py"), "--report", "--out-dir", str(OUT),
                            "--env-file", "/nonexistent"], env=env, capture_output=True, text=True)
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
        jobs = [p.play(hunters[0], [(4, "say", "/arb state"), (2, "say", "/arb pay 250"), (200, "say", "/arb state")], 240),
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


MODES = {"brain": brain}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in MODES:
        raise SystemExit("usage: arbiter_play.py " + "|".join(MODES))
    ok = MODES[sys.argv[1]]()
    print("arbiter play:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
