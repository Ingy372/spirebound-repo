#!/usr/bin/env python3
"""CR7 exploit review (docs/reviews/exploit-review-2026-12-22.md): the tricks tried for real on a test copy.

Uses tools/loadtest.py's review runner (real characters, real packets; scripts/spirebound/dev_cr7.lua for the test
commands) on its own test copy with shifted ports and its own database. Never the live or the night server.

    python3 tools/cr7_review.py [--only text]

Each case prints what the game did. "hole closed" cases PASS only when the trick fails; "finding" cases describe what a
player can do today (they PASS when the game behaved as the review describes).
"""
import argparse
import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loadtest as L  # noqa: E402

ROOM = 2201          # The Lantern and Lark, room 1 (maps/inn_rooms.py)
START_BANK = 1000    # what the room's taker has in the bank


def _db():
    e = L.env()
    return e, L.config_value("mysqlDatabase")


def _casts(lines):
    return L._rv(lines, "cr7casts")


def _check_counts(min_more, want_pz=None):
    def check(lines):
        c = _casts(lines)
        if len(c) < 2:
            return False, "no answer from /cr7 casts (%d)" % len(c)
        a, b = c[0], c[-1]
        more = b["casts"] - a["casts"]
        ok = more >= min_more and b["near"] == 0 and (want_pz is None or b["pz"] == want_pz)
        return ok, ("finding: %s counted %d -> %d (+%d) with %d monsters within 8 steps, %s" % (
            a["spell"], a["casts"], b["casts"], more, b["near"], "in a protection zone (town)" if b["pz"] else "outside town"))
    return check


def _check_friend(lines):
    c = _casts(lines)
    if len(c) < 2:
        return False, "no answer from /cr7 casts (%d)" % len(c)
    a, b = c[0], c[-1]
    return b["casts"] > a["casts"], "finding: Heavy Strike on a friend counted %d -> %d" % (a["casts"], b["casts"])


def _check_friend_hp(lines):
    c = _casts(lines)
    return len(c) >= 2, "the friend's health before the strikes %s, after %s" % (c[0]["hp"] if c else "?", c[-1]["hp"] if c else "?")


# the room's hand-over: before the server starts, the room belongs to the seller with its rent overdue and six warning
# letters (the next start evicts at seven); after the run, read the database the server saved
def _room_prep(names):
    e, db = _db()
    seller, taker = names
    L.sql(e, db, "UPDATE houses SET owner = (SELECT id FROM players WHERE name = '%s'), paid = UNIX_TIMESTAMP() - 60, warnings = 6 "
                 "WHERE id = %d;" % (seller, ROOM))
    # (and both seen today: the engine takes a house back from an owner not seen for 30 days, houseLoseAfterInactivity)
    L.sql(e, db, "UPDATE players SET balance = 0, lastlogin = UNIX_TIMESTAMP() WHERE name = '%s';" % seller)
    L.sql(e, db, "UPDATE players SET balance = %d, lastlogin = UNIX_TIMESTAMP() WHERE name = '%s';" % (START_BANK, taker))


def _room_state(taker):
    e, db = _db()
    row = L.sql(e, db, "SELECT (h.owner = p.id OR h.new_owner = p.id), CAST(h.paid AS SIGNED) - CAST(UNIX_TIMESTAMP() AS SIGNED), h.warnings, p.balance FROM houses h, players p "
                       "WHERE h.id = %d AND p.name = '%s';" % (ROOM, taker)).split()
    return [int(x) for x in row] if len(row) == 4 else None


STATE = {}


def _check_room(lines):
    s = STATE.get("room")
    if not s:
        return False, "no house row read"
    mine, left, warn, bank = s
    days = left / 86400
    paid = START_BANK - bank
    closed = mine == 1 and paid > 0
    return closed, ("%s: the room goes to the taker (this engine hands it over at the next restart): %s; the seller's rent warnings after "
                    "the restart that began this run: %d (were 6, so this start should have been the last before eviction); paid ahead "
                    "%.1f days; the taker paid %d gold" % ("hole closed" if closed else "HOLE OPEN", "yes" if mine else "no", warn, days, paid))


def _check_bless(lines):
    b = L._rv(lines, "cr7bless")
    if len(b) < 3:
        return False, "no answer from /cr7 bless (%d)" % len(b)
    bought, at30 = b[0]["held"], b[-1]
    keep = all(str(n) in str(at30["held"]).split(",") for n in range(2, 7))
    return keep and at30["level"] == 30, ("%s: bought as Hardcore: %s; at level %s as Normal: %s" % (
        "hole closed" if keep else "HOLE OPEN", bought, at30["level"], at30["held"]))


def _check_rent_paid(lines):
    r = L._rv(lines, "cr7rentshow")
    if len(r) < 2:
        return False, "no answer from /cr7 rentshow (%d)" % len(r)
    a, b = r[0], r[-1]
    ok = a["mine"] == 1 and a["warnings"] == 0 and a["bank"] == 350 and b["bank"] == 350 and a["daysleft"] != "none" and float(a["daysleft"]) > 6.9
    return ok, "after the week was up: still the owner %s, bank 500 -> %s, paid ahead %s days; a second check took %s more" % (
        "yes" if a["mine"] else "no", a["bank"], a["daysleft"], a["bank"] - b["bank"])


def _check_chest_low(lines):
    go, st = L._rv(lines, "chgo"), L._rv(lines, "chstate")
    if not go or not st:
        return False, "no answer from the test commands (go %d, state %d)" % (len(go), len(st))
    ok = go[0]["chest"] == 1 and go[0]["level"] == 1 and st[0]["first"] == 0 and st[0]["heard"] >= 1
    return ok, "a level %s character used the chest: first reward %s, the locked message naming level 23 heard %s time(s)" % (
        go[0]["level"], st[0]["first"], st[0]["heard"])


def _check_priest(lines):
    h, b, r = L._rv(lines, "cr7holdbless"), L._rv(lines, "cr7bless"), L._rv(lines, "cr7rentshow")
    if not (h and b and r):
        return False, "no answer from the test commands (%d %d %d)" % (len(h), len(b), len(r))
    paid = h[0]["bank"] - r[-1]["bank"]
    held = str(b[-1]["held"])
    ok = paid == 2 * h[0]["one"] and all(str(x) in held for x in range(2, 7))
    return ok, "one prayer costs %s; paid %s (two would be %s, five %s); held after: %s" % (
        h[0]["one"], paid, 2 * h[0]["one"], 5 * h[0]["one"], held)


def _check_houses(lines):
    h = L._rv(lines, "cr7houses")
    if not h:
        return False, "no answer from /cr7 houses"
    f = L.B / "cr7_houses.txt"
    rows = f.read_text().splitlines() if f.exists() else []
    for r in rows:
        print("    house", r)
    return h[0]["withproblems"] == 0, "%s houses checked, %s with a problem (spawn spots read: %s)" % (
        h[0]["houses"], h[0]["withproblems"], h[0]["spawnsread"])


CASES = [
    dict(name="CR7 spell 1: Whirlwind counts with nothing to hit", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/cr7 open 0"), (1, "say", "/cr7 casts whirlwind"), (1, "say", "whirlwind"), (9, "say", "/cr7 mana"),
                  (1, "say", "whirlwind"), (2, "say", "/cr7 casts whirlwind")]], check=_check_counts(2, 0)),
    dict(name="CR7 spell 2: Mana Ward counts in town", voc=1, level=30, stay=3,
         logins=[[(3, "say", "/cr7 temple"), (1, "say", "/cr7 casts mana ward"), (1, "say", "mana ward"), (15, "say", "mana ward"),
                  (2, "say", "/cr7 casts mana ward")]], check=_check_counts(2, 1)),
    dict(name="CR7 spell 3: Mend Other on yourself in town", voc=2, level=30, stay=3,
         logins=[[(3, "say", "/cr7 temple"), (1, "say", "/cr7 casts mend other"), (1, "say", "mend other"), (2, "say", "mend other"),
                  (2, "say", "mend other"), (2, "say", "/cr7 casts mend other")]], check=_check_counts(3, 1)),
    dict(name="CR7 spell 4: Heavy Strike on a friend", voc=4, level=30, stay=3, partner="CR7 spell 4b: the friend",
         logins=[[(3, "say", "/cr7 open 0"), (1, "say", "/cr7 casts heavy strike"), (2, "redfist", ""), (1, "attack", "{partner_id}"),
                  (1, "say", "heavy strike"), (3, "say", "heavy strike"), (3, "say", "heavy strike"), (2, "say", "/cr7 casts heavy strike")]],
         check=_check_friend),
    dict(name="CR7 spell 4b: the friend", voc=4, level=30, stay=16, partner="CR7 spell 4: Heavy Strike on a friend",
         logins=[[(3, "say", "/cr7 open 1"), (1, "say", "/cr7 casts heavy strike"), (13, "say", "/cr7 casts heavy strike")]],
         check=_check_friend_hp),
    dict(name="CR7 room: handing an inn room over to dodge its rent", voc=4, level=30, stay=4, partner="CR7 room b: the taker",
         charname="Housing Keeper",  # letters only: the engine refuses names with digits on a house's guest list
         logins=[[(3, "say", "/hs inside %d" % ROOM), (0.5, "say", "/cr7 guest %d {partner}" % ROOM), (1.5, "say", "/hs where"), (1, "say", "!sellhouse {partner}"), (4, "accept", ""), (3, "say", "/hs save")]],
         check=_check_room),
    dict(name="CR7 room b: the taker", voc=4, level=30, stay=6, partner="CR7 room: handing an inn room over to dodge its rent",
         charname="Housing Guest",
         logins=[[(4, "say", "/cr7 beside {partner}"), (1, "say", "/s0 offer"), (2, "trade", "65535 1 0 3355 0 {partner_id}"), (2, "accept", ""), (5, "say", "/hs house %d" % ROOM)]],
         check=lambda lines: (True, "(the taker's side of the room case)")),
    dict(name="CR7 blessings: bought ones kept at 30 after stepping down to Normal", voc=4, level=29, stay=3,
         logins=[[(3, "say", "/rv mode hardcore"), (1, "say", "/hs gold 50000"), (1, "say", "/hs goto Priest Odran"), (1, "say", "hi"),
                  (2, "npc", "blessings"), (2, "npc", "yes"), (2, "say", "/cr7 bless"), (1, "say", "/rv mode normal")],
                 [(3, "say", "/cr7 bless"), (1, "say", "/cr7 levelup"), (2, "say", "/cr7 bless")]], check=_check_bless),
    dict(name="CR7 priest: holding three of the five prayers, a level 40 climber pays for the other two", voc=4, level=40, stay=3,
         logins=[[(3, "say", "/hs gold 100000"), (1, "say", "/cr7 holdbless 2,4,6"), (1, "say", "/hs goto Priest Odran"), (1, "say", "hi"),
                  (2, "npc", "blessings"), (2, "npc", "yes"), (2, "say", "/cr7 bless"), (1, "say", "/cr7 rentshow 0")]],
         check=_check_priest),
    dict(name="CR7 rent a: a room whose week is up is paid from the bank, once", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/hs owngold 2202"), (1, "say", "/hs gold 500"), (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentset 2202 0"),
                  (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentshow 2202"), (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentshow 2202")]],
         check=_check_rent_paid),
    dict(name="CR7 rent b: after seven warnings the room is lost", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/hs owngold 2213"), (1, "say", "/hs gold 0"), (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentset 2213 7"),
                  (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentshow 2213")]],
         check=lambda lines: ((lambda r: (bool(r) and r[-1]["owner"] == "nobody", "room 2213's owner after the eighth day: %s" % (
             r[-1]["owner"] if r else "?")))(L._rv(lines, "cr7rentshow")))),
    dict(name="CR7 rent e: an owner is told a few days before the rent is due, and where it is taken from", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/hs owngold 2212"), (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentdue 2212 2"), (1, "say", "/hs inside 2212")],
                 [(0.5, "listen", "{sparfile}.rn is due in about 2 days. Rent is taken from your bank account"), (7, "say", "/ch state old_quarry {sparfile}.rn"),
                  (1, "say", "/cr7 rentshow 2212")]],
         check=lambda lines: ((lambda st: (bool(st) and st[-1]["heard"] >= 1, "the notice heard at login: %s time(s)" % (
             st[-1]["heard"] if st else "?")))(L._rv(lines, "chstate")))),
    dict(name="CR7 rent c: a room left three warnings behind, before a restart", voc=4, level=30, stay=3, charname="Rent Keeper",
         logins=[[(3, "say", "/hs owngold 2203"), (1, "say", "/hs gold 0"), (1, "say", "/cr7 renttick"), (1, "say", "/cr7 rentset 2203 3"),
                  (1, "say", "/hs save")]], check=lambda lines: (True, "(set up for rent d)")),
    dict(name="CR7 rent d: after the restart the warnings are still there", voc=4, level=30, stay=3, after=True,
         logins=[[(40, "say", "/cr7 rentshow 2203")]],
         check=lambda lines: ((lambda r: (bool(r) and r[-1]["owner"] == "Rent_Keeper" and r[-1]["warnings"] in (3, 4),
                                          "room 2203: owner %s, rent warnings %s kept across the restart (set to 3; a rent check in a case run "
                                          "at the same time may add one, and the engine alone would have cleared them to 0)" % (
                                              r[-1]["owner"] if r else "?", r[-1]["warnings"] if r else "?")))(L._rv(lines, "cr7rentshow")))),
    dict(name="CR7 houses: every house's door, outside tile, sale, inside tiles and nearby spawns", voc=4, level=30, stay=8,
         logins=[[(3, "say", "/cr7 houses cr7_houses.txt")]], check=_check_houses),
    dict(name="CR7 room: Millcross Inn room 1 can be rented with !buyhouse", voc=4, level=30, stay=3,
         logins=[[(3, "say", "/hs gold 100000"), (1, "say", "/hs facedoor 2211"), (1, "say", "!buyhouse"), (2, "say", "/hs house 2211")]],
         check=lambda lines: ((lambda h: (bool(h) and h[-1]["owner"] == 1, "room 2211 owned after !buyhouse: %s" % (
             "yes" if h and h[-1]["owner"] == 1 else "no")))(L._hs(lines, "house")))),
    dict(name="CR7 chest a: a level 1 character is refused at the Old Quarry's chest (level 23-30)", voc=4, level=1, stay=3,
         logins=[[(3, "say", "/ch go old_quarry {sparfile}.u keep"), (1, "listen", "{sparfile}.no lock is beyond you yet: it opens for climbers of level 23"),
                  (1, "usefile", "{sparfile}.u"), (2, "say", "/ch state old_quarry {sparfile}.no")]], check=_check_chest_low),
    dict(name="CR7 chest b: a level 23 character is paid at the same chest", voc=4, level=23, stay=3,
         logins=L._ch_logins("old_quarry"), check=L._check_ch),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    a = ap.parse_args()
    cases = [c for c in CASES if (not a.only and not c.get("after")) or (a.only and a.only.lower() in c["name"].lower())]
    room = [c for c in cases if c["name"].startswith(("CR7 room: handing", "CR7 room b"))]
    orig = L.Server

    class PreServer(orig):  # the room's overdue rent is set in the database before the server starts (and pays rent)
        def __init__(self, *args, **kw):
            if len(room) == 2:
                _room_prep([room[0]["char"], room[1]["char"]])
            super().__init__(*args, **kw)

        def stop(self):
            super().stop()
            time.sleep(2)
            if len(room) == 2:
                STATE["room"] = _room_state(room[1]["char"])

    L.Server = PreServer
    L.REVIEW_CASES = cases
    ok = asyncio.run(L.review_test())
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
