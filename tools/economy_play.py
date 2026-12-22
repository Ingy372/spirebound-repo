#!/usr/bin/env python3
"""J5b: Floor 2's economy through the real game path, on a TEST copy of the server (never the live one).

A level-45 Ranger logs in over the real protocol (tools/loadbot.py), and through the game's own code (test-only
commands, scripts/spirebound/dev_economy.lua):
  1. gathers: kills real Horned Grazers and Herd Bulls on the Grazing Downs until their loot rolls (autoloot) have put
     4 grazer horns and 3 herd bull hides in its backpack;
  2. crafts: asks Quartermaster Tavish of Highrest to "craft" "strong health potions" (3 hides, 2 horns and the fee);
  3. sells: opens Outfitter Rhosyn's shop and sells the 2 horns left.
Every number it checks against comes from the generators (tools/economy_floor2.py, tools/floor2_monsters.py).

    python3 tools/economy_play.py          (needs a built .build/server pointing at a test database, as loadtest.py)
"""
from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "tools", ROOT / "maps"):
    sys.path.insert(0, str(p))

import loadbot  # noqa: E402
from loadtest import Server, config_value, env, make_bots, sql  # noqa: E402

HORN, HIDE, HPPOT = 12312, 10307, 236
CHAR = "Loadbot 990"


def lines_of(srv):
    out = []
    for _t, line in srv.lines:
        m = re.search(r"\[LOADTEST\] ec (\w+) (Loadbot \d+)(.*)", line)
        if m and m.group(2) == CHAR:
            out.append((m.group(1), {k: (int(v) if re.fullmatch(r"-?\d+", v) else v) for k, v in re.findall(r"(\w+)=(\S+)", m.group(3))}))
    return out


def check(lines):
    import economy_floor2 as e2
    from highrest_people import QUARTERMASTER, OUTFITTER
    recipe = next(r for r in e2.RECIPE_ROWS if r["say"] == "strong health potions")
    horn_price = e2.NPC_PRICE["grazer horn"]
    by = {}
    for what, kv in lines:
        by.setdefault(what, []).append(kv)
    prep = by["prep"][0]
    g_horn, g_hide = by["gather"][0], by["gather"][1]
    before_craft, after_craft, after_sale = by["state"][0], by["state"][1], by["state"][2]
    total = lambda s: s["gold"] + s["bank"]   # noqa: E731
    results = [
        ("Floor 2 open on the test copy", prep["floortwo"] == 1, f"floortwo={prep['floortwo']}"),
        ("gathered 4 grazer horns from real Horned Grazers", g_horn["have"] >= 4, f"{g_horn['have']} horns in {g_horn['kills']} kills"),
        ("gathered 3 herd bull hides from real Herd Bulls", g_hide["have"] >= 3, f"{g_hide['have']} hides in {g_hide['kills']} kills"),
        (f"{QUARTERMASTER} crafted {recipe['label']}",
         after_craft["hppot"] - before_craft["hppot"] == recipe["count"] and before_craft["hide"] - after_craft["hide"] == 3
         and before_craft["horn"] - after_craft["horn"] == 2 and total(before_craft) - total(after_craft) == recipe["gold"],
         f"potions {before_craft['hppot']} -> {after_craft['hppot']}, hides {before_craft['hide']} -> {after_craft['hide']}, "
         f"horns {before_craft['horn']} -> {after_craft['horn']}, gold {total(before_craft)} -> {total(after_craft)} (fee {recipe['gold']})"),
        (f"{OUTFITTER} bought the 2 horns left at {horn_price} each",
         after_craft["horn"] - after_sale["horn"] == 2 and total(after_sale) - total(after_craft) == 2 * horn_price,
         f"horns {after_craft['horn']} -> {after_sale['horn']}, gold {total(after_craft)} -> {total(after_sale)}"),
    ]
    return results, by


async def run():
    from highrest_people import QUARTERMASTER, OUTFITTER
    e = env()
    db = config_value("mysqlDatabase")
    if not db or db == "spirebound":
        raise SystemExit("refusing: the built server must use a test database, not the game's")
    port = int(config_value("gameProtocolPort") or 7172)
    sql(e, db, f"DELETE FROM players WHERE name = '{CHAR}';")
    _rows, logins = make_bots(e, db, [(990, "starter_west")], level=45, vocs=[3] * 4)
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("")
    srv = Server(e, plan_file)
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (see .build/loadtest.log)")
    script = [(3, "say", "/ec prep"),
              (2, "say", f"/ec gather Horned Grazer|{HORN}|4;Herd Bull|{HIDE}|3 @ {QUARTERMASTER}"),
              (20, "say", "/ec wait"), (20, "say", "/ec wait"), (20, "say", "/ec wait"), (20, "say", "/ec wait"),
              (20, "say", "/ec wait"), (20, "say", "/ec wait"), (5, "say", f"/ec goto {QUARTERMASTER}"),
              (2, "say", "hi"), (2, "say", "/ec state"), (1, "npc", "craft"), (2, "npc", "strong health potions"),
              (2, "say", "/ec state"), (1, "npc", "bye"),
              (2, "say", f"/ec goto {OUTFITTER}"), (2, "say", "hi"), (2, "npc", "trade"), (2, "npcsell", f"{HORN} 2"),
              (2, "say", "/ec state"), (1, "npc", "bye"), (1, "say", "/ec reset")]
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    try:
        await loadbot.Bot(CHAR, logins[0][1], "127.0.0.1", port, stats, script).run(3)
        await asyncio.sleep(2)
    finally:
        srv.stop()
    srv.poll_log()
    if stats["errors"]:
        print("client notes:", *stats["errors"][:5], sep="\n  ")
    lines = lines_of(srv)
    try:
        results, _by = check(lines)
    except (KeyError, IndexError) as err:
        print(f"FAIL  missing log lines ({err!r}): {lines}")
        return False
    ok = True
    for name, good, detail in results:
        ok = ok and good
        print(f"{'PASS' if good else 'FAIL'}  {name}: {detail}")
    print("economy play:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(run()) else 1)
