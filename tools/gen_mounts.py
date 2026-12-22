#!/usr/bin/env python3
"""Floor 2's mounts (roadmap HL10; approved design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md, Jay
2026-12-08: "everything in approval is approved except for the outfit addons").

One table, MOUNTS, and the riding numbers. Writes:
  server/core-overrides/XML/mounts.xml          the engine's mount list (replaces Canary's Tibia mounts)
  server/data-spirebound/lib/spirebound/mounts_data.lua   the same table and numbers for the scripts
  data/item_renames_mounts.json                 the halter and the oat cake (Tibia pictures renamed until our icons)

The engine's own mount speed is 0 for every mount: the one riding speed is added by script
(scripts/spirebound/mounts.lua) only after the two-second settling, and taken away at the first blow. So no mount can
ever be faster than another (design 4), and the Trail meal's speed and the mount's never add up (the larger counts).

Looks: each mount shows a Tibia mount's picture as a placeholder on Jay's PC only, until our own art is installed
(the Fell Pony is being drawn: art/models/fell_pony*.py). Install a finished look by changing `look` here.

Usage: python tools/gen_mounts.py [--check]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _p in (ROOT / "tools", ROOT / "maps"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

# ---------------------------------------------------------------- the riding speed (design 4 and 10)
SPEED_PER_LEVEL = 1          # Canary 3.6.1: a character's base speed is its vocation's base + (level - 1) (measured
                             # on the test copy: scripts/spirebound/dev_mounts.lua "speed")
LEVELS_WORTH = 10            # riding adds the speed of about ten levels (design 4)
MOUNT_SPEED = SPEED_PER_LEVEL * LEVELS_WORTH
LEVELS_WORTH_RANGE = (5, 15) # balance.py --check: the riding speed stays a small travel speed
UNMOUNT_LOCK = 10            # seconds with no blow given or taken before you may get back on
SETTLE = 2                   # seconds of settling before the speed comes; a blow in them puts you on foot
# the Spire's labyrinths, where nobody rides (design 4): x1, y1, x2, y2, lowest z, highest z. Its boss halls are
# WorldZones "bossroom" already; roofed rooms are caught by the roof rule, these are the whole maze, roofed or not.
NO_RIDE = [
    (1210, 1012, 1253, 1042, 5, 7, "Floor 1's labyrinth (maps/layout_floor1.py: north of the Pass, three levels)"),
    (2120, 1007, 2180, 1046, 4, 7, "Floor 2's labyrinth, the Spire's foot (maps/floor2_spire.py TOWER)"),
]
BASE_SPEED = 170             # every vocation's base speed (server/core-overrides/XML/vocations.xml)

# ---------------------------------------------------------------- The First Saddle (design 5)
OFFERINGS = 3                # three calm offerings always work (no dice)
OFFER_GAP = 60               # seconds between two offerings ("about a minute apart")
OFFER_RUSH = 45              # an offering sooner than this after the last one rushes the pony: the herd bolts
CALM_RADIUS = 6              # no hostile monster this close to you when you offer
OFFER_REACH = 2              # you stand by the pony (this many tiles) to offer
NEAR_HIT = 8                 # a blow struck this close to the herd you are gentling makes it bolt
LEAD_SPOOK = 4               # a hostile monster this close to the led pony spooks it: it stops and waits
LEAD_LOST = 14               # the pony goes back to its meadow if you get this far ahead of it
DELIVER_RADIUS = 9           # the led pony counts as home within this distance of Stablehand Wyn
TITLE = "Rider of the Downs"
QUEST = "The First Saddle"
HALTER_ROPE = 1              # the ropemaker makes a halter from a coil of rope (3003) and a few coins
HALTER_ITEM = (12307, "halter", "halters",
               "A rope halter laid by Ropemaker Iwan of Highrest, for leading a gentled beast home.")
OAT_CAKE_ITEM = (12802, "oat cake", "oat cakes",   # (Tibia's sugar oat, a taming item: it can be used on a pony;
              # 11685, a cookie, could only be eaten, so no player could hold one out: night proof f2_stable 2026-12-09)

                 "A hard, sweet cake of oats and honey. Highland ponies will come to a steady hand that holds one out.")
ROPE = 3003

# ---------------------------------------------------------------- the Crowned Calf (design 6 and 10)
CALF_CHANCE = 0.10           # per Crowned Aurochs kill, one roll for the whole party
CALF_PARTY = 4               # the party size the bad-luck limit is worked out for
CALF_PITY = 80               # kills by one account without a calf: the next kill's calf is theirs
CALF_PITY_RANGE = (1.5, 3.0) # balance.py --check: the limit is this many times the kills a party member expects

# ---------------------------------------------------------------- the other Floor 2 beasts' ways (HL15, design 6)
# Each is gentled like the pony, without the lead home (design 6 says only "gentle one"): calm offerings, standing by
# it, no monster near you, not straight after a fight. Claude's calls, Jay can veto (ROADMAP HL15, PROGRESS):
#   * the yearling takes salt, gathered on the Bone Mesas (design 6) from the salt-crusted stones by the old waystation
#     of the First Climb; Wyn does not sell it (design 7 lists salt at Wyn's: left for later, so it cannot be bought
#     round the walk up the mesas);
#   * the steer takes bunches of reed cut from the swamp reed at the Hornwater's fishing spots (the lake by the jetty,
#     the bank where the herds drink, the pool under the falls), four of them, and it comes to drink only at dusk;
#   * the Chime Hart takes salt too, three times; it steps out at the last blazed fir (the secret Blazed Firs) for
#     whoever waits there and has rung the bone chime (the secret Bone Chime), and for nobody else.
# Rushing an offering only makes the beast step back (nothing is lost): unlike the pony, no herd is there to bolt.
SALT_ITEM = 33930            # Tibia's own "salt" (a use-with item: it can be held out to a beast)
REED_ITEM = 30975            # Tibia's own "bunch of reed" (a use-with item; Floor 1's Reed Snappers drop it too)
GATHER_WAIT = 20             # seconds between two gatherings by one character (one salt or one bunch each time)
GATHER_DAY = {"salt": 8, "reed": 6}   # most a character gathers in a day: enough for the yearling (5) and the hart (3),
                             # and the steer (4) with two to spare. A bunch of reed sells for 8 gold and goes into a
                             # potion recipe, so gathering must never become a farm (6 a day = 48 gold).
SALT_STONES = (1781, 1782)   # the small stones and stones of the Bone Mesa's bone field round the waystation
SALT_FROM = [("f2_waystation", 10)]
REED_PLANTS = (3688,)        # swamp reed
REED_FROM = [("f2_lake", 8), ("f2_dusk_drink", 8), ("f2_waterfall_pool", 8)]
WILD = {
    "grazer_yearling": dict(beast="Horned Grazer Yearling", item=SALT_ITEM, offers=5, gap=30, rush=20),
    "hornwater_steer": dict(beast="Hornwater Steer", item=REED_ITEM, offers=4, gap=30, rush=20),
    "chime_hart": dict(beast="Chime Hart", item=SALT_ITEM, offers=3, gap=30, rush=20),
}
YEARLING_AT = ("ground_f2_downs_se", -3, -3)   # at the edge of the Grazing Downs, in its far corner from the gate
YEARLING_BACK = 300          # seconds before another yearling stands there after one is gentled
HART_STAY = 600              # seconds the Chime Hart waits for its listener before it goes

# ---------------------------------------------------------------- the mounts
# id (the engine's mount id), key, name, look (placeholder Tibia mount picture until our art), how (saddle | calf |
# salt | reeds | secret: its own way, HL15), coat herd (Fell Ponies), rare, hint (Wyn's board, said only
# to someone who does not have it yet). Hints for the secret beast stay riddles (DESIGN 9.6: nothing points at a secret).
MOUNTS = [
    dict(id=1, key="fell_pony_dun", name="Dun Fell Pony", look=2359, how="saddle", herd=1, art="fell_pony_c",
         hint="The dun ponies graze the Downs. Gentle one with patience and oat cake: ask me about the first saddle."),
    dict(id=2, key="fell_pony_grulla", name="Grulla Fell Pony", look=437, how="saddle", herd=2, art="fell_pony_grulla",
         hint="The grulla ponies, mouse-grey with black points, keep their own meadows on the Downs. The herd you gentle decides the coat."),
    dict(id=3, key="fell_pony_red", name="Red Dun Fell Pony", look=438, how="saddle", herd=3, art="fell_pony_red",
         hint="The red duns are the shyest herd on the Downs. Come the week they're named, take your oat cake to them."),
    dict(id=4, key="grazer_yearling", name="Horned Grazer Yearling", look=673, how="salt",
         hint="A grazer yearling will take salt from a steady hand at the edge of its herd, once the grown ones have been dealt with. The old bones up on the mesas are white with salt."),
    dict(id=5, key="hornwater_steer", name="Hornwater Steer", look=1673, how="reeds",
         hint="Something big comes down to drink at the lake when the herders light their fire. It likes reeds, I'm told."),
    dict(id=6, key="chime_hart", name="Chime Hart", look=685, how="secret", rare=True,
         hint="There is a beast, they say, that only comes to someone the mountain has already heard. I have never seen it."),
    dict(id=7, key="crowned_calf", name="Crowned Calf", look=1672, how="calf", rare=True,
         hint="The Crowned Aurochs has calves. Beat it, and beat it again, and one day a calf may follow you out of its hall."),
]
PONY_HERD_MONSTER = {m["herd"]: m["name"] for m in MOUNTS if m.get("herd")}   # herd -> the herd animal's name


def prices():
    """The halter's coins and the oat cake, from Floor 2's economy (tools/economy_floor2.py)."""
    import economy_floor2
    return economy_floor2.mount_prices()


def time_saved(level=50):
    """Share of walking time saved riding at this level (step time is about inversely proportional to speed)."""
    walk = BASE_SPEED + SPEED_PER_LEVEL * (level - 1)
    return 1 - walk / (walk + MOUNT_SPEED)


def problems():
    out = []
    lw = MOUNT_SPEED / SPEED_PER_LEVEL
    if not LEVELS_WORTH_RANGE[0] <= lw <= LEVELS_WORTH_RANGE[1]:
        out.append(f"mounts: riding adds {lw:g} levels of speed (design 4: about ten)")
    ids = [m["id"] for m in MOUNTS]
    if len(set(ids)) != len(ids) or any(not 1 <= i <= 255 for i in ids):
        out.append("mounts: mount ids must be unique and 1..255")
    if len({m["name"] for m in MOUNTS}) != len(MOUNTS):
        out.append("mounts: two mounts share a name")
    for m in MOUNTS:
        if m.get("speed", MOUNT_SPEED) != MOUNT_SPEED:
            out.append(f"mounts: {m['name']} has its own speed (design 4: one speed for every mount, for ever)")
        if not m.get("hint"):
            out.append(f"mounts: {m['name']} has no hint for Wyn's board")
    # what the engine reads: every mount's own speed must be 0 (the script adds the one speed)
    xml = (ROOT / "server/core-overrides/XML/mounts.xml")
    if xml.exists() and 'speed="0"' in xml.read_text(encoding="utf-8"):
        import re
        speeds = set(re.findall(r'speed="(\d+)"', xml.read_text(encoding="utf-8")))
        if speeds != {"0"}:
            out.append(f"mounts: mounts.xml gives speeds {sorted(speeds)} (must be 0: run python tools/gen_mounts.py)")
    if len([m for m in MOUNTS if m.get("herd")]) != 3:
        out.append("mounts: the Fell Pony has three coats, one per herd (design 5)")
    if OFFER_RUSH >= OFFER_GAP or OFFERINGS != 3:
        out.append("mounts: three offerings about a minute apart, rushing only when clearly sooner (design 5)")
    expected = CALF_PARTY / CALF_CHANCE
    if not CALF_PITY_RANGE[0] <= CALF_PITY / expected <= CALF_PITY_RANGE[1]:
        out.append(f"mounts: the Crowned Calf's bad-luck limit is {CALF_PITY} kills, {CALF_PITY / expected:.1f} times the "
                   f"{expected:.0f} a party member expects (want {CALF_PITY_RANGE[0]}-{CALF_PITY_RANGE[1]})")
    for key, w in WILD.items():
        m = next((x for x in MOUNTS if x["key"] == key), None)
        if not m or m["how"] in ("open", "saddle", "calf"):
            out.append(f"mounts: {key} has a way in WILD but its mount row does not say so")
        if not (w["rush"] < w["gap"] and 3 <= w["offers"] <= 5):
            out.append(f"mounts: {key}: three to five offerings, rushing only when clearly sooner")
    if GATHER_DAY["reed"] * 8 > 100 or GATHER_DAY["salt"] < WILD["grazer_yearling"]["offers"] + WILD["chime_hart"]["offers"] \
            or GATHER_DAY["reed"] < WILD["hornwater_steer"]["offers"]:
        out.append("mounts: a day's gathering must cover the beasts' offerings and never pay more than 100 gold in reed")
    if any(m["how"] == "open" for m in MOUNTS):
        out.append("mounts: a mount has no way of being won yet (how = open)")
    p = prices()
    if not 0 < p["oat_cake"] < p["halter"]:
        out.append("mounts: an oat cake must cost less than the halter's coins")
    return out


# ---------------------------------------------------------------- writing
def _lua(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {_lua(x)}" for k, x in v.items()) + " }"
    if isinstance(v, (list, tuple)):
        return "{ " + ", ".join(_lua(x) for x in v) + " }"
    raise TypeError(v)


def mounts_xml():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         "<!-- Generated by tools/gen_mounts.py (roadmap HL10): edit the table there, not this file.",
         "     Spirebound's own mounts. Every speed is 0: the one riding speed is added by script after the settling",
         "     (scripts/spirebound/mounts.lua). clientid = a placeholder Tibia mount picture until our own art. -->",
         "<mounts>"]
    for m in MOUNTS:
        L.append(f'\t<mount id="{m["id"]}" clientid="{m["look"]}" name="{m["name"]}" speed="0" premium="no" type="quest" />')
    L.append("</mounts>")
    return "\n".join(L) + "\n"


def data_lua():
    p = prices()
    consts = dict(SPEED=MOUNT_SPEED, LEVELS_WORTH=LEVELS_WORTH, UNMOUNT_LOCK=UNMOUNT_LOCK, SETTLE=SETTLE,
                  OFFERINGS=OFFERINGS, OFFER_GAP=OFFER_GAP, OFFER_RUSH=OFFER_RUSH, CALM_RADIUS=CALM_RADIUS,
                  OFFER_REACH=OFFER_REACH, NEAR_HIT=NEAR_HIT, LEAD_SPOOK=LEAD_SPOOK, LEAD_LOST=LEAD_LOST,
                  DELIVER_RADIUS=DELIVER_RADIUS, TITLE=TITLE, QUEST=QUEST, HALTER=HALTER_ITEM[0],
                  OAT_CAKE=OAT_CAKE_ITEM[0], ROPE=ROPE, HALTER_ROPE=HALTER_ROPE, HALTER_GOLD=p["halter"],
                  OAT_CAKE_PRICE=p["oat_cake"], CALF_CHANCE=CALF_CHANCE, CALF_PITY=CALF_PITY,
                  NO_RIDE=[list(r[:6]) for r in NO_RIDE], SALT=SALT_ITEM, REED=REED_ITEM, GATHER_WAIT=GATHER_WAIT, GATHER_DAY=GATHER_DAY,
                  SALT_STONES=list(SALT_STONES), SALT_FROM=[list(x) for x in SALT_FROM], REED_PLANTS=list(REED_PLANTS),
                  REED_FROM=[list(x) for x in REED_FROM], YEARLING_AT=list(YEARLING_AT), YEARLING_BACK=YEARLING_BACK,
                  HART_STAY=HART_STAY, WILD=WILD)
    L = ["-- Generated by tools/gen_mounts.py (roadmap HL10): edit the table there, not this file.",
         "-- Floor 2's mounts and the riding numbers (design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md).",
         "SpireMountData = {"]
    for k, v in consts.items():
        L.append(f"\t{k} = {_lua(v)},")
    L.append("\tMOUNTS = {")
    for m in MOUNTS:
        row = {k: m[k] for k in ("id", "key", "name", "look", "how", "hint")}
        for k in ("herd", "rare"):
            if m.get(k):
                row[k] = m[k]
        L.append(f"\t\t{_lua(row)},")
    L.append("\t},")
    L.append("}")
    return "\n".join(L) + "\n"


def renames():
    out = {}
    for iid, name, plural, desc in (HALTER_ITEM, OAT_CAKE_ITEM):
        out[str(iid)] = dict(name=name, plural=plural, description=desc)
    return out


def write():
    (ROOT / "server/core-overrides/XML/mounts.xml").write_bytes(mounts_xml().encode("utf-8"))
    (ROOT / "server/data-spirebound/lib/spirebound/mounts_data.lua").write_bytes(data_lua().encode("utf-8"))
    (ROOT / "data/item_renames_mounts.json").write_bytes((json.dumps(renames(), indent=1) + "\n").encode("utf-8"))


def main(argv):
    if "--check" not in argv:
        write()
    bad = problems()
    p = prices()
    print(f"mounts: {len(MOUNTS)} mounts, riding +{MOUNT_SPEED} speed ({LEVELS_WORTH} levels), "
          f"{time_saved():.1%} less walking time at level 50; halter {p['halter']} gold + a rope, oat cake {p['oat_cake']}")
    if bad:
        print("mounts:\n  " + "\n  ".join(bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
