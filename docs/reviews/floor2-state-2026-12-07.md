# Floor 2 (Highrest Highlands): where it stands, 2026-12-07

Asked by the lead session after Jay reopened Floor 2 ("start work on the 2nd floor. you do any planning and then pass
work off to sessions of opus or sonnet if the task is simple enough"). A read-and-look audit: nothing was changed,
no server was started, no client opened. Pictures are on Jay's PC only: `.local/review/floor2_audit/`.

The map was drawn from the last commit (45047233) with `tools/board.py snapshot`, because another session is editing
`maps/layout_floor.py` (MR1) right now. MR1, RV4, AD8 and the R13b walk are in that session's hands; this report only
records where they stood.

## The verdict

Floor 2 is a working skeleton, not a place. A party that kills the Axe-Lord today would arrive in a grey cobbled box
with nine empty rooms and seven nameless NPCs ("Banker of Highrest", "Priest of Highrest"), on a flat green field with
dirt blotches and no cliffs, herds or mesas, and would hunt in eight grounds that all share Floor 1's old "four loops
on a cross" layout. What is real: the eight grounds follow the floor recipe, seven of the ten monsters have Jay-approved
art of their own, Floor 2's weapons, upgrade shards and house prices exist, the path choice fires on arrival, the boss
chain (field boss, labyrinth, floor boss, way to Floor 3) works end to end as a generic version, and the Underkeep's
Wing 2 (under Hearthgate) is a real dressed dungeon. Measured against Floor 1, roughly a fifth of what a player meets
is finished; the town, the landmarks (Pass, labyrinth, boss hall, apex), the story, the secrets as places, the economy
model, the testers and everything Floor 2 alone promises (mounts, its own manor and estates) are still to build. The
finished-place checker, which reads zero on Floor 1 for bare stretches and shared plans, finds 20 bare stretches,
74 straight outlines and 6 shared cave plans on Floor 2.

## The checklist: what Floor 1 has, and what Floor 2 has

Words used: **Finished** (as good as Floor 1's), **Built** (works, but plain or not yet tested on a real character),
**Generated** (written by `tools/gen_floor_content.py` into `lib/spirebound/floor_content.lua` or `npc/floor2_*.lua`
from a template every floor shares), **Placeholder** (stands in, will be replaced), **Missing**.

| What a player meets | Floor 1 (from the repo) | Floor 2 today | Shown by |
|---|---|---|---|
| **Town and its buildings** | Hearthgate: hand-planned town, market, inns, halls, dressed interiors, upper storeys (`maps/hearthgate*.py`) | **Placeholder.** One 90 x 70 cobbled rectangle with a wall, a temple box, a depot box, three shop boxes, six house boxes. Inside the shops: nothing. The east-west road runs straight across the cobbles. | `maps/layout_floor.py` lines 39-86; `01_town_z7.png`, `02_town_roofs.png` |
| Temple and priest | Hearthgate temple, Priest, blessings | **Generated.** Marble box, five statues, "Priest of Highrest" (heal, blessings) | `npc/floor2_priest.lua` |
| Depot | Depot hall with lockers and mailbox | **Placeholder.** Four lockers in a wooden box | `layout_floor.py` |
| Bank | Banker, branch banker, mansion banker | **Generated.** "Banker of Highrest" | `npc/floor2_banker.lua` |
| Shops | Weaponsmith, armorer, alchemist, fletcher, tailor, runewright, junk trader, merchant, quartermaster, baker, florist... | **Generated, thin.** Quartermaster (potions, arrows, bolts, spears), Merchant (rope, shovel, rod, worms, ham), Outfitter (only buys Floor 2's loot) | `npc/floor2_quartermaster.lua`, `_merchant`, `_outfitter` |
| Waycrystal seller | Runewright sells the Amber crystal (Floor 1) | **Missing.** The Verdant Waycrystal (Floor 2, 730 gold) is defined but no NPC anywhere sells it | `lib/spirebound/crystals_data.lua`; `npc/hearthgate_runewright.lua` sells only Floor 1's |
| Taskmaster | Hearthgate taskmasters | **Generated.** Taskmaster Doral, 10 Floor 2 tasks | `layout_floor.py` `TASKMASTERS`; `lib/spirebound/tasks_floors.lua` |
| Named townsfolk with a voice | About 25 (Guide Pell, Innkeeper Roan, the crier, lamplighter, child, minstrel, porter, guard...) | **Missing.** Every Floor 2 NPC is "<job> of Highrest" with one greeting line | `server/data-spirebound/npc/` |
| Houses | Six varied house plans, longhouses, upstairs (`maps/house_plans.py`) | **Placeholder.** Six identical one-room 9 x 8 boxes "Highrest House 1-6" with an oven; prices are right (`house_ladder.lua`: 39,000 / 77,500 / 160,000) | `layout_floor.py` line 84; `lib/spirebound/house_ladder.lua` |
| Estates and gold mansions | The Estates of Hearthgate, six estates, two gold mansions (`maps/estates.py`) | **Missing** | |
| Spire Manor | Four-storey manor, guest houses, boss room (`maps/manor.py`) | **Missing.** Only its price is set (8,500 Spire Coins, DESIGN 7.6) | |
| Paid houses on sale 24 h after the floor opens (HB9) | (not needed: Floor 1 opens at launch) | **Missing** (needs Floor 2's estates first) | `ROADMAP.md` HB9 |
| Floor Beacon | Four bowls east of the Monument | **Built.** Four fire bowls and a sign by the temple door; `beacons.lua` knows the Mesa Wyrmling | `layout_floor.py` lines 54-57 |
| Story quests and the story | 19 Floor 1 quests; the First Climb story through ruins, quarry, watchtower, Axe-Lord (`maps/floor1_story.py`, `maps/stories.py`) | **Generated.** Three kill quests ("Thinning the Herd", "Clearing the Road", "The Elite") and two side quests ("The Hornbreaker's Due"). The First Climb's last page says they went on to the Highlands; nothing on Floor 2 picks that up | `floor_content.lua`; `lib/spirebound/quests.lua` lines 55-65 |
| Perk choice from the story | (Floor 1's) | **Generated.** Field Medic or Deep Reserves | `tools/gen_floor_content.py` `PERKS` |
| The Chronicle | Chapters 1-2 on Floor 1 | **Built.** Chapter 3 counts "Stand on Floor 2" | `lib/spirebound/chronicle.lua` line 44 |
| Path choice on first reaching Floor 2 | (the trainers live in Hearthgate) | **Built, never seen on a real arrival.** A letter arrives on reaching Floor 2 and sends the player back down to Hearthgate for the Path Trial | `scripts/spirebound/calling.lua`, `lib/spirebound/style.lua` |
| Hunting grounds with gates | 15 grounds, 8 party caves, each its own shape after the map detail pass | **Built.** 8 walled grounds and 4 party caves on an easy-to-hard ladder that follows the recipe (training, four class grounds, two mixed, one group). All are Floor 1's older template: a square hedge with four loops on a cross. The client walk (R13b) has not passed yet | `maps/floor2_plan.py`; `10_`-`17_*.png` |
| Apex spawn | The Old Watchtower: fort, keep, cave, rope spot | **Placeholder.** Two nested walled squares on stone floor with fir trees growing on the stone; three spawn points; the "rope" is a teleport to an empty 40 x 40 cave | `layout_floor.py` lines 125-137; `20_apex_z7.png`, `21_apex_cave_z8.png` |
| Monsters with their own art | All Floor 1 monsters have our own art | **Mostly finished.** 7 of 10 own looks (Grazer, Strider, Ridge Cat, Blight Wasp, Cutthroat, Herd Bull, Stonehide Bull). Borrowed Tibia looks: **Mesa Wyrmling** (apex), **Horn Brute** (field boss), **Crowned Aurochs** (floor boss). Corpses are Tibia's | `tools/gen_monsters.py` `OWN_LOOKS` |
| Monster behaviour | Each with habits, tricks, elites, roamers | **Built.** Each camp monster has one trick; Floor 2's twist (herds flee when hurt and come back) is in. Stats come from a formula; ordinary monsters were cut to 60% after a test death | `gen_monsters.py` `TRICKS`, `TWISTS`, `HUNT_DAMAGE` |
| Elites and rare roamers | 6 named elites, 4 roamers, 8 Dusk elites | **Placeholder.** One elite kind (Herd Bull), no roamers | `tools/balance.py` `HABITS` |
| Trade materials from every monster | Every Floor 1 monster drops a material the crafters use | **Missing.** Floor 2 monsters drop coins, potions, three Tibia armour pieces and Highland Shards (upgrade tokens). No hides, horns or stings, no recipes | `monster/floors/f2_horned_grazer.lua` |
| Small game on the open land | Hares, fawns, hens, squirrels (`maps/small_game.py`) | **Missing** | |
| Field boss and the Pass | Gate Hound: hand-scripted fight, designed hall | **Placeholder.** Horn Brute with the shared "stomp" pattern; the arena is a 24 x 20 walled dirt box with trees inside it; the corridor to the maze can be walked round (MR1, being fixed now) | `scripts/spirebound/bosses_floors.lua`; `30_pass_z7.png` |
| Labyrinth | Three-level labyrinth with a garrison, sectors and scouting | **Placeholder.** Three machine-made mazes (ground level, z6, z5) in the open air, joined by teleports, one Stonehide Bull spawn per level | `layout_floor.py` lines 139-176; `31_`-`33_maze_*.png` |
| Floor boss and the unlock | Axe-Lord: three phases, his hall, the Stair Key, first-kill credit | **Placeholder, wired.** Crowned Aurochs with the shared "charge" pattern in a bare 30 x 24 room; first kill, credit, the "Hornbreaker" title, the announcement and the way to Floor 3 all work generically | `bosses_floors.lua`; `34_boss_room_z4.png` |
| Ascension (WA6) | | **Missing** (switched on with the Floor 2 boss) | `ROADMAP.md` WA6 |
| Secrets and riddle hints | 13 secrets, each a real place (`maps/hidden_places.py`), riddles only | **Generated, not real places.** 12 named secrets whose trigger is a bare cleared tile in open grass. Their hints name things the map does not have ("the cracked flagstone in Highrest square", "the third plank of the rope bridge", "the stall behind the barn", "the bone chime") and give directions, not riddles (AD8) | `floor_content.lua` lines 9-20; `layout_floor.py` lines 186-199 |
| Fishing | River, ponds, spots, a fish list, cooking | **Generated.** Seven fish and a legendary (Old Hornback). The only water is one 26 x 14 rectangle, and fir trees stand in the water | `floor_content.lua`; `40_lake_east.png` |
| Hidden dungeon | Underkeep Wing 1 | **Built.** Underkeep Wing 2 (under Hearthgate, a cistern wing with the Drain Matron) opens with Floor 2; its Vault Rats and Chain Ghouls borrow Tibia looks. Floor 2's own hidden side dungeon at the apex (DESIGN 3.5): **Missing** | `maps/layout_floor1.py` lines 733-770, `maps/underkeep_dress.py` |
| Evening events | Dusk writs, Dusk elites, Floor 1's last levels | **Missing** for Floor 2 (world events like the Frenzy know the Mesa Wyrmling) | `lib/spirebound/dusk.lua`, `scripts/spirebound/events.lua` |
| Teasers and the push to the next floor | Four keepers, four rare finds, the Stair Camp | **Missing** for Floor 3. Note: Floor 1's stable keeper already tells players "Floor 2 brings the mounts" | `lib/spirebound/teasers.lua` lines 31-40 |
| Gear tiers and weapons | Floor 1 weapons, tiers, qualities, familiarity | **Built.** Ten Floor 2 weapons, Highland Shards, familiarity, the Climber's shop pair. Melee attack values still borrowed (RV4, being fixed now). Pictures are Tibia items | `tools/gen_gear.py` lines 69-80, `lib/spirebound/gear_data.lua` |
| Economy tables | `tools/gen_economy.py` and `ECONOMY.md` model every ground and class | **Partial.** One row in `tools/balance.py` (targets and house prices). No per-ground model, no supply check per class (J5b) | `BALANCE.md` |
| Lighting | Lamps on every road and street (`maps/lighting.py`) | **Missing.** The lighting pass runs on Floor 1 only; Highrest and its roads are dark at night | `maps/lighting.py` lines 1-13 |
| Self-playing testers | Tester rules and coverage for Floor 1 | **Missing.** `coverage.json` marks the seven Floor 2 NPCs "not open"; no rules. One autopilot route exists (`r13b_floors23.json`) | `tools/nightrun/coverage.json` |
| Mounts | | **Missing entirely** (no code, no art, no design) | `ROADMAP.md` FU1 |
| The floor's theme | Meadows, river, windmills, ruins | **Missing.** DESIGN 3.1 says "cliffs, herds, bone mesas". The floor is flat grass with dirt patches; nothing rises, no herds roam the open land, no bones, no mesas | `00_whole_floor_z7.png` |

## The map, picture by picture

All in `.local/review/floor2_audit/` (local only). Measured against the map quality rules in `CLAUDE.md` and the
standard in `docs/reviews/floor1-map-review-2026-12-06.md`.

- **Whole floor** (`00_whole_floor_z7.png`). Reads as a diagram: grey and green squares on a flat lawn, one
  rectangle of water, straight roads. Grass everywhere with scattered firs and 25 blotches of dried grass. No relief
  (no cliffs or raised mesas), no river, no landmarks between the grounds, no herds. The tree border round the edge is
  a straight line 294 tiles long. *Rules broken:* flat stretches wider than a screen, long straight natural outlines,
  every place a box.
- **Highrest** (`01_town_z7.png`, `02_town_roofs.png`, `03_town_temple_close.png`). One cobbled rectangle, a straight
  wall, nine plain buildings in two rows, bare rooms (depot: four lockers; shops: nothing but an NPC), six identical
  houses. The dirt road is drawn over the cobbles and passes the temple door. Roofs are there. *Broken:* empty boxes,
  no room with a purpose, no street plan, unlit. The checker counts six bare cobble stretches inside the walls, the
  largest 111 x 51 tiles.
- **The eight grounds** (`10_f2_downs_z7.png` to `17_f2_canyon_z7.png`). Hedges are well dressed (mixed trees,
  bushes, boulders, flowers) and trails wind a little, but every ground is the same square with four oval loops
  hung on a cross of trails, rotated or mirrored. A Tibia veteran sees the stamp in one minute. Grazing Downs and
  Strider Flats, either side of the town, look like one ground copied. Their straight hedge faces make up most of the 74 straight
  outlines. *Broken:* shared plans (to the eye, though the checker's ground comparison does not flag them), straight
  natural outlines.
- **The four party caves** (`13_`, `14_`, `15_`, `17_*_cave_z8.png`). The same ring of corridor round a centre room,
  bones scattered. The checker flags all six pairs as one plan (70-77% alike).
- **The apex, the Mesa Wyrm's Roost** (`20_apex_z7.png`, `21_apex_cave_z8.png`). A square in a square of brick wall,
  stone floor, fir trees growing out of the stone (the open-land scatter was not kept off it). The cave below is a
  bare 38 x 38 room. Nothing of a roost, a wyrm or a layered spawn.
- **The Pass** (`30_pass_z7.png`). A walled dirt box with trees inside the boss arena and a straight path north.
- **The labyrinth** (`31_maze_z7.png`, `32_`, `33_`). A machine maze in the open air on the lawn, exactly what the
  Floor 1 review called F2 ("an open-air maze standing in a field").
- **The boss room** (`34_boss_room_z4.png`). One floor colour, four walls, the stair chamber at the top. The bare-room
  finding F1 from Floor 1, again.
- **The lake** (`40_lake_east.png`). A perfect rectangle with fir trees standing in the water.
- **Roads**. The east-west road leaves town and stops in the grass at two ground spurs; the north road ends at the
  Pass. Nothing else on the floor is reached by a road (no village, landmark or camp).

**`tools/finished_check.py`.** It checks Floor 1 only, so the same three rules were run on Floor 2's area with a
scratch wrapper (no tool changed). Floor 2: **20 bare stretches, 74 straight natural outlines, 6 shared plans** (all
caves). Floor 1 for comparison, same commit: 0 bare, 31 straight, 0 shared. The full list is in
`.local/review/floor2_audit/finished_check_floor2.txt`. The bare stretches are the open lawn between grounds (largest
48 x 59), the town's cobbles, the boss room and the apex cave.

## The balance check

`python tools/balance.py --check`: **all checks pass** (no file changed). Floor 2's lines:

- Levels 35-60, about 216 kills an hour, 39,559 base experience an hour, 11,000 gold an hour, 1,282 gold of supplies,
  14.0 hours to climb.
- **With the engine's rested bonus, the climb is 9.3 hours against the 14-hour target** (`BALANCE.md`: every floor
  is outside 15% once the bonuses are counted; the check does not fail on this line).
- **Gold jumps fivefold:** a hunter at the middle of Floor 1 makes about 2,236 gold an hour, at the middle of Floor 2
  about 11,000. House prices follow it (small house 39,000, gold mansion 780,000, grand mansion 1,450,000).
- **The experience stage jumps inside Floor 2:** 3x up to level 50, then 15x from level 51 (`server/core-overrides/
  stages.lua`). DESIGN 5.5 says "Levels 51+ get the same check when Floor 2 is planned (R10)"; that check has not
  been done. Levels 51-60 will pass about five times faster than 35-50.
- Waycrystal 730 gold; portal moves 2,750 to 165,000; Fortune Hall licence 88,000.

## What the design asks of Floor 2 that is not built at all

- **Mounts, tamed from the Highlands herds** (roadmap FU1: "Floor 2 mounts... Firsts stay cosmetic. Needs a design
  first"). No design, no code, no art. Floor 1's stable keeper already promises them in game.
- **The floor's own look:** cliffs, herds, bone mesas (DESIGN 3.1).
- **Highrest as a real town** with named people, varied buildings and a purpose for every room.
- **Floor 2's Spire Manor, estates and gold mansions**, and **HB9** (paid houses on sale 24 hours after the floor
  opens, with the free estate move once per opening). HB10's "guest refused at a floor not reached" also waits on this.
- **A hand-made field boss, labyrinth and floor boss** (Horn Brute, the labyrinth's garrison, Crowned Aurochs), like
  the Gate Hound and the Axe-Lord, and their art.
- **The apex as DESIGN 3.5 describes it:** easy outer layer, packed inner room, a semi-hidden rope spot to a deeper
  spawn, a hidden side dungeon.
- **Secrets as real places** with riddle hints (AD8 covers only the hints; the places do not exist).
- **Ascension** (WA6), switched on with the Floor 2 boss.
- **Floor 2's economy** (J5b): materials per monster, recipes, the per-ground burn-rate check.
- **The story's next chapter**: where the First Climb went in the Highlands.
- **Evening events, small game, lighting, the teasers and preparation for Floor 3, the Waycrystal seller.**
- **The path choice** is built, but its first-arrival trigger has only been tested with a GM stand-in, and the letter
  sends a player who just arrived back down to Hearthgate for the trial.

## Decisions that are Jay's and not yet made

These are listed, not decided. Where the design marks something as Claude's call, it is left out.

1. **Is Floor 2's unlock mounts?** FU1 is "Claude's first list, Jay can change any of it". The game already promises
   mounts on Floor 1, so a "no" also means rewriting the stable keeper.
2. **What a mount may give.** FU1 says "Firsts stay cosmetic"; a mount in Tibia gives speed, which is power. Speed,
   look only, or something between, is Jay's line.
3. **How long Floor 2 should last.** Jay set Floor 1 at 11-15 hours (Q30). Floor 2's target is 14 hours by the model
   but about 9 with the engine's bonus, and the 15x stage from level 51 shortens it further. The same kind of answer
   Jay gave for Floor 1 is needed before the stages are tuned.
4. **Whether Floor 2 must reach Floor 1's full standard before the friends test or launch.** The roadmap says
   "winning Floor 1 must not lead to a placeholder"; how much of the list above that means before the first boss kill
   is Jay's call on timing.
5. **Final look approvals** (Jay's final word on all art and maps): Highrest's plan, the three borrowed-look monsters,
   mounts, the boss halls.

## Suggested build order (work packages)

Each package names the files it owns, so separate sessions can run without touching the same files. Map packages share
one map build (`map-build` on the board) and `maps/layout_floor.py`; the lead adds one hook line per package to
`layout_floor.py` first (or they run one after another), and each package keeps its own new file.

**First, no build needed:** the lead takes decisions 1-4 to Jay (QUESTIONS.md, recommendations assumed) and writes the
Floor 2 plan from this audit.

1. **WP-A The Highlands land** (map, Opus, design-heavy). New `maps/floor2_country.py`; edits `maps/floor2_plan.py`.
   Relief (cliffs and mesas one level up, as Floor 1's rock grounds were done), a river or streams and a real lake
   with edges, bone fields, roads that end at something, the open land's landmarks. Done when `finished_check` shows
   no bare open land on Floor 2. Wait for MR1 to land first.
2. **WP-B Eight grounds and four caves of their own** (map). `maps/floor2_plan.py` ground shapes and a Floor 2 cave
   set (new file, not `maps/wilds.py`, which Floor 1 shares). No two grounds or caves sharing a plan; then the R13b
   walk again. After WP-A (same plan file).
3. **WP-C Highrest** (map, design-heavy). New `maps/highrest_plan.py` and `maps/highrest.py` (town, temple, depot,
   shops with interiors, varied houses), replacing lines 39-86 of `layout_floor.py`. Can run beside WP-A once the hook
   exists.
4. **WP-D The tower part: Pass, labyrinth, boss hall, apex** (map). New `maps/floor2_spire.py`. Designed arena,
   a covered labyrinth with rooms and dead ends, a boss hall with a fight layout, the layered Roost and its hidden
   side dungeon. Beside WP-C.
5. **WP-E Floor 2's people and story** (content, Opus). New `tools/gen_floor2_content.py` (or a Floor 2 branch of
   `tools/gen_floor_content.py`) and new `server/data-spirebound/npc/` files: named townsfolk, the Runewright selling
   the Verdant crystal, story quests that continue the First Climb, the perk choice. Needs WP-C's NPC spots.
6. **WP-F Secrets as places** (map + content). New `maps/floor2_hidden.py`; the 12 secrets built where their riddles
   point; finishes AD8 for Floor 2. After WP-A and WP-C.
7. **WP-G Bosses and monsters** (server). New `scripts/spirebound/bosses_floor2.lua` for Horn Brute and Crowned
   Aurochs, the labyrinth garrison and an elite or two in `tools/gen_monsters.py`, materials on every Floor 2 monster.
   Independent of the map. RV4 is already being done by the leftovers session.
8. **WP-H Economy** (tools). J5b: a Floor 2 section in `tools/gen_economy.py`, materials and recipes, and the stage
   check above level 50 in `tools/balance.py` and `stages.lua` once Jay answers decision 3. After WP-G's materials.
9. **WP-I Art** (art session, `art/` only). Mesa Wyrmling, Horn Brute, Crowned Aurochs, Floor 2 small game, then
   mounts. Builds and stops; the lead checks before Jay sees anything.
10. **WP-J Mounts** (server + client, after Jay's answer to decisions 1-2): design spec, then
    `lib/spirebound/mounts.lua`, taming on the herds, the stable keeper's lines.
11. **WP-K Houses** (map + server). Floor 2's estates, gold mansions and manor (`maps/estates.py`-style new file),
    HB9 and HB10's floor check. After WP-C.
12. **WP-L Life and light** (map). Lighting and small game for Floor 2 (Floor 2 branches in `maps/lighting.py` and
    `maps/small_game.py`); evening events in `lib/spirebound/dusk*.lua`. Last of the map work.
13. **WP-M Testers** (`tools/nightrun/`). Tester rules and coverage for every Floor 2 NPC, ground, quest and boss, as
    each lands; `night.py selftest`. Runs alongside each package, never after all of them.
