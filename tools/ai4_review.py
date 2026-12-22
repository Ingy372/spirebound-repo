#!/usr/bin/env python3
"""AI4 hireable companions, played with real characters on a test copy (never the live server): the hire goes through
the real Company Board windows (the bot answers them with its own packets), the fights are the bot's own attack packets
and the companions' own beats. Reads the "[LOADTEST] rv ai4..." lines that scripts/spirebound/dev_companions.lua writes.

Run on a built test copy (tools/test_boot.sh with shifted ports and a test database), from its folder:
    MYSQL_DATABASE=<test db> python3 tools/ai4_review.py [--only text]
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import loadtest as LT  # noqa: E402

COMP = str(ROOT / ".build" / "server" / "ai4_comp.txt")


def hire(choice):
    """Through the Company Board: !company, its Hire button, then a kind (1 shieldbearer, 2 mender, 3 striker)."""
    return [(2, "say", "!company"), (2, "modal", "7601 5 0"), (2, "modal", "7611 1 %d" % choice)]


def rv(lines, what):
    return [kv for w, kv in lines if w == "ai4" + what]


def solo_loop(rounds):
    out = []
    for i in range(rounds):
        out += [(1, "say", "/ai4 nearest"), (1, "attackfile", "{sparfile}"), (5, "say", "/ai4 state" if i % 6 == 5 else "/ai4 xp")]
    return out


def money_paid(lines):
    s, p = rv(lines, "state"), rv(lines, "prep")[0]
    return s[0]["money"] - s[-1]["money"], p["price"]


CASES = [
    dict(name="AI4 two hired through the Company Board, a third refused", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open"), (2, "say", "/ai4 state")]
                 + hire(1) + hire(2) + hire(3) + [(4, "say", "/ai4 state")]],
         check=lambda L: ((lambda s, mp: (s[-1]["hires"] == 2 and s[-1]["out"] == 2 and mp[0] == 2 * mp[1],
                                          "hires %s, out %s (%s), paid %s for two at %s each" % (s[-1]["hires"], s[-1]["out"], s[-1]["roles"], mp[0], mp[1])))
                          (rv(L, "state"), money_paid(L)))),
    dict(name="AI4 two companions leave a third of the experience", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open"),
                  (2, "say", "/ai4 foe Bristle Boar 5"), (1, "say", "/ai4 slay"), (3, "say", "/ai4 xp")]
                 + hire(1) + hire(3) + [(3, "say", "/ai4 state"),
                  (1, "say", "/ai4 foe Bristle Boar 5"), (1, "say", "/ai4 slay"), (3, "say", "/ai4 xp")]],
         check=lambda L: ((lambda x, s: (x[0]["gained"] > 0 and s[0]["out"] == 2 and 0.28 <= x[1]["gained"] / x[0]["gained"] <= 0.40,
                                         "alone %s, with two companions %s (%.2f)" % (x[0]["gained"], x[1]["gained"], x[1]["gained"] / max(1, x[0]["gained"]))))
                          (rv(L, "xp"), rv(L, "state")))),
    dict(name="AI4 companions wait in town, a boss room, the Oathroom and a contested zone, and come back", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(1) + hire(2) + [(3, "say", "/ai4 state"),
                  (1, "say", "/ai4 go temple"), (4, "say", "/ai4 state"), (1, "say", "/ai4 go boss"), (4, "say", "/ai4 state"),
                  (1, "say", "/ai4 go oath"), (4, "say", "/ai4 state"), (1, "say", "/ai4 go contested"), (4, "say", "/ai4 state"),
                  (1, "say", "/ai4 go open"), (5, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: ([x["out"] for x in s] == [2, 0, 0, 0, 0, 2] and [x["wait"] for x in s[1:5]] == ["town", "boss", "oathroom", "pvp"]
                                      and all(x["hires"] == 2 for x in s),
                                      "out by place: %s; waiting for: %s" % ([x["out"] for x in s], [x["wait"] for x in s])))(rv(L, "state")))),
    dict(name="AI4 a striker stands idle while the cavebot is on", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(3) + [(1, "say", "/ai4 cavebot on"),
                  (2, "say", "/ai4 foe Ruin Sentinel 20000"), (1, "attackfile", "{sparfile}"), (10, "say", "/ai4 state"),
                  (1, "say", "/ai4 cavebot off"), (10, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hits"] == 0 and s[1]["hits"] > 0, "hits with the cavebot on %s, after it went off %s" % (s[0]["hits"], s[1]["hits"])))
                          (rv(L, "state")))),
    dict(name="AI4 the hour runs out", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(2) + [(3, "say", "/ai4 state"),
                  (1, "say", "/ai4 time 3"), (8, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hires"] == 1 and s[1]["hires"] == 0 and s[1]["out"] == 0,
                                      "before %s hired (%s), after the hour %s" % (s[0]["hires"], s[0]["roles"], s[1]["hires"])))(rv(L, "state")))),
    dict(name="AI4 a hire survives a logout with its time, and ends when the hirer dies", voc=4, level=25, stay=2, gap=4,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(1) + [(3, "say", "/ai4 state")],
                 [(4, "say", "/ai4 state"), (1, "say", "/ai4 die")],
                 [(4, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hires"] == 1 and s[1]["hires"] == 1 and s[1]["out"] == 1 and s[2]["hires"] == 0,
                                      "hired %s; after logging back in %s (out %s); after dying %s" % (s[0]["hires"], s[1]["hires"], s[1]["out"], s[2]["hires"])))
                          (rv(L, "state")))),
    dict(name="AI4 PvP hirer: a player can't hurt a companion", voc=4, level=30, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(1) + [(3, "say", "/ai4 compfile"),
                  (3, "say", "/ai4 state"), (16, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hp"] == s[1]["hp"] and s[1]["out"] == 1,
                                      "the shieldbearer's health while a player struck at it: %s then %s" % (s[0]["hp"], s[1]["hp"])))(rv(L, "state")))),
    dict(name="AI4 PvP striker", voc=4, level=30, stay=2, delay=14,
         logins=[[(2, "say", "/ai4 go open"), (1, "redfist", ""), (1, "attackfile", COMP), (12, "say", "/ai4 state")]],
         check=lambda L: (True, "struck at the other character's companion")),
    dict(name="AI4 a solo Vanguard with a shieldbearer and a mender clears the Smugglers' Cellar", voc=4, level=26, stay=2,
         logins=[[(3, "say", "/ai4 prep 30000"), (1, "say", "/q5 prep f1_vanguard_sword average 3 6"), (1, "say", "/ai4 go open")]
                 + hire(1) + hire(2) + [(2, "say", "/ai4 go cellar"), (3, "say", "/ai4 foe Road Bandit 1"), (1, "say", "/ai4 state")]
                 + solo_loop(36) + [(2, "say", "/ai4 state")]],
         check=lambda L: ((lambda s, x: (s[-1]["dead"] == 0 and s[-1]["out"] == 2 and x[-1]["gained"] > 0,
                                         "alive, %s companions still out, %s experience in %d rounds of about 7 s (%s hits by the companions)"
                                         % (s[-1]["out"], x[-1]["gained"], len(x), s[-1]["hits"])))
                          (rv(L, "state"), rv(L, "xp")))),
]


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    LT.REVIEW_CASES[:] = CASES
    asyncio.run(LT.review_test(only))


if __name__ == "__main__":
    main()
