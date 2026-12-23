#!/usr/bin/env python3
"""FB2: every Floor 1 and 2 monster that no other test touched, fought by a real character on a test copy (never the
live server). A test character of the monster's level stands in an emptied field, the monster comes out two tiles off
with its health cut (its experience and loot are its own), and the character kills it with its own attack packets and
spells, three times. Each kill is checked: the monster died, everything in its corpse is on its loot table, and the
experience is what tools/balance.py says a kill gives at that level (the stage and the rested-stamina bonus). Reads the
"[LOADTEST] rv fb2..." lines that scripts/spirebound/dev_bestiary.lua writes.

Run on a built test copy with shifted ports and a test database, from its folder:
    MYSQL_DATABASE=<test db> python3 tools/fb2_review.py [--only text]
    python3 tools/fb2_review.py --list      the monsters and the level each is fought at
"""
from __future__ import annotations

import asyncio
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import balance  # noqa: E402

MONSTERS = ROOT / "server" / "data-spirebound" / "monster"

# The monsters, the level a climber meets them at (their ground's band, or the event's level) and why. The companions,
# the Mirror Image and the Ember Sprite are a player's own summons and Patrolman Teodric is an escort: none of them is
# an enemy, and they are played by tools/ai4_review.py and the spell and escort tests.
FOES = [
    ("Meadow Hare", 4, "small game in the starter fields"),
    ("Thistle Hen", 4, "small game"),
    ("Acorn Squirrel", 4, "small game"),
    ("Dapple Fawn", 6, "small game"),
    ("Hedge Hexer", 15, "the Bandit Road's caster"),
    ("Mossback Snapper", 18, "an elite"),
    ("Blackthorn", 20, "an elite"),
    ("The Page-Thief", 20, "the rare thief (its real event is played apart)"),
    ("Prism Shardling", 22, "an elite"),
    ("Stairwarden", 25, "the Stair Camp's sentry"),
    ("Granite Warden", 25, "an elite"),
    ("Iron Shade", 30, "the labyrinth"),
    ("Trap Mimic", 32, "the labyrinth"),
    ("Keep Warden", 38, "the labyrinth"),
    ("Vault Wraith", 40, "the labyrinth"),
    ("Deep Sentinel", 42, "the labyrinth"),
    ("Vault Warden", 45, "the labyrinth's keeper"),
    ("The Dimming Prism", 33, "a Dusk elite (its real event is played apart)"),
    ("The Undermother", 33, "a Dusk elite"),
    ("Old Siltjaw", 33, "a Dusk elite"),
    ("Lanternless Kett", 33, "a Dusk elite"),
    ("Gloamthorn", 33, "a Dusk elite"),
    ("Grulla Fell Pony", 40, "Floor 2's wild herd"),
    ("Red Dun Fell Pony", 40, "Floor 2's wild herd"),
    ("Mesa Wyrmling", 55, "Floor 2's apex"),
]
KILLS = 3
ROUNDS = 14   # seconds of real fighting per kill before /fb2 finish (a cut monster dies well inside it)


def monster_file(name):
    for f in MONSTERS.rglob("*.lua"):
        if f'createMonsterType("{name}")' in f.read_text(encoding="utf-8", errors="replace"):
            return f
    return None


def look(name):
    f = monster_file(name)
    m = f and re.search(r"lookType = (\d+)", f.read_text(encoding="utf-8", errors="replace"))
    return int(m.group(1)) if m else None


def cut_hp(level):
    """Health a level-matched Vanguard with a sword takes down in a few seconds of hits and heavy strikes."""
    return 60 + 6 * level


def expected(raw, level, stamina):
    rested = stamina > balance_rested_minutes()
    return raw * balance.real_stage(level, rested)


def balance_rested_minutes():
    return 39 * 60


def fight(name, level):
    s = [(3, "say", "/s0 arm"), (1, "say", "/uk skill 65 12" if level < 45 else "/uk skill 75 18"), (1, "say", "/fb2 go")]
    for _ in range(KILLS):
        s += [(1, "say", "/fb2 heal"), (1, "say", "/fb2 foe %s %d" % (name, cut_hp(level))), (0.5, "chase", ""),
              (0.5, "attackfile", "{sparfile}")]
        for i in range(ROUNDS):
            s.append((1.0, "say", ("heavy strike", "rending blow")[i % 2] if level >= 8 else "/fb2 read"))
            if i % 4 == 3:
                s += [(0.5, "say", "/fb2 heal"), (0.2, "attackfile", "{sparfile}")]
        s += [(1, "say", "/fb2 read"), (0.5, "say", "/fb2 finish"), (1.0, "say", "/fb2 read"), (0.5, "say", "/fb2 xp")]
    return [s]


def kills(L):
    """Each kill: its foe line, its last read and its experience line, in order."""
    out, cur = [], None
    for w, kv in L:
        if w == "fb2foe":
            cur = {"foe": kv, "reads": [], "xp": None}
            out.append(cur)
        elif cur and w == "fb2read":
            cur["reads"].append(kv)
        elif cur and w == "fb2finish":
            cur["finish"] = kv
        elif cur and w == "fb2xp":
            cur["xp"] = kv
    return out


def check_for(name, level):
    def check(L):
        ks = kills(L)
        notes, ok = [], len(ks) == KILLS
        for k in ks:
            foe, xp = k["foe"], k["xp"] or {}
            last = k["reads"][-1] if k["reads"] else {}
            by_hand = str(k.get("finish", {}).get("needed", "0")) == "0"
            made, dead, read = str(foe.get("made")) == "1", str(last.get("dead")) == "1", str(last.get("read")) == "1"
            outside = str(last.get("outside", "-"))
            raw, gained, stamina = int(foe.get("raw", -1)), int(xp.get("gained", -1)), int(xp.get("stamina", 0))
            want = expected(raw, level, stamina)
            xp_ok = abs(gained - want) <= max(2, want * 0.02)
            this = made and dead and read and outside == "-" and xp_ok
            ok = ok and this
            notes.append("%s%s, loot %s%s, %d experience (balance: %.0f)" % (
                "killed" if dead else "NOT killed", "" if by_hand else " (finished by script)",
                last.get("items", "-") + ("" if str(last.get("extras", "-")) == "-" else " (our scripts' extras: %s)" % last["extras"]),
                "" if outside == "-" else " NOT ON ITS TABLE: " + outside, gained, want))
        if ks and not any(str(k["reads"][-1].get("items", "-")) != "-" for k in ks if k["reads"]):
            notes.append("no loot in %d kills" % len(ks))
        lk = look(name)
        return ok, "look %s; " % lk + "; ".join(notes) if notes else "no fight lines"
    return check


# The Dusk elites through their real event (scripts/spirebound/dusk.lua): the writ bought from Quartermaster Reyne in
# her own words, a pack from the writ's own spawner, and the elite brought out by the writ's own kill count. The one
# shortcut (/fb2 dusk ground): the count starts one short of its 30, so one real Dusk kill brings the elite out.
DUSK = [("The Undermother", "Burrow Hills"), ("Old Siltjaw", "Reedmarsh"), ("Gloamthorn", "Thornsnap Hollow"),
        ("The Dimming Prism", "Shard Fields"), ("Lanternless Kett", "The Bandit Road")]
DUSK_LEVEL = 33


def dusk_steps(title):
    s = [(3, "say", "/s0 arm"), (1, "say", "/uk skill 65 12"), (1, "say", "/fb2 dusk reyne"), (1, "say", "hi"),
         (2, "npc", "dusk"), (2, "npc", title), (2, "npc", "yes"), (1, "npc", "bye"), (2, "say", "/fb2 dusk read"),
         (1, "say", "/fb2 dusk ground"), (0.5, "chase", ""), (0.5, "attackfile", "{sparfile}")]
    for i in range(70):   # the pack, then the elite: the target is renewed every few seconds, the elite first
        s.append((1.0, "say", ("heavy strike", "rending blow")[i % 2]))
        if i % 3 == 2:
            s += [(0.5, "say", "/fb2 heal"), (0.5, "say", "/fb2 dusk target"), (0.3, "attackfile", "{sparfile}")]
        if i % 10 == 9:
            s.append((0.5, "say", "/fb2 dusk read"))
    return [s + [(1, "say", "/fb2 dusk read"), (0.5, "say", "/fb2 dusk finish"), (1.5, "say", "/fb2 dusk read")]]


def dusk_check(elite):
    def check(L):
        reads = [kv for w, kv in L if w == "fb2duskread"]
        targets = [kv for w, kv in L if w == "fb2dusktarget" and str(kv.get("elite")) == "1"]
        if not reads:
            return False, "no reading"
        bought, last = reads[0], reads[-1]
        out_seen = any(str(r["eliteOut"]) == "1" for r in reads)
        named = all(str(t["name"]).replace("_", " ") == elite for t in targets) and bool(targets)
        # the writ closes a minute after its elite falls, so its last reading may show no writ: the Mark is the proof
        down = any(str(r["eliteDead"]) == "1" for r in reads) or int(last["marks"]) >= 1
        ok = str(bought["writ"]) == "1" and out_seen and named and down and int(last["marks"]) >= 1
        return ok, "writ bought: %s (%s); elite out: %s (%s); elite down: %s%s; Dusk Marks %s" % (
            "yes" if str(bought["writ"]) == "1" else "NO", bought["ground"], "yes" if out_seen else "NO",
            targets[0]["name"] if targets else "-", "yes" if down else "NO",
            " (finished by script)" if str(last.get("finished")) == "1" else "", last["marks"])
    return check


# The Page-Thief through its real event, the Arcanist's second addon quest (the Ember Gauntlets, scripts/spirebound/
# addon_hunts.lua): Vesper gives both quests in her own words, the 15 Hedge Hexers are killed inside the Bandit Road
# (by /lt kill, as tools/loadtest.py addon does), and the Page-Thief that the hunt itself brings out is fought with the
# Arcanist's own spells, then reported to Vesper.
def vesper(*words):
    return [(1, "say", "/lt goto Vesper"), (2, "say", "hi")] + [(2, "npc", w) for w in words] + [(1, "npc", "bye")]


def thief_steps():
    s = vesper("outfit", "yes") + [(1, "say", "/lt kill Prism Shardling 1"), (2, "say", "/fb2 quest")]
    s += vesper("report") + vesper("outfit", "yes") + [(1, "say", "/fb2 quest")]
    s += [(1, "say", "/lt goto loop_bandit_road_b"), (1, "say", "/lt kill Hedge Hexer 15"), (5, "say", "/fb2 quest"),
          (1, "say", "/fb2 adopt"), (0.5, "attackfile", "{sparfile}")]
    for i in range(24):
        s.append((1.0, "say", ("ember strike", "volt strike")[i % 2]))
        if i % 3 == 2:
            s += [(0.5, "say", "/fb2 heal"), (0.3, "attackfile", "{sparfile}")]
    s += [(1, "say", "/fb2 read"), (0.5, "say", "/fb2 finish"), (1.5, "say", "/fb2 read"), (0.5, "say", "/fb2 xp")]
    return [s + vesper("report") + [(1, "say", "/fb2 quest")]]


def thief_check(L):
    adopt = [kv for w, kv in L if w == "fb2adopt"]
    reads = [kv for w, kv in L if w == "fb2read"]
    quests = [kv for w, kv in L if w == "fb2quest"]
    if not (adopt and reads and quests):
        return False, "missing lines: %s" % [w for w, _ in L]
    a, last, q = adopt[0], reads[-1], quests[-1]
    came = str(a["out"]) == "1" and str(a["name"]).replace("_", " ") == "The Page-Thief"
    dead, outside = str(last["dead"]) == "1", str(last.get("outside", "-"))
    ok = came and dead and outside == "-" and int(q["arc2"]) == 3   # 3: reported to Vesper, the addon given
    return ok, "the hunt brought out: %s; killed: %s%s; loot %s%s; the Ember Gauntlets quest: %s" % (
        a["name"] if came else "NOTHING", "yes" if dead else "NO", " (finished by script)" if str(last.get("finished")) == "1" else "",
        last.get("items", "-"), "" if outside == "-" else " NOT ON ITS TABLE: " + outside,
        {3: "done, the addon given", 2: "killed, not reported", 1: "taken", 0: "not taken"}.get(int(q["arc2"]), q["arc2"]))


# one at a time (they share the emptied field, and each new foe clears what is around it): a case takes about 80 s
GAP = 95
CASES = [dict(name="FB2 " + n, voc=4, level=lv, stay=3, delay=i * GAP, logins=fight(n, lv), check=check_for(n, lv))
         for i, (n, lv, _w) in enumerate(FOES)]
CASES += [dict(name="FB2DUSK " + e, voc=4, level=DUSK_LEVEL, stay=3, gap_after=150, logins=dusk_steps(t), check=dusk_check(e))
          for e, t in DUSK]
CASES.append(dict(name="FB2THIEF the Page-Thief comes out of its hunt", voc=1, level=26, stay=5, gap_after=150,
                  logins=thief_steps(), check=thief_check))


# Jay, 2026-12-23 ("Yes they should pay xp as well"): a hunting task pays experience on hand-in. A level-12 Mystic
# takes the Meadow Wolf task by naming it to Taskmaster Rhen, has its count set one kill short, kills one real Meadow
# Wolf in the field, walks back to Rhen and says "report": the experience paid must be the task's base experience
# times the level's stage (SpireTasks.experience), with the task's gold and points.
def rhen(*words):
    return [(1, "say", "/fb2 rhen"), (2, "say", "hi")] + [(2, "npc", w) for w in words]


def task_steps():
    s = [(3, "say", "/s0 arm"), (1, "say", "/uk skill 65 12")] + rhen("meadow wolf") + [(1, "npc", "bye"),
         (1, "say", "/fb2 task short"), (1, "say", "/fb2 go"), (1, "say", "/fb2 heal"),
         (1, "say", "/fb2 foe Meadow Wolf 120"), (0.5, "chase", ""), (0.5, "attackfile", "{sparfile}")]
    s += [(1.0, "say", ("heavy strike", "rending blow")[i % 2]) for i in range(8)]
    s += [(1, "say", "/fb2 finish"), (1.5, "say", "/fb2 read"), (0.5, "say", "/fb2 task")]
    s += rhen() + [(1, "say", "/fb2 task mark"), (1, "npc", "report"), (2, "say", "/fb2 task"), (1, "npc", "bye")]
    return [s]


def task_check(L):
    rows = [kv for w, kv in L if w == "fb2task"]
    if len(rows) < 4:
        return False, "missing lines: %s" % [w for w, _ in L]
    took, before, after = rows[0], rows[-2], rows[-1]
    ok = (took["active"] == "t1_meadowwolf" and int(before["kills"]) == int(before["count"])
          and after["active"] == "-" and int(after["gainedxp"]) == int(after["wantxp"]) > 0
          and int(after["gainedgold"]) == int(after["gold"]) and int(after["points"]) > 0)
    return ok, ("took from Rhen: %s; kills before the report %s of %s; paid %s experience (want %s at level %s), "
                "%s gold (want %s), %s task point(s)" % (took["active"], before["kills"], before["count"], after["gainedxp"],
                after["wantxp"], after["level"], after["gainedgold"], after["gold"], after["points"]))


CASES.append(dict(name="TASKXP a hunting task pays experience at Taskmaster Rhen", voc=4, level=12, stay=3,
                  logins=task_steps(), check=task_check))


# Jay, Q170 (2026-12-23): "yes, three dailies total. one at 100, two at 70". Four hand-ins at Rhen in one day (four
# different tasks: each can be done once a day), then the day turns over (the 10:00 save, set back by the test) and a
# fifth: they must pay 100%, 70%, 70%, a fifth, then 100% again of each task's kills' experience, times the stage.
DAILY_RUN = [("field rat", "Field Rat", 40), ("hopper toad", "Hopper Toad", 60), ("sproutling", "Sproutling", 60),
             ("meadow wolf", "Meadow Wolf", 120), ("meadow wasp", "Meadow Wasp", 60)]
DAILY_WANT = [100, 70, 70, 20, 100]


def daily_steps():
    s = [(3, "say", "/s0 arm"), (1, "say", "/uk skill 65 12")]
    for i, (word, name, hp) in enumerate(DAILY_RUN):
        if i == 4:
            s.append((1, "say", "/fb2 task reset"))
        s += rhen(word) + [(1, "npc", "bye"), (1, "say", "/fb2 task short"), (1, "say", "/fb2 go"), (1, "say", "/fb2 heal"),
                           (1, "say", "/fb2 foe %s %d" % (name, hp)), (0.5, "chase", ""), (0.5, "attackfile", "{sparfile}")]
        s += [(1.0, "say", ("heavy strike", "rending blow")[k % 2]) for k in range(5)]
        s += [(1, "say", "/fb2 finish"), (1.5, "say", "/fb2 read")]
        s += rhen() + [(1, "say", "/fb2 task mark"), (1, "npc", "report"), (2, "say", "/fb2 task paid"), (1, "npc", "bye")]
    return [s]


def daily_check(L):
    paid = [kv for w, kv in L if w == "fb2task" and kv.get("active") == "-" and int(kv.get("gainedxp", -1)) >= 0]
    if len(paid) < len(DAILY_RUN):
        return False, "only %d hand-ins read: %s" % (len(paid), [w for w, _ in L][-12:])
    ok, notes = True, []
    for (word, _n, _h), want, kv in zip(DAILY_RUN, DAILY_WANT, paid):
        good = int(kv["share"]) == want and int(kv["gainedxp"]) == int(kv["wantxp"]) > 0
        ok = ok and good
        notes.append("%s %s: hand-in %s paid %s experience (%s%%, want %s%%)" % ("ok" if good else "WRONG", word, kv["nth"],
                                                                                 kv["gainedxp"], kv["share"], want))
    return ok, "; ".join(notes) + "; dailies left after the last: %s" % paid[-1]["left"]


CASES.append(dict(name="TASKDAILY four hand-ins at Rhen in a day, then a new day", voc=4, level=12, stay=3,
                  logins=daily_steps(), check=daily_check))


# J5c (crafting played through its real path): a bot of the crafter's floor walks to each crafter, asks for its list,
# asks for each recipe with an empty bag (refused: nothing made, nothing taken), then with the recipe's materials and fee
# handed over (made: the count, or the addon; the materials and the fee taken). Floor 1's four crafters and Floor 2's
# Quartermaster Tavish, every recipe in SpireCraft.recipes.
CRAFTERS = {"Fletcher Tamsin": ["sniper arrows", "piercing bolts"],
            "Alchemist Ivo": ["strong health potions", "strong mana potions"],
            "Runewright Mael": ["blank runes"],
            "Tailor Quill": ["hunter hat", "hunter cloak"],
            "Quartermaster Tavish": ["onyx arrows", "power bolts", "enchanted spears", "strong health potions",
                                     "strong mana potions", "burst arrows", "horn brew", "crown draught",
                                     "fleece-wrapped spears"]}


def craft_steps(npc, recipes):
    who = npc.replace(" ", "_")
    s = [(3, "say", "/fb2 highrest"), (1, "say", "/lt goto " + npc), (2, "say", "hi " + npc.split()[-1].lower()), (2, "npc", "craft")]
    for r in recipes:
        s += [(1, "say", "/fb2 craft read %s %s" % (who, r)), (2, "npc", r), (1, "say", "/fb2 craft read %s %s" % (who, r)),
              (1, "say", "/fb2 craft give %s %s" % (who, r)), (2, "npc", r), (1.5, "say", "/fb2 craft read %s %s" % (who, r)),
              (0.5, "say", "/fb2 craft done %s %s" % (who, r))]
    return [s + [(1, "npc", "bye")]]


# A climber who can't carry the goods: Alchemist Ivo is asked for strong health potions with the materials and the fee
# in the bag but the bag weighed down (plate armours) until five potions no longer fit. He must refuse and take nothing,
# not drop the potions on the floor at his feet (J5c, 2026-12-23: Tavish did, for three recipes in a row).
def full_steps():
    who, r = "Alchemist_Ivo", "strong health potions"
    return [[(3, "say", "/lt goto Alchemist Ivo"), (2, "say", "hi ivo"), (1, "say", "/fb2 craft read %s %s" % (who, r)),
             (1, "say", "/fb2 craft give %s %s" % (who, r)), (1, "say", "/fb2 craft load %s %s" % (who, r)),
             (2, "npc", r), (1.5, "say", "/fb2 craft read %s %s" % (who, r)), (1, "npc", "bye")]]


def full_check(L):
    rows = [kv for w, kv in L if w == "fb2craft"]
    load = [kv for w, kv in L if w == "fb2craftload"]
    if len(rows) < 3 or not load:
        return False, "missing lines: %s" % [w for w, _ in L]
    last = rows[-1]
    ok = int(last["made"]) == 0 and int(last["taken"]) == 0 and int(last["paid"]) == 0 and int(last["floor"]) == 0
    return ok, "bag weighed down to %s oz free (five potions weigh %s): made %s, %s materials and %s gold taken, %s on the floor" % (
        load[0]["cap"], load[0]["need"], last["made"], last["taken"], last["paid"], last["floor"])


def craft_check(npc, recipes):
    def check(L):
        rows = [kv for w, kv in L if w == "fb2craft"]
        notes, ok = [], len(rows) == 4 * len(recipes)
        for i, r in enumerate(recipes):
            got = rows[4 * i:4 * i + 4]
            if len(got) < 4:
                notes.append("%s: missing lines" % r)
                ok = False
                continue
            refused, made = got[1], got[3]
            fine_refusal = int(refused["made"]) == 0 and int(refused["taken"]) == 0 and int(refused["paid"]) == 0
            if int(made["addon"]) >= 0:
                fine_made = int(made["addon"]) == 1
                what = "the addon" if fine_made else "NO ADDON"
            else:
                fine_made = int(made["made"]) == int(made["want"])
                what = "%s of %s made" % (made["made"], made["want"])
            fine_cost = int(made["taken"]) == int(made["needed"]) and int(made["paid"]) == int(made["fee"])
            ok = ok and fine_refusal and fine_made and fine_cost
            notes.append("%s: empty bag %s; with materials %s, %s of %s materials and %s of %s gold taken" % (
                r, "refused" if fine_refusal else "NOT REFUSED", what, made["taken"], made["needed"], made["paid"], made["fee"]))
        return ok, "; ".join(notes)
    return check


CASES += [dict(name="CRAFT " + npc, voc=4 if npc != "Quartermaster Tavish" else 4, level=20 if npc != "Quartermaster Tavish" else 40,
               stay=3, gap_after=60, logins=craft_steps(npc, rs), check=craft_check(npc, rs)) for npc, rs in CRAFTERS.items()]
CASES.append(dict(name="CRAFT a full bag: the crafter refuses and takes nothing", voc=4, level=20, stay=3, gap_after=60,
                  logins=full_steps(), check=full_check))


def main():
    if "--list" in sys.argv:
        for n, lv, why in FOES:
            f = monster_file(n)
            print("%-20s level %2d  look %-5s %s  (%s)" % (n, lv, look(n), f.relative_to(ROOT) if f else "NO FILE", why))
        return
    import loadtest as LT
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    cases = [c for c in CASES if not only or only.lower() in c["name"].lower()]
    at = 0
    for c in cases:   # the chosen ones one after another, from the start (a Dusk writ runs longer)
        c["delay"] = at
        at += c.get("gap_after", GAP)
    LT.REVIEW_CASES[:] = cases
    asyncio.run(LT.review_test(None))


if __name__ == "__main__":
    main()
