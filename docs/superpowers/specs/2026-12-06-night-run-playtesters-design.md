# The night run: self-playing playtesters (2026-12-06)

Status: asked for and approved in outline by Jay, 2026-12-06. The details are Claude's calls (section 12, Q136).
Roadmap Step 4g, tasks PT1 to PT5.

## 1. What Jay asked for

- "im not satisfied with the play test system we have. i need to to upgraded so its closer to a real play tester."
- "if its going to cost something extra im not interested."
- "your play tests just take so long ... 5-6 hours passed and the amount of progress was not equal to the amount of
  usage that was burned."
- "make sure it uses and tests all systems the game has. make sure it uses the best appropriate spell, it heals,
  sells, uses potions and items available, gets better weapons when available. every factor that would effect xp per
  hour and how quickly a player could complete the first floor needs to be built into it."
- "check my computer and see if it could handle 4 clients running at once with no lag. if so, we will plan on it
  running all 4 classes every few nights."

## 2. Why the old playtests were slow

In `tools/claude_play.py` and `tools/grok_tester.py` an AI chooses every single move from a screenshot. A player makes
thousands of moves an hour; thinking about each one is slow and burns usage the whole time. A better model does not
fix that. The fix is to take the AI out of the playing and keep it for the reading.

## 3. The idea in one paragraph

Four test characters, one per class, play Floor 1 from a brand-new character to the Axe-Lord in four real game
clients, at real speed, through the real path, steered by plain rules with **no AI and no cost while they play**. A
watchdog writes down every sign of trouble with a picture. In the morning there is one short report. A Claude session
reads that report once (minutes of usage) and fixes what it found. Jay can also read the top of it himself.

## 4. Goals, non-goals, anti-goals

**Goals**
- Play the way a competent player would, using everything the game gives a player.
- Measure the real pace: experience and gold per hour by level and ground, and hours to finish Floor 1, per class.
- Touch every system a player can touch on Floor 1, and say plainly which ones it could not reach.
- Find where a player gets stuck, dies unfairly, is refused, or is left with no next step.
- Cost nothing extra and use almost none of Jay's plan.

**Non-goals**
- Judging fun, looks or feel. That stays with Jay and the friends test.
- Replacing the 15-minute hand-played check of a brand-new feature.
- Load testing (that is `tools/loadtest.py`).
- Floors 2 and up, until Jay opens them.

**Anti-goals** (it has failed if any is true)
- An AI model is called while the characters play.
- The testers use anything a player cannot: GM commands, `/pilot` shortcuts, teleports, server-side knowledge of
  secrets, or damage and loot numbers read from the server.
- A run changes the live world: its economy, its records, the Arbiter's ledger, a first clear or a floor unlock.
- The report says "all good" when the tester simply did not try something.
- Jay has to do anything technical to run it or read it.

## 5. Approaches considered

- **A. An AI picks every move** (what we have). Closest to a confused newcomer, but hours of usage for minutes of
  play. Rejected by Jay's cost and time limits.
- **B. Bots without a client** (`tools/loadbot.py` with the server doing the hunting). Fast and hundreds at once, but
  they never see the client, the windows, the hotkeys or the walking, and the server-side brain knows things a
  player does not. Good for load, wrong for a playtest.
- **C. Rule-driven testers in the real client, AI only reads the report (chosen).** Real path, real speed, no cost.
  Its weakness: rules do not get confused the way people do. Section 8 turns that weakness into a signal.

## 6. How a tester is built

Two parts, both plain code. Most of the hands already exist in `client/modules/game_autopilot` (hunt, heal, cast,
trade, npc, party, pickup, equip, useitem) and `tools/party_play.py` (hunting laps and town trips).

### 6.1 The hands (in the client, many times a second)

- **Attack choice.** Before each cast it scores every spell and sword skill the character really has (read from the
  client's own spell list and action bar, never from the server) by expected damage for the monsters in reach, its
  mana cost and its cooldown, and uses the best one: area spells when three or more are close, single-target
  otherwise, the strong cooldown when a tough monster appears. Sword-skill combos are finished inside their window.
- **Staying alive.** Heals itself with the best healing spell it has, then potions, by health thresholds that depend
  on the class; drinks mana potions to keep casting; eats and uses the food and cooked meals it carries; backs off
  from a fight it is losing and from more monsters than its class can hold; in a party the Mystic heals others and
  the Vanguard holds the monsters.
- **Looting and carrying.** Opens every corpse, takes what is worth carrying by value for its weight, watches its
  carrying limit, and uses what it finds if it is better (a better weapon, armour, a shield, ammunition).
- **Every item the game hands it.** Runes, ammunition and quivers, tools (rope, shovel, fishing rod), Waycrystals,
  keys, treasure maps, quest items.

### 6.2 The head (outside the client, once every few minutes)

A planner in Python decides what a sensible player would do next and hands the client its next errand. In order:
1. **Stay supplied.** Low on potions, ammunition or food, or bag nearly full: go to town, sell the loot to the right
   buyer, put the coins in the bank (coins in the backpack are at risk, Q76), buy supplies sized to the next trip.
2. **Take the upgrade that is ready.** Whatever the "Next upgrade" window says is available now: the level 10 quest
   weapon, the temper quest, a tier at the Weaponsmith when it has the shards and gold, an armour piece, and, once
   built, a finer weapon found or refined (weapon qualities) with retune.
3. **Do the quest step that is ready.** The First Climb story, then side quests and tasks that fit its level and its
   current ground, read from the quest log and the Journal.
4. **Hunt the best ground for its level.** Chosen as a player would: the hunting guide and the grounds' posted
   levels, corrected by its own measured experience per hour and deaths there. It tries each fitting ground at least
   once so every ground gets measured.
5. **Use the side systems on a timetable** so every one of them is exercised (section 7).

### 6.3 Solo and together

Each tester plays alone on the solo grounds. For what the design says needs a group (the group grounds, the Stair
Key, the Gate Hound, the labyrinth and the Axe-Lord) the four form a real party through the party window, at the
levels the design expects. All four are named "Pilot ..." so they can never open a floor or take a first clear.

### 6.4 What it may know (the fairness rule)

Only what a player can know: what is on its screen, its quest log, the Journal, the "Next upgrade" window, what NPCs
say, and the public wiki. It may use the map it has already walked and the roads; it may not walk straight to a place
nothing in the game has told it about. Secrets are found only by solving the riddle hints, which rules cannot do, so
secrets are listed honestly as "not tested by the night run".

## 7. Using every system

The builder writes `tools/nightrun/coverage.json`: one line for **every** file in
`server/data-spirebound/lib/spirebound/` and every NPC, saying either what the tester does with it and how it knows
it worked, or why a player bot cannot test it. A self-test fails when a new system has no line, so the list cannot
fall behind the game. The report prints it as three columns: used and worked, used and failed, not reached.

At least these must be played through the real path, per class:
- Arrival Yard gates, the Registrar, class choice, the starter letter and kit.
- Spells and sword skills as they unlock; the action bar and hotkeys the client offers.
- The First Climb, side quests, tasks, daily and weekly rewards, the Journal, the Chronicle.
- Every shop and service NPC it needs: sell, buy, bank, depot, the Weaponsmith (tiers, retune, refine, salvage).
- Shards, tiers, familiarity, the boss awakening, weapon qualities once built.
- Cooking and fishing (a set stretch each, then use what was made), Waycrystals, ground features, Town Works,
  chests and treasure maps it comes across.
- Bounties (the board's and the Arbiter's), the Arbiter's favour on empty grounds, world events that happen while
  it plays, `!ledger`, one `!petition`, the roll call for hidden bots (answered like a player would).
- Party forming, sharing, healing each other.
- Death: dying where a player would, the walk back, what was lost.
- Buying the first house it can afford, with a bed and one placed item.
- The Underkeep and the Oathroom when its level allows; the Stair Key, the Gate Hound, the labyrinth, the Axe-Lord.
- New-player protection and `!pvp`: one tester tries to hit another at the levels where it should and should not work.

## 8. The watchdog: what counts as trouble

Written the moment it happens, with a screenshot, the place and the last minute of chat:
- stuck (no movement toward the errand for 60 seconds), or walked in a circle;
- a death, with what did it and whether the tester had played it right;
- an NPC that did not answer, a door or gate that refused, an item that could not be used;
- **no next step:** the quest log, Journal and "Next upgrade" window together offer nothing to do. This is the
  stand-in for a confused newcomer;
- no experience or gold gained for 10 minutes while hunting;
- a ground that is too easy (no potion used in 20 minutes) or deadly (two deaths in 20 minutes);
- supplies that cost more than the hunt earned;
- a best spell that is never the best choice, or a spell or skill never worth casting (a balance signal);
- client trouble: a crash, a frozen window, frames per second under 20, a server "lag" line;
- any new error in the server log during the run.

Server truth (kills, gold, level-ups, deaths) is read afterwards from the database and the log to confirm what the
client saw, as `tools/party_play.py` already does. It is never used to steer the tester.

## 9. The report

`docs/playtests/night/<date>.md`, one page first, details after:
1. **For Jay, in plain English:** how far each class got, hours played, and the three worst problems.
2. **Pace table:** per class and level band, experience and gold per hour, hours to each milestone (level 10 weapon,
   level 15, 20, 25, the Gate Hound, the Axe-Lord), beside the targets in `tools/balance.py` (Floor 1: about 12
   hours). Anything more than 20% off is flagged.
3. **Class comparison:** which class is fastest and slowest, and why (deaths, supply cost, spell use).
4. **Trouble list, ranked,** each with its picture and where it happened.
5. **Coverage** (section 7).
6. **Against last time:** fixed, still broken, new. The tool keeps its own history, so it remembers.

`PLAYTEST_AUTO.md` in the repo root holds the latest summary and the open trouble list. Claude's sessions read it
after `PLAYTEST.md` (a new line in `CLAUDE.md` rule 1), treat it as evidence to check, and turn real problems into
fixes or roadmap tasks. No AI writes the report: it is built from the records.

## 10. Where and when it runs

- **Where:** on a separate test copy of the server on Jay's PC (its own folder `/root/sbnight`, its own ports and database, apart from both the live server and the boot-test copy `/root/sbtest`, built
  from the current code and wiped at the start of each fresh climb). The live world, its economy and the Arbiter's
  records are never touched. The test copy runs the Arbiter too, so its events are played.
- **Jay's PC can do it.** Measured 2026-12-06: Ryzen 7 9700X (8 cores, 16 threads), 31 GB memory with 12 GB free,
  RTX 5070. One running client used about 1.3 threads, 500 MB of memory and 7% of the graphics card. Four clients:
  about a third of the processor, 2 GB of memory. The builder must still prove it with four at once: 30 frames a
  second or better in every client for an hour, capped at 30 to keep the PC cool and quiet.
- **When (Claude's call):** every third night, 23:00 to 07:00, started by Windows' own scheduler. It does not start
  if Jay's own client is open, and it stops at once if he opens it. A climb that is not finished by morning carries
  on at the next run; when the Axe-Lord falls, the next run starts four fresh characters. A desktop button
  (`windows\Run-Night-Playtest.bat`) starts one by hand, and another stops it.
- **The PC must be on.** It is kept awake only for the hours of the run.
- **If something breaks** (a client crashes, the test server dies), the run restarts that piece, notes it as
  trouble, and after three failures stops and says so in the report.

## 11. What it cannot do

- It is a competent player by rules, not a person. It will not misread a tooltip or wander off bored.
- It cannot solve riddles, so secrets stay untested.
- It cannot judge art, sound, feel or fun.
- Its pace is a steady player's pace with no breaks; real evenings are slower. The report says "hours played".

## 12. Claude's calls (Jay can veto; Q136)

1. Every third night, 23:00 to 07:00, never while Jay is playing.
2. It runs on a separate test copy, not the live world.
3. Solo on solo grounds, a party of the four for group content and bosses.
4. The tester may only know what a player can know; secrets are left untested.
5. Frames capped at 30 during a run.
6. A fresh climb starts only after the last one beat the Axe-Lord (or after 6 runs without it, which is itself
   reported as the top problem).

## 13. Build order

- **PT1 The hands:** best-attack choice, healing, potions, food, looting by value, equipping what is better, for all
  four classes. Done when: each class hunts a ground at its level for an hour on the test copy with no AI, and the
  log shows every spell and skill it owns was considered and the sensible ones used.
- **PT2 The head:** supplies, selling, banking, upgrades from the "Next upgrade" window, quests from the log, ground
  choice, and the fairness rule. Done when: one fresh character of each class reaches level 15 with its level 10
  weapon and at least tier 1, by itself, through the real path.
- **PT3 Coverage, watchdog and report:** `coverage.json` with its self-test, every trouble kind in section 8 (each
  proven by causing it on purpose), the report and `PLAYTEST_AUTO.md` with the comparison against the last run.
  Done when: a run with three planted problems reports all three, ranked, with pictures.
- **PT4 Four at once and together:** four clients on the test copy for an hour at 30 frames a second, the party for
  the group grounds, the Stair Key, the Gate Hound, the labyrinth and the Axe-Lord. Done when: four fresh testers
  finish Floor 1 with no shortcut and the report gives hours per class.
- **PT5 The schedule:** the scheduled task, the two desktop buttons, the "Jay is playing" check, restarts after a
  failure, and the `CLAUDE.md` line. Done when: a scheduled run starts by itself, stops when a client is opened by
  hand, and the next session reads its report.

Anything that cannot be proven in play becomes its own open roadmap task. The older tools (`tools/autopilot.py`
routes, `tools/claude_play.py`) stay for short targeted checks.

## 14. Tightening after the first night (2026-12-07)

Approved by Jay, 2026-12-07: "Completely understand now. Sounds good. Make the changes and tighten up the play test."

**What went wrong.** The first night runs (2026-12-06 22:30 to 2026-12-07 07:00) left the testers at levels 11 to 21
after about 7.5 hours, against a plan of about 12 hours to level 35. The design above said what a tester should do,
but not how each behaviour is proven before a long run is trusted. Because Jay did not want a full playtest during
the build, each behaviour was only ever checked for minutes, so the night run was the first real test. One early
failure (no potions) then hid everything after it; a tester repeated what was killing it for hours; the testers did
not know content added that evening (a weapon question, a new gate); they planned walks from a newer map than the
server ran; the run was restarted twice onto changed code; and the report's own totals disagreed.

**The changes.**

1. **Proof runs, one behaviour each, a few minutes each.** `night.py prove <name>` puts one tester in a prepared
   state on the night server (a set level, gear, gold and place, made with the test server's own means and said so
   in the result) and checks that it does one thing by itself through the real path. At least: resupply (level 11,
   no potions, gold in the bank: goes to town, has the gold where the shop needs it, buys enough for the next trip);
   the level 10 weapon (answers Captain Dorrow's question); every Arrival Yard gate; choosing a ground for its
   level and moving on when it outlevels it; giving up a ground that keeps killing it; selling and banking; taking
   a tier when it has the shards; using its best attack on one and on three monsters; healing itself; one quest
   step from the log; forming the party of four. Each prints PASS or FAIL with the reason and a picture.
   `night.py prove all` runs them in turn. A behaviour without a passing proof is listed as unproven in every
   report.
2. **The pre-check.** Every long run starts with 15 minutes in which all four testers must pass the yard, buy
   potions, get the level 10 weapon when they reach level 10 (or prove it from a prepared level 10 state) and gain a
   level. If any fails, the long run does not start, the report says why, and the night is not wasted.
3. **No wasted hours.** A tester with no level or quest progress for 30 minutes of play changes content; after a
   second stall it is put back to a sensible state (in town, supplied) and carries on. Each stall is noted once.
   More than three deaths in one ground in an hour ends that ground for the rest of the run.
4. **One map.** The run builds its server and the testers' walking map from the same commit at the start and
   records that commit in the report. The game the run plays is frozen: nothing restarts a run to pick up new code.
5. **Testers keep up with the game.** A change that adds a gate, a question an NPC asks, a shop, a ground or a
   system is not finished until the testers can play it: its builder adds the tester rule and the coverage line, and
   `night.py selftest` fails when the game contains an NPC question, a yard gate or a system the testers have no
   answer for (new rule in `CLAUDE.md`).
6. **Short runs by day, the long run only after they pass.** `night.py run --from-level N --hours 1` starts the
   four testers from a prepared level (10, 20, 28) so each band of Floor 1 is measured without first climbing to it.
   The climb from level 1 stays the long run's job.
7. **A report that adds up.** Deaths, levels, hours and gold are each counted from one source (the server's
   records for the run), the summary and the trouble list must agree, and a self-test builds the report from a
   fixture and checks the totals. The report starts with "can this run be trusted": the pre-check's result, the
   commit, how many behaviours are proven, how much of the time was spent stalled.
8. **Who watches.** While a long run goes, nothing else may open the normal game client, restart the night server
   or change its code; the board's `night-server` claim says so, and the run itself, not a session, decides when to
   stop.

**Build order.** NR7 the report's counting and the "can it be trusted" header; NR8 proof runs; NR9 the pre-check,
stall handling and the frozen game; NR10 runs from a prepared level; NR11 the self-test that fails on unknown
content. Each is proven in minutes, by day, with at most two client windows unless Jay is away.


## 15. Jay's tester rules (2026-12-22)

Jay read the tester guide (`docs/playtests/night/JAY_GUIDE.md`) and set these rules. His words:

- "where they hunt is fine, ill leave that for you to decide."
- "shopping: they should loot whatever items are lucrative for selling and hold as many potions as they can carry or as much as their money can buy. this is how a lot of players will do to build up quick xp, long hunting trips. make sure to bank extra gold and have them use it if its ever needed. that also might be a reason they are dying; healing supplies vs weight allowed to carry may not equal out. something to explore."
- "in a fight: healing is set to low. i always ran my bot healing spells below 70-80% and then potions below 50. another reason they are dying. its easy for monsters to combo and kill the hunter if they are that low. also another reason rangers and casters might die [the step back]. this can work good depending on how heavily populated the area is (running away) or it can attract the entire spawn. it would probably be better to let them stand and fight oppose to run 2 steps away."
- "when they go to town: needs to be altered. they should have priority. this isnt hard set, ill let you decide it ... bot should priorities full inventories and selling until x amount of gold is reached, then purchase this gear or do this this quest, then grind as long as possible and as quickly to this level, if money falls below x, lean back towards making money over long hunting trips or tasks."
- "on death: fine"
- "in a party: vanguard needs to be spamming the spell to draw aggro, tibia calls it exeta res. the healers need to heal the tank when he drops below 90% health. its top priority tank stays alive"
- "lastly, tighten up areas you see yourself that are flawed. you recognize patterns that arent good and already see how to fix it. so go for it."

How the testers follow them (`tools/nightrun/head.py`, `client/modules/game_autopilot/`):

1. **Supplies:** a tester fills its bag with potions up to what it can carry or what its purse and bank can buy, whichever comes first (`fill`). A fifth of its capacity (at least 60 oz) is kept free for loot. The split between health and mana potions starts from the class's SUPPLY and follows what its trips really drank (`health_share`). Weights come from the game's own items file (`tools/nightrun/weights.py`), and capacity from the tester's own client (our vocations file as the fallback). It deposits all its coins at every town trip, and the shops draw on the bank.
2. **Loot:** the game's autoloot takes everything. When the room kept for loot runs short, the tester leaves behind what a shop has paid it under 2 gold an ounce for (`junk`, `LOOT_FLOOR`). Anything no shop has paid for stays, since it may belong to a quest. It sells everything at every town trip.
3. **Fight:** every class heals by spell below 75% and drinks a health potion below 50%. A fighter below its heal mark without the mana for its heal drinks a mana potion first. There is no two-step kiting: the tester stands and fights. Only a fight that is really lost (low with no heal and no potion, or low with a crowd on it) ends the hunt. The tester then walks off and the head keeps it off that ground for 20 minutes of play.
4. **Goals:** the money phase runs while purse and bank together are under the class's floor for its level. In it the tester hunts the ground that paid it the most gold an hour, and the bag or the weight decides the trip. At or over the floor it spends (the purchase list) and grinds: the ground with the most experience an hour, the longest trips its potions allow. It goes to town only when potions run low, the bag or the weight is full, or a goal needs it (the next weapon tier is affordable and wearable).

   Money floors (gold in purse and bank; `MONEY_FLOOR`; Claude's call, Jay can veto):

   | Class | Level 1 | Level 10 | Level 20 | Level 30 |
   |---|---|---|---|---|
   | Vanguard | 200 | 1,500 | 4,000 | 15,000 |
   | Ranger | 200 | 1,500 | 4,000 | 15,000 |
   | Arcanist | 300 | 2,500 | 6,000 | 20,000 |
   | Mystic | 300 | 2,500 | 6,000 | 20,000 |

   Purchase list, in order, whenever affordable (`PURCHASES`):
   1. blessings from Priest Odran (level 30 and up, and again after every death);
   2. the level 10 weapon from Captain Dorrow;
   3. the next weapon tier at Weaponsmith Garrick, once its level allows (Garrick says "Tier 5 needs level 30 to wear", and the tester waits for that level);
   4. the quest the Journal's Next line names.

5. **Party:** the Vanguard tanking a boss casts Rally Cry, our taunt (level 15, 40 mana, every 4 seconds, 3 tiles round it), the moment it is ready, and drinks mana for it. The healers heal the tank below 90% before anything else, the others below 70%, and attack only with what is left. No one attacks the boss until the tank has stood next to it for 2 seconds.
6. **Fixed from the level 28 run's logs:**
   - one monster gets the cheapest spell, a free skill before any spell, and no spell once it is under 25% health (the casters spent 99 and 131 mana a kill, the Vanguard 14);
   - a waypoint whose tile is taken counts as reached within 2 tiles;
   - Garrick is not asked for a tier the tester cannot yet wear;
   - the Ranger stops retrying a refused arrow move;
   - a trip for potions is not held back because the last trip was recent.

The report adds, per class and level, what it can carry: capacity, worn gear, bag, room left, the potions carried, and the minutes of fighting they buy.

## 16. Tasks, quests by level, and a player's spells (2026-12-22)

Jay, the same night: "they should also take on tasks (they give more xp per hour) and they should probably auto complete quests or be set to run the quests when the level req is right. that way they stay on top of gear, spells and unlocks. lastly, i want you to examine theyre spell set. i dont want them just spamming the best most expensive spell ... figure out a pretty good idea of what players would probably do and give that spell logic to them as well." On the tank: "they didnt have a proper tank."

7. **Tasks** (`head.py` `task_errand`, `task_for`):
   - On each town trip, after its errands, the tester picks its next ground. It hands in a finished task at the floor's taskmaster and takes the task for the ground's most common monster that its level allows and that is not waiting out its day.
   - It keeps a task that is half done or more, and drops one under half done for monsters it is no longer hunting.
   - A ground with the task it holds wins when its value is within a tenth of the best.
   - Task gold counts in the ground's money value and in the report's task line, apart from kills.
   - Our tasks pay gold and task points, not experience. Jay believes they give more experience an hour; that is a game question for the lead.
8. **Quests by level** (`tools/nightrun/unlocks.py` and `docs/playtests/night/UNLOCKS.md`; `head.py` `unlock_errands`):
   - There is one table per class of every quest, addon, weapon tier, unlock and story on the open floors, with its level, what it gives, and "played" or "skipped: why".
   - Each town trip on Floor 1 it reports finished quests and asks up to three givers for the work its level allows, once per giver per level. The grounds of its held quests are hunted first. Floor 2's jobs and errands go through its quest log (`f2_errand`).
   - Skipped rows go in the report the first time their level is reached.
9. **Spells** (`tools/gen_rotation.py` writes `client/modules/game_autopilot/rotation.lua` and `docs/playtests/night/ROTATIONS.md` from the spell table):
   - **Roles:** each class's spells get a role by level. The *everyday* spell is the quick one (cooldown 8 s or less) with the best damage for its mana. The *big* spell is the one that hits hardest. Every *area* spell is valued by damage for its mana times the monsters its shape would hold.
   - **How they are used:**
     - (a) mana for one heal is always kept;
     - (b) one monster gets the everyday spell on cooldown, the big one only in a boss or long fight (over 10 s), and no spell under 25% health;
     - (c) three or more in the area's shape get the area spell with the best damage for mana across them;
     - (d) party buffs only in long or boss fights;
     - (e) under the heal plus a third of the pool, weapon only (but in a boss fight). Mana potions for speed only on a grind trip (`speed`, set by the head while gold is over the floor), in a boss fight, or when the fight goes badly (under 50% health or three monsters adjacent);
     - (f) the tank casts Rally Cry on cooldown, and the others wait for its first Rally Cry heard next to the boss (6 s fallback).
   - **Hidden spells:** the design keeps some spells hidden. They are left out of the rotation, so nothing the testers run on names them.
   - **Report:** casts, mana spent, damage and damage for each mana by spell, from the game's damage lines within a second of a cast (the rest counts as the weapon's).

## 17. Group content starts in the temple (2026-12-22)

Jay: "if they are doing any group content, they always need to party before they leave the temple area. ive seen they have teleported to a boss or testing area, began getting beat up by the boss while still trying to party up. that will give very inaccurate results. so all forming of the party, gearing up, anything else should be done before leaving".

Rule 10 (`tools/nightrun/party.py` `ready_up`, `readiness`, `at_door`):
- **Getting ready:** before the Gate Hound and before every climb of the labyrinth, everyone shops (supplies, the bank, Priest Odran's blessings from level 30) and meets in the temple. The party is formed or re-formed until every member's own client shows a party shield with shared experience on.
- **The ready check:** each member must be at 90% health or more and carry at least its least load of potions. A member short of potions shops once more. Leaving not ready is noted.
- **At the boss's door:** the party waits up to 90 seconds until all are within 3 tiles of the tank. The tank casts Second Wind until it is at full health. The others wait 3 seconds after the tank goes in, then wait for its first Rally Cry (rule 9f).
- **Trust:** a fight entered not ready, with a member outside the party or away from the door, or with the tank below full health is marked NOT TO BE TRUSTED in the report, with the reasons.
- **Long buffs:** the kits have none that last past a few seconds at these levels, so none is cast before leaving.
- **The raid Pilots:** `tools/raid_play.py` belongs to the raid session, which applies the same rule there.

## 18. What the testers play, and what they leave out on purpose (roadmap FB4, 2026-12-23)

Added this morning:
- **Hunting tasks:** the tester takes the task for the ground it hunts next, keeps it until it is done (no more cancelling), and hands it in on the next town trip. It only goes to the taskmaster when it has a task to hand in or take.
- **Cooking:** raw meat is cooked into Seared Meat at the Lantern & Lark's oven on a town trip, before anything is sold, and eaten for its 30-minute boost (`head.py cook_meal`, proof `cook`). It is the only dish a new cook can make; better dishes need a higher Cooking level than a tester reaches yet.
- **Town trips:** a quest giver is visited only for a quest of theirs not yet offered at this level.

Left out, each with its reason:

| System | Why the testers leave it out | What proves it instead |
|---|---|---|
| Fishing | needs a rod, water and minutes of waiting on one tile; it pays little next to hunting at the testers' levels | `test_fishing` |
| Crafting (the Fletcher's arrows and other recipes) | the materials come from many grounds and a player crafts rarely; one wrong craft would hide a hunting problem | `test_npc_talk` (crafting), `test_cavebot` |
| The Chronicle | written story pages read at the player's own pace; nothing a bot's choices would test | `test_chronicle` |
| Dusk writs (levels 31 to 35) | only at night in the game's clock, and the testers' runs stop at level 30 | `test_dusk` |
| Addon hunts | each needs a rare elite or a hunt on a party ground; the testers hunt alone | `tools/loadtest.py addon` (every class earns both addons through the real NPC) |
| Delivery, collecting and escort quests | they need an item carried, stones found on the map or someone walked home; the testers do not carry quest items or escort yet | `test_floor1_path`, `test_fb4_npcs` (Patrolman Teodric) |
| Trial rooms (the Oathroom, the Proving) | a room with its own rules; a bot's death there says nothing about the hunting grounds | their own in-game tests |
| Bounties (Bounty Warden Cass) | a player against player system: the testers never fight each other | `test_bounty_war` |
| Floor Beacons, Town Works, the season path, daily rewards | rewards for coming back over days; a night run is one sitting | `test_beacons`, `test_daily` and their own tests |
| The arena and the siege | ten-minute events for many players at once | `test_arena`, `test_events` |
| Houses, mail, the market, the coaches | bought or used once by a player, not part of a hunting hour | `test_houses`, `test_fb4_npcs` |
| The Stair Camp quartermaster, the kennel keeper | the testers buy in Hearthgate; the kennel stays closed until there is a beast to keep | `test_fb4_npcs` and their own tests |

## 19. Jay's playing rules (2026-12-26)

His words: "vanguards and rangers can spell heal at 90% helath. they can potion heal health at 65% / casters can spell
heal at 99% health (they should have mana shield up always) and heal mana with potion at 70% mana. / they should be doing
tasks. they can leave the hunting ground upon task completion. the only other time they should be in town is if supplies
get dangerously low. potions drop below 10 potions left or something along those lines. the bot can stop the hunt instead
of dying, travel home and sell, resupply, and then head back out." On how many monsters to take at once: "you decide what
makes sense here."

- These replace the 75% and 50% marks of section 15. A caster's health potion stays the last resort, below 50% (lead's call).
- Mana shield: cast whenever it is not on, monsters in sight or not, everywhere but a protection zone.
- A tester takes the task of its ground, stays with that ground until the game says "Task complete", then goes to town:
  hands in, sells, banks, restocks, takes the next. With a task open, a full bag, weight or a ready weapon tier waits.
- Supplies: home at under 10 health potions (fighters) or 10 mana potions (casters; more when they carry more, as the walk
  out costs up to 10). One that could only afford a few leaves at half of what it carried (`dry_rule`), so it still hunts.
  A Ranger also goes home under 40 arrows.
- Leaving: it fights off what stands next to it while above half health and not crowded, then walks out; it no longer
  walks through a pack without striking back.
- Pull size (lead's call): Vanguard 4, Ranger, Arcanist and Mystic 2 next to it; past that and hurt, it breaks off.
