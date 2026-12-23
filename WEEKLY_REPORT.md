# Weekly report, 2026-12-21: two weeks since the last one

(The 2026-12-07 report is in git history. Details per task: `PROGRESS.md`, `PROGRESS_ARCHIVE.md`, `ROADMAP_DONE.md`.)

## The short version

- **Sword skills are gone.** You decided on 11 December that spells should carry the fight. The skills are out of the
  game, kept in `legacy/` in case players ever vote them back. Their damage went into weapon hits and spells, and every
  class was measured to kill within 10% of before.
- **The new spell system (SP2) is being built, not live.** You asked on 21 December for each class to get something
  new about every five levels now that sword skills are gone. A session is building it tonight. Nothing about it is in
  the game you play yet, and the design waits on your look on the approvals page.
- **The Armoury is in.** Weapons and armour climb a ladder for each class: shops sell the bottom rungs, the rest drops
  from where the monsters live. Our own nine pieces (bows, crossbows, hood, cloak, hat, skirt, grimoire) have your
  approved icons.
- **Floor 1 got its finishing pass from your playtest notes:**
  - Toad Pond is fuller and its camping spot dries up;
  - the Gate Hound fights in a pit with pillars to hide behind;
  - the rock grounds have real climbable tops;
  - the Hunters' Hall and the town outskirts are furnished;
  - country trails wind;
  - every ground chest opens.
- **Riding works.** The Fell Pony is in the game, all eight class looks sit on it, and the mount key works. New mounts
  are now built on Tibia's own mounts; you approved the Chime Hart's first frame.
- **Floors 1 and 2 speak Portuguese and Spanish.**
- **The lead is back with the first lead session** after the Duet try ("your back in charge").

"Seen" below means someone looked at it in the game client; "tested" means scripted characters went through the real
game on a test copy. Most of tonight's map work was seen in the client.

## 1. What's new

**Fighting and gear**
- **Sword skills shelved (SK1, SK2).** Seen on 11 December before the decision. The Twin Fang trial now asks for 1,000
  kills with a sword in hand and gives the off-hand strike. Tested.
- **Mana shields (your Q155 answer).** Both casters get a cheap mana shield at level 7: Mana Ward for the Arcanist,
  Mist Veil for the Mystic. Tested.
- **The Armoury (AR1 to AR5).** Every weapon and armour piece takes tiers and quality. `!upgrade` and the wiki show the
  next rung for your class. Our nine own pieces drop from archers, hexers, bandits and Floor 1's elites. Tested; the
  testers wear them and tier the bow. **The icons appear after the next client install, which happens on a server
  restart.**
- **Weapon Ascension (WA6, WA8).** Built and switched off: it waits for the real Floor 2 boss. Ascended weapons
  will show on the Discoveries page, the Hall of Fame and character pages.
- **Rewards worth keeping (RW2).** Floor 1 armour from real kills and the bosses' own reward kits are tested with real
  characters.
- **Party kills (your Q140 answer, QA23).** A party member counts a task or quest kill only if they would also share
  its experience. Tested.

**Floor 1, from your playtest**
- **Toad Pond:** 90 toads instead of 66, and a toad no longer comes back while someone stands in view of its spot, so
  standing still stops paying. Tested: 0 kills camping after the first minute, 40 walking.
- **The Gate Hound's pit:** four pillars that really block its howl, its stake and broken chain, bones. Tested, and
  seen in the client with five test characters.
- **The rock tops:** the Old Quarry's Upper Cut, the Shard Terraces and the Burrow Hills' Crown are rock crests with
  cliff faces now, not lawns fenced by boulders. Seen.
- **The Hunters' Hall and the outskirts:** racks, trophy stands and mounted heads; a woven temple carpet; closed garden
  fences and planted beds. Seen.
- **Ground chests:** three chests (Thornsnap Hollow, Waspgrass, Wolf Copse) could never open; now all 23 do. Tested
  chest by chest. The Sunken Grotto refusal you saw did not happen again in the test: please try it once more.
- **Party caves:** all eight played in the client, every stair worked. Seen.
- **Country trails wind** with rounded turns. Rendered and checked.

**Riding and mounts**
- The Fell Pony rides in the game for all eight class looks, and the mount key works. Seen.
- Building mounts from scratch stopped. New mounts are built on a Tibia mount's frames: the Chime Hart's east frame is
  approved; the Hornwater Steer is at round 4.

**Daily life**
- **One Journal page (N5, your Q58 answer).** The Journal opens on Tonight: your task, chests ready, the Season Path,
  the daily reward. The login streak is now the Season Path's first daily goal. The lucky climber and the Tower Quiz
  run on weekends only.
- **Company Board.** The board in Hearthgate's square lists who wants a group for the Gate Hound, the Axe-Lord and the
  other group fights. Tested with a real character.
- **Waycrystals between towns (R10b).** Runewright Mael sells the Highrest crystal too: the fare up is a gold sink.
- **Houses:** rugs from Housewright Orla, manor banners in the owner's colours, and paid houses on sale 24 hours after
  a floor opens. Tested.
- **Languages (6.3):** every person, quest, riddle and rumour on Floors 1 and 2 follows the player's language.

**Behind the scenes**
- **Exploit review finished (CR5).** A trade or a mailbox followed by a crash could copy items; both now save at once.
  Fifty bots used every custom system at once without a fault.
- **Floor 3 can't make Floor 1 a gold fountain (CR6).** No shop on any open floor pays too much for loot that drops
  lower down.
- **"Ask the Arbiter" (AI1).** A question box on every wiki page, built and tested without a key. It needs your
  key to go live (AI5).
- **Two AI designs wait for you (AI3, AI4):** Vesper as an AI info broker, and hired companions for players who play
  alone.
- **The night testers** now play on the real map, open ground chests and start as a real player of their level. Their
  runs from levels 10, 20 and 28 showed levels 10 to 20 on or ahead of the plan for the fighters.
- **Login screen:** it no longer flashes black while it loads.

## 2. Playtest checklist (under an hour)

Your full first-hour list is in `docs/playtests/2026-12-21-jay-checklist.md`. This one covers only today's changes.
The server needs a restart on the latest version first; a session does that, you don't. Write notes in `PLAYTEST.md`
in any words.

- [ ] **Toad Pond** (east of Hearthgate, levels 3 to 7, a new character or your GM with `/pos 1354, 1239, 7`).
  - Walk the trails for five minutes, then stand still at the junction where the Reed Beds meet the East Ponds for five.
  - *Working:* walking finds toads all the time; standing still, they stop coming back.
- [ ] **The Gate Hound's pit** (the Pass; fight it with a party of 3 or more, or just look around with your GM).
  - *Working:* the four pillars, the stake and the bones are there, and standing behind a pillar spares you the howl.
- [ ] **The rock tops:** climb the Old Quarry's Upper Cut, the Shard Terraces and the Burrow Hills' Crown.
  - *Working:* each is a rocky crest with cliff edges and its own ground, not a lawn inside a ring of boulders.
- [ ] **The Hunters' Hall** (north of Hearthgate's square).
  - *Working:* the ground floor feels like a hunters' hall: weapon racks, trophy stands, mounted heads.
- [ ] **The nine Armoury pieces:** on a Ranger, Arcanist or Mystic, hunt archers or bandits a while, or ask a session
  to put one in your backpack.
  - *Working:* our own icons show (not Tibia's); only that class can wear the piece, and `!upgrade` names the next rung.
- [ ] **Ground chests:** open the chests in Wolf Copse, Thornsnap Hollow, Waspgrass Fields and the Sunken Grotto under
  Toad Pond.
  - *Working:* each gives its reward the first time, then says how long until it fills again. No "sorry, not possible".
- [ ] **Riding** (any character with the Fell Pony): press the mount key.
  - *Working:* you sit on the pony in all four directions.

## 3. Waiting on you

From `python tools/check_records.py --waiting` and the approvals page, not from memory.

**Questions: none open** (updated 2026-12-22). You answered Q158 to Q164 on 22 December: "for the questions that you had earlier. i will take your recommendations on all of them." So: no item repairs (gear never wears out), new characters' potion money and the rat cellar stay as they are, item, monster and place names stay English in every language, Vesper sells only a secret's own riddle and talks through the Ask the Arbiter key and cap, and hired companions are about 60% of a player, cost about a tenth of an hour's income and never go to first boss kills, titles or PvP. The decisions are written out in full in `QUESTIONS.md`.

**On the approvals page** (`python tools/approvals.py serve`, then open it in your browser):
- **Designs:** the spell ladders without sword skills (SP2). (Vesper the AI info broker and hired companions: you approved both designs on 22 December, "Approve both", and both are now built on a test copy.)
- **Art:** the Arcanist's second addon (three sketches), the Ranger's finished Hawk Cowl, our pony beside a Tibia
  horse in the game.
- **Maps, for your look:** Toad Pond, the Gate Hound's pit, the rock tops, the Quarry's party cave, the Hunters' Hall,
  the outskirts, the winding trails, Smugglers' Ridge's own layout, the Fallen Bastion's fort, Highrest, Highrest's
  outskirts and Floor 2's ground fixes.

**The first public season's calendar (PL17, my call, you can veto; added 2026-12-22).** In `DESIGN.md` 4, and the
game reads every date from one file (`server/season_calendar.json`). Everything counts from the day you start the
season, so nothing moves if launch day moves:
- launch on a Saturday evening, with Floors 1 to 3; the day itself is picked when you announce the launch;
- 22 weeks (about five months) in all;
- a new floor goes on the server every two weeks: Floor 4 in week 3, Floor 10 in week 15;
- boss doors have no date (your answer to Q13: "its upon players being ready"), and the Stair Camp closes at the
  Axe-Lord's first kill;
- the last two weeks are the "Last Stand", then the wipe.
If you'd like a shorter season or floors every week, say so and only that one file changes.

**Things only you can do** (13 roadmap tasks marked for you; the ones that matter soonest):
- the Phase 1 first-hour sign-off (R0) and the Phase 2 and 4 checklists;
- "Ask the Arbiter" with a real key (AI5);
- choosing the Vanguard's face (WB2);
- the hero weapons design (HW1);
- the friends weekend (9.1, 9.3);
- shop prices and a host, before launch (7.3, 10.1).

## 4. Art and map requests

**Art** (`ART_REQUESTS.md`; I make all of these myself, you only judge them):
- **The art job, counted** (refreshed by `python tools/art_ledger.py`; the full table is `docs/ART_LEDGER.md`): 138 of 513 pieces are ours and approved (27%); 14 wait for the lead or Jay; 359 are not started.
- **New this fortnight:**
  - batch WA9: ascended weapon icons, low priority until the real Floor 2 boss;
  - the mounts built on Tibia bases: the Chime Hart (first frame approved) and the Hornwater Steer (round 4).
- **Still open from before, all with placeholders that work:**
  - RW (boss rewards and quest keepsakes);
  - HL5, HL7 and HL12 (Floor 2's people, garrison, elites and herds);
  - HL10 (Floor 2's mounts);
  - SH1 and SH3 (the Spire Shop, off until launch).
- **Waiting on you:** the Arcanist's second addon (pick a sketch) and the Ranger's Hawk Cowl.

**Maps** (`MAP_REQUESTS.md`): nothing new for you. All the map work above was done by the map sessions. The Old
Quarry's party cave goes back to the miners' camp at the next map rebuild and restart.

## 5. Still unfinished or unproven

- **The spell system (SP2) is being built, not live.** SP1 (making spells worth watching) waits on SP2 and your look.
- **The raid tank for Floor 2's Crowned Aurochs (FW4)** is built but not run; it needs the game client.
- **J5b, Floor 2's economy,** is being finished tonight by another session.
- **The Armoury icons and the Quarry cave** need the next server restart to show.
- **The night testers** still level more slowly than the plan above level 20. NR16's fair rerun is the newest
  measurement (`PLAYTEST_AUTO.md`).
