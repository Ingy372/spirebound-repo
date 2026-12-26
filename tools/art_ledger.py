#!/usr/bin/env python3
"""PL3: the art ledger. Counts the art job from the files, so it is never counted by hand again.

    python tools/art_ledger.py            write docs/ART_LEDGER.md and print the totals
    python tools/art_ledger.py --check    the same, and fail if a counted row no longer matches the road table of
                                          2026-12-22 without a reason written in REASONS below
    python tools/art_ledger.py --selftest

What it reads (never memory):
  art/APPROVED.txt                    the sprites Jay approved ("ours")
  art/creatures/game/creatures.json   our drawn looks and the look number each one takes in the game
  server/data-spirebound/monster/     every monster file's look (lookType), Floor 1 and Floor 2
  server/data-spirebound/npc/         every NPC file's look
  art/houseset/game/houseset.json     the custom house set
  art/items/game/items.json           our own item icons (the Armoury)
  approvals/items/*.json              art waiting for the lead or Jay
A look is "ours" when its number belongs to one of our drawn creatures. Each of our looks has one owner: the file
whose name is the creature's name (or starts or ends with it). Any other file wearing that look is a "cousin".
A look that is not ours is a Tibia look (a placeholder). Rows the files cannot tell (spell art, the shop, companions,
interface pieces...) are carried from the road table, marked "by hand", with the task that will make them countable.
"""
from __future__ import annotations

import glob
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DP = ROOT / "server" / "data-spirebound"
OUT = ROOT / "docs" / "ART_LEDGER.md"

# Floors 1 and 2's bosses (roadmap PL2's list)
BOSSES = ["Gate Hound", "Axe-Lord", "Bramblejaw", "Oathkeeper", "Underkeeper", "Drain Matron", "Sluice Warden", "Old Tusk",
          "Hollowfang", "Briar Mother", "Vault Warden", "Drowned Warden", "Horn Brute", "Crowned Aurochs"]
CLASSES = ["vanguard", "ranger", "arcanist", "mystic"]
SEXED = {"vanguard": "vanguard_f", "ranger": "ranger_f", "arcanist": "arcanist_m", "mystic": "mystic_m"}

# The road table of 2026-12-22 (ROADMAP.md, "The road to 100%" (b)): pieces, approved, waiting, sketched, not started
ROAD = {
    "Creatures, Floor 1": (79, 53, 0, 0, 26),
    "Creatures, Floor 2": (23, 8, 1, 0, 15),
    "Bosses, Floors 1 and 2": (14, 11, 1, 0, 2),
    "NPCs (every NPC file)": (79, 20, 0, 0, 59),
    "Class looks": (8, 8, 1, 0, 0),
    "Addons": (16, 14, 0, 2, 0),
    "House set": (12, 12, 0, 0, 0),
    "Armoury item icons": (9, 9, 0, 0, 0),
}
# Why a counted row may differ from the road table (the --check passes when a reason is written here)
REASONS = {
    "NPCs (every NPC file)": "the road table counted 79 NPC files for Floors 1 and 2; the tool counts every file in "
                            "npc/ (the town's helpers and hired staff too), and it lists cousins apart from our own looks",
    "House set": "the road table counted 12 objects by eye; the house set file holds 13 objects (47 pieces)",
    "Creatures, Floor 2": "the Crowned Aurochs, Sunscale, the Mesa Wyrmling and the Fell Wether went into the game in "
                          "their own looks on 2026-12-25; the road table is older (and its own row adds up to 24, not 23)",
    "Bosses, Floors 1 and 2": "the Crowned Aurochs went into the game in its own look on 2026-12-25, the Vault Warden and the "
                              "Drowned Warden took theirs on 2026-12-26; the road table is older",
    "Creatures, Floor 1": "since the road table, Floor 1's cousins and six creatures drawn on Tibia figures (the Vault Warden, "
                          "Keep Warden, Duskfang, the Grey Foreman, the Drowned Warden and Patrolman Teodric, "
                          "art/creatures/local_looks.json) took looks of their own",
    "Addons": "art/APPROVED.txt still lists both Arcanist addons from the first round; the road table counted the "
              "Arcanist's sash, sent back for more detail, as sketched (its redraw is on the approvals page)",
    "Class looks": "the road table's 'waiting' 1 is the Arcanist's arm swing, a walk not a look: the tool counts looks",
}
# Rows the files cannot count yet: (pieces, approved, waiting, sketched, not started, task that makes them countable)
BY_HAND = {
    "Spell art for the new ladder": (37, 0, 0, 0, 37, "PL7"),
    "Mounts": (7, 1, 3, 2, 1, "HL9, HL10"),
    "Riders": (8, 0, 4, 0, 4, "HL17, HL18"),
    "Hired companions": (3, 0, 0, 0, 3, "AI6"),
    "Azhrakkar redesign (Floor 10)": (3, 0, 0, 0, 3, "QA25"),
    "Money monster banner renders": (15, 0, 0, 0, 15, "N6"),
    "Once-a-season monsters": (6, 0, 0, 0, 6, "AI2i2"),
    "Ascended weapon icons": (12, 0, 0, 0, 12, "WA9"),
    "Other custom item icons": (116, 0, 7, 0, 109, "PL6"),
    "Interface pieces requested": (9, 0, 0, 0, 9, "PL8"),
}


# a look whose name matches no monster: the monster it was drawn for (the generator's base entry, tools/gen_monsters.py)
OWNER_OF = {"bristleback": "Bristle Boar"}


def snake(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


LOCAL_LOOKS = ROOT / "art" / "creatures" / "local_looks.json"   # look numbers only; the pictures stay on the PC


def approved() -> set[str]:
    ok = {l.strip() for l in (ROOT / "art" / "APPROVED.txt").read_text(encoding="utf-8").splitlines()
          if l.strip() and not l.startswith("#")}
    # the creatures drawn on Tibia's figures (Q199) are packed only after Jay's yes; their pictures are not in the repo
    return ok | {c["name"] for c in json.loads(LOCAL_LOOKS.read_text(encoding="utf-8"))["looks"]}


def our_looks() -> dict[int, str]:
    """look number -> our creature's name (people take a new number; creatures may replace a Tibia number)"""
    looks = {}
    for f in (ROOT / "art" / "creatures" / "game" / "creatures.json", LOCAL_LOOKS):
        d = json.loads(f.read_text(encoding="utf-8"))
        for c in d.get("creatures") or d["looks"]:
            if c.get("new_look"):
                looks[int(c["new_look"])] = c["name"]
            for l in c.get("looks", []):
                looks[int(l)] = c["name"]
    return looks


def look_of(text: str) -> int | None:
    m = re.search(r"lookType\s*=\s*(\d+)", text) or re.search(r"local\s+l\s*=\s*\{\s*(\d+)", text)
    return int(m.group(1)) if m else None


def files(kind: str) -> list[dict]:
    out = []
    if kind == "monster":
        for f in sorted(glob.glob(str(DP / "monster" / "**" / "*.lua"), recursive=True)):
            t = Path(f).read_text(encoding="utf-8", errors="replace")
            m = re.search(r'createMonsterType\("([^"]+)"', t)
            rel = Path(f).relative_to(DP / "monster").as_posix()
            floor = 1 if rel.startswith("floor1/") else (int(re.match(r"floors/f(\d+)_", rel).group(1)) if rel.startswith("floors/f") else 0)
            out.append(dict(file=rel, name=m.group(1) if m else Path(f).stem, look=look_of(t), floor=floor))
    else:
        for f in sorted(glob.glob(str(DP / "npc" / "*.lua"))):
            t = Path(f).read_text(encoding="utf-8", errors="replace")
            m = re.search(r'npcName\s*=\s*"([^"]+)"', t) or re.search(r'createNpcType\("([^"]+)"', t)
            out.append(dict(file=Path(f).name, name=m.group(1) if m else Path(f).stem, look=look_of(t), floor=0))
    return out


def owners(all_files: list[dict], looks: dict[int, str]) -> dict[int, str]:
    """each of our looks -> the one file that owns it"""
    own = {}
    for look, cname in looks.items():
        wearing = [f for f in all_files if f["look"] == look]
        bare = cname.replace("_", "")                                    # "blightwasp" is the Blight Wasp's
        flat = lambda f: snake(f["name"]).replace("_", "")
        exact = [f for f in wearing if flat(f) == bare or Path(f["file"]).stem.replace("_", "") == bare]
        near = [f for f in wearing if flat(f).startswith(bare) or flat(f).endswith(bare) or bare.startswith(flat(f))]
        named = [f for f in wearing if f["name"] == OWNER_OF.get(cname)]
        pick = named or exact or near or (wearing if len(wearing) == 1 else [])   # a look only one file wears is that file's
        if pick:
            own[look] = pick[0]["file"]
    return own


def classify(f: dict, looks: dict[int, str], own: dict[int, str], ok: set[str]) -> str:
    if f["look"] is None:
        return "look not read"
    if f["look"] not in looks:
        return "Tibia look"
    if own.get(f["look"]) != f["file"]:
        return "cousin"
    return "ours, approved" if looks[f["look"]] in ok else "ours, waiting"


def row(name: str, members: list[dict], kinds: dict[str, str]) -> dict:
    c = defaultdict(list)
    for f in members:
        c[kinds[f["file"]]].append(f["name"])
    return dict(name=name, pieces=len(members), approved=len(c["ours, approved"]), waiting=len(c["ours, waiting"]),
                sketched=0, todo=len(c["Tibia look"]) + len(c["cousin"]) + len(c["look not read"]), lists=c)


def count() -> tuple[list[dict], dict]:
    ok, looks = approved(), our_looks()
    mons, npcs = files("monster"), files("npc")
    own = owners(mons + npcs, looks)
    kinds = {f["file"]: classify(f, looks, own, ok) for f in mons + npcs}
    rows = [row("Creatures, Floor 1", [m for m in mons if m["floor"] == 1], kinds),
            row("Creatures, Floor 2", [m for m in mons if m["floor"] == 2], kinds)]
    boss = []
    for b in BOSSES:
        hit = [m for m in mons if m["floor"] in (1, 2) and snake(b) in snake(m["name"])]
        boss.append(hit[0] if hit else dict(file=f"(no file: {b})", name=b, look=None, floor=0))
    for b in boss:
        kinds.setdefault(b["file"], "look not read")
    rows.append(row("Bosses, Floors 1 and 2", boss, kinds))
    rows.append(row("NPCs (every NPC file)", npcs, kinds))
    base = [c for c in CLASSES] + [SEXED[c] for c in CLASSES]
    adds = [f"{b}_a{i}" for b in base for i in (1, 2)]
    for name, names in (("Class looks", base), ("Addons", adds)):
        have = [n for n in names if n in ok]
        rows.append(dict(name=name, pieces=len(names), approved=len(have), waiting=0, sketched=0,
                         todo=len(names) - len(have), lists={"ours, approved": have, "not approved": [n for n in names if n not in ok]}))
    hs = json.loads((ROOT / "art" / "houseset" / "game" / "houseset.json").read_text(encoding="utf-8"))
    objs = sorted({re.sub(r"_(\d+|[nsew]|ne|nw|se|sw|[a-d]|top|bottom|left|right|tl|tr|bl|br)$", "", p["name"]) for p in hs["pieces"]})
    waiting = [p["name"] for p in hs["pieces"] if p.get("approved") is False]
    rows.append(dict(name="House set", pieces=len(objs), approved=len(objs) if hs.get("approved") and not waiting else 0,
                     waiting=len(waiting), sketched=0, todo=0, lists={"objects": objs}))
    am = json.loads((ROOT / "art" / "items" / "game" / "items.json").read_text(encoding="utf-8"))
    rows.append(dict(name="Armoury item icons", pieces=len(am["pieces"]), approved=len(am["pieces"]), waiting=0, sketched=0,
                     todo=0, lists={"items": [str(p.get("label") or p["item"]) for p in am["pieces"]]}))
    open_art = []
    for f in sorted(glob.glob(str(ROOT / "approvals" / "items" / "*.json"))):
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        if d.get("kind") == "art" and d.get("status") == "open":
            open_art.append(d.get("title", d.get("id")))
    return rows, dict(open_art=open_art, own=own, looks=looks)


def write(rows: list[dict], extra: dict) -> tuple[str, list[str]]:
    from datetime import date
    L = [f"# The art ledger ({date.today().isoformat()})", "",
         "Written by `python tools/art_ledger.py` (roadmap PL3) from the files, never by hand. \"Ours\" means drawn by us "
         "and listed in `art/APPROVED.txt`; a \"cousin\" wears another of our creatures' looks; a \"Tibia look\" is a "
         "placeholder. Rows marked *by hand* are carried from the road table of 2026-12-22 until their task makes them countable.", "",
         "| Art | Pieces | Approved and in the game | Built, waiting | Sketched | Not started | Road table said | Source |",
         "|---|---|---|---|---|---|---|---|"]
    problems = []
    tot = [0, 0, 0, 0, 0]
    for r in rows:
        nums = (r["pieces"], r["approved"], r["waiting"], r["sketched"], r["todo"])
        road = ROAD.get(r["name"])
        same = road is None or tuple(road) == nums
        if not same and r["name"] not in REASONS:
            problems.append(f"{r['name']}: counted {nums}, road table {road}, and no reason is written down")
        note = "" if road is None else ("same" if same else "/".join(map(str, road)))
        L.append(f"| {r['name']} | {nums[0]} | {nums[1]} | {nums[2]} | {nums[3]} | {nums[4]} | {note} | counted |")
        tot = [a + b for a, b in zip(tot, nums)]
    for name, v in BY_HAND.items():
        L.append(f"| {name} | {v[0]} | {v[1]} | {v[2]} | {v[3]} | {v[4]} | same | *by hand* ({v[5]}) |")
        tot = [a + b for a, b in zip(tot, v[:5])]
    L.append(f"| **Total (without the shop and the stock spell visuals)** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]}** | **{tot[4]}** | about 380 / 75 / 16 / 4 / 286 | |")
    L += ["", f"**In short:** {tot[1]} of {tot[0]} pieces are ours and approved ({round(100 * tot[1] / max(1, tot[0]))}%); "
          f"{tot[2]} wait for the lead or Jay; {tot[4]} are not started.", "",
          "Why the total is larger than the road table's \"about 380\": that total was added by hand, and the road table's own "
          "rows add up to about 460; this ledger also counts every NPC file (not only Floors 1 and 2's), and the bosses "
          "are counted both in their floor's creatures and in their own row, as the road table did.", ""]
    if any(r["name"] in REASONS and ROAD.get(r["name"]) != (r["pieces"], r["approved"], r["waiting"], r["sketched"], r["todo"]) for r in rows):
        L += ["## Why some rows differ from the road table", ""]
        for r in rows:
            if r["name"] in REASONS and ROAD.get(r["name"]) != (r["pieces"], r["approved"], r["waiting"], r["sketched"], r["todo"]):
                L.append(f"- **{r['name']}:** {REASONS[r['name']]}.")
        L.append("")
    L += ["## Art waiting on the approvals page", ""] + ([f"- {t}" for t in extra["open_art"]] or ["- none"]) + [""]
    L += ["## Who still wears a placeholder (the lists PL4 and PL5 work from)", ""]
    for r in rows:
        lists = r["lists"]
        for k in ("Tibia look", "cousin", "look not read", "ours, waiting", "not approved"):
            if lists.get(k):
                L.append(f"- **{r['name']}, {k} ({len(lists[k])}):** {', '.join(sorted(lists[k]))}")
    L.append("")
    return "\n".join(L), problems


WEEKLY = ROOT / "WEEKLY_REPORT.md"
QUOTE = "- **The art job, counted** (refreshed by `python tools/art_ledger.py`; the full table is `docs/ART_LEDGER.md`): "


def quote_in_weekly(text: str) -> None:
    """the weekly report's marked line gets the ledger's totals (the line is added once by hand to a new report)"""
    if not WEEKLY.exists():
        return
    short = next((l for l in text.splitlines() if l.startswith("**In short:**")), "")
    b = WEEKLY.read_bytes()
    crlf = b"\r\n" in b
    lines = b.decode("utf-8").replace("\r\n", "\n").split("\n")
    hit = [i for i, l in enumerate(lines) if l.startswith(QUOTE)]
    if not hit:
        print("art_ledger: WEEKLY_REPORT.md has no art ledger line to refresh (add one starting with: " + QUOTE.strip() + ")")
        return
    lines[hit[0]] = QUOTE + short.replace("**In short:** ", "")
    out = "\n".join(lines)
    WEEKLY.write_bytes((out.replace("\n", "\r\n") if crlf else out).encode("utf-8"))
    print("art_ledger: quoted in WEEKLY_REPORT.md")


def selftest() -> None:
    assert snake("Axe-Lord of the Stair") == "axe_lord_of_the_stair"
    assert look_of("monster.outfit = {\n\tlookType = 2209, lookHead = 0") == 2209
    assert look_of("local l = { 138, 58, 77, 77, 115, 0 } -- a robed townswoman") == 138
    looks = {2001: "bandit"}
    fs = [dict(file="floor1/bandit.lua", name="Bandit", look=2001), dict(file="floor1/bandit_scout.lua", name="Bandit Scout", look=2001),
          dict(file="floor1/rat.lua", name="Rat", look=21)]
    own = owners(fs, looks)
    assert own == {2001: "floor1/bandit.lua"}, own
    k = [classify(f, looks, own, {"bandit"}) for f in fs]
    assert k == ["ours, approved", "cousin", "Tibia look"], k
    assert classify(fs[0], looks, own, set()) == "ours, waiting"
    print("art_ledger selftest: OK")


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        selftest()
        return 0
    rows, extra = count()
    text, problems = write(rows, extra)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| Art") or line.startswith("**In short"):
            print(line)
    print(f"art_ledger: wrote {OUT.relative_to(ROOT)}")
    quote_in_weekly(text)
    for p in problems:
        print("DIFFERS:", p)
    return 1 if problems and "--check" in argv else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
