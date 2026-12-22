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

With SPIRE_CLIENT_SET=raid set, every command plays on the raid test server (tools/raid_server.sh, its own ports and
database) instead of Jay's live server.

boss: brute (the Horn Brute at the Pass) or aurochs (the Crowned Aurochs' hall). No test command touches the boss: it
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
SPOTS = {"brute": (2156, 1072, 7), "aurochs": (2150, 1030, 4)}
BOSS = {"brute": "Horn Brute", "aurochs": "Crowned Aurochs"}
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
    return RAID[:n]


def setup(level, boss, n):
    cx, cy, z = SPOTS[boss]
    moves = {}
    for (tag, name, _acc), (dx, dy) in zip(raid(n), OFFS):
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
    tank = {"type": "chase", "boss": BOSS[boss], "seconds": sec, "home": list(SPOTS[boss])}
    # (FW4 rerun, 2026-12-22) the Bulwark is a Vanguard: it fights next to the boss, as a real one would (it was told to
    # keep its distance like the casters, and stepped back from the boss for the whole first raid)
    melee = dict(a, ranged=False, radius=8)
    return {t: (dict(tank) if t == "tank" else dict(melee) if t in MELEE else dict(a)) for t, _nm, _a in raid(n)}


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
        print(cp("party", json.dumps(setup(int(rest[0]), rest[1], n)), "--noshot")[-1500:])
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
