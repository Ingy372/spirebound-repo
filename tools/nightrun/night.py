#!/usr/bin/env python3
"""The night run: four self-playing playtesters (design docs/superpowers/specs/2026-12-06-night-run-playtesters-design.md).
No AI model is called while they play; the report is built from the records.

    python tools/nightrun/night.py run [--hours 8] [--classes vanguard,ranger,arcanist,mystic] [--fresh] [--until-level 15] [--grounds burrow_hills,wolf_copse]
                                       [--precheck-only] [--no-precheck] [--plant no-potion-seller] [--from-level 20]
        --from-level N: the testers are first set to level N (night server database), so one band of Floor 1 is
        measured in an hour without the climb (which stays the long run's job); the climb's clock is not touched.
        --from-level N --floor 2 (HL13): Floor 2 is opened in the night database and the testers start on its arrival
        ledge with two Verdant Waycrystals, as climbers who came up the stair (Floor 2's levels are 35-60).
        Every run plays ONE commit (exported to .local/nightrun/frozen/<commit>, server and testers' map from it) and
        starts with a 15-minute pre-check; a failed pre-check ends the run with a report that says why.
        --watch: the testers play in a window on screen at 30 frames a second, to be watched (windows\\Watch-One-Tester.bat)
    python tools/nightrun/night.py fresh [--classes ...]       re-create the testers at level 1 in the Arrival Yard
    python tools/nightrun/night.py n1 [--until-level 14] [--from-level 30] [--hours 1.5]   Floor 1 end to end as a party
    python tools/nightrun/night.py server start|stop|status|wipe
    python tools/nightrun/night.py report [<run folder>] [--records]   (re)write a run's report (--records: rebuild its
                                                                 deaths, levels and gold from the night server's database)
    python tools/nightrun/night.py stop                          ask a running night run to stop (the desktop stop button)
    python tools/nightrun/night.py prove <name>|all|list [--here] one behaviour each from a prepared state (design 14.1),
                                                                 playing the last commit (--here: the working folder)
    python tools/nightrun/night.py measure <label> [--minutes 15] [--here]   kills, deaths and mana potions per hour, four
                                                                 classes on three Floor 1 grounds (measure.py; compare a b)
    python tools/nightrun/night.py guided [--hours 7] [--only id,id] [--part town] [--here]   the guided test: one tester
                                                                 follows written directions (guided.py; "guided list")
    python tools/nightrun/night.py quests [--hours 1.2] [--only id,id]   Floor 1's untested quests, five testers at once
    python tools/nightrun/night.py nightly [--hours 8] [--stop-at 07:00]   the scheduled night: roaming and guided at once
                                                                 when the PC has the memory, else one each night in turn
        run --guided: the guided tester plays on the same night server beside the roaming four
    python tools/nightrun/night.py selftest                      coverage list complete, watchdog kinds, report builder

A run writes .local/nightrun/runs/<date_time>/ (logs, troubles.jsonl, laps.jsonl, pictures) and the report
docs/playtests/night/<date>.md plus PLAYTEST_AUTO.md. It never touches Jay's server: its own server copy /root/sbnight
(ports 7571/7572/8580, database spirebound_night) and its own client copy .local/client_night.
"""
from __future__ import annotations

import json
import re
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "nightrun")]
import client as NC  # noqa: E402

TESTERS = {   # tag -> (character, account): "Pilot ..." on the autopilot test accounts, two per account (Canary's limit)
    "vanguard": ("Pilot Dusk Vanguard", "autopilot2"),
    "ranger": ("Pilot Dusk Ranger", "autopilot2"),
    "arcanist": ("Pilot Dusk Arcanist", "autopilot3"),
    "mystic": ("Pilot Dusk Mystic", "autopilot3"),
}
RUNS = NC.OUT / "runs"
STOP = NC.OUT / "STOP"
STATE = NC.OUT / "climb.json"     # the climb carries on from night to night until the Axe-Lord falls


def commit() -> str:
    import subprocess
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return default


def fresh(tags):
    """A new character as the website makes one: level 1, no class, in the Arrival Yard."""
    names = ",".join(f"'{TESTERS[t][0]}'" for t in tags)
    online = NC.sql(f"SELECT COUNT(*) FROM players_online o JOIN players p ON p.id=o.player_id WHERE p.name IN ({names})")
    if online and online[0][0] not in ("0", ""):
        # a tester is still in the game (a client closed mid-fight): the server would keep saving the old character
        print("nightrun: a tester is still logged in on the night server: restarting it first")
        print("nightrun:", NC.server("start"))
    for tag in tags:
        char, account = TESTERS[tag]
        q = (f"SET @acc=(SELECT id FROM accounts WHERE name='{account}'); "
             f"SET @old=(SELECT id FROM players WHERE name='{char}'); "
             f"DELETE FROM kv_store WHERE @old IS NOT NULL AND key_name LIKE CONCAT('player.', @old, '.%'); "
             f"DELETE FROM player_items WHERE player_id=@old; DELETE FROM player_depotitems WHERE player_id=@old; "
             f"DELETE FROM players WHERE name='{char}'; "
             f"INSERT INTO players (name, group_id, account_id, level, vocation, health, healthmax, experience, lookbody, lookfeet, "
             f"lookhead, looklegs, looktype, mana, manamax, town_id, conditions, cap, sex) VALUES ('{char}', 1, @acc, 1, 0, "
             f"150, 150, 0, 68, 76, 78, 58, 128, 55, 55, 1, '', 400, 1);")
        r = NC.wsl(f"mysql -h127.0.0.1 -uspire -pspiretest spirebound_night -e \"{q}\"")
        if r.returncode != 0:
            raise SystemExit(f"nightrun: could not re-create {char}: {r.stderr.strip()}")
        print(f"nightrun: {char} re-created (level 1, Arrival Yard)")


def write_ledger(out: Path, tags, start: float, until: float | None = None, snapshot: bool = True, begin=None):
    """ledger.json: the run's deaths, levels and gold from the night server's own records (design 14.7)."""
    chars = {t: TESTERS[t][0] for t in tags if t in TESTERS}
    led = dict(source="night server database (player_deaths, players, player_items)", since=start, until=until or time.time(),
               snapshot=snapshot, start=begin or {}, testers=NC.server_records(chars, start, until, snapshot))
    (out / "ledger.json").write_text(json.dumps(led, indent=1), encoding="utf-8")
    return led


def keep_awake(on):
    """Keep the PC from sleeping only while a run plays (design 10)."""
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception:
        pass


def freeze():
    """Design 14.4: the game a run plays is one commit. Export it (git archive: a copy, never a link) to
    .local/nightrun/frozen/<commit>; the night server, the client's modules and the testers' walking map and code all
    come from there, and nothing restarts the run to pick up newer code."""
    import io
    import subprocess
    import tarfile
    c = commit()
    dst = NC.OUT / "frozen" / c
    if not (dst / "tools" / "nightrun" / "head.py").exists():
        data = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", c], capture_output=True, check=True).stdout
        dst.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data)) as tf:
            tf.extractall(dst)
    return c, dst


UNREACHABLE = (1270, 1336, 7)    # the Arrival Yard's corner post: no one stands there (the planted-problems check)


def precheck(testers, out, wd, seconds=900, begin=None):
    """Design 14.2: before a long run, every tester must, within 15 minutes: be through the Arrival Yard (have a class),
    buy potions, have the level 10 weapon once it is level 10 (or a passing weapon10 proof), and gain a level (a tester
    that starts at level 15 or more must at least gain experience; a level takes longer there). Returns the verdict."""
    import prove as PV
    begin = begin or {}               # the server's records at the start (the clients are not logged in yet)
    start = {t.tag: ((begin.get(t.tag) or {}).get("level") or t.st.get("level") or 0,
                     (begin.get(t.tag) or {}).get("experience") or t.st.get("experience") or 0) for t in testers}
    threads = []
    for t in testers:
        t.errands_wait = True
        th = threading.Thread(target=t.run, args=(seconds,), daemon=True, name=f"pre_{t.tag}")
        th.start()
        threads.append(th)
        time.sleep(25)
    for th in threads:
        th.join(seconds + 600)
    for t in testers:
        t.errands_wait = False
    weapon_proof = PV.results().get("weapon10", {}).get("result") == "PASS"
    resupply_proof = PV.results().get("resupply", {}).get("result") == "PASS"
    why, notes = [], []
    for t in testers:
        st = t.st or {}
        lv0, xp0 = start[t.tag]
        lvl, xp = st.get("level") or 0, st.get("experience") or 0
        name = t.tag.capitalize()
        if t.failures:
            why.append(f"{name}: its client failed {t.failures} time(s)")
        if not st.get("vocation"):
            why.append(f"{name}: did not get through the Arrival Yard (no class)")
        late = t.ran_low and t.played - t.ran_low < 300   # ran low in the last 5 minutes: no time for the trip yet
        if t.bought_potions <= 0 and getattr(t, "too_poor", False) and resupply_proof:
            notes.append(f"{name} had no gold for a potion on its last town trip")
        elif t.bought_potions <= 0 and ((t.ran_low and not late) or not resupply_proof):
            why.append(f"{name}: bought no potions" + (" although it ran low" if t.ran_low else ""))
        elif t.bought_potions <= 0:
            notes.append(f"{name} never ran low on potions, so bought none (buying is proven by the resupply proof)")
        if lvl >= 10 and "level 10 weapon" not in t.milestones and not weapon_proof:
            why.append(f"{name}: level {lvl} without the level 10 weapon")
        # from level 10 a level takes most of the 15 minutes, and a --from-level run starts at the temple and walks out
        # (NR10, 2026-12-20: about 12 of the 15 minutes): experience gained counts there, as it does from level 15
        # (2026-12-26: from level 8, for a climb that goes on after a stop: the same walk out, 6 of the 15 minutes shopping)
        if lvl <= lv0 and not (lv0 >= 8 and xp > xp0):
            why.append(f"{name}: gained no level in {seconds // 60} minutes (level {lv0})")
        notes.append(f"{name} level {lv0} to {lvl}, {t.bought_potions} potions bought")
    for w in why:
        wd.trouble(None, "precheck", w, {})
    return dict(passed=not why, why=why, notes=notes, minutes=seconds // 60)


def kit_up(testers, out, tags, limit=900):
    """NR16: before the measured hour, each tester collects in the game what its level's player already has: the barracks
    weapon from Captain Dorrow, the quest rewards that were ready to report (the temper, the Iron for the Stair armour)
    and the tiers its shards pay for at Weaponsmith Garrick, all through its own errands (the real path). Then the
    clock, the milestones and the records start again, so none of it counts in the band's numbers."""
    print("nightrun: kit-up: weapon, quest rewards and tiers in the game, before the hour...", flush=True)
    got = {}

    def one(t):
        t.client.start()
        end = time.time() + limit
        t.read_upgrade()
        for _ in range(12):                      # each errand once at most a few times (the tester caps its tries)
            if time.time() > end or t.stop_flag.is_set() or not t.upgrade_errand():
                break
        t.read_upgrade()
        win = "\n".join(getattr(t, "upgrade_window", []))
        tier = re.search(r"tier (\d)/\d", win)
        got[t.tag] = dict(tier=int(tier.group(1)) if tier else None, next=t.upgrade_line,
                          milestones=dict(t.milestones), worn=t.st.get("worn"), minutes=round(t.played / 60, 1))

    threads = []
    for t in testers:
        th = threading.Thread(target=one, args=(t,), daemon=True, name=f"kit_{t.tag}")
        th.start()
        threads.append(th)
        time.sleep(25)
    for th in threads:
        th.join(limit + 300)
    for t in testers:
        t.played, t.milestones = 0.0, {}
        t.base, t.last_raw = {}, {k: (t.st.get(k) or 0) for k in HD_COUNTERS()}
        t.base = {k: -v for k, v in t.last_raw.items()}   # the hour counts from here
    begin = NC.server_records({t: TESTERS[t][0] for t in tags}, time.time(), snapshot=True)
    meta = json.loads((out / "run.json").read_text(encoding="utf-8"))
    meta["kit_up"] = got
    meta["start"] = time.time()
    meta["start_records"] = {k: {x: v.get(x) for x in ("level", "experience", "gold")} for k, v in begin.items()}
    (out / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    for tag, g in got.items():
        print(f"nightrun: kit-up {tag}: weapon tier {g['tier']}, {g['minutes']} min; Next: {g['next']}", flush=True)
    return got


def HD_COUNTERS():
    import head as HD
    return HD.COUNTERS


def run(argv):
    import watchdog as WD
    import report as RP
    NC.WATCH = "--watch" in argv
    hours = float(opt(argv, "--hours", 8))
    tags = (opt(argv, "--classes", "vanguard,ranger,arcanist,mystic")).split(",")
    until = opt(argv, "--until-level")
    stop_at = opt(argv, "--stop-at")             # "07:00": never play past this clock time (the scheduled night)
    if stop_at:
        import datetime as _dt
        now = _dt.datetime.now()
        hh, mm = (int(x) for x in stop_at.split(":"))
        end_at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if end_at <= now:
            end_at += _dt.timedelta(days=1)
        hours = min(hours, (end_at - now).total_seconds() / 3600)
    keep_awake(True)
    STOP.unlink(missing_ok=True)
    if NC.jay_playing():
        print("nightrun: Jay's own game client is open: not starting")
        return 3
    game, frozen = freeze()
    NC.FROZEN = str(frozen)
    # the testers' walking map needs the game's item file to know what blocks a step; the export has no .local of its
    # own (2026-12-09: without it the planner used a short hand list, found no path to the Registrar, and every tester
    # stood at the Journal gate)
    os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
    sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]   # the testers and their map: same commit
    import head as HD
    print(f"nightrun: playing commit {game} (exported to {frozen}); starting the night server from it...", flush=True)
    print("nightrun:", NC.server("start"))
    NC.setup()
    plant = opt(argv, "--plant")
    if plant == "no-potion-seller":              # NR9's check: a run that cannot buy potions must refuse to start
        HD.places()
        HD._places["NPC Alchemist Ivo"] = UNREACHABLE
        HD._places["NPC Quartermaster Bryn"] = UNREACHABLE
    from_level = opt(argv, "--from-level")
    only = opt(argv, "--grounds")                # (NF2, 2026-12-24) every lap on these grounds, least-played first
    if only:
        HD.ONLY_GROUNDS = tuple(only.split(","))
    floor = int(opt(argv, "--floor", 1))
    if floor != 1 and not from_level:
        print("nightrun: --floor needs --from-level (a band run); the climb starts on Floor 1")
        return 2
    prepared = []
    if from_level:                               # NR10: one band of Floor 1 measured without climbing to it first
        import prove as PV
        for tg in tags:
            if floor == 1 and "--bare" not in argv:   # NR16: what a real player of that level owns (--bare: NR10's way)
                prepared += PV.real_player(TESTERS[tg][0], HD.CLASSES[tg], int(from_level))
            else:
                prepared.append(PV.set_level(TESTERS[tg][0], HD.CLASSES[tg], int(from_level), floor=floor))
        if floor == 2 and PV.open_floor2():      # HL13: read when the server starts
            print("nightrun: Floor 2 opened in the night database; restarting the night server:", NC.server("start"))
        climb = {}                               # a band run never joins the climb (its clock and milestones)
    else:
        climb = json.loads(STATE.read_text()) if STATE.exists() else {}
    if from_level:
        pass
    elif "--fresh" in argv or not climb.get("started") or climb.get("finished") or climb.get("runs", 0) >= 6:
        fresh(tags)
        climb = {"started": time.strftime("%Y-%m-%d"), "runs": 0, "played": {}}
    out = RUNS / time.strftime("%Y-%m-%d_%H%M")
    out.mkdir(parents=True, exist_ok=True)
    begin = NC.server_records({t: TESTERS[t][0] for t in tags}, time.time(), snapshot=True)
    (out / "run.json").write_text(json.dumps(dict(start=time.time(), hours=hours, tags=tags, climb=climb, commit=game,
                                                   frozen=True, planted=plant, from_level=int(from_level) if from_level else None,
                                                   prepared=prepared,
                                                   start_records={k: {x: v.get(x) for x in ("level", "experience", "gold")}
                                                                  for k, v in begin.items()})), encoding="utf-8")
    wd = WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log")
    testers = [HD.Tester(t, *TESTERS[t], out, wd) for t in tags]
    for t in testers:                            # a previous run's client log is not this run's (NR16)
        for i in range(3):
            NC.path(t.tag, i).unlink(missing_ok=True)
    for t in testers:
        t.played = climb.get("played", {}).get(t.tag, 0.0)
        t.milestones = dict(climb.get("milestones", {}).get(t.tag, {}))   # the climb goes on from the last run
    if from_level and floor == 1 and "--bare" not in argv:
        kit_up(testers, out, tags)
    if "--no-precheck" not in argv:
        print("nightrun: the 15-minute pre-check (design 14.2)...", flush=True)
        pc = precheck(testers, out, wd, begin=json.loads((out / "run.json").read_text(encoding="utf-8")).get("start_records"))
        meta = json.loads((out / "run.json").read_text(encoding="utf-8"))
        meta["precheck"] = pc
        (out / "run.json").write_text(json.dumps(meta), encoding="utf-8")
        print("nightrun: pre-check", "PASSED" if pc["passed"] else "FAILED: " + "; ".join(pc["why"]), flush=True)
        if not pc["passed"] or "--precheck-only" in argv:
            finish(out, testers, tags, climb, RP, count_run=False, save_climb=not from_level)
            keep_awake(False)
            return 0 if pc["passed"] else 4
        hours = max(0.0, hours - pc["minutes"] / 60)
    helper = guided_beside(frozen, hours) if "--guided" in argv else None
    threads = []
    for i, t in enumerate(testers):
        t.stop_flag.clear()
        th = threading.Thread(target=t.run, args=(hours * 3600,), kwargs=dict(until_level=int(until) if until else None),
                              daemon=True, name=t.tag)
        th.start()
        threads.append(th)
        time.sleep(25)                           # one client at a time reads the run file
    end = time.time() + hours * 3600 + 600
    while any(th.is_alive() for th in threads) and time.time() < end:
        if STOP.exists() or NC.jay_playing():
            why = "the stop button" if STOP.exists() else "Jay opened his own game client"
            print(f"nightrun: stopping ({why})", flush=True)
            (out / "stopped.txt").write_text(why, encoding="utf-8")
            for t in testers:
                t.stop_flag.set()
            for t in testers:
                t.client.stop()
            break
        if NC.server("status") != "online" and (time.sleep(20) or NC.server("status") != "online"):   # twice in a row
            hm = time.localtime().tm_hour * 60 + time.localtime().tm_min
            if 6 * 60 <= hm <= 6 * 60 + 12:          # the engine's daily server save (config: globalServerSaveTime 06:00,
                wd.trouble(None, "server_save", "the daily server save closed the night server at 06:05, as it closes "
                           "live every morning (the Arbiter's night watch restarts live): restarting it", {})   # ...Shutdown)
            else:
                wd.trouble(None, "server_error", "the night server went down: restarting it", {})
            fails = climb.setdefault("server_restarts", 0) + 1
            climb["server_restarts"] = fails
            if fails > 3:
                for t in testers:
                    t.stop_flag.set()
                break
            NC.server("start")
            for t in testers:                         # their clients lost the server: restart them, do not wait 15 minutes
                t.server_back = time.time()
                t.client.kill()
        time.sleep(30)
    for th in threads:
        th.join(60)
    if helper:
        (NC.OUT / "STOP_GUIDED").write_text(time.strftime("%H:%M:%S"), encoding="utf-8")
        try:
            helper.wait(240)                     # it logs its character out and writes its report
        except Exception:
            print("nightrun: the guided test did not stop in time; its report holds what it played", flush=True)
    path = finish(out, testers, tags, climb, RP, save_climb=not from_level)
    keep_awake(False)
    print(f"nightrun: report {path}")
    return 0


def guided_beside(frozen, hours):
    """The guided tester in a program of its own, on this run's server and commit."""
    import subprocess
    (NC.OUT / "STOP_GUIDED").unlink(missing_ok=True)
    log = open(NC.OUT / "guided.log", "w", encoding="utf-8")
    print("nightrun: the guided tester plays beside this run (log .local/nightrun/guided.log)", flush=True)
    return subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "guided", "--beside", "--frozen", str(frozen),
                             "--hours", f"{hours:.2f}"], stdout=log, stderr=subprocess.STDOUT, cwd=str(ROOT))


def nightly(argv):
    """The scheduled night (Jay, 2026-12-28: "let one free roam while the other has guided tasks and directions. if my pc
    cant handle it then we will run the guided test one night and the roaming test the next night")."""
    import guided as GD
    busy = [pid for pid, _ in NC.running_pids()[0]]
    if busy or NC.jay_playing():
        print("nightly: not starting:", "another play test is still running" if busy else "Jay's own game client is open", flush=True)
        return 3
    mark = NC.OUT / "nightly.json"
    last = json.loads(mark.read_text()).get("kind") if mark.exists() else "roaming"
    both, why = GD.room_for_both()
    kind = "both" if both else "roaming" if last == "guided" else "guided"
    print(f"nightly: {kind}: {why}", flush=True)
    # first every Floor 1 quest and system with written directions, five testers at once (Jay, 2026-12-28: "i want the bots
    # testing systems that are on the first floor, making sure everything works"); then the roaming and guided tests
    import subprocess
    code = subprocess.run([sys.executable, str(Path(__file__).resolve()), "quests", "--hours", "1.5"], cwd=ROOT).returncode
    if code == 3:
        print("nightly: stopped during the quest testers (Jay is playing, or the stop button)", flush=True)
        return 3
    NC.OUT.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps(dict(kind="roaming" if both else kind, played=kind, why=why, at=time.strftime("%Y-%m-%d %H:%M"))))
    def guided_alone():
        stop_at, hours = opt(argv, "--stop-at"), float(opt(argv, "--hours", 8))
        if stop_at:
            now = time.localtime()
            left = (int(stop_at[:2]) * 60 + int(stop_at[3:]) - now.tm_hour * 60 - now.tm_min) % 1440
            hours = min(hours, left / 60)
        return main(["guided", "--hours", f"{hours:.2f}"])

    if kind == "guided":
        return guided_alone()
    code = run(argv + (["--guided"] if both else []))
    if both and code == 4:                       # the roaming testers failed their pre-check: the directions still get played
        print("nightly: the roaming testers failed their pre-check; the guided test plays alone", flush=True)
        return guided_alone()
    return code


def finish(out, testers, tags, climb, RP, count_run=True, save_climb=True):
    """The end of a run (or of a failed pre-check): logs kept, the climb saved, the records and the report written."""
    for t in testers:                            # keep each client's own log with the run (coverage reads them)
        t.client.keep = out / f"client_{t.tag}.txt"
        t.client.keep_log()                      # added after the logs of the clients before it
    if count_run and time.time() - json.loads((out / "run.json").read_text(encoding="utf-8"))["start"] >= 2 * 3600:
        climb["runs"] = climb.get("runs", 0) + 1     # only a real night counts toward "6 runs without the Axe-Lord"
    climb["played"] = {t.tag: t.played for t in testers}
    climb["milestones"] = {t.tag: t.milestones for t in testers}
    if save_climb:
        STATE.write_text(json.dumps(climb), encoding="utf-8")
    summary = {t.tag: dict(level=t.st.get("level"), played=t.played, milestones=t.milestones, grounds=t.ground_stats,
                           spells=t.spells_total(), kit=t.st.get("kit"), fpsMin=t.st.get("fpsMin"), lowFps=t.st.get("lowFps"),
                           died=t.total("died"), kills=t.total("kills"), potions=t.total("potions"),
                           manaPots=t.total("manaPots"), failures=t.failures,
                           trips=getattr(t, "trips", [])) for t in testers}
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    meta = json.loads((out / "run.json").read_text(encoding="utf-8"))
    write_ledger(out, tags, meta["start"], begin=meta.get("start_records"))
    return RP.write(out)


def plant(argv):
    """PT3's check: a short run of one extra tester with three planted problems (design 13). The report must list all
    three, ranked, with pictures: a walk to a place no one can reach (stuck), an NPC who is not there (npc_silent),
    and a wall used like a lever (item_refused)."""
    import head as HD
    import watchdog as WD
    import report as RP
    NC.setup()
    TESTERS["planted"] = ("Pilot Dusk Planted", "autopilot")
    HD.CLASSES["planted"] = "Vanguard"
    fresh(["planted"])
    out = RUNS / (time.strftime("%Y-%m-%d_%H%M") + "_planted")
    out.mkdir(parents=True, exist_ok=True)
    (out / "run.json").write_text(json.dumps(dict(start=time.time(), hours=0.2, tags=["planted"], planted=True)), encoding="utf-8")
    wd = WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log")
    t = HD.Tester("planted", *TESTERS["planted"], out, wd)
    t.client.start()
    wd.started(t)
    yard_wall = (1270, 1336, 7)                  # the Arrival Yard's north-west corner post: no one stands there
    t.note("PLANTED 1: walk into the yard's corner post")
    t.play([{"do": "walk", "to": list(yard_wall), "timeout": 25}], "planted: walk into a wall")
    t.note("PLANTED 2: talk to an NPC where there is none")
    HD._places = dict(HD.places(), **{"NPC Planted Nobody": (1276, 1347, 7)})
    t.converse("Planted Nobody", ["trade"])
    t.note("PLANTED 3: use a wall like a lever")
    t.play([{"do": "use", "at": [1270, 1347, 7]}, {"do": "wait", "seconds": 2}], "planted: use a wall")
    t.client.stop()
    f = NC.path("planted", 2)
    if f.exists():
        (out / "client_planted.txt").write_bytes(f.read_bytes())
    (out / "summary.json").write_text(json.dumps({"planted": dict(level=t.st.get("level"), played=t.played, milestones={},
                                                                   died=t.total("died"))}), encoding="utf-8")
    path = RP.write(out)
    kinds = [json.loads(x)["kind"] for x in (out / "troubles.jsonl").read_text(encoding="utf-8").splitlines()]         if (out / "troubles.jsonl").exists() else []
    ok = all(k in kinds for k in ("stuck", "npc_silent", "item_refused"))
    print(f"nightrun plant: troubles {kinds}; report {path}; {'ALL THREE FOUND' if ok else 'MISSING SOME'}")
    return 0 if ok else 1


t_frozen_env = 'os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")'


def party(argv):
    """NR4: the four testers as one party at Floor 1's end (tools/nightrun/party.py), each a real player of the level
    (--from-level, default 30) kitted up in the game first. Night server only; no test command."""
    import watchdog as WD
    import report as RP
    hours = float(opt(argv, "--hours", 1.5))
    level = int(opt(argv, "--from-level", 30))
    tags = ["vanguard", "ranger", "arcanist", "mystic"]
    keep_awake(True)
    STOP.unlink(missing_ok=True)
    if NC.jay_playing():
        print("nightrun: Jay's own game client is open: not starting")
        return 3
    game, frozen = freeze()
    NC.FROZEN = str(frozen)
    os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
    sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
    import head as HD
    import prove as PV
    import party as PT
    print(f"nightrun party: playing commit {game}; starting the night server from it...", flush=True)
    print("nightrun:", NC.server("start"))
    NC.setup()
    prepared = []
    for tg in tags:
        prepared += PV.real_player(TESTERS[tg][0], HD.CLASSES[tg], level)
    out = RUNS / (time.strftime("%Y-%m-%d_%H%M") + "_party")
    out.mkdir(parents=True, exist_ok=True)
    begin = NC.server_records({t: TESTERS[t][0] for t in tags}, time.time(), snapshot=True)
    (out / "run.json").write_text(json.dumps(dict(start=time.time(), hours=hours, tags=tags, climb={}, commit=game, frozen=True,
                                                   party=True, from_level=level, prepared=prepared,
                                                   start_records={k: {x: v.get(x) for x in ("level", "experience", "gold")}
                                                                  for k, v in begin.items()})), encoding="utf-8")
    wd = WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log")
    testers = [HD.Tester(t, *TESTERS[t], out, wd) for t in tags]
    for t in testers:
        for i in range(3):
            NC.path(t.tag, i).unlink(missing_ok=True)
    # (2026-12-22) the stop button stops a party run too: the Axe-Lord rerun went on after night.py stop, because only
    # the band run looked for the STOP file; this sets every tester's stop flag, so each logs out at its next step
    done = threading.Event()

    def watch_stop():
        while not done.wait(5):
            if STOP.exists() or NC.jay_playing():
                # (N1, 2026-12-23: the party stopped at 17:49 and nothing said why) the reason and the clients seen
                why = "the stop button" if STOP.exists() else "a game client outside .local (taken as Jay's): " + \
                    ", ".join(e for _, e in NC.running_pids()[1] if ".local" not in e.lower())
                print(f"nightrun: stopping ({why})", flush=True)
                (out / "stopped.txt").write_text(f"{time.strftime('%H:%M:%S')} {why}", encoding="utf-8")
                for t in testers:
                    t.stop_flag.set()
                return
    threading.Thread(target=watch_stop, daemon=True).start()
    try:
        kit_up(testers, out, tags)     # inside the try: a stop during the kit-up still logs everyone out and writes the report
        pt = PT.Party(testers, out)
        pt.play(hours)
    except HD.StopRun:
        pass
    finally:
        for t in testers:
            try:
                t.client.stop()
            except Exception:
                pass
        done.set()
        finish(out, testers, tags, {}, RP, count_run=False, save_climb=False)
        (out / "party.md").write_text("\n".join(PT.report(out)) + "\n", encoding="utf-8")
        keep_awake(False)
    print("\n".join(PT.report(out)))
    return 0


def n1(argv):
    """N1 (beta-dress, 2026-12-23): Floor 1 end to end by a party of four, each stage played for real: fresh characters
    through the Arrival Yard to the Registrar (each alone, as the yard is), the grounds as one party until the newest
    member reaches --until-level (default 14), then the one shortcut, written down: each set to --from-level (default
    30) as a real player of that level is (prove.real_player); then the party evening (party.py: the temple, the Gate
    Hound, the Rams for a missing key piece, the labyrinth, the Axe-Lord). Night server only; report in n1.md."""
    import watchdog as WD
    import report as RP
    until = int(opt(argv, "--until-level", 14))
    level = int(opt(argv, "--from-level", 30))
    grounds_min = float(opt(argv, "--grounds-minutes", 90))
    hours = float(opt(argv, "--hours", 1.5))
    tags = ["vanguard", "ranger", "arcanist", "mystic"]
    keep_awake(True)
    STOP.unlink(missing_ok=True)
    if NC.jay_playing():
        print("nightrun: Jay's own game client is open: not starting")
        return 3
    game, frozen = freeze()
    NC.FROZEN = str(frozen)
    os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
    sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
    import head as HD
    import prove as PV
    import party as PT
    print(f"nightrun n1: playing commit {game}; starting the night server from it...", flush=True)
    print("nightrun:", NC.server("start"))
    NC.setup()
    fresh(tags)
    out = RUNS / (time.strftime("%Y-%m-%d_%H%M") + "_n1")
    out.mkdir(parents=True, exist_ok=True)
    stages, shortcuts = [], []
    (out / "run.json").write_text(json.dumps(dict(start=time.time(), tags=tags, commit=game, frozen=True, party=True, n1=True,
                                                   until_level=until, from_level=level), indent=1), encoding="utf-8")
    wd = WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log")
    testers = [HD.Tester(t, *TESTERS[t], out, wd) for t in tags]
    for t in testers:
        for i in range(3):
            NC.path(t.tag, i).unlink(missing_ok=True)
    done = threading.Event()

    def watch_stop():
        while not done.wait(5):
            if STOP.exists() or NC.jay_playing():
                # (N1, 2026-12-23: the party stopped at 17:49 and nothing said why) the reason and the clients seen
                why = "the stop button" if STOP.exists() else "a game client outside .local (taken as Jay's): " + \
                    ", ".join(e for _, e in NC.running_pids()[1] if ".local" not in e.lower())
                print(f"nightrun: stopping ({why})", flush=True)
                (out / "stopped.txt").write_text(f"{time.strftime('%H:%M:%S')} {why}", encoding="utf-8")
                for t in testers:
                    t.stop_flag.set()
                return
    threading.Thread(target=watch_stop, daemon=True).start()

    def stage(name, t0, **kw):
        rec = dict(stage=name, minutes=round((time.time() - t0) / 60, 1), **kw)
        stages.append(rec)
        with open(out / "n1.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"n1: {name}: {kw}", flush=True)

    pt = None
    try:
        # 1. the Arrival Yard to the Registrar, each alone (the yard's gates are one player's)
        t0, picked = time.time(), {}

        def yard(t):
            t.client.start()
            end = time.time() + 30 * 60
            while time.time() < end and not t.stop_flag.is_set():
                st = t.st
                if st.get("vocation", 0) and st.get("z") == 7 and not (1270 <= st["x"] <= 1333 and 1336 <= st["y"] <= 1360):
                    break
                if st.get("vocation", 0) == 0 and st["z"] in (7, 8):
                    t.yard()
                elif st["z"] == 9:
                    t.proving()
                else:
                    t.play([{"do": "wait", "seconds": 3}], "wait")
            picked[t.tag] = dict(vocation=t.st.get("vocation"), level=t.st.get("level"), at=HD.here(t.st),
                                 minutes=round(t.played / 60, 1))
        ths = []
        for t in testers:
            th = threading.Thread(target=yard, args=(t,), daemon=True, name=f"yard_{t.tag}")
            th.start()
            ths.append(th)
            time.sleep(20)
        for th in ths:
            th.join(40 * 60)
        stage("yard_to_registrar", t0, testers=picked, through=all(v.get("vocation") for v in picked.values()))
        # 2. the grounds as one party
        t0 = time.time()
        pt = PT.Party(testers, out)
        pt.grounds(until, grounds_min)
        stage("grounds", t0, levels={t.tag: t.st.get("level") for t in testers},
              laps=[e for e in pt.events if e["kind"] == "ground_lap"])
        # the one shortcut: the levels between the grounds and the end of Floor 1
        for t in testers:
            t.client.stop()
        lv = {t.tag: t.st.get("level") for t in testers}
        for t in testers:
            shortcuts += PV.real_player(TESTERS[t.tag][0], HD.CLASSES[t.tag], level)
        stage("shortcut", time.time(), note=f"levels {lv} set to {level} as a real player of that level is (prove.real_player)",
              lines=shortcuts)
        # 3 to 6. the party evening: the Hound, the Stair Key, the labyrinth, the Axe-Lord
        t0 = time.time()
        kit_up(testers, out, tags)
        pt = PT.Party(testers, out)
        fights = pt.play(hours)
        stage("floor1_end", t0, fights=fights, key=pt.key_count())
    except HD.StopRun:
        pass
    finally:
        for t in testers:
            try:
                t.client.stop()
            except Exception:
                pass
        done.set()
        finish(out, testers, tags, {}, RP, count_run=False, save_climb=False)
        L = ["# N1: Floor 1 end to end by a party of four", "", f"Commit {game}; folder {out}.", "",
             "Shortcut (the only one, between the grounds and the end of Floor 1):", ""] + [f"- {x}" for x in shortcuts] + [""]
        for s_ in stages:
            L.append(f"- **{s_['stage']}** ({s_['minutes']} min): " + json.dumps({k: v for k, v in s_.items()
                                                                                 if k not in ('stage', 'minutes', 'lines', 'laps')})[:1500])
        L += ["", "Stage 7, Floor 2's opening: kept by the in-game test (test accounts never open a floor: Floors.onlyTesters).",
              "", "Party lines:", ""] + (PT.report(out) if (out / "party.jsonl").exists() else ["(none)"])
        (out / "n1.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        keep_awake(False)
    print((out / "n1.md").read_text(encoding="utf-8"))
    return 0


def main(argv):
    if not argv or any(a in ("-h", "--help") for a in argv):    # asking for help must never start a night
        print(__doc__)
        return 0 if argv else 2
    cmd, rest = argv[0], list(argv[1:])
    if cmd == "run":
        return run(rest)
    if cmd == "fresh":
        fresh((opt(rest, "--classes", "vanguard,ranger,arcanist,mystic")).split(","))
        return 0
    if cmd == "server":
        print(NC.server(rest[0] if rest else "status"))
        return 0
    if cmd == "setup":
        print(NC.setup(force="--force" in rest))
        return 0
    if cmd == "stop":
        NC.OUT.mkdir(parents=True, exist_ok=True)
        STOP.write_text(time.strftime("%H:%M:%S"), encoding="utf-8")
        print("nightrun: asked the night run to stop")
        return 0
    if cmd == "report":
        import report as RP
        runs = sorted(p for p in RUNS.iterdir() if p.is_dir()) if RUNS.exists() else []
        args = [a for a in rest if not a.startswith("--")]
        target = Path(args[0]) if args else (runs[-1] if runs else None)
        if not target:
            print("nightrun: no run yet")
            return 1
        if "--records" in rest:   # rebuild ledger.json of an old run from the database (deaths in its time window)
            meta = json.loads((target / "run.json").read_text(encoding="utf-8"))
            ends = [target / n for n in ("summary.json", "troubles.jsonl", "laps.jsonl") if (target / n).exists()]
            until = max(f.stat().st_mtime for f in ends) if ends else None
            latest = target.resolve() == runs[-1].resolve()          # the database's levels and gold are this run's end only for the last run
            write_ledger(target, meta.get("tags", list(TESTERS)), meta["start"], until, snapshot=latest)
        print(RP.write(target))
        return 0
    if cmd == "party":
        return party(rest)
    if cmd == "n1":
        return n1(rest)
    if cmd == "plant":
        return plant(rest)
    if cmd == "prove":
        # a proof plays one commit, as a run does (2026-12-08: a proof built its walking map from the working folder
        # while another session was mid-edit on maps/floor1_plan.py and broke); --here plays the working folder, for
        # writing a new proof
        if "--here" in rest:
            rest.remove("--here")
        elif rest and rest[0] != "list":
            game, frozen = freeze()
            NC.FROZEN = str(frozen)
            os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
            sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
            print(f"nightrun prove: playing commit {game} (exported to {frozen})", flush=True)
        import prove as PV
        return PV.main(rest)
    if cmd == "measure":
        # SK1: kills, deaths and mana potions per hour for each class on three Floor 1 grounds (tools/nightrun/measure.py);
        # plays one commit as a proof does (--here: the working folder)
        if "--here" in rest:
            rest.remove("--here")
        elif rest and rest[0] != "compare":
            game, frozen = freeze()
            NC.FROZEN = str(frozen)
            os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
            sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
            print(f"nightrun measure: playing commit {game} (exported to {frozen})", flush=True)
        keep_awake(True)
        import measure as MS
        return MS.main(rest)
    if cmd == "guided":
        at = opt(rest, "--frozen")                   # beside a roaming run: the commit that run plays
        if "--here" in rest:
            rest.remove("--here")
        elif not (rest and rest[0] == "list"):
            frozen = Path(at) if at else freeze()[1]
            NC.FROZEN = str(frozen)
            os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
            sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
            print(f"guided: playing commit {frozen.name}", flush=True)
        keep_awake(True)
        import guided as GD
        return GD.main(rest, opt)
    if cmd == "quests":                          # NR19: Floor 1's untested quests and systems, several testers at once
        if "--here" in rest:
            rest.remove("--here")
        elif not (rest and rest[0] == "list"):
            frozen = freeze()[1]
            NC.FROZEN = str(frozen)
            os.environ["SPIRE_LOCAL"] = str(NC.ROOT / ".local")
            sys.path[:0] = [str(frozen / "tools" / "nightrun"), str(frozen / "tools")]
            print(f"quests: playing commit {frozen.name}", flush=True)
        keep_awake(True)
        import quests as QS
        return QS.main(rest, opt)
    if cmd == "nightly":
        return nightly(rest)
    if cmd == "selftest":
        import coverage as CV
        import report as RP
        import watchdog as WD
        import head as HD
        import saddle as SD                      # HL10: the testers' First Saddle rule still matches the quest
        import prove as PV
        ok = CV.selftest() and RP.selftest() and WD.selftest() and HD.keepup_selftest() and PV.real_player_selftest() and SD.selftest()
        import autopilot as APL
        ok = APL.selftest_planted() and ok         # the autopilot never spams /pilot fightkit (Jay, 2026-12-22)
        import shopper as SH                     # SH8: the testers' shop round still matches the window and catalogue
        ok = SH.selftest_planted() and ok
        import measure as MS                     # the measured hunt's gold count and its doubts
        ok = MS.selftest() and ok
        import quests as QS                      # NR19: every direction's quest and giver are real
        ok = QS.selftest() and ok
        import guided as GD                      # every proof has a written direction, every person is on the map
        ok = GD.selftest() and ok
        import party as PT                       # NR4: the party's places and moves
        ok = PT.selftest() and ok
        import handcheck as HC                   # the hands read refusals only from the game's answer (2026-12-22)
        ok = HC.selftest() and ok
        ok = NC.jay_selftest() and ok            # a night holds off while Jay is in the game (2026-12-28)
        # a frozen export's walking map must read the game's item file through SPIRE_LOCAL (2026-12-09)
        wl = (ROOT / "maps" / "wilds.py").read_text(encoding="utf-8")
        if 'os.environ.get("SPIRE_LOCAL")' not in wl or t_frozen_env not in Path(__file__).read_text(encoding="utf-8"):
            print("nightrun selftest: the frozen walking map would not find the game's item file (SPIRE_LOCAL)")
            ok = False
        print("nightrun selftest:", "ok" if ok else "FAILED")
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
