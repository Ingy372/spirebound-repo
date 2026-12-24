#!/usr/bin/env python3
"""Each Floor 2 class ground hunted by its own class, and Bullrun Canyon by a party of three, in the real game client
(R13b, 2026-12-23). A walk through a ground proves little (round 8's Gully walk took under 3 minutes): here the hunter
stays and fights at every corner, several times over, and is never healed by a test command once it is inside.

    set SPIRE_CLIENT_SET=r13b        a test server of its own, never Jay's (tools/autopilot.py has its ports)
    python tools/ground_hunt.py flats [--runs 3] [--seconds 150] [--level 40]
    python tools/ground_hunt.py gully | mesa | canyon
                                 [--home]            walks home with potions left, by the night testers' rule (go_home)
    python tools/ground_hunt.py canyon_sw | canyon_se --home      the canyon's two southern corners
    python tools/ground_hunt.py ridge_arcanist | ridge_mystic | quarry_arcanist | quarry_mystic      Floor 1 (NR16, NF2)

The hunter: the ground's middle level, Floor 2's class weapon and armour, skills between the raid tool's estimates for
levels 30, 45 and 55 (tools/raid_play.py SKILLS_*), and a hunting trip's potions. PASS: no death in any run.
Floor 1's hunters are what the night testers count as a real player of the level (nightrun/prove.py real_player): its
Armoury pieces, its trip's potions (casters 4 health and 70 mana, Jay's caster rule), trained magic level
(FLOOR1_MAGIC), and the class weapon at tier 2 (level 20) or 3 (level 28).
Results: .local/r13b/<ground>_<run>_<tag>.txt (the client's own log) and one line a run on screen.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT / "tools", ROOT / "maps"):
    sys.path.insert(0, str(_p))
import autopilot as AP  # noqa: E402
import raid_play as RP  # noqa: E402

OUT = ROOT / ".local" / "r13b"
DB = "spirebound_r13b"
# item ids: 266 health, 236 strong health (Vanguard and Ranger only), 237 strong mana
SUPPLY = {4: [(236, 80), (237, 40)], 3: [(236, 80), (237, 80)], 1: [(266, 80), (237, 200)], 2: [(266, 80), (237, 150)]}
GROUNDS = {
    "flats": dict(level=40, gate=(2227, 1249, 7), team=[("r13fl", "Pilot Arcanist", "autopilot", 1)],
                  spots=["camp_f2_flats", "crowd_f2_flats_nw_3", "crowd_f2_flats_ne_3", "crowd_f2_flats_se_3",
                         "crowd_f2_flats_sw_2"]),
    "gully": dict(level=48, gate=(2265, 1239, 7), team=[("r13gu", "Pilot Healer", "autopilot3", 2)],
                  spots=["camp_f2_gully", "crowd_f2_gully_nw_2", "crowd_f2_gully_ne_2", "crowd_f2_gully_se_2",
                         "crowd_f2_gully_sw_3"]),
    "mesa": dict(level=52, gate=(2230, 1064, 7), team=[("r13me", "Pilot Scout", "autopilot2", 3)],
                 spots=["camp_f2_mesa", "crowd_f2_mesa_nw_3", "crowd_f2_mesa_nw_1", "crowd_f2_mesa_se_3",
                        "crowd_f2_mesa_sw_2"]),
    "canyon": dict(level=56, gate=(2127, 1092, 7),
                   team=[("r13ta", "Pilot Vanguard", "autopilot", 4), ("r13ra", "Pilot Ranger", "autopilot", 3),
                         ("r13he", "Pilot Healer", "autopilot3", 2)],   # the smallest party it is posted for (3 or 4)
                   spots=["camp_f2_canyon", "crowd_f2_canyon_nw_3", "crowd_f2_canyon_ne_3", "crowd_f2_canyon_se_3",
                          "crowd_f2_canyon_sw_2"]),
}
# the canyon's southern corners, each in trips of its own so that its potions and gold are its own (the lead, 2026-12-24).
# The spots' names go by the camp's bearings, not the compass: "nw_3" and "ne_3" above are the west middle and the
# north-west, and "sw_3" is the south-west's thick of it; the true south-east corner is "se_1"
GROUNDS["canyon_sw"] = dict(GROUNDS["canyon"], spots=["camp_f2_canyon", "crowd_f2_canyon_sw_3"])
GROUNDS["canyon_se"] = dict(GROUNDS["canyon"], spots=["camp_f2_canyon", "crowd_f2_canyon_se_1", "loop_f2_canyon_se"])
# Floor 1, levels 20 to 30 (NR16, NF2): the solo routes on the surface only; the caves below are for parties. Every spot
# round the ground's outer ring, where the monsters stand
_RIDGE = dict(real=True, level=20, gate=(1347, 1058, 7), spots=["camp_smugglers_ridge"] + [
    f"crowd_smugglers_ridge_{k}" for k in ("a_3", "d_2", "d_1", "b_3", "c_3")])
_QUARRY = dict(real=True, level=28, gate=(1237, 1136, 7), spots=["camp_old_quarry"] + [
    f"crowd_old_quarry_{k}" for k in ("a_3", "d_1", "d_2", "b_3", "b_1")])
for _g, _d in (("ridge", _RIDGE), ("quarry", _QUARRY)):
    GROUNDS[_g + "_arcanist"] = dict(_d, team=[("r13fl", "Pilot Sage", "autopilot2", 1)])
    GROUNDS[_g + "_mystic"] = dict(_d, team=[("r13gu", "Pilot Healer", "autopilot3", 2)])


def skills(voc, level):
    marks = sorted(RP.SKILLS_AT)
    lo = max([m for m in marks if m <= level], default=marks[0])
    hi = min([m for m in marks if m >= level], default=marks[-1])
    a, b = RP.SKILLS_AT[lo][voc], RP.SKILLS_AT[hi][voc]
    f = 0 if hi == lo else (level - lo) / (hi - lo)
    return {k: round(a[k] + (b.get(k, a[k]) - a[k]) * f) for k in a}


# magic level the self-playing testers had trained at levels 20 and 30 (the same numbers as tools/miniboss_play.py, which
# is not imported: it points this process at its own test server)
FLOOR1_MAGIC = {1: (33, 39), 2: (28, 36)}


def real_kit(g):
    """The Floor 1 hunters set up in the test database while they are out of the game."""
    sys.path.insert(0, str(ROOT / "tools" / "nightrun"))
    import client as NC
    import prove
    old = NC.wsl
    NC.wsl = lambda cmd, timeout=900: old(cmd.replace("spirebound_night", DB), timeout)
    try:
        for _tag, who, _acc, voc in g["team"]:
            cls = {4: "Vanguard", 3: "Ranger", 1: "Arcanist", 2: "Mystic"}[voc]
            for ln in prove.real_player(who, cls, g["level"]):
                print("  " + ln.strip(), flush=True)
            lo, hi = FLOOR1_MAGIC[voc]
            sql(f"UPDATE players SET skill_shielding = 20, maglevel = {round(lo + (hi - lo) * (g['level'] - 20) / 10)} "
                f"WHERE name = '{who}';")
    finally:
        NC.wsl = old


def sql(q):
    r = subprocess.run(["wsl", "-u", "root", "--", "mysql", "-h127.0.0.1", "-uspire", "-pspiretest", DB, "-N", "-e", q],
                       capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"))
    if r.returncode:
        raise SystemExit("ground_hunt: database: " + r.stderr[:300])
    return r.stdout


def logged_out(names):
    """Wait until the server itself has saved and let go of every character. One still in the game saves its old bag over
    the new one when it leaves: a Quarry run began with the 15 mana potions of the run before (2026-12-23)."""
    who = ", ".join(f"'{n}'" for n in names)
    for _ in range(100):
        if sql(f"SELECT COUNT(*) FROM players WHERE name IN ({who}) AND lastlogin > lastlogout").strip() == "0":
            return
        time.sleep(3)
    raise SystemExit("ground_hunt: still in the game after five minutes: " + who)


def close_clients():
    """Close this tool's own clients, by their folder. A hunter who comes home alive may not log out right after a fight,
    and a client only asks once: three trips stopped at the first, still in the game (2026-12-24). With the client gone
    the server lets the character go when its fight is over (logged_out waits for that)."""
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-Process otclient -EA SilentlyContinue | Where-Object { $_.Path -like '%s\\*' } | "
                    "Stop-Process -Force -Confirm:$false" % AP.CLIENT], capture_output=True)


def outside(gate, i):
    dx, dy = RP.OFFS[i]
    return [gate[0] + (dx if i else 0), gate[1] + (dy if i else 0), gate[2]]


def moves(g, seconds, wp, planner):
    """The steps of every member: ready outside the gate, then the round of the ground."""
    lead = g["team"][0]
    ready, out = {}, {}
    tier = 3 if g["level"] >= 46 else 2                  # a Floor 2 piece at tier 3 needs level 46 (gear_data TIER_LEVEL)
    for i, (tag, _name, _acc, voc) in enumerate(g["team"]):
        st = [{"do": "say", "text": t} for t in ("/pilot openfloor", "/pilot emptybag", f"/pilot level {g['level']}")]
        st += [{"do": "say", "text": f"/pilot give {item}, {min(100, n - k)}"} for item, n in SUPPLY[voc]
               for k in range(0, n, 100)]                # (one give hands over 100 at most)
        st += [{"do": "say", "text": t} for t in (f"/pilot gear {tier} 2", "/pilot kit", "/pilot heal")]
        st += [{"do": "watch", "seconds": 2}, {"do": "jump", "to": outside(g["gate"], i)},
               {"do": "watch", "seconds": 3}]
        # two moves, and no "inventory" step: the client opens the backpack when it reports a move done, and opening an
        # open bag shuts it. With the bag shut it counts no potion, strikes the good ones off for ten minutes and the
        # hunter dies with a full bag (2026-12-23)
        if g.get("real"):                                # everything else was written in the database (real_kit)
            st = [{"do": "say", "text": t} for t in (f"/pilot gear {2 if g['level'] < 25 else 3} 1", "/pilot heal")] + st[-3:]
        ready[tag], out[tag] = st, [{"do": "watch", "seconds": 2}]
    if len(g["team"]) > 1:
        out[lead[0]].append({"do": "party", "invite": [m[1] for m in g["team"][1:]], "share": True, "seconds": 90})
        for tag, *_ in g["team"][1:]:
            out[tag].append({"do": "party", "join": lead[1], "seconds": 90})
            out[tag].append({"do": "assist", "leader": lead[1], "seconds": 3000, "ranged": True, "radius": 7, "leash": 5})
    route = {"steps": [{"do": "jump", "to": list(g["gate"])}]}
    for s in g["spots"]:
        route["steps"].append({"do": "walk", "to": s, "note": s, "timeout": 240})
        route["steps"].append({"do": "watch", "seconds": 8} if s.startswith("camp_")
                              else {"do": "hunt", "seconds": seconds, "radius": 7})
    steps = AP.plan_steps(route, wp, planner)[1:]
    if len(g["team"]) > 1:
        # the leader waits for its party, as a tank does: 10 s once it has formed, 4 s after every leg. Without it the
        # Vanguard was out of sight before the others had joined and two of four stood at the gate all fight (2026-12-23)
        out[lead[0]].append({"do": "watch", "seconds": 10})
        steps = [s for st in steps for s in ([st, {"do": "watch", "seconds": 4}] if st["do"] == "walk" else [st])]
    out[lead[0]] += steps
    return ready, out


def read(tag):
    f = next((f for b in AP.write_dirs() for f in b.rglob(f"autopilot_log_{tag}.txt")), None)
    return f, (f.read_text(encoding="utf-8", errors="replace").splitlines() if f else [])


def go_home(voc, given):
    """When a member turns home: the night testers' own rule (nightrun/head.py leave_below, 9a6cb419): casters at 29% of
    their mana potions, fighters at a tenth of their health potions, a Vanguard with 16 or more mana potions at half."""
    hp, mp = given
    if voc in (1, 2):
        return {"mana": max(2, round(mp * 0.29))}
    return dict({"health": max(2, hp // 10)}, **({"mana": round(mp * 0.5)} if voc == 4 and mp >= 16 else {}))


def stock(tag, given):
    """The health and mana potions a member still carries, by the game's own words."""
    left = {"health": given[0], "mana": given[1]}
    for ln in read(tag)[1]:
        m = re.search(r"Using (?:one of (\d+) |the last )(?:strong )?(health|mana) potion", ln)
        if m:
            left[m.group(2)] = int(m.group(1) or 1) - 1
    return left


# what a hunter brings home: coins, and the canyon's monster parts at Highrest's prices (floor2_data.lua)
WORTH = {3031: 1, 3035: 100, 3043: 10000, 10452: 40, 17846: 40, 9651: 35, 10293: 35, 10307: 35, 20055: 50}


def carried(names):
    """Coins and monster parts carried, and coins banked, by the whole team, in gold. Read while they are logged out."""
    who = ", ".join(f"'{n}'" for n in names)
    bag = sql("SELECT i.itemtype, SUM(i.count) FROM player_items i JOIN players p ON p.id = i.player_id "
              f"WHERE p.name IN ({who}) GROUP BY i.itemtype")
    gold = {int(a): int(b) for a, b in (ln.split() for ln in bag.splitlines() if ln.strip())}
    bank = int(sql(f"SELECT SUM(balance) FROM players WHERE name IN ({who})").strip() or 0)
    return sum(WORTH[i] * n for i, n in gold.items() if i in WORTH), bank


def trip(g, plan, seconds, wp, planner):
    """--home: the hunter (or the leader, its party following) is sent on in short moves; after each the potions are
    counted, and when any member is at its go-home mark it walks out by the gate it came in by. In a party the leader
    changes its gold to platinum between fights, as a player tidies the bag. Returns what it did, in one line."""
    lead, party = g["team"][0][0], len(g["team"]) > 1
    given = {m[0]: (4, 70) if g.get("real") else (SUPPLY[m[3]][0][1], SUPPLY[m[3]][1][1]) for m in g["team"]}
    marks = {m[0]: go_home(m[3], given[m[0]]) for m in g["team"]}

    def go(at, steps, first=()):
        todo = AP.plan_steps({"steps": [{"do": "jump", "to": list(at)}] + steps}, wp, planner)[1:]
        if party:                                        # as in moves(): the leader waits for its party after every leg
            todo = [s for st in todo for s in ([st, {"do": "watch", "seconds": 4}] if st["do"] == "walk" else [st])]
            todo += [{"do": "rightclick", "id": 3031, "gap": 0.4}] * 12
        RP.cp("party", json.dumps({lead: list(first) + todo}), "--noshot", timeout=420)   # a frozen client is not waited for
        left = {m[0]: stock(m[0], given[m[0]]) for m in g["team"]}
        dead = [m[1] for m in g["team"] if any("DEATH at" in ln for ln in read(m[0])[1])]
        low = [m[1] for m in g["team"] if any(left[m[0]][k] <= n for k, n in marks[m[0]].items())]
        return left, dead, low
    say = lambda d: ", ".join(f"{m[1]} {d[m[0]]['health']} health {d[m[0]]['mana']} mana" for m in g["team"])
    at, left, dead, low, first, step = g["gate"], {}, [], [], plan[lead][:3] if party else (), 25 if party else 50
    for s in g["spots"]:
        here = [{"do": "walk", "to": s, "note": s, "timeout": 240}]
        for _ in range(1 if s.startswith("camp_") else max(1, seconds // step)):
            left, dead, low = go(at, here + [{"do": "watch", "seconds": 5} if s.startswith("camp_") else
                                             {"do": "hunt", "seconds": step, "radius": 7}], first)
            at, here, first = wp[s], [], ()
            if dead or low:
                break
        if dead or low:
            break
    if dead:
        return f"{' and '.join(dead)} died hunting at {s} ({say(left)})"
    turned, why = left, " and ".join(low) + " at the go-home mark" if low else "time up"
    left, dead, _low = go(at, [{"do": "walk", "to": list(g["gate"]), "note": "home", "timeout": 240},
                               {"do": "watch", "seconds": 15 if party else 5}])
    return (f"turned home from {s}, {why} ({say(turned)}); "
            + (f"{' and '.join(dead)} DIED on the way" if dead else "out by the gate") + f" ({say(left)})")


def potions(lines, given):
    """When the hunter's supply of each kind was gone, by the game's own words ("Using one of 12 mana potions", "Using
    the last mana potion"). A good potion refused while the game still counted some is the tester's shut bag."""
    out, early = {}, 0
    for kind, item in (("health", given[0]), ("mana", given[1])):
        name = {266: "health potion", 268: "mana potion", 236: "strong health potion", 237: "strong mana potion"}[item]
        drunk, left, gone = 0, None, None
        for ln in lines:
            m = re.match(r"\s*([\d.]+)\s.*Using (?:one of (\d+) |the last )" + name + r"s?\.\.\.", ln)
            if m:
                drunk, left = drunk + 1, int(m.group(2) or 1) - 1
                gone = None if left else (float(m.group(1)), drunk)
            elif f"potion {item} refused: Sorry" in ln and left != 0:
                early += 1
        out[kind] = gone
    return out, early


def verdict(tag, steps, given=(266, 268)):
    """What one member's log says: the first death (time, place), and the sums up to it."""
    _f, lines = read(tag)
    r = dict(death=None, seen=0, next=0, dmg=0, kills=0, pots=0, low=100, mana=0, places=[])
    sent = [i for i, ln in enumerate(lines) if "live: command" in ln]
    at = sent[1] if len(sent) > 1 else 0                 # the first move sent is the set-up outside the gate
    r["gone"], r["struck"] = potions(lines[at:], given)
    r["mana0"] = next((int(m.group(1)) for ln in lines[at:] for m in [re.search(r"Using one of (\d+) (?:strong )?mana", ln)] if m), None)
    views = [int(m.group(1)) for ln in lines[at:] for m in [re.search(r"health \d+%\s+in sight (\d+)", ln)] if m]
    r["fought"] = sum(v > 0 for v in views) / max(1, len(views))     # the share of the hunt with a monster in view
    r["at"] = next((m.group(1) for ln in reversed(lines[at:]) for m in [re.search(r" at (\([^)]*\))  health", ln)] if m), "?")
    r["seen"] = max(views, default=0)
    for ln in lines[at:]:
        m = re.search(r"([\d.]+)\s+DEATH at (\([^)]*\))", ln)
        if m and not r["death"]:
            r["death"] = (float(m.group(1)), m.group(2))
        m = AP.SUM.search(ln)
        if not m:
            continue
        i = int(m.group(1))
        r["seen"], r["next"] = max(r["seen"], int(m.group(2))), max(r["next"], int(m.group(4)))
        r["dmg"] += int(m.group(6)); r["kills"] += int(m.group(7)); r["pots"] += int(m.group(8))
        r["low"] = min(r["low"], int(m.group(9))); r["mana"] += int(m.group(12) or 0)
        if i <= len(steps) and steps[i - 1]["do"] in ("hunt", "assist"):
            r["places"].append(f"{steps[i - 1].get('sec', steps[i - 1]['do'])}: {m.group(7)} kills, {m.group(2)} in sight, "
                               f"{m.group(4)} next to it, {m.group(6)} damage, lowest {m.group(9)}%")
    return r


def main(argv):
    if AP.CLIENT_SET != "r13b":
        sys.exit("ground_hunt: set SPIRE_CLIENT_SET=r13b (it never plays on Jay's server)")

    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    name = argv[0]
    g = dict(GROUNDS[name])
    g["level"] = opt("--level", g["level"])
    if "--home" in argv:                                 # walk out by the gate at the go-home mark (go_home)
        g["home"] = True
    runs, seconds = opt("--runs", 3), opt("--seconds", 150)
    OUT.mkdir(parents=True, exist_ok=True)
    wp = AP.world_points()
    planner = AP.Planner(wp)
    ready, plan = moves(g, seconds, wp, planner)
    tags = [m[0] for m in g["team"]]
    deaths, untrusted = 0, 0
    for run in range(1, runs + 1):
        logged_out([m[1] for m in g["team"]])
        if g.get("real"):
            real_kit(g)
        for _tag, who, _acc, voc in ([] if g.get("real") else g["team"]):
            sql("UPDATE players SET %s WHERE name = '%s';"
                % (", ".join(f"{k} = {v}" for k, v in skills(voc, g["level"]).items()), who))
            # a player of the level wears a backpack (20 slots), not the starter bag (8): a full bag leaves the loot
            sql("UPDATE player_items i JOIN players p ON p.id = i.player_id SET i.itemtype = 2854 "
                f"WHERE p.name = '{who}' AND i.pid = 3 AND i.itemtype = 2853;")
        bank0 = carried([m[1] for m in g["team"]])[1]
        lock = OUT / "starting.lock"                     # one client start at a time: they read the same run.json
        while lock.exists() and time.time() - lock.stat().st_mtime < 240:
            time.sleep(2)
        lock.write_text(name)
        try:
            for tag, who, acc, _voc in g["team"]:
                RP.cp("start", "--as", tag, "--char", who, "--account", acc)
        finally:
            lock.unlink(missing_ok=True)
        RP.cp("party", json.dumps(ready), "--noshot")
        followers = [t for t in tags[1:]]
        for t in followers:                              # they only follow: sent without waiting for an answer
            subprocess.Popen([sys.executable, str(ROOT / "tools" / "claude_play.py"), "party", json.dumps({t: plan[t]}), "--noshot"],
                             cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if g.get("home"):
            print("  " + trip(g, plan, seconds, wp, planner), flush=True)
        else:
            print(RP.cp("party", json.dumps({tags[0]: plan[tags[0]]}), "--noshot").strip()[-700:], flush=True)
        for t in tags:
            RP.cp("stop", "--as", t)
        time.sleep(15)
        for t in tags:
            voc = next(m[3] for m in g["team"] if m[0] == t)
            r = verdict(t, [] if g.get("home") and t == tags[0] else plan[t], (266, 268) if g.get("real") else (SUPPLY[voc][0][0], SUPPLY[voc][1][0]))
            f, _ = read(t)
            if f:
                shutil.copy(f, OUT / f"{name}{'_home' if g.get('home') else ''}_{run}_{t}.txt")
            short = r["mana0"] is not None and r["mana0"] < (70 if g.get("real") else min(100, SUPPLY[voc][1][1]))
            deaths += 1 if r["death"] else 0
            untrusted += 1 if short or r["struck"] > 3 or not r["kills"] and t == tags[0] or r["fought"] < 0.1 else 0
            print(f"{name} run {run} {t}: {'DIED at %.0f s %s' % r['death'] if r['death'] else 'lived'}; last seen at {r['at']}; {r['kills']} kills, "
                  f"lowest {r['low']}%, {r['pots']} health and {r['mana']} mana potions, {r['dmg']} damage, "
                  f"at most {r['seen']} in sight and {r['next']} next to it, monsters in view {r['fought']:.0%} of the time"
                  + "".join(f"; {k} potions gone at {v[0]:.0f} s ({v[1]} drunk)" for k, v in r["gone"].items() if v)
                  + (f"; NOT TRUSTED: set out with {r['mana0']} mana potions" if short else "")
                  + ("; NOT TRUSTED: refused potions it still carried" if r["struck"] > 3 else ""), flush=True)
            for p in r["places"]:
                print("    " + p, flush=True)
        close_clients()
        logged_out([m[1] for m in g["team"]])
        bag, bank = carried([m[1] for m in g["team"]])
        print(f"{name} run {run}: brought home {bag + bank - bank0} gold in coins and monster parts", flush=True)
        time.sleep(75)                                   # the character is out of the game before its skills are set again
    print(f"ground_hunt {name}: {'PASS' if deaths == 0 and not untrusted else 'FAIL'} ({deaths} deaths in {runs} runs, "
          f"{untrusted} not to be trusted)")
    return 0 if deaths == 0 and not untrusted else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
