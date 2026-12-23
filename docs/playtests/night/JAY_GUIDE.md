# The self-playing testers: a guide for Jay

*Written 2026-12-22. Nothing is running as of tonight: you said to run no testers until you have looked, so none will start until you say so.*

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

## The rules a tester follows

- **Where it hunts:** the grounds the hunting guide lists for its level, its own class's grounds or open ones. It tries every ground that fits once, then goes back to the one that gave the most experience an hour. A quest that names a ground comes first.
  - Two deaths on a ground within an hour: it stays away from there for 45 minutes.
  - More than three deaths there within an hour: it never goes back that run.
  - No progress for 30 minutes: it tries other content.
- **Shopping:**
  - The first trip buys a set amount: the Vanguard 25 health and 8 mana potions; the Ranger 20 health, 15 mana and 300 arrows; the casters 4 health and 70 mana; everyone 4 hams.
  - After that it buys what the last trip drank, plus a quarter. That is new tonight, after the level 28 run showed testers running dry.
  - It never buys more than it can afford or carry; it keeps room for loot.
  - The casters buy mana first.
- **In a fight:**
  - It casts its best spell for the moment: an area spell on a crowd, its strongest single spell otherwise.
  - It heals with spells (the Vanguard below 50% health, the Ranger below 60%, the casters below 65%).
  - It drinks a health potion lower down (the Vanguard at 35%, the Ranger at 45%, the casters at 30%).
  - The casters keep a mana shield up.
  - The Ranger and the casters step back when two or more monsters are next to them.
  - It backs away when it is losing.
- **When it leaves a hunt and goes to town:**
  - its potions are nearly gone (health potions for fighters, mana potions for casters);
  - its bag is nearly full, or it is carrying too much;
  - it is low on arrows;
  - it is carrying loot worth 1,500 gold or more;
  - it died.

  In town it sells its loot, banks its gold, and buys supplies.
- **On death:** below level 30 the young climbers' blessings keep its items. From level 30 it buys the five blessings from Priest Odran (10,000 gold) before hunting, and again after every death.
- **In a party (the boss fights):**
  - The Vanguard holds the boss and the others fight from range.
  - The Mystic heals first, keeping the tank above 80% and the others above 70%.
  - Everyone steps out of a boss's warning marks.

## Known weak spots as of tonight

1. **The level 28 run:** 23 of its 24 deaths came with no potions left. The new shopping and the leave-when-nearly-out rule are meant to fix this. Neither has been played yet.
2. **The casters lose a lot of gold** on mana at level 28: about 5,000 to 6,000 gold an hour hunted, drinking about 14 mana potions a minute while fighting. It isn't settled yet whether that is the testers drinking too eagerly or the game's prices. Your rule (Q154) is that some loss is fine "as long as the burn isnt ridiculous".
3. **The party fixes are written but not played yet:** the healer heals first, the warning marks are seen and stepped off, and the Ranger no longer walks into the boss from a corner. This client can't see the red smoke on the floor, so the server whispers the marked tiles to the test characters only.
4. **A few places the testers get stuck:** a corner of The Fallen Bastion and one of The Old Quarry. Weaponsmith Garrick sometimes doesn't make the next weapon tier.
5. **New tonight:** the stop button now stops a party run too. Before, it only stopped a band run.
