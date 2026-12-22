"""HL15: the other three Floor 2 beasts won on real characters (design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md
section 6; the rules in tools/gen_mounts.py WILD, server/data-spirebound/lib/spirebound/mounts.lua).

Run on a test copy only (the review refuses the game's own database), like `tools/loadtest.py review --only HL15`:

    python3 tools/review_hl15.py

Each case is a fresh character on a test copy. The test client does the real things through real packets: it uses the
salt stone or the reed bed (a use packet), holds the salt or reed out from its own tile onto the beast (a use-with
packet), strikes the bone chime and waits at the fir with the ringed blaze (use packets). The /hl15 commands
(scripts/spirebound/dev_mounts.lua, test copies only) set the scene and read what the game says.

(Its own file, not more lines in tools/loadtest.py: that file was held by another session the day this was written.)
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loadtest as L  # noqa: E402

_S = (2, "say", "/hl15 state")
GATHER_GAP = 21     # tools/gen_mounts.py GATHER_WAIT (20 s) and a second
OFFER_GAP = 31      # WILD rush (20 s) is the refusal; the design asks for about 30 s between offerings


def _gather(n):
    """n gatherings at the stone or reed bed beside you, one use packet each"""
    out = []
    for i in range(n):
        out += [(GATHER_GAP if i else 2, "say", "/hl15 gather {sparfile}"), (1, "usefile", "{sparfile}")]
    return out + [_S]


def _offer(gap=OFFER_GAP):
    """one salt or reed out of the bag onto your tile, then held out from there onto the beast"""
    return [(gap, "say", "/hl15 hold {sparfile}"), (1, "usewithfile", "{sparfile}"), _S]


YEARLING = ([(3, "say", "/hl15 prep"), (1, "say", "/hl15 goto salt")] + _gather(7)
            + [(1, "say", "/hl15 goto yearling"), (1, "say", "/hl15 hush"), _S,
               (1, "say", "/hl15 adult")] + _offer(2)                        # a grown grazer beside you: it won't come
            + [(1, "say", "/hl15 calm"), (1, "say", "/hl15 hush")] + _offer(2)  # the first offering
            + _offer(3)                                                       # too soon: it steps back
            + [st for _ in range(4) for st in [(OFFER_GAP - 3, "say", "/hl15 hush")] + _offer(3)])


STEER = ([(3, "say", "/hl15 prep"), (1, "say", "/hl15 dusk off"), (1, "say", "/hl15 goto drink"), _S,
          (1, "say", "/hl15 goto reed")] + _gather(7)                          # six a day: the seventh is refused
         + [(1, "say", "/hl15 dusk on"), (2, "say", "/hl15 goto drink"), _S]
         + _offer(2) + [st for _ in range(3) for st in _offer()]
         + [(2, "say", "/hl15 dusk off"), _S])


def _use(what):
    return [(2, "say", "/hl15 %s {sparfile}" % what), (1, "usefile", "{sparfile}")]


HART = ([(3, "say", "/hl15 prep"), (1, "say", "/hl15 goto salt")] + _gather(3)
        + [(1, "say", "/hl15 goto fir")] + _use("fir") + [(11, "say", "/hl15 state")]   # never rang the chime: no hart
        + [(1, "say", "/hl15 goto chime")] + _use("strike") + _use("strike") + _use("strike") + [_S]
        + [(1, "say", "/hl15 goto fir")] + _use("fir") + [(11, "say", "/hl15 state")]   # now it steps out for you
        + _offer(2) + [st for _ in range(2) for st in _offer()])


def _check_yearling(lines):
    st = L._rv(lines, "hl15state")
    gath = [kv for kv in L._rv(lines, "hl15gather")]
    offers = [r["yoffers"] for r in st]
    salt, at, adult = st[0], st[1], st[2]
    end = st[-1]
    good = (len(gath) == 7 and salt["salt"] == 7 and at["yearling"] == 1 and at["bdist"] <= 2 and adult["yoffers"] == 0
            and 1 in offers and end["hasy"] == 1 and end["ydone"] == 1 and end["yearling"] == 0 and len(st) >= 8
            and st[3]["yoffers"] == 1 and st[4]["yoffers"] == 1)
    return good, ("gathered %d salt (bag %s); yearling there %s at %s tiles; offers with a grazer near %s, then %s; end: "
                  "mount owned %s, gentled %s, the yearling gone %s"
                  % (len(gath), salt["salt"], at["yearling"], at["bdist"], adult["yoffers"], offers[3:], end["hasy"],
                     end["ydone"], 1 - end["yearling"]))


def _check_steer(lines):
    st = L._rv(lines, "hl15state")
    gath = L._rv(lines, "hl15gather")
    day, reeds, dusk = st[0], st[1], st[2]
    end, gone = st[-2], st[-1]
    offers = [r["soffers"] for r in st[3:-2]]
    good = (day["steer"] == 0 and len(gath) == 6 and reeds["reed"] == 6 and dusk["steer"] == 1 and dusk["bdist"] <= 2
            and offers[:3] == [1, 2, 3] and end["hass"] == 1 and end["sdone"] == 1 and end["steer"] == 0 and gone["steer"] == 0)
    return good, ("by day at the bank: steer %s; reed gathered %d of 7 tries (bag %s); at dusk the steer %s at %s tiles; "
                  "offers %s; end: mount owned %s, the steer gone %s"
                  % (day["steer"], len(gath), reeds["reed"], dusk["steer"], dusk["bdist"], offers, end["hass"], 1 - end["steer"]))


def _check_hart(lines):
    st = L._rv(lines, "hl15state")
    salt, early, rang, came = st[0], st[1], st[2], st[3]
    end = st[-1]
    offers = [r["hoffers"] for r in st[4:]]
    good = (salt["salt"] == 3 and early["fir"] == 1 and early["hart"] == 0 and early["chime"] == 0 and rang["chime"] == 1
            and came["hart"] == 1 and 1 <= came["bdist"] <= 2 and offers[:2] == [1, 2] and end["hash"] == 1 and end["hart"] == 0)
    return good, ("salt %s; at the fir before the chime: fir found %s, hart %s; chime rung %s; at the fir after: hart %s at "
                  "%s tiles; offers %s; end: mount owned %s, the hart gone %s"
                  % (salt["salt"], early["fir"], early["hart"], rang["chime"], came["hart"], came["bdist"], offers,
                     end["hash"], 1 - end["hart"]))


HL15_CASES = [
    dict(name="HL15 the Horned Grazer Yearling: salt from the Bone Mesa, gentled at the edge of the Downs", voc=4, level=40,
         stay=3, logins=[YEARLING], check=_check_yearling),
    dict(name="HL15 the Hornwater Steer: reed from the lake's edge, gentled at the drinking bank at dusk", voc=3, level=40,
         stay=3, delay=4, logins=[STEER], check=_check_steer),
    dict(name="HL15 the Chime Hart: for someone who has rung the bone chime, at the last blazed fir", voc=1, level=40,
         stay=3, delay=8, logins=[HART], check=_check_hart),
    dict(name="HL15 clean-up: Floor 2 sealed again on the test copy", voc=1, level=40, stay=2, delay=420,
         logins=[[(2, "say", "/rv floorsreset")]], check=lambda lines: (True, "done")),
]

if __name__ == "__main__":
    L.REVIEW_CASES += HL15_CASES
    only = sys.argv[1] if len(sys.argv) > 1 else "HL15"
    sys.exit(0 if asyncio.run(L.review_test(only)) else 1)
