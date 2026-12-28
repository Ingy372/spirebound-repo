"""Measured hunting (roadmap SK1): how fast each class kills, how often it dies and how many mana potions it drinks on
three Floor 1 grounds, so a change to how damage is dealt can be compared before and after.

    python tools/nightrun/night.py measure <label> [--minutes 15] [--here]
    python tools/nightrun/night.py measure compare <before label> <after label>
    python tools/nightrun/night.py measure <label> --cells "Class:ground:level,...;Class:ground:level,..."
        (SP2) chosen cells instead of the three grounds: rounds apart by ";", in a round no class and no ground twice.
        This is us measuring, told where to stand: the testers themselves are never told (tools/nightrun/spellkit.py).

Short proof runs, never a night run: four prepared characters ("Pilot Measure <Class>", made on the night server's own
database as the proofs make theirs: a copy of the night tester of that class, set to the ground's level, at the temple,
with potions), four rounds. In each round every class hunts a different ground (one class rests), so no two testers
ever share a ground's monsters; the night server restarts before each round, so every round meets fresh spawns. The
clock of a cell starts when the tester reaches the ground's gate. The testers play with the same code a night run uses.

Results: docs/playtests/measure/<label>.json and .md (kills, deaths, mana and health potions per hour, experience).
"""
from __future__ import annotations

import json
import re
import sys
import threading
import time
from pathlib import Path

import client as NC

sys.path.append(str(Path(__file__).resolve().parents[1]))      # tools/ (the walking map), after a frozen export's own

GROUNDS = (("starter_south", 10), ("wolf_copse", 15), ("bandit_road", 22))      # (ground, the level it is hunted at)
CLASSES = ("Vanguard", "Ranger", "Arcanist", "Mystic")
ACCOUNTS = {"Vanguard": "autopilot2", "Ranger": "autopilot2", "Arcanist": "autopilot3", "Mystic": "autopilot3"}
# What each class sets out with: what the night testers themselves carry (head.SUPPLY), so a bag has room for loot.
# (2026-12-28: the casters were handed 120 mana potions, 324 oz, and the fighters 60; every class then walked past gold
# that was "too heavy to carry", the casters worst: a Mystic picked up 472 gold an hour where an Arcanist took 3,652.)
SUPPLIES = {"Vanguard": ((266, 25), (268, 8)), "Ranger": ((266, 20), (268, 20), (3447, 300)),
            "Arcanist": ((266, 4), (268, 70)), "Mystic": ((266, 4), (268, 70))}
PRICE = {"mana": 56, "health": 50, "arrow": 1}         # what a player pays for what it used up
SPLIT = {"Vanguard": 100, "Ranger": 70, "Arcanist": 30, "Mystic": 30}      # Jay, Q200: gold kept beside the Vanguard's
LUCKY = 500                                     # one piece worth this much is luck: listed, not averaged in
SHORT = 0.10                                    # a cell that could not carry this share of its kills' loot is marked
PAGE = NC.ROOT / "docs" / "playtests" / "measure"


def char_of(cls):
    return f"Pilot Measure {cls}"


def schedule():
    """Rounds of (class, ground index or None): each class meets each ground once, no ground holds two testers."""
    n = len(GROUNDS) + 1
    return [[(cls, (i + r) % n if (i + r) % n < len(GROUNDS) else None) for i, cls in enumerate(CLASSES)] for r in range(n)]


METER = re.compile(r"\[meter\] ([^|]+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)\|(\d+)")


def meter(char, t0, t1):
    """Damage dealt to monsters per hour by source between two times, from the night server's damage meter
    (scripts/spirebound/damage_meter.lua writes each player's running totals to the server log twice a minute)."""
    log = NC.OUT / "server.log"
    rows = []
    if log.exists():
        with open(log, encoding="utf-8", errors="replace") as f:
            for ln in f:
                m = METER.search(ln)
                if m and m.group(1) == char and t0 - 5 <= int(m.group(2)) <= t1 + 5:
                    rows.append([int(x) for x in m.groups()[1:]])
    if len(rows) < 2 or rows[-1][0] <= rows[0][0]:
        return None
    a, b = rows[0], rows[-1]
    if any(y < x for x, y in zip(a[2:], b[2:])):        # the server restarted in between: no honest figure
        return None
    per = 3600 / (b[0] - a[0])
    out = dict(weapon=round((b[2] - a[2]) * per), spell=round((b[3] - a[3]) * per), skill=round((b[4] - a[4]) * per))
    out["all"] = out["weapon"] + out["spell"] + out["skill"]
    return out


LOOT = re.compile(r"loot: Loot of ([^:]+): (.*)$")
PIECE = re.compile(r"\{(\d+)\|([^}]*)\}")


def loot_read(lines, prices, name_of):
    """Pure: what the monsters killed in these client lines dropped, at shop prices, and whether it could be carried:
    coins, goods, bodies, the times the game said "too heavy", and the goods no shop price is known for."""
    out = dict(coins=0, goods=0, bodies=0, heavy=0, unpriced={}, lucky={})
    for ln in lines:
        if "too heavy for you to carry" in ln:
            out["heavy"] += 1
            continue
        m = LOOT.search(ln)
        if not m:
            continue
        out["bodies"] += 1
        for i, what in PIECE.findall(m.group(2)):
            k = re.match(r"(\d+) ", what)
            n, i = int(k.group(1)) if k else 1, int(i)
            if i in (3031, 3035, 3043):
                out["coins"] += n * {3031: 1, 3035: 100, 3043: 10000}[i]
                continue
            word = (name_of(i) or re.sub(r"^(?:an?|\d+) ", "", what)).lower()
            if prices.get(word, 0) >= LUCKY:
                out["lucky"][word] = out["lucky"].get(word, 0) + n
            elif word in prices:
                out["goods"] += n * prices[word]
            else:
                out["unpriced"][word] = out["unpriced"].get(word, 0) + n
    return out


def shop_prices():
    f = Path(NC.write_dir()) / "nightrun_prices.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def kept(c):
    """Pure: gold an hour a cell kept: what its kills dropped, less the potions and arrows it used up."""
    if c.get("error") or "dropped_h" not in c:
        return None
    return round(c["dropped_h"] - c["used_h"])


def cell(cls, ground, level, minutes, out, result):
    import head as HD
    import prove as PV
    import watchdog as WD
    tag = "m_" + cls.lower()
    HD.CLASSES[tag] = cls
    wd = WD.Watchdog(out, NC.write_dir(), NC.OUT / "server.log")
    t = HD.Tester(tag, char_of(cls), ACCOUNTS[cls], out, wd)
    g = next(x for x in HD.grounds() if x["id"] == ground)
    rec = dict(cls=cls, ground=ground, title=g["title"], level=level, error=None)
    try:
        t.client.start()
        wd.started(t)
        gate = HD.wp().get(f"gate_{ground}") or HD.wp()[f"camp_{ground}"]
        PV.settled(t)
        t.walk(gate, fight=True, label=f"to {g['title']}")
        st = t.st
        base = {k: t.total(k) for k in HD.COUNTERS}
        xp0, t0 = st.get("experience", 0), time.time()
        t.end = t0 + minutes * 60
        rec["town_reason"] = t.needs_town()     # what would have sent it to town (kept for the record)
        t.town_due = lambda: None               # supplies were handed out: the measure is hunting, never shopping
        lines0, arrows0 = len(t.client.log_lines(10 ** 9)), HD.count(st, {3447})
        rec["cap_free"], rec["cap_total"] = st.get("cap"), st.get("capTotal")
        loot0, coins0 = st.get("lootValue", 0) or 0, HD.coin_value(st)
        try:
            while time.time() < t.end:
                PV.settled(t)                   # potions were supplied: the measure is hunting, not shopping
                t.hunt_lap(g)
        except HD.StopRun:                      # the time is up mid-lap (Tester.play, since 2026-12-24): the normal end
            if time.time() < t.end - 5:         # any earlier stop is a real one, and is said
                raise
        st = t.st
        secs = time.time() - t0
        rec.update(seconds=round(secs), experience=st.get("experience", 0) - xp0, end_level=st.get("level"),
                   kit=st.get("kit"), **{k: t.total(k) - base[k] for k in HD.COUNTERS})
        for k in HD.COUNTERS:
            rec[k + "_h"] = round(rec[k] * 3600 / max(1.0, secs), 1)
        rec["xp_h"] = round(rec["experience"] * 3600 / max(1.0, secs))
        rec["earned"] = max(0, (st.get("lootValue", 0) or 0) - loot0) + max(0, HD.coin_value(st) - coins0)
        rec["earned_h"] = round(rec["earned"] * 3600 / max(1.0, secs))
        rec["mana_left"] = HD.count(st, HD.MANA_POTIONS)
        import weights as WT
        got = loot_read(t.client.log_lines(10 ** 9)[lines0:], shop_prices(), WT.name)
        hour = 3600 / max(1.0, secs)
        rec["loot"] = got
        rec["dropped_h"] = round((got["coins"] + got["goods"]) * hour)
        rec["arrows"] = max(0, arrows0 - HD.count(st, {3447}))
        rec["used_h"] = round((rec["manaPots"] * PRICE["mana"] + rec["potions"] * PRICE["health"]
                               + rec["arrows"] * PRICE["arrow"]) * hour)
        rec["spells"] = {n: [u.get("kind"), u.get("used", 0)] for n, u in (st.get("spells") or {}).items() if u.get("used")}
        rec["damage_h"] = meter(char_of(cls), t0, time.time())
    except Exception as e:                      # a broken cell is said, never a silent gap
        rec["error"] = f"{type(e).__name__}: {e}"
    finally:
        try:
            t.client.stop()
        finally:
            t.client.kill()
    result.append(rec)


def stacks(items):
    """Supplies as stacks of at most 100, as a backpack holds them."""
    out = []
    for item, n in items:
        while n > 0:
            out.append((item, min(100, n)))
            n -= 100
    return tuple(out)


def parse_cells(text):
    """ "Arcanist:starter_west:7,Vanguard:wasp_fields:19;Arcanist:starter_south:7" -> rounds of (class, ground, level)."""
    import head as HD
    known = {g["id"] for g in HD.grounds()}
    plan = []
    for part in text.split(";"):
        rnd = []
        for c in part.split(","):
            if not c.strip():
                continue
            cls, ground, level = (x.strip() for x in c.split(":"))
            if cls not in CLASSES or ground not in known:
                raise SystemExit(f"measure: unknown class or ground in '{c.strip()}' (grounds: {', '.join(sorted(known))})")
            rnd.append((cls, ground, int(level)))
        if len({c for c, _, _ in rnd}) < len(rnd) or len({g for _, g, _ in rnd}) < len(rnd):
            raise SystemExit(f"measure: a round holds a class or a ground twice: {part}")
        if rnd:
            plan.append(rnd)
    return plan


def run(label, minutes=15, rounds=None, plan=None):
    import prove as PV
    out = NC.OUT / "measure" / label
    out.mkdir(parents=True, exist_ok=True)
    temple = PV.f2_point("temple_hearthgate")
    import head as HD
    import party_play as PP
    print("measure: building the testers' walking map (a few minutes, once)...", flush=True)
    PP.walk_steps(tuple(temple), tuple(HD.wp()[f"gate_{GROUNDS[0][0]}"]), fight=True)
    cells = []
    custom = plan is not None
    if not custom:
        plan = [[(cls, *GROUNDS[gi]) for cls, gi in rnd if gi is not None] for rnd in schedule()]
    plan = plan[:rounds]
    for r, rnd in enumerate(plan):
        print(f"measure: round {r + 1} of {len(plan)}: restarting the night server:", NC.server("start"), flush=True)
        threads = []
        for cls, ground, level in rnd:
            # a real player of that level, with a weapon and armour, or nothing is measured (2026-12-22: a plain copy
            # of a level 29 tester set to level 11 had its gear taken away and fought with its fists)
            how = PV.prepare(cls, level=level, pos=temple, add=stacks(SUPPLIES[cls]), drop=PV.POTIONS, clear_loot=True,
                             char=char_of(cls), account=ACCOUNTS[cls], restart=False, real=True, fight=True)
            print(f"measure: {cls} on {ground} at level {level} [{how}]", flush=True)
        for cls, ground, level in rnd:
            th = threading.Thread(target=cell, args=(cls, ground, level, minutes, out, cells), daemon=True)
            th.start()
            threads.append(th)
            time.sleep(25)                      # one client at a time reads the run file
        for th in threads:
            th.join(minutes * 60 + 1500)
        save(label, cells, minutes, custom)
    return cells


def save(label, cells, minutes, custom=False):
    import subprocess
    PAGE.mkdir(parents=True, exist_ok=True)
    commit = Path(NC.FROZEN).name if NC.FROZEN else subprocess.run(
        ["git", "-C", str(NC.ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() + " (working folder)"
    data = dict(label=label, commit=commit, at=time.strftime("%Y-%m-%d %H:%M"), minutes=minutes, cells=cells, custom=custom)
    (PAGE / f"{label}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (PAGE / f"{label}.md").write_text(table(data), encoding="utf-8")


def _cells(data):
    return {(c["cls"], c["ground"]): c for c in data["cells"]}


def cast_list(c, most=8):
    """The spells a cell cast, most used first ("ember strike 212, volt strike 40")."""
    used = sorted(((n, u[1]) for n, u in (c.get("spells") or {}).items()), key=lambda x: -x[1])
    return ", ".join(f"{n} {k}" for n, k in used[:most]) or "none read"


def custom_table(data):
    L = [f"# Measured hunting: {data['label']}", "",
         f"Game: commit {data['commit']}, measured {data['at']}. Chosen cells: each class hunted the named ground alone for about "
         f"{data['minutes']} minutes from the ground's gate, on the night server (`night.py measure --cells`).", "",
         "| Class | Ground | Level | Experience/hour | Kills/hour | Deaths | Mana potions/hour | Health potions/hour | Spells cast |",
         "|---|---|---|---|---|---|---|---|---|"]
    for c in data["cells"]:
        if c.get("error"):
            L.append(f"| {c['cls']} | {c['title']} | {c['level']} | broke: {c['error'][:80]} | | | | | |")
            continue
        L.append(f"| {c['cls']} | {c['title']} | {c['level']} | {c['xp_h']} | {c['kills_h']:.0f} | {c['died']} | {c['manaPots_h']:.0f} | "
                 f"{c['potions_h']:.0f} | {cast_list(c)} |")
    return "\n".join(L + gold_table(data)) + "\n"


def spread(xs):
    return f"{min(xs):,.0f} to {max(xs):,.0f}" if xs else "-"


def gold_table(data):
    """The money side, and how far to trust it (2026-12-28; Jay: "upgrade the play test system to get more accurate
    results"): each class's average over the grounds with its lowest and highest, and the cells that cannot be trusted."""
    good = [c for c in data["cells"] if kept(c) is not None]
    if not good:
        return []
    L = ["", "## Gold", "", "Dropped: everything its kills dropped at shop prices. Used: potions and arrows at shop prices. "
         "Nothing here depends on what the tester remembered to pick up.", "",
         "| Class | Ground | Dropped/hour | Used/hour | Kept/hour | Bodies too heavy to loot | Mana potions left |", "|---|---|---|---|---|---|---|"]
    for c in good:
        L.append(f"| {c['cls']} | {c['title']} | {c['dropped_h']:,} | {c['used_h']:,} | {kept(c):+,} | "
                 f"{c['loot']['heavy']} of {c['loot']['bodies']} | {c['mana_left']} |")
    # every class is averaged over the grounds they all finished, so nobody is judged on easier ground
    present = [cls for cls in CLASSES if any(c["cls"] == cls for c in good)]
    shared = set.intersection(*({c["ground"] for c in good if c["cls"] == cls} for cls in present))
    L += ["", f"Averages over the {len(shared)} grounds every class finished ({', '.join(sorted(shared)) or 'none'}); lowest to highest beside them:", "",
          "| Class | Kept/hour | lowest to highest | Beside the Vanguard | Jay's target | Experience/hour | lowest to highest | Deaths |",
          "|---|---|---|---|---|---|---|---|"]
    avg = {}
    for cls in present:
        cs = [c for c in good if c["cls"] == cls and c["ground"] in shared]
        if cs:
            avg[cls] = (sum(map(kept, cs)) / len(cs), [kept(c) for c in cs], [c["xp_h"] for c in cs], sum(c["died"] for c in cs))
    base = avg.get("Vanguard", (0,))[0]
    for cls, (k, ks, xs, died) in avg.items():
        share = f"{k / base:.0%}" if base > 0 else "-"
        L.append(f"| {cls} | {k:+,.0f} | {spread(ks)} | {share} | {SPLIT[cls]}% | {sum(xs) / len(xs):,.0f} | {spread(xs)} | {died} |")
    doubt = []
    for c in good:
        if c["loot"]["heavy"] > SHORT * max(1, c["loot"]["bodies"]):
            doubt.append(f"{c['cls']} on {c['title']}: its bag was too full for {c['loot']['heavy']} of {c['loot']['bodies']} bodies, so a real player would have gone to town")
        if c["cls"] in ("Arcanist", "Mystic") and c["mana_left"] < 5:
            doubt.append(f"{c['cls']} on {c['title']}: nearly out of mana potions, so it hunted short")
        if c["seconds"] < data["minutes"] * 60 * 0.8:
            doubt.append(f"{c['cls']} on {c['title']}: only {c['seconds'] // 60} minutes long")
    doubt += [f"{c['cls']} on {c['title']}: broke ({c['error'][:80]})" for c in data["cells"] if c.get("error")]
    L += ["", "**Read with care:**" if doubt else "No cell was cut short, overloaded or broken.", ""] + [f"- {d}" for d in doubt]
    luck = [f"{c['cls']} on {c['title']}: {w} {n}" for c in good for w, n in c["loot"].get("lucky", {}).items()]
    if luck:
        L += ["", f"Lucky drops worth {LUCKY} gold or more, left out of the figures: " + "; ".join(luck) + "."]
    un = {}
    for c in good:
        for w, n in c["loot"]["unpriced"].items():
            un[w] = un.get(w, 0) + n
    if un:
        L += ["", "Dropped but not counted (no shop price known): " + ", ".join(f"{w} {n}" for w, n in sorted(un.items(), key=lambda x: -x[1])[:15]) + "."]
    return L


def selftest():
    lines = ["  1.0  loot: Loot of a meadow wolf: {3031|3 gold coins}, {3577|2 meat}.", "  1.0  message: You looted none of the dropped gold.",
             "  1.0  message: Attention! The loot you are trying to pick up is too heavy for you to carry.",
             "  2.0  loot: Loot of a burrow mole: {3035|a platinum coin}, {3012|a wolf tooth chain}, {9|an odd thing}, {8|a crown armor}.",
             "  3.0  loot: Loot of a meadow wolf: nothing."]
    got = loot_read(lines, {"meat": 2, "wolf tooth chain": 100, "crown armor": 12000}, {3577: "meat", 3012: "wolf tooth chain"}.get)
    ok = got == dict(coins=103, goods=104, bodies=3, heavy=1, unpriced={"odd thing": 1}, lucky={"crown armor": 1})
    mk = lambda cls, ground, d, u, heavy=0: dict(cls=cls, ground=ground, title=ground, error=None, dropped_h=d, used_h=u, xp_h=100, died=0,
                                                 mana_left=50, seconds=900, loot=dict(heavy=heavy, bodies=10, unpriced={}))
    text = "\n".join(gold_table(dict(minutes=15, cells=[mk("Vanguard", "a", 4000, 0), mk("Vanguard", "b", 9000, 0),
                                                        mk("Arcanist", "a", 3000, 2000, heavy=5)])))
    ok = ok and "| Arcanist | +1,000 | 1,000 to 1,000 | 25% | 30%" in text and "bag was too full for 5 of 10" in text
    print("nightrun measure selftest:", "ok" if ok else f"FAILED {got}\n{text}")
    return ok


def table(data):
    if data.get("custom"):
        return custom_table(data)
    L = [f"# Measured hunting: {data['label']}", "",
         f"Game: commit {data['commit']}, measured {data['at']}. Each class hunted each ground alone for about "
         f"{data['minutes']} minutes from the ground's gate, on the night server (`night.py measure`).", "",
         "| Class | Ground | Level | Kills/hour | Deaths | Mana potions/hour | Health potions/hour | Experience/hour | "
         "Damage/hour | from weapon hits | spells | sword skills |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    cs = _cells(data)
    for cls in CLASSES:
        for ground, level in GROUNDS:
            c = cs.get((cls, ground))
            if not c:
                continue
            if c.get("error"):
                L.append(f"| {cls} | {c['title']} | {level} | broke: {c['error'][:80]} | | | | |")
                continue
            L.append(f"| {cls} | {c['title']} | {level} | {c['kills_h']:.0f} | {c['died']} | {c['manaPots_h']:.0f} | "
                     f"{c['potions_h']:.0f} | {c['xp_h']} | {dmg(c)} |")
    L += ["", "| Class | Kills/hour over the three grounds | Deaths | Mana potions/hour |", "|---|---|---|---|"]
    for cls, (k, d, m) in totals(data).items():
        L.append(f"| {cls} | {k:.0f} | {d} | {m:.0f} |")
    return "\n".join(L + gold_table(data)) + "\n"


def dmg(c):
    d = c.get("damage_h")
    if not d or not d["all"]:
        return "not read | | |"
    return f"{d['all']} | {d['weapon'] / d['all']:.0%} | {d['spell'] / d['all']:.0%} | {d['skill'] / d['all']:.0%}"


def totals(data):
    """Per class over its three grounds: kills per hour and mana potions per hour (by total time), deaths."""
    out = {}
    for cls in CLASSES:
        cs = [c for c in data["cells"] if c["cls"] == cls and not c.get("error")]
        secs = sum(c["seconds"] for c in cs) or 1
        out[cls] = (sum(c["kills"] for c in cs) * 3600 / secs, sum(c["died"] for c in cs),
                    sum(c["manaPots"] for c in cs) * 3600 / secs)
    return out


def dmg_change(x, y):
    dx, dy = (x.get("damage_h") or {}).get("all"), (y.get("damage_h") or {}).get("all")
    if not dx or not dy:
        return "not read | |"
    return f"{dx} | {dy} | {(dy - dx) / dx:+.0%}"


def compare(a, b):
    A, B = (json.loads((PAGE / f"{x}.json").read_text(encoding="utf-8")) for x in (a, b))
    ca, cb = _cells(A), _cells(B)
    L = [f"# Measured hunting: {a} against {b}", "",
         f"Before: commit {A['commit']} ({A['at']}). After: commit {B['commit']} ({B['at']}).", "",
         "| Class | Ground | Kills/hour before | after | change | Deaths before | after | Mana potions/hour before | after | "
         "Damage/hour before | after | change |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for cls in CLASSES:
        for ground, _ in GROUNDS:
            x, y = ca.get((cls, ground)), cb.get((cls, ground))
            if not x or not y or x.get("error") or y.get("error"):
                continue
            ch = (y["kills_h"] - x["kills_h"]) / max(1.0, x["kills_h"])
            L.append(f"| {cls} | {x['title']} | {x['kills_h']:.0f} | {y['kills_h']:.0f} | {ch:+.0%} | {x['died']} | {y['died']} | "
                     f"{x['manaPots_h']:.0f} | {y['manaPots_h']:.0f} | {dmg_change(x, y)} |")
    L += ["", "| Class | Kills/hour before | after | change | Deaths before | after | Mana potions/hour before | after |",
          "|---|---|---|---|---|---|---|---|"]
    ta, tb = totals(A), totals(B)
    worst = 0.0
    for cls in CLASSES:
        ch = (tb[cls][0] - ta[cls][0]) / max(1.0, ta[cls][0])
        worst = max(worst, abs(ch))
        L.append(f"| {cls} | {ta[cls][0]:.0f} | {tb[cls][0]:.0f} | {ch:+.0%} | {ta[cls][1]} | {tb[cls][1]} | "
                 f"{ta[cls][2]:.0f} | {tb[cls][2]:.0f} |")
    text = "\n".join(L) + "\n"
    (PAGE / f"{a}_vs_{b}.md").write_text(text, encoding="utf-8")
    print(text)
    return worst <= 0.10


def main(argv):
    if argv and argv[0] == "compare":
        return 0 if compare(argv[1], argv[2]) else 1
    minutes = 15.0
    if "--minutes" in argv:
        i = argv.index("--minutes")
        minutes = float(argv[i + 1])
        del argv[i:i + 2]
    rounds = None
    if "--rounds" in argv:                      # (a smoke test of the tool itself: the first rounds only)
        i = argv.index("--rounds")
        rounds = int(argv[i + 1])
        del argv[i:i + 2]
    plan = None
    if "--cells" in argv:                       # (SP2) chosen cells
        i = argv.index("--cells")
        plan = parse_cells(argv[i + 1])
        del argv[i:i + 2]
    if not argv:
        print(__doc__)
        return 2
    if NC.jay_playing():
        print("measure: Jay's own game client is open: not starting")
        return 3
    NC.setup()
    cells = run(argv[0], minutes, rounds, plan)
    print(table(json.loads((PAGE / f"{argv[0]}.json").read_text(encoding="utf-8"))))
    return 0 if not any(c.get("error") for c in cells) else 1
