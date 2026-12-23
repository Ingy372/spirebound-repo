# The first hours from a fresh character (2026-12-22, night)

Played by Claude with `tools/claude_play.py`, one move at a time, on its own test copy (raid copy, own ports and
database; no night-run testers). A fresh "Claude Climber", Arcanist, Normal rules, from the Arrival Yard to level 10
and the first weapon. Real time 23:15 to 01:05, with pauses to look things up; a Frenzy world event (half again the
experience) ran the whole time, so real pace is slower. Screenshots are local only (they hold Tibia sprites):
`.local/review/first-hours/`.

## What a new player meets, in order

| When | What happened | Verdict |
|---|---|---|
| First login | The outfit window opens, and a "Bot v8.0, status disabled" panel sits on the left (01) | confusing |
| First login | Large green and grey arcs circle the character all the time (02) | ugly |
| Yard | An Arbiter world message is drawn as white text over the character's head (03) | ugly |
| Guide Pell | Clear greeting and quest: three rats in the Old Granary cellar, and the cheese | good |
| Quest taken | A bounty line: "The ledger wants 38 Field Rat culled..." (singular "Rat") | small |
| Granary | The stairs down are hard to find in the timber house | slow |
| Cellar | The stair room is a safe zone; rats are in sight 7 tiles away, and every attack says "This action is not permitted in a protection zone." with no hint to step through the doorway (04) | confusing |
| Cellar | Rats come back so fast that a new player reaches level 5 with 48 cheese before leaving the "three rats" cellar | slow / odd |
| Gates 1-4 | Each closed gate says what it wants; `!spells` opens a clear window (06) | good |
| Gate 5 (Journal) | No hint: a script error and "You cannot use this object" (07). **Fixed, 77a4754e** | broken (fixed) |
| Journal | Opens on "Tonight": a wall of text and 17 tabs, the first and last cut off at the window edges (08) | confusing |
| Registrar Maelis | Ignored "hi" twice from two tiles away; answered once next to her. Her path and rules explanations are clear | confusing |
| The Proving | Ember strike on the rats, then Bramblejaw: works and teaches the heal | good |
| The Proving | "The loot you are trying to pick up is too heavy": the cheese from the cellar fills the bag (10) | confusing |
| Hearthgate | Arrival message names the next grounds and the way there (11) | good |
| Hearthgate | **Health and mana do not come back inside the town's safe zone**: 111/170 and 20/75 for over 10 minutes, after a relog too; outside the walls they came back within a minute | broken |
| Taskmaster Rhen | Lists all 30 tasks to a level-5 player, nothing marked for his level; the first that fits asks for 75 kills | confusing |
| Task window | Stays open over the middle of the screen after walking away from Rhen (12) | ugly |
| Banker Tolliver | Did not answer "hi" from the next tile until the client was restarted; then deposit and balance worked | broken (once) |
| Shops | Merchant Wenna does not buy loot (sends you to Osric, upstairs); Quartermaster Bryn sells potions and takes the bank's gold too | good |
| Level 9 | Three long messages at once (11 lines of chat), one says "experience comes slower" (13) | busy |
| Level 9 advice | **Every class is sent to the hardest ground of its level**: an Arcanist to Boar Meadow (a Vanguard ground). Died three times there in under 10 minutes; at Waspgrass Fields (the Arcanist ground, also in range) level 10 came in 5 minutes with no death | broken |
| First death | A kind, clear message: nothing lost below level 30 (14) | good |
| Later deaths | The engine first says "You lost 415 experience", then "You were blessed with Twist Of Fate, ... The Embrace Of Tibia, Hearth Of The Mountain..." (Tibia's own blessing names, and the engine's typo), and only 5 seconds later ours says it cost nothing (15) | broken (names rule) |
| Vesper | Greets, offers the six-stones quest (800 gold) and a list of 15 riddles at 750-3,000 gold to a player with 50 gold. Her free talk gave the fixed line because this test copy has no AI key (the rehearsal proved it answers with the key) | fine |
| Captain Dorrow | At level 10 the first weapon, put straight in the hand, explained well (16) | good |
| Arcanist supplies | The 5 starting mana potions were gone after 5 minutes of Sproutlings, 4 bought ones (224 gold) after 6 minutes of boars that paid about 50 gold. (The tester casts at every chance; a person casts less.) | watch |

Pace: about an hour of real play to level 10 and the first weapon. Level 15 is 27,000 more experience: about 80 more
minutes at the Arcanist ground, so level 15 lands near the 2.5-hour mark, slower without the Frenzy event.

## Causes found (2026-12-23, before any change)

1. **No regeneration in town: the engine, set off by us.** Canary (v3.6.1) lets food regeneration heal a player
   standing in a protection zone only when the player's daily-reward streak (the player's stored value
   `daily-reward` / `streak`) is at least 2 for health and 3 for mana; at 0 a safe zone heals nothing. Our login
   override (`server/core-overrides/scripts/creaturescripts/player/login.lua`) switches Canary's daily-reward streak
   off, because the Season Path replaces it, so the streak is never set and stays 0 for every player: no town, temple
   or depot ever heals. Outside the walls the same food regeneration works. No config setting changes this; a login
   script that sets the streak to 3 (health and mana in safe zones, none of the stamina, soul or double bonuses)
   does.

2. **Hunting advice: ours.** `SpireHunt.recommend(level)` took the hardest ground whose range held the level and
   never looked at the class.
3. **Death lines: the engine, at the moment of death** (Canary v3.6.1, `Player::death` in `player.cpp`). In order it
   sends "You are dead.", "You lost N experience.", "You died during PvE." and then "You were blessed with ..." with
   the names of the blessings the player holds, written out from the engine's own list of names (`Blessings` in the
   C++ code, so "The Embrace Of Tibia" and its "Hearth Of The Mountain"). Normal climbers below level 30 hold all
   eight blessings because our login gives them (`SpireDifficulty.youngBlessings`), which is what keeps their items.
   - "You lost N experience" named the engine's own loss because our rule ran in an event callback that only gets a
     copy of the amount. The engine's older `Player:onLoseExperience` gets it by reference and the engine takes what
     it returns, so the rule now runs there (fixed, see below): a spared climber reads "You lost 0 experience."
   - The blessing names cannot be changed from scripts or config: no script sees the line before it is sent, and the
     names are built into the program. **Engine patch needed** (not made): in `Player::getBlessingsName()`
     (`src/creatures/players/player.cpp`) take each name from the Lua `Blessings.Credits` table, or our own list, in
     place of `magic_enum::enum_name(bless)`, and give our blessings original names; or skip the "You were blessed
     with" line when a script flag says the blessings were given free. Without an engine patch, the only other way
     is our client rewriting the line before it shows (`client/modules`, a new text-message filter), which only helps
     players on our client.

## Ranked: what to fix before Jay plays this himself

1. **No regeneration in town.** A new player who goes back to rest sees nothing happen. Find whether it is the engine
   or ours, and make health and mana come back in safe zones as in Tibia. Claude; no decision needed.
2. **Hunting advice ignores the class.** Prefer the player's own class ground or a mixed one over another class's
   ground (`SpireHunt.recommend`, generated by `tools/gen_bestiary.py`). Claude; no decision needed.
3. **Death messages.** Hide or rename the engine's "You were blessed with..." list (Tibia names a player sees) and its
   "You lost N experience" line when our rules spared the player, or send our line at once. Engine message: may need
   a small engine patch. Claude; no decision needed.
4. **NPCs that do not answer.** Registrar Maelis from two tiles, Banker Tolliver from one until a relog. Reproduce
   (an open task window? the NPC channel?). Claude.
5. **The cellar's safe stair room.** Say "step through the doorway to fight" the first time a player attacks from it.
6. **Taskmaster list** shows only tasks near the player's level first; the first task asks for fewer kills.
7. **Task window** closes when the player walks away from the taskmaster.
8. Smaller: the bounty line's plural; the Journal opening on "Tonight" for a new player; the Journal's cut-off tabs;
   the bot panel and arcs at first login (check they show in Jay's own client before fixing); the cellar's rat respawn
   and cheese weight.

The Journal gate (5th gate) is fixed in 77a4754e.

## Fixed (2026-12-23, commit 7216841f and after)

1. Towns heal: every player's daily-reward streak is set to 3 at login (`scripts/spirebound/town_rest.lua`).
2. Hunting advice by class at every level 1-40: own class ground, then training or mixed, another class's ground only
   when nothing else fits; group grounds last (`tools/gen_bestiary.py`, `!hunt`, level-up advice, 52 NPCs).
3. The death message names the real loss ("You lost 0 experience" for a Normal climber below 30): the loss rule runs
   in the engine's `Player:onLoseExperience`. The blessing names need the engine patch above (not made).
4. NPCs not answering: retested after fcd358a1 (see the in-game checks).
5. The cellar doorway says once that it is still safe; a rat leaves no cheese for someone carrying 3 or more; the
   taskmaster lists the tasks for the player's level first and names each task's levels; the task window closes when
   the player walks away; the bounty line uses the plural; the Journal opens on "How do I" below level 10 and its
   tabs wrap onto two rows. Left for Jay's own client: the bot panel and the arcs at first login.

