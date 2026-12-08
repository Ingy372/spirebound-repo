#!/usr/bin/env python3
"""Floor 2's herds and evening on a real, logged-in character (roadmap HL12), through tools/loadtest.py's review runner
and the test-only commands in scripts/spirebound/dev_hl12.lua. Runs on a TEST copy only (a built .build/server on a
test database and spare ports, as tools/test_boot.sh on a shifted copy leaves it):

    python3 tools/hl12_review.py

The character stands beside a roe herd and waits (the herd keeps away from it), attacks a roe with its own weapon (the
whole herd bolts), then night is made to fall (as the game clock does it) and it uses the herders' fire (a supper), and
day breaks again (the fire goes out, the roe leave the water).
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import loadtest  # noqa: E402


def _one(lines, what):
    return [kv for w, kv in lines if w == "h12" + what]


def _ints(s):
    return [int(v) for v in str(s).split(",") if v not in ("", "-1")]


def check(lines):
    herd, looks, strike = _one(lines, "herd")[0], _one(lines, "look"), _one(lines, "strike")[0]
    dusk, state, dawn = _one(lines, "dusk")[0], _one(lines, "state")[0], _one(lines, "dawn")[0]
    before, calm, after = _ints(herd["dists"]), _ints(looks[0]["dists"]), looks[1]
    shy = bool(before) and bool(calm) and sum(calm) / len(calm) > sum(before) / len(before)
    bolted = after["bolting"] >= 2 or after["hurt"] >= 1 and after["bolting"] >= 1
    evening = (dusk["night"] == "true" and dusk["fire"] == 1996 and state["lit"] == state["lamps"] and state["lamps"] >= 4
               and state["roe"] == 5 and state["fire"] == 1996 and state["hams"] >= 1)
    morning = dawn["night"] == "false" and dawn["fire"] == 2001 and dawn["roe"] == 0
    good = herd["found"] >= 3 and shy and strike["target"] == "roe" and bolted and evening and morning
    return good, (f"herd of {herd['found']} roe at distances {before}; after standing still {calm} "
                  f"({'kept away' if shy else 'did NOT keep away'}); attacked: {strike['target']}; after the hit: {after['bolting']} bolting, "
                  f"{after['hurt']} hurt, speeds {after['speeds']}; dusk: fire {dusk['fire']}, lamps lit "
                  f"{state['lit']}/{state['lamps']}, roe at the water {state['roe']}, hams {state['hams']}; "
                  f"dawn: fire {dawn['fire']}, roe {dawn['roe']}")


CASES = [
    dict(name="HL12 a roe herd keeps away, bolts when one is hurt, and the Floor 2 evening comes and goes", voc=1, level=45,
         stay=4, check=check,
         logins=[[(1, "unsecure", ""), (2, "say", "/h12 herd {hlfile}"), (8, "say", "/h12 look"),
                  (1, "say", "/h12 close {hlfile}"), (0.3, "attackfile", "{hlfile}"), (1, "say", "/h12 strike"), (1, "say", "/h12 look"), (2, "say", "/h12 dusk {hlfile}"),
                  (2, "usefile", "{hlfile}"), (8, "say", "/h12 state"), (1, "say", "/h12 dawn")]]),
]


if __name__ == "__main__":
    loadtest.REVIEW_CASES[:] = CASES
    ok = asyncio.run(loadtest.review_test())
    sys.exit(0 if ok else 1)
