# Rewards worth keeping (Floor 1), 2026-12-07

The lead session's final review of Floor 1 (`docs/reviews/floor1-content-inventory-2026-12-07.md`, gaps 4, 5 and 10,
section 8) found three holes: armour never drops in a way that matters, the two bosses have nothing of their own, and
20 of 35 quests pay only gold and experience. This note says what fills them. Everything marked **(Claude's call, Jay
can veto)** is mine; Jay's decisions are quoted and unchanged.

All numbers live in one table, `tools/floor1_rewards.py`. `tools/gen_rewards.py` writes the game's copy
(`scripts/spirebound/reward_data.lua`) and checks the rules below; `tools/balance.py --check` runs those checks too.
The monster generator merges the armour and extra loot into the monster files, so the economy model counts it.

## 1. An armour chase with ordinary Tibia armour (gap 4)

Rules kept: ordinary things keep Tibia items and names (Jay, Q85); no quality on armour (Jay, 2026-12-06: qualities
are "weapons only"); the class armour still tiers with Hearth Shards as it does now.

**The ladder (Claude's call, Jay can veto).** The class armour stays the body piece to chase (Hearthward Mail reaches 15
at tier 5, the robes 12). The drops fill the other four slots, and give a body piece to wear before the quest armour:

| Levels | Who drops it | Pieces |
|---|---|---|
| 9-20 | the animal grounds' elites and hidden beasts | fur cap, fur boots (Old Bristleback, Moonhowl, Grey Alpha, Old Tusk); mammoth fur cape (Moonhowl, Hollowfang); viking and tortoise shield (Mossback Snapper); elven legs (Blackthorn, Briar Mother) |
| 19-27 | the bandits | soldier helmet, chain legs, copper shield (Road Bandit); viking helmet, studded legs, leather boots (Crossbowman); mystic turban (Hedge Hexer); iron helmet, plate legs, battle shield, plate armor (Bandit Captain); plate armor, steel helmet (Bandit Lieutenant); steel helmet, dwarven shield (the Paymaster); noble armor (Ironpurse) |
| 23-35 | the ruin guards, the labyrinth's garrison, its bosses | plate shield, plate legs, steel helmet, plate armor (Ruin Sentinel); iron helmet, chain legs (Ruin Archer); plate armor, plate legs, steel helmet, dwarven shield (Stairwarden); the same plus noble armor (Granite Warden); noble armor, warrior helmet (The Unfinished); dark helmet, plate legs (Drowned Warden); plate armor, steel helmet (Axe-Lord) |

- Animals drop no metal: wolves and boars give fur, the snapper a shell, the thorn elite leafy legs. Bandits and the
  First Climb's garrison carry the plate.
- Ordinary monsters drop a piece about once an hour of hunting; elites (every 15 minutes) and hidden beasts give the
  rare ones, so a noble armor or a tortoise shield is a good day.
- **Golden, crown, knight and magic plate stay on the floors above.** They are Tibia's knight-and-paladin pieces, and
  `tools/gen_monsters.py` GEAR already drops them on Floors 4 to 10. Giving them on Floor 1 would make Floor 4's
  drops worthless. The strongest Floor 1 body piece is noble armor (11), below every class armour at tier 5.
- The inventory's "items no one gives" list is about Floor 1 only. Every item on it does drop somewhere: on the
  floors above (GEAR) or in the Underkeep wings (the small gems). So Trader Osric keeps buying them, and nothing is
  removed from a buy list.

**Not a gold fountain.** Trader Osric pays close to Tibia's NPC prices, and less for the rare pieces: a lucky drop is
worth selling to a player, not an NPC. The checker fails if:

- a ground's armour pays NPCs more than **12% of its coins an hour** (Claude's call, Jay can veto);
- Osric pays more for a piece than any NPC sells it for (the exploit review's rule: nothing sells anywhere for more
  than it costs anywhere).

## 2. The bosses' own rewards (gap 5)

Each credited fighter rolls each row once per kill, public or private hall. The chance grows with every kill that
missed it and is certain at the limit, the same bad-luck rule as Masterwork. No row is stronger than the design
allows: one sidegrade in total, at the floor's best strength. **(Claude's calls, Jay can veto.)**

| Boss | Reward | Kind | Chance, limit | About |
|---|---|---|---|---|
| Gate Hound | Gate Hound Pelt | house trophy (tradeable) | 4%, certain by kill 28 | 15 kills (4 h for a group) |
| Gate Hound | Pass-Chain Link | keepsake with a line of story (tradeable) | 2%, by 50 | 28 kills |
| Gate Hound | Embers of the Pass | aura (yours to keep) | 0.8%, by 100 | 62 kills |
| Axe-Lord | Vane's Broken Haft | house trophy | 30%, by 5 | 2-3 kills |
| Axe-Lord | Vane's Signet | keepsake with a line of story | 12%, by 12 | 6 kills |
| Axe-Lord | Rearguard's Oath | aura | 5%, by 24 | 13 kills |
| Axe-Lord | Rearguard Shield | the one sidegrade | 10%, by 12 | 6 kills |

- **Rearguard Shield:** 24 defense and 2 armour. The floor's best shield drop has 26 defense (dwarven, tortoise). So
  it is the same strength with a different feel: it blocks a little less and turns a little of every blow.
- **Items can drop again and be sold**, so the private hall stays worth farming once you own them. An aura you own is
  not rolled again.
- **The helm crest as an addon step was not used.** A new addon step needs new outfit art for all four classes
  (`art/OUTFIT_RULES.md`). The two auras are the named cosmetics instead; they need no art.
- **Placeholders:** pictures are borrowed Tibia items until Jay approves the art (`ART_REQUESTS.md`, "Rewards worth
  keeping"). None of the placeholders can be worn or sold for its stats.

## 3. Something to keep from every quest (gap 10)

Each of the 19 quests and story chapters that paid only gold and experience now also gives one thing that fits its
tale. Quests that already give a title, an addon, gear or a keepsake keep what they have. First Climb 4 already gives a
keepsake by the player's choice; chapter 8 gives the Heir title and the perk. **(Claude's calls, Jay can veto.)**

| Quest | Thing to keep |
|---|---|
| First Blood | title "Blooded" |
| Bread for the Road | keepsake Millcross Stew Pot |
| Wasp Nest | keepsake Empty Wasp Comb |
| Pelts for the Hall | a fur cap (ordinary Tibia helmet, 3 armour) |
| Iron for the Stair (1 of 2) | keepsake Mole-Claw Rivet |
| The Lost Patrol | a soldier helmet (5 armour; the patrol's spare) |
| The Last of the Patrol | keepsake Teodric's Watch Whistle |
| Snapper Season | keepsake Corwin's Lucky Float |
| Mole Hills | keepsake Stuffed Burrow Mole |
| The Alpha | keepsake Alpha's Grey Pelt |
| Shard Hunt | aura Shardlight |
| The Old Sluice | keepsake Sluice-Keeper's Seal (what was in the strongbox) |
| The Stair Key | title "Keybearer" |
| First Climb 1 | keepsake Monument Rubbing |
| First Climb 2 | title "Trail-Reader" |
| First Climb 3 | keepsake Agna's Flour Scoop |
| First Climb 5 | keepsake Pay Chest Lock |
| First Climb 6 | aura Watchfire |
| First Climb 7 | keepsake Rearguard's Inkwell |

- **Nothing breaks the gear ladder.** The two useful items are ordinary helmets below the shop and drop pieces of their
  level.
- **The quest log says it:** the offer, the Journal and the log show the thing to keep in the reward line.
- **Older characters get theirs:** a character that finished one of these quests before tonight gets its thing to
  keep at the next login.
- **How it is built:** the quest code itself is untouched. A script hands the reward over on the same "report" that pays
  the quest, the way the Arbiter's ledger already watches quest talk.

## 4. Loose ends (section 8)

- **One-line loot tables get two cheap, fitting lines each:**
  - Meadow Hare: carrot, rabbit's foot;
  - Dapple Fawn: antlers, carrot;
  - Acorn Squirrel: acorns, walnut;
  - Hopper Toad: reed, white mushroom;
  - Sproutling: leaves, seeds;
  - Meadow Wolf: wolf tooth chain, ham;
  - Field Shardling: blue crystal splinter, small topaz;
  - Thornsnap: thorn, carniphila seeds.

  Small game stays almost worthless, so it never becomes a farm (Jay, Q94).
- **Items no one gives:** see section 1. Each has a source upstairs, so nothing is removed.
- **Reward text against what is given:** The Old Sluice's "Keep what was in it" now hands over the seal. Section 3 makes
  every offer's reward line name the thing to keep.

## 5. Tests

In-game boot tests (`scripts/spirebound/tests/test_rewards.lua`):

- the engine's loaded monster loot holds every armour drop;
- a Gate Hound kill through the death handler's own call gives trophy, keepsake and aura on a lucky roll, nothing on
  an unlucky one, and counts the miss;
- the limit on bad luck makes a reward certain;
- the sidegrade is no stronger than the best shield;
- a quest's real "report" talk hands over its title once, and a story chapter its keepsake.

Load tests were off-limits tonight, so no bot kills a real monster for a drop. That stays a test for the next load-test
window (open roadmap task).
