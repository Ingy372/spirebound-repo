# Floor 1 content inventory (2026-12-07)

A read-only inventory for the lead session's final review of Floor 1. Every fact comes from the game's files as of commit
`17af7a9c`. The sources are:

- the Lua data in `server/data-spirebound/`;
- `tools/balance.py` and `ECONOMY.md` (written by `tools/gen_economy.py`);
- the wiki data, freshly rebuilt from that commit with the real item list (`website/public/wiki/data/wiki.json`);
- the night run in `.local/nightrun/runs/2026-12-06_2230/`.

Where a number is a model and not a measurement, the report says so. Secrets are counted, never described. Nothing
else was changed.

---

## 1. Level by level

Planned hours come from the hand-hunting model in `ECONOMY.md` ("Plan" column, plain experience stages). The model
says real play is about 40% slower. Fully rested play (the engine's stamina bonus) is about a third faster than the
plan.

| Levels | Plan hours in band (total so far) | New hunting grounds | Quests that open | New task monsters | Bosses / elites | Gear | Systems that open |
|---|---|---|---|---|---|---|---|
| 1-5 | 0.1 (0.1) | Arrival Yard (Pen Rats, the Proving), The Ratwarren 1-4, Toad Pond 3-7, Sproutling Glade 5-10 | First Blood; First Climb 1 (lv 4); kill quests with no level gate are open from the start | Field Rat, Hopper Toad, Sproutling | Toad Pond / Sproutling / Waspgrass rare roamer (5-12) | shop gear only | difficulty and path choice (Registrar), fishing, cooking, bank, daily streak, Chronicle, Journal |
| 6-10 | 0.3 (0.4) | Waspgrass Fields 7-12, Boar Meadow 9-15 | Wasp Nest, Bread for the Road (no gate, fits here); First Climb 2 (lv 8) | Meadow Wasp, Bristle Boar | Old Bristleback (Boar Meadow elite); Boar Meadow / Burrow Hills roamer (9-18) | Poor/Average class weapons drop from lv 6 grounds; tier 1-2 (no level); class weapon from Captain Dorrow at 10 | lucky climber (8), Stair Camp (8, before launch), Arbiter moments (8), Waycrystals (after the path), `!pvp fight` (10) |
| 11-15 | 0.75 (1.15) | Burrow Hills 11-16, Wolf Copse 12-18, Reedmarsh / Bramble Run / Thornsnap Hollow 14-20 | Iron for the Stair 1 (11), Tempered in the Field (12), Flour for the Gate (12), Mole Hills, Pelts for the Hall, The Alpha, Snapper Season, Millstone; First Climb 3 (12) and 4 (15); first outfit addon for Vanguard, Ranger and Mystic (14) | Burrow Mole, Meadow Wolf, Grey Alpha, Reed Snapper, Thornsnap | Moonhowl, Mossback Snapper, Blackthorn (elites); Wolf / Bramble / Thornsnap roamer (14-24); party caves: Deep Molework, Alpha's Den, Rootcellar | cut shards drop; strong potions from 14 | treasure-map spots start (Burrow Hills up) |
| 16-20 | 1.05 (2.2) | Shard Fields 17-24, Smugglers' Ridge 19-26, The Bandit Road 19-27 | Shard Hunt; Arcanist addon 1 (17); Mystic addon 2 (19); Ranger addon 2 (20); First Climb 5 (19) | Field Shardling, Road Bandit, Hedge Hexer, Bandit Crossbowman, Bandit Captain | Prism Shardling (elite); bandit roamer (19-30); Bandit Captain carries rare named weapons and flawless shards | tier 3 (needs 20); Iron for the Stair 2 gives the Floor 1 armour (checklist says 19) | PvP opens (20), Arena (20), Siege (20), houses (20) |
| 21-25 | 1.7 (3.9) | The Old Quarry 23-30, The Fallen Bastion 23-30 | The Lost Patrol (23, party of 4), The Last of the Patrol (23); Arcanist addon 2 (22); Vanguard addon 2 (24); First Climb 6 (24) | Ruin Archer, Ruin Sentinel | Granite Warden (elite); Gate Hound (checklist 24, party of 3+); party caves: Shard Grotto, Smugglers' Cellar, Ridge Tunnels | tier 4 (needs 25) | the labyrinth opens once the Gate Hound falls |
| 26-30 | 2.5 (6.4) | The Old Watchtower 28-40 (large group, 4-8) | Quarry Watch (Ruin Archers, after Pelts); First Climb 7 (28) and 8 (30, Floor 1 perk); The Stair Key (needs the Gate Hound and a Watchtower fight) | Stairwarden, Stonehorn Ram | Axe-Lord of the Stair (checklist 30, party 4-6); party caves: Lower Works, Bastion Cellars | tier 5 (needs 30); awakening on the Axe-Lord | Normal deaths start costing at 30 |
| 31-35 | 3.0 (9.4) | **none** | **none** | **none** | none new | none new | none new |

**Secrets:** 13 on Floor 1 (5 large, 3 medium, 5 small) plus one hidden level-30 quest. None has a level gate in
`secrets.lua`, so they are not tied to a band. Four of them wake a hidden mini-boss whose trophy adds lasting strength
(`trophies.lua`).

**What stands out**

- **Levels 31-35 have nothing new.** By the plan they are the longest band: 3 of 9.4 hours, about 4 real hours. No
  ground starts in it (the Watchtower starts at 28), and no quest, task, elite or gear step opens. The only new things
  are spells (see section 2).
- **Levels 26-27 are thin.** Nothing opens between Quarry and Bastion (23) and the Watchtower (28), which needs a group.
  First Climb 7 is at 28.
- **The quests bunch up at 11-15.** Ten quests and two story chapters open there. Several quests with no level gate
  (Snapper Season, Pelts for the Hall, Bread for the Road) target monsters of levels 9-19, and nothing in their
  requirements says so.
- **All quests together give 258,650 experience**, 43% of the 601,800 needed for level 35, plus 27,950 gold.

## 2. Spells and sword skills per class

Spell levels are from the spell pages of the rebuilt wiki (built from `spells.lua`). Sword skills come from
`sword_skills.lua`.

| Level | Vanguard | Ranger | Arcanist | Mystic |
|---|---|---|---|---|
| 1 | Heavy Strike | Piercing Shot | Ember Strike | Frost Strike |
| 4 | Second Wind | Field Dressing | Mending Spark | Dewfall |
| 8 | Wayfinder | Wayfinder | Kindle | Kindle |
| 9 | | Kindle | | |
| 10 | Kindle | Quickstep | Wayfinder | Cleanse, Wayfinder |
| 11 | | Cleanse | | Hearth Ration, Sapdrain |
| 12 | Cleanse, Shield Bash | Double Nock, Skystep | Cleanse, Skystep, Volt Strike | Skystep |
| 13 | | Keen Sight | | Thorn Strike |
| 14 | Hearth Ration, Skystep | Hearth Ration | Hearth Ration, Mana Ward, Quickstep | Quickstep |
| 16 | Quickstep, Rending Blow | Scatter Shot | Forked Arc | Mend Other |
| 18 | | Recoil Shot | Fireburst Wave | Hailshards |
| 20 | Rally Cry | Snare | Ember Barrage | |
| 21 | | | | Frost Wave |
| 22 | Iron Reach | Ambush Shot | | |
| 23 | | | Arc Beam | |
| 24 | | Disengage | | Conjure Healing Rune |
| 25 | Charge | | | |
| 26 | | | Gale Step | Bramble Patch |
| 27 | | | Conjure Fire Rune | |
| 28 | Bloodoath Strike | Tracker's Mark | | Purify |
| 30 | Iron Hide | Caltrops | Blink | Bloomburst |
| 32 | | Swift Foot | Emberfield | Barkskin |
| 33 | Whirlwind | | | |
| 34 | | Breach Arrow | Conjure Barrier Rune | Vinewall |
| 35 | | Ricochet | Searing Brand | |
| Spells by 35 | 16 | 20 | 20 | 19 |

- **By level, no class goes five levels without a new spell before 35.** The longest stretches before 35 are four
  levels (5-7 for everyone, and Vanguard 30-32).
- **Combat power has a longer gap.** After the level-4 heal, the next new attack or heal comes at 12 for Vanguard,
  Ranger and Arcanist, and at 11 for Mystic. Levels 5-11 add only light, find-a-player, speed and cleanse. That is
  about 0.3 plan hours, so short, but it is where a new player learns to play the class.
- **The Vanguard is the thinnest:** 16 spells by 35 against 19-20 for the others, and nothing between 30 and 33.
- **Sword skills:** each weapon family has its three skills (opener, link, finisher) from level 1. Skills 4-6 of each
  family come at levels 60, 100 and 150. So on Floor 1 **sword skills never change after level 1**. A separate
  three-skill set is tied to one special weapon.
- **Mastery spells** (one at class mastery 10, one per path, one or two per final style) come from kills, not level.
  The files hold no model of when a Floor 1 player reaches them.

## 3. Every system a Floor 1 player can touch

"How a player hears of it" was checked against these:

- the Floor 1 NPC files;
- the starter letter (`starter_guide.lua`);
- the Journal's "How do I..." and "Bring a group" lines (`journal.lua`);
- the townsfolk rumours;
- the Journal's Commands tab, which lists every `!` command with one line.

"Missable" means nothing in the game points a player to the system before they stumble on it.

| System | What it is for | How a player hears of it | Missable? |
|---|---|---|---|
| Difficulty modes | risk for more experience and loot | Registrar Maelis (required step) | no |
| Path / class | the four classes | Registrar Maelis, Guide Pell | no |
| Spells | power by level | letter, Pell, `!spells` | no |
| Sword skills | combo damage | Pell ("skill" topic), Journal "How do I" | no |
| Mastery, paths, styles | lasting build choices | letter's spell list mentions `!style`; nothing explains the Registrar's second visit | **partly** |
| Class weapon, tiers, Hearth Shards | main gear progression | Captain Dorrow at 10, Weaponsmith Garrick, `!upgrade` checklist | no |
| Familiarity | weapon grows with kills | no NPC, letter or Journal line mentions it; only the `!upgrade` window and the wiki | **yes** |
| Weapon qualities, refine, salvage | loot chase | Weaponsmith Garrick only | **partly** |
| Retune, reforge, replacement | weapon management | Weaponsmith Garrick only | partly |
| Hunting tasks | daily gold and task points | letter, Journal, Taskmaster Rhen | no |
| Task shop | spend points | only the `!taskshop` command | partly |
| Story quests (First Climb) | the floor's story, the perk | letter (level 4), Pell | no |
| Side and kill quests | experience, titles | Pell names the givers; Journal quest log | no |
| Outfit addon quests | looks | the giving NPCs | partly |
| Floor perk | one lasting perk | message on finishing the story; Registrar | no |
| Fishing | food, rare catches, titles | Merchant Wenna sells the rod; Pell; Journal fishing log | no |
| Cooking | 30-60 minute boosts | **no NPC tells you**; only the oven in every house, the camp fire and `!cooking` | **yes** |
| Crafting orders | cheaper supplies, addons | the four crafters' own greetings | partly (you must visit them) |
| Waycrystals | fast travel | Runewright Mael, Journal | no |
| Parties, `!lfg` | group play | Journal "Bring a group"; `!lfg` is in the commands list only; Guildwarden Sela | **partly** (no party board or finder NPC) |
| Private boss hall | repeat the floor boss | only `!private` | partly |
| Bank, account vault | money | bankers; the vault only by asking a banker "vault" | partly |
| Daily login streak | come-back gold | shows itself on login | no |
| Lucky climber | hourly gold | shows itself when picked | no |
| Season Path | free reward track | **no NPC, letter or Journal line**; only `!path` | **yes** |
| Spire Chronicle | season journey, titles | Journal; a quest message | partly |
| Town Works | server-wide gold sink that changes the map | the Works Board by the notice board; **no NPC mentions it** | partly |
| Ground features (16) | one usable thing per ground | found on the spot; a Discoveries row the first time | partly, by design |
| Crowded grounds | more spawns when busy | none | yes (passive) |
| World events | every 3 hours, 10-minute warning | server broadcast | no |
| Weekend bonus, boosted creature | plan your week | Day's Ledger and calendar on login | no |
| Floor Beacons | +5% per lit bowl | the Beacon in Hearthgate; the minstrel; `!beacon` | partly |
| Stair Camp | pre-launch server effort | Quartermaster Reyne, its notice board, Journal | no (before launch only) |
| Waiting-quarter keepers | one errand each, teasers | the four keepers | partly |
| Secrets, Info Broker | exploration | letter, Pell, Vesper, Journal | no |
| Rumours | a pointer to the next find | innkeepers and townsfolk | no |
| Ground chests | daily gold | none: found on the spot; rumours may point | partly |
| Rare roamers | rare loot, keepsakes | server messages; rumours | no |
| Treasure maps | dig for gold | **no NPC, letter or Journal line**; you learn by using a dropped map | **yes** |
| Hidden beasts, trophies | lasting strength | secrets (by design) | by design |
| The Arbiter: favour, mood, arcs | world reacts to play | its own lines and events; **no NPC explains it** | partly |
| `!ledger`, `!petition` | standing, report exploits | commands list only | **yes** |
| Arbiter bounties, one-of-a-kind monsters | short targets | shown when they happen | no |
| Roll call (bot check) | anti-bot | shown when it happens | no |
| New-player PvP protection, `!pvp fight` | safety | **wrong number in the Journal** (see 8); `!pvp` | partly |
| Murderer bounties, guild wars | PvP | Bounty Warden Cass | no |
| Arena, Siege | equal-footing PvP events | minstrel; `!arena` / `!siege` | partly |
| Cavebot cut | allowed botting at a cost | shown when switched on | no |
| Housing and house features | homes, portals, trophies | Pell (level 20), Housewright Orla | no |
| Auras, titles | looks | commands list only (`!aura`, `!title`) | **yes** |
| Market, mail | trading | Pell, Broker Nell, porter, postmaster | no |
| Blessings | softer death | Priest Odran, Pell, Journal | no |

## 4. Things to do that are not hunting

| Activity | How much there is (from the files) | Time it offers |
|---|---|---|
| Story chapters (First Climb) | 8 chapters, levels 4-30 | one evening each by its steps; no time model |
| Outfit addon quests | 8 (two per class, each one kill of a named monster) | short each; the named targets need finding |
| Kill quests | 14, each 1-30 kills of one monster | minutes each, while hunting |
| Escort | 1 (The Last of the Patrol) | short |
| Collection | 1 (The Builders' Stones, 6 stones) | exploring |
| Delivery | 1 (Flour for the Gate) | short |
| Key quest | 1 (The Stair Key, needs two group fights) | a group evening |
| Other one-step quests | The Old Sluice, First Blood | minutes |
| Fishing | 7 fish kinds, 3 treasures, Old Whiskers at 0.3%; 2 titles | open-ended; a fish every few casts |
| Cooking | 13 dishes (6 by trying ingredients), skill 0-100, 5 dish tiers, 4 titles | open-ended; no time model for the skill |
| Crafting orders | 7 orders at 4 crafters | minutes each, once materials are hunted |
| Housing | 56 houses in two towns, 5 grades from 7,000 gold; portals, mannequins, trophy stands, Open House, Summoning Circle, Fortune Hall (Manor/estates are shop items) | long goal: a small house is about 1 hour of top-ground gold |
| Town Works | 5 server projects, each at least 20,000 gold, one title each | shared; gold only |
| Bounties | murderer bounties, the tower's bounty (level 50+, so not on Floor 1), Arbiter predator bounties | only when someone turns red |
| World events | 4 kinds, one every 3 hours on an open floor | 30-60 minutes each |
| Weekend bonuses, boosted creature | 5 rotating weekend bonuses; one boosted monster a day | whole days |
| Arena | 3 kinds, level 20+, needs 4-20 players | per event |
| Siege | weekly guild battle, 30 minutes | weekly |
| Secrets | 13 (counts only), 3 secret-count titles (only "Wanderer", 10 secrets, is reachable on Floor 1) | exploring; no time model |
| Discoveries page | 16 ground features, a chest in every rebuilt ground (up to 16), 4 roamer keepsakes, treasure digs, secrets | exploring |
| Treasure maps | 24 dig spots in 10 grounds; title at 10 digs | a few minutes each, maps drop at 1-10% |
| Collections | fish log (7 kinds), cookbook (13), trophies (4 hidden beasts plus one-of-a-kind trophies), keepsakes | open-ended |
| Titles | about 45 reachable on Floor 1 (count below) | from minutes to the whole season |
| Season Path | 30 tiers, 100 points a tier; dailies give 30 points a day, weeklies 160 a week | about 25 days of every daily and weekly to finish |
| Spire Chronicle | 5 chapters; **only chapters 1 and 2 can be finished on Floor 1** (3-5 need Floor 2+, level 50 or 100) | chapter 2 by level 20 |
| Stair Camp | 2,400-point server bar; titles at 30 / 150 / 400 points; caps of 120 a day per character | before launch only |
| Waiting-quarter errands | 4, one title each | minutes each |

**Titles a Floor 1 player can earn**, counted from the files:

- quests: 5;
- cooking: 4;
- fishing: 2;
- roamer keepsakes: 4;
- treasure digs: 1;
- task shop: 1;
- Season Path: 6;
- Chronicle seal: 1 per season;
- secrets: some carry titles, plus one secret-count title;
- Stair Camp: 3;
- keeper errands: 4;
- Town Works top givers: 5;
- Arbiter standing: 2 good and 1 bad;
- Siege: 1.

That is about 45.

## 5. One evening at level 30, story done

What a finished level-30 player can still do on Floor 1 on a given evening, and what it pays:

| Thing | Rule | Reward |
|---|---|---|
| Hunting tasks | one at a time, each monster again 20 h after taking it; 19 monsters | top: Stonehorn Ram 50 kills, 990 gold and 2 points; Bandit Captain 590; Ruin Archer 550. One hour of +20% experience costs 5 points |
| Daily ground chests | one per ground, every 20 h, 20 gold × the ground's middle level | 520 gold each at Quarry or Bastion; about 5,300 gold if all 16 grounds have one and all are walked |
| Ground timers | Bandit Road wanted poster about hourly; Smugglers' stash about hourly; Reedmarsh tide every 30 min; Shard Fields chimes every 3 min; Watchtower signal fire | 1,400, 820, 340 and 610 gold; the fire gives +10% gold for 20 min |
| Rare roamers | one every 25-45 min somewhere | purse up to about 1,780 gold, 2 rough shards, 25% ember, 4% keepsake title |
| Treasure maps | when one drops | 900-1,960 gold at the top grounds, shards 40%, ember 15% |
| Elites | Granite Warden, Prism Shardling and the others | the only regular Masterwork weapon chance (low if far above the elite) |
| Axe-Lord private hall | every 20 h, party of 1-5 with the Stair Key | gold, platinum and potions on its table, plus the scripted shard and weapon rolls |
| Gate Hound repeat | 20 h lockout | 3 cut shards each |
| Refining toward Fine | 3 flawless shards and 6,000 gold | 5% stronger weapon |
| Arbiter bounties and arcs | one bounty at a time, 3 hours, new one at most every 6 hours; arcs at random | task-sized pay; standing |
| World events, weekend bonus, boosted creature | on their timers | +25% loot frenzies, double weekends |
| Season Path dailies | 300 kills, 25 combos, 5 fish | 30 points |
| Hunting | The Old Quarry or Fallen Bastion solo, about 8,800-10,100 gold an hour plan; the Watchtower with 4-8 | experience toward 35 |

**Where it runs thin.** After a few evenings the remaining chase is:

- Masterwork drops;
- flawless shards for Fine;
- titles and keepsakes;
- house money.

There is no new ground, boss or quest between 30 and 35, and the Chronicle cannot go past chapter 2 on Floor 1.

## 6. Group content

| Content | Party needed | Levels |
|---|---|---|
| Party caves (8): Deep Molework (Burrow Hills), Alpha's Den (Wolf Copse), Rootcellar (Thornsnap Hollow), Shard Grotto, Smugglers' Cellar (Bandit Road), Ridge Tunnels, Lower Works (Old Quarry), Bastion Cellars | 2-4 (Journal); the economy models a party of 4 | 11-30 by their grounds |
| The Old Watchtower | 4-8 (large group) | 28-40 |
| Gate Hound | 3 or more | about 20-24 (the letter says 20, the checklist says 24) |
| Axe-Lord of the Stair | 4-6 (Journal); room holds 20 | 30 |
| The Stair Key | Gate Hound plus a Watchtower Stonehorn Ram fight (party of 4) | 24-30 |
| The Lost Patrol | party of 4 | 23 |
| Arena | 4-20 players | 20+ |
| Siege | 2+ guilds of 2+ | 20+ |

**How a solo player finds a group in game:**

- `!lfg` marks you as looking for a group. Nothing in the files lists who is looking, so there is no finder window or
  board.
- The Journal's "Bring a group" lines say where groups are needed.
- The Arbiter gives +2 standing for helping a newer climber.
- Guildwarden Sela handles guilds.

There is no group board in town, no party NPC, and no group bonus beyond the shared experience (the economy model
assumes +50% per extra member and +10% per extra class). **The Gate Hound and the Axe-Lord block the whole server's
climb** behind parties of 3 and 4-6, so finding a group is the floor's main bottleneck.

## 7. What a veteran would chase

| Reward | On Floor 1 |
|---|---|
| Rare named weapons | 4 (one per class), from Bandit Captain, Grey Alpha and Stonehorn Ram; always Fine or Masterwork; each has a perk and +50% critical damage |
| Masterwork | from 6 elites, the Gate Hound, the Axe-Lord, hidden beasts and one-of-a-kind monsters; never made by a smith |
| Weapon tiers and awakening | tiers 0-5, awakening once on the Axe-Lord |
| Trophies | 4 hidden-beast trophies (lasting strength); one-of-a-kind monster trophies engraved with name, date and killer; boss trophies on house stands |
| Very rare drops | 4 teaser items (about 0.05% each) for the waiting-quarter keepers; Old Whiskers (0.3% of catches); roamer keepsakes (4%) |
| Titles | about 45 (section 4) |
| Outfits and addons | 4 class outfits with 2 addons each (8 quests); hunter hat and cloak addons from Tailor Quill; Hearth Cloak shop outfit (shop off until launch) |
| Houses | 5 gold grades up to a 260,000-gold grand mansion; estates and Spire Manor only from the shop |
| Auras, keepsakes | from secrets and finds; for show |
| Monument | names carved on the first floor-boss kill |

**What Tibia veterans expect and Floor 1 lacks** (checked against the files):

- **Armour, helmets, legs and boots that drop and matter.** Floor 1's whole drop chase is the weapon. Iron for the
  Stair 2 gives one armour piece. Monster tables drop only basic Tibia pieces: brass armor, chain helmet, leather
  armor, warrior helmet. Secret-only gear covers just a ring, an amulet and boots. Armorer Hesta and Weaponsmith
  Garrick buy plate armor, golden armor, magic plate armor, crown armor and fire sword, but **nothing on Floor 1 gives
  any of them**.
- **A bestiary or charm-style kill collection.** No kill-count unlock per monster: the task points and familiarity are
  the nearest.
- **Mounts and pets.** Teased by the empty stable and kennel (Floors 2 and 3), so absent by design.
- **A boss with a weekly chase.** The bosses' fixed loot tables hold only gold, platinum and potions. The real rewards
  come from scripts: shards, awakening, a Masterwork chance. There is no unique boss item that drops only from the
  Axe-Lord.
- **Achievements with points**, beyond titles.
- **Imbuements or upgrades for armour.** Tiers, quality and familiarity apply to class weapons only.

## 8. Loose ends provable from the files

### Wrong or clashing text a player reads

- **The Journal's "How do I..." says PvP protection lasts until level 50.** It reads "Players below level 50 are
  protected". But `pvp.lua` has `NEWBIE_LEVEL = 20`, and the PvP and Arbiter pages say 20.
- **The starter letter says "At level 8 you learn your first spells on your own".** The spell tables give the first
  attack spell at level 1 and a heal at 4. Guide Pell and the Registrar both say the first attack spell comes on
  choosing a path.
- **The starter letter says "Around level 20, face the Gate Hound".** The `!upgrade` checklist says level 24, and the
  Journal says it needs 3 or more players.
- **Guide Pell's "death" answer says dying costs experience and items.** On Normal, nothing is lost below level 30
  (`difficulty.lua`, the Registrar).

### Quests whose only reward is gold and experience

20 of 35:

- 13 side or kill quests: Bread for the Road, The Lost Patrol, The Last of the Patrol, Iron for the Stair 1, First
  Blood, Wasp Nest, Pelts for the Hall, Snapper Season, Mole Hills, The Alpha, Shard Hunt, The Old Sluice, The Stair
  Key. The Stair Key gives experience only; its real reward is access.
- The first seven First Climb chapters.

### NPCs with fewer than three lines

None, once the text NPCs read from shared files is counted. The thinnest:

- The four waiting-quarter keepers have two lines each in their own files. They share one script (`teasers.lua`), with
  one errand each.
- Miller Agna, Captain Dorrow and Quartermaster Reyne have three lines of their own each. Their talk is the quest and
  camp text.

### Monsters with a one-line loot table or none

- Dapple Fawn and Meadow Hare (meat only).
- Acorn Squirrel (nothing).
- The summons and the escort have nothing, which is correct.
- Among hunted monsters the thinnest are Hopper Toad (2 lines), and Field Shardling, Meadow Wolf, Sproutling and
  Thornsnap (3 each).
- The Gate Hound and the Axe-Lord drop only gold, platinum and potions from their tables. See section 7.

### Grounds with one main monster kind

A few strays or a single elite don't count as a second kind.

- The Ratwarren: Field Rat only.
- Waspgrass Fields: Meadow Wasp only.
- Sproutling Glade: Sproutling, plus 2 toads.
- Burrow Hills: Burrow Mole, plus 2 boars.
- Boar Meadow, Thornsnap Hollow, Shard Fields and Reedmarsh: one kind plus one elite.

That is 8 of 16 grounds. Burrow Hills is 204 moles.

### Items no NPC or monster gives

These are bought by NPCs but given by no one on Floor 1:

- crown armor, crown helmet, crown legs;
- golden armor, golden legs;
- knight armor, knight legs;
- magic plate armor, plate armor;
- royal helmet, steel helmet;
- fire sword, giant sword, great axe, war hammer, morning star;
- great shield, guardian shield;
- crystal wand, wand of cosmic energy, wand of decay;
- hailstorm rod, moonlight rod, terra rod;
- small diamond, small emerald, small sapphire.

The 13 cooked dishes and the empty potion flask are made by players, so they are fine.

### Placeholder wording and looks

- The five Stair Camp and waiting-quarter NPCs still wear a borrowed Tibia outfit: their files say "a Tibia outfit as a
  placeholder".
- Brother Tam's pendant is a placeholder item: "a red stone" (`first_climb.lua`).
- Aura keepsakes are renamed placeholder items until their icons exist (`auras.lua`).
- No "TODO" or "lorem" wording is in Floor 1 text.

### Wiki slips found on the way

The generator is mine: listed here, not fixed.

- Taskmaster Rhen has no wiki page, though he is on the map (`maps/hearthgate.py`), named in the letter and the
  Journal, and the tasks page links his name.
- Outfit quest rewards read "the the Crested Helm outfit addon".
- The four waiting-quarter keepers are filed under "open country" instead of Hearthgate.
- The housing page doesn't say houses need level 20 (`houseBuyLevel = 20`).

## 9. The night run (2026-12-06 22:30, stopped by hand at 23:52)

Four self-playing testers, one per class, ran on fresh characters. The facts below are from `laps.jsonl` (42 laps),
`troubles.jsonl` (122 troubles) and `summary.json`. The run was read only, never disturbed.

**Pace**

- Level 9-10 after about 19-21 minutes played.
- At the stop, after about 65 minutes: Vanguard 13, Mystic 12, Arcanist 12, Ranger 10. The Ranger looped Sproutling
  Glade from level 10 for 30 minutes with no experience.
- The plan says level 11 at 0.4 hours and 14 at 0.8 hours. So the testers stayed close to plan up to level 10, then
  stalled.

**Deaths: 33**

- Mystic 13, Ranger 8, Arcanist 7, Vanguard 5.
- Almost all were at levels 10-13, in Burrow Hills, Wolf Copse and Sproutling Glade (elder sproutlings).
- Every death report says **"potions left 0"**.
- The Mystic died 9 times in Burrow Hills, often with laps that gave 0 experience.
- Two deaths came from a hidden roaming monster in Wolf Copse at level 12.

**Supplies against income**

There were six "supplies cost" reports. Each says a trip's supplies cost 534-988 gold while the hunting since the last
trip earned 28-161 gold. That shows the level 10-13 economy cannot pay for potions. It may partly be the testers'
buying habits.

**Other trouble**

- 35 "stuck" reports, mostly walking to Merchant Wenna, Fletcher Tamsin, the Ratwarren and the Wolf Copse paths. The
  same doorway tiles turn up again and again.
- One "Captain Dorrow did not give the level 10 weapon" report.
- Seven "You cannot use this object" reports.
- One night-server restart at 22:33.
- These are tester or map-path problems to check, not proven game faults.

---

## The ten biggest gaps, ranked

1. **Levels 31-35 have nothing new.** By the plan this is the floor's longest band: 3.0 of 9.4 hours, about 4 real
   hours. It opens no ground, quest, task, elite, boss or gear step. Evidence: section 1 table, from the area, quest,
   task and gear tables.
2. **The level 10-13 stretch kills and bankrupts new players** (night run). 33 deaths, every one with no potions left.
   Supplies cost 534-988 gold a trip against 28-161 earned. The Mystic died 9 times in Burrow Hills. This is the
   bottom of the funnel. Evidence: section 9, `troubles.jsonl`.
3. **Finding a group has no tool, yet the climb needs groups.** The Gate Hound needs 3+, the Axe-Lord 4-6, the Stair Key
   a party of 4 twice, plus 8 party caves and the Watchtower. The only help is a hidden `!lfg` flag with no list or
   board. Evidence: section 6, `journal.lua` GROUP_LINES, `climb.lua`.
4. **Armour never drops in any way that matters.** The chase is weapons only. Plate, golden, knight, crown and magic
   plate pieces are bought by NPCs but given by nothing, and monster armour drops are basic Tibia pieces. Evidence:
   sections 7 and 8, the monster loot tables.
5. **The bosses have no item of their own.** The Gate Hound's and the Axe-Lord's tables are gold, platinum and potions.
   Their rewards are shards, awakening and a Masterwork chance, so there is no signature drop to farm the private hall
   for. Evidence: monster loot tables, `bosses_floor1.lua`.
6. **Four player-facing texts give wrong numbers:**
   - PvP protection: "below level 50" against the real 20;
   - first spells: "at level 8" against the real 1;
   - the Gate Hound: "around 20" against 24 and a party;
   - "dying costs experience" against free below 30 on Normal.

   Evidence: section 8, `journal.lua`, `starter_guide.lua`, `guide_pell.lua`.
7. **Five systems have no in-game pointer at all:**
   - cooking;
   - the Season Path;
   - treasure maps;
   - familiarity;
   - `!ledger` / `!petition`.

   Auras, titles and the task shop show up only in the commands list. Evidence: section 3, a text search of every
   Floor 1 NPC, the letter and the Journal.
8. **Repeatable endgame on Floor 1 is thin.** After the story it is tasks, chests, timers and rare rolls. The Chronicle
   stops at chapter 2, and the secret-count titles beyond 10 need other floors. Evidence: sections 4 and 5,
   `chronicle.lua`, `secrets.lua` TITLES.
9. **Half the grounds have one main monster kind.** That is 8 of 16 (Burrow Hills is 204 moles), and many hunted
   monsters have two or three loot lines. Evidence: section 8, the area and monster records.
10. **20 of 35 quests pay only gold and experience.** That includes all of First Climb 1-7, so the story gives nothing
    to keep until chapter 8. Sword skills also never change on Floor 1 (next ones at level 60), so combat feels the same
    from level 1 to 35 apart from spells. Evidence: section 8 quest list; `sword_skills.lua` levels 60/100/150.
