#!/usr/bin/env python3
"""The night run's coverage list (design 7): tools/nightrun/coverage.json has one line for every system file in
server/data-spirebound/lib/spirebound/ and every NPC in server/data-spirebound/npc/. A line either says what the
testers do with it and the pattern in a run's logs that proves it worked ("test" + "evidence"), or why a player bot
cannot or does not test it yet ("not_tested").

    python tools/nightrun/coverage.py --selftest      fails when a system or NPC has no line (run by tools/test_boot.sh)
    python tools/nightrun/coverage.py <run folder>    the three columns for one run
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
COV = Path(__file__).with_name("coverage.json")
LIB = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
NPC = ROOT / "server" / "data-spirebound" / "npc"


def load():
    return json.loads(COV.read_text(encoding="utf-8"))


def missing(cov=None):
    cov = cov or load()
    out = [f"system {f.name}" for f in sorted(LIB.glob("*.lua")) if f.name not in cov["systems"]]
    out += [f"NPC {f.stem}" for f in sorted(NPC.glob("*.lua")) if f.stem not in cov["npcs"]]
    for kind in ("systems", "npcs"):
        for k, v in cov[kind].items():
            if not (("test" in v and "evidence" in v) or v.get("not_tested")):
                out.append(f"{kind} {k}: needs 'test' and 'evidence', or 'not_tested'")
            if "evidence" in v:
                try:
                    re.compile(v["evidence"])
                except re.error as e:
                    out.append(f"{kind} {k}: bad evidence pattern ({e})")
    return out


def selftest() -> bool:
    gone = missing()
    if gone:
        print("nightrun coverage: no line in tools/nightrun/coverage.json for: " + ", ".join(gone))
        return False
    # the check really fails on a new system (a planted file name)
    cov = load()
    cov["systems"].pop(next(iter(cov["systems"])))
    if not missing(cov):
        print("nightrun coverage: the self-test did not notice a missing line")
        return False
    # SP2: what the testers can cast is part of what they cover (each class's own spell clock, and nothing a player is not told: tools/nightrun/spellkit.py)
    import spellkit
    if not spellkit.selftest():
        return False
    # a proof or measurement of a fight is never played by a character without a weapon and armour (prove.py)
    import prove
    return prove.fight_selftest()


def run_text(run: Path) -> str:
    parts = []
    for f in list(run.glob("*_head.log")) + list(run.glob("client_*.txt")):
        parts.append(f.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)


def columns(summary, troubles, laps, run: Path):
    """Used and worked / used and failed / not reached, for every line with a test; the others are listed as not
    reached with their reason."""
    cov = load()
    text = run_text(run)
    bad = " ".join(t["what"] for t in troubles)
    worked, failed, nr = [], [], []
    for kind in ("systems", "npcs"):
        for k, v in cov[kind].items():
            label = v.get("name", k)
            if "test" in v:
                hit = re.search(v["evidence"], text) is not None
                name = v.get("name") or k.replace(".lua", "")
                if name.split()[-1].lower() in bad.lower() and kind == "npcs":
                    failed.append(label)
                elif hit:
                    worked.append(label)
                else:
                    nr.append(f"{label} (planned, not reached this run)")
            else:
                nr.append(f"{label} ({v['not_tested']})")
    return dict(worked=worked, failed=failed, not_reached=nr)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        ok = selftest()
        print("nightrun coverage:", "ok" if ok else "FAILED")
        sys.exit(0 if ok else 1)
    if len(sys.argv) > 1:
        r = Path(sys.argv[1])
        c = columns({}, [], [], r)
        for k, v in c.items():
            print(f"{k}: {len(v)}")
            for x in v:
                print("   ", x)
        sys.exit(0)
    print(__doc__)
