#!/usr/bin/env python3
"""Floor 2's own monsters and materials (roadmap HL7; plan docs/superpowers/specs/2026-12-07-floor2-plan.md).

One table, read by the other generators (never hand-edit their output):
  * BOSSES     the Horn Brute's and the Crowned Aurochs' own numbers (their fights: scripts/spirebound/bosses_floor2.lua)
  * GARRISON   the labyrinth's garrison: Hornguards and their slingers, posted at the labyrinth's stairs
  * ELITES     three named elites, one in each of three grounds, out again 15 minutes after a kill
  * ROAMERS    two rare roamers that come out on Floor 2's grounds now and then (like Floor 1's, AD4)
  * MATERIALS  a trade material on every Floor 2 monster; the Outfitter of Highrest buys them, and the Quartermaster
               of Highrest turns them into ammunition and potions (HL8: tools/economy_floor2.py RECIPES)
tools/gen_monsters.py merges them into Floor 2's monster files; tools/balance.py checks the materials' prices;
tools/gen_floor_content.py puts them on the Outfitter's list; write_lua() writes lib/spirebound/floor2_data.lua.
Looks are placeholders (borrowed outfits) until our own art: ART_REQUESTS.md lists each one.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD, PLAT = 3031, 3035
FLOOR = 2

# ---------------------------------------------------------------- the two bosses (Claude's call, Jay can veto)
# Health from what a party deals (Floor 1 measured: about 36 damage a second per level-30 player in tier-3 gear;
# the model's 4 + level gives about 50 at level 45 and 60 at level 55).
# Horn Brute: a party boss for 3 to 5 at about level 45. Five deal about 275 a second: 36,000 is a little over two
# minutes, plus the time spent dodging charges and the windows where it is dazed. A crowd at the Pass makes it shorter.
# Crowned Aurochs: a raid boss like the Axe-Lord (up to 20 in the hall). About ten level-55s deal 590 a second;
# 180,000 is about five minutes for eight (Jay, Q198, 2026-12-26; it was 110,000), longer while its herd shields it. Experience as the Axe-Lord's (8,000 for
# 60,000 health) at the same rate.
BOSSES = {
    # own look 2354 (art/models/horn_brute.py; Jay approved round 4, 2026-12-08) and a bull's corpse, as the Herd Bull's
    "Horn Brute": dict(hp=36000, xp=5000, speed=130, armor=30, defense=30, melee=-230, summons=[],
                       look=(2354, 0, 0, 0, 0, 0), corpse=17422,
                       voices=["HRRRAAAWNK!", "The Horn Brute paws the dirt."],
                       events=["SpireF2BossHurt", "SpireF2BossDeath"]),
    # round 4 (2026-12-08, the lead's call): a raid of about ten level-55s (Jay, Q78: floor bosses stay raids) deals about
    # 10 x 59 = 590 a second by tools/balance.py's model (4 + level); 140,000 took them about 4 minutes, the Axe-Lord's
    # raid of nine level-32s needs about 3 (60,000 / 324). 110,000 is about 3.1 minutes, as his. Experience at his rate.
    # own look 2370 (drawn by hand; Jay, 2026-12-25: "approve hl9-aurochs-walk")
    # 2026-12-26: 180,000 (Jay, "Q198: yes"): eight level-55s with the raid's real gear beat 110,000 in 3.2 minutes,
    # no deaths; at the same rate this is a little over five.
    "Crowned Aurochs": dict(hp=180000, xp=14700, speed=120, armor=40, defense=40, melee=-290, summons=[],
                            look=(2370, 0, 0, 0, 0, 0),
                            change_target=(6000, 15), elements={"physical": 10},
                            voices=["The Crowned Aurochs lowers its great crowned head.", "MMMMRRROOOOO!"],
                            events=["SpireF2BossHurt", "SpireF2BossDeath"]),
}

# ---------------------------------------------------------------- the labyrinth's garrison (sentries)
# Herders who swore themselves to the Aurochs long ago and keep its labyrinth: a Hornguard with a shield and a horned
# helm, and a Slinger who keeps her distance. They stand in pairs at the labyrinth's stairs (scripts/spirebound/
# floor2_wilds.lua; the stairs are the map's named points, so HL4's new labyrinth keeps them), and come back
# GARRISON_RESPAWN seconds after they fall. Numbers sit between the labyrinth's Stonehide Bull and the Herd Bull elite.
GARRISON_RESPAWN = 6 * 60
GARRISON_POSTS = ["f2_lab1_up", "f2_lab2_down", "f2_lab2_up", "f2_lab3_down", "f2_lab3_up"]
GARRISON = {
    "Hornguard": dict(desc="a hornguard", look=(131, 79, 57, 57, 79, 1), corpse=18074, hp=1200, xp_mult=0.55,
                      speed=105, race="blood", armor=26, defense=26, coins=1.5,
                      attacks=[("melee", 0, -100), ("cleave", -40, -105, 1)],
                      voices=["The Crowned One sleeps. Turn back.", "No herd passes."], elements={"physical": 10}),
    "Hornguard Slinger": dict(desc="a hornguard slinger", look=(137, 79, 57, 57, 79, 0), corpse=18042, hp=800,
                              xp_mult=0.55, speed=100, race="blood", armor=16, defense=16, dist=4, coins=1.5,
                              attacks=[("melee", 0, -25), ("sling", -35, -95, 6)],
                              voices=["Stone for the climber!", "Hold the stair!"]),
}

# ---------------------------------------------------------------- three named elites (loners, one per ground)
# Out at the ground's deepest monster spot; back ELITE_RESPAWN seconds after a kill (like Floor 1's elites). Tuned for
# one player at the top of the ground's levels or two below it. Each glows a little, like Floor 1's.
ELITE_RESPAWN = 15 * 60
ELITES = {
    # (PL2, 2026-12-24) more health for the three, Jay: "approve pl2-floor2-elites-too-short": alone at their posted
    # level they fell in 6 to 18 s. xp_hp is the health their experience is still worked out from (the reward stays).
    # Greymane: an old ridge cat, grey at the muzzle, in Ridgecat Crags (Vanguard). Pounces from 4 tiles.
    "Greymane": dict(ground="f2_crags", kind="Ridge Cat", desc="Greymane", look=(2303, 0, 0, 0, 0, 0), corpse=5986,
                     hp=7500, xp_hp=2600, xp_mult=0.6, speed=150, race="blood", armor=22, defense=24, light=(3, 215), coins=3.0,
                     attacks=[("melee", 0, -120), ("charge", -50, -140, 4)], voices=["Greymane's tail lashes."], events=["SpireOneMechThink", "SpireOneMechDeath"], spell_chance=10),
    # The Hive Regent: the Blighthive's queen in Blighthive Gully (Mystic). Spits blight and calls wasps from the hive.
    "The Hive Regent": dict(ground="f2_gully", kind="Blight Wasp", desc="the Hive Regent", look=(2302, 0, 0, 0, 0, 0),
                            corpse=13983, hp=8000, xp_hp=2300, xp_mult=0.6, speed=120, race="venom", armor=18, defense=18,
                            light=(3, 30), coins=3.0, summons=[("Blight Wasp", 2)], elements={"earth": 50, "fire": -10},
                            attacks=[("melee", 0, -70, None, "poison"), ("earth", -50, -120, 4)],
                            voices=["BZZZZZZZT!", "The hive answers its Regent."], events=["SpireOneMechThink", "SpireOneMechDeath"], spell_chance=10),
    # Scarback: the cutthroats' chief on Cutthroat Mesa (Ranger), with two of his own. A war cry and a thrown knife.
    "Scarback": dict(ground="f2_mesa", kind="Hill Cutthroat", desc="Scarback", look=(2210, 0, 0, 0, 0, 0), corpse=18050,
                     hp=6500, xp_hp=3000, xp_mult=0.6, speed=120, race="blood", armor=24, defense=24, light=(3, 206), coins=3.0,
                     summons=[("Hill Cutthroat", 2)],
                     attacks=[("melee", 0, -125), ("physical", -50, -120, 5), ("howl", -40, -90, 2)],
                     voices=["This mesa is mine, climber.", "Cut them off!"], events=["SpireOneMechThink", "SpireOneMechDeath"], spell_chance=10),
}

# ---------------------------------------------------------------- two rare roamers (like Floor 1's AD4 roamers)
# One of them comes out every ROAMER_EVERY seconds on one of its grounds, once Floor 2 is open, and leaves after
# ROAMER_STAYS. Purse: about ROAMER_PURSE_MINUTES of Floor 2's gold target. Keepsake and title like Floor 1's, with the
# same 4% chance and its bad-luck rule (lib/spirebound/roamers.lua creditKill).
ROAMER_EVERY = (30 * 60, 50 * 60)
ROAMER_STAYS = 15 * 60
ROAMER_PURSE_MINUTES = 10
ROAMERS = {
    # Old Bellwether: the herd's old leader with a cracked bell at its throat; walks with four grazers that scatter
    # when hurt (Floor 2's twist), and flees itself once badly hurt, so it must be cornered.
    "Old Bellwether": dict(id="old_bellwether", band=(35, 48), grounds=["f2_downs", "f2_ridge", "f2_flats"],
                           desc="the Old Bellwether", look=(2306, 0, 0, 0, 0, 0), corpse=42230, hp=2800, xp_mult=0.4,
                           speed=130, race="blood", armor=22, defense=22, light=(4, 210), run=700,
                           guards=[("Horned Grazer", 4)],
                           attacks=[("melee", 0, -110), ("charge", -60, -150, 4)],
                           voices=["CLONK... CLONK...", "The Old Bellwether's cracked bell rings out."], events=["SpireOneMechThink", "SpireOneMechDeath"], spell_chance=10,
                           keepsake=(21204, "Bellwether's Bell", "Bellwether's Bells",
                                     "A cracked bronze bell from the Old Bellwether's throat. A keepsake for a house shelf."),
                           title="Bellbreaker"),
    # Sunscale: a golden wyrmling off the Roost that glides over the far grounds, breathes fire in a line and flies
    # off when hurt (it runs at a quarter of its health).
    "Sunscale": dict(id="sunscale", band=(48, 60), grounds=["f2_steppe", "f2_mesa", "f2_canyon"], desc="Sunscale",
                     look=(2367, 0, 0, 0, 0, 0), corpse=18050, hp=3800, xp_mult=0.4, speed=170, race="blood",
                     armor=26, defense=26, light=(5, 206), run=950, elements={"fire": 80, "ice": -15},
                     attacks=[("melee", 0, -120), ("fire", -80, -170, 4)],
                     voices=["Sunscale's wings flash gold.", "SKREEEEE!"], events=["SpireOneMechThink", "SpireOneMechDeath"], spell_chance=10,
                     keepsake=(5920, "Sunscale's Golden Scale", "Sunscale's Golden Scales",
                               "A scale from Sunscale's back, gold all the way through. A keepsake for a house wall."),
                     title="Sunchaser"),
}

# ---------------------------------------------------------------- small game: the herds (roadmap HL12)
# Harmless grazers in herds on the Downs and the Shelf, between the grounds (maps/floor2_herds.py places them; DESIGN.md
# 3.4b, the plan's section 4). Shy like Floor 1's small game: they keep away from people (they "run" at full health),
# and the floor's twist goes one better: when one of a herd is hurt, the whole herd bolts at once
# (scripts/spirebound/floor2_herds.lua, the event SpireHerdBolt). Small game's pay: a few percent of a Horned Grazer's
# experience, food and feathers, no coins and no material, so a herd never becomes a farm; never a hunting task.
# Looks: our approved Floor 1 small game, borrowed until their own art (ART_REQUESTS.md); the Fell Wether has its own
# (2369, Jay, 2026-12-25). Claude's call, Jay can veto.
HERD_XP_SHARE = 0.08            # a herd animal pays at most this share of a Horned Grazer's experience (balance.py --check)
HERD_EVENT = "SpireHerdBolt"
HERDS = {
    "Highland Roe": dict(desc="a highland roe", look=(2343, 0, 0, 0, 0, 0), corpse=4016, hp=110, xp=12, speed=190,
                         loot=[(3577, 40000, 2)], voices=[]),
    "Fell Wether": dict(desc="a fell wether", look=(2369,), corpse=5994, hp=150, xp=15, speed=150,
                        loot=[(3577, 50000, 3), (3582, 8000, 1)], voices=["Baaah.", "Mehhh."]),
    "Heath Grouse": dict(desc="a heath grouse", look=(2344, 0, 0, 0, 0, 0), corpse=4330, hp=55, xp=6, speed=170,
                         loot=[(3606, 25000, 1), (5890, 40000, 2)], voices=["Go-bak, go-bak, go-bak!"]),
}
# HL10: the Fell Pony herds (one coat per herd, two meadows each: maps/floor2_herds.py PONIES), the beasts The First
# Saddle gentles (lib/spirebound/mounts.lua). Looks: the mount's own (tools/gen_mounts.py MOUNTS), so the wild herd
# wears what the mount wears: our approved Dun (FB3, 2026-12-23); the Grulla and the Red Dun keep Tibia's horses until
# they are drawn (HL10), and change here the day their look is installed there.
import gen_mounts as _gm  # noqa: E402
_MOUNT_LOOK = {m_["name"]: m_["look"] for m_ in _gm.MOUNTS}
for _name, _look in ((n_, _MOUNT_LOOK[n_]) for n_ in ("Dun Fell Pony", "Grulla Fell Pony", "Red Dun Fell Pony")):
    HERDS[_name] = dict(desc="a " + _name.lower(), look=(_look, 0, 0, 0, 0, 0), corpse=4016, hp=160, xp=10, speed=200,
                        loot=[(3577, 30000, 2)], voices=["Hrrmph.", "*stamps*"], tame=True)


def herd_monsters():
    """The herd animals as gen_monsters rows (Floor 2's monster files)."""
    out = {}
    for name, d in HERDS.items():
        out[name] = dict(desc=d["desc"], look=d["look"], corpse=d["corpse"], hp=d["hp"], xp=d["xp"], speed=d["speed"],
                         race="blood", hostile=False, attacks=[], armor=2, defense=3, run=0 if d.get("tame") else d["hp"], loot=list(d["loot"]),
                         dist=1, floor=FLOOR, voices=list(d["voices"]), events=[HERD_EVENT, "SpireHerdGone"])
    return out


# ---------------------------------------------------------------- materials (DESIGN.md 10: every monster drops one)
# monster -> (item id, name, plural, chance per 100,000, max count). Item ids are Tibia pictures used as placeholders,
# renamed (data/item_renames_floor2.json) until our own icons (ART_REQUESTS.md). The Outfitter of Highrest buys them.
# Price: the material's expected value per kill is MATERIAL_SHARE of the monster's own coins per kill, so a ground's
# materials add about a tenth to its coins (balance.py --check holds Floor 2 between MATERIAL_SHARE_RANGE).
MATERIAL_SHARE = 0.10
MATERIAL_SHARE_RANGE = (0.05, 0.15)
MATERIAL_ITEMS = {
    "grazer horn": (12312, "grazer horn", "grazer horns"),
    "ridge cat pelt": (10293, "ridge cat pelt", "ridge cat pelts"),
    "strider plume": (11684, "strider plume", "strider plumes"),
    "cutthroat's knife belt": (17846, "cutthroat's knife belt", "cutthroat's knife belts"),
    "blight stinger": (9651, "blight stinger", "blight stingers"),
    "herd bull hide": (10307, "herd bull hide", "herd bull hides"),
    "stonehide plate": (10452, "stonehide plate", "stonehide plates"),
    "wyrmling scale": (9665, "wyrmling scale", "wyrmling scales"),
    "hornguard's helm horn": (20055, "hornguard's helm horn", "hornguard's helm horns"),   # (15827 cannot be taken: night run 2026-12-09)
    "slinger's woven cord": (11448, "slinger's woven cord", "slinger's woven cords"),
    "brute horn": (10321, "brute horn", "brute horns"),
    "aurochs crown-horn": (19359, "aurochs crown-horn", "aurochs crown-horns"),
    "bellwether fleece": (10319, "bellwether fleece", "bellwether fleeces"),
    "sunscale shard": (11550, "sunscale shard", "sunscale shards"),
}
MATERIALS = {   # monster -> (material, chance per 100,000, max count)
    "Horned Grazer": ("grazer horn", 15000, 1), "Ridge Cat": ("ridge cat pelt", 15000, 1),
    "Dust Strider": ("strider plume", 12000, 1), "Hill Cutthroat": ("cutthroat's knife belt", 12000, 1),
    "Blight Wasp": ("blight stinger", 14000, 1), "Herd Bull": ("herd bull hide", 30000, 1),
    "Stonehide Bull": ("stonehide plate", 20000, 1), "Mesa Wyrmling": ("wyrmling scale", 30000, 2),
    "Hornguard": ("hornguard's helm horn", 15000, 1), "Hornguard Slinger": ("slinger's woven cord", 15000, 1),
    "Greymane": ("ridge cat pelt", 100000, 3), "The Hive Regent": ("blight stinger", 100000, 4),
    "Scarback": ("cutthroat's knife belt", 100000, 3),
    "Old Bellwether": ("bellwether fleece", 100000, 3), "Sunscale": ("sunscale shard", 100000, 2),
    "Horn Brute": ("brute horn", 100000, 2), "Crowned Aurochs": ("aurochs crown-horn", 100000, 3),
}
# habits (DESIGN.md 9.4) of the new ones, merged into tools/balance.py HABITS
HABITS = {"Hornguard": ("sentry", 1.4), "Hornguard Slinger": ("sentry", 1.1),
          "Highland Roe": ("pack", 0.1), "Fell Wether": ("pack", 0.1), "Heath Grouse": ("pack", 0.1),   # HL12 herds
          "Greymane": ("loner", 2.5), "The Hive Regent": ("loner", 2.5), "Scarback": ("loner", 2.5),
          "Old Bellwether": ("loner", 2.5), "Sunscale": ("loner", 2.5)}


def _round5(x):
    return max(5, int(round(x / 5.0)) * 5)


def roamer_purse(gold_target):
    return int(round(gold_target * ROAMER_PURSE_MINUTES / 60 / 10) * 10)


def material_prices(monsters):
    """material name -> the Outfitter's price, set by the first monster in MATERIALS that drops it (the ordinary
    monsters come first, so an elite's bigger handful never lowers its kind's price). A roamer's coins are its purse."""
    import balance
    out = {}
    for mname, (mat, chance, mx) in MATERIALS.items():
        m = monsters.get(mname)
        if not m or mat in out:
            continue
        coins = roamer_purse(balance.TARGETS[FLOOR]["gold"]) if mname in ROAMERS else balance.coin_value(m["loot"])
        per_kill = chance / 100000 * (mx + 1) / 2
        out[mat] = _round5(MATERIAL_SHARE * coins / per_kill)
    return out


def _row(name, d, coins, scale, hunt_damage):
    attacks = []
    for a in d["attacks"]:
        a = list(a)
        if a[0] not in ("slow", "drunk"):
            a[1] = int(a[1] * hunt_damage)
            a[2] = int(a[2] * hunt_damage)
        attacks.append(tuple(a))
    import balance
    m = dict(desc=d["desc"], look=d["look"], corpse=d["corpse"], hp=d["hp"], xp=max(1, int(round(d.get("xp_hp", d["hp"]) * d["xp_mult"] * scale))),
             speed=d["speed"], race=d["race"], attacks=attacks, armor=d["armor"], defense=d["defense"],
             loot=balance.coin_loot(coins * d["coins"]) if d.get("coins") else [], dist=d.get("dist", 1), floor=FLOOR,
             voices=d.get("voices", []))
    for k in ("light", "run", "elements", "summons", "events", "spell_chance"):
        if k in d:
            m[k] = d[k]
    return m


def extra_monsters(coins, scale, hunt_damage):
    """The garrison, elites and roamers as gen_monsters rows. coins = a Floor 2 camp monster's coins per kill;
    scale = Floor 2's experience scale; hunt_damage = HUNT_DAMAGE (hunting monsters hit at 60%: R13b)."""
    out = {}
    for name, d in GARRISON.items():
        out[name] = _row(name, d, coins, scale, hunt_damage)
    for name, d in ELITES.items():
        out[name] = _row(name, d, coins, scale, hunt_damage)
    for name, d in ROAMERS.items():
        r = dict(d, coins=0)
        out[name] = _row(name, r, coins, scale, hunt_damage)
        out[name]["events"] = ["SpireF2RoamerDeath"] + list(d.get("events", []))
    out.update(herd_monsters())                    # HL12: the herds on the open land
    return out


def apply(monsters):
    """Boss numbers and a material on every Floor 2 monster (monsters: name -> row; changed in place)."""
    for name, b in BOSSES.items():
        m = monsters[name]
        m.update(hp=b["hp"], xp=b["xp"], speed=b["speed"], armor=b["armor"], defense=b["defense"], summons=b["summons"],
                 voices=b["voices"])
        m["attacks"] = [("melee", 0, b["melee"])]          # everything else is the hand-made fight
        # first, so the herd is cleared before the shared death handler forgets the fight
        m["events"] = b["events"] + [e for e in m.get("events", []) if e not in b["events"]]
        for k in ("change_target", "elements", "look", "corpse"):
            if k in b:
                m[k] = b[k]
    for mname, (mat, chance, mx) in MATERIALS.items():
        if mname in monsters:
            iid = MATERIAL_ITEMS[mat][0]
            monsters[mname]["loot"] = [r for r in monsters[mname]["loot"] if r[0] != iid] + [(iid, chance, mx)]


def droppers():
    """material -> list of monsters that drop it (for the 'where it drops' text)."""
    out = {}
    for mname, (mat, _c, _m) in MATERIALS.items():
        out.setdefault(mat, []).append(mname)
    return out


def _label(w):
    if w in BOSSES or w == "Old Bellwether":
        return "the " + w
    if w in ELITES or w in ROAMERS:
        return w[0].lower() + w[1:] if w.startswith("The ") else w
    return w + "s"


def renames():
    out = {}
    for mat, who in droppers().items():
        iid, name, plural = MATERIAL_ITEMS[mat]
        labels = [_label(w) for w in who]
        names = labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + " and " + labels[-1]
        import economy_floor2                      # HL8: what the Quartermaster of Highrest makes from it
        made = [r["say"] for r in economy_floor2.RECIPES if any(m == mat for m, _c in r["needs"])]
        from highrest_people import QUARTERMASTER, OUTFITTER   # HL5: Highrest's people have names
        use = (f" {QUARTERMASTER} of Highrest makes {made[0]} from it; {OUTFITTER} buys it." if made
               else f" {OUTFITTER} of Highrest buys it.")
        out[str(iid)] = dict(name=name, plural=plural, description=f"Dropped on Floor 2 by {names}.{use}")
    for r in ROAMERS.values():
        iid, name, plural, desc = r["keepsake"]
        out[str(iid)] = dict(name=name, plural=plural, description=desc)
    return out


def _lua(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(_lua(x) for x in v) + " }"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {_lua(x)}" for k, x in v.items()) + " }"
    raise TypeError(v)


def write_outputs(monsters, gold_target):
    """lib/spirebound/floor2_data.lua (read by scripts/spirebound/floor2_wilds.lua) and data/item_renames_floor2.json."""
    purse = roamer_purse(gold_target)
    prices = material_prices(monsters)
    L = ["-- Generated by tools/floor2_monsters.py (through tools/gen_monsters.py): edit the tables there, not this file.",
         "SpireFloor2Data = {",
         f"\tgarrisonRespawn = {GARRISON_RESPAWN}, garrisonPosts = {_lua(GARRISON_POSTS)},",
         f"\tgarrison = {_lua(list(GARRISON))},",
         f"\teliteRespawn = {ELITE_RESPAWN},",
         "\telites = {"]
    for name, e in ELITES.items():
        L.append(f"\t\t{_lua(dict(name=name, ground=e['ground']))},")
    L += ["\t},", f"\troamerEvery = {_lua(list(ROAMER_EVERY))}, roamerStays = {ROAMER_STAYS},", "\troamers = {"]
    for name, r in ROAMERS.items():
        kid, kname, _p, _d = r["keepsake"]
        L.append("\t\t" + _lua(dict(id=r["id"], name=name, lo=r["band"][0], hi=r["band"][1], grounds=r["grounds"],
                                    purse=purse, keepsake=kid, keepsakeName=kname, title=r["title"],
                                    guards=[dict(name=n, count=c) for n, c in r.get("guards", [])])) + ",")
    L += ["\t},", "\tmaterials = {"]
    for mname, (mat, chance, mx) in MATERIALS.items():
        L.append(f"\t\t[{_lua(mname)}] = {_lua(dict(item=MATERIAL_ITEMS[mat][0], name=mat, price=prices[mat]))},")
    L += ["\t},", "}", ""]
    (ROOT / "server/data-spirebound/lib/spirebound/floor2_data.lua").write_bytes("\n".join(L).encode("utf-8"))
    (ROOT / "data/item_renames_floor2.json").write_bytes(
        (json.dumps(renames(), indent=1, ensure_ascii=False) + "\n").encode("utf-8"))


def outfitter_rows(monsters):
    """(name, item id, buy, sell) rows for the Outfitter of Highrest: it buys every Floor 2 material."""
    prices = material_prices(monsters)
    return [(mat, MATERIAL_ITEMS[mat][0], None, prices[mat]) for mat in MATERIAL_ITEMS if mat in prices]


def problems(monsters, prices=None):
    """Checks for tools/balance.py --check. monsters: every monster row (gen_monsters MONSTERS + floor_monsters())."""
    import balance
    from floors import FLOORS
    from floor2_plan import CAMPS
    out = []
    f = FLOORS[FLOOR]
    prices = prices or material_prices(monsters)
    every = list(f["camp"]) + [f["elite"], f["labyrinth"], f["apex"], f["field_boss"], f["floor_boss"]] + \
        list(GARRISON) + list(ELITES) + list(ROAMERS)
    for name in every:
        if name not in monsters:
            out.append(f"Floor 2: {name} has no monster file")
            continue
        if name not in MATERIALS:
            out.append(f"Floor 2: {name} drops no trade material")
            continue
        iid = MATERIAL_ITEMS[MATERIALS[name][0]][0]
        if not any(r[0] == iid for r in monsters[name]["loot"]):
            out.append(f"Floor 2: {name}'s material is not in its loot")
        if name not in balance.HABITS and name not in BOSSES:     # bosses stand alone in their halls: no habit
            out.append(f"Floor 2: {name} has no habit")
    # the materials of the ordinary monsters add MATERIAL_SHARE_RANGE of their coins
    coins = mats = 0.0
    for name in f["camp"]:
        m = monsters[name]
        mat, chance, mx = MATERIALS[name]
        coins += balance.coin_value(m["loot"])
        mats += chance / 100000 * (mx + 1) / 2 * prices[mat]
    share = mats / coins if coins else 0
    lo, hi = MATERIAL_SHARE_RANGE
    if not lo <= share <= hi:
        out.append(f"Floor 2: materials pay {share:.0%} of the ordinary monsters' coins (want {lo:.0%}-{hi:.0%})")
    grazer = monsters.get("Horned Grazer")
    for name in HERDS:                             # HL12: the herds stay small game
        h = monsters.get(name)
        if not h:
            out.append(f"Floor 2 herds: {name} has no monster file")
            continue
        shy = not HERDS[name].get("tame")      # HL10: the Fell Ponies let a calm player stand by them (design 5)
        if h.get("hostile", True) or h["attacks"] or (shy and h.get("run", 0) < h["hp"]):
            out.append(f"Floor 2 herds: {name} must be harmless and shy (no attacks, not hostile, runs at full health)")
        if balance.coin_value(h["loot"]):
            out.append(f"Floor 2 herds: {name} drops coins")
        if grazer and h["xp"] > HERD_XP_SHARE * grazer["xp"]:
            out.append(f"Floor 2 herds: {name} pays {h['xp']} experience, over {HERD_XP_SHARE:.0%} of a Horned Grazer's")
        if name not in balance.NOT_TASKS:
            out.append(f"Floor 2 herds: {name} must never be a hunting task (tools/balance.py NOT_TASKS)")
        if HERD_EVENT not in h.get("events", []):
            out.append(f"Floor 2 herds: {name} does not bolt with its herd (event {HERD_EVENT})")
    grounds = {c["id"]: c for c in CAMPS}
    for name, e in ELITES.items():
        if e["ground"] not in grounds:
            out.append(f"Floor 2 elite {name}: no ground {e['ground']}")
    for name, r in ROAMERS.items():
        for g in r["grounds"]:
            c = grounds.get(g)
            if not c:
                out.append(f"Floor 2 roamer {name}: no ground {g}")
            elif c["levels"][1] < r["band"][0] or c["levels"][0] > r["band"][1]:
                out.append(f"Floor 2 roamer {name} (levels {r['band']}): {g} is levels {c['levels']}")
        for gname, n in r.get("guards", []):
            if gname not in monsters:
                out.append(f"Floor 2 roamer {name}: no guard monster {gname}")
    return out
