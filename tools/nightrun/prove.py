"""Proof runs (design 14.1, roadmap NR8): one behaviour each, a few minutes each, from a prepared state on the night
server, through the real path (the same tester code a night run uses, a real client, the real game).

    python tools/nightrun/night.py prove <name>      one proof
    python tools/nightrun/night.py prove all         every proof in turn (one client window at a time)
    python tools/nightrun/night.py prove list        the proofs and their last result

How a state is prepared (said in every result): the proof character "Pilot Proof" on the night server's own database
is re-made for each proof by copying one of the night testers (its character row, items, saved progress and quest
storage), then its level, gold, place and items are changed in that database while it is offline. Nothing is done in
the game by a test command: the testers are players.

Results go to .local/nightrun/proofs.json (read by every night report: a behaviour without a passing proof is listed
as unproven) and docs/playtests/night/proofs.md; each result has a picture of the real client in
.local/nightrun/proofs/<name>.png.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path

import client as NC

ROOT = Path(__file__).resolve().parents[2]
OUT = NC.OUT / "proofs"
RESULTS = NC.OUT / "proofs.json"
PAGE = NC.ROOT / "docs" / "playtests" / "night" / "proofs.md"   # (the repository, also when this file runs from a frozen export)
CHAR, ACCOUNT, TAG = "Pilot Proof", "autopilot", "proof"
POTIONS = (266, 236, 239, 268, 237, 238)
COIN_IDS = (3031, 3035, 3043)
# per class: base health/mana/capacity gains per level after 8 (server/core-overrides/XML/vocations.xml)
GAIN = {"Vanguard": (15, 5, 25), "Ranger": (10, 15, 20), "Arcanist": (5, 30, 10), "Mystic": (5, 30, 10)}
SOURCE = {"Vanguard": "Pilot Dusk Vanguard", "Ranger": "Pilot Dusk Ranger", "Arcanist": "Pilot Dusk Arcanist",
          "Mystic": "Pilot Dusk Mystic"}


# HL13: Floor 2 open on the night server, as after the Axe-Lord's first fall: the two rows a first clear writes to the
# key-value store (lib/spirebound/floors.lua Floors.recordClear; credited to test characters, copied from a test clear)
F2_KV = {
    "spirebound-floors.floor-1": "2ADD010A1C0A0F6669656C64426F7373446561644174120919000000E6F3C1DA410A150A0F6669656C64426F737343726564697412022A000A150A086475726174696F6E12091900000000000042400A190A076C617374486974120E0A0C50696C6F742057617264656E0A5B0A066372656469741251224F0A0E0A0C50696C6F742057617264656E0A0D0A0B50696C6F742053636F75740A100A0E50696C6F742056616E67756172640A0E0A0C50696C6F74204865616C65720A0C0A0A50696C6F7420536167650A170A0A626F73734465616441741209190000404AF6C1DA41",
    "spirebound-floors.floor-2": "2A170A150A086F70656E656441741209190000404AF6C1DA41",
}
VERDANT_PAIR = ((11454, 2),)                # two Verdant Waycrystals, as a Floor 2 climber carries (one spare for after a death)


def open_floor2():
    """Floor 2 open in the night database. True when it had to be opened: the night server reads it when it starts."""
    have = NC.sql("SELECT COUNT(*) FROM kv_store WHERE key_name = 'spirebound-floors.floor-1'")
    if have and have[0][0] not in ("0", ""):
        return False
    ts = int(time.time() * 1000)
    for k, hx in F2_KV.items():
        mysql(f"INSERT IGNORE INTO kv_store (key_name, timestamp, value) VALUES ('{k}', {ts}, UNHEX('{hx}'));")
    return True


def f2_point(name):
    import autopilot as AP
    return tuple(AP.world_points()[name])


def exp_for(level):
    l = level - 1
    return (50 * l ** 3 - 150 * l ** 2 + 400 * l) // 3


def stats_for(cls, level):
    h, m, c = GAIN[cls]
    lo = min(level, 8) - 1
    extra = max(0, level - 8)
    return 150 + 5 * lo + h * extra, 55 + 5 * lo + m * extra, 400 + 10 * lo + c * extra


def mysql(q):
    r = NC.wsl(f"mysql -h127.0.0.1 -uspire -pspiretest spirebound_night -e \"{q}\"")
    if r.returncode != 0:
        raise RuntimeError(f"night database: {r.stderr.strip()[:300]}")
    return r


SHARED = False       # the guided test beside a roaming run: the night server is never restarted under the other testers


def offline():
    # also a proof character whose row was already replaced while it was still in the game (it would be rejoined by
    # the next login under the same name, old level and all)
    rows = NC.sql(f"SELECT COUNT(*) FROM players_online o LEFT JOIN players p ON p.id = o.player_id "
                  f"WHERE p.id IS NULL OR p.name = '{CHAR}'")
    return not rows or rows[0][0] in ("0", "")


def remove_char(CHAR=CHAR):
    mysql(f"SET @old=(SELECT id FROM players WHERE name='{CHAR}'); "
          f"DELETE FROM kv_store WHERE @old IS NOT NULL AND key_name LIKE CONCAT('player.', @old, '.%'); "
          f"DELETE FROM player_items WHERE player_id=@old; DELETE FROM player_depotitems WHERE player_id=@old; "
          f"DELETE FROM player_storage WHERE player_id=@old; DELETE FROM player_deaths WHERE player_id=@old; "
          f"DELETE FROM players WHERE name='{CHAR}';")


def above_level(level):
    """Item ids of the Armoury pieces (weapons and armour, Floors 1 and 2) a character of this level cannot wear."""
    sys.path[:0] = [str(ROOT / "tools")]
    import gen_gear as G
    return sorted({p_["item"] for p_ in G.armoury_weapons() + G.armoury_armour() if p_["level"] > level})


class NotReady(RuntimeError):
    """A prepared character that cannot do what its proof or measurement is about. Never played, never retried."""


WEAPON_SLOT, ARMOUR_SLOT = 6, 4      # the engine's slots: left hand (sword, bow, wand, rod), body armour


def fight_problems(worn):
    """What a character wearing {slot: item} lacks to fight as a player of its level does ([] when ready).
    2026-12-22 (Jay, watching a proof: "the test doesnt have gear"): a copy of a level 29 night tester set to level 11
    has every piece above level 11 taken away, which left it with a backpack and boots, fighting with its fists."""
    out = []
    if WEAPON_SLOT not in worn:
        out.append("no weapon in its hand")
    if ARMOUR_SLOT not in worn:
        out.append("no body armour")
    return out


def worn_of(char):
    """{slot: item} of what a character on the night server's database wears."""
    rows = NC.sql(f"SELECT i.pid, i.itemtype FROM player_items i JOIN players p ON p.id = i.player_id "
                  f"WHERE p.name = '{char}' AND i.pid <= 10")
    return {int(a): int(b) for a, b in rows}


def fight_selftest():
    """The readiness check fails on the character Jay saw, passes a dressed one, and the hunting set-ups ask for it."""
    bare, dressed = {3: 2854, 8: 7457}, {1: 3354, 3: 2854, 4: 3359, 5: 3411, 6: 3285, 7: 3372, 8: 7457}
    ok = len(fight_problems(bare)) == 2 and fight_problems(dressed) == [] and fight_problems({3: 1, 4: 1}) == ["no weapon in its hand"]
    here = Path(__file__).resolve().parent
    asked = {"measure.py": 1, "prove.py": 5}             # every set-up whose result is a fight's numbers
    for name, least in asked.items():
        n = (here / name).read_text(encoding="utf-8").count("real=True, fight=True")
        if n < least:
            print(f"nightrun: {name} prepares {n} hunting character(s) with the readiness check, {least} expected")
            ok = False
    if not ok:
        print("nightrun: the check that a prepared character has a weapon and armour did not behave")
    return ok


def prepare(cls=None, level=None, bank=None, coins=None, pos=None, drop=(), add=(), kv_delete=(), health=None,
            fresh=False, clear_loot=False, floor2=False, char=None, account=None, restart=True, room=None,
            real=False, fight=False):
    """Re-make "Pilot Proof" on the night server's database. Returns the sentence every result carries.
    floor2 (HL13): Floor 2 is open first (the server restarts below and reads it)."""
    CHAR, ACCOUNT = char or globals()["CHAR"], account or globals()["ACCOUNT"]   # (measure.py: one character per class)
    if floor2:
        open_floor2()
    # a client closed in a fight leaves its character standing in the game (the online list drops it at once), and the
    # next login under the same name would rejoin that old character: every proof starts on a freshly restarted night
    # server (25 seconds), and rows left by a character removed while it stood in the game are cleared
    if SHARED:                                   # wait for the last proof's character to leave the game instead
        end = time.time() + 300
        while not offline():
            if time.time() > end:
                raise RuntimeError("the last test character would not leave the game")
            time.sleep(3)
        time.sleep(3)
    elif restart:
        NC.server("start")
    mysql("DELETE FROM player_items WHERE player_id NOT IN (SELECT id FROM players);")
    remove_char(CHAR)
    if fresh:
        mysql(f"SET @acc=(SELECT id FROM accounts WHERE name='{ACCOUNT}'); "
              f"INSERT INTO players (name, group_id, account_id, level, vocation, health, healthmax, experience, lookbody, "
              f"lookfeet, lookhead, looklegs, looktype, mana, manamax, town_id, conditions, cap, sex) VALUES ('{CHAR}', 1, @acc, "
              f"1, 0, 150, 150, 0, 68, 76, 78, 58, 128, 55, 55, 1, '', 400, 1);")
        return "prepared on the night server: a new level 1 character as the website makes one (database insert)"
    src = SOURCE[cls]
    mysql(f"SET @src=(SELECT id FROM players WHERE name='{src}'); SET @acc=(SELECT id FROM accounts WHERE name='{ACCOUNT}'); "
          f"DROP TEMPORARY TABLE IF EXISTS tp; CREATE TEMPORARY TABLE tp SELECT * FROM players WHERE id=@src; "
          f"UPDATE tp SET id=0, name='{CHAR}', account_id=@acc; INSERT INTO players SELECT * FROM tp; "
          f"SET @new=(SELECT id FROM players WHERE name='{CHAR}'); "
          f"INSERT INTO player_items SELECT @new, pid, sid, itemtype, count, attributes FROM player_items WHERE player_id=@src; "
          f"INSERT INTO player_storage SELECT @new, s.key, s.value FROM player_storage s WHERE s.player_id=@src; "
          f"INSERT INTO kv_store SELECT REPLACE(key_name, CONCAT('player.', @src, '.'), CONCAT('player.', @new, '.')), "
          f"timestamp, value FROM kv_store WHERE key_name LIKE CONCAT('player.', @src, '.%');")
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    sets, said = [], [f"copied from {src}"]
    if real:                                     # NR8: a real player of this level (NR16), not the copy's own state
        said.append("made a real level " + str(level) + " player (" + real_player(CHAR, cls, level)[0].split(": ", 1)[1] + ")")
    if level:
        hp, mp, cap = stats_for(cls, level)
        sets += [f"level={level}", f"experience={exp_for(level)}", f"healthmax={hp}", f"manamax={mp}", f"cap={cap}",
                 f"health={hp}", f"mana={mp}"]
        said.append(f"level set to {level}")
        # NR16: the copied tester may carry pieces of a higher level (a band run left it a level 28 player): what this
        # level cannot wear is taken away, so the proof plays the level it says
        too_high = above_level(level)
        if too_high:
            gone = NC.sql(f"SELECT COUNT(*) FROM player_items WHERE player_id={new} AND itemtype IN ({', '.join(map(str, too_high))})")
            mysql(f"DELETE FROM player_items WHERE player_id={new} AND itemtype IN ({', '.join(map(str, too_high))});")
            if gone and gone[0][0] not in ("0", ""):
                said.append(f"{gone[0][0]} Armoury pieces above level {level} taken away")
    if room:                                     # room to carry: a proof of one behaviour is not cut short by weight
        sets.append(f"cap={room}")
        said.append(f"capacity {room}")
    if health is not None:
        hp = stats_for(cls, level or int(NC.sql(f"SELECT level FROM players WHERE id={new}")[0][0]))[0]
        sets.append(f"health={max(1, int(hp * health))}")
        said.append(f"health set to {int(health * 100)}%")
    if bank is not None:
        sets.append(f"balance={bank}")
        said.append(f"bank {bank} gold")
    if pos:
        sets += [f"posx={pos[0]}", f"posy={pos[1]}", f"posz={pos[2]}"]
        said.append(f"placed at {tuple(pos)}")
    else:                                        # NR16: at the temple, not wherever the copied tester last stood
        sets += ["posx=0", "posy=0", "posz=0"]
    if sets:
        mysql(f"UPDATE players SET {', '.join(sets)} WHERE id={new};")
    if clear_loot:                               # an empty backpack apart from what a player keeps (potions, food, tools...)
        import head as HD
        keep = ", ".join(str(i) for i in sorted(HD.KEEP_IDS))
        mysql(f"DELETE FROM player_items WHERE player_id={new} AND pid=(SELECT sid FROM (SELECT sid FROM player_items "
              f"WHERE player_id={new} AND pid=3) b) AND itemtype NOT IN ({keep});")
        said.append("loot taken out of the backpack")
    drop = tuple(drop) + (COIN_IDS if coins is not None else ())
    if drop:
        mysql(f"DELETE FROM player_items WHERE player_id={new} AND itemtype IN ({', '.join(map(str, drop))});")
        said.append("removed items " + ", ".join(map(str, drop)))
    add = list(add) + ([(3031, coins % 100), (3035, coins // 100)] if coins else [])
    if add:
        bp = NC.sql(f"SELECT sid FROM player_items WHERE player_id={new} AND pid=3")
        top = NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={new}")
        if not bp:
            raise RuntimeError("the copied character wears no backpack")
        sid = int(top[0][0] or 100)
        vals = []
        for item, n in add:
            if n <= 0:
                continue
            sid += 1
            vals.append(f"({new}, {bp[0][0]}, {sid}, {item}, {n}, '')")
        if vals:
            mysql(f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES {', '.join(vals)};")
        said.append("added " + ", ".join(f"{n} x item {i}" for i, n in add if n > 0))
    for k in kv_delete:
        mysql(f"DELETE FROM kv_store WHERE key_name = 'player.{new}.{k}';")
        said.append(f"forgot saved progress {k}")
    if fight:                                    # a fight's numbers from an unarmed character are worth nothing
        lacks = fight_problems(worn_of(CHAR))
        if lacks:
            raise NotReady(f"{CHAR}, a level {level} {cls}, is not ready to fight: {' and '.join(lacks)} "
                           f"(prepared from {src}{', as a real player of its level' if real else ', pieces above its level taken away'}). "
                           "Nothing was played.")
        said.append("checked: a weapon in hand and body armour on")
    return "prepared on the night server (database, character offline): " + "; ".join(said)


def set_level(char, cls, level, supplies=((266, 15), (268, 30)), floor=1):
    """NR10: put one night tester at a level in place (its own gear and progress), with potions, in town, offline.
    floor=2 (HL13): on Floor 2's arrival ledge with two Verdant Waycrystals, as a climber comes up the stair (Floor 2 is
    opened in the night database by the run). Returns the sentence the report carries."""
    for _ in range(40):
        rows = NC.sql(f"SELECT COUNT(*) FROM players_online o JOIN players p ON p.id = o.player_id WHERE p.name = '{char}'")
        if not rows or rows[0][0] in ("0", ""):
            break
        time.sleep(3)
    hp, mp, cap = stats_for(cls, level)
    pid = NC.sql(f"SELECT id FROM players WHERE name = '{char}'")[0][0]
    x, y, z = f2_point("f2_arrival_ledge") if floor == 2 else (0, 0, 0)
    if floor == 2:
        supplies = tuple(supplies) + VERDANT_PAIR
    mysql(f"UPDATE players SET level={level}, experience={exp_for(level)}, healthmax={hp}, health={hp}, manamax={mp}, "
          f"mana={mp}, cap={cap}, posx={x}, posy={y}, posz={z} WHERE id={pid};")
    # a death leaves the experience it settles at the next login (difficulty_events.lua settleExperience): left in place it
    # put a tester set to level 20 back to the level it died at (NR10, 2026-12-21: the Ranger to 19, the Mystic to 11)
    mysql(f"DELETE FROM kv_store WHERE key_name = 'player.{pid}.spirebound.deathExpTarget';")
    bp = NC.sql(f"SELECT sid FROM player_items WHERE player_id={pid} AND pid=3")
    top = NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={pid}")
    if bp:
        sid = int(top[0][0] or 100)
        vals = []
        for item, n in supplies:
            sid += 1
            vals.append(f"({pid}, {bp[0][0]}, {sid}, {item}, {n}, '')")
        mysql(f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES {', '.join(vals)};")
    if floor == 2:
        return (f"{char}: set to level {level} in the night server's database (own gear kept; 15 health and 30 mana "
                f"potions, two Verdant Waycrystals; on Floor 2's arrival ledge)")
    return f"{char}: set to level {level} in the night server's database (own gear kept; 15 health and 30 mana potions; at the temple)"


# ---------------------------------------------------------------------------------------------- NR16: a real player
# What a player of a level owns (lead, 2026-12-21, from Jay's "the armory needs to be in place"): the upgrade quests done
# up to that level, the class quest weapon and the tier a solo player has saved shards for, the Armoury pieces of its
# class a player plausibly owns (the shop and common found rungs; from level 24 also the uncommon found rungs of the
# grounds it has hunted; never the rare named ones), the supplies the tester buys, and the gold the economy model's
# player has saved. Prepared in the night server's database while the character is offline; the quest rewards that are
# still due (the temper, the Iron for the Stair armour) and the tiers are then taken in the game by the tester itself
# (night.py kit_up), so the weapon, its tiers and the quest armour come through the real path.
CLASS_ID = {"Arcanist": 1, "Mystic": 2, "Ranger": 3, "Vanguard": 4}
WEIGHTS = {"Vanguard": ("plate", "any"), "Ranger": ("scale", "any"), "Arcanist": ("cloth", "any"), "Mystic": ("cloth", "any")}
WEAPON_KIND = {"Vanguard": "sword", "Ranger": "bow", "Arcanist": "wand", "Mystic": "rod"}
OFFHAND = {"Vanguard": "shield", "Ranger": None, "Arcanist": "spellbook", "Mystic": "spellbook"}
SLOT = {"helmet": 1, "body": 4, "legs": 7, "boots": 8, "shield": 5, "spellbook": 5, "weapon": 6}
BACKPACK, QUIVER, ROPE, SHOVEL, HAM = 2854, 35562, 3003, 3457, 3582
SHARD = {"rough": 16124, "cut": 16119, "flawless": 16120}
QUEST_STORAGE = {"q1_iron1": (50131, 50132, 25), "q1_temper": (50135, 50136, 15), "q1_iron2": (50133, 50134, 30)}


def rungs_for(level):
    return ("starter", "common") + (("uncommon",) if level >= 24 else ())


def armoury_for(cls, level):
    """The Armoury pieces (tools/gen_gear.py's ladder) a player of this class and level plausibly owns: per slot the
    highest piece it may wear, of an allowed rung; one weapon of its kind; a Ranger's best arrows."""
    sys.path[:0] = [str(ROOT / "tools")]
    import gen_gear as G
    ok = rungs_for(level)
    voc = CLASS_ID[cls]
    out = {}
    for a in G.armoury_armour():
        if a["floor"] != 1 or a["level"] > level or a["rung"] not in ok or a["weight"] not in WEIGHTS[cls]:
            continue
        kind = a["kind"]
        if kind in ("shield", "spellbook") and kind != OFFHAND[cls]:
            continue
        if kind not in out or (a["level"], a.get("value") or 0) > (out[kind]["level"], out[kind].get("value") or 0):
            out[kind] = a
    weapons = [w for w in G.armoury_weapons() if w["floor"] == 1 and w["vocation"] == voc and w["level"] <= level
               and w["rung"] in ok and w["kind"] == WEAPON_KIND[cls] and (cls != "Vanguard" or w["hands"] == 1)]
    if weapons:
        out["weapon"] = max(weapons, key=lambda w: (w["level"], w.get("attack") or 0))
    if cls == "Ranger":
        arrows = [w for w in G.armoury_weapons() if w["floor"] == 1 and w["kind"] == "arrow" and w["level"] <= level
                  and w["rung"] in ok]
        out["arrow"] = max(arrows, key=lambda w: w["level"])
    return out


def shards_for(level):
    """Shards a solo player who keeps them all has collected by this level (tools/gen_gear.py's own model), rounded."""
    sys.path[:0] = [str(ROOT / "tools")]
    import gen_gear as G
    ch = G.shard_chances()
    got = {g: G.floor1_kills(G.SHARD_TARGET[g][0], level) * ch[g] * (G.FLAWLESS_SHARE if g == "flawless" else 1) for g in ch}
    return {g: int(n + 0.5) for g, n in got.items()}


def purse_for(cls, level):
    """The gold the economy model's steady player has saved by this level (ECONOMY.md: a newcomer's purse at level 10,
    then the best ground of each level at the model's pace, its net NPC income kept). Its gear and tiers are paid from it
    in the game."""
    import re as _re
    text = (ROOT / "ECONOMY.md").read_text(encoding="utf-8").split("## Crafting recipes")[0]
    voc = {"Vanguard": "Vanguard", "Ranger": "Ranger (arrows)"}.get(cls, "Arcanist/Mystic")
    rows = []
    for ln in text.splitlines():
        c = [x.strip() for x in ln.strip("|").split("|")]
        if len(c) == 9 and _re.match(r"\d+-\d+$", c[1]) and c[2] == voc:
            lo, hi = map(int, c[1].split("-"))
            rows.append((lo, hi, int(c[4].replace(",", "")), int(c[7].replace(",", ""))))
    purse = 578.0                                  # ECONOMY.md "A newcomer's purse" at level 10
    for lv in range(10, level):
        at = [r for r in rows if r[0] <= lv <= r[1]]
        if not at:                                 # above Floor 1's table (level 32 and 40 testers): no more is saved
            break
        lo, hi, xp, net = max(at, key=lambda r: r[2])
        purse += (exp_for(lv + 1) - exp_for(lv)) / xp * net
    return int(purse)


def starting_potions(cls, level, want, others_oz):
    """(health, mana) a made player starts with: SUPPLY's, less what would leave no room for loot (lead, 2026-12-25: a
    level 11 caster was handed 70 mana potions, too much for its 500 oz, and went home for weight after one hunt).
    others_oz: what everything else it wears and carries weighs."""
    import head as HD
    import weights as WT
    oz_h, oz_m = WT.weight(266, 2.7), WT.weight(268, 2.7)
    room = HD.least_room(WT.capacity(cls, level) - others_oz, want[0] * oz_h + want[1] * oz_m)
    h = min(want[0], int(room / oz_h + 1e-6))
    return h, min(want[1], int((room - h * oz_h) / oz_m + 1e-6))


def real_player(char, cls, level):
    """Make a night tester what a real player of this level is (NR16). Returns the lines the report carries."""
    import head as HD
    for _ in range(40):
        rows = NC.sql(f"SELECT COUNT(*) FROM players_online o JOIN players p ON p.id = o.player_id WHERE p.name = '{char}'")
        if not rows or rows[0][0] in ("0", ""):
            break
        time.sleep(3)
    hp, mp, cap = stats_for(cls, level)
    pid = NC.sql(f"SELECT id FROM players WHERE name = '{char}'")[0][0]
    gold = purse_for(cls, level)
    carried = min(gold, 1000)
    mysql(f"UPDATE players SET level={level}, experience={exp_for(level)}, healthmax={hp}, health={hp}, manamax={mp}, "
          f"mana={mp}, cap={cap}, posx=0, posy=0, posz=0, balance={gold - carried} WHERE id={pid};")
    mysql(f"DELETE FROM kv_store WHERE key_name IN ('player.{pid}.spirebound.deathExpTarget', "
          f"'player.{pid}.spirebound.gear_main_1');")
    # the upgrade quests: Iron for the Stair 1 done; the temper and (from level 19) Iron 2 hunted and ready to report
    st = {"q1_iron1": 3, "q1_temper": 2}
    if level >= 19:
        st["q1_iron2"] = 2
    vals = []
    for q, v in st.items():
        s, k, n = QUEST_STORAGE[q]
        vals += [f"({pid}, {s}, {v})", f"({pid}, {k}, {n})"]
    keys = ", ".join(str(x) for q in QUEST_STORAGE for x in QUEST_STORAGE[q][:2])
    mysql(f"DELETE FROM player_storage WHERE player_id={pid} AND player_storage.key IN ({keys}); "
          f"INSERT INTO player_storage VALUES {', '.join(vals)};")   # (player_id, key, value): key is a reserved word
    # everything carried, from nothing: worn pieces, the backpack and what is in it
    keep = NC.sql(f"SELECT pid, sid, itemtype, count FROM player_items WHERE player_id={pid} AND pid = 11")
    mysql(f"DELETE FROM player_items WHERE player_id={pid};")
    gear = armoury_for(cls, level)
    sid, items = 100, []

    def put(slot, item, n=1):
        nonlocal sid
        sid += 1
        items.append(f"({pid}, {slot}, {sid}, {item}, {n}, '')")
        return sid

    for kind, piece in gear.items():
        if kind in SLOT:
            put(SLOT[kind], piece["item"])
    bp = put(3, BACKPACK)
    for slot, s_, item, n in keep:
        put(11, item, int(n))
    want, shards = list(HD.SUPPLY[cls]), shards_for(level)
    import weights as WT
    others = [(BACKPACK, 1), (HAM, want[2]), (ROPE, 1), (SHOVEL, 1), (3035, carried // 100), (3031, carried % 100)] + \
        [(SHARD[g], n) for g, n in shards.items()] + [(int(item), int(n)) for _s, _i, item, n in keep] + \
        [(piece["item"], 300 if kind == "arrow" else 1) for kind, piece in gear.items()] + \
        ([(QUIVER, 1)] if cls == "Ranger" else [])
    want[0], want[1] = starting_potions(cls, level, want, sum((WT.weight(i, 0) or 0) * n for i, n in others))
    inside = [(266, want[0]), (268, want[1]), (HAM, want[2]), (ROPE, 1), (SHOVEL, 1)] + \
        [(SHARD[g], n) for g, n in shards.items() if n > 0] + [(3035, carried // 100), (3031, carried % 100)]
    for item, n in inside:
        while n > 0:
            put(bp, item, min(n, 100))
            n -= 100
    if cls == "Ranger":
        q = put(5, QUIVER)
        for _ in range(3):
            put(q, gear["arrow"]["item"], 100)
    mysql(f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES {', '.join(items)};")
    # 2026-12-22 (the lead, after NR10's band testers turned out to hunt in starter leather, the casters with an axe and
    # a mace): a band run, proof or measure played by an unarmed character is worth nothing, so nothing is played
    lacks = fight_problems(worn_of(char))
    if lacks:
        raise RuntimeError(f"{char} set to level {level} has {' and '.join(lacks)}: nothing is played")
    worn = ", ".join(f"{p_['name']} (level {p_['level']}, {p_['rung']})" for k, p_ in gear.items() if k != "arrow")
    return [f"{char}: level {level}; Iron for the Stair 1 done, Tempered in the Field" + (" and Iron for the Stair 2" if level >= 19 else "")
            + " hunted and ready to report; no barracks weapon yet (Captain Dorrow gives it in the game)",
            f"  wearing {worn}" + (f"; {gear['arrow']['name']}s 300 in the quiver" if cls == "Ranger" else ""),
            f"  carrying {want[0]} health and {want[1]} mana potions, {want[2]} ham, rope, shovel; shards "
            + ", ".join(f"{n} {g}" for g, n in shards.items()) + f"; {carried:,} gold carried and {gold - carried:,} in the bank "
            f"(the economy model's purse at level {level}: {gold:,})"]


def real_player_selftest():
    """Every class at levels 20 and 28 gets a weapon of its kind, body armour, legs and the purse, and no rare piece."""
    import head as HD
    ok = True
    h, m = starting_potions("Mystic", 11, HD.SUPPLY["Mystic"], 300)     # 500 oz: 200 left, 100 of it for loot and home
    if (h, m) != (4, 40):
        print(f"nightrun real-player selftest: a level 11 Mystic starts with {h} health and {m} mana potions, not 4 and 40")
        ok = False
    for cls in CLASS_ID:
        for lv in (20, 28):
            g = armoury_for(cls, lv)
            bad = [k for k in ("weapon", "body", "legs", "helmet", "boots") if k not in g] + \
                [p_["name"] for p_ in g.values() if p_["rung"] == "rare" or p_["level"] > lv]
            if cls == "Ranger" and "arrow" not in g:
                bad.append("arrows")
            if lv == 28 and starting_potions(cls, lv, HD.SUPPLY[cls], 200) != tuple(HD.SUPPLY[cls][:2]):
                bad.append("its full potions at level 28")
            if bad or purse_for(cls, lv) <= 0:
                print(f"nightrun real-player selftest: {cls} level {lv}: missing or wrong {bad}, purse {purse_for(cls, lv)}")
                ok = False
    return ok


# ---------------------------------------------------------------------------------------------- one proof
def _row():
    r = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")
    return r[0][0] if r else None


class Proof:
    def __init__(self, name, cls):
        import head as HD
        import watchdog as WD
        self.name, self.cls = name, cls
        HD.CLASSES[TAG] = cls or "Vanguard"
        self.out = OUT / name
        if self.out.exists():
            shutil.rmtree(self.out, ignore_errors=True)
        self.out.mkdir(parents=True, exist_ok=True)
        self.wd = WD.Watchdog(self.out, NC.write_dir(), NC.OUT / "server.log")
        for i in range(3):                       # the proof before this one keeps its own log (NR16)
            NC.path(TAG, i).unlink(missing_ok=True)
        self.t = HD.Tester(TAG, CHAR, ACCOUNT, self.out, self.wd)
        self.HD = HD
        self.row = _row()                       # the prepared character's row: a proof played by another one is void

    def start(self):
        self.t.client.start()
        self.wd.started(self.t)
        return self.t.st

    def stop(self):
        try:
            self.t.client.stop()
        finally:
            self.t.client.kill()
            self.t.client.keep_log()             # into this proof's own folder

    def picture(self):
        st = self.t.st or {}
        src = st.get("screenshot")
        if src and (NC.write_dir() / src).exists():
            dst = OUT / f"{self.name}.png"
            shutil.copyfile(NC.write_dir() / src, dst)
            return str(dst.relative_to(NC.ROOT)).replace("\\", "/")
        return None


def p_resupply():
    """Level 14, no potions, gold in the bank and none carried: goes to town, buys enough for the next trip."""
    # a real player's bag, not the Pilot's 294 oz of old gear (2026-12-26: only 8 potions fitted)
    how = prepare("Vanguard", level=14, bank=1500, coins=0, drop=POTIONS, clear_loot=True, real=True)
    p = Proof("resupply", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        before = (HD.count(st, HD.HP_POTIONS), NC.sql(f"SELECT balance FROM players WHERE name='{CHAR}'")[0][0])
        why = p.t.needs_town()
        if not why:
            return False, f"it did not see that it needs supplies (no reason to go to town) [{how}]", p
        p.t.town(why)
        st = p.t.st
        hp = HD.count(st, HD.HP_POTIONS)
        want = HD.SUPPLY["Vanguard"][0]
        ok = hp >= max(10, want // 2)
        return ok, (f"went to town ({why}); health potions {before[0]} -> {hp} (wants {want}), bank {before[1]} gold at "
                    f"the start, none carried [{how}]"), p
    finally:
        p.stop()


def p_weapon10():
    """Level 10 Ranger without the barracks weapon: answers Captain Dorrow's question and gets it."""
    how = prepare("Ranger", level=10, kv_delete=("spirebound.gear_main_1",))
    p = Proof("weapon10", "Ranger")
    try:
        p.start()
        p.t.read_upgrade()
        if "dorrow" not in p.t.upgrade_line.lower():
            return False, f"the Next line did not send it to Captain Dorrow: {p.t.upgrade_line!r} [{how}]", p
        p.t.upgrade_errand()
        line = p.t.upgrade_line
        ok = "level 10 weapon" in p.t.milestones and "ask for a weapon" not in line.lower()
        return ok, f"Next line after the visit: {line!r} [{how}]", p
    finally:
        p.stop()


def p_yard():
    """A new character passes every Arrival Yard gate and the Proving, and reaches Hearthgate with a class."""
    how = prepare(fresh=True)
    p = Proof("yard", "Vanguard")
    try:
        p.start()
        t, end = p.t, time.time() + 13 * 60
        while time.time() < end:
            st = t.st
            if st.get("vocation", 0) and st.get("z") == 7 and not (1270 <= st["x"] <= 1333 and 1336 <= st["y"] <= 1360):
                break
            if st.get("vocation", 0) == 0 and st["z"] in (7, 8):
                t.yard()
            elif st["z"] == 9:
                t.proving()
            else:
                t.play([{"do": "wait", "seconds": 3}], "wait")
        st = t.st
        ok = bool(st.get("vocation")) and st.get("z") == 7
        return ok, (f"class {st.get('vocation')} (client number), at {(st.get('x'), st.get('y'), st.get('z'))}, level "
                    f"{st.get('level')} after {t.played / 60:.0f} minutes [{how}]"), p
    finally:
        p.stop()


def p_ground_choice():
    """At level 20 it chooses a ground for its level (not the starter grounds it hunted before) and gains experience."""
    how = prepare("Arcanist", level=20, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("ground_choice", "Arcanist")
    try:
        p.start()
        t = p.t
        t.ground_stats["starter_south"] = dict(secs=3600, xp=40000, gold=0, deaths=0, laps=10, title="Sproutling Glade")
        t.upgrade_line = ""                         # by level alone: no quest naming a ground (that rule goes first)
        settled(t)
        g = t.pick_ground()
        lvl = t.st.get("level")
        fits = g["lo"] <= lvl <= g["hi"] + 2
        b = t.st.get("experience", 0)
        t.hunt_lap(g)
        gained = t.st.get("experience", 0) - b
        ok = fits and g["id"] != "starter_south" and gained > 0
        return ok, f"chose {g['title']} (levels {g['lo']}-{g['hi']}) at level {lvl}; one lap gained {gained} experience [{how}]", p
    finally:
        p.stop()


def p_give_up():
    """A ground that kills it twice in an hour is left: the next choice is another ground."""
    import head as HD
    how = prepare("Mystic", level=6, drop=POTIONS, clear_loot=True, room=5000, real=True, fight=True)   # NR16: a level 9 Mystic now survives Wolf Copse's solo routes (no party cave)
    p = Proof("give_up", "Mystic")
    try:
        p.start()
        t = p.t
        deadly = next(g for g in HD.grounds() if g["id"] == "wolf_copse")
        t.death_times[deadly["id"]] = [t.played - 60]          # one death there a minute ago (seeded)
        settled(t)
        end = time.time() + 12 * 60
        while time.time() < end and deadly["id"] not in t.avoid:
            settled(t)
            t.hunt_lap(deadly)
        nxt = t.pick_ground()
        ok = deadly["id"] in t.avoid and nxt["id"] != deadly["id"]
        return ok, (f"deaths at Wolf Copse this proof: {t.total('died')}; left it: {deadly['id'] in t.avoid}; next choice "
                    f"{nxt['title']} [{how}; one earlier death there seeded in the tester's memory]"), p
    finally:
        p.stop()


def p_sell_bank():
    """Carrying loot and 600 gold: sells the loot and puts the gold in the bank."""
    how = prepare("Ranger", coins=600, bank=100, add=((9668, 20), (9640, 5), (3738, 3)))
    p = Proof("sell_bank", "Ranger")
    try:
        st = p.start()
        HD = p.HD
        loot0 = HD.count(st, (9668, 9640, 3738))
        bank0 = int(NC.sql(f"SELECT balance FROM players WHERE name='{CHAR}'")[0][0])
        p.t.town("carrying loot worth selling")
        st = p.t.st
        loot1 = HD.count(st, (9668, 9640, 3738))
        bank1 = getattr(p.t, "funds", bank0)          # the balance the banker said ("Your account balance is ...")
        ok = loot1 < loot0 and bank1 >= bank0 + 500 and HD.coins(st) < 100
        return ok, (f"loot stacks {loot0} -> {loot1}; bank {bank0} -> {bank1}; coins carried after: {HD.coins(st)} [{how}]"), p
    finally:
        p.stop()


def p_tier():
    """With the shards and the gold, it takes tier 1 at Weaponsmith Garrick."""
    # NR8: a real level 12 player (Dorrow's weapon still to fetch, tier 0), not a copy of a tester a band run left at
    # tier 4 (whose Next line then pointed at the Gate Hound and never at Garrick)
    how = prepare("Vanguard", level=12, real=True, add=((16124, 10),), coins=800, bank=1000, room=5000)
    p = Proof("tier", "Vanguard")
    try:
        p.start()
        t = p.t
        t.read_upgrade()
        line0 = t.upgrade_line
        for _ in range(5):                       # fetch the weapon, report the temper, then the tier, as the line says
            if any(k.startswith("tier") for k in t.milestones) or not t.upgrade_errand():
                break
        ok = any(k.startswith("tier") for k in t.milestones)
        return ok, f"Next line before: {line0!r}; after: {t.upgrade_line!r} [{how}]", p
    finally:
        p.stop()


POTION_IDS = (266, 236, 239, 7643, 268, 237, 238, 7642, 23373, 23374, 23375)
RAMS = (1057, 1057, 7)                    # among the Old Watchtower's Stonehorn Rams (26 of them, in packs)


def unbless():
    """No blessings in the database: what the game gives at login, and only that, is what the proof plays with."""
    mysql(f"UPDATE players SET blessings1=0, blessings2=0, blessings3=0, blessings4=0, blessings5=0, blessings6=0, "
          f"blessings7=0, blessings8=0 WHERE name='{CHAR}';")


def _real_death(p, wait=240):
    """Stand among the Rams with no potions until killed, then come back: the worn pieces and the backpack before and
    after, the death's own lines, and whether it died at all."""
    t = p.t
    st = t.play([{"do": "wait", "seconds": 2}], "look")
    before = dict(worn=list(st.get("worn") or []), bag=list(st.get("backpack") or []), level=st.get("level"),
                  exp=st.get("experience"))
    died0 = t.total("died")
    t0 = time.time()
    while t.total("died") == died0 and time.time() - t0 < wait:
        t.play([{"do": "wait", "seconds": 20}], "stand among the Rams")
    st = t.play([{"do": "wait", "seconds": 6}], "after the respawn")
    after = dict(worn=list(st.get("worn") or []), bag=list(st.get("backpack") or []), level=st.get("level"),
                 exp=st.get("experience"))
    said = [m for m in getattr(t, "heard_all", []) + t.messages(st)
            if re.search(r"blessed with|weren't protected|none of your items|You lost \d+ experience|downgraded", m)]
    return t.total("died") > died0, before, after, said


def _gone(before, after):
    left = list(after)
    out = []
    for x in before:
        if x in left:
            left.remove(x)
        else:
            out.append(x)
    return out


def p_death_young():
    """A Normal climber below level 30, with no blessings bought, dies to monsters: the game's login blessings keep
    its backpack and every worn piece (Jay's decision: free deaths below level 30)."""
    how = prepare("Mystic", level=25, real=True, drop=POTION_IDS, pos=RAMS)
    unbless()
    p = Proof("death_young", "Mystic")
    try:
        p.start()
        died, b, a, said = _real_death(p)
        worn_gone, bag_gone = _gone(b["worn"], a["worn"]), _gone(b["bag"], a["bag"])
        ok = died and not worn_gone and a["worn"] and len(a["bag"]) >= len(b["bag"]) - 2
        return ok, (f"died: {died}; worn before {b['worn']}, after {a['worn']}" + (f", lost {worn_gone}" if worn_gone else ", nothing lost")
                    + f"; backpack {len(b['bag'])} stacks before, {len(a['bag'])} after" + (f" (gone: {bag_gone})" if bag_gone else "")
                    + f"; level {b['level']} -> {a['level']}; the game said: {' / '.join(m[:90] for m in said[:4])} [{how}; blessings cleared]"), p
    finally:
        p.stop()


def p_death_30():
    """At level 30 with no blessings bought, a death follows Tibia's usual rule (experience, and items can drop)."""
    how = prepare("Mystic", level=30, real=True, drop=POTION_IDS, pos=RAMS)
    unbless()
    p = Proof("death_30", "Mystic")
    try:
        p.start()
        died, b, a, said = _real_death(p)
        unprotected = any("weren't protected" in m for m in said)
        lost_xp = (a["level"] or 0) < (b["level"] or 0) or (a["exp"] or 0) < (b["exp"] or 0)
        ok = died and lost_xp                    # (the death's own lines go with the relog: the level says it)
        return ok, (f"died: {died}; told unblessed: {unprotected}; level {b['level']} -> {a['level']}; worn after {a['worn']} "
                    f"(lost {_gone(b['worn'], a['worn']) or 'nothing'}); backpack {len(b['bag'])} stacks before, {len(a['bag'])} after; "
                    f"the game said: {' / '.join(m[:90] for m in said[:4])} [{how}; blessings cleared]"), p
    finally:
        p.stop()


def p_bless():
    """At level 30 with no blessings, the town trip buys them with !bless (Jay, 2026-12-22: the testers lost their
    bag and gear dying unblessed)."""
    how = prepare("Vanguard", level=30, real=True)
    unbless()
    p = Proof("bless", "Vanguard")
    try:
        p.start()
        p.t.town("proof: blessings at level 30")
        log = p.out / f"{TAG}_head.log"
        notes = [n.split("] ", 1)[-1] for n in (log.read_text(encoding="utf-8").splitlines() if log.exists() else [])
                 if "blessings:" in n or "!bless gave no" in n]
        return bool(notes) and "bought" in " ".join(notes), f"{' / '.join(notes) or 'no blessings line'}; [{how}; blessings cleared]", p
    finally:
        p.stop()


SUPPLIED = ((266, 15), (268, 30))          # potions, so the proof is not cut short by a trip to town


def settled(t):
    """As if it had just come back from town: a proof of one behaviour is not interrupted by another."""
    t.last_town, t.last_town_why = t.played, "just back from town (proof)"


def _hunt(p, ground, seconds=None):
    """One real hunting lap (the night run's own: the walk through the ground's planned path, fighting on the way)."""
    import head as HD
    settled(p.t)
    g = next(x for x in HD.grounds() if x["id"] == ground)
    p.t.hunt_lap(g)
    return p.t.st


def _used(st, kinds):
    return sum(u.get("used", 0) for u in (st.get("spells") or {}).values() if u.get("kind") in kinds)


def p_attack_one():
    """On single monsters it uses its attack spells, and kills."""
    how = prepare("Arcanist", level=12, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("attack_one", "Arcanist")
    try:
        p.start()
        st = _hunt(p, "wasp_fields")              # the Arcanist's own ground (levels 7-12)
        n = _used(st, ("attack_target", "strike"))
        ok = n > 0 and p.t.total("kills") > 0
        return ok, f"single-target spells used {n}, kills {p.t.total('kills')}; kit: {st.get('kit')} [{how}]", p
    finally:
        p.stop()


def p_attack_three():
    """With three or more monsters around it, an area spell is used."""
    how = prepare("Mystic", level=21, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("attack_three", "Mystic")
    try:
        p.start()
        st = _hunt(p, "wolf_copse")               # wolves come in packs
        n = _used(st, ("attack_area",))
        ok = n > 0
        return ok, f"area spells used {n}, kills {p.t.total('kills')}; kit: {st.get('kit')} [{how}]", p
    finally:
        p.stop()


def _log(p):
    return p.t.client.log_lines(20000)


def p_potion_look():
    """Looking at a weapon in its bag is not a refused potion: a Mystic that drinks, then looks at a spare rod, still
    drinks mana potions afterwards (2026-12-22: 15 of 25 caster deaths came after a look struck its potions off)."""
    how = prepare("Mystic", level=22, add=SUPPLIED + ((3066, 1),), clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("potion_look", "Mystic")
    try:
        p.start()
        _hunt(p, "wolf_copse")
        L = _log(p)
        drank = [i for i, x in enumerate(L) if "drinking a mana potion" in x]
        looks = [i for i, x in enumerate(L) if "can only be wielded" in x and drank and i > drank[0]]
        after = [i for i in drank if looks and i > looks[0]]
        ok = bool(looks) and bool(after)
        return ok, (f"mana potions drunk {len(drank)}; a weapon looked at after a drink: {'yes' if looks else 'no'}; "
                    f"mana potions drunk after that look: {len(after)} [{how}; a snakebite rod in the bag]"), p
    finally:
        p.stop()


def p_gear_rod():
    """A level 22 Mystic keeps its own rod over a low-level one in its bag (2026-12-22: it took a level 1 rod)."""
    how = prepare("Mystic", level=22, add=((3066, 1),), clear_loot=True, real=True, fight=True)
    p = Proof("gear_rod", "Mystic")
    try:
        p.start()
        before = (p.t.st or {}).get("worn") or []
        st = p.t.play([{"do": "wait", "seconds": 60}], "a minute in town with a spare rod in the bag")
        after = st.get("worn") or []
        swapped = [x for x in _log(p) if "equip: put on" in x and "rod" in x.lower()]
        looked = any("snakebite rod" in x.lower() for x in _log(p))
        ok = looked and not swapped and "snakebite rod" not in " ".join(after).lower()
        return ok, (f"looked at the snakebite rod: {looked}; swaps: {swapped or 'none'}; holding before {before}, "
                    f"after {after} [{how}]"), p
    finally:
        p.stop()


def p_area_mana():
    """A Vanguard with a crowd on it and no mana for its area spell drinks a mana potion and casts it (2026-12-22: the
    fighters' area spell was weighed about 2,000 times a measuring cell and cast 2 or 3 times)."""
    how = prepare("Vanguard", level=25, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    mysql(f"UPDATE players SET mana=0 WHERE name='{CHAR}';")
    p = Proof("area_mana", "Vanguard")
    try:
        p.start()
        st = _hunt(p, "wolf_copse")
        for_area = [x for x in _log(p) if "for an area spell" in x]
        n = _used(st, ("attack_area",))
        ok = bool(for_area) and n > 0
        return ok, f"mana potions drunk for an area spell: {len(for_area)}; area spells cast {n} [{how}; mana set to 0]", p
    finally:
        p.stop()


def p_heal():
    """Hurt (35% health) and hunting: it heals itself back up."""
    how = prepare("Mystic", level=15, health=0.35, clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("heal", "Mystic")
    try:
        st = p.start()
        h0 = st.get("health", 0) / max(1, st.get("maxHealth", 1))
        st = _hunt(p, "starter_south")
        h1 = st.get("health", 0) / max(1, st.get("maxHealth", 1))
        n = _used(st, ("heal", "heal_party", "heal_last", "heal_target"))
        ok = n > 0 and h1 >= 0.6
        return ok, f"health {h0:.0%} -> {h1:.0%}; heal spells used {n}; potions drunk {p.t.total('potions')} [{how}]", p
    finally:
        p.stop()


def p_quest_step():
    """A quest NPC named on the Next line (or in its log): it talks to them and takes the step."""
    how = prepare("Vanguard", level=12)
    # NR16: the copied tester may have done Hunter Brannoch's quests already (a band run makes it a level 28 player):
    # his quests are cleared on the copy, so he has one to offer
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    mysql(f"DELETE FROM player_storage WHERE player_id={new} AND player_storage.key IN (50131, 50132, 50133, 50134, 50105, 50115, 50106, 50116, 50109, 50119, 50110, 50120);")
    how += "; Hunter Brannoch's quests cleared"
    p = Proof("quest_step", "Vanguard")
    try:
        p.start()
        said = p.t.converse("Hunter Brannoch", ["quest", "mission", "task", "report", "yes"], first=["quest"])
        text = " | ".join(said)
        ok = "quest log" in text.lower() or "thank you" in text.lower() or "well done" in text.lower()
        return ok, f"Hunter Brannoch: {text[-300:]} [{how}]", p
    finally:
        p.stop()


# ---------------------------------------------------------------------------------------------- HL13: Floor 2
F2_LOOT = ((11684, 12), (9651, 6), (12312, 4))   # strider plumes, blight stingers, grazer horns (Outfitter Rhosyn buys them)


def offline_tester(cls, st):
    """A tester with no client, for the rule proofs that need no game (its state is the dict given)."""
    import head as HD
    import watchdog as WD
    HD.CLASSES[TAG] = cls
    out = OUT / "offline"
    out.mkdir(parents=True, exist_ok=True)
    t = HD.Tester(TAG, CHAR, ACCOUNT, out, WD.Watchdog(out, out, out / "none.log"))
    t.client.state = st

    def no_play(steps, label, limit=900):
        raise AssertionError(f"an offline rule proof tried to play: {label}")
    t.play = no_play
    return t


def p_f2_choice():
    """(No client.) For every class and every level 35-60 on Floor 2 the ground chosen is its band's, open to that class,
    never a party's ground and never Floor 1's; a deadly ground left for the run is not chosen again."""
    import head as HD
    bad, seen = [], {}
    f2 = {g["id"]: g for g in HD.grounds(2)}
    classes = ("Vanguard", "Ranger", "Arcanist", "Mystic")
    for cls in classes:
        for lvl in range(35, 61):
            t = offline_tester(cls, dict(x=2168, y=1222, z=7, level=lvl))
            g = t.pick_ground()
            seen.setdefault(cls, set()).add(g["title"])
            if g["id"] not in f2:
                bad.append(f"{cls} {lvl}: chose Floor 1's {g['title']}")
            elif g["type"] in HD.PARTY_TYPES:
                bad.append(f"{cls} {lvl}: chose a party's ground, {g['title']}")
            elif g["cls"] not in (None, cls):
                bad.append(f"{cls} {lvl}: chose the {g['cls']}'s ground {g['title']}")
            elif not (g["lo"] <= lvl <= g["hi"] + 2) and any(x["lo"] <= lvl <= x["hi"] + 2 and x["cls"] in (None, cls)
                                                             and x["type"] not in HD.PARTY_TYPES for x in f2.values()):
                bad.append(f"{cls} {lvl}: chose {g['title']} (levels {g['lo']}-{g['hi']}) out of its band")
    own = {c: next(g["title"] for g in f2.values() if g["cls"] == c) for c in classes}
    for c, title in own.items():                       # its own class ground is reached in its band (untried first)
        if title not in seen[c]:
            bad.append(f"{c} never chose its own ground {title}")
    t = offline_tester("Arcanist", dict(x=2168, y=1222, z=7, level=40))
    t.avoid["f2_flats"] = 1e12
    g = t.pick_ground()
    if g["id"] == "f2_flats":
        bad.append("a deadly Strider Flats (left for the run) was chosen again")
    why = "; ".join(f"{c}: {', '.join(sorted(s))}" for c, s in seen.items())
    return not bad, ("; ".join(bad[:6]) if bad else f"every class and level 35-60 chose its band's grounds ({why}); a "
                     f"deadly Strider Flats left -> {g['title']}"), None


def p_f2_no_boss():
    """(No client.) A lone tester never walks in on a boss that needs a party: no planned walk from Highrest's temple
    to a ground it may choose, nor any lap there, enters the Horn Brute's or the Crowned Aurochs' room, and a walk asked
    to go into one is refused (and reported) without a step played."""
    import head as HD
    import party_play as PP
    w, bad, n = PP.wp(), [], 0
    temple = tuple(w[HD.F2_TEMPLE])
    for g in HD.grounds(2):
        if g["type"] in HD.PARTY_TYPES:
            continue
        legs = [("walk", w[f"gate_{g['id']}"])] + PP.lap_plan(g["id"])
        here_ = temple
        for kind, pt in legs:
            for s in PP.segment_steps(kind, pt, here_):
                n += 1
                boss = s.get("to") and HD.party_room(tuple(s["to"]))
                if boss:
                    bad.append(f"{g['title']}: a step to {tuple(s['to'])} is in the {boss}'s room")
            here_ = tuple(pt)
    t = offline_tester("Vanguard", dict(x=temple[0], y=temple[1], z=temple[2], level=50))
    troubles = []
    t.wd.trouble = lambda tester, kind, what, st=None: troubles.append((kind, what))
    for boss, r in HD.NEEDS_PARTY.items():
        t.walk(w[r["point"]], label=f"to the {boss}")      # no_play raises if a single step were played
    refused = [k for k, _ in troubles if k == "party_only"]
    if len(refused) != len(HD.NEEDS_PARTY):
        bad.append(f"walks into the boss rooms were not all refused: {troubles}")
    return not bad, ("; ".join(bad[:6]) if bad else f"{n} planned steps from the temple to the seven solo grounds and "
                     f"round their laps: none in a boss room; walks asked into the rooms of the "
                     f"{' and the '.join(HD.NEEDS_PARTY)} refused as 'party_only'"), None


def p_f2_arrival():
    """Level 42 Vanguard on Floor 2's arrival ledge: the ledge is a safe zone, and it walks the road up to the temple."""
    how = prepare("Vanguard", level=42, pos=f2_point("f2_arrival_ledge"), add=SUPPLIED + VERDANT_PAIR, clear_loot=True,
                  floor2=True)
    p = Proof("f2_arrival", "Vanguard")
    try:
        st0 = p.start()
        p.t.arrive_f2()
        st, temple = p.t.st, f2_point("f2_temple")
        d = max(abs(st["x"] - temple[0]), abs(st["y"] - temple[1]))
        ledge = f2_point("f2_arrival_ledge")
        tier = p.HD.zone_at(ledge)
        ok = (tier == "town" or bool(st0.get("pz"))) and st["z"] == temple[2] and d <= 6
        return ok, (f"on the ledge: zone {tier} (no fights), engine protection zone {bool(st0.get('pz'))}; after the walk "
                    f"at {(st['x'], st['y'], st['z'])}, "
                    f"{d} tiles from the temple, {p.t.played / 60:.0f} minutes [{how}]"), p
    finally:
        p.stop()


def p_f2_town():
    """Level 45 Arcanist in Highrest with Highland loot, 600 gold, 4000 in the bank, no potions and no Waycrystal: sells
    the loot, banks, buys food, potions and a spare Verdant Waycrystal."""
    how = prepare("Arcanist", level=45, pos=f2_point("f2_temple"), coins=600, bank=4000, drop=POTIONS + (11454,),
                  add=F2_LOOT, clear_loot=True, floor2=True)
    p = Proof("f2_town", "Arcanist")
    try:
        st = p.start()
        HD = p.HD
        ids = tuple(i for i, _ in F2_LOOT)
        loot0, pots0 = HD.count(st, ids), HD.count(st, HD.HP_POTIONS + HD.MANA_POTIONS)
        p.t.town("low on mana potions")
        st = p.t.st
        loot1, pots1, cr = HD.count(st, ids), HD.count(st, HD.HP_POTIONS + HD.MANA_POTIONS), HD.count(st, HD.VERDANT)
        ok = loot1 < loot0 and pots1 > pots0 + 10 and cr >= 1 and getattr(p.t, "funds", 0) > 0
        return ok, (f"loot {loot0} -> {loot1}; potions {pots0} -> {pots1}; Verdant Waycrystals {cr}; Banker Hollis said "
                    f"a balance of {getattr(p.t, 'funds', None)} [{how}]"), p
    finally:
        p.stop()


def p_f2_crystal():
    """Level 50 Ranger who died on Floor 2 wakes in Hearthgate with two Verdant Waycrystals: it rides one back up to
    Highrest (the menu answered by the client's modal step)."""
    how = prepare("Ranger", level=50, pos=f2_point("temple_hearthgate"), add=SUPPLIED + VERDANT_PAIR, clear_loot=True,
                  floor2=True)
    p = Proof("f2_crystal", "Ranger")
    try:
        p.start()
        t = p.t
        t.f2_climber = True                          # (it has been on Floor 2: a night tester remembers that itself)
        settled(t)
        t.step()
        st, temple = t.st, f2_point("f2_temple")
        ok = st.get("z") == temple[2] and max(abs(st["x"] - temple[0]), abs(st["y"] - temple[1])) <= 8
        return ok, (f"after one step at {(st.get('x'), st.get('y'), st.get('z'))} with {p.HD.count(st, p.HD.VERDANT)} "
                    f"Verdant Waycrystal(s) left [{how}; it remembered being a Floor 2 climber]"), p
    finally:
        p.stop()


def p_f2_quests():
    """Level 40 Mystic in Highrest with no Floor 2 quests: reads the quest log, asks the giver it names for the quest, and
    the quest is then in progress."""
    how = prepare("Mystic", level=40, pos=f2_point("f2_temple"), add=SUPPLIED + VERDANT_PAIR, clear_loot=True, floor2=True)
    p = Proof("f2_quests", "Mystic")
    try:
        p.start()
        t = p.t
        t.f2_stable_done = True                      # (the stable has its own proof)
        did = t.f2_errand()
        st = t.play([{"do": "journaltab", "tab": "Quests", "name": "f2_quests_after"}, {"do": "wait", "seconds": 1}], "the log again")
        after = p.HD.quest_log(t.messages(st))
        going = [q["name"] for q in after if q["section"] in ("In progress", "Ready to report")]
        ok = did and bool(going)
        return ok, f"asked a giver: {did}; in progress after: {going or 'none'} [{how}]", p
    finally:
        p.stop()


def p_f2_stable():
    """Level 44 Vanguard in Highrest: The First Saddle (Wyn, Iwan's halter, three oat cakes, the pony led home) and Wyn's
    board of mounts."""
    how = prepare("Vanguard", level=44, pos=f2_point("f2_temple"), coins=500, add=SUPPLIED + VERDANT_PAIR,
                  clear_loot=True, floor2=True)
    p = Proof("f2_stable", "Vanguard")
    try:
        p.start()
        t = p.t
        t.f2_log_at = t.played                       # (the quest log has its own proof)
        t.f2_errand()
    finally:
        p.stop()
    log = (p.out / f"{TAG}_head.log").read_text(encoding="utf-8", errors="replace")
    saddled = "MILESTONE The First Saddle" in log
    board = bool(re.search(r"talked to Stablehand Wyn: .*board", log))
    # NR15b: the halter line as the real client got it (its own log, kept in this proof's folder), and no tester note
    # that grazing ponies boxed it in on the road home
    seen = " ".join(f.read_text(encoding="utf-8", errors="replace") for f in p.out.rglob("*") if f.is_file()
                    and f.suffix in (".log", ".txt", ".jsonl", ".json"))
    halter = "lowers its head and lets you slip the halter on" in seen
    boxed = "grazing ponies did not make way" in seen
    return saddled and board, (f"saddled: {saddled}; Wyn's board shown: {board}; the halter line in the client: {halter}; "
                               f"ponies made way: {not boxed} [{how}]"), p


def p_hl19():
    """HL19 (HL15's tester rules in the real client): a level 44 Vanguard on Floor 2 chips salt from the salt-white stones
    on the Bone Mesa and gentles the Horned Grazer Yearling at the edge of the Grazing Downs, then cuts reed at the
    Hornwater and gentles the Hornwater Steer at the drinking bank at dusk (tools/nightrun/saddle.py wild_beasts, as a
    night run plays it). Floor 2's evening is game hours 17 to 8, most of each real hour: in the day the proof waits for
    it. The account's stable and this character's offerings and gathering are cleared first, so a gentling is new."""
    how = prepare("Vanguard", level=44, pos=f2_point("f2_waystation"), coins=500, add=SUPPLIED + VERDANT_PAIR,
                  clear_loot=True, floor2=True, fight=True)
    import saddle as SD
    acc = NC.sql(f"SELECT id FROM accounts WHERE name='{ACCOUNT}'")[0][0]
    new = _row()
    mysql(f"DELETE FROM kv_store WHERE key_name = 'spirebound-mounts.acc-{acc}' "
          f"OR key_name LIKE 'player.{new}.spirebound-gentle%';")
    left_over = NC.sql(f"SELECT COUNT(*) FROM kv_store WHERE key_name = 'spirebound-mounts.acc-{acc}'")[0][0]
    how += f"; the account's stable and this character's offerings forgotten ({'not ' if left_over not in ('0', 0) else ''}cleared)"
    p = Proof("hl19", "Vanguard")
    try:
        p.start()
        t = p.t
        t.wild_left = [SD.YEARLING, SD.STEER]          # (the Chime Hart waits on a riddle: not this proof)
        began = time.time()
        while t.wild_left and time.time() - began < 45 * 60:
            SD.wild_beasts(t, p.HD.wp)
            if t.wild_left:                              # the steer comes at dusk: wait a game hour or so and look again
                t.play([{"do": "wait", "seconds": 90}], "waiting for dusk at the Hornwater")
        log = (p.out / f"{TAG}_head.log").read_text(encoding="utf-8", errors="replace")
        yearling = "MILESTONE The yearling: gentled" in log
        steer = "MILESTONE The steer: gentled" in log
        mins = (time.time() - began) / 60
        return (yearling and steer and left_over in ("0", 0)), (
            f"yearling gentled: {yearling}; steer gentled: {steer}; still to do: {t.wild_left or 'nothing'}; "
            f"{mins:.0f} min [{how}]"), p
    finally:
        p.stop()


def p_gold_change():
    """A right-click on 100 gold coins changes them to a platinum coin, used on the spot, no crosshairs (Jay,
    2026-12-09)."""
    how = prepare("Vanguard", coins=0, add=((3031, 100),), pos=f2_point("temple_hearthgate"), clear_loot=True)
    p = Proof("gold_change", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        g0, pl0 = HD.count(st, 3031), HD.count(st, 3035)
        st = p.t.play([{"do": "rightclick", "id": 3031}, {"do": "wait", "seconds": 2}], "right-click the gold")
        g1, pl1 = HD.count(st, 3031), HD.count(st, 3035)
        said = [m for m in p.t.messages(st) if m.startswith("rightclick")]
        ok = g1 <= g0 - 100 and pl1 >= pl0 + 1 and not any("crosshairs" in m for m in said)
        return ok, f"gold coins {g0} -> {g1}, platinum {pl0} -> {pl1}; {said} [{how}]", p
    finally:
        p.stop()


def p_gold_selfuse():
    """(Diagnosis for the gold fix) 100 gold coins used WITH themselves: does the server's change script take it?"""
    how = prepare("Vanguard", coins=0, add=((3031, 100),), pos=f2_point("temple_hearthgate"), clear_loot=True)
    p = Proof("gold_selfuse", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        g0, pl0 = HD.count(st, 3031), HD.count(st, 3035)
        st = p.t.play([{"do": "rightclick", "id": 3031, "selfuse": True}, {"do": "wait", "seconds": 2}], "use the gold with itself")
        g1, pl1 = HD.count(st, 3031), HD.count(st, 3035)
        return pl1 >= pl0 + 1, f"gold coins {g0} -> {g1}, platinum {pl0} -> {pl1}; {p.t.messages(st)[-3:]} [{how}]", p
    finally:
        p.stop()


def p_party():
    """Four testers form a party (design 6.3)."""
    return False, ("not built: the testers have no party behaviour yet (roadmap NR4), and a proof of four needs four "
                   "client windows, which wait for a time Jay is away"), None


def p_found_weapon():
    """AR4: a found weapon better than the one in its hand is worn, another class's piece is left alone, and the found
    weapon then takes a tier at Weaponsmith Garrick. Level 24 Vanguard in Hearthgate holding a plain sabre (level 1,
    attack 12), with a jagged sword (a Road Bandit's drop, level 20: "It adds 17% to your damage.") and a wand of decay
    (an Arcanist's) in the backpack, shards and gold for a tier."""
    import head as HD
    how = prepare("Vanguard", level=24, pos=HD.places()["temple hearthgate"], clear_loot=True, coins=800, bank=2000,
                  add=((7774, 1), (3072, 1), (16124, 10)))
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    top = int(NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={new}")[0][0] or 100)
    mysql(f"DELETE FROM player_items WHERE player_id={new} AND pid IN (5, 6); "
          f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES ({new}, 6, {top + 1}, 3273, 1, '');")
    how += "; hands emptied, a plain sabre put in the left hand"
    p = Proof("found_weapon", "Vanguard")
    try:
        p.start()
        t = p.t
        settled(t)
        seen = []
        for _ in range(6):                       # out of a fight the client looks at what it carries and wears the better
            st = t.play([{"do": "wait", "seconds": 8}], "look over the backpack")
            seen += [n for n in (st.get("notes") or []) if n.startswith("equip")]
            if any("jagged sword" in w for w in st.get("worn") or []):
                break
        worn = t.st.get("worn") or []
        changed = any("jagged sword" in w for w in worn)
        wand = any("wand" in n for n in seen)
        t.read_upgrade()
        before = t.upgrade_line
        t.upgrade_errand()
        window = chr(10).join(getattr(t, "upgrade_window", []))
        tiered = "jagged sword" in window.lower() and re.search(r"tier 1/5", window) is not None
        ok = changed and not wand and tiered
        return ok, (f"worn: {', '.join(worn)}; equip notes: {' / '.join(seen) or 'none'}; wand of decay worn: {wand}; "
                    f"Next line {before!r}; tier 1 on the jagged sword: {tiered} [{how}]"), p
    finally:
        p.stop()


def _ammo(itemtype):
    """How many of one kind of ammunition the proof character has (saved by the server at logout)."""
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    return int(NC.sql(f"SELECT COALESCE(SUM(count), 0) FROM player_items WHERE player_id={new} AND itemtype={itemtype}")[0][0])


def _gear_loop(t, want, rounds=8):
    """Out of a fight the client looks at what it carries and wears the better pieces (hands.lua gearTick); wait until
    every name in `want` is worn. Returns (worn, equip notes)."""
    seen = []
    for _ in range(rounds):
        st = t.play([{"do": "wait", "seconds": 8}], "look over the backpack")
        seen += [n for n in (st.get("notes") or []) if n.startswith("equip")]
        if all(any(w in x for x in st.get("worn") or []) for w in want):
            break
    return t.st.get("worn") or [], seen


def _plain_left(itemtype, cap=5000):
    """A plain, untouched Tibia piece in the proof character's left hand (in place of its tiered quest weapon), and room
    to carry, so a hunt is not cut short by a town trip for weight."""
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    top = int(NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={new}")[0][0] or 100)
    mysql(f"DELETE FROM player_items WHERE player_id={new} AND pid=6; "
          f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES ({new}, 6, {top + 1}, {itemtype}, 1, ''); "
          f"UPDATE players SET cap={cap} WHERE id={new};")
    return f"; its quest weapon taken out of its hand, a plain item {itemtype} put there; capacity {cap}"


ARROW_IDS = (3447, 3448, 3449)       # arrow, poison and burst: whichever its quiver holds (a band run's tester has better ones)


def p_own_ranger():
    """AR5: a Ranger finds our own ashwood longbow, ranger's hood and ranger's cloak (proof drops in its backpack, as if
    from Ruin Archers and the bandit elites) and wears all three, leaves the starweave hat (an Arcanist's or Mystic's) in
    the bag though its head is bare, has Garrick make the longbow tier 1, then hunts and shoots arrows with it."""
    import head as HD
    how = prepare("Ranger", level=28, pos=HD.places()["temple hearthgate"], clear_loot=True, coins=800, bank=2000,
                  add=((8029, 1), (3405, 1), (17829, 1), (6096, 1), (16124, 10)) + SUPPLIED)
    how += _plain_left(3350)
    arrows0 = sum(_ammo(i) for i in ARROW_IDS)
    p = Proof("own_ranger", "Ranger")
    try:
        p.start()
        t = p.t
        settled(t)
        worn, seen = _gear_loop(t, ("ashwood longbow", "ranger's hood", "ranger's cloak"))
        mine = all(any(w in x for x in worn) for w in ("ashwood longbow", "ranger's hood", "ranger's cloak"))
        hat = any("starweave" in x for x in worn) or any("starweave" in n for n in seen)
        t.read_upgrade()
        t.upgrade_errand()
        window = chr(10).join(getattr(t, "upgrade_window", []))
        tiered = "ashwood longbow" in window.lower() and re.search(r"tier 1/5", window) is not None
        st = _hunt(p, "wolf_copse")
        kills = p.t.total("kills")
        still = any("ashwood longbow" in x for x in (st.get("worn") or []))
    finally:
        p.stop()
    shot = arrows0 - sum(_ammo(i) for i in ARROW_IDS)
    ok = mine and not hat and tiered and kills > 0 and shot > 0 and still
    return ok, (f"worn: {', '.join(worn)}; equip notes: {' / '.join(seen) or 'none'}; starweave hat worn: {hat}; tier 1 on "
                f"the ashwood longbow: {tiered}; hunted Wolf Copse with it: {kills} kills, {shot} arrows shot, still in hand: "
                f"{still} [{how}]"), p


def p_own_crossbow():
    """AR5: a Ranger holding a plain crossbow finds our own ironbrace crossbow, changes to it, and hunts with it,
    shooting bolts from its quiver."""
    import head as HD
    how = prepare("Ranger", level=28, clear_loot=True, add=((14247, 1),) + SUPPLIED)
    how += _plain_left(3349) + " (bolts in its quiver)"
    bolts0 = _ammo(3446)
    p = Proof("own_crossbow", "Ranger")
    try:
        p.start()
        t = p.t
        settled(t)
        worn, seen = _gear_loop(t, ("ironbrace crossbow",))
        changed = any("ironbrace crossbow" in x for x in worn)
        st = _hunt(p, "wolf_copse")
        kills = p.t.total("kills")
    finally:
        p.stop()
    shot = bolts0 - _ammo(3446)
    ok = changed and kills > 0 and shot > 0
    return ok, (f"worn: {', '.join(worn)}; equip notes: {' / '.join(seen) or 'none'}; hunted Wolf Copse: {kills} kills, "
                f"{shot} bolts shot [{how}]"), p


def p_own_caster():
    """AR5: an Arcanist finds our own starweave hat, silkweave skirt and ember-bound grimoire and wears all three (the
    grimoire in the shield hand, as a spellbook), leaves a ranger's cloak in the bag, and hunts with its spells."""
    how = prepare("Arcanist", level=26, clear_loot=True, add=((6096, 1), (5918, 1), (21400, 1), (17829, 1)) + SUPPLIED)
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    mysql(f"UPDATE players SET cap=5000 WHERE id={new};")
    how += "; capacity 5000"
    p = Proof("own_caster", "Arcanist")
    try:
        p.start()
        t = p.t
        settled(t)
        want = ("starweave hat", "silkweave skirt", "ember-bound grimoire")
        worn, seen = _gear_loop(t, want)
        mine = all(any(w in x for x in worn) for w in want)
        cloak = any("ranger's cloak" in x for x in worn) or any("cloak" in n for n in seen)
        st = _hunt(p, "wolf_copse")
        n = _used(st, ("attack_target", "strike", "attack_area"))
        kills = p.t.total("kills")
    finally:
        p.stop()
    ok = mine and not cloak and kills > 0 and n > 0
    return ok, (f"worn: {', '.join(worn)}; equip notes: {' / '.join(seen) or 'none'}; ranger's cloak worn: {cloak}; "
                f"hunted Wolf Copse: {n} attack spells, {kills} kills [{how}]"), p


def p_chest():
    """A lap that passes its ground's chest opens it once; the game's answer to a second try ("fills again in about
    N hours") is remembered, and the chest is then left alone (the 20-hour wait, kept between runs)."""
    import head as HD
    how = prepare("Vanguard", level=22, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    mysql(f"DELETE FROM kv_store WHERE key_name LIKE 'player.{new}.spirebound-chests%';")
    how += "; its own ground-chest records forgotten (the account's first-time records stay: a first open may be the daily refill)"
    mem = HD.chest_memory()
    mem.pop(CHAR, None)
    HD.CHEST_MEMORY.write_text(json.dumps(mem, indent=1, sort_keys=True), encoding="utf-8")
    p = Proof("chest", "Vanguard")
    try:
        p.start()
        t = p.t
        g = next(x for x in HD.grounds() if x["id"] == "bramble_run")
        settled(t)
        t.hunt_lap(g)                                   # the night run's own lap: the chest is opened on the way
        opened = t.chests_opened
        wait1 = HD.chest_memory().get(CHAR, {}).get(g["id"], 0) - time.time()
        # forget the wait, as a tester whose memory file was lost: the game's own answer must bring it back
        mem = HD.chest_memory()
        mem.get(CHAR, {}).pop(g["id"], None)
        HD.CHEST_MEMORY.write_text(json.dumps(mem, indent=1, sort_keys=True), encoding="utf-8")
        c = HD.wp()[f"chest_{g['id']}"]                 # the lap walked on past it: back to the lap's spot nearest the chest
        near = min((pt for k, pt in HD.PP.lap_plan(g["id"]) if k == "hunt" and pt[2] == c[2]),
                   key=lambda pt: max(abs(pt[0] - c[0]), abs(pt[1] - c[1])))
        t.walk(near, label="back to the chest's side of the ground")
        tried = t.chest_stop(g)
        wait2 = HD.chest_memory().get(CHAR, {}).get(g["id"], 0) - time.time()
        again = t.chest_stop(g)                         # now it must leave the chest alone
        log = (p.out / "proof_head.log").read_text(encoding="utf-8") if (p.out / "proof_head.log").exists() else ""
        said = [ln.split("] ", 1)[-1] for ln in log.splitlines() if "CHEST" in ln]
        ok = opened == 1 and wait1 > 19 * 3600 and tried and 18 * 3600 < wait2 <= 20 * 3600 and not again
        return ok, (f"opened on the lap: {opened}; wait kept {wait1 / 3600:.1f} h; with the memory lost it tried again "
                    f"({tried}) and kept the game's wait {wait2 / 3600:.1f} h; a third pass left it alone ({not again}); "
                    f"head log: {' / '.join(said)} [{how}]"), p
    finally:
        p.stop()


# ---------------------------------------------------------------- Jay's tester rules (2026-12-22), one proof each
def _health_at(L, i):
    """The health % of the last sample line before log line i."""
    for j in range(i, max(0, i - 40), -1):
        m = re.search(r"health (\d+)%", L[j])
        if m and " at (" in L[j]:
            return int(m.group(1))
    return None


def p_fill_up():
    """Rule 1: no potions, 20,000 gold in the bank and none carried: it fills its bag to its weight or purse, drawing
    on the bank, split as SUPPLY starts it."""
    how = prepare("Vanguard", level=20, bank=20000, coins=0, drop=POTIONS, clear_loot=True)
    p = Proof("fill_up", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        p.t.town("proof: fill up")
        st = p.t.st
        hp, mp = HD.count(st, HD.HP_POTIONS), HD.count(st, HD.MANA_POTIONS)
        bank = int(NC.sql(f"SELECT balance FROM players WHERE name='{CHAR}'")[0][0])
        cap, tot = st.get("cap", 0), st.get("capTotal") or 0
        least = HD.SUPPLY["Vanguard"]
        ok = hp + mp > 2 * (least[0] + least[1]) and bank < 20000
        return ok, (f"health {hp} and mana {mp} potions (SUPPLY's least {least[0]} and {least[1]}); bank 20000 -> {bank}; "
                    f"free capacity after {cap} of {tot} oz [{how}]"), p
    finally:
        p.stop()


def p_junk():
    """Rule 2: a bag nearly full of a heavy item the shops paid little for: it drops that, and keeps what pays."""
    import weights as WT
    heavy = next(i for i, (n, w) in sorted(WT.items().items()) if n == "plate armor")
    how = prepare("Vanguard", level=20, add=((heavy, 1),) * 8, clear_loot=True)   # room in sight for all eight: a bag shows 20 slots
    p = Proof("junk", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        p.t.prices = {"plate armor": 40}             # as a shop paid it on an earlier trip (learn_prices)
        before = HD.count(st, (heavy,))
        tight, potions = st.get("cap", 999), HD.count(st, HD.HP_POTIONS)
        p.t.drop_junk()
        after = HD.count(p.t.st, (heavy,))
        ok = before == 8 and after == 0 and HD.count(p.t.st, HD.HP_POTIONS) == potions > 0
        return ok, (f"plate armor ({WT.weight(heavy)} oz, paid 40 gold) {before} -> {after}; free capacity was {tight} oz; "
                    f"potions kept {HD.count(p.t.st, HD.HP_POTIONS)} [{how}]"), p
    finally:
        p.stop()


def p_heal_marks():
    """Rule 3: hunting, it heals by spell under 90% and drinks a health potion only under 65%
    (Jay, 2026-12-26). It starts at 62% health, between the old marks and the new: on 2026-12-26 its hired companions
    took every hit, it never fell under 90%, and the proof failed with nothing measured."""
    how = prepare("Vanguard", level=24, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True, health=0.62)
    p = Proof("heal_marks", "Vanguard")
    try:
        p.start()
        _hunt(p, "bandit_road")
        L = _log(p)
        heals = [int(m.group(1)) for x in L for m in [re.search(r"heal at (\d+)% health", x)] if m]
        pots = [int(m.group(1)) for x in L for m in [re.search(r"health (\d+)%: drinking a potion", x)] if m]
        heals = [h for h in heals if h is not None]
        ok = bool(heals) and bool(pots) and max(heals) < 90 and all(h < 65 for h in pots)
        return ok, (f"heal spells cast at health {sorted(heals)[:6]}...{sorted(heals)[-3:] if heals else ''} ({len(heals)}); "
                    f"health potions at {sorted(pots)[-5:]} ({len(pots)}) [{how}]"), p
    finally:
        p.stop()


def p_stand():
    """Rule 3: a Ranger stands and fights: no two-step kiting on a hunt, and it kills."""
    how = prepare("Ranger", level=22, add=SUPPLIED + ((3447, 400),), clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("stand", "Ranger")
    try:
        p.start()
        _hunt(p, "bandit_road")
        L = _log(p)
        kites = sum("kiting:" in x for x in L)
        lost = sum("fight lost:" in x for x in L)
        ok = kites == 0 and p.t.total("kills") > 0
        return ok, f"kiting lines {kites}; fights lost {lost}; kills {p.t.total('kills')}; deaths {p.t.total('died')} [{how}]", p
    finally:
        p.stop()


def p_phases():
    """Rule 4: little gold at level 25 is the money phase (no mana potions for speed on its hunt); a full bank is the
    grind phase."""
    how = prepare("Vanguard", level=25, bank=0, coins=200)
    p = Proof("phases", "Vanguard")
    try:
        p.start()
        p.t.funds = 0
        first = p.t.phase()
        p.t.funds = 50000
        second = p.t.phase()
        notes = [n for n in p.t.notes if n.startswith("phase:")] if hasattr(p.t, "notes") else []
        ok = first == "money" and second == "grind"
        return ok, f"200 gold: {first}; 50,200 gold: {second} (floor {p.HD.money_floor('Vanguard', 25):,}) [{how}]", p
    finally:
        p.stop()


def p_task():
    """Rule 7: it takes the hunting task of the ground it hunts next, hunts it out, and hands it in on its next trip."""
    how = prepare("Vanguard", level=12, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    mysql(f"DELETE FROM kv_store WHERE key_name LIKE 'player.{new}.spirebound-tasks%';")
    how += "; its hunting tasks cleared"
    p = Proof("task", "Vanguard")
    try:
        p.start()
        HD = p.HD
        settled(p.t)
        g = next(x for x in HD.grounds() if x["id"] == "wasp_fields")
        p.t.task_errand(g)
        took = getattr(p.t, "task", None)
        if not took:
            return False, f"no task taken for {g['title']} [{how}]", p
        t_end = time.time() + 2700      # 75 wasps took over 30 minutes at level 12 (70 of 75 at 30)
        while time.time() < t_end and not any("Task complete" in m for m in p.t.heard_log()):
            settled(p.t)
            p.t.hunt_lap(g)
        done = any("Task complete" in m for m in p.t.heard_log())
        p.t.task_errand(g)
        paid = getattr(p.t, "task_money", 0)
        ok = done and paid > 0
        return ok, (f"took {took['count']} {took['monster']}s; complete: {done}; handed in for {paid} gold; "
                    f"holds now: {(getattr(p.t, 'task', None) or {}).get('monster')} [{how}]"), p
    finally:
        p.stop()


def p_quest_level():
    """Rule 8: at the level a quest allows, it asks the givers, hunts what it took where it chooses, and reports it
    (Bread for the Road cleared on the copy, so there is one to take)."""
    how = prepare("Vanguard", level=14, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    mysql(f"DELETE FROM player_storage WHERE player_id={new} AND player_storage.key IN (50101, 50111);")
    how += "; Bread for the Road cleared"
    p = Proof("quest_level", "Vanguard")
    try:
        p.start()
        p.t.unlock_errands()
        held = dict(getattr(p.t, "quests_held", {}))
        if not held:
            return False, f"no quest taken at level 14 [{how}]", p
        name = next(iter(held))
        t_end = time.time() + 1800
        while time.time() < t_end and not any(f"{name}: done!" in m for m in p.t.heard_log()):
            settled(p.t)
            p.t.hunt_lap(p.t.pick_ground())
        done = any(f"{name}: done!" in m for m in p.t.heard_log())
        p.t.unlock_errands()
        ok = done and name not in getattr(p.t, "quests_held", {})
        return ok, f"took {sorted(held)}; {name} done: {done}; reported: {ok} [{how}]", p
    finally:
        p.stop()


def _rotation(cls, level, ground, extra=()):
    how = prepare(cls, level=level, add=SUPPLIED + tuple(extra), clear_loot=True, room=5000, real=True, fight=True)
    p = Proof(f"rotation_{cls.lower()}", cls)
    try:
        p.start()
        st = _hunt(p, ground)
        sp = {w: u for w, u in (st.get("spells") or {}).items() if u.get("used") or u.get("damage")}
        rows = sorted(sp.items(), key=lambda kv: -(kv[1].get("used") or 0))
        table = "; ".join(f"{u.get('name') or w} {u.get('used', 0)} casts, {u.get('mana', 0)} mana, {u.get('damage', 0)} dmg"
                          for w, u in rows)
        attack = [u for u in sp.values() if u.get("kind") in ("attack_target", "attack_area", "strike")]
        ok = bool(attack) and p.t.total("kills") > 0 and any(u.get("damage") for u in sp.values())
        return ok, f"kills {p.t.total('kills')}; {table} [{how}]", p
    finally:
        p.stop()


def p_rotation_vanguard():
    """Rule 9: the Vanguard's rotation on one lap, with its casts, mana and damage by spell."""
    return _rotation("Vanguard", 24, "bandit_road")


def p_rotation_ranger():
    """Rule 9: the Ranger's rotation."""
    return _rotation("Ranger", 22, "bandit_road", ((3447, 400),))


def p_rotation_arcanist():
    """Rule 9: the Arcanist's rotation."""
    return _rotation("Arcanist", 22, "bandit_road")


def p_rotation_mystic():
    """Rule 9: the Mystic's rotation."""
    return _rotation("Mystic", 22, "bandit_road")


def p_pinned():
    """(lead, 2026-12-23) a tester pinned by monsters fights its way out: placed in the Waspgrass tunnel where the task
    proof timed out three walks in a row among Meadow Wasps, it walks back to the temple."""
    how = prepare("Vanguard", level=15, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True, pos=(1227, 1211, 8))
    p = Proof("pinned", "Vanguard")
    try:
        p.start()
        temple = tuple(p.HD.wp()["temple_hearthgate"])
        # out by the lap plan's own way up, as a tester leaves the tunnel at the end of its lap (the walk planner keeps to
        # one floor), then home
        p.t.play(p.HD.PP.segment_steps("up", (1214, 1203, 8), p.HD.here(p.t.st)), "up out of the wasp tunnel")
        p.t.walk(temple, label="home from the Waspgrass Fields")
        L = _log(p)
        timeouts = sum("TIMEOUT walking" in x for x in L)
        st = p.t.st
        home = st.get("z") == temple[2] and abs(st.get("x", 0) - temple[0]) + abs(st.get("y", 0) - temple[1]) <= 6
        ok = home and timeouts == 0
        return ok, f"back at the temple: {home}; walk timeouts {timeouts}; kills {p.t.total('kills')}; deaths {p.t.total('died')} [{how}]", p
    finally:
        p.stop()


def p_companions():
    """(lead, 2026-12-23) a lone tester with gold in the bank hires a shieldbearer and a mender at the Company Board and
    takes them into the Bandit Road's party cave (COMPANIONS lines in the report)."""
    how = prepare("Vanguard", level=22, bank=20000, coins=300, add=SUPPLIED, clear_loot=True, room=5000, real=True, fight=True)
    p = Proof("companions", "Vanguard")
    try:
        p.start()
        settled(p.t)
        p.t.funds = 20000                                 # as its bank visit on the town trip tells it
        g = next(x for x in p.HD.grounds() if x["id"] == "bandit_road")
        p.t.hunt_lap(g)
        f = p.t.out / f"{p.t.tag}_head.log"
        notes = [n for n in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []) if "COMPANIONS" in n or "companions" in n]
        heard = [m for m in p.t.heard_log() if "hired for an hour" in m]
        ok = bool(heard)
        return ok, f"hired: {heard[-1:] or 'no'}; notes {notes[-1:]}; kills {p.t.total('kills')}; deaths {p.t.total('died')} [{how}]", p
    finally:
        p.stop()


def p_cook():
    """FB4 (c): raw meat in the bag: it cooks Seared Meat at the inn's oven (finding the recipe first) and eats it."""
    how = prepare("Vanguard", level=20, add=((3577, 5),), clear_loot=True)
    p = Proof("cook", "Vanguard")
    try:
        p.start()
        settled(p.t)
        p.t.cook_meal()
        n = getattr(p.t, "meals", 0)
        return n == 1, f"meals cooked and eaten {n}; notes {[x for x in getattr(p.t, 'notes', []) if 'cook' in x.lower()][-2:]} [{how}]", p
    finally:
        p.stop()


PROOFS = {"own_ranger": p_own_ranger, "own_crossbow": p_own_crossbow, "own_caster": p_own_caster,
          "found_weapon": p_found_weapon, "resupply": p_resupply, "weapon10": p_weapon10, "yard": p_yard, "ground_choice": p_ground_choice,
          "give_up": p_give_up, "sell_bank": p_sell_bank, "tier": p_tier, "attack_one": p_attack_one,
          "attack_three": p_attack_three, "heal": p_heal, "quest_step": p_quest_step, "party": p_party,
          "f2_choice": p_f2_choice, "f2_no_boss": p_f2_no_boss, "f2_arrival": p_f2_arrival, "f2_town": p_f2_town,
          "f2_crystal": p_f2_crystal, "f2_quests": p_f2_quests, "f2_stable": p_f2_stable, "hl19": p_hl19, "gold_change": p_gold_change, "gold_selfuse": p_gold_selfuse,
          "chest": p_chest, "death_young": p_death_young, "death_30": p_death_30, "bless": p_bless,
          "potion_look": p_potion_look, "gear_rod": p_gear_rod, "area_mana": p_area_mana,
          "fill_up": p_fill_up, "junk": p_junk, "heal_marks": p_heal_marks, "stand": p_stand, "phases": p_phases,
          "task": p_task, "quest_level": p_quest_level, "rotation_vanguard": p_rotation_vanguard,
          "rotation_ranger": p_rotation_ranger, "rotation_arcanist": p_rotation_arcanist,
          "rotation_mystic": p_rotation_mystic, "cook": p_cook, "pinned": p_pinned, "companions": p_companions}
OFFLINE = {"f2_choice", "f2_no_boss"}         # rule proofs with no client and no server (they run beside a night run)


def results():
    return json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}


def run_one(name):
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pic = None
    try:
        ok, why, p = PROOFS[name]()
        pic = p.picture() if p else None
        if p and _row() != p.row:            # 2026-12-21: a yard proof "passed" as a level 44 Floor 2 copy someone else
            ok, why = False, ("the proof itself broke: the proof character was replaced while it played (another program "
                              "prepared its own Pilot Proof on the night server): " + why)
    except Exception as e:                   # a proof that breaks is a FAIL with the reason, never a silent skip
        ok, why = False, f"the proof itself broke: {type(e).__name__}: {e}"
    res = results()
    res[name] = dict(result="PASS" if ok else "FAIL", reason=why, picture=pic, at=time.strftime("%Y-%m-%d %H:%M"),
                     minutes=round((time.time() - t0) / 60, 1), commit=_commit())
    RESULTS.write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_page(res)
    print(f"{name}: {'PASS' if ok else 'FAIL'}: {why}" + (f" (picture {pic})" if pic else ""), flush=True)
    return ok


def _commit():
    import subprocess
    if NC.FROZEN:                            # the commit the proof played (night.py prove exports one, as a run does)
        return Path(NC.FROZEN).name
    return subprocess.run(["git", "-C", str(NC.ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def write_page(res):
    L = ["# Night run proofs (`night.py prove`)", "",
         "Each proof puts one tester in a prepared state on the night server and checks one behaviour through the real "
         "path (design 14.1). States are prepared in the night server's own database while the proof character is "
         "offline; each line says how. Pictures stay on Jay's PC in `.local/nightrun/proofs/`.", "",
         "| Proof | Result | When | Minutes | Why |", "|---|---|---|---|---|"]
    for name in PROOFS:
        r = res.get(name)
        if not r:
            L.append(f"| {name} | not run | | | |")
            continue
        L.append(f"| {name} | **{r['result']}** | {r['at']} ({r.get('commit')}) | {r['minutes']} | {r['reason'].replace('|', '/')} |")
    status = PAGE.parent / "proofs_status.md"           # the night-run session's latest report for the lead (kept by hand)
    if status.exists():
        L += ["", status.read_text(encoding="utf-8").strip()]
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv):
    if not argv or argv[0] == "list":
        res = results()
        for name in PROOFS:
            r = res.get(name)
            print(f"{name:14} {r['result'] if r else 'not run':8} {(r or {}).get('reason', '')[:120]}")
        return 0
    names = list(PROOFS) if argv[0] == "all" else argv
    bad = [n for n in names if n not in PROOFS]
    if bad:
        print("nightrun prove: no such proof:", ", ".join(bad), "| proofs:", ", ".join(PROOFS))
        return 2
    if all(n in OFFLINE for n in names):     # HL13: rule proofs alone touch no server and open no client
        oks = [run_one(n) for n in names]
        print(f"nightrun prove: {sum(oks)} of {len(oks)} passed")
        return 0 if all(oks) else 1
    if NC.jay_playing():
        print("nightrun prove: Jay's own game client is open: not starting")
        return 3
    if NC.server("status") != "online":
        print("nightrun prove: starting the night server:", NC.server("start"))
    NC.setup()
    oks = [run_one(n) for n in names]
    print(f"nightrun prove: {sum(oks)} of {len(oks)} passed")
    return 0 if all(oks) else 1
