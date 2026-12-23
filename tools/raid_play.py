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
BOSS = {"brute": "Horn Brute", "aurochs": "Crowned Aurochs", "hound": "Gate Hound", "axe": "Axe-Lord of the Stair"}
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


def phases(n: int, boss: str, since: str):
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
        if clock < since:
            mm = re.match(r"(Pilot \w+) has logged in", text)
            if mm:
                logins[mm.group(1)] = ts
            continue
        day = day or ts
        mm = re.match(r"(Pilot \w+) has logged in", text)
        if mm:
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
    for tag, name, _a in raid(n):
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
        lines.append(f"  {name} ({CLASS[VOC[tag]]}): lowest {low}%; " + "; ".join(parts))
    return "\n".join(lines)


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
