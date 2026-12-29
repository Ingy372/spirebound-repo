"""Every Floor 1 quest and system that no tester had played, each a written direction of its own (roadmap NR19; Jay,
2026-12-28: "assign some bots to test everything that is untested on floor 1").

    python tools/nightrun/night.py quests [--hours 1.2] [--workers 5] [--only id,id] [--here]
    python tools/nightrun/night.py quests list

Several testers at once on one night server, each direction with a character of its own ("Pilot Quest ..."), prepared in
the night server's database while offline: the level, the gear of that level, potions, and which quests came before.
From then on it plays as a player does: it walks to the giver, asks, hunts or uses what the quest names, and reports. No
test command is used. A direction that does not work is tried once more. Report: docs/playtests/guided/<date>_quests.md.
What needs a full party (the Stair Key, the last two chapters, the floor boss) is listed there as not played.
"""
from __future__ import annotations

import os
import queue
import re
import shutil
import threading
import time
from pathlib import Path

import client as NC

ROOT = NC.ROOT
LIB = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
REPORTS = ROOT / "docs" / "playtests" / "guided"
STOP = NC.OUT / "STOP_QUESTS"
ACCOUNTS = ("autopilot", "autopilot4", "autopilot5", "autopilot2", "autopilot3")
LOCK = threading.Lock()                       # one character is prepared at a time
ROD, WORM, WATER = 3483, 3492, (1125, 1213, 7)
MAP, SHOVEL, VAULT_KEY = 5706, 3457, 9172
STACKS = ((266, 100), (266, 100), (268, 100), (268, 100))


# ------------------------------------------------------------------------------------------------ what the game holds
def quest_table():
    """id -> dict(storage, kill, name, giver, thanks) of every Floor 1 quest, read from the quests themselves."""
    out = {}
    text = (LIB / "quests.lua").read_text(encoding="utf-8")
    for b in re.split(r"\n\s*\{ (?=id = \")", text)[1:]:
        f = lambda k: (re.search(k + r' = "((?:[^"\\]|\\.)*)"', b) or [None, None])[1]
        s, k = re.search(r"(?<!\w)storage = (\d+)", b), re.search(r"killStorage = (\d+)", b)
        if s and k:
            out[f("id")] = dict(storage=int(s[1]), kill=int(k[1]), giver=f("giver"), thanks=f("thanks") or "",
                                name=f("name") or "Outfit: " + re.sub("^the ", "", f("addonName") or "").strip())
    for i, b in enumerate(re.findall(r'\{ id = "fc\d", level.*?thanks = "((?:[^"\\]|\\.)*)"',
                                     (LIB / "first_climb.lua").read_text(encoding="utf-8"), re.S), 1):
        out[f"fc{i}"] = dict(storage=51300 + i, kill=51310 + i, giver="Archivist Maren", thanks=b, name=f"The First Climb ({i} of 8)")
    for i, e in enumerate(("e1_shadow", "e2_linnet", "e3_watch"), 1):
        out[e] = dict(storage=51340 + i, kill=51350 + i, giver="Archivist Maren", thanks="", name=f"After the Last Page ({i} of 3)")
    t = (LIB / "tour.lua").read_text(encoding="utf-8")
    out["q1_tour"] = dict(storage=int(re.search(r"\bstorage = (\d+)", t)[1]), kill=int(re.search(r"killStorage = (\d+)", t)[1]),
                          giver="Taskmaster Rhen", thanks="", name="Know Your Town")
    return out


Q = quest_table()


def placed(key):
    """Where the running night server put a quest's object (it says so when it starts)."""
    log = (NC.OUT / "server.log").read_text(encoding="utf-8", errors="replace")
    hits = re.findall(rf"(?:\] |stone of ){re.escape(key)} at \(? ?(\d+), (\d+), (\d+)", log)
    return tuple(map(int, hits[-1])) if hits else None


def set_quests(char, quest, ready=()):
    """Everything before this quest is done; it and what comes after it were never taken."""
    import prove as PV
    pid = NC.sql(f"SELECT id FROM players WHERE name = '{char}'")[0][0]
    keys = [str(x) for q in Q.values() for x in (q["storage"], q["kill"])]
    done = [q["storage"] for i, q in Q.items() if i not in quest and not (i.startswith(("fc", "e")) and i not in ready)]
    PV.mysql(f"DELETE FROM player_storage WHERE player_id={pid} AND player_storage.key IN ({', '.join(keys)}); "
             f"INSERT INTO player_storage VALUES {', '.join(f'({pid}, {s}, 3)' for s in done)}; "
             f"DELETE FROM kv_store WHERE key_name LIKE 'player.{pid}.spirebound-collect%' OR key_name LIKE 'player.{pid}.spirebound-fc%' "
             f"OR key_name LIKE 'player.{pid}.spirebound-dusk%';")


# ------------------------------------------------------------------------------------------------ what a tester does
class Failed(Exception):
    pass


def said_by(t, who, words, label):
    return t.npc_talk(who, list(words), label)


PLAZA = (1230, 1277, 7)


def go_to(t, goal, label):
    """Walk there; from one upper floor to another (Vesper's hall to a hilltop) it is down to the plaza first."""
    import head as HD
    me = HD.here(t.st)
    if me[2] != 7 and me[2] == goal[2] and HD.PP.planner().path(tuple(me), tuple(goal), lim=400, allow_end=True) is None:
        t.walk(PLAZA, label="down to the plaza")
    r = t.walk(goal, label=label)
    for _ in range(3):                             # Thornsnap Hollow's vine walls: through each one that stands in the way
        if not t.vines(goal, [], label):
            break
    return r


def talk_at(t, who, pos, words):
    """Someone who is not on the town map (Fence Marrow, Patrolman Teodric): walk up and talk."""
    go_to(t, near(t, pos), f"to {who}")
    steps = [{"do": "greet", "npc": who, "text": "hi", "within": 3, "timeout": 15}, {"do": "wait", "seconds": 2}]
    for w in words:
        steps += [{"do": "npc", "text": w}, {"do": "wait", "seconds": 2}]
    return " | ".join(t.messages(t.play(steps, f"talk to {who}")))


def near(t, pos):
    """The tile beside something solid that the tester can walk to from where it stands."""
    import head as HD
    me, best = HD.here(t.st), None
    ring = [(pos[0] + dx, pos[1] + dy, pos[2]) for dy in (1, 0, -1) for dx in (0, 1, -1) if dx or dy]
    if me[2] != pos[2]:
        return ring[0]
    for p in ring:
        path = HD.PP.planner().path(tuple(me), p, lim=400, allow_end=False)
        if path is not None and (best is None or len(path) < best[0]):
            best = (len(path), p)
            break
    return best[1] if best else ring[0]


def use_thing(t, pos, wait=2, want=None):
    """Walk beside a thing, use it, and what the game said. (2026-12-28, the third supply stone, twice: the tester ran
    after a rat the moment it clicked, which called its click off) what is near is fought first, and a click counts only
    when the tester stood beside the thing before and after it, or the game answered."""
    import head as HD
    beside = lambda p: p[2] == pos[2] and max(abs(p[0] - pos[0]), abs(p[1] - pos[1])) <= 1
    for _ in range(7):
        go_to(t, near(t, pos), f"to {pos}")
        t.play([{"do": "hunt", "seconds": 6 if beside(HD.here(t.st)) else 12, "radius": 5}], "clear the way")
        if not beside(HD.here(t.st)):
            go_to(t, near(t, pos), f"to {pos}")
        if not beside(HD.here(t.st)):
            continue
        n = len(t.heard_log())
        st = t.play([{"do": "closeui"}, {"do": "use", "at": list(pos), "want": want}, {"do": "wait", "seconds": wait}, {"do": "closeui"}], f"use {pos}")
        fresh = [m for m in t.heard_log()[n:] if not re.match(r"(?:A|An|The|You) .*(?:loses|gained|looted|lose|restored)|Loot of|Attention!|No loot", m)]
        # through a portal or a gate it stands somewhere else, and that is an answer too
        if fresh or beside(HD.here(t.st)) or max(abs(HD.here(t.st)[0] - pos[0]), abs(HD.here(t.st)[1] - pos[1])) > 6 or HD.here(t.st)[2] != pos[2]:
            return " | ".join(t.messages(st))
    raise Failed(f"could not stand beside {pos} and use it: standing at {HD.here(t.st)}")


def heard(t):
    return " | ".join(t.heard_log())


def take(t, quest, word="quest"):
    q = Q[quest]
    for _ in range(3):
        said = said_by(t, q["giver"], [word, "yes"], f"take {q['name']}")
        if "quest log" in said:
            return said
        if "Which kind" in said or "Pick your weapon first" in said:      # Captain Dorrow's barracks weapon comes first
            said_by(t, q["giver"], ["sword", "yes"], "choose the barracks weapon")
    raise Failed(f"{q['giver']} did not give it: {said[-300:] or 'nothing said'}")


def report(t, quest, who=None, thanks=None):
    q = Q[quest]
    xp = t.st.get("experience", 0)
    said = said_by(t, who or q["giver"], ["report"], f"report {q['name']}")
    want = re.split(r"[.!?]", thanks if thanks is not None else q["thanks"])[0].replace('\\"', '"')[:40]
    got = t.st.get("experience", 0) - xp
    if (want and want not in said) or got <= 0:
        raise Failed(f"reported, but {who or q['giver']} said: {said[-260:] or 'nothing'} ({got} experience paid)")
    return f"reported and paid ({got:,} experience)"


def done(t, quest):
    return f"{Q[quest]['name']}" in heard(t) and re.search(re.escape(Q[quest]["name"]) + r"[^|]*: done!", heard(t)) is not None


def hunt_until(t, over, ground=None, spots=(), minutes=20):
    """Hunt a ground's own laps, or stand where a named beast lives, until the quest says it is done."""
    import head as HD
    import prove as PV
    end = time.time() + minutes * 60
    g = next((x for x in HD.grounds() if x["id"] == ground), None)
    while not over():
        if time.time() > end:
            tail = [m for m in t.heard_log() if re.search(r"\d+ of \d+|: \d+/\d+", m)][-3:]
            raise Failed(f"not finished after {minutes} minutes of hunting; deaths {t.total('died')}, kills {t.total('kills')}; last counts: {tail}")
        PV.settled(t)
        if not spots:
            t.hunt_lap(g)
            continue
        for s in spots:
            go_to(t, s, "to where it lives")
            t.play([{"do": "hunt", "seconds": 45, "radius": 7, "home": list(s), "leaveBelow": t.leave_below()}], "hunt there")
            if over():
                break


def kill_quest(quest, ground=None, spots=(), word="quest", minutes=20):
    def go(t):
        take(t, quest, word)
        hunt_until(t, lambda: done(t, quest), ground, spots, minutes)
        return report(t, quest)
    return go


def stones(t):
    take(t, "l1_stones")
    for g in ("wolf_copse", "reed_marsh", "boar_meadow", "shard_fields", "burrow_hills", "thornsnap_hollow"):
        said = use_thing(t, placed("stone_" + g))
        if "builders' stone" not in heard(t):
            raise Failed(f"the stone in {g} at {placed('stone_' + g)} said nothing: {said[-200:]}")
    if not done(t, "l1_stones"):
        raise Failed(f"six stones used, but it is not done: {[m for m in t.heard_log() if 'of 6' in m]}")
    return report(t, "l1_stones")


def sluice(t):
    take(t, "p1_sluice")
    use_thing(t, placed("sluice_hint"))
    b = placed("sluice")
    for i in (1, 2, 0):                       # the carved stone: sun, reed, fish (the levers are fish, sun, reed)
        said = use_thing(t, (b[0] + i, b[1], b[2]))
    if "sluice gate grinds open" not in heard(t):
        raise Failed(f"the levers did not open it: {said[-200:]}")
    return report(t, "p1_sluice")


def flour(who):
    def go(t):
        take(t, "d1_flour")
        if who == "Captain Dorrow":
            return report(t, "d1_flour", who, "Flour! The lads will eat tonight")
        said = talk_at(t, who, placed("marrow"), ["report"])
        if "Nobody misses one sack" not in said:
            raise Failed(f"Fence Marrow said: {said[-250:] or 'nothing'}")
        return "sold to Fence Marrow and paid"
    return go


def escort(t):
    import head as HD
    take(t, "q1_2b")
    said = talk_at(t, "Patrolman Teodric", placed("teodric"), ["follow"])
    if "follows you" not in said + heard(t):
        raise Failed(f"Teodric did not follow: {said[-250:] or 'nothing said'} (standing at {HD.here(t.st)})")
    for _ in range(2):
        try:
            return report(t, "q1_2b")
        except Failed as e:
            why = e
            time.sleep(4)
    raise Failed(f"{why}; Teodric fell: {'has fallen' in heard(t)}")


def story(t, first=1):
    """The first six chapters one after another; how far it came is said."""
    import head as HD
    got = []

    def chapter(n, play, thanks=None):
        try:
            take(t, f"fc{n}")
            play()
            if not done(t, f"fc{n}"):
                raise Failed("its steps were done but the chapter is not: " + str([m for m in t.heard_log() if "First Climb" in m][-2:]))
            report(t, f"fc{n}", thanks=thanks)
            got.append(n)
            t.note(f"STORY chapter {n} handed in")
        except Failed as e:
            raise Failed(f"chapters handed in: {got or 'none'}; stopped at chapter {n}: {e}")

    def one():
        m = HD.wp().get("monument")
        use_thing(t, (m[0], m[1] - 1, m[2]), 3)
        use_thing(t, placed("mark"))

    def two():
        for k in ("tally_west", "tally_south", "tally_east"):
            use_thing(t, placed(k), want=2199)

    def three():
        said_by(t, "Miller Agna", ["climb"], "ask Agna about the climb")
        for _ in range(4):
            use_thing(t, placed("bin"), want=116)
            if done(t, "fc3"):
                return
            t.play([{"do": "hunt", "seconds": 40, "radius": 6}], "the thornsnaps from the bin")

    def four():
        use_thing(t, placed("grave"), want=134)
        use_thing(t, placed("grave"), want=134)

    def five():
        hunt_until(t, lambda: done(t, "fc5"), spots=((1360, 1171, 7), (1363, 1169, 7)), minutes=22)

    def six():
        w = HD.wp()
        spot = next((tuple(v) for k, v in w.items() if k == "oath_order"), None)
        if not spot:
            raise Failed("the tester has no place for the standing order's stone")
        use_thing(t, spot)
        use_thing(t, placed("watchlog"))

    for n, play, thanks in ((1, one, None), (2, two, None), (3, three, None), (4, four, "His pendant"), (5, five, None), (6, six, None)):
        if n >= first:
            chapter(n, play, thanks)
    return f"chapters {first} to 6 handed in"


def dusk(t):
    take(t, "e1_shadow")
    said = said_by(t, "Quartermaster Reyne", ["dusk", "wolf copse", "yes"], "buy a Dusk writ")
    if "After the Last Page" not in heard(t).split(said[-30:])[-1] and "writ" not in said.lower():
        raise Failed(f"no writ: {said[-250:]}")
    hunt_until(t, lambda: done(t, "e1_shadow"), "wolf_copse", minutes=25)
    return report(t, "e1_shadow", thanks="So that is what they faced every evening")


def fishing(t):
    pos = (1122, 1213, 7)
    t.walk(pos, label="to the river")
    for _ in range(6):
        t.play([{"do": "usewith", "id": ROD, "at": list(WATER), "gap": 2.1} for _ in range(20)], "fish")
        h = heard(t)
        if re.search(r"You (caught a|fished up)", h):
            return re.findall(r"You (?:caught a|fished up)[^|]*", h)[0]
    raise Failed(f"nothing landed in 120 casts; bites heard: {heard(t).count('Something is biting')}; last: {t.heard_log()[-4:]}")


def house(t):
    import head as HD
    door = (1250, 1246, 7)                    # Northside 4
    t.walk((1250, 1248, 7), label="to Northside 4")
    t.play([{"do": "walk", "to": list(door), "timeout": 20}], "to its door")
    out = []
    for text, want in (("!buyhouse", "successfully bought this house"), ("!house", r"Northside 4"), ("!trophies", r"Trophy Hall|window: "),
                       ("!openhouse", r"\w+"), ("!leavehouse", r"")):
        if text != "!buyhouse":
            t.play([{"do": "walk", "to": [1250, 1244, 7], "timeout": 20}], "go in")
            here = HD.here(t.st)
            if here[1] > 1245:
                raise Failed(f"bought, but the door would not let its owner in (standing at {here})")
        st = t.play([{"do": "closeui"}, {"do": "say", "text": text}, {"do": "wait", "seconds": 3}, {"do": "closeui"}], text)
        said = " | ".join(t.messages(st))
        out.append(f"{text}: {said[-130:] or 'nothing'}")
        if want and not re.search(want, said):
            raise Failed(" / ".join(out) + f" (standing at {HD.here(t.st)})")
    return " / ".join(out)


def map_line(said):
    """The map's own words, nothing else on the screen (a tester once walked to a ground a loot line had named)."""
    m = re.findall(r"(?:smooth out the tattered map\. |The map reads: \"?)([^:|]+):", said)
    return m[-1] if m else ""


def map_hint(said):
    """("Far" | "Close" | "Very close now", ["south", "west"]) of the newest hint, or ("", [])."""
    m = re.findall(r"(Far to the|Very close now, just to the|Close\. Keep going) ([a-z-]+)\.", said)
    if not m:
        return "", []
    return re.split(r"[.,]| to the", m[-1][0])[0], [w for w in m[-1][1].split("-") if w in ("north", "south", "east", "west")]


def treasure(t):
    import head as HD
    read = lambda: " | ".join(t.messages(t.play([{"do": "useitem", "id": MAP}, {"do": "wait", "seconds": 2}], "read the map")))
    said = read()
    line = map_line(said) or map_line(heard(t))
    g = next((g for g in HD.grounds() if re.sub("^the ", "", g["title"].lower()) in line.lower()), None)
    if not g:
        raise Failed(f"the map's clue names no ground: {said[-300:] or 'nothing said'}")
    t.walk(HD.wp().get(f"loop_{g['id']}_b") or HD.wp()[f"gate_{g['id']}"], label=f"to {g['title']}")
    way = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
    hints = []
    for _ in range(45):
        said = read()
        if "Right here" in said:
            me = HD.here(t.st)
            for dx, dy in [(0, 0)] + [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y]:
                st = t.play([{"do": "usewith", "id": SHOVEL, "at": [me[0] + dx, me[1] + dy, me[2]]}, {"do": "wait", "seconds": 1}], "dig")
                if "You dig up a buried stash" in heard(t):
                    return next(m for m in t.heard_log() if "You dig up a buried stash" in m)
            raise Failed(f"the map says right here at {me}, but the shovel finds nothing")
        near_, dirs = map_hint(said)
        hints.append(said[-60:])
        me, step = HD.here(t.st), {"Very close now": 1, "Close": 4}.get(near_, 11)
        dirs = [way[w] for w in dirs]
        if not dirs:
            t.play([{"do": "hunt", "seconds": 15, "radius": 6}], "clear the way")
            continue
        goal = (me[0] + step * sum(d[0] for d in dirs), me[1] + step * sum(d[1] for d in dirs), 7)
        for r in range(0, 9):
            ring = [(goal[0] + x, goal[1] + y, 7) for x in range(-r, r + 1) for y in range(-r, r + 1) if max(abs(x), abs(y)) == r]
            spot = next((p for p in ring if HD.PP.planner().path(tuple(me), p, lim=120, allow_end=False)), None)
            if spot:
                break
        t.walk(spot or goal, label="follow the map")
        if HD.here(t.st) == me:
            t.play([{"do": "hunt", "seconds": 15, "radius": 6}], "clear the way")
    raise Failed(f"never reached the spot in {g['title']}; last hints {hints[-4:]}")


def sealed_cut(t):
    import head as HD
    for g in ("old_quarry", "fallen_bastion", "shard_fields"):
        said = use_thing(t, placed(g))
        if "mason's mark" not in said + heard(t):
            raise Failed(f"the marked stone in {g} at {placed(g)} gave no rubbing: {said[-200:]}")
    said = use_thing(t, tuple(HD.wp()["sealed_cut_mouth"]), 3)
    if "press the three rubbings" not in said:
        raise Failed(f"the rubble did not open: {said[-250:] or 'nothing said'} (standing at {HD.here(t.st)})")
    return f"three rubbings taken and the rubble let it in (standing at {HD.here(t.st)})"


def vault(t):
    import head as HD
    said = use_thing(t, tuple(HD.wp()["vault_grate"]), 3)
    if "Vault Key turns" not in said:
        raise Failed(f"the grate did not open: {said[-250:] or 'nothing said'} (standing at {HD.here(t.st)})")
    return f"the Vault Key opened the grate (standing at {HD.here(t.st)})"


GOODS, PRICE = 236, 77                        # five strong health potions, at a price nobody else asks


def market_open(t):
    """Open the depot locker in the bank hall, then the market inside it."""
    t.walk((1224, 1279, 6), label="to the depot")
    return [{"do": "closeui"}, {"do": "use", "at": [1224, 1278, 6]}, {"do": "wait", "seconds": 2}]


def offers():
    return NC.sql(f"SELECT o.id, o.amount FROM market_offers o WHERE o.itemtype = {GOODS} AND o.price = {PRICE} AND o.sale = 1")


def market_sell(t):
    # the depot chest holds only its boxes: into the first box; the market stands in the open locker
    t.play(market_open(t) + [{"do": "stow", "id": GOODS, "into": 22797, "inside": 3502}]
           + [{"do": "useitem", "id": 12903}, {"do": "wait", "seconds": 3},
                             {"do": "marketsell", "id": GOODS, "count": 5, "price": PRICE}, {"do": "wait", "seconds": 2}, {"do": "closeui"}], "sell on the market")
    rows = [r for r in offers() if r and r[0]]
    if not rows:
        raise Failed(f"nothing is listed; the game said: {t.heard_log()[-6:]}")
    return f"{rows[-1][1]} strong health potions stand on the market at {PRICE} gold each"


def market_buy(t):
    before = 0
    for _ in range(20):                            # the seller plays at the same time: up to five minutes for its goods
        before = sum(int(r[1]) for r in offers() if len(r) > 1)
        if before:
            break
        t.play([{"do": "wait", "seconds": 15}], "wait for the seller")
    if not before:
        raise Failed("nothing was on sale to buy (the selling direction has to work first)")
    t.play(market_open(t) + [{"do": "useitem", "id": 12903}, {"do": "wait", "seconds": 3}, {"do": "marketbuy", "id": GOODS, "count": 2},
                             {"do": "wait", "seconds": 2}, {"do": "closeui"}], "buy on the market")
    after = sum(int(r[1]) for r in offers() if len(r) > 1)
    if after > before - 2:
        raise Failed(f"{before} on sale before and {after} after buying 2; the game said: {t.heard_log()[-6:]}")
    return f"two bought, {after} left on sale"


def tour(t):
    """Know Your Town: started at a shop, then wherever the game says next, to Rhen, the rats and the way to them. It walks
    to whoever the "Next:" line names, so a line that names nobody, or a stop that says nothing, fails."""
    said = said_by(t, "Merchant Wenna", ["tour"], "ask Wenna for the tour")
    if "Tour of Hearthgate: 1 of 10" not in heard(t):
        raise Failed("Merchant Wenna did not start it: " + (said[-200:] or "nothing said"))
    seen = ["Merchant Wenna"]
    for _ in range(12):
        line = re.findall(r"Tour of Hearthgate: (\d+) of 10\. (?:Next|Last stop): ([A-Z]\w+ [A-Z]\w+)", heard(t))[-1]
        who = line[1]
        if who == "Taskmaster Rhen":
            break
        if who in seen:
            raise Failed(f"{who} is named again after being met")
        said_by(t, who, [], f"tour stop {len(seen) + 1}: {who}")
        seen.append(who)
        if f"Tour of Hearthgate: {len(seen)} of 10" not in heard(t):
            raise Failed(f"{who} did not count as stop {len(seen)}")
    xp = t.st.get("experience", 0)
    said = said_by(t, "Taskmaster Rhen", ["field rat"], "the last stop: Rhen")
    t.play([{"do": "wait", "seconds": 4}], "hear the way")
    got = t.st.get("experience", 0) - xp
    if "You know your town now!" not in heard(t) or got <= 0:
        raise Failed(f"it did not finish at Rhen ({got} experience): " + (said[-260:] or "nothing said"))
    again = said_by(t, "Taskmaster Rhen", ["ratwarren"], "ask the way again")
    if "west" not in again:
        raise Failed("Rhen did not say the way to the Ratwarren: " + again[-200:])
    return f"all ten met in the order the game named, task taken, the way told, {got} experience paid"


# id, what to do, what should happen, class, level, quests left open, how, extra for prepare()
JOBS = [
    ("q1_tour", "Ask Merchant Wenna for the tour, meet everyone the game names, take Field Rat from Rhen and hear the way.", "Vanguard", 5, tour),
    ("q1_3", "Take Millstone from Miller Agna, clear 20 Thornsnaps and report.", "Vanguard", 20, kill_quest("q1_3", "thornsnap_hollow")),
    ("s1_1", "Take Snapper Season from Fisher Corwin, kill 15 Reed Snappers and report.", "Vanguard", 20, kill_quest("s1_1", "reed_marsh")),
    ("q1_6", "Take Quarry Watch from Hunter Brannoch, bring down 10 Ruin Archers and report.", "Vanguard", 28, kill_quest("q1_6", "old_quarry", minutes=25)),
    ("s1_4", "Take Shard Hunt from Hunter Brannoch, kill 20 Field Shardlings and report.", "Mystic", 24, kill_quest("s1_4", "shard_fields")),
    ("story", "Follow The First Climb from chapter 1 to chapter 6 with Archivist Maren.", "Vanguard", 30, story),
    ("s1_2", "Take Mole Hills from Miller Agna, kill 15 Burrow Moles and report.", "Ranger", 18, kill_quest("s1_2", "burrow_hills")),
    ("q1_iron1", "Take Iron for the Stair (1 of 2) from Hunter Brannoch, hunt 25 Burrow Moles and report.", "Vanguard", 18, kill_quest("q1_iron1", "burrow_hills")),
    ("s1_3", "Take The Alpha from Hunter Brannoch, kill a Grey Alpha and report.", "Vanguard", 22, kill_quest("s1_3", spots=((1039, 1282, 6), (1036, 1282, 6)))),
    ("fishing", "Fish in the river by the Fisher's Huts and land a catch.", "Ranger", 20, fishing),
    ("house", "Buy Northside 4 with gold, go in, ask !house, look at the Trophy Hall, open it to visitors, and hand it back.", "Vanguard", 30, house),
    ("treasure", "Read a tattered map, follow its hints and dig up the stash.", "Vanguard", 30, treasure),
    ("p1_sluice", "Take The Old Sluice from Fisher Corwin, read the carved stone, pull the levers and report.", "Ranger", 22, sluice),
    ("d1_flour", "Take Flour for the Gate from Miller Agna and carry it to Captain Dorrow.", "Vanguard", 20, flour("Captain Dorrow")),
    ("d1_flour_b", "Take Flour for the Gate and sell it to Fence Marrow instead.", "Vanguard", 24, flour("Fence Marrow")),
    ("o_van1", "Vanguard's first outfit quest: beat Moonhowl for Captain Dorrow.", "Vanguard", 24, kill_quest("o_van1", spots=((1038, 1269, 7),), word="outfit")),
    ("o_ran1", "Ranger's first outfit quest: beat Blackthorn for Hunter Brannoch.", "Ranger", 24, kill_quest("o_ran1", spots=((1174, 1153, 7),), word="outfit")),
    ("o_mys1", "Mystic's first outfit quest: beat the Mossback Snapper for Fisher Corwin.", "Mystic", 25, kill_quest("o_mys1", spots=((1056, 1366, 7),), word="outfit")),
    ("o_arc1", "Arcanist's first outfit quest: beat the Prism Shardling for Vesper.", "Arcanist", 27, kill_quest("o_arc1", spots=((1378, 1316, 6),), word="outfit")),
    ("l1_stones", "Take The Builders' Stones from Vesper, read all six and report.", "Vanguard", 28, stones),
    ("sealed", "Take the three mason's rubbings and open the Sealed Cut.", "Vanguard", 30, sealed_cut),
    ("vault", "Open the Smugglers' Vault with a Vault Key.", "Vanguard", 30, vault),
    ("q1_2b", "Take The Last of the Patrol, free Teodric and walk him home to Captain Dorrow.", "Vanguard", 32, escort),
    ("o_van2", "Vanguard's second outfit quest: break the Granite Warden.", "Vanguard", 32, kill_quest("o_van2", spots=((1286, 1136, 6),), word="outfit")),
    ("o_mys2", "Mystic's second outfit quest: calm 15 shardlings, then Glasswing.", "Mystic", 28, kill_quest("o_mys2", "shard_fields", word="outfit", minutes=25)),
    ("o_ran2", "Ranger's second outfit quest: drop 15 crossbowmen, then Deadeye Sorrel.", "Ranger", 30, kill_quest("o_ran2", "smugglers_ridge", word="outfit", minutes=25)),
    ("o_arc2", "Arcanist's second outfit quest: bring down 15 hexers, then the Page-Thief.", "Arcanist", 30, kill_quest("o_arc2", spots=((1340, 1177, 8), (1340, 1194, 8), (1340, 1210, 8), (1378, 1203, 8), (1378, 1186, 8), (1358, 1174, 8)), word="outfit", minutes=30)),
    ("market_sell", "Put five strong health potions in the depot and up for sale on the market.", "Vanguard", 30, market_sell),
    ("market_buy", "Buy two of them from the market with another character.", "Vanguard", 30, market_buy),
    ("dusk", "Buy a Dusk writ and finish After the Last Page (1 of 3).", "Vanguard", 40, dusk),
]
PARTY = ["The Stair Key (the Gate Hound and the Stonehorn Ram are party fights)", "The First Climb, chapters 7 and 8 (they need the Stair Key and the Axe-Lord)",
         "The floor boss with a party that earned its key", "After the Last Page, 2 and 3 (one Dusk writ a day)"]
OPEN = {"story": tuple(f"fc{i}" for i in range(1, 9)), "d1_flour_b": ("d1_flour",), "dusk": ("e1_shadow", "e2_linnet", "e3_watch")}
EXTRA = {"fishing": ((ROD, 1), (WORM, 100)), "treasure": ((MAP, 1), (SHOVEL, 1)), "vault": ((VAULT_KEY, 1),), "market_sell": ((236, 5),)}


# ------------------------------------------------------------------------------------------------ the run
class Run:
    def __init__(self, hours, workers, only):
        self.end, self.workers = time.time() + hours * 3600, workers
        self.out = NC.OUT / "quests" / time.strftime("%Y-%m-%d_%H%M")
        self.out.mkdir(parents=True, exist_ok=True)
        self.q, self.rows, self.first = queue.Queue(), {}, {}
        for i, j in enumerate(JOBS):
            if not only or j[0] in only:
                self.q.put((i, j, 1))

    def one(self, worker, i, job, tries):
        import head as HD
        import prove as PV
        import watchdog as WD
        jid, _do, cls, level, play = job
        char, tag = f"Pilot Quest {chr(65 + i // 26)}{chr(97 + i % 26)}{'ab'[tries - 1]}", f"q{worker}"
        out = self.out / f"{jid}_{tries}"
        out.mkdir(parents=True, exist_ok=True)
        HD.CLASSES[tag] = cls
        with LOCK:
            PV.prepare(cls, level=level, add=STACKS + EXTRA.get(jid, ()), drop=PV.POTIONS, clear_loot=True, room=9000,
                       bank=3_000_000 if jid == "house" else 60_000, char=char, account=ACCOUNTS[worker], restart=False, real=True, fight=True)
            set_quests(char, OPEN.get(jid, (jid,)), ready=tuple(f"fc{n}" for n in range(1, 9)) if jid == "dusk" else ())
        t = HD.Tester(tag, char, ACCOUNTS[worker], out, WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log"))
        try:
            t.client.start()
            t.wd.started(t)
            PV.settled(t)
            t.end = min(self.end, time.time() + 45 * 60)
            t.town_due = lambda: None             # potions were handed out: this is about the quest, not shopping
            return True, play(t)
        except Failed as e:
            return False, str(e)
        except HD.StopRun:
            return None, "the time ran out before it was finished"
        except Exception as e:  # noqa: BLE001  a direction that breaks is said, never a silent gap
            return False, f"the tester itself broke: {type(e).__name__}: {e}"
        finally:
            src = (t.st or {}).get("screenshot")
            if src and (NC.write_dir() / src).exists():
                shutil.copyfile(NC.write_dir() / src, out / "end.png")
            try:
                t.client.stop()
            finally:
                t.client.kill()
                t.client.keep_log()

    def work(self, worker):
        time.sleep(worker * 8)
        while time.time() < self.end - 180 and not STOP.exists():
            try:
                i, job, tries = self.q.get_nowait()
            except queue.Empty:
                return
            t0 = time.time()
            try:
                ok, why = self.one(worker, i, job, tries)
            except Exception as e:  # noqa: BLE001
                ok, why = False, f"it could not be prepared: {type(e).__name__}: {e}"
            mins = (time.time() - t0) / 60
            print(f"quests: {time.strftime('%H:%M')} {job[0]}: {'worked' if ok else 'not finished' if ok is None else 'DID NOT WORK'} ({mins:.0f} min, try {tries}): {why[:400]}", flush=True)
            if ok is False and tries == 1:
                self.q.put((i, job, 2))
            self.rows[job[0]] = dict(do=job[1], ok=ok, why=why, tries=tries, mins=mins)
            self.report()

    def report(self):
        with LOCK:
            REPORTS.mkdir(parents=True, exist_ok=True)
            good, bad, cut = ([(k, r) for k, r in self.rows.items() if r["ok"] is x] for x in (True, False, None))
            line = lambda r: re.sub(r"\s+", " ", r["why"]).replace("|", "/")[:420]
            L = [f"# Floor 1's untested quests and systems, {time.strftime('%Y-%m-%d')}", "",
                 f"{len(good)} worked, {len(bad)} did not, {len(cut)} ran out of time. Several testers played at once, each from a "
                 "prepared character (level, gear, potions, earlier quests done); from there on as a player, with no test command.", "",
                 "## Did not work", ""] + ([f"- **{r['do']}** (tries {r['tries']}) What was seen: {line(r)}" for _, r in bad] or ["Nothing."])
            L += ["", "## Worked", ""] + [f"- {r['do']} {line(r)} ({r['mins']:.0f} min)" for _, r in good]
            if cut:
                L += ["", "## Ran out of time", ""] + [f"- {r['do']}" for _, r in cut]
            left = [j[1] for j in JOBS if j[0] not in self.rows]
            L += ["", "## Not played", ""] + [f"- {x}" for x in left] + [f"- {x}" for x in PARTY]
            p = REPORTS / f"{self.out.name}_quests.md"
            p.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
        return p


def selftest():
    """Every direction's quest exists with a giver who is on the map, and every ground is a real one."""
    import head as HD
    ok, ids = True, set()
    loot = "You see wolf copse. | "
    if (map_line(loot + 'You smooth out the tattered map. Thornsnap Hollow: dig beside a thorn bush. (Use it in Thornsnap Hollow: x.)') != "Thornsnap Hollow"
            or map_hint("Far to the south-west. | You looted 1 item.") != ("Far", ["south", "west"])
            or map_hint("Far to the east. | Close. Keep going east.") != ("Close", ["east"])
            or map_hint("Very close now, just to the north.") != ("Very close now", ["north"]) or map_hint(loot) != ("", [])):
        print("nightrun quests: a treasure map's words are read wrong")
        ok = False
    for jid, do, cls, level, _play in JOBS:
        want = OPEN.get(jid, (jid,))
        for q in want:
            if q not in Q and jid not in ("fishing", "house", "treasure", "sealed", "vault", "market_sell", "market_buy"):
                print(f"nightrun quests: no quest {q}")
                ok = False
            elif q in Q and not HD.npc_named(Q[q]["giver"]):
                print(f"nightrun quests: {Q[q]['giver']} is not on the town map")
                ok = False
        ok = ok and jid not in ids
        ids.add(jid)
    return ok


def watch(run):
    """Closes every client at once when Jay logs in to the game or a stop button is pressed (exit code 3: go no further)."""
    while True:
        time.sleep(5)
        why = ("the stop button was pressed" if STOP.exists() or (NC.OUT / "STOP").exists()
               else "Jay is in the game" if NC.jay_playing() else None)
        if why:
            print("quests: stopped:", why, "| report", run.report(), flush=True)
            for c in list(NC.LIVE):
                if c.alive():
                    c.stop()
            os._exit(3)


def main(argv, opt):
    if argv and argv[0] == "list":
        for j in JOBS:
            print(f"{j[0]:12} {j[2]} {j[3]}: {j[1]}")
        return 0
    if NC.jay_playing():
        print("quests: Jay's own game client is open: not starting")
        return 3
    import head as HD
    import prove as PV
    only = opt(argv, "--only")
    STOP.unlink(missing_ok=True)
    (NC.OUT / "STOP").unlink(missing_ok=True)
    print("quests: starting the night server:", NC.server("start"), flush=True)
    NC.setup()
    for (name,) in NC.sql("SELECT name FROM players WHERE name LIKE 'Pilot Quest %'"):
        if name:
            PV.remove_char(name)
    print("quests: building the walking map...", flush=True)
    HD.PP.walk_steps(tuple(HD.wp()["temple_hearthgate"]), tuple(HD.wp()["gate_boar_meadow"]))
    r = Run(float(opt(argv, "--hours", 1.2)), min(len(ACCOUNTS), int(opt(argv, "--workers", 5))), only.split(",") if only else None)
    threading.Thread(target=watch, args=(r,), daemon=True).start()
    ths = [threading.Thread(target=r.work, args=(w,), daemon=True) for w in range(r.workers)]
    [th.start() for th in ths]
    [th.join() for th in ths]
    print("quests: report", r.report(), flush=True)
    return 0
