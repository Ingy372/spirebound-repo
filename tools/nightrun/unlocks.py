"""What each class can earn by level, and how the testers earn it (Jay, 2026-12-22: "they should probably auto complete
quests or be set to run the quests when the level req is right. that way they stay on top of gear, spells and
unlocks").

Reads the game's own tables (lib/spirebound/quests.lua, highrest_quests.lua, gear_data.lua's tier levels, spells.lua)
and gives, per class, every quest, outfit addon, weapon tier, spell and unlock of the open floors with its level, what
it gives, and how a tester plays it ("played": the NPC talk, the hunt, the report) or "skipped: why". Writes
docs/playtests/night/UNLOCKS.md for Jay; head.py's unlock_errands() works through the "played" rows at each town trip.

Run: python tools/nightrun/unlocks.py   (selftest: python tools/nightrun/unlocks.py selftest)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"
OUT_MD = ROOT / "docs" / "playtests" / "night" / "UNLOCKS.md"
CLASSES = ("Vanguard", "Ranger", "Arcanist", "Mystic")
VOC_ID = {1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard"}
OPEN_FLOORS = (1, 2)
FLOOR_LEVEL = {1: 1, 2: 35}            # a quest with no level of its own: the floor's (Floor 2 opens at 35)
NOT_YET = {"escort": "an escort: the testers cannot walk someone home yet",
           "collect": "a collecting quest (stones or parts found on the map): the testers do not search for them yet",
           "deliver": "a delivery (an item carried to someone): the testers do not carry quest items yet",
           "key": "picked up by itself from a monster: nothing to do"}
# chains the game builds in code (not rows the table can read): followed through the Journal's "Next" line
CHAINS = [("The First Climb", 1, "Floor 1's story, chapter by chapter", "followed through the Journal's Next line"),
          ("The Herd Road", 35, "Floor 2's story", "skipped: its chapters are not in the testers' errands yet"),
          ("The Dusk writs", 1, "night-time writs", "skipped: the testers do not hunt at the hour the writs need"),
          ("The Oathroom", 1, "the oath trial", "skipped: a trial room the testers do not enter yet")]


def blocks(text: str) -> list[str]:
    """Pure: every '{ id = "..." ... }' table in a Lua text, braces balanced."""
    out = []
    for m in re.finditer(r'\{\s*id = "', text):
        depth, i = 0, m.start()
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    out.append(text[m.start():i + 1])
                    break
            i += 1
    return out


def field(b: str, key: str):
    m = re.search(rf'(?<![\w.]){key} = ("([^"]*)"|-?[\d.]+|true)', b)
    if not m:
        return None
    return m.group(2) if m.group(2) is not None else (True if m.group(1) == "true" else float(m.group(1)))


def quests(text: str, floor_default: int = 1) -> list[dict]:
    """Pure: the quests of a quests table, one dict each."""
    out = []
    for b in blocks(text):
        if field(b, "giver") is None:
            continue
        rew = re.search(r"reward = \{([^}]*)\}", b)
        reward = rew.group(1) if rew else ""
        exp = re.search(r"exp = (\d+)", reward) or re.search(r"(?<![\w.])exp = (\d+)", b)
        gold = re.search(r"gold = (\d+)", reward)
        voc = field(b, "vocation")
        fl = int(field(b, "floor") or floor_default)
        out.append(dict(id=field(b, "id"), name=field(b, "name") or field(b, "addonName"), giver=field(b, "giver"),
                        floor=fl, level=int(field(b, "minLevel") or (FLOOR_LEVEL.get(fl, 1))),
                        kind=field(b, "kind") or "kill", target=field(b, "target"), count=int(field(b, "count") or 0),
                        requires=field(b, "requires"), cls=VOC_ID.get(int(voc)) if voc else None,
                        addon=field(b, "addonName"), exp=int(exp.group(1)) if exp else 0,
                        gold=int(gold.group(1)) if gold else 0, temper="temper = true" in reward,
                        gear="gear = true" in reward))
    return out


def all_quests() -> list[dict]:
    q = quests((LIB / "quests.lua").read_text(encoding="utf-8"), 1)
    q += quests((LIB / "highrest_quests.lua").read_text(encoding="utf-8"), 2)
    q = [x for x in q if x["floor"] in OPEN_FLOORS]
    by = {x["id"]: x for x in q}
    for _ in range(3):                  # a quest after another can be no earlier than the one before it
        for x in q:
            if x["requires"] in by:
                x["level"] = max(x["level"], by[x["requires"]]["level"])
    return q


def tier_levels() -> dict[int, dict[int, int]]:
    text = (LIB / "gear_data.lua").read_text(encoding="utf-8")
    m = re.search(r"TIER_LEVEL = \{(.*?)\n\}", text, re.S)
    out = {}
    for f, body in re.findall(r"\[(\d+)\] = \{([^}]*)\}", m.group(1) if m else ""):
        out[int(f)] = {int(t): int(n) for t, n in re.findall(r"\[(\d+)\] = (\d+)", body)}
    return out


def how(q: dict, hunted: set[str]) -> str:
    """Pure: 'played' when a tester plays the quest for real, else 'skipped: why'."""
    if q["kind"] in NOT_YET:
        return "skipped: " + NOT_YET[q["kind"]]
    if q["giver"] == "Guide Pell":
        return "played in the Arrival Yard"
    if q["target"] and q["target"] not in hunted:
        return f"skipped: {q['target']} lives on no ground the testers hunt alone (a boss, a rare or a party ground): not sought yet"
    return "played"


def rows(cls: str, hunted: set[str]) -> list[dict]:
    """Every row of the class's table, by level."""
    out = []
    for q in all_quests():
        if q["cls"] not in (None, cls):
            continue
        gives = ", ".join(x for x in (f"{q['exp']:,} experience" if q["exp"] else "", f"{q['gold']:,} gold" if q["gold"] else "",
                                      "the tempered weapon" if q["temper"] else "", "gear" if q["gear"] else "",
                                      q["addon"] or "") if x) or "-"
        kind = "outfit addon" if q["addon"] else ("job" if q["floor"] == 2 and not q["exp"] else "quest")
        what = f"{q['count']} {q['target']}" if q["target"] else q["kind"]
        out.append(dict(level=q["level"], kind=kind, name=q["name"], who=q["giver"], what=what, gives=gives,
                        how=how(q, hunted), quest=q))
    for f, tiers in tier_levels().items():
        if f not in OPEN_FLOORS:
            continue
        for t in range(1, 6):
            out.append(dict(level=tiers.get(t, 1 if f == 1 else 35), kind="weapon tier", name=f"Floor {f} weapon, tier {t}",
                            who="Weaponsmith Garrick" if f == 1 else "Floor 2's smith", what="3 shards and the gold",
                            gives="a stronger weapon", how="played" if f == 1 else "skipped: Floor 2's smith is not in the testers' errands yet"))
    out.append(dict(level=10, kind="weapon", name="The barracks weapon", who="Captain Dorrow", what="ask at level 10",
                    gives="the class weapon", how="played"))
    out.append(dict(level=30, kind="protection", name="The five blessings", who="the command !bless", what="10,000 gold",
                    gives="keeps items and experience on death", how="played"))
    out.append(dict(level=35, kind="unlock", name="Floor 2", who="the Stair", what="the climb", gives="Highrest and its grounds",
                    how="played"))
    for name, lv, gives, h in CHAINS:
        out.append(dict(level=lv, kind="story", name=name, who="the Journal", what="-", gives=gives, how=h))
    out.append(dict(level=1, kind="spells", name="Every spell of the class", who="-", what="its level",
                    gives="learned by itself at its level", how="nothing to do (the game gives them)"))
    return sorted(out, key=lambda r: (r["level"], r["kind"], r["name"]))


def hunted_monsters() -> set[str]:
    sys.path.insert(0, str(ROOT / "maps"))
    import floor1_plan, floor2_plan  # noqa: E401
    sys.path.insert(0, str(Path(__file__).parent))
    from head import ground_monsters
    return {n for c in list(floor1_plan.CAMPS) + list(floor2_plan.CAMPS) for n, _ in ground_monsters(c)}


def write() -> None:
    hunted = hunted_monsters()
    md = ["# What each class earns by level, and how the testers earn it (generated)", "",
          "*Made by `tools/nightrun/unlocks.py` from the game's quest, tier and spell tables. Jay, 2026-12-22: \"they "
          "should probably auto complete quests or be set to run the quests when the level req is right. that way they "
          "stay on top of gear, spells and unlocks.\"*", "",
          "On every town trip a tester does each **played** row its level allows and has not done: it talks to the person, "
          "hunts what they ask on a ground where it lives, and reports back. A **skipped** row is listed in the night "
          "report with its reason the first time a tester reaches its level.", ""]
    for cls in CLASSES:
        md += [f"## {cls}", "", "| Level | Kind | Name | From | Needs | Gives | Testers |", "|---|---|---|---|---|---|---|"]
        for r in rows(cls, hunted):
            md.append(f"| {r['level']} | {r['kind']} | {r['name']} | {r['who']} | {r['what']} | {r['gives']} | {r['how']} |")
        md.append("")
    OUT_MD.write_bytes("\n".join(md).encode())


def selftest() -> bool:
    text = ('list = {\n{ id = "q1", floor = 1, name = "Boars", giver = "Miller Agna", target = "Bristle Boar", count = 15,\n'
            ' reward = { exp = 4950, gold = 600 }, offer = "Hunt {x}" },\n'
            '{ id = "o1", vocation = 4, addon = 1, addonName = "the Cape", giver = "Captain Dorrow", target = "Moonhowl",\n'
            ' count = 1, minLevel = 14, exp = 6000, offer = "a" },\n'
            '{ id = "e1", floor = 1, kind = "escort", giver = "Captain Dorrow", minLevel = 23, reward = { exp = 9000 } } }')
    q = quests(text)
    ok = [x["id"] for x in q] == ["q1", "o1", "e1"] and q[1]["cls"] == "Vanguard" and q[1]["level"] == 14 \
        and q[1]["exp"] == 6000 and q[0]["gold"] == 600 and q[2]["kind"] == "escort"
    ok = ok and how(q[0], {"Bristle Boar"}) == "played" and how(q[1], {"Bristle Boar"}).startswith("skipped: Moonhowl") \
        and how(q[2], set()).startswith("skipped: an escort")
    ok = ok and tier_levels().get(1, {}).get(5) == 30 and len(all_quests()) > 20
    print("nightrun unlocks selftest: " + ("ok" if ok else f"FAILED ({q})"))
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        sys.exit(0 if selftest() else 1)
    write()
    print(f"wrote {OUT_MD.relative_to(ROOT)}")
