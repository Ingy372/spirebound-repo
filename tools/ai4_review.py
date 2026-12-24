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
         # (2026-12-22: a fallen companion now comes back after 2 minutes, so the hires, not who is standing, are counted)
         check=lambda L: ((lambda s, x: (s[-1]["dead"] == 0 and s[-1]["hires"] == 2 and x[-1]["gained"] > 0,
                                         "alive, still 2 hired (%s out, %s down after %s falls), %s experience in %d rounds of about 7 s"
                                         % (s[-1]["out"], s[-1]["down"], s[-1]["falls"], x[-1]["gained"], len(x))))
                          (rv(L, "state"), rv(L, "xp")))),
]


# ---------------------------------------------------------------- AI6 (2026-12-22): the last refusals, played
def list_me():
    """List on the Company Board as a player does: List me, the first content, the first note."""
    return [(2, "say", "!company"), (2, "modal", "7601 2 0"), (2, "modal", "7602 1 1"), (2, "modal", "7603 1 1")]


def join_first():
    """Join the first company on the board."""
    return [(2, "say", "!company"), (2, "modal", "7601 1 1")]


def after(lines, what, after_what):
    """The rv lines of one kind that come right after each line of another kind (by order)."""
    out, armed = [], False
    for w, kv in lines:
        if w == "ai4" + after_what:
            armed = kv
        elif w == "ai4" + what and armed is not False:
            out.append((armed, kv))
            armed = False
    return out


def specials(n):
    steps = []
    for i in range(1, n + 1):
        steps += [(1, "say", "/ai4 special %d" % i), (1, "attackfile", "{sparfile}"), (4, "say", "/ai4 state"), (1, "say", "/ai4 clear")]
    return steps


def rooms(n):
    steps = []
    for i in range(1, n + 1):
        steps += [(1, "say", "/ai4 room %d" % i), (4, "say", "/ai4 state")]
    return steps


N_SPECIAL = 39   # SpireCompanionData.barred (tools/gen_companions.py barred())


def check_bosses(L):
    sp = after(L, "state", "special")
    rm = after(L, "state", "room")
    oath = after(L, "state", "go")
    near_bad = [(a["name"], b["out"], b["hits"]) for a, b in sp if a["made"] == 1 and (b["out"] != 0 or b["hits"] != 0)]
    room_bad = [(a["i"], b["out"]) for a, b in rm if a["ok"] == 1 and b["out"] != 0]
    made = sum(1 for a, _b in sp if a["made"] == 1)
    rooms_seen = sum(1 for a, _b in rm if a["ok"] == 1)
    oath_out = [b["out"] for a, b in oath if a["place"] == "oath"]
    back = [b["out"] for a, b in oath if a["place"] == "open"]
    good = not near_bad and not room_bad and made >= N_SPECIAL * 2 - 2 and rooms_seen >= 2 and oath_out == [0, 0] and back and back[-1] == 2
    return good, ("%d special monsters met (two floor states), %d boss rooms entered; out beside a boss or in a room: %s %s; "
                  "the Oathroom %s; back in the open %s" % (made, rooms_seen, near_bad or "never", room_bad or "", oath_out, back))


CASES += [
    dict(name="AI6 party leader: hires one alone, then a pair hires a second, and a third climber stops them", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(1) + list_me()
                 + [(30, "say", "/ai4 state"), (25, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["out"] == 1 and s[0]["party"] == 2 and s[1]["out"] == 0 and s[1]["hires"] == 1,
                                      "with one partner: mine out %s, party's %s; with two: mine out %s (still hired %s)"
                                      % (s[0]["out"], s[0]["party"], s[1]["out"], s[1]["hires"])))(rv(L, "state")))),
    dict(name="AI6 party second: joins and hires the party's second", voc=4, level=25, stay=2, delay=18,
         logins=[[(2, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + join_first() + hire(2) + [(3, "say", "/ai4 state"), (25, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hires"] == 1, "hired %s; after the third joined, out %s" % (s[0]["hires"], s[1]["out"])))(rv(L, "state")))),
    dict(name="AI6 party third: a party of three can't hire", voc=4, level=25, stay=2, delay=40,
         logins=[[(2, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open"), (1, "say", "/ai4 state")] + join_first() + hire(3) + [(3, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[1]["hires"] == 0 and s[1]["money"] == s[0]["money"],
                                      "hires %s, money %s -> %s" % (s[1]["hires"], s[0]["money"], s[1]["money"])))(rv(L, "state")))),
    dict(name="AI6 account first: two companions", voc=4, level=25, stay=2,
         logins=[[(3, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open")] + hire(1) + hire(2) + [(3, "say", "/ai4 state"), (30, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[0]["hires"] == 2, "hired %s" % s[0]["hires"]))(rv(L, "state")))),
    dict(name="AI6 account second: another character of the same account can't hire a third", voc=4, level=25, stay=2, delay=22,
         same_account="AI6 account first: two companions",
         logins=[[(2, "say", "/ai4 prep 20000"), (1, "say", "/ai4 go open"), (1, "say", "/ai4 state")] + hire(3) + [(3, "say", "/ai4 state")]],
         check=lambda L: ((lambda s: (s[1]["hires"] == 0 and s[1]["money"] == s[0]["money"],
                                      "hires %s, money %s -> %s" % (s[1]["hires"], s[0]["money"], s[1]["money"])))(rv(L, "state")))),
    dict(name="AI6 companions never meet a boss, hidden beast, roamer, boss room or the Oathroom, before and after first kills",
         voc=4, level=30, stay=2,
         logins=[[(3, "say", "/ai4 prep 50000"), (1, "say", "/ai4 tank"), (1, "say", "/ai4 floors fresh"), (1, "say", "/ai4 go open")] + hire(3) + hire(1)
                 + [(3, "say", "/ai4 state")] + specials(N_SPECIAL) + rooms(12) + [(1, "say", "/ai4 go oath"), (4, "say", "/ai4 state"),
                 (1, "say", "/ai4 go open"), (5, "say", "/ai4 state"),
                 (1, "say", "/ai4 floors cleared")] + specials(N_SPECIAL) + rooms(12) + [(1, "say", "/ai4 go oath"), (4, "say", "/ai4 state"),
                 (1, "say", "/ai4 go open"), (5, "say", "/ai4 state"), (1, "say", "/ai4 floors fresh")]],
         check=check_bosses),
]


# ---------------------------------------------------------------- AI6 honest hour (bots, not the graphical client)
def hour_block(ground, minutes):
    """Hunt a ground for about `minutes`: the nearest monster, attack, a step now and then, a state every 3 minutes."""
    steps, t, i = [], 0, 0
    dirs = "nesw"
    while t < minutes * 60:
        steps += [(1, "say", "/ai4 nearest"), (1, "attackfile", "{sparfile}"), (5, "say", "/ai4 xp")]
        if i % 3 == 2:
            steps += [(1, "walk", dirs[(i // 3) % 4]), (1, "walk", dirs[(i // 3) % 4])]
            t += 2
        if i % 25 == 24:
            steps += [(1, "say", "/ai4 state")]
            t += 1
        t += 7
        i += 1
    return steps + [(1, "say", "/ai4 state")]


def hour_case(name, voc, level, ground, kinds, death):
    first = [(3, "say", "/ai4 prep 40000"), (1, "say", "/ai4 go temple")] + sum((hire(k) for k in kinds), []) \
        + [(3, "say", "/ai4 state"), (1, "say", "/ai4 go ground " + ground), (3, "say", "/ai4 state")] + hour_block(ground, 18)
    second = [(5, "say", "/ai4 state")] + hour_block(ground, 15) + [(1, "say", "/ai4 go temple"), (4, "say", "/ai4 state"),
              (1, "say", "/ai4 go ground " + ground), (5, "say", "/ai4 state")] + hour_block(ground, 8) \
        + ([(1, "say", "/ai4 die")] if death else [(1, "say", "!dismiss"), (2, "say", "/ai4 state")])
    third = [(5, "say", "/ai4 state")] + sum((hire(k) for k in kinds), []) + [(3, "say", "/ai4 state"),
             (1, "say", "/ai4 go ground " + ground), (3, "say", "/ai4 state")] + hour_block(ground, 15)
    return dict(name=name, voc=voc, level=level, stay=3, gap=15, logins=[first, second, third], check=check_hour)


def check_hour(L):
    """A report, not a pass mark: what a friend would meet in an hour (read by the session, written into PROGRESS)."""
    s = rv(L, "state")
    worst = max((x["far"] for x in s if x["out"] > 0), default=0)
    return True, ("states %d; companions out by state %s; catch-ups (teleported back) %s; stuck beats %s; farthest %s tiles; "
                  "deaths %s; levels %s -> %s; experience %s -> %s; health at the end %s"
                  % (len(s), [x["out"] for x in s], s[-1]["catchups"], s[-1]["stuck"], worst, sum(x["dead"] for x in s),
                     s[0]["level"], s[-1]["level"], s[0]["exp"], s[-1]["exp"], s[-1]["health"]))


CASES += [
    hour_case("AI6 hour: a level 15 Mystic with a shieldbearer and a striker in Wolf Copse", 2, 15, "wolf_copse", (1, 3), False),
    hour_case("AI6 hour: a level 25 Vanguard with a mender and a striker on the Bandit Road", 4, 25, "bandit_road", (2, 3), True),
]


# ---------------------------------------------------------------- the zone rule in Floor 2's underground boss room
# (2026-12-22): one character tries to ride, a Waycrystal and a player fight there; run once on the old zone rule and
# once on the fixed one (SpirePvP.zoneAt) and compare. Reports, not pass marks.
ROOM2 = "6"   # dev_companions "room" index of Floor 2's underground boss room (2010-2030, 1180-1198, level 11)


def where_lines(L):
    return [kv for w, kv in L if w == "ai4where"]


ZONE_CASES = [
    dict(name="ZONE room victim", voc=4, level=40, stay=3,
         logins=[[(3, "say", "/ai4 prep 1000"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 floors cleared"),
                  (1, "say", "/ai4 room " + ROOM2), (2, "say", "/ai4 where"), (40, "say", "/ai4 where")]],
         check=lambda L: (True, "victim: " + " | ".join("zone %(zone)s health %(health)s skull %(skull)s" % w for w in where_lines(L)))),
    dict(name="ZONE room attacker", voc=4, level=40, stay=3, delay=8, partner="ZONE room victim",
         logins=[[(2, "say", "/ai4 prep 1000"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 room " + ROOM2), (2, "say", "/ai4 where"),
                  (1, "say", "/hl10 grant all"), (3, "say", "/hl10 ride"), (3, "say", "/ai4 where"), (3, "mount", "0"),
                  (1, "say", "/ai4 crystal"), (2, "use", "65535 10 0 11454 0"), (2, "modal", "7301 1 1"), (6, "say", "/ai4 where"),
                  (1, "say", "/ai4 room " + ROOM2), (2, "redfist", ""), (1, "attack", "{partner_id}"), (8, "say", "/ai4 where")]],
         check=lambda L: (True, "attacker: " + " | ".join("zone %(zone)s ride %(ride)s riding %(riding)s crystal %(crystal)s skull %(skull)s at %(x)s,%(y)s,%(z)s" % w
                                                          for w in where_lines(L)))),
]
CASES += ZONE_CASES


# ---------------------------------------------------------------- the Bandit Road again (2026-12-22, after the return,
# the mender's self-heal and the striker's leash): a report, not a pass mark
def check_road(L):
    s = rv(L, "state")
    return True, ("states %d; out by state %s; falls %s (down now %s); stuck beats %s; targets let go %s; mender self-heals %s; "
                  "hires at the end %s; experience %s -> %s; hirer health %s"
                  % (len(s), [x["out"] for x in s], s[-1]["falls"], s[-1]["down"], s[-1]["stuck"], s[-1]["leashed"],
                     s[-1]["selfheals"], s[-1]["hires"], s[0]["exp"], s[-1]["exp"], s[-1]["health"]))


ROAD_CASES = [
    dict(name="ROAD a level 25 Vanguard with a mender and a striker, 15 minutes on the Bandit Road", voc=4, level=25, stay=3,
         # the hirer is a bare-handed bot with no potions: it is healed to full every 2 minutes as a player drinking would,
         # never made unkillable (an unkillable hirer keeps every monster on itself and measures nothing about companions)
         logins=[[(3, "say", "/ai4 prep 40000"), (1, "say", "/ai4 go temple")] + hire(2) + hire(3)
                 + [(3, "say", "/ai4 state"), (1, "say", "/ai4 go ground bandit_road"), (3, "say", "/ai4 state")]
                 + sum(([(1, "say", "/ai4 heal")] + hour_block("bandit_road", 2) for _ in range(7)), [])],
         check=check_road),
]
CASES += ROAD_CASES


# ---------------------------------------------------------------- PvP by zone (2026-12-22, the lead: "friends will try to kill each
# other in the first hour of the beta"): two level 40 characters in every kind of place on Floors 1 and 2. The victim carries ten
# ropes and wears brass armor, at 40 health, so one real hit from the attacker's tier-5 sword can kill; after a death it logs in
# again to show what it lost. Reports, not pass marks: the session writes the table "design says / game does" from them.
PVP_PLACES = [
    ("town street", "/ai4 go 1240x1270"), ("temple", "/ai4 go temple"), ("Estates", "/ai4 go 1310x1310"),
    ("guarded field", "/ai4 go gate_starter_south"), ("open ground", "/ai4 go gate_bandit_road"),
    ("contested", "/ai4 go 1028x1028"), ("deadzone", "/ai4 go 1050x1050"),
    ("boss room F1 (private hall)", "/ai4 go bossf1"), ("boss room F2 (underground)", "/ai4 room 6"),
    ("party cave", "/ai4 go cellar"), ("house in town", "/ai4 house 1"), ("house on guarded ground", "/ai4 house 31"),
    ("house on Floor 2", "/ai4 house 220"),
]


def pvp_victim(place_cmd, bless="none", veteran=True):
    first = [(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran" if veteran else "/ai4 newclimber"), (1, "say", "/ai4 floors cleared"), (1, "say", "/ai4 stuff"),
             (1, "say", "/ai4 bless " + bless), (1, "say", place_cmd), (1, "say", "/ai4 clear"), (1, "say", "/ai4 pvp"),
             (6, "say", "/ai4 hpset 40"), (1, "say", "/ai4 pvp"), (16, "say", "/ai4 pvp")]
    return [first, [(4, "say", "/ai4 pvp")]]


def pvp_attacker(companion=False):
    steps = [(2, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/q5 prep f1_vanguard_sword average 5 10"),
             (1, "say", "/ai4 swordsman"),
             (1, "say", "/ai4 prep 20000") if companion else (1, "say", "/ai4 pvp")]
    if companion:
        steps += hire(3)
    # the client's own attack with a tier-5 sword at sword fighting 90 (a scripted hit skips the game's PvP check, so
    # only real swings count): the victim is at 40 health, so a swing that lands kills
    steps += [(1, "say", "/ai4 near {partner}"), (1, "redfist", ""), (1, "say", "/ai4 pvp"), (1, "attack", "{partner_id}"),
              (5, "say", "/ai4 pvp"), (8, "say", "/ai4 pvp"),
              # then one scripted hit (the path the game's own spells take: doTargetCombatHealth) on a victim still standing
              (1, "say", "/ai4 strike {partner} 100"), (2, "say", "/ai4 pvp")]
    return [steps]


def pvp_report(role):
    def check(L):
        s = [kv for w, kv in L if w == "ai4pvp"]
        st = [kv for w, kv in L if w == "ai4strike"]
        return True, role + ": strikes " + str([(x["before"], x["after"]) for x in st]) + " | " + " | ".join("%(zone)s pz %(pz)s health %(health)s/%(max)s skull %(skull)s frags %(frags)s ropes %(ropes)s armor %(armor)s bless %(bless)s companions %(companions)s comphits %(comphits)s at %(x)s,%(y)s,%(z)s" % x for x in s)
    return check


PVP_CASES = []
for label, cmd in PVP_PLACES + [("open ground, victim blessed", "/ai4 go gate_wolf_copse")]:
    vname = "PVP victim " + label
    PVP_CASES.append(dict(name=vname, voc=4, level=40, stay=3, gap=4,
                          logins=pvp_victim(cmd, "all" if "blessed" in label else "none"), check=pvp_report("victim")))
    PVP_CASES.append(dict(name="PVP attacker " + label, voc=4, level=40, stay=3, delay=10, partner=vname,
                          logins=pvp_attacker(), check=pvp_report("attacker")))
for label, lvl, vet in (("a level 15 victim (newbie protection)", 15, True), ("a new climber in their first 2 hours", 40, False)):
    vname = "PVP victim open ground, " + label
    PVP_CASES.append(dict(name=vname, voc=4, level=lvl, stay=3, gap=4, logins=pvp_victim("/ai4 go 1360x1222", veteran=vet),
                          check=pvp_report("victim")))
    PVP_CASES.append(dict(name="PVP attacker open ground, " + label, voc=4, level=40, stay=3, delay=10, partner=vname,
                          logins=pvp_attacker(), check=pvp_report("attacker")))
vname = "PVP victim open ground, attacker with a companion"
PVP_CASES.append(dict(name=vname, voc=4, level=40, stay=3, gap=4, logins=pvp_victim("/ai4 go 1345x1222"), check=pvp_report("victim")))
PVP_CASES.append(dict(name="PVP attacker open ground, attacker with a companion", voc=4, level=40, stay=3, delay=4, partner=vname,
                      logins=pvp_attacker(companion=True), check=pvp_report("attacker")))
CASES += PVP_CASES


# ---------------------------------------------------------------- no PvP in boss rooms (Jay, 2026-12-22): in a Floor 1 and the Floor 2
# underground boss room, a level 40 with a hired striker tries every path on a level 40 at 400 health: real swings, a scripted hit
# (the spells' path), an area spell with a monster in it, a fire field, and then a heal. Pass: the victim never loses health, the
# attacker gets no skull and no unjust kill, the monster in the blast is hurt, and the heal lands.
def bosspvp_victim(room_cmd):
    return [[(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 floors cleared"), (1, "say", room_cmd), (1, "say", "/ai4 clear"),
             (2, "say", "/ai4 hpset 400"), (1, "say", "/ai4 pvp"), (40, "say", "/ai4 pvp")]]


def bosspvp_attacker():
    return [[(2, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 prep 20000"), (1, "say", "/ai4 swordsman"),
             (1, "say", "/q5 prep f1_vanguard_sword average 5 10")] + hire(3)
            + [(1, "say", "/ai4 near {partner}"), (1, "redfist", ""), (1, "attack", "{partner_id}"), (8, "say", "/ai4 pvp"),
               (1, "say", "/ai4 strike {partner} 100"), (1, "say", "/ai4 blast {partner} 100"), (1, "say", "/ai4 field {partner}"),
               (6, "say", "/ai4 pvp"), (1, "say", "/ai4 healp {partner} 200"), (2, "say", "/ai4 pvp")]]


def check_bosspvp_attacker(L):
    st = [kv for w, kv in L if w == "ai4strike"]
    bl = [kv for w, kv in L if w == "ai4blast"]
    hp = [kv for w, kv in L if w == "ai4healp"]
    me = [kv for w, kv in L if w == "ai4pvp"]
    ok = (st and st[0]["after"] == st[0]["before"] and bl and bl[0]["victim_after"] == bl[0]["victim_before"]
          and bl[0]["monster_after"] < bl[0]["monster_before"] and hp and hp[0]["after"] > hp[0]["before"]
          and me and me[-1]["skull"] == 0 and me[-1]["frags"] == 0 and me[-1]["comphits"] == 0)
    return bool(ok), ("scripted hit %s; area spell: player %s, monster %s; heal %s; attacker skull %s, unjust %s, companion hits on players %s"
                      % ((st[0]["before"], st[0]["after"]) if st else "-",
                         (bl[0]["victim_before"], bl[0]["victim_after"]) if bl else "-",
                         (bl[0]["monster_before"], bl[0]["monster_after"]) if bl else "-",
                         (hp[0]["before"], hp[0]["after"]) if hp else "-",
                         me[-1]["skull"] if me else "-", me[-1]["frags"] if me else "-", me[-1]["comphits"] if me else "-"))


def check_bosspvp_victim(L):
    s = [kv for w, kv in L if w == "ai4pvp"]
    return (len(s) == 2 and s[0]["zone"] == "bossroom" and s[1]["health"] >= s[0]["health"],
            "in %s: health %s, then %s after every path was tried (and one heal)" % (s[0]["zone"] if s else "-",
                                                                                       s[0]["health"] if s else "-", s[-1]["health"] if s else "-"))


# the same paths on open ground, where PvP is allowed: shows each path can hurt a player when the rules let it (a report)
CASES.append(dict(name="BOSSPVP victim control: open ground", voc=4, level=40, stay=3, logins=bosspvp_victim("/ai4 go gate_bandit_road"),
                  check=lambda L: (True, "victim: " + str([kv["health"] for w, kv in L if w == "ai4pvp"]))))
CASES.append(dict(name="BOSSPVP attacker control: open ground", voc=4, level=40, stay=3, delay=8, partner="BOSSPVP victim control: open ground",
                  logins=bosspvp_attacker(), check=lambda L: (True, check_bosspvp_attacker(L)[1])))
for label, cmd in (("Floor 1 (the Axe-Lord's private hall)", "/ai4 go bossf1"), ("Floor 2 (underground)", "/ai4 go bossf2")):
    vname = "BOSSPVP victim " + label
    CASES.append(dict(name=vname, voc=4, level=40, stay=3, logins=bosspvp_victim(cmd), check=check_bosspvp_victim))
    CASES.append(dict(name="BOSSPVP attacker " + label, voc=4, level=40, stay=3, delay=8, partner=vname,
                      logins=bosspvp_attacker(), check=check_bosspvp_attacker))



# Rally Cry (the Vanguard's challenge; Jay, 2026-12-22: "the challenge spell would probably be the much better option"): a
# hitter stands next to a monster that is on him, the tank one tile further off (so the hitter is nearest), and the tank casts
# Rally Cry once ("once") or on every cooldown ("spam"). The tank reads whom the monster targets and follows every second.
TAUNT_FOES = [("Floor 1 camp: Bristle Boar", "Bristle Boar", "gate_bandit_road"),
              ("Floor 1 elite: Old Bristleback", "Old Bristleback", "gate_boar_meadow"),
              ("Floor 1 field boss: Gate Hound", "Gate Hound", "gate_bramble_run"),
              ("Floor 1 boss: Axe-Lord of the Stair", "Axe-Lord of the Stair", "bossf1"),
              ("Floor 1 boss guard: Ruin Sentinel", "Ruin Sentinel", "gate_burrow_hills"),
              ("Floor 1 boss: The Oathkeeper", "The Oathkeeper", "gate_fallen_bastion"),
              ("Floor 1 boss: The Underkeeper", "The Underkeeper", "gate_old_quarry"),
              ("Floor 1 boss: Twin Fang Warden", "Twin Fang Warden", "gate_reed_marsh"),
              ("Floor 1 boss: Vault Warden", "Vault Warden", "gate_shard_fields"),
              ("Floor 1 boss: Bramblejaw", "Bramblejaw", "gate_smugglers_ridge"),
              ("Floor 1 boss: Drain Matron", "Drain Matron", "gate_starter_east"),
              ("Floor 2 camp: Herd Bull", "Herd Bull", "gate_f2_crags"),
              ("Floor 2 elite: Scarback", "Scarback", "gate_f2_downs"),
              ("Floor 2 field boss: Horn Brute", "Horn Brute", "gate_f2_flats"),
              ("Floor 2 boss: Crowned Aurochs", "Crowned Aurochs", "bossf2"),
              ("Floor 1 boss on open ground: Axe-Lord of the Stair", "Axe-Lord of the Stair", "gate_thornsnap_hollow"),
              ("Floor 1 boss in its public room: Axe-Lord of the Stair", "Axe-Lord of the Stair", "boss")]


def taunt_hitter(place):
    return [[(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 floors cleared"), (1, "say", "/ai4 swordsman"),
             (1, "say", "/q5 prep f1_vanguard_sword average 5 10"), (1, "say", "/ai4 go " + place), (1, "say", "/ai4 clear"),
             (16, "attackfile", "{sparfile}"), (34, "say", "/ai4 where")]]


def taunt_tank(monster, mode):
    casts = [(5, "say", "rally cry")] if mode == "once" else [(5, "say", "rally cry")] + [(4.2, "say", "rally cry")] * 7
    return [[(2, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 floors cleared"), (1, "say", "/ai4 near {partner}"),
             (1, "say", "/ai4 tauntfoe %s|{partner}" % monster)] + casts + [(36 - (5 if mode == "once" else 34.4), "say", "/ai4 where")]]


def taunt_read(L):
    """seconds from the cast: whom it targeted each second (t=h hitter, T tank, - none), when it turned, how long it held"""
    rows = sorted((kv for w, kv in L if w == "ai4tw"), key=lambda kv: int(kv["t"]))
    line = "".join({"tank": "T", "hitter": "h", "none": "-"}.get(kv["target"], "?") for kv in rows)
    fol = "".join({"tank": "T", "hitter": "h", "none": "-"}.get(kv["follow"], "?") for kv in rows)
    cast = 5  # the first cast is about 5 s after the readings start
    after = line[cast:]
    turned = after.find("T")
    held = 0
    if turned >= 0:
        for ch in after[turned:]:
            if ch != "T":
                break
            held += 1
    return line, fol, turned, held, len(after)


def taunt_check(mode):
    """once: it turns within a second, walks to the tank within two and stays on him for the 6 s hold (5 readings).
    spam (cast every 4.2 s): from two seconds after the first cast to the end, it targets and follows only the tank."""
    def check(L):
        line, fol, turned, held, n = taunt_read(L)
        after_t, after_f = line[5 + 2:], fol[5 + 2:]
        if mode == "once":
            ok = 0 <= turned <= 1 and held >= 5 and "T" in fol[5:5 + 3]
        else:
            ok = len(after_t) >= 25 and set(after_t) == {"T"} and set(after_f) == {"T"}
        return ok, "target %s | follow %s | turned %s s after the cast, held %s s" % (line, fol, turned if turned >= 0 else "never", held)
    return check


for label, monster, place in TAUNT_FOES:
    for mode in ("once", "spam"):
        hname = "TAUNT %s hitter %s" % (mode, label)
        CASES.append(dict(name=hname, voc=4, level=40, stay=3, logins=taunt_hitter(place), check=lambda L: (True, "hitter")))
        CASES.append(dict(name="TAUNT %s tank %s" % (mode, label), voc=4, level=40, stay=3, delay=8, partner=hname,
                          logins=taunt_tank(monster, mode), check=taunt_check(mode)))



# Spell targets by tiles (2026-12-22): each class casts its area spells ten times at a boar made a moment before, one tile
# away (inside every area tested), with a second boar four tiles away (outside them all). Hits are health lost or speed
# taken (a slow); the two zone heals are read on the caster at half health.
AREA_CLASSES = [("Vanguard", 4, "gate_bandit_road", ["whirlwind", "intimidate"]),
                ("Ranger", 3, "gate_boar_meadow", ["scatterwind", "sanctified ground"]),
                ("Arcanist", 1, "gate_bramble_run", ["repulse", "stormcall"]),
                ("Mystic", 2, "gate_burrow_hills", ["thornfield"])]   # Wellspring is a Lost Art: found, not learned by level
HEALS = {"sanctified ground", "wellspring"}


def area_steps(place, words):
    steps = [(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 go " + place), (1, "say", "/ai4 clear"),
             (1, "say", "/ai4 arearead warmup")]
    for w in words:
        for _ in range(10):
            steps += [(1.2, "say", "/ai4 areaprep ext"), (0.3, "say", w), (1.6, "say", "/ai4 arearead " + w.replace(" ", "_"))]
    return [steps]


def area_check(words):
    def check(L):
        rows = [kv for w, kv in L if w == "ai4area" and str(kv.get("spell")) != "warmup"]
        parts, ok = [], True
        for w in words:
            key = w.replace(" ", "_")
            mine = [kv for kv in rows if str(kv["spell"]) == key]
            if w in HEALS:
                n = sum(1 for kv in mine if str(kv["healed"]) == "1")
                parts.append("%s healed the caster %d of %d" % (w, n, len(mine)))
                ok = ok and len(mine) == 10 and n == 10
            else:
                hit = sum(1 for kv in mine if str(kv["in_hit"]) == "1")
                out = sum(1 for kv in mine if str(kv["out_hit"]) == "1")
                parts.append("%s hit the near boar %d of %d, the far one %d" % (w, hit, len(mine), out))
                ok = ok and len(mine) == 10 and hit == 10 and out == 0
        return ok, "; ".join(parts)
    return check


for cname, voc, place, words in AREA_CLASSES:
    CASES.append(dict(name="AREA " + cname, voc=voc, level=130, stay=3, logins=area_steps(place, words), check=area_check(words)))



# Three bosses vanished seconds after the Rally Cry test made them (2026-12-22): each is made alone beside a character
# that does not fight, then beside one that does, and read every second for 20 s (a Bristle Boar as the control).
VANISH = [("Bristle Boar", "gate_starter_east"), ("The Underkeeper", "gate_old_quarry"), ("Twin Fang Warden", "gate_reed_marsh"),
          ("Vault Warden", "gate_shard_fields")]


def vanish_check(L):
    reads = [kv for w, kv in L if w == "ai4foeread"]
    dead = [kv for w, kv in L if w == "ai4foedeath"]
    made = [kv for w, kv in L if w == "ai4watchfoe"]
    gone = next((kv["t"] for kv in reads if str(kv["gone"]) == "1"), None)
    last = [kv for kv in reads if str(kv["gone"]) == "0"]
    return True, ("made %s (health %s of %s); %s; last reading health %s at %s,%s,%s target %s; deaths %s" % (
        made[0]["made"] if made else "-", made[0]["hp"] if made else "-", made[0]["max"] if made else "-",
        ("gone after %s s" % gone) if gone else "still there after 20 s", last[-1]["hp"] if last else "-",
        last[-1].get("x") if last else "-", last[-1].get("y") if last else "-", last[-1].get("z") if last else "-",
        last[-1].get("target") if last else "-", [d.get("killer") for d in dead] or "none"))


for mname, place in VANISH:
    for fight in (0, 1):
        steps = [(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 go " + place), (1, "say", "/ai4 clear")]
        if fight:
            steps += [(1, "say", "/ai4 swordsman"), (1, "say", "/q5 prep f1_vanguard_sword average 5 10")]
        steps += [(1, "say", "/ai4 watchfoe %s|%d" % (mname, fight))]
        if fight:
            steps += [(1, "say", "/ai4 nearest"), (0.5, "attackfile", "{sparfile}")]
        steps += [(22, "say", "/ai4 where")]
        CASES.append(dict(name="VANISH %s %s" % ("fought" if fight else "alone", mname), voc=4, level=40, stay=3,
                          logins=[steps], check=vanish_check))



# Houses (the PvP table's never-played row): a real attack and a scripted hit tried inside a house and across its door,
# both ways. Pass: both stand where asked and the victim loses no health.
def house_victim(place):
    return [[(3, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", place), (2, "say", "/ai4 hpset 400"),
             (1, "say", "/ai4 pvp"), (30, "say", "/ai4 pvp")]]


def house_attacker(place):
    return [[(2, "say", "/ai4 clean"), (1, "say", "/ai4 veteran"), (1, "say", "/ai4 prep 20000"), (1, "say", "/ai4 swordsman"),
             (1, "say", "/q5 prep f1_vanguard_sword average 5 10"), (1, "say", place), (1, "redfist", ""), (1, "attack", "{partner_id}"),
             (8, "say", "/ai4 pvp"), (1, "say", "/ai4 strike {partner} 100"), (2, "say", "/ai4 pvp")]]


def house_report(L):
    h = [kv for w, kv in L if w == "ai4house"]
    s = [kv for w, kv in L if w == "ai4pvp"]
    st = [kv for w, kv in L if w == "ai4strike"]
    place = ("in the house" if h and str(h[0]["inhouse"]) == "1" else "outside") + (" (protection zone)" if h and str(h[0]["pz"]) == "1" else "") \
        if h else "-"
    return h, s, st, "stood %s, moved %s; health %s; scripted hit %s" % (place, h[0]["moved"] if h else "-",
        [kv["health"] for kv in s], (st[0]["before"], st[0]["after"]) if st else "-")


# House guests by name (Q: a Loadbot was not invited by name). The engine refuses a guest name with digits, which no
# player can have (the sign-up page takes letters only), so the numbered test bot is the control and a letters-only
# character is the proof, typed the ways a player types it in the house window.
CASES.append(dict(name="GUEST by name: a letters-only character in every typed form", voc=4, level=30, stay=2, charname="Guest Byname",
                  logins=[[(3, "say", "/ai4 guestname")]],
                  check=lambda L: (lambda g: (bool(g) and all(str(g[0][k]) == "1" for k in ("exact", "lower", "upper", "spaced", "inlist"))
                                              and str(g[0]["nobody"]) == "0", str(g[0]) if g else "no reading"))(
                      [kv for w, kv in L if w == "ai4guestname"])))
CASES.append(dict(name="GUEST control: a numbered test bot by name", voc=4, level=30, stay=2,
                  logins=[[(3, "say", "/ai4 guestname")]],
                  check=lambda L: (lambda g: (bool(g) and str(g[0]["exact"]) == "0", str(g[0]) if g else "no reading"))(
                      [kv for w, kv in L if w == "ai4guestname"])))

for label, vplace, aplace in (("both inside", "/ai4 house", "/ai4 houseguest"),
                              ("victim inside, attacker at the door", "/ai4 house", "/ai4 housedoor"),
                              ("attacker inside, victim at the door", "/ai4 housedoor", "/ai4 house")):
    vname = "HOUSE victim " + label
    CASES.append(dict(name=vname, voc=4, level=40, stay=3, logins=house_victim(vplace),
                      check=lambda L: (lambda r: (len(r[1]) == 2 and r[1][1]["health"] >= r[1][0]["health"] and r[0] and str(r[0][0]["moved"]) == "1", r[3]))(house_report(L))))
    CASES.append(dict(name="HOUSE attacker " + label, voc=4, level=40, stay=3, delay=8, partner=vname, logins=house_attacker(aplace),
                      **({"charname": "House Visitor"} if aplace == "/ai4 houseguest" else {}),   # a guest by name: letters only
                      check=lambda L: (lambda r: (bool(r[0]) and str(r[0][0]["moved"]) == "1" and (not r[2] or r[2][0]["after"] == r[2][0]["before"]), r[3]))(house_report(L))))


# FB1: the Underkeep's bosses (scripts/spirebound/underkeep_bosses.lua; scene commands in dev_underkeep.lua).
# UKFLOOD and UKSICK play each fight's one mechanic on real characters: who it hits when they stay and when they answer.
# UKBOSS plays a kill by a test party at the wing's level through the real fight (the mechanics fire; the bots do not
# dodge, so a party that answers them has it easier). The casters get a mana potion's worth every ten seconds (/uk mana).
# UKWALK walks Wing 2 from its door through its six rooms to the Drain Matron's chamber.
# Boss mechanics (2026-12-23, scripts/spirebound/dev_axe.lua): the Axe-Lord's four on real characters through the real
# fight code (the circles, the hit; ai4_review.py --only BOSSMECH): who each one hits when they stand in the wrong place and when they stand right.
# One scene at a time (one boss), each scene's characters leave for the temple when it is over.
def axe_read(L):
    return [kv for w, kv in L if w == "axeread"]


def axe_scene(stand, fire, kind, read_after, step_away=False):
    steps = [(3, "say", "/axe boss"), (1, "say", "/axe stand " + stand)]
    if fire:
        steps.append((1, "say", "/axe fire " + kind))
    else:
        steps.append((1, "say", "/axe read none"))
    if step_away:
        steps.append((0.8, "say", "/axe stand near"))   # the step off the circle, four tiles (a teleport stands in for the walk)
        read_after -= 0.8
    return [steps + [(read_after, "say", "/axe read " + kind), (1, "say", "/axe leave")]]


def axe_check(kind, want_hit):
    def check(L):
        r = [kv for kv in axe_read(L) if kv.get("kind") == kind]
        if not r:
            return False, "no reading"
        me, age = str(r[-1].get("me")), int(r[-1].get("age", 999))
        ok = age <= 6 and me == ("1" if want_hit else "0")
        return ok, "%s landed %ss ago and hit %s; this character %s" % (kind, age, r[-1].get(kind, "-"), "hit" if me == "1" else "not hit")
    return check


for name, stand, fire, kind, hit, delay, after, away in (
        ("BOSSMECH Axe-Lord Come Closer: in close, safe", "near", False, "closer", False, 0, 4.0, False),
        ("BOSSMECH Axe-Lord Come Closer: far off, hit", "far", True, "closer", True, 0, 3.6, False),
        ("BOSSMECH Axe-Lord Whirl: in close, hit", "near", True, "whirl", True, 14, 3.6, False),
        ("BOSSMECH Axe-Lord Whirl: far off, safe", "far", False, "whirl", False, 14, 4.0, False),
        ("BOSSMECH Axe-Lord Stair Cut: on the cut stripe, hit", "stripe0", True, "cut", True, 28, 2.6, False),
        ("BOSSMECH Axe-Lord Stair Cut: on the safe stripe, safe", "stripe1", False, "cut", False, 28, 3.0, False),
        ("BOSSMECH Axe-Lord Marked Cleave: stays, hit", "far", True, "cleave", True, 42, 2.6, False),
        ("BOSSMECH Axe-Lord Marked Cleave: steps off, safe", "far", True, "cleave", False, 54, 2.6, True)):
    CASES.append(dict(name=name, voc=4, level=100, stay=2, delay=delay, logins=axe_scene(stand, fire, kind, after, away),
                      check=axe_check(kind, hit)))


# The Gate Hound, the Horn Brute and the Crowned Aurochs (dev_bossmech.lua): each close-in mechanic spares a character
# beside the boss and hits one farther out; the Hound's howl and lunge hit only who stands in them. One scene at a time.
# Run each boss on its own (--only "BOSSMECH Gate", "BOSSMECH Horn", ...): the test copy has about ten test characters.
def bm_scene(boss, stand, kind, fire, step=None, f2=False):
    steps = [(3, "say", "/ai4 floors cleared")] if f2 else [(3, "say", "/ai4 clean")]
    steps += [(1, "say", "/bossm %s boss" % boss), (1, "say", "/bossm %s stand %s" % (boss, stand))]
    if fire:
        steps.append((1, "say", "/bossm %s fire %s" % (boss, kind)))
        if step:
            steps.append((0.8, "say", "/bossm %s stand %s" % (boss, step)))   # the step out (a teleport stands in for the walk)
        steps.append((4.2 - (0.8 if step else 0), "say", "/bossm %s read %s" % (boss, kind)))
    else:
        steps += [(7.0, "say", "/bossm %s read %s" % (boss, kind))]   # after the partner's landing is written (logins come ~1 s apart)
    return [steps + [(1, "say", "/bossm %s leave" % boss)]]


def bm_check(kind, want_hit):
    def check(L):
        r = [kv for w, kv in L if w == "bmread" and kv.get("kind") == kind]
        if not r:
            return False, "no reading"
        me, age = str(r[-1].get("me")), int(r[-1].get("age", 999))
        ok = age <= 6 and me == ("1" if want_hit else "0")
        return ok, "%s landed %ss ago and hit %s; this character %s" % (kind, age, r[-1].get("hit", "-"), "hit" if me == "1" else "not hit")
    return check


for name, boss, stand, kind, fire, step, hit, delay in (
        ("BOSSMECH Gate Hound Scorch Circle: beside him, safe", "hound", "near", "scorch", False, None, False, 0),
        ("BOSSMECH Gate Hound Scorch Circle: four out, burnt", "hound", "far", "scorch", True, None, True, 0),
        ("BOSSMECH Gate Hound Howl: on the ring, hit", "hound", "ring2", "howl", True, None, True, 14),
        ("BOSSMECH Gate Hound Howl: beside him, safe", "hound", "near", "howl", False, None, False, 14),
        ("BOSSMECH Gate Hound Lunge: stays in the lane, hit", "hound", "far", "lunge", True, None, True, 28),
        ("BOSSMECH Gate Hound Lunge: steps aside, safe", "hound", "far", "lunge", True, "side", False, 42),
        ("BOSSMECH Horn Brute Bull Rush In: beside him, safe", "brute", "near", "rushin", False, None, False, 0),
        ("BOSSMECH Horn Brute Bull Rush In: four out, hit", "brute", "far", "rushin", True, None, True, 0),
        ("BOSSMECH Crowned Aurochs Crown's Shadow: beside him, safe", "aurochs", "near", "shadow", False, None, False, 0),
        ("BOSSMECH Crowned Aurochs Crown's Shadow: four out, hit", "aurochs", "far", "shadow", True, None, True, 0),
        ("BOSSMECH Sluice Warden Undertow: beside him, safe", "warden", "near", "undertow", False, None, False, 0),
        ("BOSSMECH Sluice Warden Undertow: four out, pulled", "warden", "far", "undertow", True, None, True, 0),
        ("BOSSMECH Drain Matron Silt Bloom: stays in the pool, hit", "matron", "near", "silt", True, None, True, 0),
        ("BOSSMECH Drain Matron Silt Bloom: steps out, safe", "matron", "near", "silt", True, "far", False, 14),
        # step 5, one of each kind: a charge down a lane, a pull, a get-away, a close-in (run as --only "BOSSMECH One")
        ("BOSSMECH One Old Tusk Gore Charge: stays in the lane, hit", "tusk", "far", "lane", True, None, True, 0),
        ("BOSSMECH One Old Tusk Gore Charge: steps aside, safe", "tusk", "far", "lane", True, "side", False, 14),
        ("BOSSMECH One Drowned Warden Tide Pull: beside him, safe", "drowned", "near", "pull", False, None, False, 28),
        ("BOSSMECH One Drowned Warden Tide Pull: four out, pulled", "drowned", "far", "pull", True, None, True, 28),
        ("BOSSMECH One The Unfinished Collapse: beside him, hit", "unfinished", "near", "collapse", True, None, True, 42),
        ("BOSSMECH One The Unfinished Collapse: steps away, safe", "unfinished", "near", "collapse", True, "far", False, 56),
        ("BOSSMECH One Sunscale Sun Glare: beside it, safe", "sunscale", "near", "glare", False, None, False, 70),
        ("BOSSMECH One Sunscale Sun Glare: four out, burnt", "sunscale", "far", "glare", True, None, True, 70),
        # the other seven, each where it lands (run as --only "BOSSMECH Lands")
        ("BOSSMECH Lands Hollowfang Pounce: under it, hit", "fang", "far", "pounce", True, None, True, 0),
        ("BOSSMECH Lands Briar Mother Thorn Ring: two out, hit", "briar", "ring2", "ring", True, None, True, 14),
        ("BOSSMECH Lands Ironpurse Caltrops: on them, hit", "ironpurse", "near", "caltrops", True, None, True, 28),
        ("BOSSMECH Lands Greymane Pack Howl: two out, hit", "greymane", "ring2", "ring", True, None, True, 42),
        ("BOSSMECH Lands The Hive Regent Swarm Cloud: under it, hit", "regent", "near", "pools", True, None, True, 56),
        ("BOSSMECH Lands Scarback Ambush Mark: on the mark", "scarback", "far", "ambush", True, None, True, 70),
        ("BOSSMECH Lands Old Bellwether Bell Charge: in the lane, hit", "bellwether", "far", "lane", True, None, True, 84)):
    CASES.append(dict(name=name, voc=4, level=100, stay=2, delay=delay, logins=bm_scene(boss, stand, kind, fire, step, boss in ("brute", "aurochs")),
                      check=bm_check(kind, hit)))


def uk_read(L):
    return [kv for w, kv in L if w == "ukread"]


def uk_flood(row):
    return [[(3, "say", "/ai4 clean"), (1, "say", "/uk flood " + row), (3.5, "say", "/uk read")]]


def uk_flood_check(row):
    def check(L):
        r, f = uk_read(L), [kv for w, kv in L if w == "ukflood"]
        me = f and str(f[0].get("wet")) == ("1" if row == "wet" else "0")
        hit = r and str(r[0].get("mewet", "0")) == "1"   # was THIS climber hit by any flood (another one's is not counted)
        ok = bool(me and r and int(r[0]["floodtiles"]) > 0 and (bool(hit) == (row == "wet")))
        return ok, "stood on a %s row (%s); the water hit: %s; %s tiles" % (row, f[0] if f else "-", r[0].get("flooded", "nobody") if r else "-",
                                                                         r[0]["floodtiles"] if r else "-")
    return check


CASES.append(dict(name="UKFLOOD a climber on a water row is hit", voc=4, level=35, stay=2, logins=uk_flood("wet"), check=uk_flood_check("wet")))
CASES.append(dict(name="UKFLOOD a climber on a dry row is not", voc=4, level=35, stay=2, delay=16, logins=uk_flood("dry"),
                  check=uk_flood_check("dry")))


def uk_sick(role, walk):
    if role == "carrier":
        steps = [(3, "say", "/ai4 clean"), (1, "say", "/uk sick carrier"), (3, "say", "/uk sick fire {sparfile}")]
        steps += [(0.5, "walkfile", "{sparfile} 0.5")] if walk else []
        return [steps + [(6 - (1.6 if walk else 0), "say", "/uk read"), (1, "say", "/uk leave")]]
    # the bystanders drink while they wait: the Matron's own blows nearly killed "near" in 9 seconds
    return [[(3, "say", "/ai4 clean"), (1, "say", "/uk sick " + role), (3, "say", "/uk drink"), (3, "say", "/uk drink"),
             (3, "say", "/uk read"), (5, "say", "/uk leave")]]


def uk_sick_check(walk):
    def check(L):
        r = uk_read(L)
        if not r:
            return False, "no reading"
        hit, car = str(r[0].get("bursthit", "")), str(r[0].get("carrier", "-"))
        n = len([x for x in hit.split(",") if x])
        ok = car not in ("-", "") and car not in hit and (n == 0 if walk else n == 1)
        return ok, "carrier %s; the burst hit %s" % (car, hit or "nobody")
    return check


# The two scenes play one after the other, and each scene's characters go to the temple when it is over (/uk leave): a
# character in the Matron's fight cannot log out, so they used to stay where they stood, and the next scene's burst hit
# them (2026-12-23: the stays burst hit both scenes' bystanders; then the walks-away carrier walked into the stays
# scene's carrier). The stays scene is over by about 20 seconds (the carrier fires at 8, reads at 14, leaves at 15, the
# bystanders leave at about 16); the walks-away scene starts at 26.
for walk in (False, True):
    tag = "UKSICK %s:" % ("walks away" if walk else "stays")
    later = 26 if walk else 0
    CASES.append(dict(name=tag + " carrier", voc=4, level=50, stay=2, delay=4 + later, logins=uk_sick("carrier", walk), check=uk_sick_check(walk)))
    CASES.append(dict(name=tag + " near", voc=4, level=50, stay=2, delay=later, logins=uk_sick("near", walk), check=lambda L: (bool(uk_read(L)), str(uk_read(L)[:1]))))
    CASES.append(dict(name=tag + " far", voc=4, level=50, stay=2, delay=later, logins=uk_sick("far", walk), check=lambda L: (bool(uk_read(L)), str(uk_read(L)[:1]))))


def uk_fighter(which, slot, level, voc, partner_heal=False, rounds=50):
    skill, ml = (65, 12) if level < 45 else (75, 18)
    if voc in (1, 2):
        skill, ml = (25, 40) if level < 45 else (30, 55)
    steps = [(3, "say", "/ai4 clean"), (1, "say", "/s0 arm"), (1, "say", "/uk skill %d %d" % (skill, ml))]
    if voc == 4:
        steps += [(1, "say", "/q5 prep f1_vanguard_sword average 5 10")]
    steps += [(1, "say", "/uk boss %s {sparfile} %d" % (which, slot)), (1, "chase" if voc == 4 else "redfist", ""), (0.5, "attackfile", "{sparfile}")]
    attack = {4: ["heavy strike", "rending blow"], 1: ["ember strike", "volt strike"], 2: ["frost strike", "thorn strike"]}[voc]
    # (a command spoken within half a second of a spell is not heard: each line gets its own second)
    for i in range(rounds):
        if voc == 2 and partner_heal and i % 2 == 0:
            steps.append((1.0, "say", 'mend other "{partner}'))
        elif voc == 4 and i % 3 == 2:
            steps.append((1.0, "say", "second wind"))
        else:
            steps.append((1.0, "say", attack[i % 2]))
        steps.append((1.0, "say", "/uk drink"))   # a health potion when below 70%, as a player drinks
        if i % 5 == 4:
            steps.append((1.0, "say", "/uk mana"))
            steps.append((0.2, "attackfile", "{sparfile}"))
        if i % 10 == 9:
            steps.append((1.0, "say", "/uk read"))
    return [steps + [(1, "say", "/uk read")]]


def uk_kill_check(which):
    def check(L):
        r = uk_read(L)
        hp = [int(x[which]) for x in r]
        # a death after a reading that shows the boss already down is not the fight's (the wing's packs wander in)
        down = next((i for i, (w, kv) in enumerate(L) if w == "ukread" and int(kv.get(which, 0)) == -1), len(L))
        dead = any(str(x["dead"]) == "1" for x in r) or any(w == "ukdeath" for w, _kv in L[:down])
        killed = hp and hp[-1] == -1
        drinks = len([1 for w, kv in L if w == "ukdrink" and int(kv["after"]) > int(kv["before"])])
        return bool(killed and not dead), "boss health through the fight %s; this climber %s; least health %s; potions %d" % (
            hp, "died (%s)" % [kv.get("killer") for w, kv in L[:down] if w == "ukdeath"] if dead else "lived",
            min((int(x["health"]) for x in r), default="-"), drinks)
    return check


# the Sluice Warden: a pair at level 35 (Wing 1 is for one or two climbers at 30 to 40)
CASES.append(dict(name="UKBOSS sluice tank", voc=4, level=35, stay=3, logins=uk_fighter("sluice", 0, 35, 4, rounds=40),
                  check=uk_kill_check("sluice")))
CASES.append(dict(name="UKBOSS sluice mystic", voc=2, level=35, stay=3, delay=2, partner="UKBOSS sluice tank",
                  logins=uk_fighter("sluice", 2, 35, 2, partner_heal=True, rounds=40), check=uk_kill_check("sluice")))
# the Drain Matron: four at level 50 (Wing 2 opens with Floor 2)
CASES.append(dict(name="UKBOSS matron tank", voc=4, level=50, stay=3, logins=uk_fighter("matron", 0, 50, 4, rounds=60),
                  check=uk_kill_check("matron")))
CASES.append(dict(name="UKBOSS matron blade", voc=4, level=50, stay=3, delay=2, logins=uk_fighter("matron", 1, 50, 4, rounds=60),
                  check=uk_kill_check("matron")))
CASES.append(dict(name="UKBOSS matron arcanist", voc=1, level=50, stay=3, delay=4, logins=uk_fighter("matron", 4, 50, 1, rounds=60),
                  check=uk_kill_check("matron")))
CASES.append(dict(name="UKBOSS matron mystic", voc=2, level=50, stay=3, delay=6, partner="UKBOSS matron tank",
                  logins=uk_fighter("matron", 5, 50, 2, partner_heal=True, rounds=60), check=uk_kill_check("matron")))


# Wing 2's walk: the Drain Matron's party (four at level 50: Vanguard, Blade, Arcanist, Mystic) from the sealed door
# through the rooms to her. The rooms are a 3 x 2 grid and room 6 is the Matron's own corner, so the route is rooms
# 1, 2, 3 across the north, 4 and 5 across the south, then her corner (she notices a party in room 5, so it is last:
# with 5 before 4 the leader walked off while she chased, and the party was lost, 2026-12-23). The followers catch
# up at each stop, not while the leader walks, so a long leg can meet a pack alone: the lead's check can fail for that
# (two of four runs reached every stop alive); read its line. The Vanguard leads (walks the path, fights the nearest monster at each stop, drinks
# when hurt); the others keep up (/uk join steps them beside the Vanguard, as following does) and fight beside it, the
# Mystic healing. Whoever carries the Matron's drain sickness steps away from the rest (/uk answer, as the testers'
# rule does); the party that stood stacked lost its Arcanist to her (played 2026-12-23). (A duo at level 50, Vanguard and Mystic, was played first, 2026-12-23: both died in room 5 to a Chain
# Ghoul pack; written up in docs/reviews/underkeep-bosses-2026-12-23.md.)
UK_ROUTE = ("1", "2", "3", "4", "5", "boss")
UK_LEAD = "UKWALK Wing 2 lead (Vanguard)"


def uk_walk(voc, lead):
    skill = "/uk skill 75 18" if voc == 4 else "/uk skill 30 55"
    hits = {4: ("heavy strike", "rending blow", "heavy strike"), 1: ("ember strike", "volt strike", "ember strike"),
            2: ('mend other "{partner}', "mending spark", "frost strike")}[voc]
    s = [(3, "say", "/ai4 clean"), (1, "say", "/s0 arm"), (1, "say", skill), (1, "say", "/uk open"),
         (1, "say", "/uk door"), (1, "walk", "e"), (2, "say", "/uk wing"), (0.5, "chase" if voc == 4 else "redfist", "")]
    for room in UK_ROUTE:
        if lead:
            s += [(1, "say", "/uk walk %s {sparfile}" % room), (0.5, "walkfile", "{sparfile} 0.45")]
            blocks = 3
        else:
            s += [(1, "say", "/uk join {partner}")]
            blocks = 4   # a follower's stops run a little longer, so it never gets ahead of the walk
        for _ in range(blocks):
            s += [(0.5, "say", "/uk nearest {sparfile}.t"), (0.3, "attackfile", "{sparfile}.t")]
            if not lead:
                s += [(1.0, "say", "/uk join {partner}")]
            for spell in hits:   # each second: a spell, a potion when hurt, and the sickness answered when carried
                s += [(1.0, "say", spell), (1.0, "say", "/uk drink"), (1.0, "say", "/uk answer")]
            s += [(1.0, "say", "/uk mana")]
        s += [(1.0, "say", "/uk wing")]
    return [s]


def uk_walk_check(lead):
    # The leader's walk passes when it was inside Wing 2 at every stop (the door and the six legs, the Matron's corner
    # last), alive, with every leg finding a path (her kill is UKBOSS's to prove). A follower's passes when it walked in
    # with them. Who died, and to what, is printed: that is the walk's write-up, not a pass mark.
    def check(L):
        w = [kv for k, kv in L if k == "ukwing"]
        legs = [kv for k, kv in L if k == "ukwalk"]
        inside = [x for x in w if str(x["wing2"]) == "1"]
        end = w[-1] if w else {}
        deaths = [kv.get("killer") for k, kv in L if k == "ukdeath"]
        if lead:
            ok = len(inside) >= 1 + len(UK_ROUTE) and not deaths and all(int(x["steps"]) >= 0 for x in legs)
        else:
            ok = len(inside) >= 1
        return ok, "died to %s; inside Wing 2 at %d of %d stops; legs %s; met %s; health at the end %s/%s" % (
            deaths or "nothing", len(inside), len(w), [x["steps"] for x in legs],
            sorted({k for x in w for k in str(x["kinds"]).split(",")} - {"none"}), end.get("health"), end.get("maxhealth"))
    return check


CASES.append(dict(name=UK_LEAD, voc=4, level=50, stay=3, logins=uk_walk(4, True), check=uk_walk_check(True)))
for n, (role, voc) in enumerate((("Blade", 4), ("Arcanist", 1), ("Mystic", 2))):
    CASES.append(dict(name="UKWALK Wing 2 %s" % role, voc=voc, level=50, stay=3, delay=1 + n, partner=UK_LEAD,
                      logins=uk_walk(voc, False), check=uk_walk_check(False)))


# FB8: the first-kill rewards (scripts/spirebound/first_kill.lua; scene commands in dev_first_kill.lua). A Vanguard and an
# Arcanist at level 50 finish the floor boss from 3% health through the real fight (credit, last hit, death, first kill;
# for this run a party of test characters counts). Then: the last hitter holds a bound Last Blow Shard that will not
# drop on the floor or go in a trade, and the Weaponsmith's upgrade takes it in place of the Hearth Shards. No weapon is
# marked with a glow, not after the kill, nor one put down and taken up, nor after logging in again (FB20: Jay said no
# to the boss glow once he saw it, Q169).
def fk_fighter(boss, floor, voc, slot):
    skill = "/uk skill 75 18" if voc == 4 else "/uk skill 30 55"
    hits = ["heavy strike", "rending blow"] if voc == 4 else ["ember strike", "volt strike"]
    s = [(3, "say", "/ai4 clean"), (1, "say", "/s0 arm"), (1, "say", skill), (1, "say", "/fk prep %d" % floor),
         (1, "say", "/fk weapon"), (1, "say", "/fk boss %s {sparfile} %d" % (boss, slot)),
         (0.5, "chase" if voc == 4 else "redfist", ""), (0.5, "attackfile", "{sparfile}")]
    for r in range(40):
        s += [(1.0, "say", hits[r % 2]), (1.0, "say", "/uk drink")]
        if r % 8 == 7:
            s += [(0.3, "attackfile", "{sparfile}"), (1.0, "say", "/uk mana")]
    s += [(1, "say", "/fk safe"), (2, "say", "/fk read kill"),
          (1, "say", "/fk packet drop {sparfile}.p"), (0.5, "rawfile", "{sparfile}.p"), (1.5, "say", "/fk read drop"),
          (1, "say", '/fk packet trade {sparfile}.p {partner}'), (0.5, "rawfile", "{sparfile}.p"), (1.5, "say", "/fk read trade"),
          (1, "say", "/fk upgrade %d" % floor), (1, "say", "/fk look upgraded"),
          (1, "say", "/fk hand down {sparfile}.h"), (0.5, "rawfile", "{sparfile}.h"), (1.5, "say", "/fk look down"),
          (1, "say", "/fk hand up {sparfile}.h"), (0.5, "rawfile", "{sparfile}.h"), (1.5, "say", "/fk look up")]
    return [s, [(3, "say", "/fk read relog")]]   # a second login: still no glow


def fk_check(floor):
    def check(L):
        reads = {kv.get("tag"): kv for w, kv in L if w == "fkread"}
        k, d, t, r = reads.get("kill", {}), reads.get("drop", {}), reads.get("trade", {}), reads.get("relog", {})
        up = next((kv for w, kv in L if w == "fkupgrade"), {})
        looks = {kv.get("tag"): kv for w, kv in L if w == "fklook"}
        dn, upl = looks.get("down", {}), looks.get("up", {})
        sh = "shards%d" % floor
        holder = str(k.get(sh, "0")) == "1"
        ok = (str(k.get("cleared" if floor == 1 else "cleared2")) == "1" and str(k.get("lit")) == "0"
              and k.get("lasthit", "-") != "-" and dn.get("floor") == "plain" and upl.get("hand") == "plain"
              and str(r.get("lit")) == "0"
              and str(k.get("trophies")) == "1" and str(k.get("engraved")) == "1" and str(r.get("trophies")) == "1")
        if holder:
            ok = ok and str(d.get(sh)) == "1" and str(d.get("onfloor")) == "0" and str(t.get(sh)) == "1" \
                and str(up.get("ok")) == "1" and str(up.get("after")) == "0"
        return ok, ("floor cleared %s; credited %s, weapon lit %s (want 0); last hit %s; this one holds the shard: %s; after the drop %s on hand, %s "
                    "on the floor; after the trade %s; upgrade ok %s (tier %s, shards %s -> %s); weapon put down: on the floor %s, "
                    "taken up again: in hand %s; after logging in again lit %s; First Fall Trophy %s (engraved for this one %s), after the relog %s") % (
            k.get("cleared" if floor == 1 else "cleared2"), k.get("credited"), k.get("lit"), k.get("lasthit"), holder,
            d.get(sh), d.get("onfloor"), t.get(sh), up.get("ok"), up.get("tier"), up.get("before"), up.get("after"),
            dn.get("floor"), upl.get("hand"), r.get("lit"), k.get("trophies"), k.get("engraved"), r.get("trophies"))
    return check


for boss, floor, lvl in (("axe", 1, 50), ("aurochs", 2, 80)):   # the Aurochs killed a level-50 Arcanist even from range
    lead = "FK %s Vanguard" % boss
    CASES.append(dict(name=lead, voc=4, level=lvl, stay=3, gap=4, partner="FK %s Arcanist" % boss,
                      logins=fk_fighter(boss, floor, 4, 0), check=fk_check(floor)))
    CASES.append(dict(name="FK %s Arcanist" % boss, voc=1, level=lvl, stay=3, gap=4, delay=2, partner=lead,
                      logins=fk_fighter(boss, floor, 1, 8), check=fk_check(floor)))


# FB9: Blood Marks (scripts/spirebound/blood_marks.lua; scene commands in dev_blood_marks.lua). On Floor 1's Contested ground a
# level-60 Vanguard kills a level-50 Vanguard with a real swing (the victim carries 36 plain torches and 2 named ones, at 1
# health). Then the killer spends the mark at Bounty Warden Cass in Hearthgate (10 strong health potions), is refused a title
# he cannot afford, is given 5 more and buys the title Blooded. Pass: the killer has no skull and earned 1 mark; the victim
# lost some plain torches into the corpse and kept both named ones (or, when the game's own death loss took the whole
# backpack, lost everything, said in the line).
def bm_victim():
    # all five blessings, so the game's own death loss keeps everything and only Contested ground's extra drop shows
    first = [(3, "say", "/ai4 clean"), (1, "say", "/bm prep"), (1, "say", "/ai4 bless all"), (1, "say", "/bm go 1"), (1, "say", "/bm load"),
             (1, "say", "/bm read before"), (25, "say", "/bm read alive")]
    return [first, [(4, "say", "/bm read after")]]


def bm_killer():
    s = [(2, "say", "/ai4 clean"), (1, "say", "/bm prep"), (1, "say", "/q5 prep f1_vanguard_sword average 5 10"),
         (1, "say", "/ai4 swordsman"), (1, "say", "/bm go 0"), (1, "redfist", ""), (1, "attack", "{partner_id}"),
         (6, "say", "/bm read kill"), (1, "say", "/bm cass"), (2, "say", "hi"), (1.5, "npc", "wares"), (1.5, "npc", "marks"),
         (1.5, "npc", "buy health"), (1.5, "npc", "yes"), (1.5, "say", "/bm read bought"),
         (1, "npc", "buy blooded"), (1.5, "npc", "yes"), (1.5, "say", "/bm read poor"),
         (1, "say", "/bm grant 5"), (1, "npc", "buy blooded"), (1.5, "npc", "yes"), (1.5, "say", "/bm read title"), (1, "npc", "bye")]
    return [s]


def bm_check(role):
    def check(L):
        r = {kv.get("tag"): kv for w, kv in L if w == "bmread"}
        if role == "killer":
            k, b, p, t = r.get("kill", {}), r.get("bought", {}), r.get("poor", {}), r.get("title", {})
            ok = (str(k.get("marks")) == "1" and str(k.get("skull")) == "0" and str(b.get("marks")) == "0"
                  and str(b.get("health")) == "10" and str(p.get("blooded")) == "0" and str(t.get("blooded")) == "1"
                  and str(t.get("marks")) == "0")
            return ok, ("after the kill: marks %s, skull %s (victim %s, marked %s, %s things fell); after buying potions: marks %s, "
                        "strong health potions %s; a title he cannot afford: %s; after 5 more and the title: Blooded %s, marks %s") % (
                k.get("marks"), k.get("skull"), k.get("victim"), k.get("marked"), k.get("dropped"), b.get("marks"), b.get("health"),
                "refused" if str(p.get("blooded")) == "0" else "SOLD", t.get("blooded"), t.get("marks"))
        bf, af = r.get("before", {}), r.get("after", {})
        dropped = int(af.get("dropped", -1) or -1)
        loose0, loose1, named1 = int(bf.get("loose", 0)), int(af.get("loose", -1)), int(af.get("named", -1))
        whole_bag = loose1 == 0 and named1 == 0
        ok = dropped >= 1 and (whole_bag or (named1 == 2 and loose1 == loose0 - dropped))
        return ok, "before: %s plain and %s named torches; after the death: %s plain, %s named, %s fell into the corpse%s" % (
            bf.get("loose"), bf.get("named"), af.get("loose"), af.get("named"), dropped,
            " (the game's own death loss took the whole backpack)" if whole_bag else "")
    return check


CASES.append(dict(name="BM victim", voc=4, level=50, stay=3, gap=4, logins=bm_victim(), check=bm_check("victim")))
CASES.append(dict(name="BM killer", voc=4, level=60, stay=3, delay=10, partner="BM victim", logins=bm_killer(),
                  check=bm_check("killer")))


# FB10: Mentor mode (scripts/spirebound/mentor.lua; scene commands in dev_mentor.lua). A level-100 Vanguard leads a party
# with a level-20 Arcanist (far past the 1.5x shared-experience rule) and kills a Bristle Boar twice: first with Mentor mode
# off (the Vanguard earns it all, the newer player nothing), then after "!mentor on" (the Vanguard earns nothing and half of
# it goes to the newer player). The newer player's own "!mentor on" is refused: only the leader switches it.
def mentor_leader():
    return [[(2, "say", "/ai4 clean"), (1, "say", "/mm go 0"), (1, "say", "/q5 prep f1_vanguard_sword average 5 10"),
             (1, "say", "/ai4 swordsman"), (5, "invite", "{partner_id}"), (6, "say", "/mm read before"),
             (1, "say", "/mm foe {sparfile}"), (0.5, "chase", ""), (0.5, "attackfile", "{sparfile}"), (8, "say", "/mm read kill1"),
             (4, "say", "!mentor on"), (1.5, "say", "/mm read on"), (1, "say", "/mm foe {sparfile}"), (0.5, "chase", ""),
             (0.5, "attackfile", "{sparfile}"), (8, "say", "/mm read kill2"), (1, "say", "!mentor off"), (1.5, "say", "/mm read off")]]


def mentor_newer():
    return [[(2, "say", "/ai4 clean"), (1, "say", "/mm go 1"), (6, "join", "{partner_id}"), (2, "join", "{partner_id}"),
             (2, "say", "/mm read start"), (2, "say", "!mentor on"), (1.5, "say", "/mm read tried"), (34, "say", "/mm read end")]]


def mentor_check(role):
    def check(L):
        r = {kv.get("tag"): kv for w, kv in L if w == "mmread"}
        n = lambda kv, k: int(kv[k]) if kv.get(k) is not None else -1   # the log reader already gives numbers (0 is a value)
        if role == "leader":
            b, k1, on, k2, off = r.get("before", {}), r.get("kill1", {}), r.get("on", {}), r.get("kill2", {}), r.get("off", {})
            g1, g2 = n(k1, "exp") - n(b, "exp"), n(k2, "exp") - n(on, "exp")
            ok = (n(b, "party") == 2 and g1 > 0 and n(on, "mentor") == 1 and g2 == 0 and n(k2, "to") == 1
                  and n(k2, "each") == n(k2, "kept") // 2 and n(off, "mentor") == 0)
            return ok, ("party of %s; Mentor mode off: the leader earned %s; on: earned %s, kept back %s and passed %s to %s newer "
                        "player(s); switched off again: %s") % (b.get("party"), g1, g2, k2.get("kept"), k2.get("each"), k2.get("to"),
                                                                 "yes" if n(off, "mentor") == 0 else "NO")
        st, tr, en = r.get("start", {}), r.get("tried", {}), r.get("end", {})
        gain = n(en, "exp") - n(st, "exp")
        ok = n(st, "party") == 2 and gain > 0 and gain == n(en, "each") and n(tr, "mentor") == 0
        return ok, "in the party: %s; gained %s across both kills (the hand-out was %s); Mentor mode after this player's own !mentor on: %s (refused: only the leader)" % (
            st.get("party"), gain, en.get("each"), tr.get("mentor"))
    return check


CASES.append(dict(name="MENTOR leader", voc=4, level=100, stay=3, partner="MENTOR newer", logins=mentor_leader(), check=mentor_check("leader")))
CASES.append(dict(name="MENTOR newer", voc=1, level=20, stay=3, delay=4, partner="MENTOR leader", logins=mentor_newer(), check=mentor_check("newer")))


# J9: the ten-minute mini events (scripts/spirebound/mini_events.lua; scene commands in dev_mini.lua). MINI snow: two
# players beside Hearthgate's temple start the real Snowball Fight, join it with !snowball, throw at each other, and the
# end pays the best throwers. MINI lms: two Vanguards sign up for the real Quick Last Man Standing with !arena join,
# fight in the Arena on equal footing, and the winner gets the gold.
def mini_snow(first):
    throws = []
    for _ in range(9):
        throws += [(2.6, "say", "!snowball")]
    s = [(2, "say", "/ai4 clean"), (1, "say", "/mini go %d" % (0 if first else 1)), (1.5, "say", "/mini read before")]
    if first:
        s += [(1, "say", "/mini snow 3")]
    s += [(4 if first else 1, "say", "!snowball"), (1.5, "say", "/mini read joined")] + throws + [(1, "say", "/mini read thrown")]
    if first:
        s += [(5, "say", "/mini end")]
    s += [(2 if first else 8, "say", "/mini read after")]
    return [s]


def mini_snow_check(L):
    r = {kv.get("tag"): kv for w, kv in L if w == "miniread"}
    n = lambda kv, k: int(kv[k]) if kv.get(k) is not None else -1
    b, j, t, a = r.get("before", {}), r.get("joined", {}), r.get("thrown", {}), r.get("after", {})
    gain = n(a, "money") - n(b, "money")
    ok = b.get("zone") == "town" and n(j, "joined") == 1 and n(t, "points") >= 1 and n(a, "paid") > 0 and gain == n(a, "paid")
    return ok, "in a town: %s; joined: %s; points: %s; paid %s gold, carried %s more" % (
        b.get("zone"), j.get("joined"), t.get("points"), a.get("paid"), gain)


def mini_lms(first):
    s = [(2, "say", "/ai4 clean"), (1, "say", "/mini go %d" % (0 if first else 1)), (1, "say", "/q5 prep f1_vanguard_sword average 5 10"),
         (1, "say", "/ai4 swordsman"), (1.5, "say", "/mini read before")]
    if first:
        s += [(1, "say", "/mini lms"), (2, "say", "!arena join"), (6, "say", "/mini begin")]
    else:
        s += [(4, "say", "!arena join"), (6, "say", "/mini read waiting")]
    s += [(2, "say", "/mini read fighting"), (1, "say", "/mini close %d" % (0 if first else 1)), (1.5, "redchase", ""),
          (0.5, "attack", "{partner_id}"), (3, "attack", "{partner_id}"), (2, "say", "/mini read hitting"),
          (60, "say", "/mini read mid"), (60, "say", "/mini read mid2"), (60, "say", "/mini read mid3"), (50, "say", "/mini read after")]
    return [s]


def mini_lms_check(L):
    r = {kv.get("tag"): kv for w, kv in L if w == "miniread"}
    n = lambda kv, k: int(kv[k]) if kv.get(k) is not None else -1
    b, f, a = r.get("before", {}), r.get("fighting", {}), r.get("after", {})
    gain = n(a, "money") - n(b, "money")
    won = gain > 0
    ok = (f.get("arena") == "running" and n(f, "quick") == 1 and a.get("arena") == "none" and a.get("winner") not in (None, "-")
          and (gain == n(a, "wgold") if won else gain == 0))
    return ok, "Quick run while fighting: %s (quick %s); after: arena %s, winner %s with %s gold; this player carried %s more" % (
        f.get("arena"), f.get("quick"), a.get("arena"), a.get("winner"), a.get("wgold"), gain)


CASES.append(dict(name="MINI snow a", voc=1, level=20, stay=3, partner="MINI snow b", logins=mini_snow(True), check=mini_snow_check))
CASES.append(dict(name="MINI snow b", voc=3, level=20, stay=3, delay=3, partner="MINI snow a", logins=mini_snow(False), check=mini_snow_check))
CASES.append(dict(name="MINI lms a", voc=4, level=30, stay=5, partner="MINI lms b", logins=mini_lms(True), check=mini_lms_check))
CASES.append(dict(name="MINI lms b", voc=4, level=30, stay=5, delay=2, partner="MINI lms a", logins=mini_lms(False), check=mini_lms_check))


# FB5: Floor 2's thin shops filled (tools/highrest_people.py shops; scene commands in dev_shops.lua). One player walks
# up to Ropemaker Iwan, Quartermaster Tavish and Trader Gethin in Highrest, opens each one's trade window and buys what
# FB5 added there: a shovel, a quiver and poison arrows, a parcel and a label.
def shop2():
    def visit(npc, buys):
        s = [(1.5, "say", "/shop2 near " + npc), (1.5, "say", "hi"), (1.5, "npc", "trade")]
        for iid, n in buys:
            s += [(1.5, "buy", "%d %d" % (iid, n))]
        return s + [(1.5, "npc", "bye")]
    s = [(2, "say", "/ai4 clean"), (1, "say", "/shop2 open"), (1, "say", "/shop2 gold 100"), (1, "say", "/shop2 gold 100"), (1, "say", "/shop2 gold 100"),
         (1.5, "say", "/shop2 read before")]
    s += visit("Ropemaker Iwan", [(3457, 1)]) + [(1, "say", "/shop2 read iwan")]
    s += visit("Quartermaster Tavish", [(35562, 1), (3448, 10)]) + [(1, "say", "/shop2 read tavish")]
    s += visit("Trader Gethin", [(3503, 1), (3507, 1)]) + [(1, "say", "/shop2 read gethin")]
    return [s]


def shop2_check(L):
    r = {kv.get("tag"): kv for w, kv in L if w == "shop2" and kv.get("tag")}
    n = lambda kv, k: int(kv[k]) if kv.get(k) is not None else -1
    b, i, t, g = r.get("before", {}), r.get("iwan", {}), r.get("tavish", {}), r.get("gethin", {})
    spent = n(b, "money") - n(g, "money")
    ok = (n(i, "shovel") - n(b, "shovel") == 1 and n(t, "quiver") - n(b, "quiver") == 1 and n(t, "poison") - n(b, "poison") == 10
          and n(g, "parcel") - n(b, "parcel") == 1 and n(g, "label") - n(b, "label") == 1 and spent == 50 + 150 + 30 + 15 + 1)
    return ok, ("bought from Iwan: shovel +%s; from Tavish: quiver +%s, poison arrows +%s; from Gethin: parcel +%s, label +%s; "
                "spent %s gold (Hearthgate's prices: 246)") % (n(i, "shovel") - n(b, "shovel"), n(t, "quiver") - n(b, "quiver"),
                n(t, "poison") - n(b, "poison"), n(g, "parcel") - n(b, "parcel"), n(g, "label") - n(b, "label"), spent)


CASES.append(dict(name="SHOP2 buyer", voc=3, level=40, stay=4, logins=shop2(), check=shop2_check))


# Looted gold changes itself up (coin_change.lua, dev_coins.lua; Jay approved the money page's option 2, 2026-12-24): a
# backpack filled to the last slot with 100-coin gold stacks, then a real kill and the engine's own auto-loot. Every
# stack becomes platinum, the corpse's gold all comes along and none is left on the body.
def coins_check(L):
    r = [kv for w, kv in L if w == "coinsread" and "before" in kv and "left" in kv]
    if not r:
        return False, "no reading"
    r = k = r[-1]
    if r.get("err"):
        return False, "setup failed: %s" % r.get("err")
    before, money, left, gold, plat = int(k.get("before", 0)), int(r.get("money", 0)), int(r.get("left", -1)), int(r.get("gold", 0)), int(r.get("plat", 0))
    ok = left == 0 and money >= before + 57 and gold < 100 and plat >= int(k.get("slots", 1))
    return ok, "a full bag (%s slots, %s gold carried%s): after the kill %s gold and %s platinum in it, %s free slots, %s carried in all, %s gold left on the body" % (
        k.get("slots"), before, "", gold, plat, r.get("free"), money, left)


CASES.append(dict(name="COINS full gold bag: a kill's gold is all looted", voc=1, level=30, stay=2,
                  logins=[[(3, "say", "/ai4 clean"), (1, "say", "/coinsm kill"), (3, "say", "/coinsm read"), (1.5, "say", "/coinsm read")]], check=coins_check))


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    cases = CASES
    if "--foes" in sys.argv:   # TAUNT in small batches ("0-4": the first five monsters), so the bots don't crowd the server
        a, b = (int(x) for x in sys.argv[sys.argv.index("--foes") + 1].split("-"))
        keep = {label for label, _m, _p in TAUNT_FOES[a:b + 1]}
        cases = [c for c in CASES if not c["name"].startswith("TAUNT") or any(c["name"].endswith(" " + k) for k in keep)]
    LT.REVIEW_CASES[:] = cases
    asyncio.run(LT.review_test(only))


if __name__ == "__main__":
    main()
