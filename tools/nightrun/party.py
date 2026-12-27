"""NR4: the four night testers as one party (design 2026-12-06 night-run playtesters, section 6.3).

    python tools/nightrun/night.py party --from-level 30 [--hours 1.5]

Four testers, each a real player of that level (prove.real_player, then the kit-up's errands in the game), form a party
the way players do (the Vanguard invites, the others accept, shared experience on) and play Floor 1's end together,
on foot, with no test command:

  1. the Gate Hound in the Pass (a piece of the Stair Key): the Vanguard holds it, the others fight from range and step
     out of the howl's ring when it howls (the client's dodge: WARN_WORDS 'Gate Hound howls');
  2. a lap of the Old Watchtower, the large-group ground, for a Stonehorn Ram (the second piece);
  3. the labyrinth: three levels joined by teleports (lab1_up, lab2_up, lab3_up), to the Axe-Lord's hall door;
  4. the Axe-Lord: the Vanguard holds it, the others fight from range.

Each fight is played in rounds of a minute; a fight ends when the boss is gone from every tester's sight after it was
fought, or after its time, or when three of the four have died in it. Everything the party sees is written to
party.jsonl in the run's folder and summed up by report() (deaths, by whom, how long, health at its lowest, potions).
A member who dies gets up at the temple and walks back to the party (the client stands up by itself in live play).
Boss numbers are never touched here: this only plays and measures.
"""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

import head as HD
import party_play as PP

LEAD = "vanguard"
ORDER = ("vanguard", "ranger", "arcanist", "mystic")
LABYRINTH = ("lab1_up", "lab2_up", "lab3_up")         # the teleport tiles up, on z 7, 6 and 5 (maps/layout_floor1.py)
FIGHTS = {   # boss -> (where the party gathers before it, where the boss stands, rounds of a minute at most)
    "Gate Hound": ("gate_pass_1", "gate_hound_spawn", 8),
    "Axe-Lord of the Stair": (None, "axe_lord_spawn", 10),
}
RAM = "Stonehorn Ram"
WATCHTOWER = "apex_watchtower"


def ram_spots(n=4):
    """Where the Stonehorn Rams stand round the Old Watchtower (the server's own spawn file), nearest first."""
    text = (HD.ROOT / "server/data-spirebound/world/spirebound-monster.xml").read_text(encoding="utf-8")
    c = tuple(HD.wp()[WATCHTOWER])
    spots = []
    for cx, cy, cz, body in re.findall(r'<monster centerx="(\d+)" centery="(\d+)" centerz="(\d+)"[^>]*>(.*?)</monster>', text, re.S):
        for x, y in re.findall(r'name="Stonehorn Ram" x="(-?\d+)" y="(-?\d+)"', body):
            q = (int(cx) + int(x), int(cy) + int(y), int(cz))
            if q[2] == c[2] and max(abs(q[0] - c[0]), abs(q[1] - c[1])) <= 30 \
                    and all(max(abs(q[0] - o[0]), abs(q[1] - o[1])) > 4 for o in spots):
                spots.append(q)
    spots.sort(key=lambda q: abs(q[0] - c[0]) + abs(q[1] - c[1]))
    return spots[:n]


def here(st):
    return (st["x"], st["y"], st["z"])


# (Jay, 2026-12-22: "if they are doing any group content, they always need to party before they leave the temple area.
# ive seen they have teleported to a boss or testing area, began getting beat up by the boss while still trying to party
# up. that will give very inaccurate results. so all forming of the party, gearing up, anything else should be done
# before leaving") Rule 10: before any group content the whole group meets in the temple, forms the party with shared
# experience on (checked from each member's own client), shops (supplies, blessings), and leaves only when every member
# is ready; at the boss's door it waits for everyone and a tank at full health, and the tank goes in first. A fight a
# member reaches unpartied or unready is marked not to be trusted.
PARTIED = {3, 4, 5, 6, 7, 8, 9, 10}         # the client's party shields (gamelib/const.lua): blue member, yellow leader
SHARED_ON = {5, 6, 7, 8}                    # shared experience on (7 and 8: on, but blinking while a member lags)


CLIMB_TRIES = 4          # walks a member gets to the way up on each labyrinth level before the climb is given up
REST_ROUNDS = 6          # rounds of a potion each for whoever is hurt, before the party counts as not ready


def readiness(st: dict, want_hp: int, want_mana: int) -> list[str]:
    """Pure: what keeps one member from being ready (empty when ready): its party shield, its health and its potions
    against what it wants to carry. (pl2-raid, 2026-12-23) shared experience off is a warning (shared_off), not a
    stop: after a fight and the shops the leader's shield read "off" with sharing switched on, and every second
    ready_up failed on it; it changes nothing in a fight."""
    why = []
    sh = st.get("shield") or 0
    if sh not in PARTIED:
        why.append("not in the party")
    if st.get("maxHealth") and st.get("health", 0) < 0.9 * st["maxHealth"]:
        why.append(f"health {st.get('health')}/{st['maxHealth']}")
    if HD.count(st, HD.HP_POTIONS) < want_hp:
        why.append(f"{HD.count(st, HD.HP_POTIONS)} health potions (wants {want_hp})")
    if HD.count(st, HD.MANA_POTIONS) < want_mana:
        why.append(f"{HD.count(st, HD.MANA_POTIONS)} mana potions (wants {want_mana})")
    return why


# the Axe-Lord's hall, walked point by point to find him (tools/raid_play.py AXE_HALL)
AXE_HALL = [(1231, 1024, 4), (1222, 1021, 4), (1226, 1030, 4), (1239, 1024, 4), (1228, 1016, 4)]
# health and mana potions a player of the class carries to a boss (tools/raid_play.py BOSS_SUPPLY_F2, the raid session)
BOSS_LOAD = {"Vanguard": (50, 20), "Ranger": (40, 30), "Arcanist": (15, 70), "Mystic": (15, 70)}


class Party:
    def __init__(self, testers, out: Path):
        self.m = {t.tag: t for t in testers}
        self.lead = self.m[LEAD]
        self.out = out
        self.log = out / "party.jsonl"
        self.events = []

    # ------------------------------------------------------------------ plumbing
    def members(self):
        return [self.m[k] for k in ORDER if k in self.m]

    def note(self, kind, **kw):
        rec = dict(t=time.strftime("%H:%M:%S"), kind=kind, **kw)
        self.events.append(rec)
        with open(self.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"party: {kind}: " + ", ".join(f"{k}={v}" for k, v in kw.items()), flush=True)

    def together(self, fn, label):
        """Run fn(tester) for every member at once (each drives its own client); exceptions are noted, not raised."""
        errs = {}

        stopped = []

        def one(t):
            try:
                fn(t)
            except HD.StopRun:
                stopped.append(t.tag)            # (N1, 2026-12-23) raised in a thread it died quietly: passed on below
            except Exception as e:                 # noqa: BLE001 (a member's trouble is noted, the party goes on)
                errs[t.tag] = f"{type(e).__name__}: {e}"
        ths = [threading.Thread(target=one, args=(t,), daemon=True, name=f"party_{t.tag}") for t in self.members()]
        for th in ths:
            th.start()
        for th in ths:
            th.join()
        if errs:
            self.note("trouble", during=label, errors=errs)
        if stopped or any(getattr(t, "stop_flag", None) and t.stop_flag.is_set() for t in self.members()):
            # (N1, 2026-12-23: stopped at 17:49, the party went round its loops for 40 minutes, each step refused) a
            # stop in any member stops the party
            raise HD.StopRun()
        return errs

    def snapshot(self):
        for t in self.members():                 # the frame rate, sampled at every look (NR4: 30 or better)
            if t.st and t.st.get("fps"):
                self.__dict__.setdefault("fps", {}).setdefault(t.tag, []).append(t.st["fps"])
        return {t.tag: dict(level=t.st.get("level"), hp=t.st.get("health"), maxhp=t.st.get("maxHealth"),
                            died=t.total("died"), potions=t.total("potions"), mana=t.total("manaPots"),
                            pos=here(t.st) if t.st else None) for t in self.members()}

    # ------------------------------------------------------------------ the party itself
    def form(self):
        names = {t.tag: t.client.character for t in self.members()}
        lead = names[LEAD]
        others = [n for k, n in names.items() if k != LEAD]

        def fn(t):
            if t.tag == LEAD:
                t.play([{"do": "party", "invite": others, "share": True, "seconds": 60}], "party: invite")
            else:
                t.play([{"do": "wait", "seconds": 4}, {"do": "party", "join": lead, "seconds": 60}], "party: join")
        for _ in range(2):                       # an invite needs the others in sight: a second try after a miss
            self.together(fn, "form")
            shields = {t.tag: t.st.get("shield") for t in self.members()}
            if all(shields.values()):
                break
        self.note("formed", shields=shields)
        return all(s for s in shields.values())

    def ready_up(self, why):
        """Rule 10: in the temple, everything before leaving: shops and blessings for all, the party formed with shared
        experience on, health topped up; then every member's own client is checked, and anything missing is tried once
        more. Returns True when all are ready (noted either way)."""
        temple = "temple hearthgate" if "temple hearthgate" in HD.wp() else HD.places()["temple hearthgate"]
        self.stock_up(why, always=True)              # supplies, the bank and, from level 30, Priest Odran's blessings
        problems = {}
        for attempt in range(2):
            self.gather(temple, f"the temple, to get ready {why}")
            shields = {t.tag: t.st.get("shield") or 0 for t in self.members()}
            if not all(sh in PARTIED for sh in shields.values()):     # (shared off alone: a warning, below)
                self.form()
            self.together(lambda t: t.play([{"do": "wait", "seconds": 8}], "party: rest in the temple"), "rest")
            for rest in range(REST_ROUNDS + 1):
                problems = {}
                for t in self.members():
                    least = HD.SUPPLY[t.cls]
                    p = readiness(t.st, min(least[0], 5), min(least[1], 10))
                    if p:
                        problems[t.tag] = p
                # (lead, 2026-12-25: a raid stopped in the temple because one Ranger was at 82% after 16 seconds' rest)
                # hurt and nothing else wrong: the hurt drink a potion, as players do. (The same evening, the second try:
                # three minutes of waiting left a Ranger at 85%: health comes back by one every 8 seconds, so rest alone
                # heals nobody)
                hurt = problems and all(x.startswith("health ") for v in problems.values() for x in v)
                if not hurt or rest == REST_ROUNDS:
                    break

                def heal(t):
                    pot = next((i for i in HD.HP_POTIONS if HD.count(t.st, (i,))), None)
                    drink = [{"do": "drink", "id": pot}] if pot and t.tag in problems else []
                    t.play(drink + [{"do": "wait", "seconds": 3}], "party: a potion for the hurt")
                self.together(heal, "rest")
            if not problems:
                break
            if attempt == 0 and any("potions" in x for v in problems.values() for x in v):
                self.stock_up(f"{why} (again: someone was short)", always=False)
        self.mentor()
        off = [t.tag for t in self.members() if (t.st.get("shield") or 0) in PARTIED
               and (t.st.get("shield") or 0) not in SHARED_ON]
        if off:
            self.note("shared_off", why=why, who=off, note="shared experience shows off: a warning, not a stop")
        self.ready = not problems
        self.note("ready" if not problems else "not_ready", why=why, problems=problems,
                  shields={t.tag: t.st.get("shield") for t in self.members()})
        return self.ready

    def at_door(self, door, boss):
        """Rule 10: at the boss's door the party waits (up to 90 s) until every member is within 3 tiles of the tank and
        the tank is at full health; then the tank goes in first. What was found goes on the fight's record."""
        lp = tuple(door) if door else here(self.lead.st)
        far, hp = {}, None
        for _ in range(9):
            ls = self.lead.st
            far = {t.tag: here(t.st) for t in self.members() if t is not self.lead and t.st and
                   (t.st["z"] != ls["z"] or max(abs(t.st["x"] - ls["x"]), abs(t.st["y"] - ls["y"])) > 3)}
            hp = (ls.get("health"), ls.get("maxHealth"))
            if not far and hp[0] == hp[1]:
                break
            if far:
                self.back_to_party()
            heal = [{"do": "say", "text": "second wind"}, {"do": "wait", "seconds": 2}] * 4   # the tank heals to full
            self.together(lambda t: t.play((heal if t is self.lead and hp[0] != hp[1] else [])
                                           + [{"do": "wait", "seconds": 2 if t is self.lead and hp[0] != hp[1] else 10}],
                                           "party: wait at the door"), "door")
        self.note("door", boss=boss, missing=far, tank_health=hp)
        return far, hp

    def gather(self, point, label):
        """Everyone walks to a point (side by side, so nobody stands on another)."""
        w = HD.wp()
        p = tuple(w[point]) if isinstance(point, str) else tuple(point)

        def fn(t):
            i = ORDER.index(t.tag)
            goal = (p[0] + (i % 2), p[1] + (i // 2), p[2])
            for _ in range(3):                   # a long walk can time out on the way: go on from where it stopped
                if not t.st or t.st.get("z") != p[2]:
                    return
                if max(abs(t.st["x"] - goal[0]), abs(t.st["y"] - goal[1])) <= 3:
                    return
                t.play(PP.walk_steps(here(t.st), goal), f"party: to {label}")
        self.together(fn, label)
        self.clear_the_way(p, label)
        far = {t.tag: here(t.st) for t in self.members()
               if t.st and (t.st.get("z") != p[2] or max(abs(t.st["x"] - p[0]), abs(t.st["y"] - p[1])) > 6)}
        if far:
            self.note("not_gathered", at=label, who=far)
        return not far

    def clear_the_way(self, p, label, rounds=2):
        """(raid, 2026-12-24: four testers stood stuck in the pocket south of the Pass while the other four stood on the
        gather rows in the narrow way at the labyrinth's foot and walked on without them) members still more than 3 tiles
        off the point, on its level, are stragglers: the members standing on or beside their way in step aside to free
        tiles off it, and the stragglers walk in again."""
        pl = PP.planner()
        for _ in range(rounds):
            late = [t for t in self.members() if t.st and t.st.get("z") == p[2]
                    and max(abs(t.st["x"] - p[0]), abs(t.st["y"] - p[1])) > 3]
            if not late:
                return
            way = set()
            for t in late:
                way |= set(pl.path(here(t.st), tuple(p), lim=200, allow_end=True) or [])
            early = [t for t in self.members() if t not in late and t.st and t.st.get("z") == p[2]]
            blocking = [t for t in early if near_way(here(t.st), way)]
            spots = clear_spots(p, way, len(blocking), pl.ok, taken={here(t.st) for t in early if t not in blocking})
            self.note("clear_the_way", at=label, late={t.tag: here(t.st) for t in late},
                      aside={t.tag: s_ for t, s_ in zip(blocking, spots)})
            moves = dict(zip(blocking, spots))

            def fn(t):
                if t in moves:
                    t.play(PP.walk_steps(here(t.st), moves[t]), f"party: aside at {label}")
            self.together(fn, f"aside at {label}")

            def fn2(t):
                if t in late and t.st and t.st.get("z") == p[2]:
                    t.play(PP.walk_steps(here(t.st), tuple(p)), f"party: to {label}, the way cleared")
            self.together(fn2, f"in at {label}")

    def back_to_party(self):
        """A member who died stands at the temple: it walks to where the leader is, on the leader's floor (z 7 only)."""
        ls = self.lead.st
        for t in self.members():
            st = t.st
            if t is self.lead or not st or not ls:
                continue
            if st["z"] == ls["z"] and max(abs(st["x"] - ls["x"]), abs(st["y"] - ls["y"])) <= 10:
                continue
            if st["z"] == 7 and ls["z"] == 7:
                self.note("regroup", who=t.tag, frm=here(st), to=here(ls))
                t.play(PP.walk_steps(here(st), here(ls)), "party: back to the party")

    def out_of_labyrinth(self):
        """A member still up in the labyrinth or the hall after a lost fight walks down to the Pass, as a player would:
        the hall's exit (z 4 -> 5), then the teleports down (z 5 -> 6 -> 7). (Axe-Lord rerun 2026-12-22: the Arcanist,
        alive after the other three died, took the hall's exit to labyrinth level 3 and stood there the rest of the
        evening; the party never had four again and three of them died 29 times at the Old Watchtower.)"""
        w = HD.wp()
        down = {4: ("boss_room_exit", 5), 5: ("lab3_down", 6), 6: ("lab2_down", 7)}

        def fn(t):
            for _ in range(4):
                st = t.st
                if not st or st.get("z") not in down or not (1180 <= st["x"] <= 1290 and 990 <= st["y"] <= 1080):
                    return
                point, z = down[st["z"]]
                steps = PP.walk_steps(here(st), tuple(w[point]))
                steps[-1]["arrive_z"] = z
                self.note("leave_labyrinth", who=t.tag, frm=here(st), via=point)
                t.play(steps, f"party: down from the labyrinth by {point}")
        self.together(fn, "out of the labyrinth")

    TODO = re.compile(r"Still to do: finish (.+?)'s (.+?)\.")

    def finish_key(self):
        """(party proof 2026-12-23: the hall's door said "Stair Key (2 of 3 pieces). Still to do: finish Hunter Brannoch's
        Iron for the Stair" on every try, the quest hunted and never reported) a member the door sent back reports what
        it named to whoever gives it, as a player reads the door and goes."""
        def fn(t):
            todo = [m for m in t.heard_log()[-200:] if self.TODO.search(m)]
            if not todo:
                return
            who, quest = self.TODO.search(todo[-1]).groups()
            said = t.npc_talk(who, ["report"], f"party: report {quest} to {who}")
            self.note("stair_key_report", who=t.tag, to=who, quest=quest, said=said[:200])
        self.together(fn, "the Stair Key's last piece")

    def labyrinth(self):
        """On foot through the three levels: on each, walk to the teleport up and step onto it."""
        w = HD.wp()
        if not self.gather("gate_pass_1", "the Pass, at the labyrinth's foot"):
            return False
        for point in LABYRINTH:
            tp = tuple(w[point])

            def fn(t, tp=tp):
                st = t.st
                if not st or st["z"] != tp[2]:
                    return
                steps = PP.walk_steps(here(st), tp)
                steps[-1]["arrive_z"] = tp[2] - 1
                steps[-1]["arrive_within"] = 40     # the last teleport sets you down at the hall, 19 tiles off (run 4)
                t.play(steps, f"party: labyrinth {point}")
            before = self.snapshot()
            # (lead, 2026-12-25: a Vanguard and a Ranger ran out of walking time on the first level, the other six climbed on
            # and met the Aurochs without them) whoever is still on this level walks again, and nobody climbs the next
            # level until all are up
            for _ in range(CLIMB_TRIES):
                self.together(fn, point)
                behind = [t.tag for t in self.members() if not t.st or t.st.get("z") != tp[2] - 1]
                if not behind:
                    break
            after = self.snapshot()
            self.note("labyrinth", step=point, z={k: (v["pos"] or (0, 0, 0))[2] for k, v in after.items()},
                      deaths={k: after[k]["died"] - before[k]["died"] for k in after})
            if behind:
                self.note("left_behind", step=point, who=behind)
                return False
        return all(t.st and t.st.get("z") == 4 for t in self.members())

    MENTOR_GAP = 1.5     # FB10: above 1.5x the party's lowest level a member earns nothing while Mentor mode is on

    def mentor(self):
        """FB10 (scripts/spirebound/mentor.lua): when the party's highest level is more than 1.5x its lowest, the leader
        says !mentor on once the party is formed, so the newest member still gains; otherwise nothing changes."""
        lv = [t.st.get("level") or 0 for t in self.members() if t.st]
        if not lv or min(lv) <= 0 or max(lv) <= self.MENTOR_GAP * min(lv) or getattr(self, "mentor_on", False):
            return
        st = self.lead.play([{"do": "say", "text": "!mentor on"}, {"do": "wait", "seconds": 2}], "party: mentor mode on")
        said = [m for m in self.lead.messages(st) if "Mentor mode" in m]
        self.mentor_on = any(m.startswith("Mentor mode is on.") for m in said)
        self.note("mentor", levels=sorted(lv), on=self.mentor_on, heard=said[-2:])

    def find_boss(self, boss, points):
        """(raid session, 2026-12-23: the Axe-Lord wanders up to 11 tiles from his spawn, and the fight waited at the
        spawn seeing nothing) the party walks the hall together, point by point, until a member sees the boss."""
        for i, p in enumerate(points):
            if self.seen(boss):
                break
            self.gather(p, f"the hall, looking for {boss} ({i + 1})")
        s = self.seen(boss)
        self.note("found", boss=boss, seen=s, at=HD.here(self.lead.st) if self.lead.st else None)
        return tuple(HD.here(self.lead.st)) if s and self.lead.st else None

    def seen(self, boss):
        """The boss as any member sees it: (health %, position) or None."""
        for t in self.members():
            for c in t.st.get("around") or []:
                if (c.get("name") or "").lower() == boss.lower() and (c.get("health") or 0) > 0:   # "Axe-Lord Of The Stair" (run 6)
                    return c.get("health"), t.tag
        return None

    def fight(self, boss, home):
        lead_name = self.lead.client.character
        rounds = FIGHTS[boss][2]
        far, tank_hp = self.at_door(home, boss)
        untrusted = []                           # rule 10: what makes this fight's numbers not worth trusting
        if not getattr(self, "ready", False):
            untrusted.append("the party left the temple not ready")
        for t in self.members():
            if (t.st.get("shield") or 0) not in PARTIED:
                untrusted.append(f"{t.tag} reached {boss} outside the party")
        if far:
            untrusted.append(f"not at the door: {', '.join(far)}")
        if tank_hp and tank_hp[0] != tank_hp[1]:
            untrusted.append(f"the tank went in at {tank_hp[0]}/{tank_hp[1]} health")
        before, t0 = self.snapshot(), time.time()
        lowest = {t.tag: 100 for t in self.members()}
        fought, gone, words, felled, low_boss = False, 0, [], False, 100

        def fell(t, st=None):                    # the kill's own lines: the Boss Sigil, or its loot
            return any(f"Boss Sigil: {boss}" in m or f"loot of the {boss.lower()}" in m.lower()
                       for m in t.messages(st) if m)
        # (the first party run, 2026-12-21: the Gate Hound met the party on the walk in and died there, and the
        # fight waited eight rounds for a boss that was already dead)
        felled = any(fell(t) for t in self.members())
        for r in range(0 if felled else rounds):
            def fn(t):
                if t is self.lead:
                    t.play([{"do": "chase", "boss": boss, "seconds": 60, "home": list(home)}], f"party: {boss}")
                else:
                    t.play(([{"do": "wait", "seconds": 3}] if r == 0 else [])     # rule 10: the tank goes in first
                           + [{"do": "assist", "leader": lead_name, "seconds": 60, "radius": 7, "leash": 6,
                              "ranged": True, "boss": boss}], f"party: {boss} (assist)")
            self.together(fn, f"{boss} round {r + 1}")
            now = self.snapshot()
            for t in self.members():
                st = t.st
                if st.get("maxHealth"):
                    lowest[t.tag] = min(lowest[t.tag], round(100 * st["health"] / st["maxHealth"]))
                words += [m for m in t.messages(st) if re.search(r"Stair Key|awakens|has fallen|howls|Guards|blade", m)]
            felled = felled or any(fell(t, t.st) for t in self.members())
            s = self.seen(boss)
            if s:
                low_boss = min(low_boss, s[0])
            dead_now = sum(now[k]["died"] - before[k]["died"] for k in now)
            self.note("round", boss=boss, round=r + 1, boss_seen=s, deaths=dead_now)
            if s:
                fought, gone = True, 0
            else:
                gone += 1
                if felled or gone >= 2:          # killed, or nowhere to be seen for two rounds
                    break
            if len({k for k in now if now[k]["died"] > before[k]["died"]}) >= 3:
                break
            self.back_to_party()
        after = self.snapshot()
        killed = felled                          # only the kill's own lines (run 7: out of sight is not dead)
        res = dict(boss=boss, killed=killed, minutes=round((time.time() - t0) / 60, 1),
                   deaths={k: after[k]["died"] - before[k]["died"] for k in after},
                   potions={k: after[k]["potions"] - before[k]["potions"] for k in after},
                   mana_potions={k: after[k]["mana"] - before[k]["mana"] for k in after},
                   lowest_health_pct=lowest, boss_lowest_pct=low_boss if fought else None,
                   heard=sorted(set(words))[:12], untrusted=untrusted)
        self.note("fight", **res)
        return res

    def stock_up(self, why, always=False, boss=True):
        """Everyone to town for potions first, as a party of players does before a boss (the first party run,
        2026-12-21, went out with none: the kit-up hands over weapons and tiers, not supplies)."""
        def fn(t):
            if always or t.needs_town():
                # (raid session, 2026-12-23: the Mystic was stocked to 150 mana potions and drank 149 in one Horn Brute
                # fight) a boss trip carries what a player of the class takes to one (raid_play.BOSS_SUPPLY_F2's numbers)
                t.potion_cap = BOSS_LOAD.get(t.cls) if boss else None
                try:
                    t.town(f"party: stock up {why}")
                finally:
                    t.potion_cap = None
        self.together(fn, f"stock up {why}")
        self.note("stocked", why=why, potions={t.tag: [HD.count(t.st, HD.HP_POTIONS), HD.count(t.st, HD.MANA_POTIONS)]
                                                for t in self.members()})

    # ------------------------------------------------------------------ N1: the grounds as one party
    def ground_for(self):
        """The Floor 1 ground a party of these levels hunts: the highest whose lowest level the party's newest member
        has reached (the plan's party caves included: four together may go down)."""
        low = min((t.st.get("level") or 1) for t in self.members())
        fits = [g for g in HD.grounds(1) if g["lo"] <= low and g["id"] not in HD.NEEDS_PARTY]
        return max(fits, key=lambda g: (g["lo"], g["hi"])) if fits else None

    def ground_lap(self, g):
        """One lap of a ground's plan, all together, the hunt shared (experience shared since form); kills, deaths and
        potions per lap in party.jsonl."""
        before, t0 = self.snapshot(), time.time()
        k0 = {t.tag: t.total("kills") for t in self.members()}
        gate = HD.wp().get(f"gate_{g['id']}") or HD.wp()[f"camp_{g['id']}"]
        for kind, p in PP.lap_plan(g["id"], skip_z=set()):
            def fn(t, kind=kind, p=p):
                steps = PP.segment_steps(kind, p, here(t.st))
                for s_ in steps:
                    if s_.get("do") == "hunt":
                        s_["seconds"], s_["home"] = 90, list(gate)
                        s_["leaveBelow"] = t.leave_below()
                t.play(steps, f"party: {g['title']} {kind}")
            self.together(fn, f"{g['title']} {kind}")
            self.back_to_party()
        after = self.snapshot()
        self.note("ground_lap", ground=g["id"], minutes=round((time.time() - t0) / 60, 1),
                  levels={k: after[k]["level"] for k in after},
                  kills={t.tag: t.total("kills") - k0[t.tag] for t in self.members()},
                  deaths={k: after[k]["died"] - before[k]["died"] for k in after},
                  potions={k: (after[k]["potions"] - before[k]["potions"], after[k]["mana"] - before[k]["mana"]) for k in after})

    def grounds(self, until_level, minutes):
        """N1 stage 2: the starter grounds, Boar Meadow and Wolf Copse as the party's levels allow, played for real until
        the newest member reaches until_level or the time is spent; town when anyone needs it."""
        end = time.time() + minutes * 60
        self.ready_up("before the grounds")
        while time.time() < end and min((t.st.get("level") or 1) for t in self.members()) < until_level:
            if any(t.needs_town() for t in self.members()):
                self.stock_up("between grounds", boss=False)
                self.form()
            g = self.ground_for()
            if not g:
                self.note("no_ground", levels={t.tag: t.st.get("level") for t in self.members()})
                break
            self.gather(f"gate_{g['id']}" if f"gate_{g['id']}" in HD.wp() else f"camp_{g['id']}", g["title"])
            self.ground_lap(g)
        self.note("grounds_done", levels={t.tag: t.st.get("level") for t in self.members()},
                  minutes=round((time.time() - (end - minutes * 60)) / 60, 1))

    def ram_lap(self):
        """One lap of the Old Watchtower, all together (every Stonehorn Ram it kills is a Stair Key piece)."""
        before, t0 = self.snapshot(), time.time()
        c = tuple(HD.wp()[WATCHTOWER])
        for kind, p in [("walk", c)] + [("hunt", q) for q in ram_spots()] + [("walk", c)]:
            self.together(lambda t, kind=kind, p=p: t.play(PP.segment_steps(kind, p, here(t.st)), f"party: watchtower {kind}"),
                          f"watchtower {kind}")
            self.back_to_party()
        after = self.snapshot()
        words = [m for t in self.members() for m in t.messages() if "Stair Key" in m]
        self.note("watchtower", minutes=round((time.time() - t0) / 60, 1),
                  deaths={k: after[k]["died"] - before[k]["died"] for k in after}, heard=sorted(set(words)))

    def key_count(self):
        """The Stair Key's pieces per member, from the night database (prove.py reads the same rows)."""
        import client as NC
        out = {}
        for t in self.members():
            rows = NC.sql(f"SELECT player_storage.value FROM player_storage JOIN players p ON p.id = player_storage.player_id "
                          f"WHERE p.name = '{t.client.character}' AND player_storage.key = 50143")
            out[t.tag] = int(rows[0][0]) if rows else -1
        return out

    def play(self, hours):
        """The whole evening: form, the Hound, the Rams, the labyrinth, the Axe-Lord; then whatever time is left on the
        Old Watchtower. Returns the list of fights."""
        end = time.time() + hours * 3600
        fights = []
        self.note("start", members={t.tag: t.client.character for t in self.members()}, snap=self.snapshot())
        self.ready_up("before the Gate Hound")          # rule 10 (run 2: after the shops two were out of sight of the invite)
        gather, spot, _ = FIGHTS["Gate Hound"]
        self.gather(gather, "the Pass")
        fights.append(self.fight("Gate Hound", HD.wp()[spot]))
        for _ in range(2 if any(v < 3 for v in self.key_count().values()) else 0):   # the Rams only for a missing piece
            if time.time() > end:
                break
            self.gather(WATCHTOWER, "the Old Watchtower")
            self.ram_lap()
            if any("The Stair Key is whole" in m or "Stair Key: 3" in m for t in self.members() for m in t.messages()):
                break
        self.note("stair_key", storage=self.key_count())
        for attempt in range(3):                 # a party that loses regroups, restocks and climbs again
            if attempt and time.time() > end - 900:
                break
            if attempt:
                self.out_of_labyrinth()
                self.finish_key()
            self.ready_up("before the labyrinth" + (f" (try {attempt + 1})" if attempt else ""))
            self.gather("gate_pass_1", "the Pass again")
            if self.labyrinth():
                found = self.find_boss("Axe-Lord of the Stair", AXE_HALL)
                res = self.fight("Axe-Lord of the Stair", found or HD.wp()["axe_lord_spawn"])
                fights.append(res)
                if res["killed"]:
                    break
            else:
                self.note("no_hall", z={t.tag: t.st.get("z") for t in self.members()})
        self.out_of_labyrinth()
        while time.time() < end - 600:
            self.gather("apex_watchtower", "the Old Watchtower")
            self.ram_lap()
        self.snapshot()
        frames = {}
        for t in self.members():
            v = sorted(self.__dict__.get("fps", {}).get(t.tag, []))
            frames[t.tag] = dict(samples=len(v), lowest=v[0] if v else None, median=v[len(v) // 2] if v else None,
                                 client_lowest=t.st.get("fpsMin"), client_under_20=t.st.get("lowFps"))
        self.note("frames", minutes=round((time.time() - (end - hours * 3600)) / 60), frames=frames)
        return fights


def report(out: Path) -> list[str]:
    """Plain lines for the run report."""
    f = out / "party.jsonl"
    if not f.exists():
        return ["No party play in this run."]
    ev = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    L = ["## The party (NR4)", ""]
    for e in ev:
        if e["kind"] == "formed":
            L.append(f"- Party formed: shields {e['shields']} (a non-zero shield is a member).")
        elif e["kind"] == "fight":
            d = ", ".join(f"{k} {v}" for k, v in e["deaths"].items())
            low = ", ".join(f"{k} {v}%" for k, v in e["lowest_health_pct"].items())
            L.append(f"- **{e['boss']}**: {'killed' if e['killed'] else 'not killed'} in {e['minutes']} min"
                     + (f" (its health seen down to {e['boss_lowest_pct']}%)" if e.get("boss_lowest_pct") is not None else "")
                     + f"; deaths {d}; "
                     f"lowest health {low}; health potions {e['potions']}, mana potions {e['mana_potions']}.")
            if e.get("untrusted"):
                L.append("  - **NOT TO BE TRUSTED** (rule 10): " + "; ".join(e["untrusted"]))
            if e.get("heard"):
                L.append("  - heard: " + " / ".join(h[:120] for h in e["heard"]))
        elif e["kind"] == "watchtower":
            L.append(f"- Old Watchtower lap: {e['minutes']} min, deaths {e['deaths']}; " + (" / ".join(e["heard"]) or "no Stair Key line"))
        elif e["kind"] == "labyrinth":
            L.append(f"- Labyrinth {e['step']}: floors now {e['z']}, deaths {e['deaths']}.")
        elif e["kind"] == "stocked":
            L.append(f"- Stocked up {e['why']}: health and mana potions carried {e['potions']}.")
        elif e["kind"] == "stair_key":
            L.append(f"- Stair Key quest state (3 = whole): {e['storage']}.")
        elif e["kind"] == "frames":
            L.append(f"- Frame rate over {e['minutes']} min with four clients open (each client is held to 10 at most): "
                     + "; ".join(f"{k} lowest {v['lowest']}, middle {v['median']} ({v['samples']} looks; the client's own "
                                 f"lowest {v['client_lowest']}, {v['client_under_20']} samples low)" for k, v in e["frames"].items()))
        elif e["kind"] == "ready":
            L.append(f"- Ready in the temple {e['why']}: every member partied with shared experience, healthy and stocked.")
        elif e["kind"] == "door":
            L.append(f"- At {e['boss']}'s door: " + (f"missing {e['missing']}; " if e["missing"] else "all there; ")
                     + f"tank health {e['tank_health']}.")
        elif e["kind"] in ("left_behind", "not_formed", "not_ready", "no_hall", "trouble", "not_gathered"):
            L.append(f"- {e['kind']}: {json.dumps({k: v for k, v in e.items() if k not in ('t', 'kind')})}")
    return L


def near_way(pos, way) -> bool:
    """Pure: a tile on a straggler's way in, or right beside it."""
    return any((pos[0] + dx, pos[1] + dy, pos[2]) in way for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def clear_spots(p, way, n, ok, taken=(), radius=6) -> list:
    """Pure: n free tiles near the point for members to step aside to: walkable, not taken, off the stragglers' way
    (best two or more tiles from it, then one, then any off it), nearest the point first."""
    cand = []
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            q = (p[0] + dx, p[1] + dy, p[2])
            if q in way or q in taken or not ok(q):
                continue
            gap = min((max(abs(q[0] - w[0]), abs(q[1] - w[1])) for w in way), default=99)
            cand.append((0 if gap >= 2 else 1, max(abs(dx), abs(dy)), dx, dy, q))
    cand.sort()
    return [c[-1] for c in cand[:n]]


def selftest() -> bool:
    """The party's places exist on the map and the client knows the party's moves and the howl."""
    w = HD.wp()
    need = list(LABYRINTH) + ["gate_pass_1", "gate_hound_spawn", "axe_lord_spawn", WATCHTOWER,
                              "boss_room_exit", "lab3_down", "lab2_down"]   # the way down after a lost fight (2026-12-22)
    missing = [p for p in need if p not in w] + ([] if len(ram_spots()) >= 3 else ["Stonehorn Ram spawns"])
    pilot = (HD.ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    moves = [h for h in ("function handlers.party", "function handlers.assist", "function handlers.chase",
                         "['Gate Hound howls'] = 'ring2'", "smokeDodge(player)", "stairsBack(player, pos, to)", "assist: ranged, stepping back", "tankAt(step.leader)", "tankFile(g_game.getCharacterName())", "local bossFight = step and",
                         "function handlers.outlast(", "still not allowed to log out after 120 s") if h not in pilot]
    fl1 = (HD.ROOT / "server/data-spirebound/scripts/spirebound/bosses_floor1.lua").read_text(encoding="utf-8")
    howl = 'boss:say("The Gate Hound howls!"' in fl1
    good = {"shield": 5, "health": 100, "maxHealth": 100, "bagIds": [[266, 20], [268, 20]]}
    ready = (readiness(good, 5, 10) == [] and readiness(dict(good, shield=9), 5, 10) == []
             and readiness(dict(good, shield=0), 5, 10) == ["not in the party"]
             and readiness(dict(good, health=60), 5, 10) == ["health 60/100"] and readiness(dict(good, health=95), 5, 10) == []
             and readiness(dict(good, bagIds=[[266, 2]]), 5, 10)[0].startswith("2 health potions"))
    if not ready:
        print("nightrun party selftest: the temple ready check (rule 10) is wrong")
    # the way-clearing at a narrow gather point: a corridor 3 wide running north to the point with a room beyond it;
    # members on the corridor step into the room, never onto the stragglers' way
    floor = {(x, y, 7) for x in range(9, 12) for y in range(10, 20)} | {(x, y, 7) for x in range(5, 16) for y in range(4, 10)}
    way = {(10, y, 7) for y in range(10, 19)}
    sp = clear_spots((10, 10, 7), way, 3, lambda q: q in floor)
    clears = (len(sp) == 3 and all(q in floor and q not in way and not near_way(q, way) for q in sp)
              and near_way((11, 12, 7), way) and not near_way((14, 6, 7), way))
    if not clears:
        print(f"nightrun party selftest: clear_spots picked {sp}, on or beside the stragglers' way")
    ok = not missing and not moves and howl and ready and clears
    if not ok:
        print(f"nightrun party selftest: missing places {missing}, client moves missing {moves}, the Hound still yells "
              f"its howl: {howl}")
    return ok
