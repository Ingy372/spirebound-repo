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
