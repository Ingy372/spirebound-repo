# PL2 by Jay's group rules: the Axe-Lord and the Horn Brute with four (night of 2026-12-22 to 23)

The lead's brief: with Rally Cry rebuilt (1b2fb5fe), fight the Floor 1 and 2 bosses by Jay's group rules. Those are:
the party forms and gets ready in the temple, the tank goes in first, and the healers keep the tank above 90%. Order:
the Axe-Lord with four at level 30, then with nine; then the Horn Brute and the Crowned Aurochs. For each boss: killed
or not, time, health left, deaths, tank damage a minute, healer mana, and whether it looks fair. No boss numbers
changed.

## How it was played

- **Server:** my raid test server (`tools/raid_server.sh`: its own folder, ports and database). Jay's live server and
  the night server were never touched, and at most 4 raid clients ran beside the night run's 4, at 10 frames a second.
- **Players:** `python tools/raid_play.py group-prep axe 4 30` makes four Pilots the night testers' own real player of
  level 30: health, mana, Armoury gear, purse, supplies and skills. Then `group axe 4 30` plays them with the night
  testers' own code (`tools/nightrun/party.py`):
  - the kit-up in the game (barracks weapon, quest rewards, weapon tiers: all four reached tier 4);
  - the temple trip (potions, blessings);
  - the party formed with shared experience, checked from every client;
  - leaving together, the climb through the labyrinth together, and the wait at the door for everyone and a full tank;
  - the fight, in rounds of a minute.
- **Two things set up before the run, not earned in it:**
  - the Pass is opened in the raid database, because kills by test accounts never open it;
  - each Pilot's Stair Key is opened with a test command (the Gate Hound and Ram pieces are skipped). The first run
    tried the Ram lap at level 30, all four died to Stonehorn Rams, and the Axe-Lord was never reached.

## Faults found and fixed tonight

1. **No tester tank had cast Rally Cry since it was rebuilt.**
   - Rally Cry's spellbook line became "Makes nearby monsters walk to you…". The testers recognised a taunt only by
     the old wording, so they filed it as "other" (its own count: considered 0, cast 0).
   - Fixed in 15fa692b. Then in c224d222 the testers learned to tell every spell by the game's own kind (taunt, heal,
     area spell, buff), written into the client's spell list. The spell-kit self-check now fails if any spell a tester
     class owns comes out as "other", or if a kind of spell is neither used nor set aside.
   - **Fights 1 and 2 were played without the taunt**: they are the no-tank baseline, not trusted for the tank
     question.
2. **The party could not reach the Pass.** My gathering put three Pilots on the gate's own row, which has no planned
   path. Each then tried one 200-tile walk from the temple and timed out. They now gather a row south of the gate.
3. **Setup was undone by a Pilot still in the game.** A Pilot whose client had just closed saved itself over the new
   level 30 when it logged out, and played at level 2. Setup now refuses while any Pilot is still in. The check reads
   the server log and the death table, because the database's online list lags.
4. **The Axe-Lord leaves his spawn point.**
   - After a restart he was found 11 tiles west of it. The night party's fight waits at the spawn point, sees nothing
     for two rounds and gives up (fights 4 and 5).
   - The raid run now walks the hall together until someone sees him (cdaeae89).
   - The night party's own fight has the same gap: noted for the testers' session.
5. **The raid server shut itself down at the daily 06:00 save** (06:05 after the warning). The live and night servers
   are started again by their own scripts; the raid server was not, and fight 8 was lost. A test server now stays up
   through the save (raid_server.sh).
6. **Nine Pilots jammed the Pass.** The Pass is three tiles wide: three rows of three lined up behind a tank walking to
   the gate's row, and the last Pilot never arrived. Rows now start south of the gate, and each row further back may
   stand a tile further off (141ff026).
7. **The Horn Brute's door spot had a walk planned for one Pilot of four**; the Arcanist stood 4 tiles short in both
   fights. The door spot is moved a tile (its walk is planned for all four).
8. **Floor 1 setup left Pilots on Floor 2.** After a Horn Brute run, setup for the Axe-Lord did not bring the Pilots
   home to Hearthgate. It now does (6a65ef40).
9. **The Ranger reached the Horn Brute with no potions.** The testers' Floor 2 town trip buys none, so the party left
   "not ready". Setup now gives each Pilot the boss trip's potions a real player brings, as it already did for the
   Floor 1 bosses.

## The Axe-Lord with four at level 30: results

The plan's figure (Jay's Q78, "Keep him a raid"): a raid of nine at level 30 kills him in about 140 s. Four are not
expected to kill him.

| Fight | Taunt | Trusted | Lasted | Boss left | Deaths | Tank damage a minute | Healer mana potions |
|---|---|---|---|---|---|---|---|
| 1 | no (fault 1) | baseline only | 11.3 min | 40% | 3: everyone but the tank, out of potions | 838 (ph1), 977 (ph2) | 95 |
| 2 | no (fault 1) | baseline only | 9.6 min | 50% | all 4 | 1,316 (ph1), 1,784 (ph2) | 100 |
| 3 | yes | **no**: Mystic and Arcanist not at the door | 4.3 min | 88% | 2 (boss reached the casters at the door) | 45 | 27 |
| 4 | yes | no fight: boss not found (fault 4) | – | – | – | – | – |
| 5 | yes | no fight: boss not found (fault 4) | – | – | – | – | – |
| 6 | yes | **yes** | 10.5 min | 21% | 3: everyone but the tank | 2,332 (ph1), 1,384 (ph2), 1,621 (ph3) | 85 |
| 7 | yes | **yes** | 3.4 min | 70% | all 4: the tank died first | 1,033 | 28 |
| 8 | yes | lost | – | – | – | – | – |

Fight 8 was lost at 06:05: the engine's daily save shut the raid server down on its way to the labyrinth (fault 5).

### Fight 6, per phase (the clearest trusted fight)

| | Phase 1 (100% to 60%) | Phase 2 (his guards, 60% to 25%) | Phase 3 (below 25%) |
|---|---|---|---|
| Time | 112 s | 400 s | 110 s |
| Damage dealt a second | 204 | 52 | 16 |
| Tank (Vanguard) | 2,332 taken a minute; 19 mana potions | 1,384 a minute; 26 health and 10 mana potions | 1,621 a minute; 17 health potions |
| Ranger | 29 a minute | 604 a minute; died | – |
| Arcanist | 11 mana potions | 78 mana potions | 14 mana potions; died |
| Mystic (healer) | 38 mana potions | 47 mana potions; died out of mana potions | – |

- **The taunt matters.** With the tank holding him, phase 1 went at 204 damage a second, against 72 and 86 in the
  baseline fights.
- **His guards still decide it.** Phase 2 (the Ruin Sentinels he calls at 60%) falls to 52 a second. The guards hit
  the back line, so the Ranger, then the healer, then the Arcanist die.
- **Supplies run out.** The healer carried 103 mana potions and ran dry about 8 minutes in. The Arcanist used 78 in
  phase 2 alone.

## The Horn Brute with four at level 45: results

Four Pilots at level 45 in Highrest with Floor 2 quest gear at tier 3; 36,000 health.

| Fight | Trusted | Lasted | Boss left | Deaths | Tank damage a minute | Healer mana potions |
|---|---|---|---|---|---|---|
| 1 | **no**: Ranger without potions (fault 9), Arcanist not at the door (fault 7) | 8 rounds, 9.6 min | 59% when the rounds ended (10% when the Pilots stopped fighting, 17 min in) | healer twice | 351 | 149 |
| 2 | **no**: same faults; stopped after 2 rounds to fix them | – | 90% | – | – | – |

- No trusted Horn Brute fight yet. Fight 1 dealt 32 damage a second for a party of four and killed no one but the
  healer. The tank stayed above 64% and drank 1 health potion: the Brute did not threaten the party.
- **The damage was low, and much of it is tester play.** The Ranger landed 2 hits in the whole fight. He kept stepping
  back from the Horned Grazers the Brute calls in, and lost sight of the tank. The tank's own hits were 63 against the
  Arcanist's 217.
- Too early to judge fairness; no numbers changed.

### The Axe-Lord with nine at level 30

**The game holds at most 8 players in a party** ("That party is full (8 players)"). A party of nine cannot form, so
no nine-player fight can be trusted by Jay's group rules. Q78's figure (nine at level 30 kill him in about 140 s)
assumes a party the game will not form: a question for Jay whether the cap rises or the raid plan counts eight.

The run on the morning of 2026-12-23 (10:38, after the tester fixes in 85197b42): eight in the party, the ninth (a
Ranger) outside it, so **not trusted**.

- **Killed** in 217 s, with no deaths. He started at 74%, still hurt from the earlier fights; the whole 60,000 at the
  same pace is about 4.9 minutes.
- Damage dealt: 95 a second in phase 1, 252 in phase 2 and 265 in phase 3.
- The first tank (Vanguard) took 1,264 a minute in phase 1 and 1,617 in phase 2, lowest 47%. The second tank took
  the boss in phase 3: 1,708 a minute, lowest 53%.
- Potions: 3 health potions in all, one each for the two tanks and a Ranger. The two healers drank 19 and 48 mana
  potions.
- **Would a real group of eight or nine at level 30 pass?** Yes: nine with full health kill him with no deaths, and
  the tanks never dropped below half. He is no wall for a full raid. Four can't kill him (21% left at best), as a
  raid boss should be.

Earlier tries: the first jammed in the Pass (fault 6, fixed), and the second was stopped on the way when another
test copy's clients put the PC over the 10-client cap. A third stood four Pilots in Highrest, left there by the Horn
Brute setup (fault 8).

### The Axe-Lord with seven at level 30 (14:46, after the party question)

Q188 is assumed (one party of eight), and seven were played because another session's clients held 3 of the PC's
10. The party was **ready by the rules**: formed, shared experience on, supplies and health topped up. One Ranger
froze in the labyrinth under two Ruin Archers' fire (a tester walk fault, passed to the night-run session) and never
reached the hall, so the fight is **not trusted** by the letter ("not at the door"). The six in the hall fought
anyway, read from the server log:

| | Phase 1 (100% to 60%) | Phase 2 (60% to 25%) | Phase 3 (below 25%) |
|---|---|---|---|
| Time | 109 s | 85 s | 100 s |
| Damage dealt a second | 219 | 226 | 145 |
| Tank (Vanguard) | 1,508 taken a minute, lowest 89% | 689 a minute | 0: the boss turned on the Arcanist |
| Arcanist | – | 82 a minute | 2,400 a minute, down to 6%, 3 health potions |

- **Killed from full health in 304 s (5.1 minutes), with no deaths in the hall** (the only death was the frozen
  Ranger, downstairs).
- Mana potions: the two healers drank 40 and 62, the Arcanist 69; the tank drank 16 mana potions and no health
  potion.
- In phase 3 the tank lost the boss and the Arcanist nearly died. Rally Cry holds for 6 s and the tank cast it only
  near the boss (the new rule), so the hold slipped once the boss moved.
- **Would a real group pass?** Yes, a party of six at level 30 that keeps its tank in front kills him in about five
  minutes. Jay asked for "about 8-10 level-30s" (Q78); at six to eight with full health he is **on the easy side of a
  raid**, not a wall. That is for Jay to judge alongside Q188; no numbers changed.

### The Crowned Aurochs with eight at level 55 (11:28, not trusted)

The plan asked for ten; eight is the largest party the game allows. The route goes through the Horn Brute and Floor
2's labyrinth.

- **The Rangers carried no potions they could see.** The database shows 40 health, 40 strong health, 30 mana and 30
  strong mana potions in each Ranger's backpack. But a tester opened its backpack only when no container at all was
  open, and a Ranger with its quiver open never did, so it counted 0 and drank none. It is fixed in 765d7c36 (the
  backpack is opened whenever it is not among the open containers); this run started before the fix. The same fault
  explains the Ranger's 0 potions in the Horn Brute fights above, so fault 9 was this, not a missing purchase.
- **The Horn Brute on the way: killed by the eight in about 3 minutes, with no deaths.** Nobody fell below 80% and no
  health potion was drunk. The party's own report says "not killed" because the Brute vanished at its death; the
  server log has the kill and its credit at 11:45:51.
- **No Aurochs fight.** One Ranger died in the labyrinth and came back at the bottom, so the run judged the party not
  in the hall and stopped. The seven in the hall had just started on the Aurochs: in 30 seconds he went from 100% to
  75%, at 908 damage a second. One Ranger took 3,470 a minute in that half minute; nobody died. At that pace eight
  would kill his 110,000 in about 2 minutes; a full fight is still to be seen.
- The ready check also found shared experience off for the whole party after the Horn Brute.

### The Crowned Aurochs with eight at level 55 (15:38): a game fault found, no fight to judge

The party was **ready by the rules** both times (in Highrest before the Horn Brute, and again before the labyrinth):
formed, shared experience on, every member stocked, the Rangers carrying 60 health and about 45 mana potions now
that they open their backpacks (765d7c36).

- **The Horn Brute on the way: killed by the eight in 125 s,** 274 damage a second, no deaths. For eight at level
  55 he is no obstacle; he is planned as the four-player field boss, so this says nothing against him.
- **All eight reached the Aurochs' door together, the tank at full health,** and fought him for five rounds. **He
  could not be killed.** In about 11 minutes his health never went below 65%, and his fight restarted six times,
  each time back to full.
- **Why: the hall's fight area misses where players stand.** His room is f2_boss_nw (2136,1011) to f2_boss_se
  (2163,1032). Players come up the stairs at f2_boss_exit (2150,1039), 7 rows south of it, and he walks out to fight
  them there (seen at 2143,1039). The server counts nobody in his room, and after 30 seconds with an empty room the
  fight resets and he heals. **A real party that fights him where it arrives meets the same thing.** The Axe-Lord's
  hall does not have this fault.
- **Recommended fix (a game change, not a number; for whoever holds the Floor 2 boss scripts):** make his fight area
  cover the whole hall down to the stairs (f2_boss_se to about y 1040), or hold him inside his room as the Axe-Lord
  is held. After that, an eight-player Aurochs fight can be judged.

## Tester play faults (fixed in 85197b42 for the client; the stock-up cap is the night-run session's)

- **The tank drank mana for area spells instead of health.** In fight 7 he went from full health to dead in about
  18 seconds and drank no health potion. Now, below half health with a health potion in the bag, nobody drinks a
  mana potion (they share the game's potion cooldown).
- **Rally Cry cast at the door, out of reach.** In fight 3 the tank cast it 28 times at the door, beyond its 3-tile
  radius. Now it is cast only with a monster within 3 tiles.
- **The Ranger backed away from the Horn Brute's calves** and lost sight of the tank (2 hits in a 10-minute fight).
  Now a ranged member in a boss fight steps back only from the boss, stays within 4 tiles of the tank, and walks back
  to where it last saw the tank.
- **Heavy mana potion use**: the Mystic drank 149 in one Horn Brute fight, from the 150 the party's stock-up bought.
  The night-run session is capping `party.stock_up` at what a real player of the level carries.
- The spell-kit self-test (`tools/nightrun/spellkit.py --selftest`) fails if any of the first three rules is lost.

## Is the Axe-Lord fair for four at level 30?

He is meant to be a raid boss (Q78), and four cannot kill him: the best trusted fight left him at 21%. That fits the
design. **Recommendation: keep his numbers.** The fight to judge is the nine-player one, still to be played.

## Evening (18:30 to 23:10): the boss rooms fixed, and the fights played again

**Boss rooms.** The Crowned Aurochs' fight area now covers his whole hall down to the stair landing, and he is put
back on his spawn point if he leaves it (993cd5dc). The Horn Brute's covers his basin from the tower's wall down to
the canyon's mouth, and he is held in it the same way (77ed2efa, 37474d30). In-game tests walk every open tile from
where players arrive. No boss numbers changed.

**Setup faults found and fixed (tools/raid_play.py).**
- Level-45 testers were given Floor 2 tier-3 gear, which needs level 46: the game did not count it as held, so all
  four fought bare-handed. Setup now gives the highest tier the level can wear (7eb14374).
- The party waited at the Horn Brute's spawn while he stood where an abandoned fight left him: it now walks his basin
  to find him (426c5c7d).
- A party that is not ready now stops the run (624fdc86); "shared experience off" is only a warning since the night
  testers' b2d9757a (the game switches sharing off by itself for idle members).
- A planted-run switch: `group <boss> <n> <level> --planted` (16d64c34).

**Tester faults found (fixed by the night-run session):** the tank spent all its mana on Rally Cry and never cast a
damage spell (c6bd659d); party members left the boss to the tank unless he stood within 1 tile of it (0a8ef49f).

| Fight | Result | Time | Deaths | Party damage a second | Trusted |
|---|---|---|---|---|---|
| Horn Brute, 4 at 45, fights 1-3 | 1 killed (14 min) | - | 0 / 2 / 0 | 42 / 34 / - | no: bare-handed (and fight 2 short of supplies, fight 3 never found him) |
| Horn Brute, 4 at 45, armed, fight 4 | killed | 215 s | 0 | 164 | yes |
| Horn Brute, 4 at 45, armed, fight 5 | 2% left, then lost | 227 s | 0 | 151 | yes until a charge carried him out of his area (fixed) |
| Horn Brute, 8 at 55 (on the way to the Aurochs) | killed | 3.4 min | 0 | - | yes |
| Crowned Aurochs, 8 at 55 | 85% left | 9.5 min | 1 (tank) | 29 | no: the seven others never joined (0a8ef49f) |
| Axe-Lord, 8 at 30, answering the new warnings, run 1 | 30% left | 654 s | 7 | 115, 36 | no: a healer had no Stair Key and was sent out |
| Axe-Lord, 8 at 30, answering the new warnings, run 2 | 8% left | 685 s | 8 (mostly phase 3) | 197, 69, 33 | yes |

**Readings.** The Horn Brute is easy for four armed level-45 players (about 3.5 to 4 minutes, only the tank under
pressure). The Axe-Lord on his new mechanics is too hard for eight at level 30 when they answer the warnings: phase 2
(Come Closer, then Whirl) costs two thirds of the party's damage, the enrage climbs, and phase 3 kills them. The lead
stopped the planted run until the mechanics are retuned.

## Still to play

- After the Axe-Lord is retuned: eight at level 30 answering the warnings, the same eight ignoring them (planted),
  then the Crowned Aurochs with eight at level 55.
- For Jay: Q188 (the party cap is 8; how big is a raid?).
