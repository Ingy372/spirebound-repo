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
RAID = [("tank", "Pilot Vanguard", "autopilot"), ("rng", "Pilot Ranger", "autopilot"), ("scout", "Pilot Scout", "autopilot2"),
        ("sage", "Pilot Sage", "autopilot2"), ("heal", "Pilot Healer", "autopilot3"), ("bulw", "Pilot Bulwark", "autopilot3"),
        ("arch", "Pilot Archer", "autopilot4"), ("seer", "Pilot Seer", "autopilot4"), ("magus", "Pilot Magus", "autopilot5"),
        ("mend", "Pilot Mender", "autopilot5")]
SPOTS = {"brute": (2156, 1072, 7), "aurochs": (2150, 1030, 4)}
BOSS = {"brute": "Horn Brute", "aurochs": "Crowned Aurochs"}
OFFS = [(0, 0), (-3, 2), (3, 2), (-2, 3), (2, 3), (1, 0), (-4, 3), (4, 3), (-1, 4), (1, 4)]


def cp(*args, timeout=1800):
    return subprocess.run([sys.executable, str(ROOT / "tools" / "claude_play.py"), *args], cwd=ROOT, capture_output=True,
                          text=True, timeout=timeout).stdout


def logdir() -> Path:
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
        st = [{"do": "say", "text": "/pilot emptybag"}, {"do": "say", "text": f"/pilot level {level}"},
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
    return {t: (dict(tank) if t == "tank" else dict(a)) for t, _nm, _a in raid(n)}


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
