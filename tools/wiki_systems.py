#!/usr/bin/env python3
"""The wiki's pages for the game's systems (gear, the Arbiter, cooking, fishing, Waycrystals, parties, tasks, daily
rewards, the Chronicle, Town Works, ground features, world events, finds, the bank, housing, crafting, bounties and
every player command). Called by tools/gen_wiki.py; see docs/design/wiki.md.

Every number is read from the game's own files (lib/spirebound/*.lua and the scripts): a number that cannot be found
stops the build (Missing), so a page can never quietly show an old value. The words around the numbers are plain
explanation. What stays off the wiki: secrets and their places, the hidden beasts' and the Arbiter's one-of-a-kind
names, pace numbers (experience and points needed per level of mastery, drop chances' limits on bad luck), and the
Arbiter's private dials and detection rules (how its roll call spots a bot, its tripwires' limits).

COVERAGE says which wiki page covers each file in lib/spirebound/, NOT_FOR_WIKI says why the rest are left out;
`python tools/gen_wiki.py --check` fails when a lib file is in neither list (so the wiki cannot fall behind).
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import lua_data as L

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "server" / "data-spirebound"
LIB = DATA / "lib" / "spirebound"
SCRIPTS = DATA / "scripts" / "spirebound"
CLIENT_JOURNAL = ROOT / "client" / "modules" / "game_spirebound" / "journal.lua"
ENV = {"math.huge": float("inf")}

# pages the Arbiter's helper writes into the live website (tools/arbiter/arbiter.py --daily); the login service
# serves them, so the wiki may link them although they are not in website/public/
LIVE_PAGES = ("days-ledger.html", "arbiter-calendar.html", "arbiter-rules.html")

# lib/spirebound file -> the wiki page that covers it
COVERAGE = {
    "adventure_data.lua": "mech-finds.html", "arbiter.lua": "mech-arbiter.html", "arbiter_arcs.lua": "mech-arbiter.html",
    "arbiter_brain.lua": "mech-arbiter.html", "arbiter_dials.lua": "mech-arbiter.html",
    "arbiter_justice.lua": "mech-arbiter.html", "arbiter_moments.lua": "mech-arbiter.html",
    "arbiter_workshop.lua": "mech-arbiter.html", "arena.lua": "mech-world-events.html", "auras.lua": "mech-finds.html",
    "beacons.lua": "mech-world-events.html", "boards.lua": "commands.html", "boost.lua": "mech-world-events.html",
    "bosses.lua": "mech-floor-unlocks.html", "bounty_war.lua": "mech-bounties.html", "cavebot.lua": "mech-cavebot.html",
    "chests.lua": "mech-finds.html", "chronicle.lua": "mech-chronicle.html", "climb.lua": "mech-gear.html",
    "cooking.lua": "mech-cooking.html", "dusk.lua": "mech-dusk.html", "dusk_data.lua": "mech-dusk.html", "crafting.lua": "mech-crafting.html", "crowd.lua": "mech-ground-features.html",
    "crystals.lua": "mech-waycrystals.html", "crystals_data.lua": "mech-waycrystals.html", "daily.lua": "mech-daily.html",
    "deathgame.lua": "mech-death.html", "depth_data.lua": "mech-cooking.html", "difficulty.lua": "mech-difficulty.html",
    "discoveries.lua": "mech-finds.html", "events.lua": "mech-world-events.html", "finds.lua": "mech-finds.html",
    "first_climb.lua": "quests.html", "fishing.lua": "mech-fishing.html", "floors.lua": "floors.html",
    "gear.lua": "mech-gear.html", "gear_data.lua": "mech-gear.html", "ground_features.lua": "mech-ground-features.html",
    "guest_houses.lua": "mech-housing.html", "house_ladder.lua": "mech-housing.html",
    "house_portals.lua": "mech-housing.html", "house_prices.lua": "mech-housing.html",
    "house_tiers.lua": "mech-housing.html", "garden.lua": "mech-housing.html", "houses.lua": "mech-housing.html", "hunting_guide.lua": "floor-1.html",
    "i18n.lua": "commands.html", "journal.lua": "commands.html", "manor.lua": "mech-housing.html",
    "moderation.lua": "commands.html", "offhand.lua": "mech-style.html", "paid_houses.lua": "mech-housing.html",
    "perks.lua": "mech-style.html", "progress.lua": "mech-parties.html", "pvp.lua": "mech-pvp.html",
    "quests.lua": "quests.html", "roamers.lua": "mech-finds.html", "rumours.lua": "mech-finds.html", "broker.lua": "mech-finds.html",
    "season.lua": "mech-chronicle.html", "stair_camp.lua": "mech-stair-camp.html", "beta.lua": "mech-stair-camp.html", "company.lua": "mech-parties.html", "teasers.lua": "mech-stair-camp.html", "season_path.lua": "mech-daily.html", "secrets.lua": "mech-finds.html",
    "siege.lua": "mech-world-events.html", "spells.lua": "spells.html", "spell_ranks.lua": "spells.html", "style.lua": "mech-style.html",
    "tasks.lua": "mech-tasks.html", "tasks_floors.lua": "mech-tasks.html",
    "townsfolk.lua": "npcs.html", "treasure_maps.lua": "mech-finds.html", "trophies.lua": "mech-finds.html",
    "upgrade_view.lua": "mech-gear.html", "vault.lua": "mech-bank.html", "wilds_data.lua": "floor-1.html",
    "works.lua": "mech-town-works.html", "works_pieces.lua": "mech-town-works.html",
}

# lib/spirebound file -> why it has no wiki page
NOT_FOR_WIKI = {
    "cleanup.lua": "server housekeeping (forgets a player's memory at logout)",
    "fold.lua": "balance plumbing: the shelved sword skills' damage folded into weapon hits and spells, nothing a player reads",
    "fold_data.lua": "the fold's numbers (written by tools/balance.py), nothing a player reads",
    "twin_fang.lua": "the Twin Fang trial is a secret on Floor 8: secrets are found, never on the wiki",
    "floor2_secrets.lua": "Floor 2's hidden places: secrets are found, never on the wiki",
    "mounts.lua": "mounts are tamed on Floor 2: Floors 2-10 have no wiki pages yet (the floor is still being built)",
    "mounts_data.lua": "mounts are tamed on Floor 2: Floors 2-10 have no wiki pages yet (the floor is still being built)",
    "name_lists.lua": "the lists of names a character may not take, nothing a player reads",
    "services.lua": "Spire Shop services: the shop is switched off until launch",
    "staff.lua": "house staff from the Spire Shop: the shop is switched off until launch",
    "client_link.lua": "the messages between the server and the client, nothing a player reads",
    "floor1_adventure.lua": "Floor 1's two hidden places: secrets are found, never on the wiki",
    "floor_content.lua": "Floors 2-10's content: those floors are sealed",
    "crafting_floor2.lua": "Floor 2's crafting: Floors 2-10 have no wiki pages yet (the floor is still being built)",
    "floor2_data.lua": "Floor 2's elites, roamers and materials: Floors 2-10 have no wiki pages yet",
    "highrest.lua": "Highrest's people and the Herd Road (Floor 2's story): Floors 2-10 have no wiki pages yet",
    "highrest_people.lua": "Highrest's people (generated): Floors 2-10 have no wiki pages yet",
    "highrest_quests.lua": "Floor 2's jobs and errands (generated): Floors 2-10 have no wiki pages yet",
    "give.lua": "how the game hands over items safely, nothing a player chooses",
    "hooks.lua": "where experience and skill bonuses are applied inside the engine",
    "i18n_es.lua": "the Spanish translation table",
    "i18n_pt.lua": "the Portuguese translation table",
    "kills.lua": "kill counting inside the server",
    "material_sources.lua": "where each material drops: already on every item's and monster's page",
    "oathroom.lua": "the Oathroom is a secret (lib/spirebound/secrets.lua): found, never on the wiki",
    "remix.lua": "how seasons move the secrets' rewards around: it would tell veterans what to expect",
    "save.lua": "when the server saves",
    "season_calendar_data.lua": "the season's dates (when each floor opens, when the wipe comes): settings the game reads, announced in game by /season calendar, not printed on the wiki",
    "scope.lua": "the owner's switches for the friends test",
    "shop.lua": "the Spire Shop is switched off until the public launch",
    "facts.lua": "the levels other texts state, read from the rules (no system of its own)",
    "signposts.lua": "one-time pointers to other systems, each of which has its own page",
    "teasers_data.lua": "generated numbers for the Stair Camp and the teasers (tools/gen_teasers.py), shown on mech-stair-camp.html",
    "test_api.lua": "test helpers",
    "world_points.lua": "map coordinates for scripts: they would give secret places away",
    "words.lua": "English grammar helpers for the game's lines (one hour, two hours; a plural name), nothing a player reads",
}


class Missing(Exception):
    """A number the wiki needs is not where it was in the game's files: fix this file, do not guess."""


_cache: dict = {}


def src(f: str) -> str:
    p = LIB / f if (LIB / f).exists() else SCRIPTS / f if (SCRIPTS / f).exists() else ROOT / f
    if p not in _cache:
        _cache[p] = p.read_text(encoding="utf-8", errors="replace")
    return _cache[p]


def val_raw(f: str, pattern: str) -> str:
    """The text captured by `pattern` (group 1) in file f, as it is written."""
    m = re.search(pattern, src(f), re.S)
    if not m:
        raise Missing(f"{f}: no match for {pattern!r}")
    return m.group(1)


def val(f: str, pattern: str):
    """The Lua value captured by `pattern` (group 1) in file f."""
    m = re.search(pattern, src(f), re.S)
    if not m:
        raise Missing(f"{f}: no match for {pattern!r}")
    try:
        return L.value_at(m.group(1), 0, ENV)
    except ValueError as ex:
        raise Missing(f"{f}: {pattern!r} gave {m.group(1)!r}") from ex


def company_rows():
    """The Company Board's group content (lib/spirebound/company.lua): name, climbers, starting level. Sizes and levels
    the board reads from other rules at run time are read here from the same rules."""
    facts = {
        "gate_party": val("climb.lua", r'key = "gate_hound"[^}]*?party = (\d+)'),
        "gate_level": val("climb.lua", r'key = "gate_hound", level = (\d+)'),
        "axe_party": val("climb.lua", r'key = "axe_lord"[^}]*?party = (\d+)'),
        "axe_level": val("climb.lua", r'key = "axe_lord", level = (\d+)'),
        "oath": val("oathroom.lua", r"O\.LEVEL = (\d+)"),
    }
    rows = []
    for m in re.finditer(r'\{ key = "(\w+)", name = "([^"]+)", need = ([^,]+), max = (\d+), level = ([^}]+?) \}', src("company.lua")):
        def num(expr):
            m2 = re.search(r"v\.(\w+)", expr)
            if m2 and m2.group(1) in facts:
                return facts[m2.group(1)]
            m3 = re.search(r"(\d+)\s*\)?\s*$", expr)
            return int(m3.group(1)) if m3 else None
        need, mx, lvl = num(m.group(3)), int(m.group(4)), num(m.group(5))
        if m.group(1) == "lost_patrol":
            lvl = val("quests.lua", r'id = "q1_2".*?minLevel = (\d+)')
        if m.group(1) == "watchtower":
            lvl = val("hunting_guide.lua", r'id = "apex_watchtower", title = "[^"]+", lo = (\d+)')
        rows.append([e(m.group(2)), f"{need} to {mx}" if need != mx else str(mx), str(lvl)])
    if not rows:
        raise Missing("company.lua: no group content found")
    return rows


def nums(f: str, pattern: str) -> tuple:
    """Every group of `pattern` in file f as numbers."""
    m = re.search(pattern, src(f), re.S)
    if not m:
        raise Missing(f"{f}: no match for {pattern!r}")
    return tuple(float(g) if "." in g else int(g) for g in m.groups())


def fortune_hall_open() -> bool:
    """The Fortune Hall's one switch (lib/spirebound/houses.lua, roadmap FB7)."""
    return bool(val("houses.lua", r"FORTUNE_HALL_ENABLED\s*=\s*(\w+)"))


def tab(f: str, marker: str):
    v = L.table_after(src(f), marker, ENV)
    if v is None:
        raise Missing(f"{f}: no table after {marker!r}")
    return v


def e(s) -> str:
    return html.escape(str(s))


def n(v) -> str:
    """A number for reading: 1,500 / 0.5 / 12."""
    if isinstance(v, float) and not v.is_integer():
        return f"{v:g}"
    return f"{int(v):,}"


def pct(v) -> str:
    return f"{round(v * 100, 1):g}%"


def mins(seconds) -> str:
    s = int(seconds)
    if s % 86400 == 0 and s >= 86400:
        return f"{s // 86400} day{'s' if s != 86400 else ''}"
    if s % 3600 == 0 and s >= 3600:
        return f"{s // 3600} hour{'s' if s != 3600 else ''}"
    if s % 60 == 0 and s >= 60:
        return f"{s // 60} minute{'s' if s != 60 else ''}"
    return f"{s} seconds"


def every(seconds) -> str:
    """'every hour', 'every 20 minutes'"""
    m = mins(seconds)
    return "every " + (m[2:] if m.startswith("1 ") else m)


def ul(items) -> str:
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items if x) + "</ul>"


class Pages:
    def __init__(self, w):
        self.w = w
        self.index = []                                  # (group, file, title) for the Mechanics page

    # names: a creature the wiki hides is never named on these pages
    def mon(self, name, hidden_word="a stronger beast"):
        if name in self.w.monsters:
            return self.w.link_monster(name)
        if self.is_hidden(name):
            return hidden_word
        return e(name)

    def mons(self, count, name, hidden_word):
        """'12 Field Rats' (a hidden kind: '12 rats')"""
        if name in self.w.monsters:
            return f"{count} " + self.w.link_monster(name).replace(f">{e(name)}<", f">{e(name)}{'s' if count != 1 else ''}<")
        return f"{count} {hidden_word}" if self.is_hidden(name) else f"{count} {e(name)}{'s' if count != 1 else ''}"

    def is_hidden(self, name) -> bool:
        w = self.w
        names = {x for k in ("monsters", "npcs", "quests", "items", "unreleased") for x, _ in w.hidden[k]} | w.secret_words()
        return name in names or name.lower() in {x.lower() for x in names}

    def npc(self, name):
        return self.w.link_npc(name) if name in self.w.npcs else ("" if self.is_hidden(name) else e(name))

    def item(self, iid, fallback=""):
        w = self.w
        if iid in w.items and w.items[iid].get("name") and w.items[iid]["name"].lower() in w.item_pages:
            return w.item_icon(iid) + w.link_item(iid)
        return w.item_icon(iid) + e(fallback or w.items.get(iid, {}).get("name") or f"item {iid}")   # (its picture even with no page)

    def ground(self, gid):
        return self.w.link_place(gid) if gid in self.w.place_by_id else e(gid.replace("_", " ").title())

    def add(self, group, fname, title, body, record, words=""):
        self.w.add(fname, title, body, "Mechanic", record, words)
        self.index.append((group, fname, title))

    # ------------------------------------------------------------------------------------------ gear and style
    def gear(self):
        w = self
        floor = tab("gear_data.lua", "SpireGearData.floor =")[1]
        max_tier = val("gear_data.lua", r"MAX_TIER\s*=\s*(\d+)")
        fam_bonus = val("gear_data.lua", r"FAM_BONUS\s*=\s*([\d.]+)")
        per_tier = val("gear_data.lua", r"SHARDS_PER_TIER\s*=\s*(\d+)")
        crit = val("gear_data.lua", r"CRIT_BONUS\s*=\s*([\d.]+)")
        tier_level = tab("gear_data.lua", "SpireGearData.TIER_LEVEL =")[1]
        cost = tab("gear_data.lua", "SpireGearData.TIER_COST =")
        tokens = tab("gear_data.lua", "SpireGearData.tokens =")[1]
        where = tab("gear_data.lua", "SpireGearData.tokenWhere =")
        names = tab("gear_data.lua", "SpireGearData.tokenNames =")
        drop_from = tab("gear_data.lua", "SpireGearData.dropFrom =")[1]
        fees = {k: val("gear_data.lua", r"%s\s*=\s*(\d+)" % k) for k in ("REFORGE_FEE", "REISSUE_FEE", "RETUNE_FEE")}
        main_level = val("gear.lua", r"SpireGear\.MAIN_LEVEL\s*=\s*(\d+)")
        temper_below = val("gear.lua", r"SpireGear\.TEMPER_BELOW\s*=\s*(\d+)")
        boss = tab("gear.lua", "SpireGear.BOSS_REWARDS =")
        own_weight = val("gear_data.lua", r"DROP_OWN_CLASS_WEIGHT\s*=\s*(\d+)")
        melee_atk = val("gear_data.lua", r"MELEE_ATTACK_PER_TIER\s*=\s*(\d+)")
        climb = [s for s in L.array(tab("climb.lua", "SpireClimb.FLOOR1 =")) if isinstance(s, dict)]
        tier_rows = []
        for t in range(1, max_tier + 1):
            c = cost[t]
            shard = names[tokens[c["grade"]]]
            tier_rows.append([str(t), f"{per_tier} {e(shard[1])} + {n(c['gold'])} gold",
                              f"level {tier_level[t]}" if t in tier_level else "none",
                              f"+{pct(floor['step'] * t)}"])
        shard_rows = [[w.item(iid, names[iid][0]), e(where.get(iid, ""))] for grade, iid in
                      sorted(tokens.items(), key=lambda kv: ["rough", "cut", "flawless"].index(kv[0]))]
        gate = boss.get("Gate Hound", {})
        body = (
            "<p>Your class weapon, the one Captain Dorrow gives you and the rare named weapons, grows with you in three ways: "
            "its <b>tier</b> (paid for at the Weaponsmith), its <b>familiarity</b> (how many monsters you have killed with it) "
            "and, once, its <b>awakening</b> (the floor boss). Ordinary shop weapons do none of this.</p>"
            f"<h2>Your first class weapon</h2><p>At <b>level {main_level}</b> Captain Dorrow gives your class its weapon. "
            f"It starts at tier 0 and already hits {pct(floor['base'])} harder than its plain shop twin.</p>"
            f"<h2>Tiers</h2><p>A weapon goes from tier 0 to tier {max_tier}. Each tier adds {pct(floor['step'])} damage "
            f"(and {melee_atk} attack on a melee weapon). Say <i>upgrade</i> "
            "to Weaponsmith Garrick with the weapon in your hand. It never fails. The higher tiers need a higher level to wield.</p>"
            + self.w.table(["Tier", "Cost", "Level to wield", "Extra damage"], tier_rows)
            + "<h2>Hearth Shards</h2><p>Tiers are paid in Hearth Shards, which monsters drop. There are three grades:</p>"
            + self.w.table(["Shard", "Where it drops"], shard_rows)
            + "<p>Bad luck has a limit: after a long dry spell the next shard of a grade is certain.</p>"
            + f"<p>The {self.mon('Gate Hound')} gives each fighter credited with its kill {gate.get('shards', '')} "
            f"{e(gate.get('grade', ''))} Hearth Shards.</p>"
            f"<h2>Familiarity</h2><p>Every monster you kill with your class weapon fills its familiarity, from 0 to 10. "
            f"Each familiarity level adds {pct(fam_bonus)} damage. Familiarity belongs to the <b>fighter</b>: a weapon "
            "that changes hands (a trade, the depot, a gift) keeps its tier, quality and awakening, but its familiarity "
            "starts again at 0 for the new owner. Weapons from before this rule are simply adopted by the next owner.</p>"
            f"<h2>Tempering</h2><p>The quest <i>Tempered in the Field</i> raises a weapon below tier {temper_below} by one tier for free.</p>"
            f"<h2>Awakening</h2><p>The first time you are credited with the {self.mon('Axe-Lord of the Stair')}'s kill, the weapon "
            f"in your hand <b>awakens</b> once: a new name and {pct(floor['awaken'])} more base damage. It stays awakened "
            "through every trade and tier.</p>"
            f"<h2>Rare named weapons</h2><p>{', '.join(self.mon(x) for x in L.array(drop_from))} can drop a rare named class "
            f"weapon. It is {own_weight} times as likely to be for your own class as for each other class. Each one has a perk "
            f"written on it, and its critical hits do {pct(crit)} more damage.</p>"
            "<h2>At the Weaponsmith</h2>"
            + ul([f"<b>Retune</b> (say <i>retune</i>, {n(fees['RETUNE_FEE'])} gold): moves the tier of your best other Floor 1 "
                  "weapon onto the one in your hand. The weapon in your hand gets that tier minus one (never less than it had), "
                  "and the other weapon goes back to tier 0.",
                  f"<b>Reforge</b> ({n(fees['REFORGE_FEE'])} gold): remakes your weapon as another weapon of your class "
                  "(for example a sword into an axe). The tier stays; familiarity starts again.",
                  f"<b>Replacement</b> ({n(fees['REISSUE_FEE'])} gold): Captain Dorrow makes a lost class weapon again.",
                  'Refine and salvage: see <a href="wiki/mech-weapon-qualities.html">weapon qualities</a>.'])
            + self.armour_html()
            + ("<h2>Your Floor 1 checklist</h2><p>The <i>Next upgrade</i> window (<code>!upgrade</code>) ticks these off:</p>"
               + ul(f"{e(s.get('text', ''))}" + (f" (level {s['level']})" if s.get("level") else "") for s in climb) if climb else "")
            + '<p>See also: <a href="wiki/mech-style.html">mastery and styles</a>.</p>')
        self.add("Your character", "mech-gear.html", "Gear: tiers, shards and familiarity", body,
                 {"tiers": max_tier, "damage_per_tier": floor["step"], "base_bonus": floor["base"], "awakening": floor["awaken"],
                  "familiarity_levels": 10, "damage_per_familiarity_level": fam_bonus, "familiarity_resets_on_new_owner": True,
                  "tier_cost": {t: {"shards": per_tier, "grade": cost[t]["grade"], "gold": cost[t]["gold"]} for t in range(1, max_tier + 1)},
                  "tier_level": dict(tier_level), "retune_gold": fees["RETUNE_FEE"], "reforge_gold": fees["REFORGE_FEE"],
                  "replacement_gold": fees["REISSUE_FEE"], "class_weapon_level": main_level},
                 "tier shard hearth familiarity awaken temper retune reforge upgrade weaponsmith")

    def armour_html(self) -> str:
        """Floor 1's armour chase (tools/floor1_rewards.py ARMOUR_LOOT, written to scripts/spirebound/reward_data.lua): which
        ordinary Tibia pieces drop and from which monsters. Hidden beasts are never named; drop chances stay off the wiki."""
        armour = tab("reward_data.lua", "SpireRewardData.armour =")
        by_piece: dict = {}
        hidden = 0
        for name, rows in armour.items():
            for r in L.array(rows):
                iid = L.array(r)[0]
                if name in self.w.monsters and not self.is_hidden(name):
                    by_piece.setdefault(iid, []).append(name)
                else:
                    by_piece.setdefault(iid, [])
                    hidden += 1
        rows = []
        for iid, names in sorted(by_piece.items(), key=lambda kv: (self.w.items.get(kv[0], {}).get("name") or "")):
            who = ", ".join(self.mon(x) for x in sorted(set(names))) or "<i>only rarer creatures</i>"
            rows.append([self.item(iid), who])
        return ("<h2>Armour on Floor 1</h2><p>Your class weapon grows with you; your armour is found. Floor 1's monsters drop "
                "ordinary armour that fits where they live: the animal grounds' leaders give fur and shell pieces, bandits and ruin "
                "guards carry helmets, legs and shields, and the labyrinth's garrison wears plate. So a set comes together over the "
                "floor, piece by piece. Trader Osric buys what you do not need. The best body piece, noble armor, comes only from "
                "elites and rarer creatures.</p>"
                + self.w.table(["Piece", "Dropped by"], rows)
                + (f"<p>Some pieces also drop from creatures this wiki does not name.</p>" if hidden else ""))

    def style(self):
        style = tab("gear_data.lua", "SpireGearData.style =")
        perks = tab("quests.lua", "PERKS = ")
        voc = {4: "Vanguard", 3: "Ranger", 1: "Arcanist", 2: "Mystic"}
        parts = []
        rec = {}
        for v in (4, 3, 1, 2):
            s = style.get(v)
            if not isinstance(s, dict):
                continue
            rows = []
            for p in L.array(s.get("paths")):
                finals = ", ".join(f"<b>{e(f.get('name'))}</b> ({e(f.get('role', ''))}: {e(f.get('gain', ''))})" for f in L.array(p.get("finals")))
                rows.append([f"<b>{e(p.get('name'))}</b>", e(p.get("role", "")), e(p.get("gain", "")), e(p.get("cost", "")), finals])
            parts.append(f"<h3>{e(s.get('name'))}</h3>" + self.w.table(["Path", "Role", "Gain", "Cost", "Final styles"], rows))
            rec[voc[v]] = [p.get("name") for p in L.array(s.get("paths"))]
        perk_rows = [[e(p.get("name")), e(p.get("text"))] for p in L.array(perks.get(1) if isinstance(perks, dict) else [])]
        body = ("<p>Every monster you kill also fills your <b>mastery</b>, which you keep for good (it is yours, not your "
                "weapon's). It has three stages of ten levels each:</p><ol>"
                "<li><b>Class mastery</b> 1-10: a little more damage at every level.</li>"
                "<li>A <b>path</b>, one of two, chosen at the Registrar, then levels 1-10 in it.</li>"
                "<li>A <b>final style</b>, one of two for your path, then levels 1-10 in it.</li></ol>"
                "<p>Points keep counting while a choice waits. <code>!style</code> shows where you are and your next choice. "
                "Some spells unlock at mastery 10 of a stage (see the spell pages).</p>"
                "<h2>Paths and styles</h2>" + "".join(parts)
                + "<h2>Off-hand blades</h2><p>A Reaver may hold a second blade in the shield hand instead of a shield: it gives up "
                "the shield's defence for extra hits. For anyone else an off-hand blade is just something held.</p>"
                + "<h2>Floor perks</h2><p>After a floor's story (on Floor 1, the last chapter of The First Climb) you choose one "
                "perk for that floor, for good:</p>" + self.w.table(["Perk", "What it does"], perk_rows))
        self.add("Your character", "mech-style.html", "Mastery, paths and styles", body,
                 {"paths": rec, "floor1_perks": [p.get("name") for p in L.array(perks.get(1))]}, "mastery path style perk reaver offhand")

    # ------------------------------------------------------------------------------------------ the Arbiter
    def arbiter(self):
        fav = tab("arbiter_dials.lua", "A.FAVOUR =")
        moods = [m for m in L.array(tab("arbiter_dials.lua", "A.MOODS =")) if isinstance(m, dict)]
        arc = tab("arbiter_arcs.lua", "A.ARC =")
        arcs = tab("arbiter_arcs.lua", "A.ARCS =")
        standing = tab("arbiter_justice.lua", "A.STANDING =")
        justice = tab("arbiter_justice.lua", "A.JUSTICE =")
        roll = tab("arbiter_justice.lua", "A.ROLLCALL =")
        moment = tab("arbiter_moments.lua", "A.MOMENT =")
        moments = tab("arbiter_moments.lua", "A.MOMENTS =")
        shop = tab("arbiter_workshop.lua", "A.WORKSHOP =")
        traits = tab("arbiter_workshop.lua", "A.TRAITS =")
        order = L.array(tab("arbiter_workshop.lua", "A.TRAIT_ORDER ="))
        prot_base = val("arbiter.lua", r"PROTECT_BASE\s*=\s*(\d+)")
        prot_share = val("arbiter.lua", r"PROTECT_SHARE\s*=\s*([\d.]+)")
        opt_out = val("arbiter.lua", r"OPT_OUT_LEVEL\s*=\s*(\d+)")
        petitions = val("arbiter_mind.lua", r"A\.PETITION\s*=\s*\{\s*perDay\s*=\s*(\d+)")
        cb_xp = val("cavebot.lua", r"XP\s*=\s*([\d.]+)")
        cb_loot = val("cavebot.lua", r"LOOT\s*=\s*([\d.]+)")
        lo = 0
        mood_rows = []
        for m in moods:
            hi = m["below"]
            mood_rows.append([f"<b>{e(m['word'])}</b>", f"{lo} to {int(hi) - 1}" if hi != float("inf") and isinstance(hi, (int, float)) else f"{lo} and up"])
            lo = hi if isinstance(hi, (int, float)) and hi != float("inf") else lo
        st = arc["stages"]
        titles = [t for t in L.array(standing.get("titles")) if isinstance(t, dict) and t.get("title")]
        trait_rows = [[e(traits[k]["title"]), e(traits[k]["text"])] for k in order if k in traits]
        moment_names = [moments[k]["title"] for k in moments if isinstance(moments.get(k), dict)]
        body = (
            "<p>The <b>Arbiter</b> is the tower's game master: it watches the Spire and runs its events. It is held to rules "
            "written in the game's code: it can never change monster strength, drop tables, prices or experience rates, never "
            'bans anyone, and never reads chat. Its published rules: <a href="arbiter-rules.html">the Arbiter\'s rules</a> '
            '(and the game\'s own <a href="rules.html">rules</a>).</p>'
            "<h2>The Arbiter's favour</h2>"
            f"<p>A hunting ground nobody visits gains the Arbiter's favour: <b>+{fav['grow']}% experience and loot a day</b>, "
            f"up to <b>+{fav['max']}%</b>, until climbers come back. Every minute a player hunts there uses up {fav['drain']:g}% of it. "
            "So a quiet ground is worth a detour.</p>"
            "<h2>The Spire's mood and story arcs</h2>"
            "<p>Now and then something stirs on a floor: a <b>story arc</b>. Each has a threat from 0 to 100 that rises by "
            f"{arc['growPerHour']} an hour while nobody answers it, and falls as climbers do: each kill in the arc's ground takes "
            f"{arc['killAnswer']} off, each of its elite monsters {arc['eliteAnswer']}, a lit Beacon fire {arc['beaconAnswer']} "
            f"and a collected bounty {arc['bountyAnswer']}.</p>"
            + ul([f"<b>Omens</b> from {st[0]}: the Arbiter's lines warn that something is wrong.",
                  f"<b>Stirring</b> from {st[1]}: a frenzy in the arc's ground.",
                  f"<b>Incursion</b> from {st[2]}: elite packs walk its paths.",
                  f"<b>Breakout</b> from {st[3]}: the threat marches on Hearthgate, as strong as the defenders who meet it. "
                  "Hold the road and it is over.",
                  f"<b>The scar</b>: only if the defence fails, and only with the server owner's yes. Part of the ground changes "
                  f"for up to {arc['scarDays']} days, until {n(arc['scarKills'])} of its monsters fall. Nobody loses a house or items to it."])
            + f"<p>The arcs on Floor 1: {', '.join(e(a['title']) for a in arcs.values() if isinstance(a, dict))}. "
            f"One arc at a time per floor, at least a day apart. The mood is one word for the threat:</p>"
            + self.w.table(["Mood", "Threat"], mood_rows)
            + "<h2>Standing and justice</h2>"
            "<p>Every climber has a <b>standing</b> with the Arbiter, which anyone can see (on <code>!ledger</code> and when "
            "they look at you). It is titles and a warmer or colder tone only, never power in a fight.</p>"
            + self.w.table(["What you did", "Standing"], [
                ["Helped a newer climber", f"+{standing['helped']}"], ["Defended the gate", f"+{standing['defended']}"],
                ["Hunted a declared predator", f"+{standing['hunted']}"], ["Reported a breach (an exploit) with !petition", f"+{standing['breach']}"],
                ["Preyed on a new player", str(standing["preyed"])], ["Deserted an arena event", str(standing["deserted"])]])
            + "<p>Titles: " + ", ".join(self.standing_title(t, standing) for t in titles) + ".</p>"
            "<p><b>The justice ladder</b> answers players who prey on new climbers:</p><ol>"
            f"<li>A new player killed a second time by others in a day is <b>warded</b>: shielded from other players for {mins(justice['wardSeconds'])}.</li>"
            f"<li>First offence: a warning naming the guild, and a bounty on its predators paid by the Arbiter ({n(justice['bountyPerLevel'])} gold "
            f"a level, at most {n(justice['bountyMax'])}).</li>"
            f"<li>Again within {mins(justice['again'])}: a <b>Hunt</b>. The predators glow for {justice['huntMinutes']} minutes; killing one pays "
            f"{n(justice['huntPay'])} gold and gives no skull.</li>"
            + (f"<li>A third time: a warden of the Spire hunts the guild's members for {justice['wardenMinutes']} minutes.</li></ol>"
               if self.is_hidden("Warden-Mage") else    # (the Warden-Mage lives on a floor not yet open: never named early)
               f"<li>A third time: the Warden-Mage hunts the guild's members for {justice['wardenMinutes']} minutes.</li></ol>")
            + "<p>Every step is written down with its evidence, and the server owner can cancel it.</p>"
            "<h2>New-player protection</h2>"
            f"<p>Below <b>level {prot_base}</b> nobody can attack you and you cannot attack anyone. The line grows as more floors open "
            f"(a quarter, {pct(prot_share)}, of the highest open floor's top level, never below {prot_base}). "
            f"From level {opt_out} you may give it up: say <code>!pvp fight</code> (and <code>!pvp safe</code> to be protected again). "
            '<code>!pvp</code> alone tells you where you stand. More in <a href="wiki/mech-pvp.html">PvP</a>.</p>'
            "<h2>The roll call</h2>"
            f"<p>A climber who hunts like a hidden bot may meet a harmless glowing wisp beside them. Touch it within {roll['answer']} seconds. "
            f"Miss it {roll['misses']} times in a day and you hunt with the cavebot's cut ({round(cb_xp * 100)}% experience, "
            f"{round(cb_loot * 100)}% loot) for the rest of it. Nobody is banned by it.</p>"
            "<h2>Moments</h2>"
            "<p>The Arbiter notices what each climber does and now and then marks it: a long hunt, a milestone kill, a hard lesson, "
            f"a return after a long time away, a rival, and more ({len(moment_names)} kinds). Everyone gets their turn: whoever has "
            f"waited longest goes first, at most {moment['perDay']} a day each, none while the cavebot is on, and none is ever worth "
            "more than ordinary hunting. The rarest is being <b>Noticed</b>: something unusual comes for you.</p>"
            "<h2>One-of-a-kind monsters and their trophies</h2>"
            f"<p>Rarely, a lone hunter meets a <b>one-of-a-kind</b> monster: an ordinary kind from a ground a little above them, "
            f"with {shop['healthTimes']} times its health, a red skull and a glow, and a name of its own that is never used again. "
            f"It leaves after {mins(shop['leaves'])}. It drops its kind's loot plus one more roll, and a <b>trophy</b> engraved with "
            "its name, the date and its killer. It has one or two of these traits:</p>"
            + self.w.table(["Trait", "What it does"], trait_rows)
            + "<h2>The Arbiter's bounties</h2>"
            f"<p>Short tasks aimed at under-hunted grounds and the current arc: each runs for {shop['bountyHours']} hours, one at a time, "
            f"a new one at most every {shop['bountyEvery'] // 3600} hours. They pay like the hunting tasks for the same monster.</p>"
            "<h2>What you can say to it</h2>"
            + ul(["<code>!ledger</code>: what the Arbiter has recorded about you: your standing, your moments and your play style.",
                  f"<code>!petition &lt;one sentence&gt;</code>: a bug, a wish, a complaint, or <i>breach: ...</i> for an exploit you "
                  f"found instead of using it. {petitions} a day; it answers \"Recorded.\" and reads them every week."])
            + "<h2>The Day's Ledger and the calendar</h2>"
            '<p>Once a day the Arbiter writes <a href="days-ledger.html">the Day\'s Ledger</a>, a few lines on what happened in the '
            "Spire, shown when you log in, and <a href=\"arbiter-calendar.html\">the week ahead</a>: the weekend bonus, the "
            "Fishing Derby and the boosted creature, fixed in advance so you can plan.</p>")
        self.add("The Spire", "mech-arbiter.html", "The Arbiter", body,
                 {"favour": {"per_day_percent": fav["grow"], "max_percent": fav["max"], "drain_per_player_minute_percent": fav["drain"]},
                  "moods": [m["word"] for m in moods], "arc_stages": list(st), "standing": {k: v for k, v in standing.items() if k != "titles"},
                  "standing_titles": [t["title"] for t in titles], "protected_below_level": prot_base, "opt_out_from_level": opt_out,
                  "petitions_per_day": petitions, "moments_per_day": moment["perDay"], "traits": [traits[k]["title"] for k in order if k in traits]},
                 "arbiter favour mood arc standing justice ledger petition moment one-of-a-kind trophy bounty roll call")

    @staticmethod
    def standing_title(t, standing):
        at = t.get("at")
        if isinstance(at, (int, float)) and at != float("-inf"):
            return f"<b>{e(t['title'])}</b> at {at:+d}" if at < 0 else f"<b>{e(t['title'])}</b> from {at}"
        rows = [x.get("at") for x in L.array(standing.get("titles")) if isinstance(x.get("at"), (int, float)) and x.get("at") != float("-inf")]
        return f"<b>{e(t['title'])}</b> below {min(rows)}" if rows else f"<b>{e(t['title'])}</b> at the bottom"

    # ------------------------------------------------------------------------------------------ crafts
    def cooking(self):
        c = tab("depth_data.lua", "SpireDepthData.cooking =")
        fam = c["families"]
        ing = c["ingredients"]
        qual = [q for q in L.array(c["quality"]) if isinstance(q, dict)]
        titles = [t for t in L.array(c["titles"]) if isinstance(t, list)]
        dishes = [d for d in L.array(c["dishes"]) if isinstance(d, dict)]
        rows = []
        for d in dishes:
            f = fam.get(d["family"], {})
            boost = f"{f.get('name', '')}: {f.get('text', '')} (+{n(L.array(f.get('per'))[d['tier'] - 1])}%)"
            recipe = " + ".join(e(ing.get(i, {}).get("name", "?")) for i in L.array(d["recipe"]))
            if len(L.array(d["recipe"])) > 1:
                recipe = "<i>found by trying ingredients together</i>"
            rows.append([self.item(d["item"], d["name"]), str(d["level"]), recipe, e(boost)])
        ing_rows = [[e(v["name"]), e(v["from"])] for v in ing.values() if isinstance(v, dict)]
        tier_rows = [[str(t), str(lv)] for t, lv in sorted(c["tierLevel"].items())]
        body = ("<p><b>Cooking</b> is a skill from 0 to " + str(c["max"]) + ", saved on your character. Use any fire (a camp fire, "
                "the Hearth, an oven, a fireplace) to open the cooking window: your ingredients go from your backpack into the dish, "
                "never onto the ground. <code>!cooking</code> shows your skill and your Cookbook.</p>"
                f"<h2>Meals</h2><p>Eating a dish gives its family's boost for <b>{c['mealMinutes']} minutes</b> of play. One meal at a time; "
                f"death ends it. A <b>feast</b> feeds your party ({c['feastServings']} servings) for {c['feastMealMinutes']} minutes.</p>"
                "<p>A cook far above a dish makes it better: " + ", ".join(f"<b>{e(q['name'])}</b> ({q['above']} levels above the dish's tier: "
                                                                       f"+{round((q['mult'] - 1) * 100)}%)" for q in qual) + ".</p>"
                "<p>New recipes are found by trying ingredients together; once found they stay in your Cookbook.</p>"
                "<h2>Dishes</h2>" + self.w.table(["Dish", "Cooking level", "Ingredients", "Boost"], rows)
                + "<h2>Ingredients</h2>" + self.w.table(["Ingredient", "Where from"], ing_rows)
                + "<h2>Dish tiers</h2>" + self.w.table(["Tier", "Cooking level"], tier_rows)
                + "<h2>Titles</h2><p>" + ", ".join(f"<b>{e(t[1])}</b>" + (f" at Cooking {t[0]}" if t[0] else " (cook every dish)")
                                                   for t in titles if len(t) > 1) + ".</p>")
        self.add("Crafts and skills", "mech-cooking.html", "Cooking", body,
                 {"max_level": c["max"], "meal_minutes": c["mealMinutes"], "dishes": [d["name"] for d in dishes]},
                 "cooking food dish meal feast recipe cookbook")

    def fishing(self):
        f = tab("fishing.lua", "SpireFishing = ")
        catch = [x for x in L.array(tab("fishing.lua", "SpireFishing.tables =").get(1)) if isinstance(x, dict)]
        total = sum(x["weight"] for x in catch)
        lo, hi = nums("fishing.lua", r"math\.min\((\d+),\s*math\.max\((\d+),")[::-1]
        rows = []
        for x in catch:
            kind = "legendary" if x.get("legendary") else "treasure" if x.get("treasure") else "junk" if x.get("junk") else "fish"
            kg = f"{x['kg'][0]:g}-{x['kg'][1]:g} kg" if isinstance(x.get("kg"), list) else ""
            rows.append([f"<b>{e(x['name'])}</b>", kind + (" (night only)" if x.get("night") else ""), self.item(x["item"]),
                         kg, f"{x['weight'] / total * 100:.1f}%".replace(".0%", "%")])
        titles = [t for t in L.array(f.get("TITLES")) if isinstance(t, list)]
        body = ("<p>Use a fishing rod on water to cast (a worm is used when something bites). A few seconds later a fish may "
                f"bite: use the rod again within <b>{f['BITE_WINDOW']} seconds</b> to land it. Fishing left alone catches nothing. "
                f"Your fishing skill raises the chance of a bite, from {lo}% up to {hi}%.</p>"
                "<p>The share of rare catches is raised during a Fishing Frenzy world event and on the double fishing weekend "
                '(see <a href="wiki/mech-world-events.html">world events</a>). Fish are cooking ingredients '
                '(see <a href="wiki/mech-cooking.html">cooking</a>), and the Journal keeps your fishing log.</p>'
                "<h2>What bites on Floor 1</h2>" + self.w.table(["Catch", "Kind", "You get", "Weight", "Share of catches"], rows)
                + "<p>Night is 20:00 to 05:00 server time.</p>"
                + "<h2>Titles</h2><p>" + ", ".join(f"<b>{e(t[1])}</b> for {t[0]} kinds of fish caught" for t in titles if len(t) > 1) + ".</p>")
        self.add("Crafts and skills", "mech-fishing.html", "Fishing", body,
                 {"bite_window_seconds": f["BITE_WINDOW"], "catches": [{"name": x["name"], "weight": x["weight"]} for x in catch]},
                 "fishing fish rod worm angler")

    def crafting(self):
        recs = [r for r in L.array(tab("crafting.lua", "SpireCraft.recipes =")) if isinstance(r, dict)]
        rows = []
        for r in recs:
            needs = ", ".join(f"{x[1]} {self.item(x[0])}" for x in L.array(r.get("needs")) if isinstance(x, list))
            what = f"{r['count']} {e(r['name'])}" if r["count"] > 1 else e(r["name"]) + (" (outfit addon)" if r.get("addon") else "")
            rows.append([self.npc(r["npc"]), what, needs, f"{n(r['gold'])} gold"])
        body = ("<p>Crafters turn monster materials and a fee into things no shop sells, or supplies cheaper than the shop's. "
                "NPCs pay little for materials, so hunters sell them to each other. Talk to the crafter and say <i>craft</i>.</p>"
                + self.w.table(["Crafter", "Makes", "Materials", "Fee"], rows))
        self.add("Crafts and skills", "mech-crafting.html", "Crafting orders", body,
                 {"recipes": [{"npc": r["npc"], "makes": r["name"], "count": r["count"], "fee": r["gold"]} for r in recs]},
                 "craft crafting materials fletcher alchemist tailor")

    # ------------------------------------------------------------------------------------------ getting around and together
    def waycrystals(self):
        d = tab("crystals_data.lua", "SpireCrystalData = ")
        f1 = next((v for v in d["byItem"].values() if isinstance(v, dict) and v.get("floor") == 1), None)
        f1_id = next((k for k, v in d["byItem"].items() if v is f1), None)
        grounds = [g for g in L.array(d["grounds"].get(1)) if isinstance(g, dict)]
        refusals = re.findall(r'return "([^"]+)"', src("crystals.lua").split("function SpireCrystals.refusal", 1)[1].split("\nend", 1)[0])
        rows = [[self.ground(g["id"]), f"{g['lo']}-{g['hi']}"] for g in grounds]
        body = (f"<p>A <b>Waycrystal</b> takes you to your floor's town or to a hunting ground in a few seconds. "
                f"Floor 1's is the {self.item(f1_id, f1['name'])}, {n(f1['price'])} gold. Use it, choose where to go, and hold still "
                f"for {d['CAST_SECONDS']} seconds. It is used up when it takes you.</p>"
                f"<p>Every ground whose level band you have reached is on its list (and the town always is). After a fight you "
                f"must wait {d['FIGHT_LOCK']} seconds. It refuses when:</p>" + ul(e(r) for r in refusals)
                + "<h2>Floor 1's destinations</h2>" + self.w.table(["Hunting ground", "Shown from level"], rows))
        self.add("Getting around", "mech-waycrystals.html", "Waycrystals", body,
                 {"price": f1["price"], "cast_seconds": d["CAST_SECONDS"], "fight_lock_seconds": d["FIGHT_LOCK"],
                  "destinations": [g["title"] for g in grounds]}, "waycrystal teleport travel crystal")

    def parties(self):
        rng = val("progress.lua", r"PARTY_RANGE\s*=\s*(\d+)")
        entry_hours = val("company.lua", r"ENTRY_TIME\s*=\s*(\d+)\s*\*\s*3600")
        list_gap = val("company.lua", r"LIST_GAP\s*=\s*(\d+)")
        team = None
        comp = (SCRIPTS / "companions.lua").read_text(encoding="utf-8")
        m = re.search(r"SC\.FALL_WAIT, SC\.FALL_LONG, SC\.FALL_LIMIT, SC\.FALL_WINDOW = (\d+), (\d+), (\d+), (\d+)", comp)
        b = re.search(r"SC\.BOSS_RANGE = (\d+)", comp)
        if not m or not b:
            raise Missing("companions.lua: the fallen companion's wait or the boss range was not found")
        fall_wait, fall_long, fall_limit, fall_window = (int(x) for x in m.groups())
        hl = re.search(r"SC\.HIRE_LIFE = (\d+) \* (\d+)", comp)       # Q192 (b): a hire ends a real day after it is paid
        if not hl:
            raise Missing("companions.lua: the hire's day (SC.HIRE_LIFE) moved")
        hire_life = int(hl.group(1)) * int(hl.group(2))
        lw = re.search(r"DEATH_SCREEN = (\d+)", (SCRIPTS / "party_rules.lua").read_text(encoding="utf-8"))    # KL1: the dead leader's grace
        if not lw:
            raise Missing("party_rules.lua: the death-screen wait (DEATH_SCREEN) moved")
        lead_wait = int(lw.group(1))
        boss_range = int(b.group(1))
        mratio = val("mentor.lua", r"RATIO\s*=\s*([\d.]+)")
        mpass = val("mentor.lua", r"PASS_ON\s*=\s*([\d.]+)")
        mrange = val("mentor.lua", r"RANGE\s*=\s*(\d+)")
        body = ("<p>Hunting together is how the best grounds are meant to be hunted: the group grounds and the deep caves need "
                "three or more, and some quests (and the floor boss) need a party.</p><h2>Experience</h2>"
                "<p>In a party, a kill's experience is split evenly between the members who were part of the fight and within "
                f"<b>{rng} tiles</b>, so nobody loses by helping. Each member's kills still count for their own weapon's familiarity "
                "and mastery, and for hunting tasks.</p>"
                f"<p>Experience is shared only while the party's highest level is at most {mratio:g} times its lowest.</p>"
                "<h2>Mentor mode</h2>"
                "<p>To bring a newer climber along anyway, the party leader says <code>!mentor on</code> (and "
                "<code>!mentor off</code>). Every member above "
                f"{mratio:g} times the party's lowest level is then a <b>mentor</b>: a mentor earns no experience at all while it is on, "
                f"and {pct(mpass)} of what they would have earned from a kill goes to the newer members within {mrange} tiles on the "
                "same floor, split evenly (never to a character on the mentor's own account). A party with no mentor shares as "
                "usual, and the mode ends when the leader leaves or the party breaks up.</p>"
                "<h2>Finding a group: the Company Board</h2>"
                "<p>Use the notice board at the Stair Camp, say <code>!company</code>, or press its button in the Journal. "
                "<b>List me</b> asks what you are looking for and a short note from a fixed list; <b>Join</b> puts you straight "
                "into that company's party. The Journal's quests tab and the Hearthgate notice board say who is looking.</p>"
                + self.w.table(["Looking for", "Climbers", "From level"], company_rows())
                + ul([f"An entry ends when its leader logs out, unlists, joins someone else's party, the company is full, or after "
                      f"{entry_hours} hours.",
                      f"One listing change every {list_gap} seconds. Nothing is paid for listing.",
                      "When enough climbers wait for one fight, the Arbiter tells Floor 1 climbers of a fitting level.",
                      "Captain Dorrow, Hunter Brannoch, Archivist Maren and Guildwarden Sela point to it when asked about a group.",
                      "<code>!lfg</code> is for guilds: it lists you for guild leaders at Guildwarden Sela.",
                      "The Arbiter gives standing for helping newer climbers (see the Arbiter's page)."])
                + "<h2>Hired companions</h2><p>Climbing alone or as a pair? The Company Board's <b>Hire</b> button hires a "
                "companion for an hour of your time with it, to use within a day of hiring: a <b>shieldbearer</b> (draws monsters to itself), a <b>mender</b> "
                "(heals you and your other companion) or a <b>striker</b> (melee). Up to two for a party of one or two "
                "climbers; a party of three or more can't hire. A companion is about 60% as strong as a climber of your level "
                "and an hour costs about a tenth of what an hour's hunting pays at your level. Each companion takes a share "
                "of the experience that nobody gets, so a real party always earns more. Companions wait outside town, boss "
                "rooms and halls and places where players fight; they never fight a boss, a hidden beast or a player, and "
                f"they stand idle while your cavebot runs. They step away from any boss or hidden beast within {boss_range} tiles. "
                f"A companion that falls comes back beside you after {mins(fall_wait)} with the rest of its hour (after "
                f"{mins(fall_long)} if it has fallen {fall_limit} times within {mins(fall_window)}); its hour doesn't run while it is down. "
                "Logged-out time doesn't count either; the hire ends when your hour is up, "
                f"{'a day' if hire_life == 86400 else mins(hire_life)} after you hired it (used or not), when you die, or when you say "
                "<code>!dismiss</code>.</p>"
                + "<h2>When the leader is gone</h2><p>A leader who logs out hands the lead to the member who joined the party "
                "first. The same happens when the leader dies and does not come back: a dead member gets "
                f"{mins(lead_wait)} on the death screen, then drops out of the party as if they had logged out, and the "
                "longest-standing member leads. Shared experience, joining and leaving all work again at once, and the party's "
                "kills keep counting for everyone's tasks.</p>"
                + "<h2>The floor boss's private hall</h2><p>A party leader at the top of the labyrinth can say <code>!private</code> "
                "to fight the floor boss in a hall of the party's own, after the first kill (see "
                '<a href="wiki/mech-floor-unlocks.html">floor unlocks</a>).</p>'
                "<h2>Crowded grounds</h2><p>When many players share a ground, more monsters come out (see "
                '<a href="wiki/mech-ground-features.html">ground features</a>).</p>')
        self.add("Getting around", "mech-parties.html", "Parties and group hunting", body,
                 {"share_range_tiles": rng, "split": "even between members in the fight", "company_board": [r[0] for r in company_rows()]},
                 "party group share experience lfg company board join list mentor newer climber")

    # ------------------------------------------------------------------------------------------ rewards
    def tasks(self):
        cool = val("tasks.lua", r"COOLDOWN\s*=\s*([\d *]+)")
        master = tab("tasks.lua", "MASTERS = ")[1]
        lst = [t for t in L.array(tab("tasks_floors.lua", "SpireTasks.floorList =")) if isinstance(t, dict) and t.get("floor") == 1]
        shop = re.findall(r'\{ name = "([^"]+)", points = (\d+)', src("task_shop.lua"))
        pay = [round(100 * float(x)) for x in re.findall(r"[\d.]+", re.search(r"DAILY = \{([^}]*)\}", src("tasks_floors.lua")).group(1))
               + re.findall(r"SpireTasks\.SHARE = ([\d.]+)", src("tasks_floors.lua"))]   # Jay, Q170: 100, 70, 70, then a fifth
        stage = __import__("balance").stage
        def xp_at(t, key="xp"):   # what a hand-in pays at the lowest level of its floor's band (base times your stage)
            return int(t.get(key, 0)) * stage({1: 9}.get(t["floor"], 35))
        rows = [[self.mon(t["monster"]), str(t["count"]), f"{n(t['gold'])} gold", n(xp_at(t, "killXp")), n(xp_at(t)), str(t["points"])]
                for t in lst if not self.is_hidden(t["monster"])]
        body = (f"<p>{self.npc(master)} hands out <b>hunting tasks</b>: kill a number of one monster, then come back for gold, "
                f"experience and task points. One task at a time; each task can be done again {mins(cool)} after you last took it.</p>"
                "<p><b>Daily tasks:</b> your first three hand-ins each day are daily tasks. The first pays as much experience "
                "as its kills gave you, the second and third 70% of it; every hand-in after that pays a fifth. The day starts "
                "again at the 10:00 server save. Like a kill's, the experience grows with your experience stage: the table "
                "shows it at level 9, and the taskmaster's list shows what your next hand-in pays.</p>"
                + self.w.table(["Monster", "Kills", "Pays", "Experience (first daily)", "Experience (after the dailies)", "Task points"], rows)
                + "<h2>The task point shop</h2><p>Say <code>!taskshop</code> to spend task points:</p>"
                + self.w.table(["Reward", "Points"], [[e(nm), p] for nm, p in shop]))
        self.add("Rewards", "mech-tasks.html", "Hunting tasks", body,
                 {"in_words": [
                     f"{master} gives one hunting task at a time: kill the number of monsters, then come back for gold, experience and task points.",
                     f"The first three tasks handed in each day are daily tasks: the first pays {pay[0]}% of the experience its kills gave, the second "
                     f"pays {pay[1]}% and the third {pay[2]}%, and every later one that day pays {pay[3]}%. The day starts again at the 10:00 server save.",
                     f"The same task can be taken again {cool // 3600} hours after it was last taken."],
                  "taskmaster": master, "repeat_hours": cool // 3600, "tasks": [{"monster": t["monster"], "count": t["count"], "gold": t["gold"],
                                                                                    "experience_at_level_9": xp_at(t),
                                                                                    "first_daily_experience_at_level_9": xp_at(t, "killXp"),
                                                                                    "points": t["points"]} for t in lst if not self.is_hidden(t["monster"])],
                  "shop": [{"reward": nm, "points": int(p)} for nm, p in shop]}, "task taskmaster points taskshop")

    def daily(self):
        top_day, top_gold, top_pots = nums("daily.lua", r"if day >= (\d+) then\s*return \{ gold = (\d+), potions = (\d+)")
        per_day = nums("daily.lua", r"return \{ gold = (\d+) \* day")[0]
        lucky_min = val("daily.lua", r"LUCKY_MIN_LEVEL\s*=\s*(\d+)")
        lucky_cap, lucky_per = nums("daily.lua", r"luckyGold\(level\)\s*return math\.min\((\d+),\s*(\d+) \* level")
        goals = [g for g in L.array(tab("season_path.lua", "SpirePath.GOALS =")) if isinstance(g, dict)]
        rewards = [r for r in L.array(tab("season_path.lua", "SpirePath.REWARDS =")) if isinstance(r, dict)]
        tier_pts = val("season_path.lua", r"TIER_POINTS\s*=\s*(\d+)")
        streak = [[f"Day {d}", f"{n(per_day * d)} gold"] for d in range(1, top_day)] + [[f"Day {top_day} and every day after", f"{n(top_gold)} gold and {top_pots} health potions"]]
        g_rows = [["Daily" if g["period"] == "day" else "Weekly", e(g["text"]), str(g["pts"])] for g in goals]
        r_rows = [[str(i + 1), e(r.get("name") or f'the title "{r.get("title")}"')] for i, r in enumerate(rewards)]
        body = ("<p>Small reasons to come back. None of them is power: gold, potions, decorations and titles. "
                "Everything below shows on one page: the <b>Tonight</b> page your Journal opens on (press J).</p>"
                f"<h2>The Season Path</h2><p>A free reward track for the season (<code>!path</code>). Daily and weekly goals give "
                f"points; every {tier_pts} points is a tier with a reward. It starts again each season.</p>"
                "<h3>The daily reward</h3><p>The Path's first daily goal is just coming back. Log in on days in a row "
                "(whole days, server time) and each day pays a little more; miss a day and it starts again.</p>"
                + self.w.table(["Day", "Reward"], streak)
                + self.w.table(["Goal", "What to do", "Points"], g_rows)
                + "<h3>Tier rewards</h3>" + self.w.table(["Tier", "Reward"], r_rows)
                + f"<h2>Weekend extras</h2><p>On Saturdays and Sundays only: every hour one climber online of level {lucky_min} or "
                f"more is picked at random (never the same one twice in a row) and gets {lucky_per} gold a level, at most "
                f"{n(lucky_cap)}; and every few hours the Tower Quiz asks a question about the game: the first to say "
                "<code>!answer</code> and the right word wins gold.</p>"
                + '<p>See also: <a href="wiki/mech-tasks.html">hunting tasks</a> (daily), '
                '<a href="wiki/mech-chronicle.html">the Spire Chronicle</a> (the season\'s journey) and '
                '<a href="wiki/mech-finds.html">ground chests</a> (a daily chest in every rebuilt ground).</p>')
        self.add("Rewards", "mech-daily.html", "Daily and weekly rewards", body,
                 {"streak_gold_per_day": per_day, "streak_top_day": top_day, "streak_top_reward": {"gold": top_gold, "potions": top_pots},
                  "lucky_climber": {"min_level": lucky_min, "gold_per_level": lucky_per, "max": lucky_cap, "weekends_only": True},
                  "season_path_goals": [g["text"] for g in goals], "season_path_tier_points": tier_pts},
                 "daily streak login lucky season path weekly goals tonight journal quiz weekend")

    def chronicle(self):
        ch = tab("chronicle.lua", "SpireChronicle = ")
        chapters = [c for c in L.array(ch["CHAPTERS"]) if isinstance(c, dict)]
        titles = L.array(ch["TITLES"])
        parts = []
        for i, c in enumerate(chapters, 1):
            goals = []
            for g in L.array(c.get("goals")):
                t = g.get("text", "")
                secret = any(re.search(r"\b%s\b" % re.escape(s), t, re.I) for s in self.w.secret_words())
                goals.append("<i>a goal you will see in the game</i>" if secret else e(t))
            parts.append(f"<h3>Chapter {i}: {e(c['name'])}</h3><p>{e(c.get('text', ''))}</p>" + ul(goals))
        words = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
        body = (f"<p>The <b>Spire Chronicle</b> is a {words.get(len(chapters), str(len(chapters)))}-chapter journey through each season, "
                "shared by every character on your account (<code>!chronicle</code>). Chapters 1 and 2 teach the game; 3 and 4 are "
                "Floor 1's last levels (the story's end, the bestiary and the Dusk writs); the rest ask for bosses, higher floors and the "
                "tower's hidden places.</p>"
                "<p>Finishing it gives a seal and a title that grow with every season you finish, a line on the Monument, a house "
                "trophy (the Chronicle Cup) and a mark in the Hall of Seasons. It gives no experience or power.</p>"
                + "".join(parts)
                + "<h2>Seal titles</h2>" + ul(f"{i} season{'s' if i > 1 else ''}: <b>{e(t)}</b>" for i, t in enumerate(titles, 1))
                + "<h2>Seasons</h2><p>When a season ends, every character goes into the Hall of Seasons, account-wide rewards "
                "(titles, Death Game honours and the like) are kept on the account, and characters, houses bought with gold, "
                "guilds and the floors start fresh for a new launch week.</p>")
        self.add("Rewards", "mech-chronicle.html", "The Spire Chronicle and seasons", body,
                 {"chapters": [c["name"] for c in chapters], "titles": titles}, "chronicle season seal hall of seasons")

    def works(self):
        wk = tab("depth_data.lua", "SpireDepthData.works =")
        coins = tab("works.lua", "SpireWorks.COINS =")
        projects = [p for p in L.array(wk["projects"]) if isinstance(p, dict)]
        rows = [[str(i), e(p["name"]), e(p["done"]), f"<b>{e(p['title'])}</b>"] for i, p in enumerate(projects, 1)]
        body = ("<p>The <b>Works Board</b> beside the notice board in the Hearth (Hearthgate) shows one town project at a time. "
                "Everyone gives gold toward it by dropping coins on the board"
                f" ({', '.join(self.item(k) for k in sorted(coins))}); that gold is gone for good. When the project fills, the map "
                "changes for the rest of the season, every giver goes on its plaque, the top giver gets the project's title, and the "
                "next project opens.</p>"
                f"<p>A project's size follows how many accounts played in the last week (about {n(wk['perAccountDay'])} gold per "
                f"account a day for {wk['fillDays']} days, never less than {n(wk['minSize'])}); later projects are bigger. One account "
                f"can give at most {pct(wk['dailyCap'])} of a project a day.</p>"
                + self.w.table(["Order", "Project", "What it changes", "Top giver's title"], rows))
        self.add("The Spire", "mech-town-works.html", "Town Works", body,
                 {"projects": [{"name": p["name"], "title": p["title"], "done": p["done"]} for p in projects],
                  "min_size_gold": wk["minSize"], "daily_cap_share": wk["dailyCap"]}, "works board project town gold")

    def features(self):
        feats = [f for f in L.array(tab("depth_data.lua", "SpireDepthData.features =")) if isinstance(f, dict)]
        texts = {
            "bell": lambda d: f"Ring the bell: {self.mons(d['rats'], d['monster'], 'rats')} come running for {d['seconds']} seconds. "
                              f"It can be rung again after {mins(d['cooldown'])}.",
            "lilies": lambda d: f"Night lilies open after dark; picking one wakes {self.mons(d['toads'], d['monster'], 'toads')} and brings a little luck.",
            "seedling": lambda d: f"A seedling can sprout where a sproutling falls ({pct(d['chance'])}); left {mins(d['grow'])} it grows into an elder.",
            "nests": lambda d: f"Wasp nests can be burnt out: {self.mons(d['wasps'], d['monster'], 'wasps')} and, rarely, their queen defend them. "
                               f"A burnt nest gives honeycomb and grows back after {mins(d['regrow'])}.",
            "truffles": lambda d: f"Boars root for truffles: dig where one has rooted (within {mins(d['lasts'])}) for a truffle.",
            "moles": lambda d: f"Mole tunnels lead below; they collapse {mins(d['collapse'])} after you go through.",
            "howl": lambda d: f"Howl at the Howling Stone to call a wolf pack ({d['night_extra']} more at night) that stays {mins(d['stay'])}. "
                              f"Once {every(d['cooldown'])}.",
            "tide": lambda d: f"{every(d['every']).capitalize()} the tide goes out for {mins(d['low'])}: turtle nests ({d['nests']}, "
                              f"{d['eggs']} eggs each) and a small chest ({n(d['chest_gold'])} gold) appear on the sandbars.",
            "vines": lambda d: f"{every(d['every']).capitalize()} the vine walls close part of the paths and open others. A sword, an axe or a lit torch opens one; bare hands do too, for a tenth of your health.",
            "chimes": lambda d: f"When the wind blows ({every(d['wind'])}) the chimes ring: a shard ({pct(d['shard_chance'])}) or a "
                                f"small cache ({n(d['cache_gold'])} gold) for whoever answers.",
            "poster": lambda d: f"A wanted poster goes up about {every(d['every'])}: bring down the wanted bandit for "
                                f"{n(d['bounty'])} gold.",
            "lift": lambda d: "A lift goes down into the quarry's lower workings.",
            "signal": lambda d: f"Light the signal fire and hold it for {mins(d['hold'])} against waves of {self.mons(d['wave'], d['monster'], 'rams')}: "
                                f"it then burns for {mins(d['burns'])} and the ground pays {pct(d['gold_bonus'])} more gold.",
            "berries": lambda d: f"Bramble berries can be picked (a cooking ingredient); now and then picking rouses a {self.mon(d['monster'], 'thornsnap')} ({pct(d['rouse'])}).",
            "stash": lambda d: f"Contraband stashes glint for a minute about {every(d['every'])}: open one ({n(d['gold'])} gold) "
                               f"before its {d['guards']} guards get you.",
            "ballista": lambda d: f"Man the old ballista: it hits monsters up to {d['reach']} tiles away for {d['dmg'][0]}-{d['dmg'][1]} "
                                  f"damage, {every(d['cooldown'])}.",
        }
        rows = []
        for f in feats:
            kind = next((k for k in f if k not in ("id", "name")), None)
            d = f.get(kind) if kind else None
            fn = texts.get(kind)
            if fn is None:
                raise Missing(f"depth_data.lua: ground feature kind {kind!r} has no wiki text yet (add it to tools/wiki_systems.py)")
            rows.append([self.ground(f["id"]), f"<b>{e(f['name'])}</b>", fn(d if isinstance(d, dict) else {})])
        cr = src("crowd.lua")
        packed = val("crowd.lua", r"elseif count >= (\d+) then")
        busy = [int(x) for x in re.findall(r"elseif count >= (\d+) then", cr)][-1]
        step_down = val("crowd.lua", r"STEP_DOWN\s*=\s*(\d+)")
        body = ("<p>Every Floor 1 hunting ground has <b>one thing only it has</b>, something you use, not just look at. "
                "The first time you use each one, your Discoveries page gains a row.</p>"
                + self.w.table(["Ground", "Feature", "What it does"], rows)
                + "<h2>Crowded grounds</h2><p>Each walled ground counts the players inside it. With fewer than "
                f"{busy} it is <b>quiet</b>; from {busy} it is <b>busy</b> and extra monster groups come out at some of its spots; from "
                f"{packed} it is <b>packed</b> and they come out at every spot. A ground calms down {mins(step_down)} after the crowd leaves.</p>")
        self.add("The Spire", "mech-ground-features.html", "Ground features", body,
                 {"features": [{"ground": f["id"], "name": f["name"]} for f in feats], "crowd": {"busy_from": busy, "packed_from": packed}},
                 "feature ground bell tide howl nest truffle ballista crowd")

    def events(self):
        ev = tab("events.lua", "SpireEvents = ")
        kinds = [k for k in L.array(ev["KINDS"]) if isinstance(k, dict)]
        weekend = [k for k in L.array(ev["WEEKEND"]) if isinstance(k, dict)]
        bc = tab("beacons.lua", "SpireBeacons = ") if "SpireBeacons = " in src("beacons.lua") else None
        boost_xp = val("boost.lua", r"XP\s*=\s*([\d.]+)")
        cands = L.array(tab("boost.lua", "candidates ="))
        rows = [[f"<b>{e(k['name'])}</b>", f"{k['minutes']} minutes", e(re.sub(r"%d", "N", k["text"]).replace("%%", "%"))] for k in kinds]
        body = (f"<h2>World events</h2><p>{every(ev['INTERVAL']).capitalize()} the tower stirs on one open floor, announced "
                f"{mins(ev['WARNING'])} ahead. The Arbiter also runs its own events (see <a href=\"wiki/mech-arbiter.html\">the Arbiter</a>).</p>"
                + self.w.table(["Event", "Lasts", "What happens"], rows)
                + "<h2>Weekend bonuses</h2><p>Every Saturday and Sunday one bonus runs all day; it changes each week, in this order:</p>"
                + ul(f"<b>{e(k['name'])}</b>" for k in weekend)
                + f"<h2>The boosted creature</h2><p>Each day (from the 10:00 server save) one hunting-ground monster gives "
                f"+{round((boost_xp - 1) * 100)}% experience and a second loot roll. It is picked from: "
                + ", ".join(self.mon(x) for x in cands) + ".</p>")
        if bc:
            body += (f"<h2>Floor Beacons</h2><p>Each open floor's town has a Beacon of {bc['SLOTS']} fire bowls. Hand in a "
                     f"{self.item(bc['EMBER'], 'Beacon Ember')} to light one bowl for {mins(bc['DURATION'])}: every lit bowl gives "
                     f"everyone hunting on that floor +{pct(bc['XP_PER_SLOT'])} experience and +{pct(bc['LOOT_PER_SLOT'])} loot. With "
                     f"all {bc['SLOTS']} lit, the floor's apex spawn refills faster. One guild may hold at most {bc['GUILD_CAP']} bowls on a "
                     f"floor. Embers drop from field bosses ({bc['FIELD_BOSS_EMBERS']}), elites ({pct(bc['ELITE_CHANCE'])}) and the apex "
                     f"monster ({pct(bc['APEX_CHANCE'])}). <code>!beacon</code> shows the fires.</p>")
        ar = re.search(r"Kinds: (.*?)\n", src("arena.lua"))
        body += ("<h2>The Arena</h2><p>Equal-footing arena events (<code>!arena join</code>): everyone fights with the same health "
                 "and mana and every hit or heal is a fixed amount, so level and gear do not matter."
                 + (f" Kinds: {e(ar.group(1).replace('--', '').strip())}" if ar else "") + "</p>")
        # J9: two ten-minute events between the world events (scripts/spirebound/mini_events.lua)
        sn = {k: val("mini_events.lua", r"S\.%s\s*=\s*([\d.]+)" % k) for k in ("MINUTES", "COOLDOWN", "RANGE", "HIT", "SAME_TARGET", "MIN_ONLINE")}
        share = [float(x) for x in re.findall(r"[\d.]+", val_raw("mini_events.lua", r"S\.SHARE\s*=\s*\{([^}]*)\}"))]
        cap, per = (int(x) for x in re.search(r"math\.min\((\d+),\s*(\d+)\s*\*\s*math\.max\(1, level\)\)", src("mini_events.lua")).groups())
        qk = re.search(r"SpireArena\.QUICK = \{ SIGNUP = (\d+) \* 60, MAX_TIME = (\d+) \* 60, MIN_LEVEL = (\d+) \}", src("arena.lua"))
        if not qk:
            raise Missing("arena.lua: the Quick Last Man Standing's numbers moved")
        q_sign, q_time, q_level = (int(x) for x in qk.groups())
        words = {1.0: "all of it", 0.5: "half", 0.25: "a quarter"}
        places = ", ".join(f"the {('best', 'second', 'third')[i]} {words.get(f, pct(f))}" for i, f in enumerate(share[:3]))
        scope = src("scope.lua")
        arena_off = bool(re.search(r"FRIENDS_TEST\s*=\s*true", scope) and re.search(r"OFF\s*=\s*\{[^}]*\barena\s*=\s*true", scope))
        body += (f"<h2>Small events between them</h2><p>Halfway between two world events there is a ten-minute event when at "
                 f"least {sn['MIN_ONLINE']} climbers are online:</p>"
                 + ul([f"<b>Snowball Fight</b> (in the towns, {sn['MINUTES']} minutes): say <code>!snowball</code> in a town to "
                       f"join, then <code>!snowball</code> again to throw at the nearest other thrower within {sn['RANGE']} tiles that "
                       f"you can see. One throw every {sn['COOLDOWN']} seconds; {pct(sn['HIT'])} of them hit, and a hit is a point "
                       f"(the same target counts again only after {sn['SAME_TARGET']} seconds). No damage, nothing lost. The three "
                       f"best throwers win gold: {n(per)} gold for each of their levels, at most {n(cap)}; {places}.",
                       f"<b>Quick Last Man Standing</b> (in the Arena): the Arena's equal-footing fight with a "
                       f"{q_sign}-minute sign-up (<code>!arena join</code>), at most {q_time} minutes of fighting, from level "
                       f"{q_level}. The winner gets gold as the Snowball Fight's best thrower does; the Arena Victor title and the "
                       "statue stay with the evening events. It runs only when enough fighters are online and the Arena is free; "
                       "otherwise that slot is a Snowball Fight too."
                       + (" The Arena is closed for the test season, so for now every slot is a Snowball Fight." if arena_off else "")]))
        sg = re.search(r"guild scores a point every (\d+) seconds.*?After (\d+) minutes.*?\+(\d+)% XP and loot", src("siege.lua"), re.S)
        if not sg:
            raise Missing("siege.lua: the siege's numbers moved")
        body += (f"<h2>The Spire Siege</h2><p>A weekly guild battle for the keep (<code>!siege join</code>), on equal footing like "
                 f"the Arena. A guild scores a point every {sg.group(1)} seconds while only its members stand in the throne room; after "
                 f"{sg.group(2)} minutes the guild with the most points holds the keep for a week: +{sg.group(3)}% experience and loot "
                 "for its members and the \"Keeper of the Spire\" banner title for its leader.</p>")
        self.add("The Spire", "mech-world-events.html", "World events, Beacons and the Arena", body,
                 {"interval_hours": ev["INTERVAL"] // 3600, "events": [k["name"] for k in kinds], "weekend": [k["name"] for k in weekend],
                  "boosted_creature_xp_percent": round((boost_xp - 1) * 100)},
                 "event frenzy incursion weekend double beacon ember boosted arena siege snowball snow fight last man standing quick")

    def finds(self):
        ad = tab("adventure_data.lua", "SpireAdventureData = ")
        roamers = [r for r in L.array(ad["roamers"]) if isinstance(r, dict)]
        digs = ad["digs"]
        chest_first = nums("chests.lua", r"\{ gold = (\d+) \* mid")[0]
        chest_daily = nums("chests.lua", r"return \{ gold = (\d+) \* math\.floor")[0]
        chest_every = val("chests.lua", r"SpireChests\.DAILY\s*=\s*([\d *]+)")
        rum = val("rumours.lua", r"SpireRumours\.COOLDOWN\s*=\s*([\d *]+)")
        talkers = list(tab("rumours.lua", "SpireRumours.TALKERS =").keys())
        tm = re.search(r'A "Tattered map" drops from (.*?) \((\d+)%\) and Bandit\s*-- Captains \((\d+)%\)', src("treasure_maps.lua"))
        if not tm:
            raise Missing("treasure_maps.lua: the map's drop line moved")
        spots = sum(d["spots"] for d in digs.values() if isinstance(d, dict))
        roam_rows = [[f"{r['lo']}-{r['hi']}", ", ".join(self.ground(g) for g in L.array(r["grounds"])), f"about {n(r['purse'])} gold",
                      f"<b>{e(r['title'])}</b>"] for r in roamers]
        dig_rows = [[self.ground(g), str(d["spots"]), f"{n(d['gold'][0])}-{n(d['gold'][1])} gold"] for g, d in digs.items() if isinstance(d, dict)]
        lo_e, hi_e = ad["roamerEvery"]
        body = ("<p>Floor 1 is full of things to find. Your <b>Discoveries</b> page (<code>!finds</code>) has a row for each, "
                "reading ??? until you find it. Rare finds are announced to the whole server (<code>!finds anonymous</code> hides your name).</p>"
                "<h2>Secrets and the Info Broker</h2><p>Secrets are hidden places and things. Touching one records it as <b>your</b> "
                "discovery. You may sell it to the Info Broker: you are paid and it becomes public. Keeping it private never locks "
                "anyone else out. Secrets are never on this wiki.</p>"
                "<p>The Info Broker also <b>sells riddles</b> (say <i>riddles</i>, then <i>buy</i> and the name): the riddle of a "
                "secret on the floor you stand on that you have not found and nobody has sold yet, for half of what selling "
                "it pays, from your bank, one a day per character. A bought riddle goes into your Journal; buying is not "
                "finding, so you still have to go and touch it, and whoever finds it first may sell it to her. She never "
                "tells anyone where a secret is, which way to go or what it pays, however you ask.</p>"
                f"<h2>Rumours</h2><p>Innkeepers ({', '.join(self.npc(t) for t in talkers)}) and townsfolk answer <i>rumour</i>, once per "
                f"character every {mins(rum)}. A rumour names the ground where something you have not found yet waits (a chest, a "
                "builders' stone, an elite or a rare roamer), never the spot. Rumours never point at secrets.</p>"
                f"<h2>Ground chests</h2><p>Every rebuilt hunting ground hides one treasure chest in its deepest quiet spot. The first "
                f"time you open it: gold ({chest_first} a level of the ground's middle level), potions and a rough Hearth Shard. After "
                f"that, a smaller chest ({chest_daily} gold a level) every {mins(chest_every)}. A chest opens only for climbers "
                f"at or above its ground's lowest level.</p>"
                f"<h2>Rare roamers</h2><p>Every {lo_e // 60}-{hi_e // 60} minutes one rare roaming monster comes out on one of its "
                f"grounds and stays {mins(ad['roamerStays'])}. The server hears when it is first seen, when it falls and when it slips "
                f"away. Its loot: a purse, {ad['roamerShards']} rough Hearth Shards, a {pct(ad['roamerEmber'])} chance of a Beacon Ember "
                f"and a {pct(ad['keepsakeChance'])} chance of a keepsake (a house trophy and a title).</p>"
                + self.w.table(["Levels", "Grounds", "Purse", "Keepsake title"], roam_rows)
                + f"<h2>Treasure maps</h2><p>A <i>Tattered map</i> drops from {e(tm.group(1))} ({tm.group(2)}%) and Bandit Captains "
                f"({tm.group(3)}%). Using it picks one of {spots} dig spots and reads a clue: the ground, a landmark next to the spot, "
                "and where it lies from the ground's rest camp. Use it again inside that ground to hear how close you are, then dig "
                f"with a shovel: gold, a chance of shards ({pct(ad['digShardChance'])}) and a Beacon Ember ({pct(ad['digEmber'])}), "
                f"and a rare keepsake. Sometimes a guard comes out ({pct(ad['digGuardChance'])}). Dig {ad['digTitle'][0]} for the title "
                f"<b>{e(ad['digTitle'][1])}</b>.</p>" + self.w.table(["Ground", "Dig spots", "Gold"], dig_rows)
                + "<h2>Hidden beasts and trophies</h2><p>Somewhere on the floor sleep hidden beasts. Everyone who hurts one gets its "
                "trophy once per character, which belongs to the character and adds to its strength. Where they sleep is a secret.</p>"
                "<h2>Auras and keepsakes</h2><p>Some finds give an <b>aura</b>, a small effect around your character that everyone "
                "sees (<code>!aura</code> chooses which one shows), or a <b>keepsake</b> for your house. Both are for show only.</p>")
        self.add("The Spire", "mech-finds.html", "Discoveries, treasure and rare finds", body,
                 {"roamer_every_minutes": [lo_e // 60, hi_e // 60], "roamer_stays_minutes": ad["roamerStays"] // 60,
                  "dig_spots": spots, "rumour_hours": rum // 3600, "chest_daily_hours": chest_every // 3600},
                 "discoveries finds secret info broker rumour chest roamer treasure map dig keepsake aura trophy")

    # ------------------------------------------------------------------------------------------ money and houses
    def bank(self):
        v = src("vault.lua")
        body = ("<p>Bankers keep your gold safe, as in classic Tibia: say <i>deposit</i>, <i>withdraw</i>, <i>balance</i> or "
                "<i>transfer</i> to a banker.</p><h2>The account vault</h2><p>On top of each character's own bank balance, your "
                "<b>account vault</b> holds gold that every character on your account can reach, at any banker:</p>"
                + ul(["<i>vault</i>: how much is in it", "<i>vault deposit 500</i>: from this character's bank balance into the vault",
                      "<i>vault withdraw 500</i> (or <i>vault withdraw all</i>): back out to this character"])
                + '<p>See also: <a href="wiki/mech-town-works.html">Town Works</a>, where gold given is gone for good.</p>')
        if '"vault deposit 500"' not in v:
            raise Missing("vault.lua: the vault's commands changed")
        self.add("Money and houses", "mech-bank.html", "The bank and the account vault", body, {"vault": "account-wide gold at any banker"},
                 "bank banker vault deposit withdraw transfer gold")

    def inn_rooms(self, tier, portals) -> str:
        """The inn rooms (QA24, Q20): the cheapest place of your own, in the town inns (house_tiers.lua's "room")."""
        if not isinstance(tier, dict):
            return ""
        rooms = [h for h in self.w.houses if re.search(r", room \d+$", h["name"])]
        if not rooms:
            return ""
        inns = sorted({h["name"].rsplit(", room", 1)[0] for h in rooms})
        rents = sorted({h["rent"] for h in rooms})
        rent = f"{n(rents[0])} gold" if len(rents) == 1 else f"{n(rents[0])} to {n(rents[-1])} gold"
        weeks = int(val("houses.lua", r"ROOM_WEEKS\s*=\s*(\d+)"))   # Jay, Q189: four weeks' rent to take a room
        take = (f"{n(rents[0] * weeks)} gold" if len(rents) == 1
                else f"{n(rents[0] * weeks)} to {n(rents[-1] * weeks)} gold")
        has = [f"its own portal ({portals})" if portals else "", "a bed"]
        return ("<h2>Inn rooms</h2>"
                f"<p>The cheapest place of your own: {len(rooms)} rooms to rent in "
                + " and ".join(e(x) for x in inns) + f", {rent} a week. Taking a room costs {weeks} weeks' rent "
                f"({take}), paid at its door with <code>!buyhouse</code>. "
                "A room has " + " and ".join(x for x in has if x) + ", but no mannequins, trophy stands or Open House: "
                "it cannot be opened to the public.</p>")

    def housing(self):
        grades = tab("house_ladder.lua", "SpireLadder.GRADES[1] =")
        fees = L.array(tab("house_ladder.lua", "SpireLadder.FEES[1] ="))
        lic = val("house_ladder.lua", r"SpireLadder\.LICENSE\[1\]\s*=\s*(\d+)")
        tiers = tab("house_tiers.lua", "T = ")
        beds = tab("garden.lua", "PLANTERS = ")          # HB6b (Jay, Q186): only the better houses have a garden
        seed = val("garden.lua", r"SEED_GOLD\s*=\s*(\d+)")
        portals = tab("house_portals.lua", "COUNT = ")
        guests = tab("house_portals.lua", "GUESTS = ")
        manor_p = L.array(tab("house_portals.lua", "MANOR_PORTALS = "))
        head = val("houses.lua", r"HEAD_START\s*=\s*([\d *]+)")
        hall = fortune_hall_open()
        cut = val("houses.lua", r"DICE_CUT\s*=\s*([\d.]+)")
        bait = val("houses.lua", r"POND_BAIT_BASE\s*=\s*(\d+)")
        banner_n = val("manor.lua", r"BANNER_POINTS\s*=\s*(\d+)")      # HB19b: the great hall's banners, in the owner's colour
        colours = re.findall(r"(\w+) = \{", val_raw("manor.lua", r"BANNER_RGB\s*=\s*(\{.*?\}\s*\})"))
        banner_words = ", ".join(colours[:-1]) + f" or {colours[-1]}" if len(colours) > 1 else "".join(colours)
        g_rows = [[e(k.replace("_", " ").capitalize()), f"{n(g['buy'])} gold", f"{n(g['rent'])} gold"] for k, g in grades.items() if isinstance(g, dict)]
        order = ["house", "mansion", "grand_mansion", "estate_garden", "estate_town", "estate_grand", "manor", "guest_house"]
        t_rows = []
        for k in order:
            t = tiers.get(k)
            if not isinstance(t, dict):
                continue
            pc = f"{manor_p[0]}-{manor_p[-1]}" if k == "manor" else str(portals.get(k, ""))
            t_rows.append([e(t["label"][0].upper() + t["label"][1:]), pc, str(guests.get(k, "")), str(t["mannequins"]),
                           "a whole gallery" if t["stands"] == 0 else str(t["stands"]),
                           f"{t['open']} h, every {t['openCooldown']} h",
                           {"sigil": "with a Boss Sigil", "own": "its own boss room"}.get(t.get("circle"), "no"),
                           ", ".join(x for x, on in ((f"garden ({beds.get(k)} planters)", beds.get(k)), ("fish pond", t.get("pond")), ("mailbox", t.get("mailbox")), ("depot", t.get("depot")),
                                                     ("banker", t.get("banker")), ("free Fortune Hall license", hall and t.get("freeLicense"))) if on)])
        buy_level = val("server/config-overrides.lua", r"houseBuyLevel\s*=\s*(\d+)")
        body = ("<p>Houses do things. Every house has a bed and a kitchen oven for cooking at home. From <b>level "
                f"{buy_level}</b>, buy the house whose door you face "
                "with <code>!buyhouse</code>; <code>!house</code> inside shows what it can do. See the "
                '<a href="wiki/houses.html">list of houses</a>.</p>'
                "<h2>The housing ladder (Floor 1 prices)</h2><p>Houses bought with gold come in these grades, by size. "
                "Rent is paid weekly.</p>" + self.w.table(["Grade", "Buy", "Weekly rent"], g_rows)
                + self.inn_rooms(tiers.get("room"), portals.get("room"))
                + "<h2>What each kind of house has</h2>"
                + self.w.table(["House", "Portals", "Guests", "Mannequins", "Trophy stands", "Open House", "Summoning Circle", "Also"], t_rows)
                + "<p>Estates and Spire Manor are bought in the Spire Shop when it opens; they are kept by the account across seasons "
                "and pay no rent. The Estates quarter is part of town: nobody can attack anyone there.</p>"
                "<h2>House features</h2>"
                + ul([x for x in ["<b>Portals</b> (<code>!portal</code>): a house's portal takes you to a spot you set. Moving it costs gold, more each "
                      f"time on Floor 1: {', '.join(n(f) for f in fees)} gold; a new floor opening gives one free move.",
                      "<b>Mannequins</b> (<code>!mannequin</code>) show your outfits; <b>trophy stands</b> (<code>!trophies</code>) "
                      "show your boss trophies.",
                      "<b>Open House</b> (<code>!openhouse</code>): anyone may visit for a few hours.",
                      "<b>Summoning Circle</b> (<code>!summon &lt;boss&gt;</code>): fight a boss you have beaten again at home; it shares "
                      "the private hall's lockout.",
                      f"<b>Fortune Hall</b> (<code>!fortune license</code>, {n(lic)} gold on Floor 1): your house hosts dice "
                      f"(<code>!dice</code>); the hall keeps {pct(cut)} of every pot, which is destroyed." if hall else "",
                      "<b>Garden</b> (<code>!garden</code>): not every house has one. The estates, the grand gold mansions and Spire Manor "
                      f"have planters (see the table above). A seed costs {seed} gold; 20 hours later it is a truffle, a sling herb, a "
                      "bramble berry or a honeycomb for cooking. A seed costs more than its crop sells for, so a garden feeds your "
                      "cooking, not your purse.",
                      f"<b>Fish pond</b> (<code>!pond</code>, Spire Manor): {bait} worms a day plus one for each kind of fish stocked, "
                      "and one fish a day to cook (<code>!pond fish</code>): the best kind stocked.",
                      (f"<b>Banners</b> (Spire Manor): the great hall's {banner_n} banners hang in the colour nearest its owner's "
                       f"outfit, {banner_words}; red while it has no owner."),
                      "<b>War room</b> (<code>!warroom</code>) for guilds."] if x])
                + f"<p><b>Head start:</b> the climbers credited with a floor's first clear get {mins(head)} to buy in the new floor's "
                "town before anyone else.</p>"
                "<h2>Spire Manor's guest houses</h2><p>The manor's owner can keep its two guest houses or let them: a tenant says "
                "<code>!rent</code> at the door. <code>!tour</code> at the door of an unsold estate or the manor shows you round.</p>")
        self.add("Money and houses", "mech-housing.html", "The housing ladder and house features", body,
                 {"in_words": [
                     "A house is bought with gold and its rent is paid in gold.",
                     "An estate is a larger furnished house in the Estates quarter. Estates and Spire Manor are bought in the Spire Shop when it "
                     "opens, not with gold; they belong to the account across seasons and pay no rent. The shop shows the price."],
                  "grades_floor1": {k: dict(g) for k, g in grades.items() if isinstance(g, dict)}, "portal_move_fees_floor1": fees,
                  **({"fortune_license_floor1": lic} if hall else {}), "head_start_minutes": head // 60},
                 "house housing ladder portal mannequin " + ("fortune " if hall else "") + "pond rent")

    def bounties(self):
        fine = val("bounty_war.lua", r"FINE_PER_LEVEL\s*=\s*(\d+)")
        mini = val("bounty_war.lua", r"MIN_PLAYER_BOUNTY\s*=\s*(\d+)")
        partner = val("pvp.lua", r"PARTNER_TIME\s*=\s*([\d *]+)")
        top_min = val("daily.lua", r"TOP_BOUNTY_MIN_LEVEL\s*=\s*(\d+)")
        top_cap, top_per = nums("daily.lua", r"topBountyGold\(level\)\s*return math\.min\((\d+),\s*(\d+) \* level")
        body = ("<h2>Bounties on murderers</h2>"
                f"<p>A player who turns red is fined by the tower: up to {n(fine)} gold a level from their bank, which becomes a bounty "
                f"on their head. Any player can add a bounty of their own (at least {n(mini)} gold). Whoever kills the murderer collects "
                f"it, unless they share an IP, a guild or a party with them, or partied with them in the last {mins(partner)}.</p>"
                f"<h2>The tower's bounty</h2><p>Every 6 hours the strongest climber online of level {top_min} or more carries a bounty "
                f"paid by the tower: {top_per} gold a level, at most {n(top_cap)}.</p>"
                "<h2>Guild wars</h2><p>Guild wars need both guilds' consent. While they are at war, kills between their members are "
                "not unjust and give no skull.</p>"
                '<p>The Arbiter adds its own bounties on predators: see <a href="wiki/mech-arbiter.html">the Arbiter</a>. '
                'Cursors and skulls: <a href="wiki/mech-pvp.html">PvP</a>.</p>')
        if "every 6 hours" not in src("daily.lua"):
            raise Missing("daily.lua: the tower's bounty is no longer every 6 hours")
        self.add("Fighting", "mech-bounties.html", "Bounties and guild wars", body,
                 {"fine_per_level": fine, "min_player_bounty": mini, "tower_bounty": {"min_level": top_min, "per_level": top_per, "max": top_cap}},
                 "bounty murderer red guild war")

    # ------------------------------------------------------------------------------------------ commands
    def commands(self):
        client = CLIENT_JOURNAL.read_text(encoding="utf-8")
        buttons = re.findall(r"\{ '(![a-z]+(?: [a-z]+)?)', '((?:\\'|[^'])*)'", client)
        talk = set()
        for f in SCRIPTS.rglob("*.lua"):
            if "tests" in f.parts:
                continue
            talk |= set(re.findall(r'TalkAction\("(![a-z]+)"\)', f.read_text(encoding="utf-8", errors="replace")))
        off = set(re.findall(r'OFF = \{([^}]*)\}', (ROOT / "tools" / "check_commands.py").read_text(encoding="utf-8"))[0].replace('"', "").replace(" ", "").split(","))
        if not fortune_hall_open():   # closed this season (FB7): the commands only refuse, so the wiki leaves them out
            off |= {"!fortune", "!dice"}
            buttons = [b for b in buttons if b[0].split(" ")[0] not in ("!fortune", "!dice")]
        seen, rows = set(), []
        for cmd, text in buttons:
            base = cmd.split(" ")[0]
            if base not in talk:
                continue
            seen.add(base)
            rows.append([f"<code>{e(cmd)}</code>", e(text.replace("\\'", "'"))])
        missing = sorted(talk - seen - off)
        if missing:
            raise Missing(f"commands without a Journal line: {', '.join(missing)} (tools/check_commands.py should fail too)")
        body = ("<p>Every chat command a player can use. Each is also one click away in the client's Journal (Commands tab). "
                "Type them in any chat channel.</p>" + self.w.table(["Command", "What it does"], rows)
                + "<p>Talking to NPCs: say <i>hi</i>, then the word in {braces} in what they answer. Common words: "
                "<i>trade</i>, <i>quest</i>, <i>report</i>, <i>job</i>, <i>rumour</i>.</p>")
        self.w.add("commands.html", "Player commands", body, "List", {"commands": [r[0] for r in rows]},
                   " ".join(c for c, _ in buttons))

    def stair_camp(self):
        c = tab("teasers_data.lua", "SpireCampData = ")
        k = tab("teasers_data.lua", "SpireTeaserData = ")["keepers"]
        # places, not keepers' names: an NPC not yet standing on the map stays off the wiki
        PLACES = {"stable": "the empty stable", "kennel": "the boarded-up kennel", "harbour": "the harbour office with no boats",
                  "forge": "the cold Great Forge"}
        miles = L.array(c["milestones"])
        bt = re.search(r"SpireBeta\.CAMP_TARGET\s*=\s*(\d+)", src("beta.lua"))
        if not bt:
            raise Missing("beta.lua: the beta's Stair Camp bar (SpireBeta.CAMP_TARGET) was not found")
        beta_target = int(bt.group(1))
        titles = L.array(c["titles"])
        rows = [[self.item(iid, r["name"]), r["kind"], str(r["points"])] for iid, r in sorted(c["points"].items(), key=lambda x: (x[1]["kind"], -x[1]["points"]))]
        rows.append(["a labyrinth sector you walked today (scouting report)", "scouting", str(c["sectorPoints"])])
        body = (f"<h2>The Stair Camp</h2><p>From the season's start until the Axe-Lord of the Stair falls for the first time, every "
                f"climber of level {c['minLevel']} or more can help <b>{e(c['quartermaster'])}</b> in Hearthgate fill one bar for the whole "
                f"server. Hand in supplies or shards (say <i>supplies</i> or <i>shards</i>), or walk the labyrinth and bring a scouting "
                f"<i>report</i>: each of its three levels is split into {c['sectorsX'] * c['sectorsY']} sectors. <code>!camp</code>, the "
                f"Journal and the camp's notice board show the bar.</p>"
                + self.w.table(["Hand in", "Kind", "Points"], rows)
                + f"<p><b>Fair for everyone:</b> at most {c['dailyCap']} points a day per character and {c['accountCap']} per account. "
                  "What does not fit stays in your bag. Points never buy anything.</p>"
                + f"<h2>Milestones</h2><p>The bar is {c['target']:,} points. Each milestone readies a benefit for <b>everyone</b>; they all "
                  f"switch on together on opening day, the Axe-Lord's first kill, for {c['benefitHours']} hours. If the Axe-Lord falls "
                  "before the bar is full, only the milestones reached pay out. "
                  f"<b>During the friends' beta</b> the bar is {beta_target:,} points, and the milestones come at "
                  f"{', '.join(f'{beta_target * (i + 1) // len(miles):,}' for i in range(len(miles)))}.</p>"
                + self.w.table(["Milestone", "At", "On opening day"], [[e(m["name"]), f"{m['at']:,}", e(m["text"])] for m in miles])
                + "<h2>Keepsakes</h2><p>On opening day every helper gets a title by their total: "
                + ", ".join(f"<b>{e(x['title'])}</b> ({x['at']}+ points)" for x in sorted(titles, key=lambda x: x["at"])) + ".</p>"
                + "<h2>The waiting quarter</h2><p>Four places in Hearthgate are closed, kept ready for what the tower brings higher up. "
                  "Their keepers will tell you which floor they wait for, how the climb is going, and have one errand each (a title, "
                  "nothing more). Rare finds on Floor 1 that nothing can use yet are worth showing them.</p>"
                + self.w.table(["Place", "Waits for", "Errand", "Keepsake"],
                               [[PLACES.get(key, key), f"{e(v['brings'])} (Floor {v['floor']})", f"{v['count']} {e(v['itemName'])}", e(v["title"])]
                                for key, v in k.items()]))
        self.add("The Spire", "mech-stair-camp.html", "The Stair Camp and the waiting quarter", body,
                 {"target": c["target"], "daily_cap": c["dailyCap"], "account_cap": c["accountCap"],
                  "milestones": [m["name"] for m in miles], "places": sorted(k)},
                 "stair camp quartermaster reyne supplies shards scouting report milestone ration keeper stable kennel harbour forge")

    def dusk(self):
        """Floor 1's last levels (lib/spirebound/dusk.lua, numbers tools/gen_dusk.py): Dusk writs, the Dusk elites, the band's
        tasks, the last story and the Floor 1 bestiary."""
        d = tab("dusk_data.lua", "SpireDuskData = ")
        order = [g for g in L.array(d["order"])]
        grounds = d["grounds"]
        week = [s for s in L.array(d["week"]) if isinstance(s, dict)]
        titles = [t for t in L.array(d["markTitles"])]
        tasks = [t for t in L.array(d["tasks"]) if isinstance(t, dict)]
        best = [b for b in L.array(d["bestiary"]) if isinstance(b, dict)]
        rewards = [r for r in L.array(d["bestiaryRewards"]) if isinstance(r, dict)]
        rows = [[self.ground(g), e(grounds[g]["trickText"][0].upper() + grounds[g]["trickText"][1:]), self.mon(grounds[g]["elite"]),
                 f"health x{grounds[g]['hpTimes']:g}, hits x{grounds[g]['hitTimes']:g}"] for g in order]
        body = (f"<p>From level {d['minLevel']} the wilds have an evening side. {self.npc('Quartermaster Reyne')} at the Stair Camp sells a "
                f"<b>Dusk writ</b> (say <i>dusk</i>) once every {mins(d['cooldown'])}, for {n(d['fee'])} gold. You choose one of eight "
                f"grounds; for {d['writMinutes']} minutes it turns to its evening self for you and your party.</p>"
                "<ul><li>Past the ground's gate, packs of <b>Dusk-touched</b> monsters come out near you every so often: the ground's own "
                f"kinds, tougher and harder-hitting, scaled to about level {d['level']}. The gate itself stays quiet.</li>"
                "<li>Every Dusk kill pays extra experience and extra coins, and can drop rough or cut Hearth Shards, a Beacon Ember or a "
                "Tattered map.</li>"
                f"<li>After {d['eliteAfter']} Dusk kills by your party, the ground's <b>Dusk elite</b> comes out. Bring it down and "
                "everyone of level " + str(d["minLevel"]) + " or more who helped earns a <b>Dusk Mark</b>. If the time runs out first, "
                "there is no Mark (you keep the loot).</li></ul>"
                + self.w.table(["Ground", "The packs' trick", "Dusk elite", "Dusk monsters"], rows)
                + "<h2>Dusk Marks</h2><p>Marks add up each week (the week starts on Monday): "
                + "; ".join(f"{s['marks']} Marks pay {e(s['text'])}" for s in week) + ". For Marks in all: "
                + ", ".join(f"the title <b>{e(t[1])}</b> at {t[0]}" for t in titles) + ". Say <code>!dusk</code> to see your writ and Marks.</p>"
                + "<h2>Tasks for levels 30 and up</h2>"
                + self.w.table(["Task", "Count", "Pays", "Task points"], [[e(t["monster"] + "s"), str(t["count"]), f"{n(t['gold'])} gold", str(t["points"])] for t in tasks])
                + "<h2>After the Last Page</h2><p>Three last quests from " + self.npc("Archivist Maren") + " for levels 31, 33 and 35, after "
                "The First Climb: a Dusk writ of your own, Linnet Marsh's warning, and the First Climb's last watch, which ends at the "
                "Stair Camp before the Axe-Lord. See the quest list for the steps.</p>"
                + f"<h2>The Floor 1 bestiary</h2><p>Every open-world Floor 1 monster has an entry in your Journal's Bestiary tab "
                f"(<code>!bestiary</code>) that fills by kills. {len(best)} entries; at each third of the page: "
                + ", ".join(("the title <b>" + e(r["title"]) + "</b>") if r.get("title") else ("the aura <b>" + e(r["auraName"]) + "</b>") for r in rewards)
                + ".</p><h2>The trophy shelf</h2><p>The Journal's collections show a shelf of what a Floor 1 character can hold: the "
                "hidden beasts' trophies, the rare roamers' keepsakes and the treasure-dig keepsakes, each as found out of how many there "
                f"are. Fill all three and you earn the title <b>{e(d['shelfTitle'])}</b>. Finding every Floor 1 secret earns "
                f"<b>{e(d['secretFloorTitle'] % 1)}</b>.</p><h2>Tonight</h2><p>The Journal opens on <b>Tonight</b>: your Dusk writ, hunting task, ground chests ready to open, "
                "the story, what is out in the world right now (a rare roamer, a world event, the boosted creature), the Season Path's "
                "dailies and your collections, on one page.</p>")
        self.add("Rewards", "mech-dusk.html", "Dusk writs and Floor 1's last levels", body,
                 {"min_level": d["minLevel"], "writ_minutes": d["writMinutes"], "fee": d["fee"], "elite_after": d["eliteAfter"],
                  "grounds": {g: {"elite": grounds[g]["elite"], "trick": grounds[g]["trick"]} for g in order},
                  "bestiary_entries": len(best)},
                 "dusk writ mark elite evening reyne bestiary tonight duskwalker trophy shelf cartographer")

    def build_all(self):
        for fn in (self.gear, self.style, self.arbiter, self.cooking, self.fishing, self.crafting, self.waycrystals, self.parties,
                   self.tasks, self.daily, self.chronicle, self.works, self.features, self.events, self.finds, self.bank,
                   self.housing, self.bounties, self.stair_camp, self.dusk, self.commands):
            fn()
        return self.index


def boss_rewards_html(w, name: str) -> str:
    """A boss's own rewards (scripts/spirebound/reward_data.lua, from tools/floor1_rewards.py BOSS): the items, auras and the
    sidegrade shield each credited fighter can win. The chances and the limit on bad luck are pace numbers: off the wiki."""
    boss = tab("reward_data.lua", "SpireRewardData.boss =")
    rows = [r for r in L.array(boss.get(name)) if isinstance(r, dict)]
    if not rows:
        return ""
    items = tab("reward_data.lua", "SpireRewardData.items =")
    auras = {a["id"]: a for a in L.array(tab("reward_data.lua", "SpireRewardData.auras =")) if isinstance(a, dict)}
    out = []
    for r in rows:
        if r["kind"] == "aura":
            a = auras.get(r["id"], {})
            out.append([f"<b>{e(a.get('name', r['id']))}</b>", "aura: a light around your character, kept for good (not traded)"])
        else:
            it = items.get(r["id"], {})
            what = (f"shield (defence {it['defense']}, armour {it['armor']}): tradeable" if r["kind"] == "shield"
                    else "keepsake for your house: tradeable")
            out.append([f"<b>{e(it.get('name', r['id']))}</b>", what + (f". <i>{e(it['text'])}</i>" if it.get("text") else "")])
    return ("<h2>Its own rewards</h2><p>Besides the loot below, every fighter credited with the kill rolls once for each of these. "
            "The chance grows with every kill that missed it, so bad luck has a limit.</p>"
            + w.table(["Reward", "What it is"], out))


def extra_quests() -> list:
    """Quests added to SpireQuests.list by code outside the list's own table: the outfit quests (quests.lua's loop), The
    First Climb's chapters (first_climb.lua) and the Oathroom (oathroom.lua: a secret, hidden by the usual rules)."""
    out = []
    q = src("quests.lua")
    m = re.search(r"for _, q in ipairs\(\{\s*\n\s*\{ id = \"o_", q)
    if not m:
        raise Missing("quests.lua: the outfit quests' list moved")
    if m:
        for x in L.array(L.value_at(q, q.index("{", m.start()))):
            if isinstance(x, dict) and x.get("addonName"):
                name = re.sub(r"^the ", "", x["addonName"])
                out.append(dict(x, floor=1, side=True, kind="outfit", name="Outfit: " + name[0].upper() + name[1:],
                                reward={"exp": x.get("exp"), "addon": x.get("addon"), "addonName": x["addonName"]},
                                report=f"Return to {x['giver']} and say 'report'."))
    fc = src("first_climb.lua")
    giver = val("first_climb.lua", r"SpireFirstClimb\.GIVER\s*=\s*(\"[^\"]+\")")
    report = val("first_climb.lua", r"SpireFirstClimb\.REPORT\s*=\s*(\"[^\"]+\")")
    chapters = [c for c in L.array(L.table_after(fc, "local CH =", ENV)) if isinstance(c, dict)]
    for i, c in enumerate(chapters, 1):
        steps = [s.get("text", "") for s in L.array(c.get("steps")) if isinstance(s, dict)]
        out.append({"id": c["id"], "floor": 1, "kind": "chapter", "chapter": i, "giver": giver,
                    "name": f"The First Climb ({i} of {len(chapters)}): {c['title']}", "minLevel": c.get("level"),
                    "requires": chapters[i - 2]["id"] if i > 1 else None, "count": len(steps),
                    "reward": {"exp": c.get("exp"), "gold": c.get("gold"), "title": c.get("rewardTitle")},
                    "offer": c.get("offer", ""), "steps": steps, "step": steps[0] if steps else "", "report": report})
    # Floor 1's last story (dusk.lua): three quests built in a loop from K.ERRANDS and the numbers in dusk_data.lua
    dd = L.table_after(src("dusk_data.lua"), "SpireDuskData = ", ENV) or {}
    for i, x in enumerate([x for x in L.array(L.table_after(src("dusk.lua"), "K.ERRANDS =", ENV)) if isinstance(x, dict)], 1):
        num = (dd.get("errands") or {}).get(x["id"], {})
        steps = [s.get("text", "") for s in L.array(x.get("steps")) if isinstance(s, dict)]
        out.append({"id": x["id"], "floor": 1, "kind": "errand", "giver": "Archivist Maren", "side": True,
                    "name": f"After the Last Page ({i} of 3): {x['title']}", "minLevel": num.get("level"), "requires": x.get("requires"),
                    "count": len(steps), "reward": {"exp": num.get("exp"), "gold": num.get("gold"), "title": num.get("title")},
                    "offer": x.get("offer", ""), "steps": steps, "step": steps[0] if steps else "",
                    "report": "Report to Quartermaster Reyne at the Stair Camp and say 'report'." if x.get("reportTo")
                    else "Return to Archivist Maren and say 'report'."})
    oq = L.table_after(src("oathroom.lua"), "O.QUEST =", ENV)
    if isinstance(oq, dict):
        oq = dict(oq)
        oq["steps"] = [s.get("text", "") for s in L.array(oq.get("steps")) if isinstance(s, dict)]
        out.append(oq)
    return out


def coverage_problems(pages: set) -> list:
    """A lib system with neither a wiki page nor a reason to stay off it, or a page in COVERAGE that was not built."""
    problems = []
    files = {p.name for p in LIB.glob("*.lua")}
    for f in sorted(files - set(COVERAGE) - set(NOT_FOR_WIKI)):
        problems.append(f"lib/spirebound/{f}: no wiki page covers it (add it to COVERAGE or NOT_FOR_WIKI in tools/wiki_systems.py)")
    for f in sorted((set(COVERAGE) | set(NOT_FOR_WIKI)) - files):
        problems.append(f"tools/wiki_systems.py lists lib/spirebound/{f}, which no longer exists")
    for f in sorted(set(COVERAGE) & set(NOT_FOR_WIKI)):
        problems.append(f"lib/spirebound/{f} is in both COVERAGE and NOT_FOR_WIKI")
    for f, page in sorted(COVERAGE.items()):
        if page not in pages:
            problems.append(f"lib/spirebound/{f}: its page {page} was not built")
    return problems
