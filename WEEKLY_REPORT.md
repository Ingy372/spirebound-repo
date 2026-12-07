# Update, 2026-12-07 morning: Floor 1's final review, and the first two night playtests

(The 2026-11-28 report is in git history. Details per task: `PROGRESS.md`, `ROADMAP_DONE.md`.)

## The short version
Last night had two parts. First the evening queue: the map detail pass, the night testers, the exploit review, the
approvals page and new walks for three class outfits. Then, as you asked, a final review of Floor 1, which found ten
gaps. Most of them were closed overnight:

- levels 31-35 now have things to do;
- there is a Company Board for finding a group;
- monsters drop armour worth wearing, and the bosses have rewards of their own;
- every quest gives something to keep;
- texts that gave the wrong level now give the right one;
- half the hunting grounds got a second kind of monster.

Be clear about one thing: **almost none of this had been seen in the game client by 07:00.** The night playtest had
the PC until then, so everything below was tested on a test copy of the server by scripts, not by a person playing.
This morning a session is restarting the server on last night's version and looking at it in the client.

The night playtests tell an honest story. The self-playing testers were behind much of the trouble themselves.
Even so, they levelled far more slowly than the plan.

## 1. What's new

"Tested" means scripted characters went through the real game on a test copy of the server. "Seen" means someone
looked at it in the game client. Nothing on this list has been seen unless the line says so.

**The world (the map)**
- **A detail pass over all of Floor 1.**
  - Hunting grounds have wandering borders instead of boxes.
  - Roads wind, woods have ragged edges and bare lawns became meadows.
  - The open country has varied finds and small stories (spilled carts, abandoned camps, graves, a fallen tree).
  - The Underkeep's rooms and boss chambers each got their own furniture and layout.
  - Every hunting ground got two to four side places of its own (a rat nest, mud wallows, hunters' blinds, a bandit
    camp...).
  - Hearthgate's thin public rooms are furnished.
  - Millcross got an orchard, a woodcutter's shed, and a furnished inn and mill.

  Rendered and checked by the map tools. **Not walked in the client.**
- **A second monster kind in the eight one-monster grounds** (toads in the Deep Warren, moles in Boar Meadow, a
  wolf pack in Burrow Hills...). Tested. Not seen.
- **The waiting quarter** (a lane south of Hearthgate with a closed stable, kennel, forge and harbour office) and
  **the Stair Camp** on the north road. On the map with their keepers. Not seen.
- **The Arrival Yard's fifth gate:** open your Journal once to pass it. Tested. Not walked.

**Things to do**
- **Dusk writs (levels 30-35).**
  - Quartermaster Reyne sells a 45-minute writ for 2,100 gold.
  - One ground turns meaner for you and your party, with a named evening elite and weekly Dusk Marks.
  - After the Last Page: three last story quests at levels 31, 33 and 35.
  - Two new tasks, two more Chronicle chapters (seven in all) and a Floor 1 bestiary.
  - A "Tonight" page in the Journal shows what is open this evening.

  12 tests pass on a test copy. **Nobody has played it.**
- **The Company Board:** list yourself for the Gate Hound, the Axe-Lord or a party cave, and others join with one
  click. It is at the Stair Camp's notice board, in the Journal and by command. Tested. Not seen. A board of its own in
  Hearthgate is still to be placed (FG1).
- **The Stair Camp bar:** everyone fills one server-wide bar before the Axe-Lord's first kill, and that pays out for
  everyone when he falls. **Floor 1 teasers:** keepers who say which floor brings their trade, and four rare finds
  nothing can use yet. Tested. Not seen.

**Rewards**
- **An armour chase:** Floor 1's monsters drop ordinary Tibia armour by level (fur pieces from the animal leaders,
  helmets and legs from bandits, plate from the labyrinth's garrison), so a set comes together over the floor.
  Tested. Not seen.
- **The bosses' own rewards:** the Gate Hound and the Axe-Lord each drop a trophy, a keepsake and a light that circles
  your character (an aura). The Axe-Lord can also drop the Rearguard Shield. Bad luck has a limit on all of these.
  Tested. Not seen in a real kill (RW2).
- **Every quest that paid only gold now gives something to keep** (19 quests: a keepsake, a title, an aura or a
  helmet). Older characters get theirs when they log in. Tested.
- **Weapon qualities** (Poor, Average, Fine, Masterwork) on class weapons. **Seen in the client** on 6 December.

**The Arbiter**
- It now also records quests started, boss attempts, where Waycrystals take people, market prices for key goods, and
  the server's health. Tested with test data. Real players' trips, listings and boss attempts are not seen yet.
- It announces the Stair Camp's milestones, and tells Floor 1 climbers when enough people are waiting on the Company
  Board. Tested.

**Safety against cheats**
- **Two exploit reviews closed 8 real holes**, each with a test that tries the trick, plus 7 of the 12 checks left
  open after the first one. Some of the holes:
  - free cut shards from "replace" plus salvage;
  - gold carried into a new season through the account vault;
  - two characters on one account collecting bounties on each other;
  - carrying things out of an open house;
  - the sign-up page showing which e-mails have accounts.
- 700 broken network messages were thrown at the test server, and it stayed up.
- Still open: the crowd tests and the two-client trade tests (CR5).

**Fixes a player meets**
- **Neighbouring shopkeepers no longer all answer one "hi".** Before, the second shop window hid the first, so a new
  player at the potion seller might only see the tailor's goods. Tested on all 24 Floor 1 pairs. Not seen.
- **Six texts gave levels the game does not use:**
  - PvP protection lasts until level 20 (not 50);
  - first spells come at level 1 (not 8);
  - the Gate Hound is for level 24 with 3 or more players (not "around 20");
  - dying is free below level 30 on Normal.

  They are fixed, and a check now fails if a text disagrees with the rules.
- Eight systems that nothing pointed to (cooking, the Season Path, treasure maps and others) now get one pointer the
  first time you need them.

**Art**
- New walks for the Vanguard, Arcanist and Mystic: you approved them ("3/4 strides look good"). They are installed in
  the client but **not seen in the client yet.**
- The Ranger's shorter stride, three face choices per class outfit, and the money monsters The Unfinished, Glasswing
  and the Trap Mimic are waiting for you.

**Tools that help us build**
- **The approvals page:** everything waiting on you, on one page (see section 4).
- **The traffic board:** sessions sharing the folder claim files first, so they stop overwriting each other.
- **The records checker** catches broken question and task records.
- **The pixel workbench** is for exact hand edits to sprites.
- **The finished-place checker** stops a map build that adds bare or boxy places.
- **The night run:** four self-playing testers in real clients overnight.
- **The wiki** has pages for all of last night's systems, checked this morning (the bosses' rewards, the armour
  drops and the trophy shelf were added today).

## 2. What the night playtests found (honestly)

**Run 1, 6 December, 22:30 to 23:52 (four fresh testers, about an hour each).**
- 33 deaths, every one with no potions in the bag.
- Most of that was the testers' own fault. Three of the four never bought potions, partly because of the shopkeeper
  fault above, and partly because the tester didn't answer Captain Dorrow's "which weapon?" question.
- The testers also clicked trees and signs, and waited forever after a server restart.
- All of that is fixed in the testers. One real game fault came out of it (the shopkeepers, now fixed).

**Run 2, 7 December, 00:46 to about 08:00 (same characters, testers fixed).**
- Where they got to after 7-8 hours played: Vanguard level 14, Ranger 11, Arcanist 19, Mystic 21.
- **The plan says level 30 at about 6.4 hours.** Level 15 took the casters about 2.4 hours against a plan of 1 hour.
  **The numbers are far behind the plan.**
- We can't yet tell how much of that is the game and how much is the testers:
  - the Vanguard recorded no hunting at all;
  - none of the four used a single health potion all night;
  - the testers got stuck on the way to Merchant Wenna 188 times;
  - two testers stopped after their clients failed three times.
- Deaths were again all with no potions left: mostly the Ranger to elder sproutlings in Sproutling Glade, and the
  casters to wolves and Hollowfang in Wolf Copse.
- The report's own counts disagree with each other (the Ranger shows 4 deaths in the summary but 211 death lines in
  the list), so the report needs fixing too.
- One real server error to look at: a shop purchase at Quartermaster Bryn failed 4 times. The night server also went
  down once and restarted itself.
- A session is triaging this run now (`docs/playtests/night/2026-12-07-triage.md` when it is done).

What this means: the testers are not yet good enough to judge Floor 1's pace or danger. Until they are, the plan's
hours are still unproven, and your own first hour is the best evidence we will have.

## 3. Playtest checklist (under an hour)

Before you start: the server must be on last night's version. A session is restarting it this morning; if in doubt,
tell me "restart the server" first.

1. **(5 min) New character, the Arrival Yard.** Walk through the five gates. The fifth opens after you press J once.
   The Registrar should point you at the row of weapon-skill buttons.
   *Wrong:* a gate stays shut, or nothing tells you about J or the buttons.
2. **(5 min) The texts.** Read the starter letter and talk to Guide Pell.
   *Wrong:* any mention of first spells at level 8, PvP protection until 50, the Gate Hound "around 20", or dying
   costing experience at low level.
3. **(5 min) The keyboard check (G10b).** In the game, press Ctrl+1, Ctrl+2 and Ctrl+3 with the chat box open and
   then closed: the weapon skills should fire both times. Shift+1 should fire only with chat closed, and type a "!"
   when chat is open.
   *Wrong:* a skill doesn't fire, or fires while you are typing.
4. **(5 min) Shopkeepers.** In Hearthgate, say "hi" next to Alchemist Ivo (Tailor Quill stands beside him), then
   "trade".
   *Wrong:* both answer, or the tailor's goods show instead of potions.
5. **(10 min) The waiting quarter and the Stair Camp.** Walk the lane just south of Hearthgate (four closed places,
   each with a keeper), then the north road to the Stair Camp. Say "hi" to Quartermaster Reyne and look at the notice
   board. They wear borrowed looks for now; that is expected.
   *Wrong:* a keeper missing, a dead end, something you can't reach, or the board doing nothing.
6. **(5 min) The Journal.** Press J. It should open on "Tonight", and the Company Board button should list fights to
   join.
   *Wrong:* an empty or broken page.
7. **(10 min) Two hunting grounds.** Walk Boar Meadow and the Ratwarren. Look at the borders, the new side places
   (mud wallows, a rat nest) and the second monster kind.
   *Wrong:* a blocked path, a monster stuck in scenery, an ugly corner, a place that looks unfinished.
8. **(5 min) The walk.** Watch your character walk in each direction.
   *Wrong:* gliding, legs that don't swap, or a cloak or robe that breaks up.
9. **(10 min) The approvals page.** Answer the items in section 4.

## 4. Waiting on you

**Three things only you can do**
1. **The Windows setup (task 1.5):** double-click the **Play Spirebound** shortcut (`windows\Start-Spirebound.bat`)
   once and tell me whether it takes you to the login screen by itself.
2. **The keyboard check (task G10b):** step 3 of the checklist above.
3. **Play the first hour and sign off Phase 1 (task R0):** new character, the Registrar, up to level 15, a secret
   and a death. Then write "Phase 1 OK" or your notes in `PLAYTEST.md`.

**The approvals page.** To open it, run `python tools/approvals.py serve` (or ask me to), then go to
http://127.0.0.1:8095 on this PC. For your phone: `serve --tailscale`.

Art to approve:
- **Faces for the four class outfits** (Q139): choose A, B or C for each. Recommendation: B for all four.
- **The Ranger's shorter stride:** approve if it now walks like the other three you passed.
- **The Unfinished**, **Glasswing** and **the Trap Mimic** (money monsters): recommendation is yes. The Chain Ghoul is
  still being reworked.

Map side places to say yes or no to: Boar Meadow, the Fallen Bastion, the Ratwarren, Reedmarsh, Hearthgate's
furnished rooms, and the manor's banners. Recommendation: yes to all. Several more before-and-after pairs are there
for information only.

**Open questions** (my recommendation is assumed until you answer; full text in `QUESTIONS.md`):
- **Q144** The Company Board: Join puts you straight into the group, and the leader can remove anyone.
  *Keep it as built.*
- **Q143** Sword skills never change between levels 1 and 35. *Open the fourth skill at level 30 through a short
  trial; until you answer, nothing changes.*
- **Q142** The teasers: rare finds can be traded, no NPC buys them, and the keepsakes are titles only. *Keep it.*
- **Q141** The Stair Camp bar: 2,400 points, capped at 120 a day per character. *Keep it; 1,200 for a small friends
  weekend.*
- **Q140** Party members who did nothing: *only count those who would share the kill's experience.*
- **Q139** Class faces: *B for all four.*
- **Q122** Rare roamers on the wiki: *keep them hidden for launch.*
- **Q120** Donation shop ideas: *keep all eight (none gives power).*
- **Q118, Q117, Q116** Housing calls: *yes to all.*
- **Q114** Twin Fang and hero weapons: *parked by you.*
- **Q101** The tower's story and Floor 1 depth: *keep all of it* (you said "ill check it out").
- **Q95** Waycrystals: *keep as built.*
- **Q95b** What the Spire Manor sells: *keep as built* (you wanted to talk about this one).
- **Q96** The manor: *one buyer for the friends test, an auction at public launch.*
- **Q70** The public website address: *wait until the friends test.*
- **Q63** Class outfits only for your own class, and for women too: *yes.*
- **Q54** Launch with 3 finished floors: *yes, then a new floor every week or two.*
- **Q56** Twin Fang and the Fortune Hall: *leave as designed.*
- **Q57** Crafting: *shrink it to arrows and potions.*
- **Q58** Too many small reward loops: *fold them into a few, after the friends test.*
- **Q47** Rebuild the Arrival Yard and Hearthgate before the alpha: *yes.*
- **Q20** Houses: *more houses plus rentable inn rooms.*
- **Q21** Art source: *now made by Claude* (your 2026-11-14 and 11-27 decisions).
- **Q23** Moderators: *you plus two trusted friends.*
- **Q24** Azhrakkar's look: *deep red and black, no goat head, a chained halberd.*
- **Q25** Money: *no shop in the first season until the paperwork is done.*
- **Q2** The stray branch in your Dojo-game repo: *delete it on GitHub.*
- **Q12** Features from the research on top servers: *keep the list.*
- **Q7** Modern Tibia systems: *all off at launch.*
- **Q8** Death Game numbers: *keep.*
- **Q9** Protection from stronger players: *keep.*

Other tasks waiting on you, for later: the friends weekend (9.3), friend access (9.1), shop prices and payments (7.3),
picking a host (10.1), the challenge announcement (CR3), hero weapons (HW1), the phase playtests, and the Android
build.

## 5. Art and map requests

No requests for you to make. Claude makes all the art and maps, and you approve them.

On the art list (`ART_REQUESTS.md`), to be drawn by Claude and sent to you:
- **Batch RW:** the bosses' trophies (Gate Hound Pelt, Pass-Chain Link, Vane's Broken Haft, Vane's Signet), the
  Rearguard Shield and 12 quest keepsakes.
- **Batch FU:** the four rare finds (a warm egg, star-iron, an oversized bridle, a sea-chart) and the five new
  keepers.
- The Millcross water wheel.
- The Warden-Mage and the roll-call wisp (the Arbiter's).
- Six once-a-season monsters (AI2i2).
- The rest of the money monsters (N6).

Until each is drawn, it wears a borrowed look with its own name.

Map requests: none for you (`MAP_REQUESTS.md` is old, from when you were going to map). Still to build on our side: a
Company Board of its own in Hearthgate (FG1), and the second look at the caves, the Spire's foot and halls, and the
Watchtower (in progress this morning).

## 6. Still unfinished or unproven

- **Nearly everything from last night is unseen in the client:**
  - the map changes and the second monster kinds;
  - the waiting quarter, the Stair Camp and Reyne;
  - the Company Board, Dusk writs, Tonight and the bestiary;
  - the boss rewards and armour drops;
  - the shopkeeper fix, the yard's fifth gate, the three new walks and the new texts.

  Scripts passed; no person has looked yet.
- **The pace and danger of Floor 1 are unproven.** The night testers reached levels 11-21 in 7-8 hours, against a
  plan of level 30 in about 6.4. Part of that is the testers (no potions used, stuck walking, no hunting at all for the
  Vanguard), and part may be the game. Not settled until the testers are better or you play.
- **Nobody has done a Dusk writ, a boss kill with the new rewards, or a Company Board join with real players.** RW2
  covers the rewards; the rest has only been tested.
- **No one has played levels 31-35.** The testers don't get past level 21.
- **The exploit review's crowd and two-client tests are not done** (CR5).
- **Small things found while writing this:**
  - The Dusk writ's approvals card still says 2,000 gold; it costs 2,100.
  - Q9's text says other players can't attack you until level 50; the game uses 20.
  - Taskmaster Rhen still has no wiki page.
  - The night report's death counts disagree with each other.
- **Still open from the review:**
  - the Ranger's walk and the class faces (waiting for you);
  - the addon overlays don't line up with the new walks until redrawn (OA3);
  - the eaten-cheese gate and early money in the yard (NR6 b and c);
  - whether Burrow Hills and Wolf Copse are too deadly for solo casters (NF2);
  - sword skills that never change on Floor 1 (Q143).
- **The full run (N1):** a real party from the yard to the Axe-Lord has still never been done.
