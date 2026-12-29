"""The guided play test: a tester follows written directions, one after another, and each is marked worked or did not work.
(Jay, 2026-12-28: "i think it would be best to give them written directions. i dont care if that means they dont act like
they are new. ill be the new person testing the game. i just need to make sure the systems that are in place work and
function the way we hope they will". The roaming night run stays as it is; this one stands beside it.)

    python tools/nightrun/night.py guided [--hours 7] [--only id,id] [--part town|errands|fights|floor2] [--here]
    python tools/nightrun/night.py guided list          the written directions (docs/playtests/GUIDED_TEST.md)
    python tools/nightrun/night.py run ... --guided     both at once: four roaming testers and this one, one night server

One character at a time ("Pilot Proof"), so it costs one more game client. Two kinds of direction:
- the town round (STEPS below): one prepared level 20 Vanguard walks Hearthgate and does what a player does there; a
  direction is a walk, something said or used, and what the game must answer;
- the proofs (prove.py), each a direction of its own from a prepared state: fights, dying, quests, tiers, Floor 2.
Nothing here uses a test command. A direction that does not work is tried once more before it is called broken.
Report: docs/playtests/guided/<date>.md; pictures of what did not work stay in .local/nightrun/guided/<date_time>/.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import threading
import time
from pathlib import Path

import client as NC

ROOT = NC.ROOT
PAGE = ROOT / "docs" / "playtests" / "GUIDED_TEST.md"
REPORTS = ROOT / "docs" / "playtests" / "guided"
RUNS = NC.OUT / "guided"
STOP = NC.OUT / "STOP"
VOICES: set = set()
STOP_GUIDED = NC.OUT / "STOP_GUIDED"          # the roaming run it stands beside has ended

EMBER, BLANK_RUNE = 9636, 3147


# ------------------------------------------------------------------------------------------------ what a direction does
def voices():
    """What people call out by themselves now and then: never an answer."""
    if not VOICES:
        for f in (NC.ROOT / "server" / "data-spirebound" / "npc").rglob("*.lua"):
            for block in re.findall(r'npcConfig\.voices = \{(.*?)(?:\n\}|\} \}\n)', f.read_text(encoding="utf-8") + "\n", re.S):
                VOICES.update(re.findall(r'text = "([^"]+)', block))
    return VOICES


def talk(who, words, answer):
    """Walk to someone, say hi and the words; the answer must be heard."""
    def go(t):
        said = t.npc_talk(who, list(words), f"guided: {who}")
        # (2026-12-28: Ascendant Veyra said hello and goodbye and nothing between, and it passed) the hello and the
        # goodbye are not the answer
        lines = [x.strip() for x in said.split(who + ": ") if x.strip() and x.strip() not in voices()]
        reply = " ".join(lines[1:-1])
        return bool(re.search(answer, reply, re.I)), reply or (f"{who} said only: {said}" if said else f"{who} said nothing")
    return go


def greet(who, answer):
    """Walk to someone and say hi: the hello itself is what is checked."""
    def go(t):
        said = t.npc_talk(who, [], f"guided: {who}")
        return bool(re.search(answer, said, re.I)), said or f"{who} said nothing"
    return go


def command(text, answer):
    """Type a command; the answer may be a chat line or a window."""
    def go(t):
        st = t.play([{"do": "closeui"}, {"do": "say", "text": text}, {"do": "wait", "seconds": 3}, {"do": "closeui"},
                     {"do": "wait", "seconds": 1}], f"guided: {text}")
        said = " | ".join(t.messages(st))
        return bool(re.search(answer, said, re.I)), said or "nothing was answered"
    return go


def use(point, at, answer):
    """Walk beside a thing in the world and use it."""
    def go(t):
        import head as HD
        spot = at(HD.wp()[point]) if callable(at) else HD.wp()[point]
        t.walk(HD.PP.beside(spot), label=f"guided: to {point}")
        st = t.play([{"do": "closeui"}, {"do": "use", "at": list(spot)}, {"do": "wait", "seconds": 2}, {"do": "closeui"},
                     {"do": "wait", "seconds": 1}], f"guided: use {point}")
        said = " | ".join(t.messages(st))
        return bool(re.search(answer, said, re.I)), said or "nothing was answered"
    return go


def login_gift(t):
    """The daily reward is paid once per account and day (the game's day, counted in UTC: scripts/spirebound/daily.lua).
    A second round on the same day must NOT be paid again."""
    import prove as PV
    said = " | ".join(m for m in t.heard_log() if "welcome back" in m)
    mark, today = RUNS / "daily_paid.txt", str(int(time.time() // 86400))
    paid = mark.exists() and mark.read_text().strip() == today
    if not paid:                                 # collected by another test character of the account
        row = NC.sql("SELECT MAX(timestamp) FROM kv_store WHERE key_name = CONCAT('account.', (SELECT id FROM accounts WHERE "
                     f"name = '{PV.ACCOUNT}'), '.spirebound-daily.daily_last')")
        when = row[0][0] if row and row[0] else ""
        paid = when.isdigit() and int(when) / 1000 >= int(today) * 86400
    if "gold" in said:
        again = mark.exists() and mark.read_text().strip() == today
        mark.write_text(today)
        return not again, ("PAID TWICE ON ONE DAY: " if again else "") + said
    if paid:
        return True, "already collected today by this account, and not paid a second time"
    return False, "no daily reward line after logging in"


def buy(who, name, item, n):
    def go(t):
        import head as HD
        before = HD.count(t.st, (item,))
        pos = HD.npc_named(who)
        t.to_npc(pos, f"to {who}", who)
        st = t.play([{"do": "trade", "buy": [[name, n]], "sell": []}, {"do": "wait", "seconds": 2}], f"guided: buy {name}")
        got = HD.count(st, (item,)) - before
        return got == n, f"{name}s in the bag: {before} before, {before + got} after buying {n}"
    return go


def craft(who, name, item, n):
    """Ask a crafter for something by its name: the goods must be in the bag and the materials gone."""
    def go(t):
        import head as HD
        need = MATERIALS[name]
        t.play([{"do": "wait", "seconds": 1}], "guided: the bag before")
        before, had = HD.count(t.st, (item,)), [HD.count(t.st, (i,)) for i, _ in need]
        said = t.npc_talk(who, ["craft", name], f"guided: craft {name}")
        st = t.play([{"do": "wait", "seconds": 2}], "guided: the bag after")
        got, used = HD.count(st, (item,)) - before, [h - HD.count(st, (i,)) for h, (i, _) in zip(had, need)]
        return got == n and used == [k for _, k in need], f"made {got} of {n}; materials used {used}; the answer: {said[-200:]}"
    return go


def errand(who, item, n, thanks):
    """Bring a keeper of the waiting quarter what the errand asks for."""
    def go(t):
        import head as HD
        before = HD.count(t.st, (item,))
        said = t.npc_talk(who, ["errand", "yes"], f"guided: {who}'s errand")
        used = before - HD.count(t.play([{"do": "wait", "seconds": 2}], "guided: the bag after"), (item,))
        return used == n and thanks in said, f"{used} of {n} handed over; the answer: {said[-220:]}"
    return go


def coach(who, town, point):
    def go(t):
        import head as HD
        said = t.npc_talk(who, [town, "yes"], f"guided: coach to {town}")
        t.play([{"do": "wait", "seconds": 2}], "guided: after the ride")
        here, want = HD.here(t.st), HD.wp()[point]
        there = here[2] == want[2] and max(abs(here[0] - want[0]), abs(here[1] - want[1])) <= 8
        return there, f"now at {here}, the {town.capitalize()} stop is at {tuple(want)}; he said: {said[-160:]}"
    return go


def light_beacon(t):
    import head as HD
    before = HD.count(t.st, (EMBER,))
    for bowl in (2, 3, 4, 1):                    # a bowl another climber lit still burns: take the next one
        spot = HD.wp()[f"beacon_1_{bowl}"]
        t.walk(HD.PP.beside(spot), label="guided: to the Beacon")
        st = t.play([{"do": "use", "at": list(spot)}, {"do": "wait", "seconds": 3}], "guided: light a fire bowl")
        said = " | ".join(t.messages(st))
        if "This fire burns" not in said:
            break
    after = HD.count(t.play([{"do": "wait", "seconds": 2}], "guided: the bag after"), (EMBER,))
    lit = re.search(r"\((\d) of 4 fires lit\)", said)
    return before > after and bool(lit) and int(lit.group(1)) > 0, f"Beacon Embers {before} before, {after} after; the game said: {said[:200] or 'nothing'}"


def language(t):
    ok1, a = command("!language es", r"Language set to|Idioma|Español")(t)
    ok2, b = command("!language en", r"Language set to English|English")(t)
    return ok1 and ok2, f"{a[:120]} / {b[:120]}"


def lfg(t):
    """The switch goes both ways, whichever way it stood."""
    a, b = command("!lfg", r"")(t)[1], command("!lfg", r"")(t)[1]
    on = [("now listed as looking" in x) for x in (a, b)]
    return on[0] != on[1] and "nothing was answered" not in (a, b), f"{a[:150]} / {b[:150]}"


# ------------------------------------------------------------------------------------------------ the written directions
# id, what to do, what should happen, how it is played
STEPS = [
    ("daily", "Log in for the first time today.", "The daily reward is paid: gold and potions.", login_gift),
    ("upgrade", "Type !upgrade.", "It names your next upgrade.", command("!upgrade", r"Next:|window: .*(tier|weapon)")),
    ("hunt", "Type !hunt.", "It sends you to a hunting ground for your level.", command("!hunt", r"level|hunt")),
    ("spells", "Type !spells.", "A list of your class's spells opens.", command("!spells", r"Spells unlock by level")),
    ("style", "Type !style.", "Your style tree is shown.", command("!style", r"style")),
    ("guide", "Type !guide.", "The starter letter opens.", command("!guide", r"window: \S+")),
    ("top", "Type !top.", "The list of top climbers opens.", command("!top", r"Top climbers")),
    ("path", "Type !path.", "The Season Path opens with your points.", command("!path", r"Season Path")),
    ("chronicle", "Type !chronicle.", "Your Chronicle opens.", command("!chronicle", r"window: ")),
    ("bestiary", "Type !bestiary.", "It counts your Floor 1 monsters.", command("!bestiary", r"bestiary: \d+ of \d+")),
    ("finds", "Type !finds.", "Your discoveries open.", command("!finds", r"Discoveries .*found")),
    ("title", "Type !title.", "It lists your titles, or says you have none.", command("!title", r"title")),
    ("rules", "Type !rules.", "The rules open.", command("!rules", r"window: \S+")),
    ("memorial", "Type !memorial.", "The Memorial opens.", command("!memorial", r"The Memorial")),
    ("taskshop", "Type !taskshop.", "The task point shop opens.", command("!taskshop", r"Task point shop")),
    ("language", "Switch the game to Spanish and back to English.", "Both switches are confirmed.", language),
    ("report", "Report a made-up player for blocking a cave.", "The report gets a number.",
     command("!report Nobody Atall, guided test: please ignore", r"report is number \d+")),
    ("petition", "Send the Arbiter a wish.", "It is recorded.", command("!petition a wish: more benches in the plaza (guided test)", r"Recorded")),
    ("healer", "Ask Priest Odran to heal you.", "He heals you, or says you are not hurt.", talk("Priest Odran", ["heal"], r"whole again|not hurt")),
    ("blessings", "Ask Priest Odran for blessings.", "He names their price, or says you need none yet.", talk("Priest Odran", ["blessings"], r"gold|prayer|bless")),
    ("bless_free", "Below level 30, type !bless.", "It says you have them all: they are free below 30.", command("!bless", r"already carry every blessing")),
    ("runes", "Buy two blank runes from Runewright Mael.", "Two runes are in your bag.", buy("Runewright Mael", "blank rune", BLANK_RUNE, 2)),
    ("tailor", "Buy a bag from Tailor Quill.", "The bag is yours.", buy("Tailor Quill", "bag", 2853, 1)),
    ("quartermaster", "Buy five mana potions from Quartermaster Bryn.", "Five more potions are in your bag.", buy("Quartermaster Bryn", "mana potion", 268, 5)),
    ("promotion", "At level 20, ask Ascendant Veyra to be promoted, and pay.", "You are promoted.", talk("Ascendant Veyra", ["promoted", "yes"], r"It is done. You are now")),
    ("bounty", "Ask Bounty Warden Cass what she does.", "She explains bounties.", talk("Bounty Warden Cass", ["bounty"], r"one line")),
    ("guild", "Ask Guildwarden Sela which guilds are recruiting.", "She answers.", talk("Guildwarden Sela", ["recruiting"], r"\w+")),
    ("post", "Say hi to Postmaster Hobb.", "He explains parcels.", greet("Postmaster Hobb", r"parcel|letter|mail")),
    ("houses", "Say hi to Housewright Orla.", "She explains house furniture.", greet("Housewright Orla", r"house|furniture|kit")),
    ("archivist", "Ask Archivist Maren about the First Climb.", "She tells the story or offers a quest.", talk("Archivist Maren", ["first climb"], r"First Climb|Monument")),
    ("board", "Read the Company Board in the plaza.", "It opens.", use("company_board", None, r"Company|window|companion")),
    ("works", "Read the Town Works board in the plaza.", "It shows the town's project.", use("works_board", None, r"\w+ .*(works|project|bridge|give|gold)")),
    ("notice", "Read the notice board in the plaza.", "Today's notices open.", use("hearth_notice_board", None, r"window: \S+")),
    ("monument", "Read the Monument.", "Its text opens.", use("monument", lambda m: (m[0], m[1] - 1, m[2]), r"window: \S+")),
    ("beacon", "Light a fire bowl at the Beacon with a Beacon Ember.", "The Ember is used up and the bowl burns.", light_beacon),
    ("beacon_status", "Type !beacon.", "It says which fires burn.", command("!beacon", r"Beacon: (?!dark)")),
    ("broker", "Say hi to Broker Nell.", "She explains the market.", greet("Broker Nell", r"market")),
    ("rumour", "Ask Innkeeper Roan for a rumour.", "He tells one, or says to come back later.", talk("Innkeeper Roan", ["rumour"], r"\w+ \w+ \w+")),
    ("cooking", "Type !cooking.", "The cooking window opens.", command("!cooking", r"window: |Cooking")),
    ("camp_status", "Type !camp.", "It shows how the Stair Camp is doing.", command("!camp", r"window: \S+")),
    ("dusk_status", "At level 20, type !dusk.", "It says from which level Dusk writs open.", command("!dusk", r"Dusk writs open at level|window: ")),
    ("pvp", "Type !pvp.", "It says who can fight you.", command("!pvp", r"level \d+")),
    ("lfg", "Type !lfg twice.", "You are listed as looking for a guild, then taken off again.", lfg),
    ("mentor", "Alone, type !mentor.", "It says Mentor mode is for parties.", command("!mentor", r"Mentor mode is for parties")),
    ("ledger", "Type !ledger.", "The Arbiter's ledger opens.", command("!ledger", r"window: \S+")),
    ("camp", "Walk to the Stair Camp and ask Quartermaster Reyne about the camp.", "She tells how the camp is doing.", talk("Quartermaster Reyne", ["camp"], r"camp")),
    ("coach_out", "Take Coachman Ferro's coach to Millcross.", "You stand at the Millcross stop.", coach("Coachman Ferro", "millcross", "carriage_millcross")),
    ("inn", "Ask Innkeeper Bess in Millcross where to hunt.", "She names a ground.", talk("Innkeeper Bess", ["hunt"], r"level|hunt")),
    ("agna", "Ask Miller Agna for work.", "She offers a quest, or says she has none for you.", talk("Miller Agna", ["quest"], r"quest|work|yes")),
    ("coach_back", "Take Coachwoman Dara's coach home.", "You stand at the Hearthgate stop.", coach("Coachwoman Dara", "hearthgate", "carriage_hearthgate")),
]

# a second character, with a hunter's materials in the bag: the crafters and the keepers of the waiting quarter
MATERIALS = {"strong health potions": ((5902, 4), (3738, 2)), "strong mana potions": ((9640, 4), (30975, 2)),
             "blank runes": ((3033, 2),), "sniper arrows": ((5879, 3), (5897, 2)), "piercing bolts": ((11492, 3), (5880, 2))}
ERRANDS = ((3582, 10), (5897, 5), (11492, 3), (5880, 10))
SUPPLIES = [
    ("craft_health", "Have Alchemist Ivo make strong health potions from your materials.", "Five potions are made and the materials are gone.", craft("Alchemist Ivo", "strong health potions", 236, 5)),
    ("craft_mana", "Have Alchemist Ivo make strong mana potions from your materials.", "Five potions are made and the materials are gone.", craft("Alchemist Ivo", "strong mana potions", 237, 5)),
    ("craft_runes", "Have Runewright Mael make blank runes from your materials.", "Twenty runes are made and the materials are gone.", craft("Runewright Mael", "blank runes", BLANK_RUNE, 20)),
    ("craft_arrows", "Have Fletcher Tamsin make sniper arrows from your materials.", "Fifty arrows are made and the materials are gone.", craft("Fletcher Tamsin", "sniper arrows", 7364, 50)),
    ("craft_bolts", "Have Fletcher Tamsin make piercing bolts from your materials.", "Fifty bolts are made and the materials are gone.", craft("Fletcher Tamsin", "piercing bolts", 7363, 50)),
    ("keeper_stable", "Do Stablemaster Odell's errand: ten pieces of ham.", "He takes them and thanks you with a title.", errand("Stablemaster Odell", 3582, 10, "Stablehand of Hearthgate")),
    ("keeper_kennel", "Do Kennelwarden Isla's errand: five wolf paws.", "They are taken and you get a title.", errand("Kennelwarden Isla", 5897, 5, "Friend of the Kennel")),
    ("keeper_harbour", "Do Harbour-master Corlo's errand: three rope belts.", "They are taken and you get a title.", errand("Harbour-master Corlo", 11492, 3, "Dry-Dock Sailor")),
    ("keeper_forge", "Do Forgemistress Brannagh's errand: ten pieces of iron ore.", "They are taken and you get a title.", errand("Forgemistress Brannagh", 5880, 10, "Keeper of the Cold Forge")),
]


def supplies():
    """Everything SUPPLIES uses up, added together per item."""
    out = {}
    for i, n in [x for m in MATERIALS.values() for x in m] + list(ERRANDS):
        out[i] = out.get(i, 0) + n
    return tuple(out.items())


# the proofs as directions: name -> (part, what to do, what should happen)
PROOFS = {
    "yard": ("errands", "Start a new character and go through the Arrival Yard and the Proving.", "It reaches Hearthgate with a class."),
    "weapon10": ("errands", "At level 10, ask Captain Dorrow for a weapon.", "He gives your class's weapon."),
    "resupply": ("errands", "Run out of potions, walk to town and buy more.", "The bag is full enough for the next hunt."),
    "sell_bank": ("errands", "Sell your loot and bank the gold.", "The loot is gone and the gold is in the bank."),
    "tier": ("errands", "Upgrade your weapon a tier with Weaponsmith Garrick.", "The weapon is one tier higher."),
    "quest_step": ("errands", "Follow your quest's next step.", "The next step comes up."),
    "gold_change": ("errands", "Right-click 100 gold coins.", "They become a platinum coin."),
    "gold_selfuse": ("errands", "Right-click a platinum coin.", "It changes on the spot."),
    "found_weapon": ("errands", "Pick up a better weapon.", "You put it on."),
    "bless": ("errands", "At level 30, say !bless.", "You carry them."),
    "gear_rod": ("errands", "As a Mystic, compare rods.", "The better one is worn."),
    "cook": ("errands", "Cook raw meat at the inn's oven and eat it.", "A Seared Meat is cooked and eaten."),
    "junk": ("errands", "Tidy a full bag.", "Only worthless things are dropped."),
    "fill_up": ("errands", "Fill the bag with potions to its limit.", "It carries as many as it can and still has room for loot."),
    "chest": ("fights", "Open a hunting ground's chest.", "The gold and the Hearth Shard are yours."),
    "task": ("fights", "Take a hunting task, finish it and hand it in.", "You are paid."),
    "quest_level": ("fights", "Take a quest for your level, hunt it out and report it.", "It is done and rewarded."),
    "ground_choice": ("fights", "At level 20, hunt where your level fits.", "You gain experience there."),
    "give_up": ("fights", "Leave a ground that killed you twice.", "You hunt somewhere else."),
    "attack_one": ("fights", "Fight single monsters as an Arcanist.", "Attack spells are used and they die."),
    "attack_three": ("fights", "Fight three monsters at once.", "Area spells are used."),
    "area_mana": ("fights", "Fight groups without wasting mana.", "Area spells only when they pay."),
    "heal": ("fights", "Get hurt in a fight.", "Healing spells and potions save you."),
    "heal_marks": ("fights", "Heal at the right moments.", "At the health marks you chose."),
    "potion_look": ("fights", "Drink potions in a fight.", "At the health marks you chose."),
    "stand": ("fights", "Stand your ground as a fighter.", "You do not run in circles."),
    "pinned": ("fights", "Get surrounded in the wasp tunnel.", "You fight your way out and walk home."),
    "companions": ("fights", "Hire two companions and take them into a cave.", "They come along and fight."),
    "own_ranger": ("fights", "Hunt with a Ranger's own bow.", "It shoots and kills."),
    "own_crossbow": ("fights", "Hunt with a crossbow.", "It shoots and kills."),
    "own_caster": ("fights", "Hunt with a caster's own wand.", "It fires and kills."),
    "rotation_vanguard": ("fights", "Hunt a lap as a Vanguard.", "All its attack spells do damage."),
    "rotation_ranger": ("fights", "Hunt a lap as a Ranger.", "All its attack spells do damage."),
    "rotation_arcanist": ("fights", "Hunt a lap as an Arcanist.", "All its attack spells do damage."),
    "rotation_mystic": ("fights", "Hunt a lap as a Mystic.", "All its attack spells do damage."),
    "death_young": ("errands", "Die at a low level.", "You wake in the temple with your things."),
    "death_30": ("errands", "Die at level 30.", "You lose what the rules say and no more."),
    "f2_arrival": ("floor2", "Arrive on Floor 2 for the first time.", "You reach Highrest."),
    "f2_town": ("floor2", "Shop and bank in Highrest.", "Both work."),
    "f2_crystal": ("floor2", "Use a Waycrystal.", "It takes you home."),
    "f2_quests": ("floor2", "Ask for work in Highrest.", "You get a quest."),
    "f2_stable": ("floor2", "Visit the Floor 2 stable.", "The keepers answer."),
    "hl19": ("floor2", "Hunt on Floor 2.", "The hunt goes as planned."),
}
PARTS = ("town", "errands", "fights", "floor2")
NOT_DIRECTED = {"party": "needs four players at once: the roaming party run plays it",
                "phases": "how the roaming testers decide, not something a player does",
                "f2_choice": "how the roaming testers decide, not something a player does",
                "f2_no_boss": "how the roaming testers decide, not something a player does"}


def directions():
    """Every direction in the order it is played: (id, part, what to do, what should happen)."""
    out = [(i, "town", do, want) for i, do, want, _ in STEPS + SUPPLIES]
    return out + [(n, p, do, want) for part in PARTS for n, (p, do, want) in PROOFS.items() if p == part]


def write_page():
    names = {"town": "Around town", "errands": "Errands, gear and dying", "fights": "Fights and hunting", "floor2": "Floor 2"}
    L = ["# The guided play test: the written directions", "",
         "A tester follows these one by one, every guided night, and marks each one worked or did not work. The results are in "
         "`docs/playtests/guided/`. This page is made by `python tools/nightrun/night.py guided list`; the directions "
         "themselves live in `tools/nightrun/guided.py`.", ""]
    for part in PARTS:
        L += [f"## {names[part]}", "", "| | What the tester does | What should happen |", "|---|---|---|"]
        L += [f"| {n} | {do} | {want} |" for n, (_i, _p, do, want) in enumerate([d for d in directions() if d[1] == part], 1)] + [""]
    PAGE.write_text("\n".join(L), encoding="utf-8", newline="\n")
    return PAGE


def selftest():
    import prove as PV
    import head as HD
    ids = [d[0] for d in directions()]
    bad = [f"{n}: no such proof" for n in PROOFS if n not in PV.PROOFS]
    bad += [f"{n}: a proof with no written direction" for n in PV.PROOFS if n not in PROOFS and n not in NOT_DIRECTED]
    bad += [f"{i}: used twice" for i in set(ids) if ids.count(i) > 1]
    bad += [f"{p}: not on the map" for p in ("company_board", "works_board", "hearth_notice_board", "monument", "beacon_1_2",
                                            "carriage_millcross", "carriage_hearthgate") if p not in HD.wp()]
    text = Path(__file__).read_text(encoding="utf-8")
    people = set(re.findall(r'(?:talk|buy|coach|greet|craft|errand)\("([A-Z][^"]+)"', text))
    bad += [f"{w}: not on the town map" for w in people if not HD.npc_named(w)]
    print("nightrun guided selftest:", "ok" if not bad else "FAILED: " + "; ".join(bad))
    return not bad


# ------------------------------------------------------------------------------------------------ playing them
def room_for_both():
    """(enough memory for a fifth game client beside a roaming run?, the reason in words). Windows' own counts."""
    import ctypes

    class MS(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in
                    ("total", "free", "page_total", "page_free", "virt", "virt_free", "ext")]
    m = MS()
    m.n = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    free, spare = m.free / 2 ** 30, m.page_free / 2 ** 30
    # a night client holds about 0.45 GB and asks Windows for 0.6 (measured 2026-12-28)
    ok = free >= 3.0
    return ok, f"{free:.1f} GB of memory free ({spare:.1f} GB more that Windows will hand out); five clients want 3.0"


class Guided:
    def __init__(self, hours, beside):
        self.start, self.end, self.beside = time.time(), time.time() + hours * 3600, beside
        self.out = RUNS / time.strftime("%Y-%m-%d_%H%M")
        self.out.mkdir(parents=True, exist_ok=True)
        self.rows, self.why_stopped, self.tester = [], None, None
        self.lock = threading.Lock()

    def add(self, i, ok, saw, minutes, tries=1):
        d = next(x for x in directions() if x[0] == i)
        self.rows.append(dict(id=i, part=d[1], do=d[2], want=d[3], ok=ok, saw=saw, minutes=round(minutes, 1), tries=tries))
        (self.out / "results.json").write_text(json.dumps(self.rows, indent=1), encoding="utf-8")
        print(f"guided: {i}: {'worked' if ok else 'DID NOT WORK'}" + ("" if ok else f": {saw[:300]}"), flush=True)
        self.report()

    def stopping(self):
        if self.why_stopped:
            return self.why_stopped
        if STOP.exists():
            self.why_stopped = "the stop button was pressed"
        elif STOP_GUIDED.exists():
            self.why_stopped = "the roaming test beside it had ended"
        elif NC.jay_playing():
            self.why_stopped = "Jay opened his own game client"
        elif time.time() >= self.end:
            self.why_stopped = "its time was up"
        return self.why_stopped

    def watch(self):
        """Closes the client mid-direction when it has to stop, so nothing plays on behind Jay's back."""
        while True:
            time.sleep(5)
            why = self.stopping()
            if why:
                self.report()
                for c in list(NC.LIVE):
                    if c.alive():
                        c.stop()
                print(f"guided: stopped: {why}", flush=True)
                os._exit(0)

    def town(self, only):
        """One prepared character does the whole town round in one go, then a second one with a hunter's materials."""
        self.round(STEPS, only, ((EMBER, 1),))
        if not self.stopping():
            self.round(SUPPLIES, only, supplies())

    def round(self, steps, only, add):
        import prove as PV
        todo = [s for s in steps if not only or s[0] in only]
        if not todo:
            return
        # a real level 20 player with money, an Ember for the Beacon, and a daily reward still to come
        PV.prepare("Vanguard", level=20, bank=5000, coins=22000, add=add, clear_loot=True, real=True,
                   kv_delete=("daily_last", "daily_streak"))
        p = PV.Proof("guided_town", "Vanguard")
        try:
            p.start()
            p.t.play([{"do": "wait", "seconds": 6}], "guided: settle in")
            for i, _do, _want, go in todo:
                if self.stopping():
                    return
                t0, ok, saw, tries = time.time(), False, "", 0
                while not ok and tries < 2:
                    tries += 1
                    try:
                        if not p.t.client.alive():
                            p.start()
                            p.t.say("!language en")
                        ok, saw = go(p.t)
                    except Exception as e:
                        ok, saw = False, f"the tester broke off: {type(e).__name__}: {e}"
                        p.t.client.kill()
                if not ok and self.stopping():
                    return                   # cut off by the stop, not broken
                if not ok:
                    self.picture(p, i)
                self.add(i, ok, saw, (time.time() - t0) / 60, tries)
        finally:
            p.stop()

    def picture(self, p, i):
        src = (p.t.st or {}).get("screenshot")
        if src and (NC.write_dir() / src).exists():
            shutil.copyfile(NC.write_dir() / src, self.out / f"{i}.png")

    def proof(self, name):
        import prove as PV
        t0, ok, why = time.time(), False, ""
        for tries in (1, 2):
            ok = PV.run_one(name)
            why = PV.results()[name]["reason"]
            if ok or self.stopping():
                break
        if not ok and self.stopping():
            return
        pic = PV.OUT / f"{name}.png"
        if not ok and pic.exists():
            shutil.copyfile(pic, self.out / f"{name}.png")
        self.add(name, ok, why, (time.time() - t0) / 60, tries)

    def play(self, only, parts):
        import prove as PV
        threading.Thread(target=self.watch, daemon=True).start()
        if "town" in parts:
            self.town(only)
        past = PV.results()
        names = [n for part in PARTS if part in parts for n, (p, _d, _w) in PROOFS.items() if p == part and (not only or n in only)]
        # the ones not played for longest go first, so a night cut short never skips the same ones again
        names.sort(key=lambda n: (past.get(n) or {}).get("at", ""))
        for n in names:
            if self.stopping():
                break
            if self.beside and PROOFS[n][0] == "floor2":
                continue                             # needs the night server restarted with Floor 2 open
            usual = (past.get(n) or {}).get("minutes", 15)
            if time.time() + usual * 60 > self.end:
                continue                             # a shorter one may still fit
            self.proof(n)

    def report(self):
        with self.lock:
            REPORTS.mkdir(parents=True, exist_ok=True)
            bad, good = [r for r in self.rows if not r["ok"]], [r for r in self.rows if r["ok"]]
            played = {r["id"] for r in self.rows}
            left = [d for d in directions() if d[0] not in played]
            L = [f"# Guided play test, {time.strftime('%Y-%m-%d', time.localtime(self.start))}", "",
                 f"{len(good)} of {len(self.rows)} directions worked, in {(time.time() - self.start) / 3600:.1f} hours"
                 + (", beside the roaming testers" if self.beside else "") + f". Game version {Path(NC.FROZEN).name if NC.FROZEN else 'working folder'}."
                 + (f" It stopped because {self.why_stopped}." if self.why_stopped else ""), ""]
            L += ["## Did not work (each tried twice)", ""] + ([f"- **{r['do']}** Should happen: {r['want']} What was seen: {tidy(r['saw'])}" for r in bad] or ["Nothing: every direction played worked."])
            again = [r for r in good if r["tries"] > 1]
            if again:
                L += ["", "## Worked only on the second try", ""] + [f"- {r['do']}" for r in again]
            L += ["", "## Worked", ""] + [f"- {r['do']}" for r in good if r["tries"] == 1]
            if left:
                L += ["", f"## Not played this time ({len(left)})", ""] + [f"- {d[2]}" for d in left]
            (REPORTS / f"{self.out.name}.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
        return REPORTS / f"{self.out.name}.md"


def tidy(s):
    s = re.sub(r"\s*\[prepared on the night server.*", "", str(s), flags=re.S)
    return re.sub(r"\s+", " ", s).replace("|", "/")[:400]


def main(argv, opt):
    if argv and argv[0] == "list":
        print(f"{len(directions())} directions: {write_page()}")
        return 0
    beside, only = "--beside" in argv, opt(argv, "--only")
    hours, part = float(opt(argv, "--hours", 7)), opt(argv, "--part")
    parts = (part,) if part else PARTS
    if NC.jay_playing():
        print("guided: Jay's own game client is open: not starting")
        return 3
    import prove as PV
    if beside:
        PV.SHARED = True                             # the roaming testers play on this server: never restart it
    else:
        STOP.unlink(missing_ok=True)
        STOP_GUIDED.unlink(missing_ok=True)
        print("guided: starting the night server:", NC.server("start"), flush=True)
        NC.setup()
    g = Guided(hours, beside)
    try:
        g.play(only.split(",") if only else None, parts)
    finally:
        print("guided: report", g.report(), flush=True)
    return 0
