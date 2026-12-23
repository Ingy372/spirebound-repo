#!/usr/bin/env python3
"""Each Floor 2 class ground hunted by its own class, and Bullrun Canyon by a party of four, in the real game client
(R13b, 2026-12-23). A walk through a ground proves little (round 8's Gully walk took under 3 minutes): here the hunter
stays and fights at every corner, several times over, and is never healed by a test command once it is inside.

    set SPIRE_CLIENT_SET=r13b        a test server of its own, never Jay's (tools/autopilot.py has its ports)
    python tools/ground_hunt.py flats [--runs 3] [--seconds 150] [--level 40]
    python tools/ground_hunt.py gully | mesa | canyon

The hunter: the ground's middle level, Floor 2's class weapon and armour, skills between the raid tool's estimates for
levels 30, 45 and 55 (tools/raid_play.py SKILLS_*), and a hunting trip's potions. PASS: no death in any run.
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


def skills(voc, level):
    marks = sorted(RP.SKILLS_AT)
    lo = max([m for m in marks if m <= level], default=marks[0])
    hi = min([m for m in marks if m >= level], default=marks[-1])
    a, b = RP.SKILLS_AT[lo][voc], RP.SKILLS_AT[hi][voc]
    f = 0 if hi == lo else (level - lo) / (hi - lo)
    return {k: round(a[k] + (b.get(k, a[k]) - a[k]) * f) for k in a}


def sql(q):
    r = subprocess.run(["wsl", "-u", "root", "--", "mysql", "-h127.0.0.1", "-uspire", "-pspiretest", DB, "-N", "-e", q],
                       capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"))
    if r.returncode:
        raise SystemExit("ground_hunt: database: " + r.stderr[:300])
    return r.stdout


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


def verdict(tag, steps):
    """What one member's log says: the first death (time, place), and the sums up to it."""
    _f, lines = read(tag)
    r = dict(death=None, seen=0, next=0, dmg=0, kills=0, pots=0, low=100, mana=0, places=[])
    r["struck"] = sum("struck off" in ln for ln in lines)
    at = max([i for i, ln in enumerate(lines) if "live: command" in ln], default=0)     # the hunt is the last move sent
    views = [int(m.group(1)) for ln in lines[at:] for m in [re.search(r"health \d+%\s+in sight (\d+)", ln)] if m]
    r["fought"] = sum(v > 0 for v in views) / max(1, len(views))     # the share of the hunt with a monster in view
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
    runs, seconds = opt("--runs", 3), opt("--seconds", 150)
    OUT.mkdir(parents=True, exist_ok=True)
    wp = AP.world_points()
    ready, plan = moves(g, seconds, wp, AP.Planner(wp))
    tags = [m[0] for m in g["team"]]
    deaths, untrusted = 0, 0
    for run in range(1, runs + 1):
        for _tag, who, _acc, voc in g["team"]:
            sql("UPDATE players SET %s WHERE name = '%s';"
                % (", ".join(f"{k} = {v}" for k, v in skills(voc, g["level"]).items()), who))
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
        print(RP.cp("party", json.dumps({tags[0]: plan[tags[0]]}), "--noshot").strip()[-700:], flush=True)
        for t in tags:
            RP.cp("stop", "--as", t)
        time.sleep(15)
        for t in tags:
            r = verdict(t, plan[t])
            f, _ = read(t)
            if f:
                shutil.copy(f, OUT / f"{name}_{run}_{t}.txt")
            deaths += 1 if r["death"] else 0
            untrusted += 1 if r["struck"] > 3 or not r["kills"] and t == tags[0] or r["fought"] < 0.1 else 0
            print(f"{name} run {run} {t}: {'DIED at %.0f s %s' % r['death'] if r['death'] else 'lived'}; {r['kills']} kills, "
                  f"lowest {r['low']}%, {r['pots']} health and {r['mana']} mana potions, {r['dmg']} damage, "
                  f"at most {r['seen']} in sight and {r['next']} next to it, monsters in view {r['fought']:.0%} of the time"
                  + (f"; NOT TRUSTED: {r['struck']} potions struck off" if r["struck"] else ""), flush=True)
            for p in r["places"]:
                print("    " + p, flush=True)
        time.sleep(75)                                   # the character is out of the game before its skills are set again
    print(f"ground_hunt {name}: {'PASS' if deaths == 0 and not untrusted else 'FAIL'} ({deaths} deaths in {runs} runs, "
          f"{untrusted} not to be trusted)")
    return 0 if deaths == 0 and not untrusted else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
