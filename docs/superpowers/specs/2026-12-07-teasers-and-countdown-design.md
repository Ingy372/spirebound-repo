# Floor 1 teasers and the Stair Camp (roadmap FU2 and FU3)

2026-12-07. Claude's design (Jay can veto any of it), from the lead session's brief and Jay's wish that players feel
"come on guys we have to hurry and push to the next floor so we can....". Floor 1 only: nothing from Floors 2 and up
is built or switched on, only hinted at.

## 0. Where the tower stands (what the keepers react to)
There is no calendar on the Axe-Lord (Jay, Q13: "no set day when the boss doors open. its upon players being ready").
So the three server-wide stages are read from the floor record (`Floors.get(1)`):
- **sealed:** the Gate Hound has never died; the labyrinth is shut.
- **unsealed:** the Gate Hound has died once (`fieldBossDeadAt`), the labyrinth is open, the Axe-Lord stands.
- **beaten:** the Axe-Lord's first kill (`bossDeadAt`). In the story this opens the stair; in the build, Floor 2 stays
  as it is today (Jay paused Floors 2+).

## 1. FU2: four closed establishments in Hearthgate
Each keeper is a real NPC (`npc/keeper_*.lua`), talks in character, names the floor that brings their trade, and has
lines for the three stages. Each has **one errand** a Floor 1 player can do now, paid with a **keepsake** (a title,
never power), and reacts when shown "their" teaser item.

| Establishment | Keeper | Waits for | Errand (once per character) | Keepsake |
|---|---|---|---|---|
| The empty stable | Stablemaster Odell | mounts, Floor 2 | bring 10 pieces of ham ("to keep the stalls smelling like a stable") | title *Stablehand of Hearthgate* |
| The boarded-up kennel | Kennelwarden Isla | pets, Floor 3 | bring 5 wolf paws (Meadow Wolf drop) she keeps for "the first litter" | title *Friend of the Kennel* |
| The harbour office with no boats | Harbour-master Corlo | boats, Floor 4 | bring 3 rope belts (bandit drop) for mooring lines | title *Dry-Dock Sailor* |
| The cold forge | Forgemistress Brannagh | the great forge, Floor 6 | bring 10 iron ore (Burrow Mole drop) to "keep the forge from forgetting what iron is" | title *Keeper of the Cold Forge* |

Keepers say what their floor will bring, so after one talk a new player can name it (FU2's "Done when").

**Placement.** NPCs on Floor 1 are placed by the map builder (`maps/floor1_story.py` and friends), which another session
holds. The keepers and the quartermaster are ready but not on the map: the exact request (where each stall stands, its
look, the NPC's tile) is in the shared notes as `fu2-map-request.md` and was sent to the map session. Until then they
are reachable only through the tests and a GM summon.

## 2. FU2: four rare drops that cannot be used yet
New items (renamed placeholders until their own icons exist; requests in `ART_REQUESTS.md`), made by
`tools/gen_teasers.py` (`data/item_renames_teasers.json`, `lib/spirebound/teasers_data.lua`):

| Item | Placeholder | From | Look text says |
|---|---|---|---|
| strange warm egg | 4839 | Burrow Mole (dug up in the Burrow Hills) | it is warm and something inside taps back; a kennel would know |
| lump of star-iron | 5888 | Field Shardling (the Shard Fields) | no forge on this floor burns hot enough to work it |
| oversized bridle | 12308 | Bandit Captain (stolen from a caravan) | far too large for any horse in Hearthgate |
| sea-chart of unknown water | 24947 | Bandit Crossbowman (Smugglers' Ridge) | charts water that is not on this floor |

- **Rate:** about one per 8 hours of hunting the source's ground (chance per kill = 1 / (8 h x the economy model's kills
  an hour), `tools/balance.py --check` keeps it between 4 and 20 hours). Dropped into the body by script, owner only.
- They **trade** (ordinary items), **sell for nothing** (no NPC buys them; the check makes sure), are **recorded in the
  Arbiter's ledger** (`noteContent(..., "teaser", name)`), and the right keeper reacts when shown one ("show egg").
  A character who has shown a keeper their item gets one line of extra story; nothing is taken.

## 3. FU3: the Stair Camp
From the season's start until the Axe-Lord's first kill, every Floor 1 player can help the **Stair Camp**, a
server-wide effort run by **Quartermaster Reyne** (`npc/stair_quartermaster.lua`). One bar for the whole server.

**Three ways to add (points):**
- **Supplies** handed to the quartermaster: ham 2, meat 1, health potion 2, mana potion 2.
- **Shards for the camp forge:** rough Hearth Shard 5, cut 15, flawless 40.
- **Scouting:** the labyrinth (three levels) is split into 12 sectors a level, 36 in all. Sectors a character really
  walks (checked every 2 seconds) are noted; "report" to the quartermaster turns today's new sectors into 3 points each.
  The labyrinth opens with the Gate Hound, so scouting is the "unsealed" stage's job.

**Fairness:** level 8 or more; **a daily cap of 120 points per character and 180 per account** (alts on one account
share it, bots get little); hand-ins over the cap are refused before anything is taken; points never buy anything.

**Target:** 2,400 points (milestones at 800, 1,600, 2,400). Four active players fill it in about five days; a GM can
set it (`/camp target N`) for a smaller test. Question for Jay: Q141.

**Milestones** are announced by the Arbiter in its own voice, and each readies a benefit that switches on for
everyone **on opening day** (the Axe-Lord's first kill), for 48 hours:
1. **Stocked (800):** every climber level 8+ may collect one Stair Ration (10 health potions and 10 mana potions) from
   the quartermaster during the 48 hours.
2. **Charted (1,600):** +10% experience on Floor 1 for 48 hours.
3. **Forged (2,400):** the camp forge lights two of Hearthgate's Beacon bowls for 24 hours in the camp's name.

**Keepsake titles** by a character's total, paid on opening day (offline players get theirs at next login):
*Stair Camp Hand* (30+), *Stair Camp Stalwart* (150+), *Stair Camp Mainstay* (400+).

**Where it shows:** the quartermaster's talk ("camp"), `!camp`, the Journal's quests tab (a text bar), and the notice
board beside the quartermaster's tent (in the map request; a board's look text shows the same bar).

**If the Axe-Lord falls before the bar is full:** the milestones reached pay out, the rest are lost. Pushing early
or preparing longer is the players' choice.

## 4. Tests (in-game, `scripts/spirebound/tests/`)
- each keeper's talk at the three stages, the errand (refused without the items, paid once with them), and the
  reaction to its teaser item;
- each teaser obtained from its real source: the source monster is spawned, killed through its real death event,
  and the item is in its body (chance forced to 1 for the test only);
- the Stair Camp from empty to full: hand-ins through the quartermaster's talk, the daily and account caps, an attempt
  to over-contribute (refused, nothing taken), scouting from walked sectors, the three milestones, opening day
  switching the benefits on and paying the titles.
