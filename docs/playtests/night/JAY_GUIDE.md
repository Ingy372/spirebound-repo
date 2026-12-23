# The self-playing testers: a guide for Jay

*Written 2026-12-22, updated the same night with your rules. Nothing is running: you said to run no testers until you have looked, so none will start until you say so.*

## What it is

Four test characters play Spirebound on their own, with no AI and no cost while they play:
- Pilot Dusk Vanguard
- Pilot Dusk Ranger
- Pilot Dusk Arcanist
- Pilot Dusk Mystic

Each one uses a real game client and does what a player does: it walks, buys, hunts, drinks potions, casts and banks. It cannot use any cheat, and it takes no shortcut a player can't take.

They play on their own copy of the server, the "night server", which has its own ports and its own database. Your game, your characters and your players are never touched.

After a run, a report is written from what the game recorded: deaths, levels, gold, every trouble the testers met, and where their time went.

## Watch one tester play (new tonight)

1. Close your own game client. The testers won't start while it is open.
2. Double-click **`windows\Watch-One-Tester.bat`**. This plays the Ranger. For another class, type this in a terminal:

   ```powershell
   windows\Watch-One-Tester.bat mystic
   ```

   (or `vanguard`, `arcanist`). The full command it runs is:

   ```powershell
   python tools\nightrun\night.py run --classes ranger --from-level 20 --hours 0.5 --no-precheck --watch
   ```
3. Wait about two minutes for the night server to start. The tester is then set to level 20 and gets a level 20 player's gear, about 5 minutes. A window opens on your screen at normal speed, and the tester logs in and plays for half an hour.
4. To stop early, double-click **`windows\Stop-Night-Playtest.bat`**. The tester logs out, then the report is written.

The watch option is new tonight and has not been tried yet, because no runs are allowed. If the window doesn't show or looks wrong, tell me what you saw.

## Start and stop a short run of all four

Normal night runs hide the windows off screen at 10 frames a second, so your PC stays light. Start one with:

```powershell
python tools\nightrun\night.py run --from-level 20 --hours 1
```

Add `--watch` to the end of that command to see all four windows. Stop it any time with `windows\Stop-Night-Playtest.bat`.

A run first checks itself for 15 minutes (the pre-check), unless you add `--no-precheck`. Opening your own game client also stops a run.

## Where the report lands and how to read it

- **`PLAYTEST_AUTO.md`** (top of the project) gives the short version of the last run.
- **`docs\playtests\night\<date>_<time>.md`** is the full report. Read it in this order:
  - **Can this run be trusted?** If this says "not fully", the reasons are listed.
  - **For Jay:** each class's level, deaths and gold, and the three worst problems.
  - **Band run:** hours played against the plan's hours for the same levels.
  - **Trouble list:** every problem, worst first, with a picture where there is one.
  - **Where the hours went** (at the end):
    - walking, in town, dead, on a ground, fighting;
    - kills a minute;
    - which ground each tester chose, against the plan's best;
    - every death: monster, ground, potions left, shield up or not;
    - gold earned against gold spent on potions.

## The rules a tester follows (your rules of 2026-12-22)

Every rule marked **(not yet played)** is written and passes its rule tests, but no tester has played it yet: you said no runs until you have looked. Watch-One-Tester will be the first time they are played.

- **Where it hunts** (unchanged; you said "ill leave that for you to decide"):
  - It uses the grounds the hunting guide lists for its level, its own class's or open ones, and tries each once.
  - After that it goes back to the best one: the most gold an hour while it is saving money, the most experience an hour while it is grinding (see Goals). A quest that names a ground comes first.
  - Two deaths on a ground within an hour keep it away for 45 minutes; more than three, for the rest of the run. A lost fight keeps it away for 20 minutes **(not yet played)**.
- **Shopping (not yet played):**
  - It fills its bag with potions up to what it can carry or what its gold and bank can buy, whichever comes first. A fifth of its capacity stays free for loot.
  - The split between health and mana potions follows what its own trips drank.
  - Weights are the game's real ones (a health potion is 2.7 oz), and its capacity is the one its own client shows.
  - It banks all its coins at every trip, and the shops take payment from the bank.
- **Loot (not yet played):**
  - The game's autoloot takes everything.
  - When the bag's spare room runs short, it leaves behind what the shops pay under 2 gold an ounce for.
  - Anything no shop has bought stays, since it may be a quest item.
  - It sells everything at every trip.
- **In a fight (not yet played):**
  - Every class heals by spell below 75% health and drinks a health potion below 50%. If it is below 75% without the mana for its heal, it drinks a mana potion first.
  - It stands and fights; the two-step back-off is gone.
  - It leaves only a fight that is really lost: low on health with no heal and no potion left, or low with a crowd on it. It then walks off that ground.
  - On one monster it casts its cheapest spell, a free skill first, and no spell once the monster is nearly dead. Its expensive spells are kept for crowds.
  - The casters keep a mana shield up.
- **Goals and town trips (not yet played):**
  - While its gold (purse and bank) is under the floor for its class and level, it is in the money phase. It hunts the ground that paid best, and only a full bag, its weight, or running low on potions ends a trip.
  - At or above the floor, it spends on the next thing on its list, then grinds: the best experience ground and the longest trips its potions allow.
  - If its gold falls under the floor again, it goes back to making money.
  - The floors and the list are a small table in the design (`docs/superpowers/specs/2026-12-06-night-run-playtesters-design.md`, section 15). Change any number there and I'll carry it into the testers. A level 30 Vanguard's floor, for example, is 15,000 gold.
- **On death** (unchanged; you said "fine"): below level 30 the young climbers' blessings keep its items. From level 30 it buys the five blessings from Priest Odran (10,000 gold) before hunting, and again after every death.
- **In a party (not yet played):**
  - The Vanguard tanking a boss casts Rally Cry, our taunt, the moment it is ready (every 4 seconds), and drinks mana for it.
  - The healers heal the tank below 90% before anything else, the others below 70%.
  - Nobody attacks the boss until the tank has been next to it for 2 seconds.
  - Everyone steps out of a boss's warning marks.
  - The Ranger never walks into the boss from a corner.

## Known weak spots as of tonight

1. **None of tonight's rules has been played yet.** The first run will show whether full bags and earlier healing stop the deaths. In the level 28 run, 23 of 24 deaths came with no potions left.
2. **The casters lose a lot of gold** on mana at level 28: about 5,000 to 6,000 gold an hour hunted under the old rules. The cheaper single-target spells should cut that. The new report table shows gold earned against gold spent per class and per hour, so we can judge it against your rule (Q154).
3. **What a class can carry:** the report now has a table per class and level showing capacity, worn gear, room left, potions carried, and how many minutes of fighting they buy. If a class can't carry enough for a sensible trip, that is a game finding I'll bring to you with the numbers.
4. **The warning marks:** this client can't see red smoke on the floor, so the server whispers the marked tiles to the test characters only.
5. **Map spots:** two loop points the testers couldn't reach (on The Fallen Bastion and The Old Quarry) now count as reached from 2 tiles away. The map itself is unchanged.
