#!/usr/bin/env python3
"""Q178 through the real game path, on a TEST copy of the server (never the live one): does a floor pay what
tools/balance.py says, and does climbing pay?

  1. Every kill: a character of the level kills one real monster of each ordinary kind of the lower and the upper floor;
     the experience that arrives must be the monster's own times the level's stage and the rested bonus.
  2. A hunt: one Ranger of the level (it shoots: a sword never reaches the kinds that
     keep their distance) on each solo ground of both floors, hunting for some minutes with the load
     test's brain (scripts/spirebound/dev_loadbot.lua: it walks, chases and hits at the model's damage). What each earned
     an hour is set beside the model's figure for the kinds it lives among, and the two floors against each other.

    python3 tools/climb_play.py [--floor 3] [--level 62] [--minutes 10]
        needs a built .build/server pointing at a test database (as tools/loadtest.py); --floor is the upper floor
"""
from __future__ import annotations

import argparse
import asyncio
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "tools", ROOT / "maps"):
    sys.path.insert(0, str(p))

import balance  # noqa: E402
import loadbot  # noqa: E402
from loadtest import WILDS, Server, config_value, env, make_bots, sql  # noqa: E402

OPENER, FIRST_HUNTER = 970, 971
RANGER = 3
TIRED = 2300          # minutes of stamina: under 39 hours, so no rested bonus muddies the hunt


def solo_grounds(n):
    """Floor n's solo grounds: id, title, first spot and its surface kinds with how many of each stand there."""
    out, text = [], WILDS.read_text(encoding="utf-8")
    for block in re.split(r"\n\t(?=\{ id = \")", text):
        m = re.match(r'\{ id = "(f%d_\w+)", title = "([^"]+)", type = "(\w+)"' % n, block)
        if not m or m.group(3) in ("group", "large"):
            continue
        kinds, spots = {}, []
        for x, y, z, grp in re.findall(r"\{ n = \d+, loop = \"\w+\", x = (\d+), y = (\d+), z = (\d+), group = \{(.*?)\} \}", block):
            if z == "7":
                spots.append((int(x), int(y), int(z)))
                for name, k in re.findall(r'\{ "([^"]+)", (\d+)', grp):
                    kinds[name] = kinds.get(name, 0) + int(k)
        out.append(dict(id=m.group(1), title=m.group(2), kinds=kinds, start=spots[0]))
    return out


def fold(voc, level):
    """The fold multiplier of a class at a level, from the generated table the game reads."""
    text = (ROOT / "server/data-spirebound/lib/spirebound/fold_data.lua").read_text(encoding="utf-8")
    row = re.search(r"\[%d\] = \{ (\{.*\}) \}," % voc, text).group(1)
    return [float(m) for lv, m in re.findall(r"\{ (\d+), ([\d.]+) \}", row) if int(lv) <= level][-1]


async def run(upper, level, minutes, again=False):
    e, db = env(), config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    if again:       # only read the last run's log again
        monsters, floors, *_ = balance.load_game()
        srv = Server.__new__(Server)
        srv.log, srv.pos, srv.lines = ROOT / ".build" / "loadtest.log", 0, []
        return report(srv, upper, level, minutes, monsters, floors, [])
    port = int(config_value("gameProtocolPort") or 7172)
    monsters, floors, *_ = balance.load_game()
    lower, grounds, ids, kinds = layout(upper, floors)
    sql(e, db, "DELETE FROM players WHERE name IN (%s);" % ", ".join(f"'Loadbot {i:03d}'" for i in ids))
    _rows, logins = make_bots(e, db, [(i, "starter_west") for i in ids], level=level, vocs=[RANGER] * 4)
    # the game multiplies what a class deals to monsters (lib/spirebound/fold.lua); divided out here, so the hunters deal
    # the model's own damage and only the hunting itself is measured
    dps = balance.dps(level) / fold(RANGER, level)
    plan = []
    for i, g in zip(ids[1:], grounds):
        plan.append(f"Loadbot {i:03d};{g['id']};{dps:.1f}")
        x, y, z = g["start"]
        sql(e, db, f"UPDATE players SET posx = {x}, posy = {y}, posz = {z}, stamina = {TIRED} WHERE name = 'Loadbot {i:03d}';")
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("\n".join(plan) + "\n")
    srv = Server(e, plan_file)
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (see .build/loadtest.log)")
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    kill_script = [(3, "say", f"/ec open {upper}"), (1, "say", "/rv mode normal"), (1, "say", "/ec exp")]
    kill_script += [(2, "say", f"/rv xp {c}") for _n, c in kinds] + [(2, "say", "/ec exp")]
    hunt_script = [(20, "say", "/ec exp"), (minutes * 60, "say", "/ec exp")]
    try:
        await loadbot.Bot(logins[0][0], logins[0][1], "127.0.0.1", port, stats, kill_script).run(2)
        tasks = []
        for name, token, _g in logins[1:]:
            tasks.append(asyncio.create_task(loadbot.Bot(name, token, "127.0.0.1", port, stats, hunt_script).run(5)))
            await asyncio.sleep(1)
        await asyncio.gather(*tasks)
        await loadbot.Bot(logins[0][0], logins[0][1], "127.0.0.1", port, stats, [(3, "say", "/ec reset")]).run(2)
    finally:
        srv.stop()
    return report(srv, upper, level, minutes, monsters, floors, stats["errors"])


def layout(upper, floors):
    lower = upper - 1
    grounds = [dict(g, floor=n) for n in (lower, upper) for g in solo_grounds(n)]
    return (lower, grounds, [OPENER] + [FIRST_HUNTER + i for i in range(len(grounds))],
            [(n, c) for n in (lower, upper) for c in floors[n]["camp"]])


def report(srv, upper, level, minutes, monsters, floors, errors):
    lower, grounds, ids, kinds = layout(upper, floors)
    srv.poll_log()
    gained, exps = [], {}
    for t, line in srv.lines:
        m = re.search(r"rv xp Loadbot %03d gained=(\d+)" % OPENER, line)
        if m:
            gained.append(int(m.group(1)))
        m = re.search(r"ec exp (Loadbot \d+) level=(\d+) exp=(\d+) stamina=(\d+)", line)
        if m:
            exps.setdefault(m.group(1), []).append((t, *map(int, m.groups()[1:])))
    if not any(f"ec open Loadbot {OPENER:03d} floor={upper} open=1" in line for _t, line in srv.lines):
        print(f"FAIL  Floor {upper} did not open on the test copy: the floor guard would send every hunter back to town")
        return False
    text = srv.log.read_text(errors="replace").split("] ec reset ")[0]      # after the reset the floors are sealed again
    sent = text.count("was sent back")
    if sent:
        print(f"FAIL  the floor guard sent the hunters back {sent} times")
        return False
    ok = len(gained) == len(kinds)
    if not ok:
        print(f"FAIL  {len(gained)} of {len(kinds)} kills were read")
    stamina = exps.get(f"Loadbot {OPENER:03d}", [(0, 0, 0, 0)])[0][3]
    rested = stamina > 39 * 60
    print(f"1. One kill of each at level {level} ({'rested, 1.5 times' if rested else 'not rested'}; the level's stage is {balance.stage(level)})")
    for (n, c), got in zip(kinds, gained):
        want = monsters[c]["xp"] * balance.real_stage(level, rested)
        good = abs(got - want) <= max(2, want * 0.01)
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  Floor {n} {c}: {got} experience (the table: {want:.0f})")
    print(f"2. A hunt of {minutes} minutes at level {level}, not rested, experience an hour")
    per = {lower: [], upper: []}
    for i, g in zip(ids[1:], grounds):
        rows = exps.get(f"Loadbot {i:03d}", [])
        if len(rows) < 2:
            print(f"  FAIL  {g['title']}: the hunter was not read ({len(rows)} lines)")
            ok = False
            continue
        (_t0, _l0, x0, _s0), (_t1, l1, x1, _s1) = rows[0], rows[-1]
        real = (x1 - x0) / (minutes / 60)        # between the two readings, which the hunter's own script spaces
        total = sum(g["kinds"].values())
        hp = sum(monsters[k]["hp"] * c for k, c in g["kinds"].items()) / total
        xp = sum(monsters[k]["xp"] * c for k, c in g["kinds"].items()) / total
        model = xp * balance.kills_per_hour(hp, level) * balance.stage(level)
        per[g["floor"]].append((real, model))
        print(f"        Floor {g['floor']} {g['title']}: {real:,.0f} (the model: {model:,.0f}, {real / model:.0%}); level {l1} at the end")
    avg = {n: [sum(r[k] for r in v) / len(v) for k in (0, 1)] for n, v in per.items() if v}
    if len(avg) == 2:
        for n in (lower, upper):
            print(f"  Floor {n} on average: {avg[n][0]:,.0f} an hour, the model {avg[n][1]:,.0f}")
        ratio, want = avg[upper][0] / avg[lower][0], avg[upper][1] / avg[lower][1]
        good = ratio > 1
        ok = ok and good
        print(f"  {'PASS' if good else 'FAIL'}  Floor {upper} pays {ratio:.2f} times Floor {lower} (the model {want:.2f}; it must be over 1)")
    if errors:
        print("client notes:", *errors[:5], sep="\n  ")
    print("climb play:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--floor", type=int, default=3)
    ap.add_argument("--level", type=int, default=62)
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--again", action="store_true", help="read the last run's log again, without playing")
    a = ap.parse_args()
    sys.exit(0 if asyncio.run(run(a.floor, a.level, a.minutes, a.again)) else 1)
