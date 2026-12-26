#!/usr/bin/env python3
"""A raid of Pilots against a Floor 2 boss, from full health, on the local server (the lead's round 6 of the Floor 2
walk, 2026-12-08). Drives tools/claude_play.py's party mode: up to ten clients, two Pilots per test account (the
server's limit); the extra accounts come from tools/raid_accounts.sh.

    python tools/raid_play.py start [n]                 log in the first n Pilots of RAID (default 10)
    python tools/raid_play.py setup <level> <boss> [n]  potions, Floor 2 gear, arrows, level, a party at the boss
    python tools/raid_play.py fight <seconds> [n] [boss]  the leader follows the boss anywhere in its hall (FW4), the
                                                        rest assist from range; then the tally
    python tools/raid_play.py tally [since]             kill, deaths, deaths right after a warned hit, dodges
    python tools/raid_play.py stop [n]
    python tools/raid_play.py client                    make .local/client_raid for the raid test server
    python tools/raid_play.py skills [n]                level-55 skills for the Pilots (raid test server only, logged out)
    python tools/raid_play.py realkit <level> [n]       (PL2) the Pilots made the night testers' real player of that level:
                                                        gear, purse, potions, ham, arrows, and their trained skills
    python tools/raid_play.py setup <level> <boss> <n> <tier>   (after realkit) only the quest weapon and armour at that
                                                        tier, the boss's hall; nothing else handed out
    python tools/raid_play.py phases <n> <boss> <HH:MM:SS>  the fight per boss phase: time, damage dealt a second, each
                                                        Pilot's damage taken a minute, potions and deaths

Group content by Jay's rules (2026-12-22: the party forms, shops and gets ready in the temple and leaves together; the
tank holds the boss with Challenge, "exeta res", standing next to it; healers keep the tank above 90%), played by the night testers' own code:
    python tools/raid_play.py group-prep <boss> <n> <level> [tier]  (Pilots logged out) the real player of the level;
                                                        for Floor 2 at Highrest's temple in Floor 2's quest gear
    python tools/raid_play.py open-ways                 (raid server stopped) the Passes of Floors 1 and 2 open
    python tools/raid_play.py group <boss> <n> <level>  temple, party, shops, blessings, the walk, the door, the fight
    python tools/raid_play.py group <boss> <n> <level> --planted   the same, every client ignoring the boss warnings
                                                        by party.py's rules; its report and the per-phase numbers
    python tools/raid_play.py group-selftest            offline check of the above (no client, no server)

With SPIRE_CLIENT_SET=raid set, every command plays on the raid test server (tools/raid_server.sh, its own ports and
database) instead of Jay's live server.

boss: brute (the Horn Brute at the Pass), aurochs (the Crowned Aurochs' hall), hound (the Gate Hound's pit) or axe
(the Axe-Lord's hall). A raid of 4 is one Pilot of each class (PARTY4). No test command touches the boss: it
is fought from full health. The level comes before the potions: at level 2 a Pilot cannot carry 80 of them.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "maps"))
import autopilot as AP  # noqa: E402
RAID = [("tank", "Pilot Vanguard", "autopilot"), ("rng", "Pilot Ranger", "autopilot"), ("scout", "Pilot Scout", "autopilot2"),
        ("sage", "Pilot Sage", "autopilot2"), ("heal", "Pilot Healer", "autopilot3"), ("bulw", "Pilot Bulwark", "autopilot3"),
        ("arch", "Pilot Archer", "autopilot4"), ("seer", "Pilot Seer", "autopilot4"), ("magus", "Pilot Magus", "autopilot5"),
        ("mend", "Pilot Mender", "autopilot5")]
MELEE = {"bulw"}   # the raid's Vanguards besides the tank
SPOTS = {"brute": (2156, 1072, 7), "aurochs": (2150, 1030, 4),
         "hound": (1232, 1068, 7), "axe": (1231, 1032, 4)}   # PL2: gathered out of sight of the Gate Hound and the Axe-Lord
BOSS = {"brute": "Horn Brute", "aurochs": "Crowned Aurochs", "hound": "Gate Hound", "axe": "Axe-Lord of the Stair",
        "matron": "Drain Matron"}
# where the tank looks for a boss it cannot see (PL2: the party gathers out of the Floor 1 bosses' sight, so their own
# spawn points, server/data-spirebound/lib/spirebound/world_points.lua)
HOME = {"hound": (1232, 1079, 7), "axe": (1231, 1024, 4),
        "brute": (2156, 1065, 7), "aurochs": (2150, 1020, 4)}   # PL2 Floor 2: f2_field_spawn, f2_boss_spawn
# (PL2, 2026-12-22) a party of four is one of each class, as the night testers' party is: not the raid's first four
PARTY4 = ("tank", "rng", "heal", "sage")   # a party of three (the Gate Hound is posted for 3) takes the first three
CLASS = {4: "Vanguard", 3: "Ranger", 1: "Arcanist", 2: "Mystic"}
VOC = {"tank": 4, "rng": 3, "scout": 3, "sage": 1, "heal": 2, "bulw": 4, "arch": 3, "seer": 2, "magus": 1, "mend": 2}
OFFS = [(0, 0), (-3, 2), (3, 2), (-2, 3), (2, 3), (1, 0), (-4, 3), (4, 3), (-1, 4), (1, 4)]


def cp(*args, timeout=1800):
    return subprocess.run([sys.executable, str(ROOT / "tools" / "claude_play.py"), *args], cwd=ROOT, capture_output=True,
                          text=True, timeout=timeout).stdout


def logdir() -> Path:
    if AP.CLIENT_SET:                                    # SPIRE_CLIENT_SET=raid: the raid test server's own client
        for b in AP.write_dirs():
            for f in b.rglob("autopilot_log_tank.txt"):
                return f.parent
        return AP.write_dirs()[0] if AP.write_dirs() else Path(".")
    for f in (Path(os.environ.get("APPDATA", "")) / "otcr").rglob("autopilot_log_tank.txt"):
        if "_f2w" not in str(f) and "_night" not in str(f):
            return f.parent
    return Path(os.environ.get("APPDATA", "")) / "otcr" / "otclient" / "otclient"


def raid(n):
    if n <= 4:
        by = {r[0]: r for r in RAID}
        return [by[tag] for tag in PARTY4[:n]]
    return RAID[:n]


def setup(level, boss, n, real_tier=None):
    """real_tier (PL2): the Pilots were made real players of the level by `realkit` (gear, supplies and skills of the
    night testers' real player); only the class quest weapon and armour at that tier are added, nothing else given."""
    cx, cy, z = SPOTS[boss]
    moves = {}
    for (tag, name, _acc), (dx, dy) in zip(raid(n), OFFS):
        if real_tier is not None:
            fl = 2 if boss in FLOOR2 else 1
            st = [{"do": "say", "text": "/pilot stairkey" if fl == 1 else "/pilot openfloor"},
                  {"do": "say", "text": f"/pilot gear {real_tier} {fl}"}]
            if fl == 2:                                  # the boss trip a Highrest player buys (BOSS_SUPPLY_F2)
                st += [{"do": "say", "text": f"/pilot give {item}, {cnt}"} for item, cnt in BOSS_SUPPLY_F2[VOC[tag]] if cnt]
            st += [{"do": "say", "text": "/pilot heal"}, {"do": "inventory"}, {"do": "watch", "seconds": 2},
                  {"do": "jump", "to": [cx + dx, cy + dy, z]}, {"do": "watch", "seconds": 3}]
        else:
            st = [{"do": "say", "text": "/pilot openfloor"}, {"do": "say", "text": "/pilot emptybag"}, {"do": "say", "text": f"/pilot level {level}"},
              {"do": "say", "text": "/pilot give 236, 60"}, {"do": "say", "text": "/pilot give 266, 60"},
              {"do": "say", "text": "/pilot give 237, 80"}, {"do": "say", "text": "/pilot gear 3 2"},
              {"do": "say", "text": "/pilot kit"}, {"do": "say", "text": "/pilot heal"}, {"do": "inventory"},
              {"do": "watch", "seconds": 2}, {"do": "jump", "to": [cx + dx, cy + dy, z]}, {"do": "watch", "seconds": 3}]
        if tag == "tank":
            st.append({"do": "party", "invite": [nm for t, nm, _a in raid(n) if t != "tank"], "share": True, "seconds": 90})
        else:
            st = [{"do": "watch", "seconds": 4}] + st + [{"do": "party", "join": "Pilot Vanguard", "seconds": 90}]
        moves[tag] = st
    return moves


def fight(sec, n, boss="aurochs"):
    """The leader follows the boss anywhere in its hall (FW4, 2026-12-21: a plain hunt lost it 78% of the time to its
    charges and its vanish trick); the rest assist the leader from range."""
    a = {"type": "assist", "leader": "Pilot Vanguard", "seconds": sec, "ranged": True, "radius": 14, "leash": 9}
    tank = {"type": "chase", "boss": BOSS[boss], "seconds": sec, "home": list(HOME.get(boss, SPOTS[boss]))}
    # (FW4 rerun, 2026-12-22) the Bulwark is a Vanguard: it fights next to the boss, as a real one would (it was told to
    # keep its distance like the casters, and stepped back from the boss for the whole first raid)
    melee = dict(a, ranged=False, radius=8)
    # (PL2, 2026-12-22) a Mystic heals a party member only within 6 tiles (the autopilot's ally heals), and with the
    # raid's leash of 9 the Pilot Healer shot the Axe-Lord from 11 tiles behind the tank for 4.4 minutes and never cast
    # Mend Other or Springtide while the Vanguard drank its 24 potions and died: a healer stays within 5 of the tank
    healer = dict(a, leash=5)
    return {t: (dict(tank) if t == "tank" else dict(melee) if t in MELEE else dict(healer) if VOC.get(t) == 2 else dict(a))
            for t, _nm, _a in raid(n)}


def tally(since: float, n: int, boss: str):
    d = logdir()
    out, first, kill = [], None, None
    for tag, name, _a in raid(n):
        f = d / f"autopilot_log_{tag}.txt"
        if not f.exists():
            continue
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        deaths, warned, dodges, last_warn = 0, 0, 0, None
        for ln in lines:
            m = re.match(r"\s*([\d.]+)\s+(.*)", ln)
            if not m or float(m.group(1)) < since:
                continue
            t, text = float(m.group(1)), m.group(2)
            if "dodging" in text:
                dodges += 1
            if "talk (35)" in text and BOSS[boss] in text:
                last_warn = t
            if "loses" in text and BOSS[boss].lower() in text.lower() and first is None:
                first = t
            if "Boss Sigil" in text and BOSS[boss] in text and kill is None:
                kill = t
            if "You died" in text:
                deaths += 1
                if last_warn is not None and t - last_warn <= 3:
                    warned += 1
        out.append(f"{name}: deaths {deaths} (of them within 3 s of a warning yell {warned}), dodges {dodges}")
    return out, first, kill


# (FW4 rerun, 2026-12-22) skills a climber of the raid's level has really trained. /pilot level raises the level only, so
# the level-55 Pilots fought with sword 17 to 20, distance 16 to 27 and magic level 12 to 14: the Vanguards and Rangers
# dealt 0.4 to 3 a second. These come from the night testers, who trained theirs by playing (level 29 to 30: sword 59,
# distance 62 to 63, magic level 36 to 37), raised along Tibia's curve to level 55. An estimate, said so in every report.
SKILLS_55 = {4: dict(skill_sword=75, skill_axe=75, skill_club=75, skill_shielding=70, maglevel=8),
             3: dict(skill_dist=78, skill_shielding=50, maglevel=15),
             1: dict(maglevel=52, skill_shielding=25), 2: dict(maglevel=52, skill_shielding=25)}


def set_skills(n):
    """Write SKILLS_55 for the raid's Pilots into the raid test server's database (the Pilots must be logged out)."""
    if AP.CLIENT_SET != "raid":
        raise SystemExit("raid_play: skills are only set on the raid test server's database (SPIRE_CLIENT_SET=raid)")
    sql = []
    for voc, cols in SKILLS_55.items():
        names = ",".join(f"'{nm}'" for _t, nm, _a in raid(n))
        sets = ", ".join(f"{k}={v}" for k, v in cols.items())
        sql.append(f"UPDATE players SET {sets} WHERE vocation={voc} AND name IN ({names});")
    r = subprocess.run(["wsl", "-u", "root", "--", "mysql", "-h127.0.0.1", "-uspire", "-pspiretest", "spirebound_raid", "-e",
                        " ".join(sql) + " SELECT name, vocation, skill_sword, skill_dist, maglevel FROM players WHERE name LIKE 'Pilot %' AND level > 20;"],
                       capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"))
    return r.stdout + r.stderr


# (PL2, 2026-12-22) the night testers' own trained skills at level 29 to 30 (read from the night database that day): what
# a level-30 player of each class really has, used as they are (no curve).
SKILLS_30 = {4: dict(skill_sword=56, skill_axe=10, skill_club=10, skill_shielding=51, maglevel=4),
             3: dict(skill_dist=60, skill_shielding=10, maglevel=13),
             1: dict(maglevel=39, skill_shielding=20), 2: dict(maglevel=36, skill_shielding=19)}


# (PL2 Floor 2, 2026-12-22) skills at level 45, between the night testers' own at 30 (SKILLS_30) and the FW4 estimate at
# 55 (SKILLS_55), about two thirds of the way along. An estimate, said so in the report.
SKILLS_45 = {4: dict(skill_sword=68, skill_axe=10, skill_club=10, skill_shielding=63, maglevel=6),
             3: dict(skill_dist=71, skill_shielding=25, maglevel=14),
             1: dict(maglevel=47, skill_shielding=23), 2: dict(maglevel=46, skill_shielding=22)}
SKILLS_AT = {30: SKILLS_30, 45: SKILLS_45, 55: SKILLS_55}
FLOOR2 = ("brute", "aurochs")
# (PL2 Floor 2) the potions a player takes to a Floor 2 boss, bought from Quartermaster Tavish of Highrest (strong
# health 236 at 115 gold, strong mana 237 at 108, health 266 at 50, mana 268 at 56), on top of the tester's least
# (head.py SUPPLY, given by realkit). About what FW4's raid carried; checked against the purse in realkit.
BOSS_SUPPLY_F2 = {4: [(236, 50), (268, 20)], 3: [(236, 40), (237, 30)], 1: [(236, 15), (237, 70)], 2: [(236, 15), (237, 70)]}
PRICE = {236: 115, 237: 108, 266: 50, 268: 56}
PURSE_TOP = 31


def raid_sql(q: str):
    r = subprocess.run(["wsl", "-u", "root", "--", "mysql", "-h127.0.0.1", "-uspire", "-pspiretest", "spirebound_raid", "-N", "-e", q],
                       capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"))
    if r.returncode != 0:
        raise SystemExit(f"raid database: {r.stderr.strip()[:300]}")
    return r.stdout


def realkit(level: int, n: int):
    """Make the Pilots what the night testers count as a real player of this level (tools/nightrun/prove.py
    real_player: health, mana and capacity of the level, the Armoury pieces it may wear, its purse, and HD.SUPPLY's
    potions, ham and arrows), on the raid test server's database, then the skills of the level (SKILLS_AT). The Pilots must be logged out."""
    if AP.CLIENT_SET != "raid":
        raise SystemExit("raid_play: realkit only writes the raid test server's database (SPIRE_CLIENT_SET=raid)")
    # 2026-12-23: a Pilot still in the game (a client closed a moment ago is kicked by ping timeout a minute later)
    # saves itself over these changes when it logs out: the run then played level 2 characters. The server log's
    # last login/logout line per Pilot says who is still in.
    log = ROOT / ".local" / "raid" / "server.log"
    if log.exists():
        last = {}
        for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()[-4000:]:
            if "raid server start" in ln:          # a restart logs everyone out without a line
                last = {}
            m = re.search(r"^\[(\d+)-(\d+)-(\d+) (\d+):(\d+):(\d+)\.\d+\] \[info\] (Pilot \w+) has logged (in|out)", ln)
            if m:
                y, d, mo, hh, mi, ss = (int(v) for v in m.groups()[:6])     # the log writes year-day-month
                last[m.group(7)] = (m.group(8), __import__("datetime").datetime(y, mo, d, hh, mi, ss))
        # a death logs no "logged out": a character dead since its last login whose client never logged in again is
        # out (the death table's time); players_online lags and is not trusted
        died = {}
        for row in raid_sql("SELECT p.name, MAX(d.time) FROM player_deaths d JOIN players p ON p.id = d.player_id "
                            "WHERE p.name LIKE 'Pilot %' GROUP BY p.name").splitlines():
            if "\t" in row:
                nm, t_ = row.split("\t")
                died[nm] = __import__("datetime").datetime.fromtimestamp(int(t_))
        inside = sorted(nm for nm, (s, at) in last.items() if s == "in" and not (nm in died and died[nm] >= at))
        if inside:
            raise SystemExit(f"raid_play: still logged in on the raid server ({', '.join(inside)}): wait for their "
                             "logout (a closed client is kicked about a minute later), or the logout save undoes the kit")
    sys.path.insert(0, str(ROOT / "tools" / "nightrun"))
    import client as NC                                  # noqa: E402 (the night testers' tools, pointed at the raid database)
    import prove                                         # noqa: E402
    night_wsl = NC.wsl
    NC.wsl = lambda cmd, timeout=900: night_wsl(cmd.replace("spirebound_night", "spirebound_raid"), timeout)
    # (PL2 Floor 2) ECONOMY.md's purse model ends at level 31 (Floor 1's grounds): above it the purse of level 31 is
    # used, an underestimate, said so in the report. Armour stays Floor 1's Armoury pieces; `setup` adds Floor 2's class
    # quest weapon and armour at the tier asked.
    night_purse = prove.purse_for
    prove.purse_for = lambda cls, lv: night_purse(cls, min(lv, PURSE_TOP))
    out = []
    try:
        for tag, name, _a in raid(n):
            cls = CLASS[VOC[tag]]
            out += prove.real_player(name, cls, level)
    finally:
        NC.wsl = night_wsl
    names = ",".join(f"'{nm}'" for _t, nm, _a in raid(n))
    skills = SKILLS_AT.get(level, SKILLS_30)
    for tag, name, _a in raid(n):
        cost = sum(PRICE[i] * c for i, c in BOSS_SUPPLY_F2[VOC[tag]]) if level >= 35 else 0
        if cost:
            out.append(f"  {name}: a Floor 2 boss trip's potions cost {cost:,} gold "
                       f"(the purse at level {level}: {prove.purse_for(CLASS[VOC[tag]], level):,})")
    prove.purse_for = night_purse
    for voc, cols in skills.items():
        raid_sql(f"UPDATE players SET {', '.join(f'{k}={v}' for k, v in cols.items())} WHERE vocation={voc} AND name IN ({names});")
    out.append(raid_sql(f"SELECT name, level, healthmax, manamax, skill_sword, skill_dist, skill_shielding, maglevel FROM players "
                        f"WHERE name IN ({names})"))
    return "\n".join(out)


def phases(n: int, boss: str, since: str, roster=None, run_start=None):
    """PL2: a fight's numbers per phase. The boss's health comes from the server log's [bosslog] lines (dev_bosslog.lua,
    every 5 s); each Pilot's damage taken, potions and deaths from its client log, put on the server's clock by its
    login line. Phases: the boss's own (phase=1, 2, 3 in the log). since: the server log time the fight began after,
    "HH:MM:SS"."""
    from datetime import datetime, timedelta
    srv = (ROOT / ".local" / "raid" / "server.log").read_text(encoding="utf-8", errors="replace").splitlines()
    day = None
    logins, hp = {}, []
    for ln in srv:
        m = re.match(r"\[(\d{4})-(\d\d)-(\d\d) (\d\d:\d\d:\d\d)\.\d+\] \[info\] (.*)", ln)
        if not m:
            continue
        y, a, b, clock, text = m.groups()
        ts = datetime.strptime(f"{y}-{b}-{a} {clock}", "%Y-%m-%d %H:%M:%S")   # the server writes year-day-month
        mm = re.match(r"(Pilot \w+) has logged in", text)
        if mm and run_start is not None:
            # a group run's clients start fresh: the first login since the run began is the log's first "in game as"
            # (a death logs in again later, 2026-12-23)
            if ts >= run_start - timedelta(seconds=5) and mm.group(1) not in logins:
                logins[mm.group(1)] = ts
        if clock < since or (run_start is not None and ts < run_start):   # (a run past midnight: clock alone misleads)
            if mm and run_start is None:
                logins[mm.group(1)] = ts
            continue
        day = day or ts
        if mm and run_start is None:
            logins[mm.group(1)] = ts
        mm = re.match(r"\[bosslog\] (.+?) hp=(\d+) max=(\d+) pct=(\d+) phase=(\d+) fight_s=(\d+) headcount=(\d+) enrage=([\d.]+)", text)
        if mm and mm.group(1) == BOSS[boss]:
            hp.append(dict(t=ts, hp=int(mm.group(2)), max=int(mm.group(3)), phase=int(mm.group(5)), fs=int(mm.group(6)),
                           head=int(mm.group(7)), enrage=float(mm.group(8))))
    if not hp:
        return f"no [bosslog] lines for {BOSS[boss]} after {since}"
    # the fight: from the first line to the last (a reset starts over: fight_s falls)
    fights, cur = [], [hp[0]]
    for h in hp[1:]:
        if h["fs"] < cur[-1]["fs"] or (h["t"] - cur[-1]["t"]).total_seconds() > 30:
            fights.append(cur)
            cur = []
        cur.append(h)
    fights.append(cur)
    f = max(fights, key=len)
    start, end = f[0]["t"] - timedelta(seconds=f[0]["fs"]), f[-1]["t"]
    spans = []
    for ph in sorted({h["phase"] for h in f}):
        rows = [h for h in f if h["phase"] == ph]
        a = start if ph == f[0]["phase"] else rows[0]["t"]
        spans.append((ph, a, rows[-1]["t"], rows[0]["hp"], rows[-1]["hp"]))
    lines = [f"{BOSS[boss]}: fight {start:%H:%M:%S} to {end:%H:%M:%S} ({(end - start).total_seconds():.0f} s), "
             f"health {f[0]['hp']} to {f[-1]['hp']} of {f[0]['max']} ({100 * f[-1]['hp'] // f[0]['max']}% left), "
             f"headcount {max(h['head'] for h in f)}, enrage at the end x{f[-1]['enrage']}"]
    for ph, a, b, h0, h1 in spans:
        secs = max(1.0, (b - a).total_seconds())
        lines.append(f"  phase {ph}: {a:%H:%M:%S} to {b:%H:%M:%S}, {secs:.0f} s, boss health {h0} to {h1}: "
                     f"{(h0 - h1) / secs:.0f} a second dealt")
    d = logdir()
    for tag, name, _a in (roster or raid(n)):
        p = d / f"autopilot_log_{tag}.txt"
        if not p.exists() or name not in logins:
            lines.append(f"  {name}: no log or no login")
            continue
        L = p.read_text(encoding="utf-8", errors="replace").splitlines()
        t0 = None
        for ln in L:
            mm = re.match(r"\s*([\d.]+)\s+in game as ", ln)
            if mm:
                t0 = float(mm.group(1))
                if run_start is not None:
                    break
        if t0 is None:
            continue
        base = logins[name] - timedelta(seconds=t0)
        per = {ph: dict(dmg=0, hp=0, mp=0, deaths=0) for ph, *_ in spans}
        low = 100
        for ln in L:
            mm = re.match(r"\s*([\d.]+)\s+(.*)", ln)
            if not mm:
                continue
            ts = base + timedelta(seconds=float(mm.group(1)))
            if ts < start or ts > end + timedelta(seconds=5):
                continue
            ph = next((s[0] for s in spans if s[1] <= ts <= s[2] + timedelta(seconds=5)), spans[-1][0])
            text = mm.group(2)
            x = re.search(r"You lose (\d+) hitpoints", text)
            if x:
                per[ph]["dmg"] += int(x.group(1))
            if re.search(r"Using one of \d+ (health|great health|strong health)", text):
                per[ph]["hp"] += 1
            if re.search(r"Using one of \d+ .*mana", text):
                per[ph]["mp"] += 1
            if "DEATH at" in text:
                per[ph]["deaths"] += 1
            x = re.search(r"health (\d+)%", text)
            if x:
                low = min(low, int(x.group(1)))
        parts = []
        for ph, a, b, *_ in spans:
            mins = max(1.0, (b - a).total_seconds()) / 60
            v = per[ph]
            parts.append(f"ph{ph} {v['dmg'] / mins:.0f}/min taken, {v['hp']} health and {v['mp']} mana potions"
                         + (f", {v['deaths']} death" if v["deaths"] else ""))
        cls = CLASS[VOC[tag]] if tag in VOC else next((c for t_, _n, _a, c in GROUP if t_ == tag), "?")
        lines.append(f"  {name} ({cls}): lowest {low}%; " + "; ".join(parts))
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------------- group content (PL2)
# (Jay, 2026-12-22, through the lead) "if they are doing any group content, they always need to party before they leave
# the temple area ... all forming of the party, gearing up, anything else should be done before leaving"; "vanguard
# needs to be spamming the spell to draw aggro ... the healers need to heal the tank when he drops below 90% health. its
# top priority tank stays alive". A boss measurement is played by the night testers' own code, pointed at the raid test
# server, so the two can never drift: tools/nightrun/head.py's Tester (shops, blessings, potions, the spell rotation, a
# fair client: no test command and 10 frames a second) and tools/nightrun/party.py's Party (ready_up in the temple,
# at_door, the tank in first, the not-trusted mark). The client's own rules come with it (autopilot.lua: Challenge,
# "exeta res", for the tank of a boss fight, cast next to it (Jay, 2026-12-24: Rally Cry is now a party speed buff and
# challenges nothing), the others wait until the tank has it, healers keep the tank above 90%).
# Only what a night party cannot hold is added here: more than four members, and the way to Floor 2's bosses.
GROUP = [  # tag (the client's files), character, account (two per account: Canary's limit), class
    ("vanguard", "Pilot Vanguard", "autopilot", "Vanguard"), ("ranger", "Pilot Ranger", "autopilot", "Ranger"),
    ("arcanist", "Pilot Sage", "autopilot2", "Arcanist"), ("mystic", "Pilot Healer", "autopilot3", "Mystic"),
    ("vanguard2", "Pilot Bulwark", "autopilot3", "Vanguard"), ("ranger2", "Pilot Scout", "autopilot2", "Ranger"),
    ("mystic2", "Pilot Seer", "autopilot4", "Mystic"), ("ranger3", "Pilot Archer", "autopilot4", "Ranger"),
    ("arcanist2", "Pilot Magus", "autopilot5", "Arcanist"), ("mystic3", "Pilot Mender", "autopilot5", "Mystic"),
]
# boss -> the floor, where the party waits before going in (outside the boss's room: head.py NEEDS_PARTY), the boss's
# own spot (the tank's chase home) and rounds of a minute at most. door None: the labyrinth's last teleport sets the
# party down at the hall (party.py labyrinth). Floor 1's Gate Hound is played on the way to the Axe-Lord, as the night
# party plays it: its kill and a Stonehorn Ram are two of the Stair Key's three pieces, earned in the game.
GROUP_BOSSES = {
    "hound": dict(floor=1, boss="Gate Hound", door="gate_pass_1", home="gate_hound_spawn"),
    "axe": dict(floor=1, boss="Axe-Lord of the Stair", door=None, home="axe_lord_spawn"),
    "brute": dict(floor=2, boss="Horn Brute", door=(2155, 1083, 7), home="f2_field_spawn", rounds=8),
    "aurochs": dict(floor=2, boss="Crowned Aurochs", door=None, home="f2_boss_spawn", rounds=12),
    # (lead, 2026-12-25) the Underkeep's Wing 2: reached from Hearthgate, but it opens with Floor 2, so its party wears
    # Floor 2's gear ("gear"). Her spot is the map's (maps/layout_floor1.py wings), which has no named point
    "matron": dict(floor=1, gear=2, boss="Drain Matron", door=None, home=(1298, 1283, 8), rounds=8),
}
UK_PORTAL = (1242, 1271, 8)          # the way into Wing 2 (uk_door2), stepped onto from the west
# the party's stops in Wing 2, a room at a time, all together; the last is her own room, 9 tiles or more from her
UK_STOPS = [(1251, 1257, 8), (1259, 1260, 8), (1267, 1264, 8), (1275, 1274, 8), (1287, 1275, 8)]
F2_LABYRINTH = ("f2_lab1_up", "f2_lab2_up", "f2_lab3_up")   # the teleports up, z 7, 6 and 5 (maps/floor2_spire.py)
F2_TEMPLE, F2_TOWN = "f2_temple", 3                          # Highrest's temple; its town id (maps/layout_floor.py: n + 1)
AXE_HALL = [(1231, 1024, 4), (1222, 1021, 4), (1226, 1030, 4), (1239, 1024, 4), (1228, 1016, 4)]   # the hall, walked to find him
# (2026-12-23) the Horn Brute stays where an abandoned fight left him (12 tiles west of his spawn after fight 2), and
# the party waiting at his spawn saw nothing for two rounds and gave up: his basin, walked to find him
BRUTE_BASIN = [(2156, 1066, 7), (2146, 1066, 7), (2166, 1066, 7), (2156, 1058, 7), (2156, 1074, 7)]
GROUP_OUT = ROOT / ".local" / "raid" / "group"


def group_roster(n: int):
    return GROUP[:n]


def raid_set():
    """The night testers' modules, pointed at the raid test server and its client (never the night server: nothing
    here starts, stops or reads it). Returns (NC, HD, PT, WD)."""
    sys.path.insert(0, str(ROOT / "tools" / "nightrun"))
    import client as NC                                  # noqa: E402
    import head as HD                                    # noqa: E402
    import party as PT                                   # noqa: E402
    import watchdog as WD                                # noqa: E402
    if getattr(NC, "_raid_set", False):
        return NC, HD, PT, WD
    NC.CLIENT, NC.NAME = ROOT / ".local" / "client_raid", "otclient_raid"
    NC.LOGIN_PORT, NC.GAME_PORT = 8680, 7672
    NC.OUT = ROOT / ".local" / "raid"
    night_wsl = NC.wsl
    NC.wsl = lambda cmd, timeout=900: night_wsl(cmd.replace("spirebound_night", "spirebound_raid"), timeout)
    NC.server = lambda action="status": "raid_play: the night server is not this tool's"   # never the night server
    HD.CHEST_MEMORY = NC.OUT / "chests.json"
    for tag, _nm, _acc, cls in GROUP:
        HD.CLASSES[tag] = cls
    PT.FIGHTS.update({b["boss"]: (None, b["home"], b.get("rounds", 10)) for b in GROUP_BOSSES.values()
                      if b["boss"] not in PT.FIGHTS})
    NC._raid_set = True
    return NC, HD, PT, WD


def raid_party_class(PT, HD):
    class RaidParty(PT.Party):
        """party.py's Party for up to ten, on Floor 1 or 2. Every rule is the night party's own method; only who the
        members are, where they stand when gathered, and Floor 2's temple, Pass and labyrinth are told to it."""

        def __init__(self, testers, out, floor):
            super().__init__(testers, out)
            self.order, self.floor = [t.tag for t in testers], floor

        def members(self):
            return [self.m[k] for k in self.order if k in self.m]

        def stock_up(self, why, always=False, boss=True):
            # (lead, 2026-12-24) group-prep hands every member its gear and a boss trip's potions, so the party only
            # checks them: a member goes to town only when it is short (the night party sends everyone, and the
            # eight-player Axe-Lord run spent 17 minutes there). Blessings are not bought this way.
            # (2026-12-24) "short" is what ready_up checks (PT.readiness): the Gate Hound's fight left the tank one mana
            # potion under the 8 it wants, needs_town did not send it, and the run stopped "not ready"
            def short(t):
                # with a margin: the tank stocked to exactly the 8 mana potions ready_up wants drank one on the way back
                # and the run stopped again; below half a boss trip's load (BOSS_LOAD) it goes to town
                least, load = HD.SUPPLY[t.cls], PT.BOSS_LOAD.get(t.cls, (10, 10))
                want_hp, want_mp = max(min(least[0], 5), load[0] // 2), max(min(least[1], 10), load[1] // 2)
                return any("potions" in x for x in PT.readiness(t.st or {}, want_hp, want_mp))

            def fn(t):
                if t.needs_town() or short(t):
                    t.potion_cap = PT.BOSS_LOAD.get(t.cls) if boss else None
                    try:
                        t.town(f"party: stock up {why}")
                    finally:
                        t.potion_cap = None
                # a member below 90% rests in the temple until it is not (as a party waits for it), up to a minute
                for _ in range(6):
                    st = t.st or {}
                    if not st.get("maxHealth") or st.get("health", 0) >= 0.9 * st["maxHealth"]:
                        break
                    t.play([{"do": "wait", "seconds": 10}], "party: rest to full health")
            self.together(fn, f"stock up {why}")
            self.note("stocked", why=why, potions={t.tag: [HD.count(t.st, HD.HP_POTIONS), HD.count(t.st, HD.MANA_POTIONS)]
                                                    for t in self.members()})

        def gather(self, point, label):
            w = HD.wp()
            p = tuple(w[point]) if isinstance(point, str) else tuple(point)
            if self.floor == 2:      # ready_up gathers at Hearthgate's temple and labyrinth() at Floor 1's Pass
                if p == tuple(HD.places()["temple hearthgate"]):
                    p, label = tuple(w[F2_TEMPLE]), label.replace("the temple", "Highrest's temple")
                elif p == tuple(w["gate_pass_1"]):
                    p, label = tuple(w["f2_gate_pass_1"]), label.replace("the Pass", "Floor 2's Pass")

            def fn(t):
                i = self.order.index(t.tag)
                # three a row, nobody on another; at the Pass the rows start south of the gate's row, which has no
                # planned path (2026-12-23: nine queued in the 3-wide Pass behind a tank walking to the gate row)
                gate = p in (tuple(w["gate_pass_1"]), tuple(w.get("f2_gate_pass_1", (0, 0, 0))))
                goal = (p[0] + (i % 3) - 1, p[1] + (i // 3) + (1 if gate else 0), p[2])
                for _ in range(3):
                    if not t.st or t.st.get("z") != p[2]:
                        return
                    if max(abs(t.st["x"] - goal[0]), abs(t.st["y"] - goal[1])) <= 3:
                        return
                    steps = PT.PP.walk_steps(PT.here(t.st), goal)
                    # 2026-12-23: the Pass's gather point is on the gate's own row, which the map plans no path to
                    # (the gate opens in the game); the planner then gives one 200-tile walk that times out at the
                    # temple. A goal with no planned way is moved a row south (away from the gate), up to three rows,
                    # when the moved goal has one.
                    if len(steps) <= 1 and max(abs(t.st["x"] - goal[0]), abs(t.st["y"] - goal[1])) > 15:
                        for dy in (1, 2, 3):
                            alt = (goal[0], goal[1] + dy, goal[2])
                            alt_steps = PT.PP.walk_steps(PT.here(t.st), alt)
                            if len(alt_steps) > 1:
                                goal, steps = alt, alt_steps
                                break
                    t.play(steps, f"party: to {label}")
            self.together(fn, label)
            far = {t.tag: PT.here(t.st) for t in self.members()      # each row further back is allowed a tile more
                   if t.st and (t.st.get("z") != p[2] or max(abs(t.st["x"] - p[0]), abs(t.st["y"] - p[1]))
                                > 6 + self.order.index(t.tag) // 3)}
            if far:
                self.note("not_gathered", at=label, who=far)
            return not far

        def find_boss(self, boss, points):
            """(2026-12-23) The Axe-Lord leaves its spawn point (found 11 tiles west of it after a restart): the night
            party's fight waits at the spawn, sees nothing for two rounds and gives up. The party walks the hall
            together, point by point, until a member sees the boss; the fight then starts from there."""
            for i, pt_ in enumerate(points):
                if self.seen(boss):
                    break
                self.gather(pt_, f"the hall, looking for {boss} ({i + 1})")
            s = self.seen(boss)
            self.note("found", boss=boss, seen=s, at=PT.here(self.lead.st) if self.lead.st else None)
            return tuple(PT.here(self.lead.st)) if s and self.lead.st else None

        def at_door(self, door, boss):
            """(lead, 2026-12-26: the party waited its minute in the Drain Matron's sight and killed her before the
            fight was counted) for her the wait is at the stop before the last, and all walk in together after it."""
            res = super().at_door(door, boss)
            if boss == GROUP_BOSSES["matron"]["boss"]:
                self.gather(UK_STOPS[-1], "her den")
            return res

        def into_wing2(self):
            """(lead, 2026-12-25) the way to the Drain Matron on foot: the old grate in Hearthgate drops whoever steps on
            it into the Underkeep; through Wing 1 to the portal, one member at a time onto it. False, with a note of
            who is missing, when anyone did not get there: the fight needs them all."""
            w = HD.wp()

            def missing(there):
                who = {t.tag: PT.here(t.st) for t in self.members() if not t.st or not there(t.st)}
                if who:
                    self.note("left_behind", step="the Underkeep", who=who)
                return who
            below = lambda st: st.get("z") == w["underkeep_entry"][2]                  # noqa: E731
            inside = lambda st: below(st) and st["x"] > UK_PORTAL[0] + 3               # noqa: E731

            def down(t):
                for _ in range(3):
                    if below(t.st):
                        return
                    steps = PT.PP.walk_steps(PT.here(t.st), tuple(w["secret_s1"]))
                    steps[-1].update(arrive_z=w["underkeep_entry"][2], arrive_within=80)
                    t.play(steps, "party: down the old grate")
            self.together(down, "the old grate")
            if missing(below):
                return False
            self.gather((UK_PORTAL[0] - 3, UK_PORTAL[1], UK_PORTAL[2]), "the portal to Wing 2")
            for t in self.members():
                for _ in range(3):
                    if inside(t.st):
                        break
                    t.play(PT.PP.walk_steps(PT.here(t.st), (UK_PORTAL[0] - 1,) + UK_PORTAL[1:])
                           + [{"do": "stepshot", "dir": "east", "gap": 2}], "party: into Wing 2")
            return not missing(inside)

        def labyrinth(self):
            if self.floor != 2:
                return super().labyrinth()
            keep = PT.LABYRINTH
            PT.LABYRINTH = F2_LABYRINTH          # the same climb, Floor 2's teleports
            try:
                return super().labyrinth()
            finally:
                PT.LABYRINTH = keep
    return RaidParty


def wearable_tier(floor: int, level: int, tier: int) -> int:
    """The highest tier up to `tier` that a player of `level` can wear on `floor` (SpireGearData.TIER_LEVEL, read from the
    game's own table). 2026-12-23: tier 3 Floor 2 gear needs level 46, and the level-45 Horn Brute runs handed it out:
    the game would not count it as held ("You are fighting with no weapon in your hand!"), so the party fought bare."""
    text = (ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "gear_data.lua").read_text(encoding="utf-8")
    block = re.search(r"SpireGearData\.TIER_LEVEL = \{(.*?)\n\}", text, re.S)
    row = re.search(r"\[%d\] = \{([^}]*)\}" % floor, block.group(1)) if block else None
    need = {int(t): int(lv) for t, lv in re.findall(r"\[(\d+)\] = (\d+)", row.group(1))} if row else {}
    while tier > 1 and max([lv for t, lv in need.items() if t <= tier] or [0]) > level:
        tier -= 1
    return tier


def group_prep(boss: str, n: int, level: int, tier: int):
    """Before the run, in the database and the temple (as realkit is): the real player of the level, and for Floor 2
    at Highrest's temple with Highrest as home, wearing Floor 2's class quest weapon and armour at that tier (the
    night testers' kit-up gets them on Floor 1 only). The Pilots must be logged out; nothing here goes near a boss."""
    out = [ensure_ways_open(), realkit(level, n)]
    gear = GROUP_BOSSES[boss].get("gear", GROUP_BOSSES[boss]["floor"])
    fit = wearable_tier(gear, level, tier)
    if fit != tier:
        out.append(f"gear tier {tier} needs a higher level than {level}: tier {fit} given instead")
        tier = fit
    names = ",".join(f"'{nm}'" for _t, nm, _a, _c in group_roster(n))
    if GROUP_BOSSES[boss]["floor"] == 1:
        # (2026-12-23) home and place back on Floor 1: after a Horn Brute run the first four were still in Highrest and
        # the nine-player Axe-Lord run stood them there for 20 minutes trying to walk to Hearthgate's temple
        sys.path.insert(0, str(ROOT / "maps"))
        x, y, z = AP.world_points()["temple_hearthgate"]
        raid_sql(f"UPDATE players SET town_id=1, posx={x}, posy={y}, posz={z} WHERE name IN ({names})")
    if boss == "axe":
        # 2026-12-23: the night party collects the Stair Key's pieces on the way (the Gate Hound, a lap of the Rams); at
        # level 30 the Ram lap killed all four in the first run and the Axe-Lord was never reached. The key is opened by
        # the test command before the run (as open-ways opens the Pass), so the run measures the Axe-Lord itself.
        moves = {}
        for tag, name, acc in [(t, nm, a) for t, nm, a in RAID if nm in names]:
            moves[tag] = [{"do": "say", "text": "/pilot stairkey"}, {"do": "watch", "seconds": 2}]
        for tag, name, acc in [(t, nm, a) for t, nm, a in RAID if nm in names]:
            out.append(cp("start", "--as", tag, "--char", name, "--account", acc).strip().splitlines()[0])
        out.append(cp("party", json.dumps(moves), "--noshot")[-600:])
        for tag in moves:
            out.append(cp("stop", "--as", tag).strip())
    if GROUP_BOSSES[boss]["floor"] == 2:
        sys.path.insert(0, str(ROOT / "maps"))
        x, y, z = AP.world_points()[F2_TEMPLE]
        raid_sql(f"UPDATE players SET town_id={F2_TOWN}, posx={x}, posy={y}, posz={z} WHERE name IN ({names})")
    if gear == 2:
        moves = {}
        for tag, name, _acc in [(t, nm, a) for t, nm, a in RAID if nm in names]:
            # (2026-12-23) and the boss trip's potions a real player brings (BOSS_SUPPLY_F2): the testers' Floor 2
            # town trip buys none, and a Ranger with none leaves the party "not ready" (the fight not trusted)
            moves[tag] = ([{"do": "say", "text": f"/pilot gear {tier} 2"}]
                          + [{"do": "say", "text": f"/pilot give {item}, {cnt}"} for item, cnt in BOSS_SUPPLY_F2[VOC[tag]] if cnt]
                          + [{"do": "inventory"}, {"do": "watch", "seconds": 2}])
        for tag, name, acc in [(t, nm, a) for t, nm, a in RAID if nm in names]:
            out.append(cp("start", "--as", tag, "--char", name, "--account", acc).strip().splitlines()[0])
        out.append(cp("party", json.dumps(moves), "--noshot")[-600:])
        for tag in moves:
            out.append(cp("stop", "--as", tag).strip())
    return "\n".join(out)


def open_ways(floor_rec: dict | None = None) -> str:
    """The raid database's floor records with the field bosses down (Floors.isLabyrinthOpen): a kill by test accounts
    never opens a gate (Floors.onlyTesters), so the walk in to the Axe-Lord and the Aurochs needs the Pass opened here,
    as on a server where players have opened it. Run only while the raid server is stopped (it keeps the store in
    memory). floor_rec: for the self-check, {key: value hex} instead of the database."""
    import struct
    now = struct.pack("<d", float(int(__import__("time").time())))

    def entry(key: str, payload: bytes) -> bytes:
        k = key.encode()
        body = b"\x0a" + bytes([len(k)]) + k + b"\x12" + bytes([len(payload)]) + payload
        return b"\x0a" + bytes([len(body)]) + body

    rows = floor_rec if floor_rec is not None else dict(
        ln.split("\t") for ln in raid_sql("SELECT key_name, HEX(value) FROM kv_store WHERE key_name LIKE "
                                          "'spirebound-floors.floor-%'").splitlines() if "\t" in ln)
    done = {}
    for n in (1, 2):
        key = f"spirebound-floors.floor-{n}"
        v = bytes.fromhex(rows.get(key, "2A00"))
        if v[:1] != b"\x2a" or v[1] >= 0x80 or len(v) != v[1] + 2:
            raise SystemExit(f"open_ways: {key} is not the small record this expects ({v.hex()[:40]}...)")
        inner = v[2:]
        if b"fieldBossDeadAt" not in inner:
            inner += entry("fieldBossDeadAt", b"\x19" + now)
        new = b"\x2a" + bytes([len(inner)]) + inner
        done[key] = new.hex().upper()
        if floor_rec is None and new != v:
            raid_sql(f"DELETE FROM kv_store WHERE key_name='{key}'; INSERT INTO kv_store (key_name, timestamp, value) "
                     f"VALUES ('{key}', {int(__import__('time').time() * 1000)}, UNHEX('{done[key]}'))")
    return done if floor_rec is not None else "the field bosses of Floors 1 and 2 count as down in the raid database"


def raid_ways_rows() -> dict:
    return dict(ln.split("\t") for ln in raid_sql("SELECT key_name, HEX(value) FROM kv_store WHERE key_name LIKE "
                                                 "'spirebound-floors.floor-%'").splitlines() if "\t" in ln)


def hound_alive(log_text: str | None = None, now: float | None = None) -> bool:
    """(2026-12-24) the Gate Hound stands at the Pass and is back 10 minutes after a kill (SpireBoss.FIELD_RESPAWN): the
    eight-player Axe-Lord run met him on its gather point, fought him there, and four ended in his arena unable to get
    back through the testers standing in their rows. Alive when the raid server has started since his last kill, or that
    kill is 10 minutes old. log_text/now: for the self-check."""
    import time
    from datetime import datetime
    if log_text is None:
        f = ROOT / ".local" / "raid" / "server.log"
        log_text = f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""
    last_kill, started = None, None
    for ln in log_text.splitlines()[-20000:]:
        m = re.match(r"^\[(\d+)-(\d+)-(\d+) (\d+):(\d+):(\d+)", ln)
        if m and "Gate Hound killed" in ln:
            y, d, mo, hh, mi, ss = (int(v) for v in m.groups())       # the log writes year-day-month
            last_kill = datetime(y, mo, d, hh, mi, ss).timestamp()
        sm = re.search(r"raid server start (\d+)-(\d+)-(\d+) (\d+):(\d+):(\d+)", ln)
        if sm:
            started = datetime(*(int(v) for v in sm.groups())).timestamp()
    if last_kill is None or (started and started > last_kill):
        return True
    return (now or time.time()) - last_kill >= 600


def ways_open() -> bool:
    """True when the raid database already has the field bosses of Floors 1 and 2 down (open_ways would change nothing)."""
    rows = raid_ways_rows()
    want = open_ways(dict(rows))
    return all(rows.get(k, "") == v for k, v in want.items())


def ensure_ways_open() -> str:
    """(lead, 2026-12-24) the Pass seal: two boulders at the labyrinth's foot that go only once Floor 1's labyrinth is
    recorded open. A rebuilt raid server had lost the record, and four of eight testers stood at the boulders while the
    other four climbed. open_ways writes the store, which the server keeps in memory, so the raid server is stopped for
    it and started again (the Pilots must be logged out, as for the rest of group-prep)."""
    if ways_open():
        return "the Passes of Floors 1 and 2 are open in the raid database"
    sh = ROOT / ".local" / "raid_server.sh"
    sh.write_bytes((ROOT / "tools" / "raid_server.sh").read_bytes().replace(b"\r", b""))
    tree = ROOT / ".local" / "raid" / "headtree"
    env = ["env"] + ([f"SPIRE_WIN_REPO={wsl_path(tree)}"] if tree.exists() else []) + \
          [f"SPIRE_RAID_LOGDIR={wsl_path(ROOT / '.local' / 'raid')}"]

    def server(cmd):
        r = subprocess.run(["wsl", "-u", "root", "-e"] + env + ["bash", wsl_path(sh), cmd], capture_output=True,
                           text=True, env=dict(os.environ, MSYS_NO_PATHCONV="1"), timeout=900)
        return (r.stdout.strip().splitlines() or [""])[-1]
    server("stop")
    open_ways()
    up = server("start")
    if not ways_open():
        raise SystemExit("raid_play: the Passes are still closed in the raid database after open-ways")
    return f"the Passes were closed in the raid database (a rebuild loses them): opened, raid server restarted ({up})"


def wsl_path(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def group_fight(boss: str, n: int, level: int, planted: bool = False):
    """The whole of one boss measurement by the night testers' rules: all meet in the temple, shop, get blessed and
    form the party there (checked from every client), leave together, wait at the door for everyone and a full tank,
    the tank goes in first; then the fight in rounds of a minute (party.py), and the per-phase numbers (phases).
    planted (2026-12-23, the boss-mechanics proof): every client ignores the boss's warnings ("pilot marks" and
    "pilot safe") from the start, so the same party can be measured answering them and not."""
    import threading
    import time
    NC, HD, PT, WD = raid_set()
    sys.path.insert(0, str(ROOT / "tools" / "nightrun"))
    import night as NT                                    # noqa: E402 (kit_up: weapon, quest rewards, tiers in the game)
    spec = GROUP_BOSSES[boss]
    out = GROUP_OUT / (time.strftime("%Y-%m-%d_%H%M") + f"_{boss}_{n}" + ("_planted" if planted else ""))
    out.mkdir(parents=True, exist_ok=True)
    roster = group_roster(n)
    for tag, name, acc, _c in roster:
        NT.TESTERS[tag] = (name, acc)
    run_t0 = time.time()
    from datetime import datetime
    (out / "run.json").write_text(json.dumps(dict(start=time.time(), boss=boss, n=n, level=level, party=True, planted=planted)), encoding="utf-8")
    wd = WD.Watchdog(out, NC.write_dir(), ROOT / ".local" / "raid" / "server.log")
    testers = [HD.Tester(tag, name, acc, out, wd) for tag, name, acc, _c in roster]
    for t in testers:
        for i in range(3):
            NC.path(t.tag, i).unlink(missing_ok=True)
    since = None
    pt = raid_party_class(PT, HD)(testers, out, spec["floor"])
    try:
        if spec.get("gear", spec["floor"]) == 1:
            NT.kit_up(testers, out, [t.tag for t in testers])     # the night party's own start (Floor 1 only)
        else:
            def login(t):
                t.client.start()
            ths = [threading.Thread(target=login, args=(t,), daemon=True) for t in testers]
            for th in ths:
                th.start()
                time.sleep(20)                  # one at a time into the game, as kit_up does
            for th in ths:
                th.join(400)
        # every client is told its warning rules, both ways, so a run never inherits the last run's switch
        for t in testers:
            t.play([{"do": "marks", "off": planted}], "planted: boss warnings ignored" if planted else "boss warnings answered", limit=60)
        pt.note("start", members={t.tag: t.client.character for t in pt.members()}, snap=pt.snapshot(), planted=planted)

        def ready_up(why):
            # (lead, 2026-12-23) a party that is not ready never goes on: the eight-player Aurochs run left Highrest
            # "not ready" (shared experience off for all eight) and its numbers could not be trusted
            if not pt.ready_up(why):
                pt.note("refused", why=f"not ready {why}: the run stops here")
                raise HD.StopRun()
        w = HD.wp()
        if not ways_open():
            # (lead, 2026-12-24) a party that cannot reach the hall is not ready: the run stops before it leaves
            pt.note("refused", why="not ready: the Pass is sealed in the raid database (run group-prep, which opens it)")
            raise HD.StopRun()
        if boss == "axe":                       # the Stair Key opened in group-prep: temple, the Pass, the climb
            pt.note("stair_key", storage=pt.key_count())
            ready_up("before the labyrinth")
            if hound_alive():
                # (2026-12-24) the Gate Hound on the way is fought as a fight of its own, from his door, and the party
                # gathers again after it, so nobody is left in his arena behind the gather rows
                pt.gather(GROUP_BOSSES["hound"]["door"], "the Gate Hound's door")
                pt.note("hound_first", why="the Gate Hound is up at the Pass: fought before the labyrinth")
                pt.fight("Gate Hound", w[GROUP_BOSSES["hound"]["home"]])
                ready_up("after the Gate Hound")
            pt.gather("gate_pass_1", "the Pass")
            if pt.labyrinth():
                since = time.strftime("%H:%M:%S")
                found = pt.find_boss(spec["boss"], AXE_HALL)
                pt.fight(spec["boss"], found or w[spec["home"]])
            else:
                pt.note("no_hall", z={t.tag: t.st.get("z") for t in pt.members()})
        elif boss == "matron":
            ready_up("before the Underkeep")
            pt.gather((1184, 1301, 7), "the old grate")
            if pt.into_wing2():
                since = time.strftime("%H:%M:%S")
                for i, stop in enumerate(UK_STOPS[:-1]):      # the last stop is in her sight: at_door walks it
                    pt.gather(stop, f"Wing 2, stop {i + 1}")
                pt.note("found", boss=spec["boss"], seen=pt.seen(spec["boss"]), at=PT.here(pt.lead.st))
                pt.fight(spec["boss"], spec["home"])
        elif boss == "hound":
            ready_up("before the Gate Hound")
            pt.gather(GROUP_BOSSES["hound"]["door"], "the Pass")
            since = time.strftime("%H:%M:%S")
            pt.fight("Gate Hound", w[GROUP_BOSSES["hound"]["home"]])
        else:
            # Floor 2's Pass gate stands in the Horn Brute's arena: the way to the Aurochs goes through the Brute, as
            # Floor 1's goes through the Gate Hound; after it the party readies again in Highrest, as the night party
            # does before its labyrinth (the Brute is back 10 minutes after a kill: met again on the way, it is fought)
            brute = GROUP_BOSSES["brute"]
            ready_up("before the Horn Brute")
            pt.gather(brute["door"], "the Horn Brute's door")
            since = time.strftime("%H:%M:%S")
            found = pt.find_boss(brute["boss"], BRUTE_BASIN)
            pt.fight(brute["boss"], found or w[brute["home"]])
            if boss == "aurochs":
                ready_up("before the labyrinth")
                pt.gather(brute["door"], "the Pass again")
                pt.gather("gate_pass_1", "the Pass's gate")
                if not pt.labyrinth():
                    pt.note("no_hall", z={t.tag: t.st.get("z") for t in pt.members()})
                    raise HD.StopRun()
                since = time.strftime("%H:%M:%S")
                pt.fight(spec["boss"], w[spec["home"]])
    except HD.StopRun:
        pass
    finally:
        for t in testers:
            try:
                t.client.stop()
            except Exception:                    # noqa: BLE001
                pass
    lines = PT.report(out)
    if since:
        lines += ["", "## Per phase", "", "```", phases(n, boss, since, [(t, nm, a) for t, nm, a, _c in roster],
                                                          datetime.fromtimestamp(run_t0)), "```"]
    (out / "group.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines) + f"\n(written to {out / 'group.md'})"


def group_selftest() -> bool:
    """Offline (no client, no server): the roster, the rules wired to the night party's own methods, the ways in, and
    the not-trusted mark."""
    NC, HD, PT, WD = raid_set()
    ok = True

    def bad(msg):
        nonlocal ok
        ok = False
        print("raid_play group selftest:", msg)
    # gear the testers' level can wear (2026-12-23: level-45 Horn Brute runs fought bare-handed with tier 3)
    for fl, lv, want, got in ((2, 45, 3, 2), (2, 55, 3, 3), (1, 30, 3, 3), (2, 50, 5, 3)):
        if wearable_tier(fl, lv, want) != got:
            bad(f"tier {want} on Floor {fl} at level {lv} should give tier {got}, gives {wearable_tier(fl, lv, want)}")
    per_acc = {}
    for tag, name, acc, cls in GROUP:
        per_acc[acc] = per_acc.get(acc, 0) + 1
        voc_of = {nm: VOC[t] for t, nm, _a in RAID}
        if HD.CLASSES.get(tag) != cls or voc_of.get(name) != {"Vanguard": 4, "Ranger": 3, "Arcanist": 1, "Mystic": 2}[cls] \
                or (name, acc) not in {(nm, a) for _t, nm, a in RAID}:
            bad(f"{name}'s class {cls} differs from the raid's own")
    if max(per_acc.values()) > 2:
        bad(f"more than two characters on one account: {per_acc}")
    if [t for t, *_ in group_roster(4)] != list(PT.ORDER):
        bad("a party of four is not the night party's four")
    if NC.write_dir().parts[-1] != "otclient_raid" or NC.LOGIN_PORT != 8680 or "raid" not in NC.server():
        bad("the testers are not pointed at the raid test server")
    w = HD.wp()
    for b in GROUP_BOSSES.values():
        if not isinstance(b["home"], tuple) and b["home"] not in w:
            bad(f"no named point {b['home']}")
        door = b["door"] if isinstance(b["door"], tuple) else w.get(b["door"]) if b["door"] else None
        if door and HD.party_room(tuple(door)):
            bad(f"{b['boss']}'s door {door} is inside a boss's room")
    spawns = (ROOT / "server/data-spirebound/world/spirebound-monster.xml").read_text(encoding="utf-8")
    mx, my, mz = GROUP_BOSSES["matron"]["home"]
    if not re.search(rf'centerx="{mx}" centery="{my}" centerz="{mz}"[^>]*>\s*<monster name="Drain Matron"', spawns):
        bad(f"the Drain Matron does not stand at {(mx, my, mz)} in the spawn file")
    wait = UK_STOPS[-2]
    if max(abs(wait[0] - mx), abs(wait[1] - my)) < 15:
        bad(f"the party waits for the Drain Matron at {wait}, within her sight of {(mx, my, mz)}")
    if tuple(w["uk_door2"]) != UK_PORTAL:
        bad(f"Wing 2's portal moved: {w['uk_door2']}")
    for p in F2_LABYRINTH + (F2_TEMPLE, "f2_gate_pass_1"):
        if p not in w:
            bad(f"no named point {p}")
    if not ok:
        return False
    # the walk in exists on the map, and goes into no boss's room before the door
    # (the gate tile itself is shut on the map file the planner reads and opens in the game, as Floor 1's does: the
    # walk onto it is the client's own, party.py walk_steps' fallback). The first leg may enter no boss's room.
    g = tuple(w["f2_gate_pass_1"])
    legs = [(tuple(HD.places()["temple hearthgate"]), tuple(w["secret_s1"]), True),      # the Drain Matron's way in
            (tuple(w["underkeep_entry"]), (UK_PORTAL[0] - 1,) + UK_PORTAL[1:], True)]
    legs += list(zip([tuple(w["uk_door2_dest"])] + UK_STOPS, UK_STOPS + [GROUP_BOSSES["matron"]["home"]], [False] * 6))
    legs += [(tuple(w[F2_TEMPLE]), GROUP_BOSSES["brute"]["door"], True),
            (GROUP_BOSSES["brute"]["door"], (g[0], g[1] + 4, g[2]), False),
            ((g[0], g[1] - 4, g[2]), tuple(w["f2_lab1_up"]), False),
            (tuple(w["f2_lab2_down"]), tuple(w["f2_lab2_up"]), False),
            (tuple(w["f2_lab3_down"]), tuple(w["f2_lab3_up"]), False)]
    for a, b, clear in legs:
        steps = PT.PP.walk_steps(a, b)
        if len(steps) < 2 and max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 8:
            bad(f"no planned path from {a} to {b}")
        inside = [s["to"] for s in steps if HD.party_room(tuple(s["to"]))]
        if clear and inside:
            bad(f"the way from {a} to {b} goes through a boss's room at {inside[0]}")

    # the party's own rules, played by stand-in testers (no client): Floor 2's temple and Pass, ten members gathered
    # apart, the night party's ready_up, and a fight reached unready marked not to be trusted
    class Fake:
        def __init__(self, tag, cls, pos, shield=5):
            self.tag, self.cls = tag, cls
            self.client = type("C", (), {"character": tag})()
            self.st = {"x": pos[0], "y": pos[1], "z": pos[2], "shield": shield, "health": 100, "maxHealth": 100,
                       "bagIds": [[266, 60], [268, 80]], "around": [], "messages": []}
            self.goals, self.heals = [], 10            # heals: health won by each potion
            import threading
            self.stop_flag = threading.Event()        # party.py (e292a1a7): a stop in any member stops the party

        def play(self, steps, label, limit=900):
            for s in steps:
                if s.get("do") == "drink":                 # only a potion heals: waiting does not (2026-12-25)
                    self.st["health"] = min(100, self.st["health"] + self.heals)
                if s.get("to"):
                    self.goals.append(tuple(s["to"]))
                    self.st.update(x=s["to"][0], y=s["to"][1], z=s["to"][2])
                if s.get("do") == "party":
                    self.st["shield"] = 5
            return self.st

        def total(self, k):
            return 0

        def messages(self, st=None):
            return []

        def town(self, why):
            pass

        def needs_town(self):
            return False
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="raidgroup_"))
    t2 = tuple(w[F2_TEMPLE])
    fakes = [Fake(tag, cls, (t2[0] + 20 + i, t2[1] + 15, t2[2])) for i, (tag, _n, _a, cls) in enumerate(GROUP)]
    rp = raid_party_class(PT, HD)(fakes, tmp, 2)
    if len(rp.members()) != 10 or rp.lead.tag != "vanguard":
        bad("the raid party does not hold ten with the Vanguard leading")
    PT.PP.walk_steps = (lambda f: (lambda a, b, fight=True: [{"do": "walk", "to": list(b)}]))(PT.PP.walk_steps)
    rp.gather(HD.places()["temple hearthgate"], "the temple, to get ready")
    spots = {tuple((f.st["x"], f.st["y"])) for f in fakes}
    if len(spots) != 10 or any(max(abs(f.st["x"] - t2[0]), abs(f.st["y"] - t2[1])) > 4 for f in fakes):
        bad(f"ten did not gather apart at Highrest's temple: {sorted(spots)}")
    if not rp.ready_up("in the self-check"):
        bad(f"ready_up refused a ready party: {rp.events[-1]}")
    fakes[5].st["health"] = 60                       # hurt, but healing: waited for (2026-12-25)
    if not rp.ready_up("in the self-check, one hurt"):
        bad(f"ready_up did not wait for a hurt member to heal: {rp.events[-1]}")
    fakes[5].st["health"], fakes[5].heals = 60, 0    # hurt and never healing: refused in the end
    if rp.ready_up("in the self-check, one hurt for good"):
        bad("ready_up passed a member who stayed hurt")
    fakes[5].st["health"] = 100
    # the climb: one member needs a second walk on every level and all still arrive; one who never gets up stops it
    def climber(f, misses):
        left = {}

        def play(steps, label, limit=900):
            if "labyrinth " in label:
                left[label] = left.get(label, misses) - 1
                if left[label] < 0:
                    f.st["z"] -= 1
                return f.st
            return Fake.play(f, steps, label, limit)
        return play
    for misses, want in ((1, True), (99, False)):
        for i, f in enumerate(fakes):
            f.st.update(x=t2[0], y=t2[1], z=7)
            f.play = climber(f, misses if i == 1 else 0)
        rp.gather = lambda point, label: True
        if rp.labyrinth() != want or {f.st["z"] for i, f in enumerate(fakes) if i != 1} != {4 if want else 6}:
            bad(f"the climb with a member missing {misses} walks: levels {[f.st['z'] for f in fakes]}, want {want}")
    del rp.gather
    for f in fakes:
        del f.play
        f.st.update(x=t2[0], y=t2[1], z=t2[2])
    fakes[3].st["shield"] = 0
    rp.ready = False
    rp.m["vanguard"].st["around"] = []
    PT.FIGHTS["Horn Brute"] = (None, "f2_field_spawn", 1)
    res = rp.fight("Horn Brute", w["f2_field_spawn"])
    if not any("not ready" in u for u in res["untrusted"]) or not any("outside the party" in u for u in res["untrusted"]):
        bad(f"a fight reached unready and unpartied was not marked: {res['untrusted']}")
    rep = "\n".join(PT.report(tmp))
    if "NOT TO BE TRUSTED" not in rep:
        bad("the report does not carry the not-trusted mark")
    PT.FIGHTS["Horn Brute"] = (None, "f2_field_spawn", GROUP_BOSSES["brute"]["rounds"])
    # Floor 2's gates in the floor records: the field boss added once, the record otherwise kept
    raw = {"spirebound-floors.floor-1": "2A490A170A0A626F73734465616441741209190000C020A8CADA410A170A06637265646974120D220B0A"
                                         "090A074C6F6164626F740A150A086475726174696F6E1209190000000000000000",
           "spirebound-floors.floor-2": "2A170A150A086F70656E656441741209190000C020A8CADA41"}
    got = open_ways(raw)
    again = open_ways(got)
    for k, v in got.items():
        b = bytes.fromhex(v)
        if b"fieldBossDeadAt" not in b or not v.startswith("2A") or raw[k][4:] not in v or len(b) != b[1] + 2:
            bad(f"open_ways wrote a wrong record for {k}: {v}")
        if again[k] != v:
            bad(f"open_ways is not idempotent for {k}")
    # the client side of Jay's rules is there (the testers' session wrote it; these lines are what this relies on)
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    for need in ("local at = c:getName():find('Vanguard') and 90 or 70", "if said == 'exeta res' or said == 'rally cry' then rallyHeard[name] = now() end",
                 "local rallied = (rallyHeard[step.leader] or 0) >= stepT", "plan.fair and (plan.fps or 10)"):
        if need not in pilot:
            bad(f"the client no longer has: {need}")
    lg = ("---- raid server start 2026-12-24 00:25:33 ----\n"
          "[2026-24-12 00:56:45.142] [info] [Spirebound] Gate Hound killed; credit: Pilot Ranger\n")
    from datetime import datetime as _dt
    k = _dt(2026, 12, 24, 0, 56, 45).timestamp()
    if hound_alive(lg, k + 60) or not hound_alive(lg, k + 601) or not hound_alive(lg.splitlines()[0], k):
        bad("hound_alive reads the kill and the restart wrongly")
    if not hound_alive(lg + "---- raid server start 2026-12-24 01:00:00 ----\n", k + 60):
        bad("hound_alive misses that a restart brings the Gate Hound back")
    print(f"raid_play group selftest: {'PASS' if ok else 'FAIL'}")
    return ok


def make_client(name="raid") -> str:
    """Copy the test client to .local/client_<name> and point it at the raid test server (tools/raid_server.sh: login
    service 8680), with its own settings folder %APPDATA%/otcr/otclient_<name>. Then run the raid with
    SPIRE_CLIENT_SET=<name> set."""
    import shutil
    src, dst = ROOT / ".local" / "client", ROOT / ".local" / f"client_{name}"
    if not dst.exists():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.pdb", "*.ilk", "*.log"))
    init = dst / "init.lua"
    t = init.read_text(encoding="utf-8")
    t = t.replace('["127.0.0.1"] = { port = 8080,', '["127.0.0.1"] = { port = 8680,')
    t = t.replace('g_app.setCompactName("otclient");', f'g_app.setCompactName("otclient_{name}");')
    if "port = 8680" not in t or f"otclient_{name}" not in t:
        raise SystemExit("raid_play: could not point the raid client at the raid server (init.lua changed?)")
    init.write_text(t, encoding="utf-8")
    shutil.copytree(ROOT / "client" / "modules", dst / "modules", dirs_exist_ok=True)
    return f"raid client ready: {dst} (settings in %APPDATA%/otcr/otclient_{name})"


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    if cmd == "start":
        n = int(rest[0]) if rest else 10
        for tag, name, acc in raid(n):
            print(f"[{tag}] " + (cp("start", "--as", tag, "--char", name, "--account", acc).strip().splitlines() or ["?"])[0])
    elif cmd == "setup":
        n = int(rest[2]) if len(rest) > 2 else 10
        tier = int(rest[3]) if len(rest) > 3 else None
        print(cp("party", json.dumps(setup(int(rest[0]), rest[1], n, tier)), "--noshot")[-1500:])
    elif cmd == "realkit":
        print(realkit(int(rest[0]), int(rest[1]) if len(rest) > 1 else 4))
    elif cmd == "phases":
        print(phases(int(rest[0]), rest[1], rest[2]))
    elif cmd == "fight":
        n = int(rest[1]) if len(rest) > 1 else 10
        boss = rest[2] if len(rest) > 2 else "aurochs"
        print(cp("party", json.dumps(fight(int(rest[0]), n, boss)), "--noshot")[-800:])
    elif cmd == "tally":
        since, n, boss = float(rest[0]), int(rest[1]), rest[2]
        lines, first, kill = tally(since, n, boss)
        print("\n".join(lines))
        print(f"first hit at {first}, kill at {kill}" + (f": {kill - first:.0f} s" if first and kill else ": no kill"))
    elif cmd == "skills":
        print(set_skills(int(rest[0]) if rest else 10))
    elif cmd == "group":
        print(group_fight(rest[0], int(rest[1]), int(rest[2]), planted="--planted" in rest))
    elif cmd == "group-prep":
        print(group_prep(rest[0], int(rest[1]), int(rest[2]), int(rest[3]) if len(rest) > 3 else 3))
    elif cmd == "open-ways":
        print(open_ways())
    elif cmd == "group-selftest":
        sys.exit(0 if group_selftest() else 1)
    elif cmd == "client":
        print(make_client(rest[0] if rest else "raid"))
    elif cmd == "stop":
        n = int(rest[0]) if rest else 10
        for tag, _name, _acc in raid(n):
            cp("stop", "--as", tag)
        print("asked the clients to stop")
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
