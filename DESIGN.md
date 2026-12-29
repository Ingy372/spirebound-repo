# Spirebound — Game Design (the game bible)

Version 3.0 — 2026-11-08. Written from Jay's design brief of 2026-11-08.

How to read this file:
- Plain lines are Jay's decisions. They are final unless Jay changes them.
- Lines marked **(Claude's call, Jay can veto)** are gaps Claude filled. To veto, write in `QUESTIONS.md` or `PLAYTEST.md` and the next session changes it.
- This file replaces the older design pack in `docs/` (v2.3, October 2026) wherever the two disagree. The old pack is kept as an idea bank: many details below (floor 1 layout, bosses, skull timers, party formula, secrets, the Underkeep) come from it.

---

## 1. What Spirebound is

An Open Tibia server shaped like a floating tower. Everyone starts on Floor 1. Each floor ends in a labyrinth with a boss room. The first time anyone kills a floor boss, the next floor opens for the whole server with a server-wide announcement. Players pick a difficulty when they create a character, all the way up to **Death Game**, where dying deletes the character.

It plays like Tibia (hunting, loot, skulls, houses, guilds, depots, parties, the four familiar vocations, gold/platinum/crystal coins) with SAO-style touches: a floor indicator, green/orange/red player cursors, an Info Broker who buys secrets, and a hidden dungeon under Floor 1 that grows as the tower opens.

### Why everyone climbs (Jay, 2026-11-27)
Jay: "i would lean in the direction of a place to conquer with a grand prize waiting at the top of the tower kinda thing." **(Claude's telling, Jay can veto; Q101):** at the summit waits the **Summit Wish**, one wish for whoever reaches it. Nobody is trapped in the Spire; everyone came by choice to win it. Floor 1's story, "The First Climb", follows a company that went up long ago and never came down. Full design, with the per-ground features, the Oathroom quest, cooking and Town Works: `docs/superpowers/specs/2026-11-27-floor1-depth-design.md`.

### Pillars (what every decision is checked against)
1. **The tower is shared.** Floors open for everyone. The server has one story, written by its players.
2. **PvP with teeth, not bullying.** Fights are real, but the game actively protects weaker and newer players. Toxicity is why Jay has quit servers, so this is the top priority.
3. **Exploration pays.** Secrets are everywhere and worth money, bragging rights, or both.
4. **Houses do things.** Houses are functional: portals, private boss rooms, gambling halls, gardens.
5. **Never pay-to-win.** The best gear and spells come only from playing. (Jay, 2026-11-23: "the shop should have some gear that gets outclassed later": shop starter gear is allowed, but gear earned by playing always beats it past the early levels.)
6. **Plain to learn.** Every quest says what to do next. No hour-long puzzles you can't figure out (Jay's own pain point).

### Naming rule
Original names inspired by SAO. No SAO character, place, item, or skill names anywhere a player can see. `tools/banned_names.txt` + `tools/check_names.py` enforce this on every build. Same for CipSoft monster/NPC/city names. **Tibia's item names stay** (Jay, 2026-11-27, Q85: "tibia items should keep tibia names. the only thing with unique names are custom items we have built"): ordinary Tibia items keep their Tibia names; only items we made ourselves get our own names.

---

## 2. Technology

| Piece | Choice | Why |
|---|---|---|
| Server engine | **Canary** (opentibiabr), pinned to release **v3.6.1** (July 2026), Tibia protocol **15.11** | Jay's choice. Most active OT engine, modern features, prebuilt Windows/Linux builds on every release. |
| Game client | **OTClient Redemption** (opentibiabr/otclient, the mehah line), pinned to release **4.2** (Nov 2026) | Supports protocols 13.00–15.25 incl. Canary. Lua modules let us add our own UI: floor indicator, cursor colors, Info Broker window. Prebuilt Windows builds exist. |
| Database | MariaDB (free) | Canary standard. |
| Development | Jay's Windows PC, run locally | Jay's choice. One setup script installs everything (free software only). |
| Automated testing | A Linux copy of the same server in Claude's cloud workspace and in GitHub Actions | So Claude can check every change boots before Jay ever sees it. |
| Later hosting | Rented Linux server, only after Jay and friends have fully tested | Jay's choice. Region: Miami / US East covers both North and South America, the biggest OT player base **(Claude's call, Jay can veto)**. |

### Art and assets
- Canary and OTClient 15.11 read Tibia's modern asset format (`appearances.dat` + sprite sheets).
- **Placeholders:** base Tibia sprites from the official 15.11 client files, as Jay asked. The setup script downloads them onto Jay's PC. **They are never committed to GitHub and never shipped to the public** (CipSoft owns them). Before public launch every placeholder is replaced by Jay's Grok art. **(Claude's call, Jay can veto: the "never committed" part protects the repo.)**
- Custom art goes in via a script that writes our own asset files (later phase). Every needed sprite is logged in `ART_REQUESTS.md` with a ready-to-paste Grok prompt.
- **Maps:** generated by scripts from text files Claude can edit (the old pack's ASCII map compiler, updated to 15.x item ids). Real map needs are logged in `MAP_REQUESTS.md`. Jay or another agent can replace any placeholder map later.

### Canary systems we switch off at launch **(Claude's call, Jay can veto)**
Canary ships many newer-Tibia systems. To keep Spirebound focused and avoid pay-to-win paths, these start **off**: the official coin store (replaced by our donation shop), Prey, the Exaltation Forge, the Wheel of Destiny, Charms, Imbuements, hunting tasks, and Tibia's daily reward. Each can be turned back on later as a design decision. Weapon proficiency (new in 15.11) stays **on**, because sword skills hook into it.

---

## 3. The tower

### 3.1 Floors
- 10 floors at launch. More added in updates.
- Each floor: a town (Floor 1 has two), hunting grounds, one "apex" spawn (see 3.5), a **field boss** guarding the only pass, a **labyrinth** behind the pass, and the **floor boss** room at the top of the labyrinth.
- Floor 1 is open at launch. Every other floor is sealed until its unlock.

| Floor | Name | Theme | Level band (hunting target) | Floor boss | **(Claude's call)** |
|---|---|---|---|---|---|
| 1 | Hearthgate Plains | meadows, ruins, windmills, river | 1–35 | Axe-Lord of the Stair | names and bands |
| 2 | Highrest Highlands | cliffs, herds, bone mesas | 35–60 | Crowned Aurochs | |
| 3 | Rootwell Fogwood | fog forest, giant roots | 60–90 | Sleeping Trunk (field boss: Mossback Warden) | Jay, 2026-12-23: Rootwell is one giant hollow tree (Q179); drifting fog with a setting to turn it down (Q180); Fog Lurkers hide only in marked thick fog (Q177); pets give no power for now (Q182: "lets shelf the idea"); pets medium-sized, six kinds, no breeding yet (Q174: "hold off on breeding"); the warm egg may be sold, a hatched pet never (Q183); the Sleeping Trunk is a tree that wakes up (Q175); plants heal gently alone and sharply in group grounds (Q176); the big sight is the Crown above the fog, and Lantern Mere's lake of lights stays as a place for a fishing event, a quest or luxury houses (Q181). Design: `docs/superpowers/specs/2026-12-23-floor3-design.md` |
| 4 | Lakehold | lake castle, islands, boats | 90–120 | Knight of the Closed Helm (field boss: Lake Knight) | |
| 5 | Ringhold | arena city, colosseum ruins | 120–160 | Empty Colossus (field boss: Arena Warden) | |
| 6 | Emberreach | volcanic badlands, forges | 160–200 | Cinder Matriarch | |
| 7 | Glasswater Marsh | swamp, crystal reeds | 200–250 | The Many-Mouthed | |
| 8 | Frostspire | snow peaks, ice caves | 250–300 | Rimebound Jarl | |
| 9 | The Hollow Bazaar | ruined merchant city, catacombs | 300–350 | The Ledger King | |
| 10 | The Cobalt Labyrinth | blue-lit stone maze | 350–400+ | **Azhrakkar, the Cerulean Ruin** (see 9.3) | |

Level bands are hunting targets, not doors. No level cap. Floors 2–5 use the October pack's bosses and monsters; every floor's roster lives in `maps/floors.py` **(Claude's call, 2026-11-08)**.

### 3.2 How a floor unlocks
1. The **field boss** at the pass must die once (anyone, any time). After that the labyrinth door is open forever for everyone.
2. The **floor boss** room is at the end of the labyrinth. Up to 20 players inside. **No PvP inside boss rooms** (Jay, 2026-12-22: "i think there should be no PVP inside of a boss room. that doesnt make any sense and doesnt create any situations other than griefing"; this replaces Q82's "PvP on above the protected level"): see 6.3. **No calendar** (Jay, 2026-11-27, Q13: "no set day when the boss doors open. its upon players being ready."): the room opens as soon as its requirements are met (on Floor 1, the Stair Key). The season's start date (`/launch start`) only marks the launch week (the first 7 days: the crowd boost and the cavebot's Floor 1 ban).
3. **First kill of a floor boss:**
   - opens the stair and the teleport gate to the next floor for everyone;
   - plays a server-wide gold announcement + bell: *"Floor 3 has been cleared by <names>! The way to Floor 4 is open."*;
   - opens the next wing of the Floor 1 hidden dungeon (3.4);
   - starts the house head-start window for the new floor's town (7.4);
   - carves the credited names on the Monument in Hearthgate (and later on the website).
4. **Credit:** anyone who damaged the boss, or healed someone who did, in the last 90 seconds. Top 20 by contribution if more qualify; at Floor 1's first Axe-Lord kill one guild takes at most 10 of the 20 places, the rest go to the next fighters outside it (Jay, 2026-11-27, Q91: "cap at 10. later boss fights the cap will be removed."). Credited players get a floor title ("Gatebreaker", "Hornbreaker", …) and the first-kill loot. *(The cosmetic weapon glow was built (FB8) and turned down by Jay once seen, 2026-12-23, Q169: "that is not a good reward ... we will need something different." It is removed; a different reward is to be proposed.)* The **last hit** gets the title "Last Blow (Floor N)" and a bound Last Blow Shard (an upgrade material, not a weapon or stats). *(From the old pack.)*
4b. **A raid is one party of eight** (Jay, 2026-12-23, Q188: "yes"): the game's party cap stays 8, and every raid boss is judged and tuned for eight.
5. **Enrage scales with headcount** so a stuck server can still be unstuck by a small group: enrage timer = 8 min × 8 ÷ players (max 60 min). Solo = 60 min, 4 players = 16 min, 8+ = 8 min. *(From the old pack.)*
6. **Repeat kills:** after the first kill the boss becomes repeatable from a portal beside the stair for parties of 1–5, once per character per 20 hours **(Claude's call)**.

### 3.3 Towns and safe zones
- Hearthgate (Floor 1) is our echo of SAO's starting city: same feeling (big temple plaza, where everyone begins and returns), original name and layout.
- **Safe zones are in towns only** (Jay's rule). Inside towns, depots and houses nobody can attack anyone. Everywhere else PvP is possible, with the protections in section 6.
- **One fully safe place on every floor (Jay, 2026-12-14, Q153):** "every floor should have at least 1 totally safe area from both monster and players. at least until floor 5, maybe further." On Floors 1 to 5 the place a climber arrives is a full protection zone: no player and no monster can hurt anyone there. Floor 1 has the temple and the Arrival Yard; Floor 2 has the arrival ledge (`maps/floor2_arrival.py`). Floors 6 and up: Jay decides when they are planned.
- **What Highrest (Floor 2) sells (Claude's call, Jay can veto; roadmap FB5, 2026-12-23):** a frontier town, not a second Hearthgate. It stocks everything a hunter of level 30 to 55 uses up or carries out: potions, arrows, bolts, spears, poison arrows and the quiver (Quartermaster Tavish); rope, shovel, torches, bags, food, fishing gear and parcels, labels and letters for the mailbox (Trader Gethin); rope and shovel at the ropewalk too, and the halter made in talk (Ropemaker Iwan); oat cake for riders (Stablehand Wyn); the Highland weapons, armour and runes. Everything is at Hearthgate's prices or the Floor 2 economy's (`tools/highrest_people.py`, read by `tools/economy_floor2.py`); great potions stay out (they need level 80). The services stay in Hearthgate, a Waycrystal away: the post office, the coach, the housewright's furniture kits, the tailor, the bounty warden, the guild office, the promoter. Woolfactor Petrin still waits for a buyer who never comes and Herdsman Cadoc minds the herds: neither trades.

### 3.4 The Floor 1 hidden dungeon: the Underkeep
- A dark stone dungeon under Hearthgate. Its entrance is itself a secret (drain grate by the river).
- One map that grows. A new wing opens each time **two** floors are cleared **(Claude's call)**: Wing 1 at launch (once found), Wing 2 when Floor 2 opens, Wing 3 at Floor 4, Wing 4 at Floor 6, Wing 5 at Floor 8, Wing 6 at Floor 10. Later seasons add more wings.
- Each wing is tuned to the floor that opened it, not to the player. A level 10 in Wing 5 should leave fast.
- Every wing hides at least one more secret (shop, boss, chest room, fishing pool).
- Sealed doors read: *"Sealed until the tower reaches Floor N."*
- **Wing 1 as a real dungeon (Jay, 2026-11-26, Q89: "yes. being honest i dont know how many people im going to get to help me play test. i may end up just being my self or maybe myself and one other person."):** corridors two or three tiles wide, guard rooms, cells, a collapsed and a flooded part, at least one loop and dead ends with rewards, one secret inside, about 50 monsters of three kinds and a mini-boss. Because the first playtests may be Jay alone or with one other person, everything on Floor 1 must be testable solo or as a pair (the Pilot party tools stand in for a party).

### 3.4b Small game in the open country (Jay, 2026-11-26, Q94: "fill in the empty land with small game monsters to help it feel less empty")
- The empty lawns between Floor 1's grounds hold harmless or nearly harmless small creatures in loose scatter, so the land feels alive. **(Claude's call, Jay can veto:)** original names, their own habits, tiny experience and loot so they never become the best farm, never on roads or near a ground's gate.

### 3.5 Apex spawns (from Jay's favorite hunt)
One layered, over-tuned spawn per floor that stays worth hunting long past its floor: an easy outer layer, a packed inner room, a semi-hidden rope spot to a big deeper spawn, and a hidden side dungeon with easier, denser monsters. Apex spawns sit in **Contested** PvP zones (6.3), so they create the fights Jay remembers.

### 3.6 Something always happening
Every 3 hours a world event fires on an open floor: Frenzy (apex spawn +50% respawn, +25% loot), Incursion (elite packs), Fishing Frenzy (rare-fish rate up), Wandering Champion (roaming mini-boss). Announced 10 minutes ahead. *(From the old pack, fishing event added.)*

**Floor Beacons (Jay, 2026-11-25: "r1 do it", from Grok's market research R1).** Players choose where the boost goes, instead of the server picking at random.
- Each open floor's town has a **Beacon of 4 fire bowls** (Hearthgate: east of the Monument; other towns: by the temple door). Players use a bowl with a **Beacon Ember** in their backpack (or use the Ember on it) to light it for **1 hour**.
- **Embers** (one kind, works on any floor's Beacon): field bosses always drop 2, hidden mini-bosses 1, elites 8% of the time, apex monsters 1.5%. (There are no taskmaster bosses yet; if they come, they drop Embers too.) *(Claude's call, Jay can veto.)*
- Each lit bowl gives everyone hunting on that floor **+5% experience and an extra 5% loot roll**. With **all 4 lit**, the floor's apex spawn refills fast: 3 extra apex monsters at its heart, each back 90 seconds after it dies. No damage bonus, so Contested PvP zones stay fair. `!beacon` shows the fires; the floor label shows "Beacon 2/4 (+10%, 45 min)".
- Every lighting is **announced server-wide with the names of who lit it**; the floor HUD shows how many slots are lit and for how long.
- Embers can be traded, so they are worth money. **One guild can hold at most 2 slots on a floor at a time** (stops a rich guild from keeping a floor lit for itself). *(Numbers: Claude's call, Jay can veto.)*
- The boosted creature of the day (roadmap J7) stays for now; it's a daily reason to try a different ground. *(Claude's call, Jay can veto.)*

---

### 3.7 Waycrystals (Jay's idea, 2026-11-26, Q94: "i would lean towards fill in the empty land with small game monsters to help it feel less empty. i had an idea to incorporate 'teleport crystals' to help players save time, to create a unique system, and to provide another area to burn player income. the teleport crystal can be set to instantly teleport you to town, or it can open a menu and teleport you to a training zone on that floor specifically. teleport crystals should come in 10 different colors for each floor and labeled accordingly.")
- Jay's own: ten crystals, one per floor, each its own colour and labelled with its floor; using one takes you to that floor's town, or opens a menu of that floor's hunting grounds. A time-saver and a gold sink.
- **(Claude's call, Jay can veto; Q95):** called Waycrystals ("Teleport Crystal" is SAO's item name). Right-click: a menu of the floor's town and the grounds whose level band you have reached (you arrive at the gate). Used up on arrival. Three seconds standing still; moving or taking damage cancels it; refused in a fight (any hit given or taken in the last few seconds), in boss rooms, arenas, the tutorial and party caves, and for floors not yet open. Sold by each floor's Runewright (never the donation shop) at about 4 minutes of that floor's hunting income (Floor 1: 150 gold); it replaces the old temple scroll. Prices come from `tools/balance.py`, which counts them as a sink.

### 3.8 Teasers and the Stair Camp (roadmap FU2, FU3) **(Claude's call, Jay can veto)**
Jay wants players to feel "come on guys we have to hurry and push to the next floor so we can....". Floor 1 only hints at what is above; nothing from a higher floor is switched on early. Full design: `docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md`; numbers in `tools/gen_teasers.py`.
- **The waiting quarter:** four closed places in Hearthgate, each with a keeper who names the floor it waits for and talks about the climb as the tower goes from sealed (Gate Hound alive) to unsealed (labyrinth open) to beaten (Axe-Lord's first kill): an empty stable (mounts, Floor 2), a boarded-up kennel (pets, Floor 3), a harbour office with no boats (Floor 4) and the cold Great Forge (Floor 6). Each keeper has one errand for a title, never power.
- **Teasers:** four rare Floor 1 finds that nothing can use yet (a strange warm egg, a lump of star-iron, an oversized bridle, a sea-chart of unknown water), about one per 8 hours of hunting their source. They trade, no NPC buys them, the Arbiter's ledger notes each one, and the right keeper reacts when shown one.
- **The Stair Camp:** from the season's start until the Axe-Lord's first kill, everyone level 8+ fills one server-wide bar with Quartermaster Reyne (supplies, Hearth Shards, scouting reports of labyrinth sectors really walked), capped at 120 points a day per character and 180 per account. Three milestones (Stocked, Charted, Forged) each switch on a small benefit for everyone for 48 hours on opening day (a ration of potions, +10% Floor 1 experience, two Beacon bowls lit for 24 hours); helpers get a keepsake title by their total. The Arbiter announces each milestone. There is no calendar (Q13): "opening day" is the first kill, so pushing early or preparing longer is the players' choice.

### 3.9 Stated numbers and pointers (Floor 1 review gaps 6 and 7) **(Claude's call, Jay can veto)**
- **Every level a text states comes from the rule itself** (`lib/spirebound/facts.lua`): the Journal, the starter letter, Guide Pell, the criers and the website read PvP protection, the free-death level, the first heal, the Gate Hound's level and party, house and promotion levels from the same place the game uses them. `tools/check_stated_numbers.py` fails the boot test when a written level and the real one disagree.
- **Pointers, once, when they are first needed** (`lib/spirebound/signposts.lua`): carrying meat from level 5 (cooking), the first dish, the first treasure map, the first familiarity point, the first Season Path points, the first task points (the task shop), the first title, the first aura, and level 12 (the Arbiter's ledger and `!petition`). Each is one line in the world's voice, said once per character; Guide Pell, Innkeeper Roan, the taskmasters and the Journal's "How do I..." say the same when asked. Hidden things (secrets, hidden beasts) get no pointer.
- **The first walk through town** (Jay, 2026-12-28; `lib/spirebound/tour.lua`): after Bramblejaw the player arrives in a room alone with Doorwarden Elka, who congratulates them, offers the quest Know Your Town and answers last questions. Its ten stops are the people who matter most to a newcomer, the taskmaster last; it ends with the Field Rat task and the way to the Ratwarren. (The ten, and its 200 gold and 300 experience: Claude's call, Jay can veto.)
- **Two hunting numbers Jay accepted (2026-12-24: "approve pt3-nf2-nr6-numbers-2026-12-24"; `docs/reviews/2026-12-24-pt3-nf2-nr6-numbers.md`).** Burrow Hills is Floor 1's fast ground: an efficient test character makes about 1.5 times the levelling ladder's experience there (about 82,500 an hour at level 13 against about 53,400), which at a real player's pace is about the plan, and it is kept that way on purpose. A careful solo Arcanist or Mystic dies at most **once an hour** on a hunting ground at its lowest posted level; `tools/balance.py` holds the limit and the night runs' measurements and fails a ground that breaks it.

## 4. Seasons

Jay's brief: 20–30 floors per season with seasonal resets; account-wide rewards carry across seasons. Recommend 100 permanent floors instead only if analysis says seasons won't hold a player base.

### Analysis and recommendation: **keep seasons.**
- Seasonal resets are a proven OT model. Cyntara (the server Jay remembers best) runs on seasons and is on its 19th version; its launch week is what Jay remembers most fondly. Every reset is a new "launch week" with a fresh race, which is the strongest population spike an OT server gets.
- Seasons directly fix the toxicity problem Jay cares about most: on permanent servers the level gap between veterans and newcomers grows forever, and that gap is what lets top guilds farm new players. A reset closes the gap every few months.
- 100 permanent floors would need roughly 4–10× the content before the server feels "complete", and the world-first race would happen only once per floor, ever.
- **Jay confirmed seasons on 2026-11-08** ("Seasons are a go").

### Season rules **(Claude's call, Jay can veto)**
- Season length: about **5 months**. Season 1 launches with 10 floors; content updates add floors through the season, target **25 floors** by season end (inside Jay's 20–30 range).
- Floors are built once and **remixed** in later seasons (new bosses mechanics, shuffled secrets, new Underkeep wings), so content keeps paying off.
- **Resets:** characters, levels, items, gold, houses, guilds' houses, and secret discoveries.
- **Carries over (account-wide):** titles, cosmetic outfits and mounts, Death Game titles, fishing collection log, explorer titles, donation-shop purchases (cosmetics), Hall of Fame entries (first clears, Death Game leaderboard).
- Old-season characters are frozen in a read-only "Hall of Seasons" on the website (name, level, achievements).
- Final two weeks of a season: "Last Stand" events (double XP weekends, the season's final boss rushes), announced well ahead.

### The first public season's calendar (roadmap PL17, 2026-12-22) **(Claude's call, Jay can veto)**
Every date the game reads is in one settings file, `server/season_calendar.json` (the game's copy is made by `python tools/gen_season.py`, and the boot test fails if they differ). Days count from the real start, the owner's `/launch start`, so nothing moves if the start day moves; `/season calendar` shows the dates.
- **Start:** a Saturday at 18:00 UTC, picked when Jay announces the launch (CR3). Not set yet: art, not code, sets the launch date.
- **Length:** 154 days (22 weeks, about five months). Every date below is a whole number of weeks from the start, so each falls on the launch's weekday (a Saturday evening, when most players are on). The launch week is the first 7 days (the crowd boost and the cavebot's first-week ban on Floor 1).
- **Floors:** Floors 1 to 3 at launch (Q54). Then a new floor goes on the server every week or two: Floor 4 two weeks in (day 14), then one every two weeks to Floor 10 on day 98, which leaves eight weeks to climb it before the Last Stand. Floors 11 and up come only when built, at most one a week, never promised by date (this replaces "launches with 10 floors" and the target of 25 above, which Q54 overtook).
- **Boss doors and the Stair Camp:** no date. A floor's boss door opens when players are ready (Jay, Q13: "no set day when the boss doors open. its upon players being ready."); the Stair Camp's bar closes at the Axe-Lord's first kill. A floor's planned day is when we put it on the server, never a lock on players.
- **Last Stand:** the last 14 days (from day 140), for LG3's events.
- **Wipe:** 154 days after the start; the date is announced with the start.
- **Weekends** (the lucky climber and the Tower Quiz, N5): Saturday and Sunday.

### Spire Chronicle: a season-long journey (Jay, 2026-11-25: "love the idea", from Grok's research R3)
- A **5-chapter goal track per season, shared across your whole account** (all your characters count). Chapters 1–2 teach the game (a guide for new players); chapters 3–5 ask for floor clears, Underkeep wings and secrets.
- Finishing it gives a **permanent Chronicle seal and title** that upgrades each season, a line on the Monument and a house trophy. **No experience or power carries over** into the next season: cosmetics and bragging rights only (seasons stay a fair race).
- It sits above the Season Path (Season Path = daily and weekly goals; Chronicle = the season-long story), and finished Chronicles show in the Hall of Seasons. *(Details: Claude's call, Jay can veto.)*
- **The five chapters** *(Claude's call, Jay can veto)*: 1 *Arrival*: level 8, choose a path, 100 monsters, a quest. 2 *The Climber's Trade*: level 20, a hunting task, 5 fish, a secret. 3 *Through the Pass*: a field boss, a floor boss, stand on Floor 2, light a Beacon fire. 4 *Under the Keep*: find the Underkeep, 5 secrets, a hidden beast, level 50. 5 *The Season's Climb*: stand on Floor 4, 5 floor bosses, 12 secrets, level 100.
- **Two Floor 1 chapters (2026-12-07)** *(Claude's call, Jay can veto)*: the Chronicle stopped at chapter 2 for anyone with only Floor 1, so two chapters go in after chapter 2 and the track has **seven**: 3 *Hearthgate's Own*: level 30, finish The First Climb, 10 hunting tasks, 10 Floor 1 bestiary entries. 4 *Dusk on the Wilds*: 3 Dusk Marks, level 35, 20 bestiary entries, finish After the Last Page. The old 3-5 become 5-7; records made before the change are re-read from their counts.

### Floor 1's last levels and its evenings (2026-12-07) *(Claude's call, Jay can veto)*
Levels 31-35 were Floor 1's longest band (about 4 real hours) with nothing new in it, and after the story a level-30 evening was tasks, chests, timers and rare rolls. Design: `docs/superpowers/specs/2026-12-07-floor1-last-levels-design.md`; numbers: `tools/gen_dusk.py` (checked by `tools/balance.py --check`). No new map, no new art.
- **Dusk writs:** from level 30, Quartermaster Reyne at the Stair Camp sells a 45-minute writ (about ten minutes of the top ground's gold, 2,100 now, once every 20 hours) that turns one of eight grounds into its evening version for the buyer and their party: packs of Dusk-touched monsters (the ground's own kinds, scaled to level 33, one new trick per ground), extra experience and coins and a small loot line on every Dusk kill, and after 30 Dusk kills a **Dusk elite** (eight named monsters on existing looks). The elite pays a **Dusk Mark**; 3 and 6 Marks a week pay task points and shards; 10 and 30 Marks in all give the titles Duskwalker and Warden of the Dusk. Dusk hunting pays about 1.25 times the top ground's experience (never more than 1.5 times), so levels 31-35 stay at least about 2.4 plan hours; every Dusk pack fits the ground's danger budget; the gate stays quiet.
- **After the Last Page:** three quests from Archivist Maren at levels 31, 33 and 35, after The First Climb, ending at Quartermaster Reyne before the Axe-Lord.
- **Band tasks:** Taskmaster Rhen adds two level-30 tasks (60 Dusk-touched monsters; 2 Dusk elites).
- **Floor 1 bestiary:** every open-world Floor 1 monster (never a secret one) has an entry that fills by kills; at each third of the page the title Field Naturalist, the aura Hunter's Tally, the title Floor 1 Bestiarist. A **trophy shelf** line counts the floor's trophies and keepsakes (full shelf: the title Keeper of the Shelf), and "Cartographer" (8.1) is given per floor, so Floor 1 alone reaches "Cartographer of Floor 1".
- **Tonight:** the Journal opens on one page with what this evening offers (writ, task, chests ready, the story, what is out in the world, the Season Path's daily and weekly goals with the daily reward, the Floor Beacon, the Spire Chronicle's chapter, collections). It is the one page for every daily and weekly reward (roadmap N5, Q58 answered 2026-12-08): the daily login streak is now the Season Path's first daily goal ("Come back today", same gold and potions); the hourly lucky climber and the Tower Quiz run on weekends only, as rare extras; the boosted creature stays, because the Arbiter now chooses it (AI2e, Q125). *(Claude's call, Jay can veto.)*
- Every character on the account adds to the same counts (levels and floors: the best any of them reached). Botting doesn't count. The seal's title grows with seasons finished: Chronicler, Seasoned Chronicler, Elder Chronicler, Grand Chronicler. The house trophy is a Chronicle Cup. Journal tab "Chronicle", or `!chronicle`.

---

## 5. Characters

### 5.1 Creating a character
Account is created on the website (or, while testing locally, by a script). A new character wakes in the **Arrival Yard** in Hearthgate with no vocation. A short guided path (under 10 minutes) teaches movement, combat, looting and the skill bar, and ends at the Registrar NPC, where the player picks:
1. **Vocation** (5.2)
2. **Difficulty mode** (5.4)
(Choosing in-game rather than on a website form works without a website and makes the choice feel like a moment. **Claude's call, Jay can veto.**)

### 5.2 Vocations (four, familiar to Tibia players)

| Spirebound name | Tibia equivalent | Weapon families | Role |
|---|---|---|---|
| **Vanguard** | Knight | Sword, Axe, Club (+ shield) | Tank, front line |
| **Ranger** | Paladin | Bow, Crossbow, Spear (throwing) | Ranged damage, some healing |
| **Arcanist** | Sorcerer | Wand ("spellblade" arts) | Area damage, big flashy spells |
| **Mystic** | Druid | Rod ("spellblade" arts) | Healer, support, nature damage |

Names are **(Claude's call, Jay can veto)**. Vocations keep Tibia's familiar feel: hit points, mana, capacity, skills (sword/axe/club/distance/shielding/magic level/fishing), and promotion at level 20 (Vanguard → Blade Warden, Ranger → Far Warden, Arcanist → High Arcanist, Mystic → Elder Mystic) for the familiar regeneration bump **(Claude's call)**.

Every vocation unlocks about 20 spells, including utility and support spells (Jay), listed in 5.3b. Attack power comes from the weapon's ordinary hit and the class's attack spells (sword skills are shelved, 5.3).

### 5.3 Sword skills (shelved)
**Shelved (Jay, 2026-12-11, after watching all 51 in game: "visually that was very disappointing ... it was either a single strike, wave, beam, or a sweep all around the character. nothing special at all from the spells tibia uses. i was drawn to it because of the combo idea and it being paired with spells too. but i think its just an extra system to keep track of. we might bring it back later and let players vote on it. but i am not a fan and think all focus should be put into spells instead.").** Design: `docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md`.

- **Out of the game (roadmap SK1, SK2, done 2026-12-11):** the six-button bar and its combo counter, all 51 abilities (six per weapon kind, and the Twin Fang's three), the combo rule, the gamemaster's tour command, and every line a player could read about them.
- **Kept, not destroyed:** the data, the spell script, the client bar and the tests are in `legacy/sword_skills/` with a note on how they were wired, so a later session can bring them back in a day if the players vote for it. Nothing of them loads in the game.
- **Nobody got weaker:** the damage they dealt is folded into the ordinary weapon hit and into each class's own attack spells (the `FOLD` table in `tools/balance.py`, checked by `balance.py --check` with a mana check, and measured with the self-playing testers before and after: `docs/playtests/measure/`). No new spells were added for it.
- **What leaned on them:** the Twin Fang (5.6) needs sword kills and gives the off-hand strike only; an Ascended weapon gives a small attack speed bonus in place of a longer combo window; the daily goal "land 25 combos" became "defeat 60 monsters" (same points).
- **Next:** the focus goes to spells. A review of every class's spells for the same fault Jay named (a strike, a wave, a beam, a sweep) goes to him before anything is reworked (roadmap SP1).

**Weapons and gear (Jay, 2026-12-11, on the Armoury plan: "lets go with B. 1. yes. they can be stronger 2. yes"):** every weapon and armour piece takes our systems, rare found weapons may be stronger than the quest weapon, and Vanguards get two-handed weapons. Design: `docs/superpowers/specs/2026-12-09-armoury-weapons-and-gear-for-every-taste-design.md`; roadmap AR1 to AR5.

### 5.3b Spells (Jay, 2026-11-08: "Each voc should have a decent amount of spells they can unlock. Make sure there are utility spells and support spells as well.")

**Spells** are every class's abilities: attacks, healing, support, utility, crowd control, runes, and (for the two mage vocations) the big magic. **The full design is `docs/design/spells.md`** (overhaul of 2026-11-13, Jay's brief: 15–25 original spells per vocation, a different unlock rhythm for each, roles kept, Tibia's solo curve with the Vanguard hardest and the Ranger easiest, a distinct look per vocation). Names, levels and numbers are **(Claude's call, Jay can veto any of them)**; exact numbers live in `server/data-spirebound/lib/spirebound/spells.lua`.

**The challenge is its own spell, and Rally Cry is a buff (Jay, 2026-12-24: "again it should be a totally different spell. let rally cry be a buff and either exeta res or the spell 'challenge me'. it can have a quest that has an upgrade that challenges all npcs in a 7x7 at a certain point."):** the Vanguard gets a separate challenge spell with Tibia's words, exeta res, working and looking like Tibia's challenge (its name in the spell list is the spell session's call); Rally Cry becomes a party buff and challenges nothing. A quest later gives the challenge an upgrade that challenges every monster in a 7x7 area (roadmap FB22; Jay wrote "npcs", read as the monsters around the Vanguard). What follows about Rally Cry's hold describes the challenge as built before this change; the hold, mana and cooldown move to the new spell.

**The tank holds a boss with a challenge (Jay, 2026-12-22: "i think we will need to have some form of challenge spell ... the challenge spell would probably be the much better option"):** the Vanguard's **Rally Cry** (level 15, 30 mana, every 2 s, as Tibia's own challenge spell) makes every wild monster within 3 tiles walk to the Vanguard and attack only them for 6 s, bosses and their guards included; a Vanguard casting it on cooldown keeps a boss on them until they die, leave or step into a safe zone. It never touches players or companions (the hired shieldbearer's own taunt is the same challenge). Iron Bastion and Aegis Ascendant's pulse are the same challenge for their own times. **The challenge is Tibia's own and the war banner is not part of it (Jay, 2026-12-23, Q193: "i didnt know the war banner was the new monster challenge spell. it should not be a combined effect. i honestly think we should keep exeta res (the spell tibia used for challenge monster) and the effects with it. tibia players know it, know its mechanics and how its works. i would save the war banner for a different thing entirely, like the buff you suggested."):** Rally Cry works and looks like Tibia's challenge spell, with Tibia's effect; the Standard of Defiance (level 56) is only a team buff: planted for 8 s, the planter and their party take 12% less damage within 4 tiles of it (the 12% is Claude's call, Jay can veto), and it calls no monsters. **The 6 s hold is Jay's (2026-12-23: "6 seconds is fine. Refer to what tibia uses for its challenge spell.")**: the cooldown and the details of how the hold works are measured against Tibia's own challenge spell (the Knight's) and changed to match where ours differ without a reason **(Claude's call, Jay can veto)**. Done 2026-12-23: the mana (30) and cooldown (2 s) now match it; the level (15), the 3-tile area and the script that keeps the hold differ on purpose (`docs/reviews/rally-cry-hold-2026-12-22.md`).

**How spells unlock:**
- Spells **unlock automatically when you reach their level** (Jay, 2026-11-08: "spells should be learned on level unlock, not gold"). No trainer, no cost. A message tells you what you just learned; `!spells` lists them.
- **2 per vocation are "Lost Arts"**: earned only by finishing every story quest on Floor 5 (level 120+) and Floor 8 (level 250+), never sold **(Claude's call)**.
- **Ammunition can't be conjured** (Jay). Arrows, bolts and spears are bought from NPCs, alongside potions; together they are the main everyday gold sink. Rune spells use up a blank rune.
- Incantations are our own words (not Tibia's), short and easy to type. Everything can also sit on a hotkey.

**What each vocation gets** (6 shared utilities, each learned at that vocation's own level, plus its own spells; counts and levels from `lib/spirebound/spells.lua`, 2026-12-21):

| Vocation | Own spells | Highlights (level) |
|---|---|---|
| Vanguard | 38 (44 in all), 19 of them by level 60 | Heavy Strike 1, Second Wind 3, Shield Bash 5, Crescent Cut 12, Whirlwind 18, Iron Reach 21, Iron Hide 29, Earthsplitter 32, Tremor Stomp 45, Standard of Defiance 56, Skyrend 90, Undying Oath 200, Aegis Ascendant 230, Mountainbreaker 300 |
| Ranger | 39 (45 in all), 20 of them by level 60 | Piercing Shot 1, Field Dressing 4, Recoil Shot 11, Scatter Shot 16, Ricochet 24, Radiant Shot 30, Sunburst Volley 44, Lance Shot 47, Falling Star 72, Dawnpiercer 80, Dawnstrider 230, Constellation 300 |
| Arcanist | 40 (46 in all), 22 of them by level 60 | Ember Strike 1, Mending Spark 4, Cinder Burst 6, Mana Ward 7, Fireburst Wave 14, Arc Beam 22, Gravity Well 37, Static Field 49, Stormcall 55, Skybrand 70, Inferno Core 80, Cinder Lance 100, Stormheart 230, Elemental Chaos 300 |
| Mystic | 41 (47 in all), 23 of them by level 60 | Frost Strike 1, Dewfall 2, Mend Other 5, Mist Veil 7, Springtide 17, Frost Wave 21, Bloomburst 31, Mass Mend 36, Thornfield 54, Linked Mend 57, Lifeseed 75, Verdant Renewal 100, Wildheart 230, Worldroot 300 |

**Each class on its own clock (roadmap SP2; Jay, 2026-12-21: "i want each class to receive spells at a different time, preferably that made sense. for example, mages reach tend to move to this training area at this time and this spell will suit it, where as rangers move to this area at this level, and this spell will be effective there ... last, the spell system has to create a rush of dopeamine. the game should feel addictive and like they dont want to put it down because they want to see what the next weapon, the next spell effect, the next cool visual unlock, etc."; on the direction put to him: "sounds good to me on spells").** Design: `docs/superpowers/specs/2026-12-21-spell-progression-design.md`; the lists are in `docs/design/spells.md` section 0. Levels, names and numbers are **(Claude's call, Jay can veto)**; the three stipulations are Jay's.

- **Levels 1 to 60:** every class learns its spells at its own levels, each placed where that class reaches the hunting ground the spell suits. Something new (a spell or a gear rung) at least every third level, and a big moment about every ten levels, never two classes' big moments on the same level.
- **Seven new spells:** Crescent Cut, Earthsplitter, Tremor Stomp (Vanguard); Lance Shot (Ranger); Cinder Burst, Static Field (Arcanist); Springtide (Mystic). **Spells that learn something later** in place of more buttons: Heavy Strike learns Hew (53), Piercing Shot learns Ambush (18), Recoil Shot learns Hobble (52), Ember Strike learns Brand (31), Ember Barrage ends in a Comet (52), Hailshards ends in a Spike (52). Ambush Shot and Searing Brand are folded into those; Double Nock becomes Rapid Volley at 58.
- **The unlock moment:** the new spell's own effect plays on the character (a big moment plays it at its grandest, on the squares around too), the screen names it, and it goes onto the action bar. The spell list always shows the one next unlock, greyed, with its level and nothing else.
- **Ranks:** three signature spells per class grow by being cast: rank 2 after 400 casts (5% stronger, a bigger look), rank 3 after 2,500 (10%). Nothing else has ranks. A cast counts only when it does its job in a real fight (it hurts a monster worth experience, heals what a monster took, or the shield takes a monster's hit), never in a safe zone or on players, and a rank adds nothing to damage against players.
- **The casters (Jay, Q155: the mana shield "is really the core mechanic of what they use to fight"):** Arcanist and Mystic damage to monsters rises from level 10 to x1.30 at level 22 and is held (the sword-skill fold gave them nothing; `tools/balance.py` `CASTER_STEP`). Mana Ward and Mist Veil stay at level 7 and cheap, and grow by being cast: after 40 casts each point of damage the shield takes costs 0.9 mana, after 250 casts 0.8. The shield warns when a quarter of the mana is left.
- **What players are not told** is in the design's section 4 and nowhere else. `python tools/check_sleepers.py` (also inside the wiki's and the website's own checks) fails if any text a player can read gives it away, and the self-playing testers are told nothing either (`tools/nightrun/spellkit.py`).

Shared utilities: Kindle (light), Wayfinder (find a player), Cleanse, Skystep (climb a level), Hearth Ration (food), Quickstep (haste).

Second pass (2026-11-17, Jay's brief to "spice up the spells"): area spells play out over time, telegraphed strikes, chains, knock-backs, roots, ground zones, forms at 230, capstones at 300, spells that look bigger as you level, **Elemental Clash** (two different elements in a row on one monster: +25% and a named burst), and 18 effects of our own. Details: `docs/design/spells.md` 3.5 and 6.

Rules: party buffs from the same spell don't stack; summons count as their owner for PvP (DESIGN 6.6 already does this); spells keep Tibia-style mana costs and group cooldowns (attack 2 s, healing 1 s, support 2 s; attack spells share the attack group).

### 5.4 Difficulty modes
**Three modes stay (Jay, 2026-11-27, Q110: "yes keep hardcore, i see no reason to remove it.").** Hardcore and Death Game characters keep the free blessings only below level 8 (Q80: "yes"; roadmap QA11): from level 8 their deaths can drop gear unless they bought blessings from the priest. Stepping down from Death Game removes the extra experience its bonus gave (Q14).

Chosen at creation. You can move **down** a difficulty at the Registrar (Death Game → Hardcore → Normal), **never up**.

| | Normal | Hardcore | Death Game |
|---|---|---|---|
| Death | Standard Tibia death penalty | Heavier penalty (below) | **Character is deleted** (retired to the Memorial) |
| XP bonus | — | +25% | +50% |
| Loot bonus | — | +15% | +30% |
| Cursor tag | none | small flame icon | skull-and-blade icon |
| Exclusive | — | Hardcore title | Death Game title, exclusive outfit, own leaderboard |

Bonus percentages are **(Claude's call, Jay can veto)**.

**Free deaths below level 30 (Jay, 2026-11-27, Q77: "normal characters below level 30"; was 50):** a Normal character below level 30 keeps its items and experience when it dies (roadmap QA3).

**Normal = standard Tibia:** you lose a share of your experience and skill progress on death, reduced by blessings bought with the command `!bless` (Jay, 2026-12-28: "you shouldnt have to talk to someone for a blessing"; the temple priest sells them too); with no blessings and no amulet you can drop items. Red/black skulls lose more (6.4).

**Hardcore (Claude's call):** experience and skill loss ×1.5. Blessings can only reduce the penalty by half (not fully). Item drop chance on death doubled. No amulet that prevents item loss. *How it works (engine limits, Claude's call):* the extra skill loss is a "skill debt" — half of what the death took must be re-trained before new progress counts (the engine can't remove skill progress from a script). Items get a second 10% roll per equipped item, which works out to exactly "doubled, blessings only remove half". An amulet of loss shatters on a Hardcore death and protects nothing.

**Death Game (Claude's call on details):**
- Death by monsters, bosses, traps or environment deletes the character. In practice: the character is **retired**, locked forever, and placed on the Memorial wall in Hearthgate and the website with level, floor reached and cause of death. The account keeps every title and cosmetic already earned.
- Exclusive rewards: title "Deathbound" on reaching level 50, the exclusive Death Game outfit at level 100 (outfit addons at 200/300), leaderboard by level and floors cleared. All are account-wide and carry across seasons.
- **Moving down:** a Death Game character can step down to Hardcore or Normal any time in town. It keeps cosmetics already earned, loses its leaderboard spot (listed as "stepped down at level X"), and can never return to Death Game.
- **Player killers can never delete a Death Game character.** See 6.6.

### 5.5 Experience, stages and money
- Medium rates with stages (faster early, slower later), **no level cap**. Starting stages **(Claude's call, tuned after playtests)**. Levels 1-50 were changed by Jay's answer to Q30 (2026-11-12): Floor 1 should last about 11-15 hours (FLOOR1_WILDS_PLAN.md Part 3). Levels 51+ get the same check when Floor 2 is planned (R10):

| Level | XP rate |
|---|---|
| 1–8 | 10× |
| 9–20 | 4× |
| 21–50 | 3× |
| 51–60 | 3× (Floor 2 on one stage: HL8, Q149 assumed) |
| 61+ | 4× (Q178; it was 15× at 61, falling to 2× past 400) |

**From level 61 (Jay, 2026-12-23, Q178: "yes"):** one lower multiplier from level 61 up, 4 times, on every floor, with Floor 3's and higher floors' monsters worth more to match, so each floor pays better than the one below and the planned hours per floor stay the same. Built 2026-12-23 (FX1's build step 1): `balance.py --check` fails if a floor pays no more than the one below, and every Weapon Mastery level still arrives at the character level it did before.

- Skill rate 10×, magic level 5×, loot rate 2×, fishing 5× **(Claude's call)**.
- **Currency:** Tibia's gold, platinum and crystal coins (100 gold = 1 platinum, 100 platinum = 1 crystal). Bank in every town. Looted coins stay in your backpack until you deposit them (Jay, 2026-11-27, Q76; roadmap QA4). **All gear can be traded, including each floor's best** (Jay, Q15: "you can trade the best gear. that makes an economy and market."). **Spirebound gear trades hand to hand, not on the engine's market (Claude's call, 2026-11-28, roadmap WA2):** the market keeps only an item's type, so a weapon's tier, familiarity and name would be lost; opening the market moves such items from the depot to the Store Inbox and says why.
- **Stamina:** standard Tibia stamina (full XP for the first hours of a day's play, reduced after) **(Claude's call, it also limits botting; Cyntara uses a similar system)**.

### 5.6 Dual wielding: the rare unique skill "Twin Fang"
- Earned in-game only. Never sold.
- Hidden trial on Floor 8 (itself a secret). To enter: Vanguard, sword skill 80+ (the Tibia skill number, not the shelved abilities), and 1,000 monsters killed with a sword in hand **(Claude's call; until 2026-12-11 it asked for 1,000 finished combos)**.
- **Rare:** only the first **3** characters per season to complete the trial get it. When the third is taken, the trial room seals with a server announcement **(Claude's call, Jay can veto the number)**.
- Effect: fight with a sword and an **empty shield hand**: every melee hit is followed by an off-hand strike (22% of the hit since review R21; it began at 50%). Its three own abilities are shelved with the sword skills (5.3), so the strike is the whole reward. You give up the shield's defense. Balanced so it is a distinct style, not a must-have. (The engine can't hold two weapons at once, so the second blade is the off-hand strike. **Claude's call, Jay can veto.**)
- The trial: a stone circle hidden in Floor 8's apex cave. Step on it with the requirements met and the Twin Fang Warden rises; defeat it to claim the skill.
- If a Twin Fang holder dies on Death Game or the season ends, the slot reopens next season (not mid-season) **(Claude's call)**.

---

## 6. PvP and community health (top priority)

Goal: real PvP that creates stories, with strong protection against strong guilds farming weaker players.

### 6.1 Cursors (SAO style, mapped onto Tibia skulls)
Our client colors the name and a cursor above each player:

| Cursor | Tibia skull | Meaning |
|---|---|---|
| **Green** | none | clean player |
| **Orange** | white / yellow / orange skull | attacked someone recently or committed a recent unjust kill; attacking them is safe |
| **Red** | red skull | murderer |
| **Dark red with black outline** | black skull | serial murderer **(Claude's call)** |

### 6.2 Safe zones
Towns only (Jay's rule): town streets, temple, depot, bank, shops, houses. No attacks of any kind inside.

### 6.3 Zone tiers (outside towns) — from Jay's own input in the old pack
| Tier | Where | Rule |
|---|---|---|
| **Guarded** | roads and fields near towns, Floor 1 starter fields | PvP possible, but an unjust kill here counts as 3 unjust kills (straight to red) and town guards hunt the killer for 30 min |
| **Open** | most hunting grounds, labyrinths, the Underkeep's first wings | normal skull rules |
| **Contested** | each floor's apex spawn | kills don't count as unjust and give no skull; killers earn Blood Marks (spent on supplies/cosmetics). Victims drop more items. *(Built as Q171 describes; Jay, 2026-12-23: "Q171: yes".)* Newbie protection still applies |
| **Deadzone** | apex inner layers, the Underkeep's deepest wings | Contested rules + bigger losses + the best XP/loot on the floor. Warning sign and a "Are you sure?" on first entry |
| **Boss room** | every boss room and hall, on every floor (private halls and house summoning circles too) | **No PvP** (Jay, 2026-12-22: "i think there should be no PVP inside of a boss room. that doesnt make any sense and doesnt create any situations other than griefing"): no player can hurt another by any path (swing, spell, area spell, field, summon or companion), whether the attacker or the target stands in the room; no skull, no unjust kill. Healing and party buffs still work, and area spells still hit the boss and its guards with players standing in them |

The current zone is shown in the corner of the client (icon + color).

### 6.4 Protections against farming weaker players **(Claude's call on all numbers, Jay can veto any of them)**

1. **Newbie protection:** below **level 20** you can't attack players and players can't attack you, everywhere, boss rooms (Jay, 2026-11-27, Q82: "yes"), Contested and Deadzone ground included. Jay, 2026-11-29: "level 50 is way to high ... have it as level 20 but players can opt out. also the protection level can grow as the level cap grows to discourage noob killing and give new people a chance." So: 20 on Floor 1, growing as floors open (a quarter of the highest open floor's top level, never below 20) **(math: Claude's call, Jay can veto, Q123)**; from level 10 a protected player may opt out with `!pvp` (locked for 24 hours after each change). Killing new players on purpose is watched and punished by the Arbiter (section 16). A new character also has 2 hours of play time protection regardless of level.
2. **Level-range protection:** outside Contested/Deadzone and boss rooms, you can't start a fight with a player below **70% of your level** (a level 200 can't attack a level 139). They can still defend themselves, and once they hit you, you can hit back. Skulled players (orange/red/black) are never protected by this.
3. **Outnumbered shield:** if 3 or more different players have hit you in the last 10 seconds, you take 10% less player damage per attacker beyond 2 (max 40% less). Fights stay winnable for small teams with good play (Jay's "fair PvP" memory) and masses of 4–10 lose their steamroll.
4. **Guild-farming shield:** if members of the same guild kill you twice within 6 hours outside a war, you get a 30-minute **Sanctuary**: that guild can't attack you and you can't attack them. Repeated triggers are logged for staff review.
5. **Bounties on red players:**
   - Every red skull automatically gets a system bounty paid from the killer's own fines.
   - Anyone can add gold to a bounty at the Bounty Board in any town.
   - Collected by killing the red player. Never pays out to the same IP, same guild, same party, or anyone who partied with the target in the last 24 hours (stops friends cashing in). *(Idea from Cyntara's WANTED system, which also refuses same-IP payouts.)*
6. **Consent-based guild wars:** a war only exists if both guild leaders sign it at the Guild Registrar (fee from both, sink). Terms set at signing: length (1–14 days), optional kill limit, optional surrender fee. War kills never cause skulls. Neither side can force a war; a guild can't re-declare on the same guild for 7 days after it ends.
7. **Harsh red-skull penalties:**

| Skull | You get it for | Lasts | Penalty |
|---|---|---|---|
| Orange (cursor) | 1–2 unjust kills in 24 h | 30 min per kill, max 2 h | killing you is justified |
| **Red** | 3 unjust kills in 24 h, or 5 in 7 days, or 10 in 30 days | 7 days after the last unjust kill | lose your whole backpack **and** equipment on death; death penalty ×2; can't enter town gates (guards attack); NPC trade only at the Outlaw Camp; can't enter boss rooms; automatic bounty |
| **Black** | 6 unjust kills in 24 h, or 10 in 7 days | 14 days after the last unjust kill | red penalties + can't use teleport gates or party-share XP; guards attack on sight |

8. **Bully multiplier:** an unjust kill on a player 30+ levels below you counts **double** toward skulls (except in Contested/Deadzone).

**Fair credit (roadmap R7, 2026-11-13, Claude's call on the numbers):** everyone who did at least 10% of the victim's health in the last minute shares a kill: each of them can earn the unjust kill, each of their guilds counts toward Sanctuary, and a bounty is split among them by damage (never to the target's party, guild, same-IP or anyone who partied with the target in the last 24 hours). The outnumbered shield counts only outside attackers who did at least 5% in the last 10 seconds. Healing a white, red or black skulled player removes your own newbie and level-range protection for 5 minutes. Murderers who die wake in the **Outlaw Camp** in the far west, not in a temple.

### 6.5 New-player welcome
- Guild recruitment board, a "looking for guild" flag and LFG chat channel (Jay: finding a clan was the hardest part).
- Mentor mode for parties lets high-level guildmates bring new players along (from the old pack). *(Built as Q172 describes: the leader's `!mentor on`, mentors earn nothing, newer members get half of what a mentor would have earned; Jay, 2026-12-23: "Q172: yes".)*

### 6.6 Death Game characters and player killers
**Rule: a Death Game character is only deleted by PvE.** **(Claude's call on mechanism, Jay can veto)**
- If **any other player** (not a party member, guildmate, or same-IP character) did **real damage** (at least 15% of max health) to the Death Game character in the 60 seconds before death, the death counts as a **PvP death**: the character is **not deleted**. It takes the Hardcore death penalty instead and respawns in the temple. (Roadmap R5, 2026-11-13.)
- A player's killing blow never deletes the character. A friend's killing blow only counts if that friend really fought (15%), so a friend can't "save" you by landing the last hit on a character the monsters were killing.
- **Dragged monsters:** if the monster that killed you hit another outside player in the last 30 seconds, it was dragged in: not PvE, not deleted.
- Party members, guildmates and same-IP characters don't count, so a friend can't "tag" you with 1 damage to make you immortal.
- **Retirement** frees the character's house, passes guild leadership to the next-highest member (or closes the guild), removes market offers, frees the character slot, and saves at once.
- **Unfair deaths:** a server crash or server lag is put right by a GM with `/restore <name>`; a player's own internet dropping is not (Q14, assumed).
- **Stepping down** costs the extra experience the harder mode's bonus gave (Q14, assumed). **Deathbound** is earned only by reaching level 50 alive on the Death Game.
- Death Game characters are also covered by newbie and level-range protection like everyone, and killing an unskulled Death Game character counts as **two** unjust kills.
- Every saved death is logged; staff can review patterns.

### 6.7 Spells in PvP (Jay, 2026-11-17)
Jay: "im split between full, letting effects happen and everything be kinda chaotic but also have a system of checks
for everything, so one class isnt to powerful... on the flip side, just because it sounds fun to me doesnt mean the
tibia community will go with it." Decided with Claude: **the proven Tibia core for controlling players, Jay's
counter system as terrain, and full chaos tested as a weekly arena event first.** The idea behind it: players
accept losing a path, they hate losing control of their character; terrain counters are decisions, not reflexes, so
bots and lag can't decide them.

- **Damage:** every hit between players is halved (Tibia's rule, already in the engine; black skulls take full).
  Burn and bleed ticks are halved too, and finisher/opener bonuses (Final Verdict, Mercy Shot, Ambush Shot) give half.
- **Holding players:** roots and slows last half as long on players (at least 1 s); afterwards the player can't be
  held again for 4 s. **Haste breaks slows and roots** (Quickstep, Swift Foot, Gale Step), as in Tibia.
- **Moving players:** only the Vanguard: **Iron Reach** pulls a player next to you, **Shield Bash** knocks one back
  and roots briefly. Every other push, pull or gather (Repulse, Gravity Well, Scatterwind, Tidecrash...) moves monsters only.
- **Terrain:** the Mystic's **Vinewall** (3 vines across your path, 20 s); **fire burns vines** (every Arcanist fire
  spell, burning ground, Firewake); the Arcanist's **Barrier Rune** (a 20 s wall; only Arcanists make and use it);
  the Ranger's **Breach Arrow** breaks the first vine or barrier ahead.
- **Cheat death:** Undying Oath works against players (the Vanguard's clutch, 2-minute cooldown); Lifeseed saves from
  monsters only.
- **Wild PvP:** one arena event a week where every push, pull, slow and root works on players at full strength, no
  immunity. If the community loves it, it can graduate to a zone (Deadzone).

| Class | PvP specialty | Its counters |
|---|---|---|
| Vanguard | pulls and pushes players, gap-closers, Undying Oath, shields allies | kited; walls stop its leaps |
| Ranger | range, escapes, roots from afar, finisher, breaks walls | weak up close; pulled in by the Vanguard |
| Arcanist | strongest beams and bursts, burning ground, Barrier Rune, Tailwind (party haste that frees from slows) | fragile; can't push or trap besides the barrier |
| Mystic | heals and cures, roots, Vinewall, paralysis rune | fire burns its walls; haste breaks its roots |

---

## 7. Social and housing

### 7.1 Parties
- Shared XP like Tibia, with a bonus so team hunting beats solo (Jay: most servers got this wrong). Party bonus: +50% per extra member and +10% per extra vocation in the party, split evenly **(Claude's call, 2026-11-26: was +30% from the old pack; the economy model (S1b) showed a party of four in a party cave earning only about 1.25x a solo hunter on the same ground, short of the group target of 1.5x)**. Party size up to 8, so a large-group ground (9.4) fits in one party **(Claude's call, 2026-11-16; was 6)**.
- Shared XP requires being within 30 tiles and the highest level being no more than 1.5× the lowest (Tibia uses 2/3), unless the leader turns on Mentor mode.

- **The Company Board** (Floor 1 review gap 3; spec `docs/superpowers/specs/2026-12-07-finding-a-group-design.md`) **(Claude's call, Jay can veto)**: who is looking for which group content, opened at the Stair Camp's notice board, by `!company` or from the Journal. Listing uses fixed choices only (the content, then a note from a short list: no free text to moderate); Join puts you straight into the leader's party through the game's own invite (Q144). Entries end when the leader logs out, unlists, joins another party, the company is full, or after 2 hours. When enough climbers wait for one fight, the Arbiter tells Floor 1 climbers of a fitting level in its own voice, at most once per fight every 15 minutes. One listing change every 10 seconds; no rewards; Floor 1 only; secret places never listed. Captain Dorrow, Hunter Brannoch, Archivist Maren and Guildwarden Sela point to it. `!lfg` stays for guilds.

### 7.2 Guilds
Founded at the Guild Registrar (gold fee, leader level 30+). Ranks, guild chat, guild bank **(Claude's call)**, recruitment board, wars by consent (6.4).

### 7.3 Houses: the ladder

Jay, 2026-11-28: *"we should build a tiered house system that gets slightly more expensive but increase in feature and quality as it goes along"*; *"make another paid for house that is still decent for a range of prices from 10$-50 per house. it wouldnt be a spire manor to any degree, but a good sized house varying in 1-3 stories"*; *"regular houses that are big medium and small that are acquired by good old in game cash. there should also be a few mansions that go for in game cash to keep things fair. but they dont have any special features except maybe a bank in the big expensive ones."* Full design: `docs/superpowers/specs/2026-11-28-housing-design.md`.

| Tier | Per town | Paid with | What it is |
|---|---|---|---|
| Spire Manor (7.6) | 1 | Spire Coins | The trophy, grander on each floor. |
| Estate | about 6, three grades | Spire Coins | 1, 2 or 3 storeys, fully furnished, 2 to 4 portals. No manor features. |
| Gold mansion | 2 or 3 | gold | Big, 2 storeys, no special features; the dearest one has a banker **(Jay)**. |
| House | the rest | gold | Small, medium or big (the six plans below). |

- **Hearthgate (Floor 1)** **(Claude's call, Jay can veto)**: the six estates stand in **the Estates of Hearthgate**, a walled, safe quarter just outside the east gate (where the east cabins were), along a cobbled lane: Willowmere, Brightwell and Lindenhall on the west side, Highcrest, Ashcourt and Rosewater on the east. Each has its own floor plan with real rooms (hall, kitchen, bedrooms, a portal room with the pads side by side, a trophy corner or study), and a hedged front garden with a gate, a path, a lamp, a tree and flower beds. Garden estates are 13 x 11 (one storey, about 100 floor tiles, more than a big gold house), town estates 13 x 12 on two storeys (about 220), Highcrest 15 x 13 on three (about 430). The two gold mansions are on Crown Row (two storeys of three rooms each; Crownhill has Banker Roswyn's office). Gold houses and gold mansions come bare (Jay, 2026-11-28: "the only ones you have to pre-furnish are the estates and manor"); Housewright Orla sells house decor for gold, and loose things left in a house stay there. Paid houses are 7 of Hearthgate's 52 homes (about one in seven; the cap is one in five).
- **Highrest (Floor 2)** **(Claude's call, Jay can veto)**: no quarter of their own; each pair of houses stands at the end of its own lane in Highrest's stone and timber with turf and slate roofs, fenced gardens and a view: Tarnside (the grand estate, a lake terrace) and Reedbank (a reed garden) on the lake's south shore; Chimefoot and Mesashade under the Chime Mesa with rock gardens; Haybarn and Larchgate on Barn Lane outside the west wall, their orchard and kitchen garden across the lane; the gold mansions Fleecegate and Ramsfold (Banker Odran) on Herders' Row outside the east wall, gardens across the track. **Hornwater Manor**, Floor 2's Spire Manor (8,500 coins), stands on the Hornwater's north bank at the end of the riverside walk: four storeys (26 x 15) with the guest wing inside, Steward Bramwell and Housekeeper Tansy, the larger kitchen garden behind the house and a landing stage on the river, its own boss room. They go on sale 24 hours after Floor 2 opens, announced twice (the hour when the floor opens, then the sale itself). Highrest has only six gold houses so far (Q152).
- **Estates (Claude's call):** Garden Estate (1 storey, 2 portals, 1,500 coins), Town Estate (2 storeys, 3 portals, 3,000), Grand Estate (3 storeys, 4 portals, 5,000); the same price on every floor. No rent.
- **Gold prices (Claude's call)** follow each floor's hunting income after supplies (`gold_h - supplies_h`, `tools/balance.py`): small, medium and big houses 4, 8 and 16 hours (Floor 1 keeps 1,000 gold a tile), gold mansion 80 hours (Floor 1: 140,000, rent 10,500 a week), grand gold mansion with the banker 150 hours (260,000, rent 17,500). Weekly rent from the bank, 7-day grace before it reverts (items to depot). Reverted houses relist at server save with an announcement (stops bot sniping).
- **Owning (Claude's call):** one gold house per character (as before) and one paid house per account, shared by every character on it (the others are made subowners at login). A character may hold both. Paid houses can't be sold or handed to another player (that would be real-money trading): they can only be traded up (pay the difference; the old house goes back on sale) or handed back. **Refund:** within 72 hours of buying, once per account per season, `!house refund` returns every coin.
- **Seasons (Claude's call):** gold houses reset with the season. A paid house stays with the account: the first character to log in next season gets it back. Everything inside that was not bought in the Spire Shop is wiped with the world (shop furniture comes back in the Store Inbox), so a paid house is never a vault across seasons.
- **Quiet owners (Claude's call):** if no character on the account logs in for 60 days, the paid house goes back on sale and the account keeps a deed for a free house of the same grade when one is free.
- **On sale (Claude's call):** each new floor's manor and estates go on sale 24 hours after the floor opens, at an announced hour, fixed price, first come. Unsold ones can be visited with `!tour` (7.6). The boss-killers' head start (7.4) is for gold houses only.

**House plans (Jay, 2026-11-26: "currently the housing options are boring and all the same. unique housing options with 1 grand mansion house that a player can buy for real money is what i was going for").** No two neighbouring homes are alike: each lot picks one of six plans (`maps/house_plans.py`): one room; two rooms; one room with a back yard; a living room with a side bedroom; two rooms with two beds; a snug single room. Among the cabins and huts stand double-size longhouses and boathouses, and some town houses have an upstairs. Every home has a bed and a few fixed pieces (the engine removes loose furniture from houses: the owner brings the rest), and rent follows floor space, so the cheap and the roomy are both on offer. *(Plans and rents: Claude's call, Jay can veto.)*

### 7.4 Head start
When a floor boss dies for the first time, the credited players get a 1-hour head start to buy one house each in the new floor's town at the listed price (capped at half the district). Then an announcement opens the rest. *(From the old pack.)*

### 7.5 House features (houses do things)

| Feature | How it works |
|---|---|
| **House Portals** (Jay) | Jay, 2026-11-28: *"all house can get a single teleport ... estates get 2-4 portals, and the manors get 6-9 portals."* *"gold houses get no free relocations. they have to use pay from the start. in the beginning make it a small fee and by change 3-4 it should really start to hurt the pocket. they do get a free relocation upon a new floor opening."* *"i think estates and manors should be able to set their portals to floors above."* Portals: house and gold mansion 1, estates 2/3/4, Spire Manor 6 on Floor 1 (+1 every third floor, 9 on Floor 10). The owner stands on the spot and says `!portal set <n>` (so a portal only points where its owner has stood); the first setting is free. `!portal` inside the house lists them. Moves after that: estates and manors 2 free per portal per season, gold houses none; then paid, 15 minutes, 45 minutes, 3 hours, 8 hours and 15 hours of the floor's hunting income (Floor 1: 550, 1,700, 6,700, 17,900, 33,500 gold), counted per portal and reset each season; the gold is destroyed. Every portal gets one free move when a new floor opens (it doesn't add up). Never boss rooms, secret interiors, Deadzones, Contested ground, labyrinths, the tutorial, party caves, houses or within 20 tiles of a floor boss door; never in a fight. Guests (the first names on the house's guest list) may use the portals: house 2, gold mansion 4, estate 4, manor 10, and only to a floor they have reached. Replaces the old "changed 3 times per character per season". **(Fees, guest limits and bans: Claude's call, Jay can veto.)** |
| **Summoning Circle: private boss rooms** (Jay) | In gold mansions and estates: spend a **Boss Sigil** (one per credited boss kill) to summon a private copy of that boss in the circle arena for you and your guests. Spire Manor has its own boss room under the house and needs no sigil. Every summon shares the per-character boss lock of the private hall (once per boss floor every 20 hours, the same lock a repeat kill sets), so a house never gives more kills than a diligent free player; it buys a guaranteed, unstolen fight. Loot normal; no world-first credit. **(Claude's call)** |
| **Fortune Hall — gambling ring** (Jay) | A house license that turns a room into a gambling hall. The host runs games (dice, high-low, duel betting in the house arena). **Gold coins only.** Shop currency and shop items can never be bet (blocked by the server, not just the rules). Max bet per round set by the server; the hall keeps a 5% cut that is destroyed (a gold sink); every bet is logged **(Claude's call on cut and limits)**. **Not in Season 1 (Jay, Q56).** The question recommended leaving it out of Season 1 until a professional has been asked about gambling with gold; Jay, 2026-12-08: *"i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."* It is switched off by one setting (`SpireHouses.FORTUNE_HALL_ENABLED`, FB7): `!fortune` and `!dice` refuse, nothing offers the license, and the rooms, the code and any license already held are kept. |
| Training Room | House training dummy, same rate as the town dummy. |
| Trophy Hall | Stands for boss trophies (cosmetic drops). Visitors see who you've beaten. |
| Garden & Fish Pond **(Claude's idea)** | Grow herbs for cooking; stock a pond with fish you caught (shows off your collection, slowly breeds bait). |
| Mannequins **(Claude's idea)** | Display outfits and gear sets. |
| Workshop Bench **(Claude's idea)** | Craft at home. *(Cut: Jay, Q57 and again 2026-12-23, Q185: "yes, same as last answer as well." Crafting stays with the five townspeople. No repairs: gear never wears out, Q160, Jay 2026-12-22.)* |
| Open House **(Claude's idea)** | Owners can open their house to the public for 2 hours; it appears on a list in town. Great for showing off and for gambling nights. |
| Guild Hall War Room **(Claude's idea)** | Guild halls get a war board showing active wars and a teleport to agreed war arenas. |

### 7.6 Spire Manor and what each tier has

Jay, 2026-11-11: *"pay to obtain only ... at least 3 levels high"*. Jay, 2026-11-26: *"unique housing options with 1 grand mansion house that a player can buy for real money is what i was going for"* and *"it needs to feel premium, and also have features that players would want to pay for, but not be totally game breaking."* Jay, 2026-11-28: one manor on every floor, Floor 1 *"$50-60"*, Floor 2 *"$75-100"*, and the price *"continues to increase"*.

One manor in each floor's town, sold only in the Spire Shop, one account at a time, no rent. Floor 1's is in Hearthgate: 5,500 Spire Coins (assumed 100 coins = $1; Floors 2-10: 8,500, 11,000, 13,500, 16,000, 19,000, 22,000, 26,000, 30,000, 37,500). Everything below is **(Claude's call, Jay can veto)**. The rule every perk follows: **space, comfort, convenience and show; never damage, defence, experience, loot, skill speed, or a way out of a fight.**

**What each tier has:**

| Feature | House | Gold mansion | Estate | Spire Manor |
|---|---|---|---|---|
| Bed, fixed furniture, storage | yes | yes | fully furnished | fully furnished |
| Portals (7.5) | 1 | 1 | 2-4 | 6 (Floor 1) |
| Portal look | blue (Jay: the pink one means a boss teleport) | blue | blue | blue |
| Exercise dummy (town rate) | - | 1 | 1 | 3 |
| Mannequins | 1 | 3 | 3 | 10 |
| Trophy stands | 2 | 6 | 6 | the whole gallery |
| Kitchen oven (cook at home) | yes (Jay, Q111/QA1b) | yes | yes | yes |
| Garden, fish pond (Jay, Q186: "not every house has to have a garden") | - | grand gold mansion only: 2 planters | garden 2, town 3, grand 4 planters | 4 planters and the pond (a fish a day) |
| Banker | - | in the dearest only **(Jay)** | - | Steward Aldous (bank) |
| Supplies and loot NPC (town prices) | - | - | - | Housekeeper Mirelle |
| Private depot / mailbox | - | - | mailbox | both |
| Summoning Circle (7.5) | - | with Boss Sigils | with Boss Sigils | own boss room, no sigil |
| Open House | 2 h once a day | 2 h once a day | 4 h once a day | 6 h twice a day |
| Fortune Hall license | 8 h of the floor's income in gold | same | same | free |
| Rent | weekly gold | weekly gold | none | none |
| `!tour` while unsold | - | - | yes | yes |

(The garden is small planters (Jay, 2026-12-23, Q186: "yes. and to specify not every house has to have a garden. that will add another layer of 'luxury' to some homes."): two to four planters where a house has a garden, a seed from a townsperson picked a day later as a cooking ingredient; only some houses get one. Roadmap HB6b.)

- **The Floor 1 manor:** four floors, nearly 900 tiles. Great hall with a fountain, dining hall with its kitchen, the steward's office with a private depot and mailbox; a trophy and mannequin gallery, a library and a training hall with three dummies; a master suite, a lounge and two guest rooms; the roof garden with its fish pond, a telescope and the **portal room** (six portals on a dais); under the house, the manor's own **boss room**. It comes furnished and the furniture is fixed.
- **Recall:** the manor's owner can say `!manor recall` at any hunting ground's gate and, after 3 seconds standing still and out of a fight, is back on the roof. (This replaces the old Waystone, `!manor travel` and `!manor home`: the portals do that job now.)
- **The manor grows with its floor:** Floors 1-3 the core set (2-3 add a larger kitchen garden and a guest wing); Floors 4-6 a booked private hunting ground; Floors 7-9 a host hall; Floor 10 a statue of the owner in every town. The private hunting ground gets its own question before it is built.
- **Guest houses (Jay, 2026-11-28: "spire manor should also include 2 full guest houses that are located on the ground. the owner of spire manor can decide to rent them out for in game money or use them as extra room and decoration"):** two furnished two-storey houses (7 x 8 inside) at the manor's entrance, mirror images either side of the walk that runs straight from the gate past the Keeper's statue to the manor's front door, with matching side gardens (Jay, 2026-11-28: "i would like the two guest houses to be at the entrance ... try to make it uniform and pretty"). The owner keeps one (the manor's guests may use it) or lets it with `!manor let <1|2> <weekly gold>`; a tenant says `!rent` at its door. It counts as the tenant's one gold house, with one portal on the gold-house rules, and the tenant can't enter the manor. Rent is capped at twice a big house's weekly rent; 15% of each payment is destroyed, the rest goes to the owner's bank; 7 days' notice to end a let, 7 days' grace for missed rent; tenancies end at the season reset; lets are listed on the town board. **(Claude's call, Q118, Jay can veto)**
- **Show:** the manor's gate sign carries its owner's name; a plaque on Manor Lane lists the estates' owners; the title **"Keeper of Spire Manor"**, kept for good.
- **`!tour` (Jay, 2026-11-28):** *"when a player walks up to the fence they will be stopped by a message telling them to type !tour. they will be accepted in for a 5 minute window."* For any unsold manor or estate: stepping up to its door tells non-owners to type `!tour`; `!tour` takes them inside for 5 minutes (a sign at each feature says what it does and what the house costs), nothing inside can be used or taken, and they are put back at the door when the time is up or the house sells.
- Every ordinary house feature (7.5) works in every tier as the table allows. `!manor` and `!house` show the list in game.

---

## 8. Exploration

### 8.1 Secrets
Hidden shops, dungeons, quests, bosses, fishing spots, NPCs, chests and Easter eggs. Target: **12 secrets per floor** at launch (120 total) **(Claude's call)**, with a mix of practical (dungeon, shop, quest reward) and flashy/silly (Jay: he'd sell the flashy ones and keep the useful ones).

**How it works (Jay's design):**
1. Each secret has a trigger point (a tile, a lever, an NPC phrase, a fishing catch, a timed event).
2. When a player touches or passes the trigger, the discovery is recorded as **theirs** (with time and floor). Message: *"You discovered <secret>. The Info Broker would pay for this."*
3. They can **sell** it to the Info Broker NPC (**Vesper**, original name) or **keep it private**.
4. **Selling** pays gold by tier (small / medium / large × floor) and makes the secret **public**: server-wide announcement (*"<player> has sold word of <secret> on Floor 4!"*) and it appears on the broker's list with directions. The seller gets an "Informant" credit on their profile.
5. **Keeping it private never locks anyone out.** Anyone else can find it the normal way. It's simply their secret until someone sells it.
6. Once public, nobody else can sell it. Players who found it earlier keep their discovery record (it still counts for explorer titles).

**What secrets pay (Jay, 2026-11-27):** "i feel like 1-3 secrets per floor should give gear, the rest can give special cosmetics or titles. players wont know what gives what so it will be up to them to decide if the secrets worth keeping, or rolling the dice to get an exclusive item." **Jay's clarification, same day (this is the rule):** "i do not want the location of the secret announced. the only hints i want for the secrets need to be coded in thick riddles. it should be incredibly difficult to find a secret through the hints alone. this will encourage heavy wondering and exploring of the server. rewards from secrets: (always) a medium gold reward. 1-3 exclusive items total that can only be obtained through secrets per floor. the rest of the rewards can be titles, cosmetics, pets, or auras." So: every hint is a riddle with no place names or directions; nothing else in the game points at a secret; Vesper's public list shows the riddle, not directions (Claude's reading; this replaces "with directions" in step 4 above; Q99). **(Claude's calls, Jay can veto:)** secret gear is a ring, amulet or boots, never a weapon or armour, and **can be traded** (Jay, 2026-11-27, Q100: "secret gear can be traded."); rare finds are announced and visible; each season's first finders get looks and titles only; rare roaming monsters, treasure maps, a Discoveries page and rumours. Full design: `docs/superpowers/specs/2026-11-27-adventure-layer-design.md`.

**Claude's calls:** sale payout = floor base × tier (small ×1, medium ×2, large ×4). Account-wide **explorer titles** carry across seasons (10, 50, 100 discoveries; "Cartographer" for finding every secret on a floor). A secret's interior is never required for the main path (floors, labyrinths, story quests).

### 8.2 Fishing
- Tibia's fishing skill, expanded **(Claude's call on all details)**:
  - Every floor has its own fish list; some fish only bite at night, in rain, during events, or with special bait.
  - Catches: food fish (ingredients for cooking, below), gold-value fish, rare cosmetics, treasure chests, **message bottles that start secrets**, and one **legendary fish per floor**.
  - Fishing collection log, account-wide, with titles ("Angler", "Master Angler", "Tower Angler"), carried across seasons.
  - Weekly Fishing Derby (biggest catch in 1 hour wins a trophy and gold).
  - Hidden fishing spots are secrets.
  - Anti-bot: a fish that "struggles" needs one extra click within a few seconds; unattended fishing catches only junk.

#### Cooking (a levelled skill with fight boosts)
Jay, Q111: "cooking should have fighting boosts behind it. i love the idea of different effects from different meals. that will also give unoffical roles to people outside of combat. if it is possible to add it as a skill that can be leveled i think i would prefer it." Jay, Q102: cooks must never have their food stolen. Details are **(Claude's call, Jay can veto)**; full design `docs/superpowers/specs/2026-11-27-cooking-skill-design.md`, numbers in `tools/gen_depth.py`.
- **Cooking 0 to 100**, raised by cooking (harder dishes give more; a dish outgrown by 20 levels gives none). A dish at exactly your level burns 20% of the time, falling to never at 10 levels above. Shown on the Journal's Cooking tab and with `!cooking`.
- **Cooking stations:** every camp fire, the Hearth, ovens and fireplaces (the Spire Manor's dining hall has its own oven). Using one opens the cooking window; ingredients go from the backpack straight to the dish in the backpack, never onto the ground.
- **Recipes are found by trying** two or three ingredients together, then kept in the Cookbook (Discoveries). Three innkeepers and the alchemist hint at the hard ones.
- **One meal at a time**, 30 minutes of play, ends on death. Families: Hearty (max health), Spiced (weapon damage), Broth (magic damage, mana), Ironskin (less damage taken), Mender's (stronger healing), Keen (critical hits), Warding (one element), Trail (speed). Tiers open at Cooking 0/20/40/60/80; a tier-1 damage meal is about +2%, tier 5 about +8%. Food never beats gear: `tools/balance.py` keeps a Masterwork meal under a quarter of what the floor's best gear adds.
- **Fine and Masterwork:** a cook 20 or 40 levels above the dish's tier makes it +25% or +50% stronger, with the cook's name on it. Dishes trade and sell on the market.
- **Feasts:** a combined dish set out at a station feeds the cook's party only (4 servings, 10 minutes, 60-minute meals); nobody can pick it up.
- Titles: Camp Cook (25), Hearth Cook (50), Master of the Hearth (100), Plains Gourmet (every Floor 1 dish).

### 8.3 Quests
**Gear and weapon progression (Jay, 2026-11-23)** is designed in `docs/superpowers/specs/2026-11-23-gear-progression-design.md`: a permanent style tree per character with two locked-in choices (**second version, Jay approved 2026-11-28:** `docs/superpowers/specs/2026-11-27-style-trees-v2.md`, sections 7-9 win: each class splits into two jobs, each job into an extreme final that pays with a minus or a balanced one; the path is chosen on first reaching Floor 2 and the final style at Mastery 20, around level 85; the class trainer sends a letter, runs a required five-minute sealed Path Trial for each option, then opens the choice window; no stance; monsters build resistance to holds; Reavers fight with an off-hand blade; no summoner, hero weapons parked), weapons swapped floor by floor with tiers (tier tokens) and familiarity, a clear checklist per floor in a "Next upgrade" window, and hidden mini-bosses. **A tier needs a level to wear** (Jay, 2026-11-27, Q86: "yes"): on Floor 1 tier 3 needs level 20, tier 4 level 25, tier 5 level 30; tiers 1-2 need none. Below that the piece can be carried and traded but not worn, and the Weaponsmith won't make a tier you can't wear yet. Crafting is no longer a gear path. **Weapon qualities (Jay, 2026-12-06: "i like the 4 categories oppose to 6 ... i dont want the game to hold your hand, i just want it to be balanced and fair"):** every class weapon is Poor, Average, Fine or Masterwork: one word, one number, weapons only (never armour), with a limit on bad luck for the best one; design `docs/superpowers/specs/2026-12-06-weapon-qualities-design.md` (numbers and smaller rules approved by Jay, Q135: "yes to all your calls"). The six weapon kinds are dropped (Jay, Q105). Jay approved it 2026-11-23; mastery respecs are sold in the donation shop (Jay: "that will be the only way to acquire one"). Jay confirmed on 2026-11-27 (Q87): "i want class mastery to reset with in game donation only" (no gold respec).

**Rewards worth keeping on Floor 1 (Claude's call, Jay can veto; 2026-12-07, design `docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md`):** ordinary Tibia armour drops from the monsters it fits (fur from the animal elites, metal from the bandits, ruin guards and the labyrinth's garrison; plate, steel, noble at most; golden, crown, knight and magic plate stay on the floors above), with no quality and never better than a class armour at tier 5; the Gate Hound and the Axe-Lord each drop a house trophy, a keepsake with a line of story and an aura, and the Axe-Lord one sidegrade shield, all with a limit on bad luck; every Floor 1 quest and story chapter gives one thing to keep (a keepsake, a title, an aura or an ordinary helmet). Numbers in `tools/floor1_rewards.py`.

Every floor has story quests and side quests. Every quest has a quest-log entry that names the next step. No required puzzle longer than about 15 minutes once understood. Hints exist in game (Jay hated unexplained hour-long quests). Each floor's story quests unlock a **perk choice** (pick 1 of 2), earned only, never sold *(from the old pack)*.

---

## 9. Monsters and bosses

### 9.1 Monsters
- Original names. Placeholder looks from base Tibia sprites. Final look from Jay's Grok art.
- Floor 1 list (from the old pack): Field Rat, Hopper Toad, Sproutling, Bristle Boar, Meadow Wolf (Grey Alpha elite), Field Shardling, Road Bandit (Bandit Captain elite), Thornsnap, Ruin Sentinel, Ruin Archer, Stonehorn Ram (apex).
- Every heavy hit is telegraphed (warning effect on the tiles, ~0.6 s, then damage). No instant kills without warning.

### 9.2 Floor 1 bosses (from the old pack)
- **Gate Hound** (field boss at the pass): three-headed hound, howl fear every 20 s, summons wolves at 50%.
- **Axe-Lord of the Stair** (floor boss): marked-tile cleaves; at 60% summons captains; below 25% switches to a long curved blade and a 3-tile line attack. The in-game strategy book only describes the first two phases.

### 9.2b Boss fights have mechanics (Jay, 2026-12-23)
Jay, on the Axe-Lord taking six players about five minutes: "no, 6 players at 5 minutes is probably ok. there should be boss mechanics that are happening. things to dodge, times to move in closer to the boss, times to move away, and other fun boss mechanics."
- The Axe-Lord's numbers stay: six players at about five minutes is fine.
- Every boss on Floors 1 and 2 gets mechanics the players have to play: attacks to dodge, moments to close in on the boss, moments to back away, and other fun mechanics, each warned before it lands (9.1). A boss is not only a big pile of health. Roadmap FB21; the mechanics themselves are designed by the combat session (Claude's call, Jay can veto).

### 9.3 Azhrakkar, the Cerulean Ruin (Jay's Gleam Eyes–inspired boss)
- **Where:** Floor 10 floor boss, at the end of the Cobalt Labyrinth (a three-level blue-lit maze), behind a huge sealed double door. Season 1's capstone boss **(Claude's call on placement)**.
- **Look:** a giant blue fiend carrying an enormous sword. Original design: no copied details beyond "giant blue fiend, huge sword, boss room at the end of a labyrinth". 2×2 tiles (64×64 sprite).
- **Fight (Claude's call):**
  - Phase 1 (100–70%): wide telegraphed sword sweeps (3-tile arc in front), a charging lunge in a line, heavy single hits on the tank.
  - Phase 2 (70–35%): the blade ignites with blue fire; sweeps leave burning tiles; summons 2 Cobalt Wardens; the boss turns to the furthest player before each lunge.
  - Phase 3 (below 35%): enrage-style "Ruin Dance": sweeps chain 3 times, the room's edges collapse into fire, and the aggro bounces between players every 10 seconds (Jay's most memorable fight: only a tank can survive a hit, and needs instant healing).
- Drops: Azhrakkar's Greatsword (the strongest sword in season 1, earned only), cosmetic horns, Boss Sigil, Last Blow Shard to the last hit.

---

### 9.4 How monsters spawn: habits, ground types and the floor recipe (Jay, 2026-11-16)

Jay, 2026-11-16: *"i think each spawn should be a little different. there shouldn't be one uniform rule across the board for how many monsters to a spawn... the system we currently have of 3 monsters per group isnt working either. it might be alright for one monster specifically... we need to have some kind of spawn rule or way to design every floors spawns so they are similar but not the same. also keeping in mind certain classes will hunt better at certain areas. we could make a certain area for all of them to train semi decent solo. but i think the best hunting grounds should have to be hunted as a group."* He agreed to the three layers below, and added: *"we should also create an occasional hunting ground that can support 4-8 players."*

**Layer 1. Every monster has a habit.** The habit belongs to the monster and goes with it to every ground it appears in. Which monster gets which habit is **(Claude's call, Jay can veto)**.

| Habit | How it spawns | Suits |
|---|---|---|
| Loner | always alone, well apart, tougher per monster | Vanguard |
| Pair | twos, sometimes a single | everyone |
| Pack | 3 to 5 that stay together, one of them a leader | groups; strong solo players |
| Swarm | 5 to 8 weak ones in a clump that die fast | Arcanist (area spells) |
| Colony | thin on the outside, thick round a nest | everyone outside, groups at the nest |
| Sentry | stands guard at fixed spots, often ranged | Ranger |

**Layer 2. Every hunting ground has a type.** The type says who the ground is for and how much danger it may hold.

| Type | Who hunts it | Reward target (per person, per hour) |
|---|---|---|
| Training ground | any class, solo, semi-decent; mostly loners and pairs | 100% (the floor's baseline) |
| Class ground | one class does clearly better; the others can hunt it, just slower | about 120% for the right class |
| Mixed ground | two or three habits side by side; fine solo, better as a pair | about 110% |
| Group ground | 3 to 4 players: mixed packs (a front-liner, a ranged one, a caster) that need a tank, damage and healing | about 150%, the floor's best |
| Large-group ground | 4 to 8 players; one per floor at most (Jay: "occasional") | about 175% |

- What makes a class ground (layout and habit together): **Vanguard**, tight tunnels and hard-hitting loners and pairs that walk up to you. **Ranger**, open ground and slow, tough monsters or sentries, with room to keep your distance. **Arcanist**, swarms. **Mystic**, long wearing fights (poison, monsters that heal or come back) where staying power and healing win. **(Claude's call.)**
- The reward targets come from the monsters and the layout, never from a hidden bonus. `tools/balance.py` holds them **(Claude's call on the numbers)**.
- One player far above a group ground's level may hunt it alone (Jay, 2026-11-16: "yes"). It must never be that player's best place to hunt.
- Party size goes from 6 to 8 so a large-group ground can be hunted in one party **(Claude's call)**.

**Layer 3. Every floor follows the same recipe, with one twist of its own.**
- Per floor, roughly: 1 or 2 training grounds, one class ground per class, 2 or 3 mixed grounds, 2 or 3 group grounds, and at most one large-group ground (usually the floor's apex spawn, 3.5).
- Each floor adds one new habit or behaviour that the floors below do not have (for example monsters that call their neighbours, or monsters that flee and come back). **(Claude's call per floor.)**
- No two grounds on a floor use the same habit in the same kind of layout.

**The danger budget replaces the head count.** Each monster has a weight: 1 for the floor's ordinary monster, less for a swarm monster, more for a loner or a leader. Each ground type has a budget for how much weight may come at a player at once, rising from the gate inward. Group and large-group grounds have budgets sized for their party. The checker (`tools/hunt_check.py`) enforces the budget of each ground's own type.

**One rule is the same everywhere:** the gate and the first stretch of every ground are quiet (Jay, 2026-11-14: no "nonstop monsters flooding to me" on walking in).

**Challenge, not calm (Jay, 2026-11-25).** *"i dont want things to be to calm. there should be challenge to the server and it to feel like a tibia ot, not apples to apples like real tibia."* And: *"spawns should be large and support a few people hunting in them at one time. certain points of the spawn can feel overwhelming (not every spawn) and force you back to the previous spawn. giving players a sense of power growth as well."* So:
- Only the gate and first stretch stay quiet. Past them, grounds are large and dense enough for a few hunters at once, with fast, OT-style respawn.
- Some grounds (not all) have an overwhelming spot: a nest, a deep room or a far end that a player at the ground's level can't hold and must back out of to the previous spawn, and comes back to once stronger.
- The danger budget is a ceiling against floods, not a target for emptiness; the numbers in `tools/balance.py` are set for challenge **(Claude's call on the numbers, Jay can veto)**.

**How monsters notice you (measured in the client, H0 and H0b, 2026-11-26).** Monsters on your floor notice you from at least 12 tiles, as soon as you come into view. A wall or corner between you does not delay them: every monster with a clear line went for the test character at once (270 of 270), and so did most behind a wall or round a corner (62 of 79). The rest (17) never came, because they had no way round to you. Monsters let go when you change level. Idle monsters (nobody to fight) drift about 3 to 5 tiles from where they stood within 40 seconds, at most 9. So map design, not wall cover, decides when a spawn wakes: a gate stays quiet only if its monsters are out of view (more than about 9 tiles across, 7 up or down) or walled off with no short way round.

## 10. Economy

- Gold / platinum / crystal coins. Gold enters from monster loot, quests, secrets sold to the broker, fishing. Gold leaves through: blessings, rent, travel fees, NPC supplies, guild/war fees, Fortune Hall cut, skull fines **(Claude's call on sink list)**. **No repairs: gear never wears out** (Jay, 2026-12-22, Q160, taking the recommendation: "for the questions that you had earlier. i will take your recommendations on all of them."); the other sinks take out enough gold.
- **What each class earns (Jay, 2026-12-26):** casters make "at least a little gold", the Vanguard "is typically the cash cow", because mana is "the cost of doing extra damage"; not a hard rule. Targets (Jay, Q200: "Yes, use that split"): gold kept after supplies, alone on the same ground, Vanguard 100%, Ranger about 70%, casters about 30% with 15 to 25% more experience an hour; every class profits comfortably to about level 20.
- **Help while a class is young (Claude's call, Jay can veto; 2026-12-26, from the four-hour test):** ordinary monsters hit a Vanguard 30% softer to level 20, 20% softer from 30 to 40 and not at all softer from 50; a Ranger, Arcanist or Mystic 15% softer to level 20, fading out by 30. To level 20 an Arcanist also gets 7 extra mana a second and a Mystic 6, fading out by 30. Bosses, mini-bosses and other players hit as hard as ever. Numbers in `lib/spirebound/difficulty.lua` (GUARD, YOUNG_MANA).
- Market in every town depot (Canary's built-in market).
- **Trade materials and crafting (Claude's call, Jay can veto; 2026-11-12):** every monster drops a material (honeycomb, wolf paw, turtle shell, rope belt...). NPCs pay almost nothing for materials, but town crafters turn them plus a fee into things no shop sells (sniper arrows, piercing bolts, outfit addons) or into supplies cheaper than the shop price. That is what makes hunters trade with each other. NPCs buy gear back at about a fifth of its price, so selling to players always pays more.
- **Burn-rate check:** `tools/gen_economy.py` models gold in and supplies out for every hunting ground and vocation and writes ECONOMY.md. The build fails if a vocation loses money where it is meant to hunt, or if a recipe isn't worth crafting.
- Numbers come from generated tables (`data/`, produced by `tools/gen_tables.py`), with an economy check that fails loudly if prices make no sense.

---

## 11. Monetization

- **Donation shop** (opens only at public launch, not during friend testing): cosmetics (outfits, mounts, auras, name effects), housing items (furniture, decorations, Fortune Hall table skins, mannequins), convenience (name change, extra character slot, extra depot space, house moving service).
- **Never pay-to-win:** nothing in the shop gives defense, healing, XP, skill speed or loot. **Exception (Jay, 2026-11-23: "the shop should have some gear that gets outclassed later. i believe that was a good idea and another chance for the server to make money"):** a starter gear set per class for levels 1-15 that cannot be tiered or improved and is beaten by the Floor 1 quest weapon at tier 2 (`docs/superpowers/specs/2026-11-23-gear-progression-design.md` 4.9). The best gear and spells come only from playing. No XP boosts, no loot boxes **(Claude's call: no XP boosts)**.
- Shop items can be sold to other players on the market for gold, so non-donors can earn cosmetics by playing **(Claude's call, Jay can veto)**.
- Shop currency and shop items can never be gambled (7.5).
- Account-wide cosmetics carry across seasons (4).

**The Spire Shop's catalogue (Jay, 2026-12-08: "Approve as written").** The full list of what the shop sells, its prices, coin packs, tokens, try-on and supporter rewards is `docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md`: 100 Spire Coins = $1; outfits with two addons each, looks-only mounts and tack sets, wings, auras and effects, name and profile looks, furniture sets, house staff who are company only (the bank, depot and seller stay Spire Manor features), houses, services, Death Game memorials, guild banners, one limited set per season, and supporter rewards that are given, never sold. Every look arrives as an unopened token that can be traded for gold. Never sold: XP, loot, potions, gold, upgrade materials, teleports, boss access, death protection, anything random, or anything otherwise only earned. The shop still opens only at public launch.

**Shop ideas (from research into other OT servers' shops, 2026-11-29; all eight kept, Q120, and folded into the catalogue above).** All of them follow the rule above: looks, comfort and convenience, never power.

1. **Death Game memorial cosmetics:** a fancy gravestone, statue or epitaph for your character's spot on the Memorial wall (Hearthgate and the website) when a Death Game character dies.
2. **Finisher and level-up effects:** a custom burst when you land a killing blow or gain a level (it was drawn for sword-skill finishers, shelved in 5.3; Q157). Looks only. The monster stays on its feet, frozen, until the picture strikes it, up to a second (Jay, 2026-12-27); the kill, experience and loot are unchanged, and one finisher plays at a time.
3. **House servants:** an NPC who lives in your house and works as a banker, cook or seller (official Tibia's "hirelings" are among its best sellers), plus outfits for them.
4. **Supporter milestones:** an exclusive outfit when an account's total shop spending passes a set amount (Gunzodus and Ezodus do this), and loyalty titles that grow with each month of support. Titles only, no skill bonus (Gunzodus's loyalty gives skills; ours must not).
5. **Guild banners and Spire Siege skins:** banners for guild halls and a look for the castle while your guild holds it.
6. **Fishing cosmetics:** glowing rods, mounted fish trophies and aquariums for houses.
7. **Name colours, floating titles, wings and auras** (the client supports wings, auras and particle trails).
8. **Seasonal limited cosmetics:** a few items sold only during one season, never again. Fits the season reset.

Pricing notes from the research: other servers sell coin packs with a small bonus on bigger packs, and their biggest sales days are double-points weekends; a full special outfit sells for the equivalent of about €20-80. Avoid mystery boxes (gambling laws in some countries, and they break the no-gambling rule above).

---

## 12. Bots and automation

Jay's rules (2026-11-08): *"Cave bot will be built in, but when it's enabled xp gain will be significantly reduced. Training manually will be much more beneficial. But it can be an option for when they afk or what not. The risk of course is being pked. Auto targeting is also going to need to be built in."*

**Background research:** Cyntara's written rules ban macros and outside programs, but its own client ships helper tools (a walker, a looter, experimental vBot support) and some rewards stay hidden from players who used the auto-walker recently. Spirebound goes further in the same direction: the helpers, cavebot included, are **built into our client**, and the game makes manual play clearly better.

**Built into the Spirebound client (allowed):**
- **Cavebot**: walks a route you record, attacks what it meets, loots, and uses supplies. Usable when you're away from the keyboard.
- **Auto-targeting**: picks the next monster for you.
- Auto-heal (spell or potion at the HP/mana % you set), auto-eat, ring/amulet refill, loot helper, hotkeys.

**The cost of the cavebot (Claude's call on numbers, Jay can veto):**
- While the cavebot is on, you get **45% of normal XP** (Jay, 2026-11-08: "You want the players to have a reason to bot occasionally") and **50% of normal loot** (Claude's call). Manual hunting is more than twice as good.
- The reduction stays for **10 minutes after you switch it off**, so nobody flicks it off just for a boss or a rare spawn (Claude's call, waiting on Jay: QUESTIONS Q11).
- No icon or marker shows who is botting (Jay). Being PKed is the risk you take (Jay); all normal PvP rules and protections still apply.
- Stamina still drains as usual.
- Secrets, rare chests and the Twin Fang trial never trigger while the cavebot is on, or within 10 minutes of using it.
- Boss rooms (field and floor bosses) refuse to let a cavebot character in.
- **Where it doesn't work at all (QA16; Q60, Claude's call; Jay, 2026-11-27: "cavebot needs to but turned on after the end of the first week. two weeks is two long."):** never in the four starter grounds (the Ratwarren, Toad Pond, Sproutling Glade, Waspgrass Fields), and nowhere on Floor 1 in the first 7 days of a season (the launch week, from the owner's `/launch start`). There a botting character earns no experience and no loot.
- **Followers:** a character in a party within 7 tiles of a botting member gets the same experience and loot cut (Q16).
- **No automatic spell rotation** in the client: the bot's attack helper and combo module are taken out by the installer (Q16).
- **Auto-targeting on its own (no cavebot) costs nothing.** It's a convenience for players at the keyboard **(Claude's call)**.

**In fights with players, the helpers only heal (Jay, 2026-11-25):** *"i think the bot should work for pvp strictly for healing. no auto hasting or auto counters to any pvp elements, strictly healing."*
- **When it applies:** from the moment a player hits you or you hit a player, until the combat lock wears off (Tibia's usual lock, about 1 minute). Against monsters everything works as normal. *(Claude's call)*
- **Still on:** auto-heal (healing spells and potions) and auto-eat.
- **Switched off:** auto-haste, auto attack spells, auto-targeting players, auto-casting clutch spells (Undying Oath, Lifeseed...), auto-breaking vines or barriers, and **automatic ring and amulet swaps** (putting on a protective amulet when a fight starts is a counter, not healing). *(the last one: Claude's call)*
- **The cavebot stops walking** when a player attacks: the character stands still and only heals until the lock ends, so it can't run away. Being PKed stays the risk of botting. *(Claude's call)*
- The server already limits how often anyone can heal, so a bot heals no faster than a person, only more reliably. If PvP tests show bot-healed characters are too hard to kill, add a short reaction delay to auto-heal during player fights.
- These limits are built into our client; a client changed to get around them falls under the hacked-client ban below.

**Not allowed:**
- Any third-party bot or modified client. Our client is the only allowed client.
- Auto-fishing (fishing has its own anti-AFK "struggle" click) **(Claude's call)**.
- Cheating the cavebot penalty (e.g. a hacked client that hides the cavebot) = immediate ban.

**Enforcement:**
- The client tells the server when the cavebot is on, and the server applies the XP/loot cut. The server also logs patterns that look like an unmarked bot (identical routes for 20+ minutes, 24-hour sessions with steady XP, impossibly fast reactions) for staff review. No automatic bans.
- Punishment for third-party bots or a hidden cavebot: first offense 7-day ban and removal of gains; second offense permanent.
- Up to **3 clients per computer** at once **(Claude's call, was 2; raised because of Jay's 2026-11-25 answer below; QUESTIONS Q53)**.
- Rules are published on the website and in game.

**Extra characters, multi-clienting and trainers (Jay, 2026-11-25):** *"i dont mind extra character, players playing multi accounts, or online trainers. that can push players in the direction of playing things they usually wouldnt otherwise. extra characters shouldnt be confided to town."* So extra characters play anywhere, with no town-only rule, and online trainers are allowed.

**Clean Count and Exile Ledger (from Grok's research R2, kept in the form Jay's answer allows):**
- The website shows **characters online and real people online side by side**, so nobody thinks the count is padded.
- Every ban for cheating (third-party bots, hacked clients, real-money trading) is **public with its reason** in the Exile Ledger on the website. A ban covers the person's other accounts too.
- Cheat detection runs on the server only (no scanning of players' computers).
- Not adopted: Grok's "one fighting character per person" rule (Jay's answer above).

---

## 13. Languages, time zone, players worldwide
- Plan for a worldwide player base. Launch languages: English, Portuguese (Brazil), Spanish (UI, NPC text, quest log, server messages) **(from the old pack)**. Polish is next.
- Server time and event times picked for the Americas overlap; weekly events alternate times so Europe and Asia get turns.
- Chat channels: World (English), Mundo (PT/ES), Trade, Help, LFG.

---

## 14. Production rules
- Placeholders everywhere so art and maps never block progress.
- Every needed sprite → `ART_REQUESTS.md` (32×32 Tibia style, frame counts, Grok prompt).
- Every needed real map → `MAP_REQUESTS.md`.
- Local Windows first; rented server only after Jay and friends finish testing.
- Nothing bought, no paid software, no deploys anywhere but Jay's PC.

## 15. Features players expect (from the top-server research)

Jay asked (2026-11-08) not to reinvent the wheel: look at what top servers share and what players expect. Research: `docs/RESEARCH_TOP_SERVERS_2026-11.md` (RubinOT, Aurera Global, Cyleria, Baiak-Ilusion, Gunzodus). Everything below is **(Claude's call, Jay can veto)** unless already decided elsewhere.

| Feature | Top servers with it | Spirebound plan |
|---|---|---|
| Own client, PC + Android | all 5 | OTClient Redemption already builds for Android: offer an Android client after the PC client is stable (phase 6) |
| Autoloot + loot highlight | RubinOT, Baiak, Cyleria | Server-side autoloot list (Canary has quick-loot built in) + rare-drop highlight and a loot channel |
| Built-in bot/cavebot | Cyleria, Aurera | Already decided (DESIGN 12): built in, 45% XP |
| Scheduled automatic events | all 5 | World events every 3 h (DESIGN 3.6) + automatic PvP events (below) + holiday events |
| Weekend rotating bonus | Cyleria, Gunzodus, RubinOT | Every weekend one bonus rotates: double XP, rapid respawn, double loot, double fishing, double skill |
| Guild territory war | RubinOT, Gunzodus, Cyleria, Baiak | **Spire Siege**: weekly castle on a floor plateau, held by a guild for a week (small XP/loot buff for the holders + a cosmetic banner). Level-scaled like Cyleria's Tower Siege so it isn't just "highest level wins" |
| Equal-footing PvP events | Cyleria, Gunzodus | Automated arena events (Last Man Standing, Team Rush, Capture the Banner) where everyone gets the same level, gear and skills for the event. Cosmetic rewards. Great for the anti-bullying goal. **Spire Pressure (Jay, 2026-11-25: "sure i like the way this sounds", Grok's research R4):** every 30 s everyone in the event deals +15% damage and loses 10% max HP, so fights end; anyone idle for 60 s is moved elsewhere in the arena; idle for 2 minutes = deserter (banned from events for 7 days, no rewards). Twice a week (Wednesday and Saturday) Capture the Banner runs as an objective match; Friday is Wild PvP day; the other days alternate Last Man Standing and Team Rush. Pressure stops rising after 7 steps (+105% damage, 30% health). The event's MVP (most takedowns) gets the Arena Champion statue west of the fountain in the Hearth Square until the next event *(numbers and days: Claude's call, Jay can veto)* |
| Offline / static training | Baiak, Gunzodus | Offline training statues in towns (Canary has offline training built in), slower than active training |
| Cast / livestream | Gunzodus, Baiak, RubinOT | Canary's built-in livestream ("cast") so people can watch others play; later a Twitch-linked cosmetic reward |
| Tasks, bestiary, bosstiary, boss timers | RubinOT, Gunzodus, Cyleria | **Hunting tasks** from each floor's Taskmaster, picked from a task window listing that floor's monsters (kill X, earn gold + task points for cosmetics/titles, and experience as well: Jay, 2026-12-23, "Yes they should pay xp as well". **Daily tasks** (Jay, Q170: "the first 3 tasks you completed were called daily tasks, and they gave a huge chunk of xp. every task after the dailies just gave you a scaled amount of xp"; "yes, three dailies total. one at 100, two at 70"): each character's first three hand-ins of the day pay 100%, 70% and 70% of the experience the task's kills gave, every later one a fifth, reset at the 10:00 server save; "accept the faster pace. we can always adjust later". The amounts are set in `tools/balance.py`, roadmap FB18); the bestiary is our own, in the Journal's Bestiary tab (section 8). **The client's own bestiary, bosstiary and boss cooldown windows are struck (FB11, 2026-12-23):** seen in a client after a Field Rat and the Gate Hound were killed, all three stay empty, because those windows read Tibia's own creature list and our monsters are not in it; the Boss Slots page beside them named one of Tibia's bosses, so all four and their buttons are hidden in our client (FB19). Boss timers stay a website feature |
| Daily rewards / season pass | Cyleria (daily points), RubinOT (battle pass) | **Season Path**: a free track every player earns by playing (daily/weekly goals) with cosmetics, titles and house items. No paid track at launch; if one is ever added it is cosmetic only (DESIGN 11) |
| Market, gold pouch, analyzers | expected on 15.x | Canary market; the client's hunting, loot, experience and damage analysers (seen working with our monsters in a client, FB11, 2026-12-23). **The gold pouch is struck (FB11):** there is none in the game; gold goes to the backpack by auto-loot and the bank holds the rest |
| Catch-up for new players | Gunzodus (0% loss to lvl 100) | Normal-mode characters lose nothing on death below level 30 (Jay, Q77); newcomers get faster skill training until level 50; mid-season XP boost for characters far below the server's median level |
| Wiki + Discord | Cyleria, RubinOT | Auto-generated wiki pages from our data files (monsters, items, spells) on the website; Discord announcements for floor clears and events |

**Lessons from why players quit, and our answer:**
- Pay-to-win → never (DESIGN 11).
- Short life / fear of resets → seasons are announced months ahead, account-wide rewards carry over (DESIGN 4).
- Bad first 2 hours → the guided Arrival Yard, no-loss deaths below 30 (Q77), test the first 2 hours in every playtest.
- Early XP too strong, then nothing to do → stages taper and floors unlock content over the season.
- Real-money traders, launch rushers → no character bazaar; RMT bans in the rules.
- Level gaps → seasons + catch-up + level-range PvP protection.
- Account theft, shop bugs → two-factor login on the website, automated tests on everything that touches the shop.
- Multi-client inflation → the website shows real people next to characters online (Clean Count, DESIGN 12).
- Real-money prize contests → never (Jay, 2026-11-25: "never planned on this").

## 16. AI in Spirebound (Jay, 2026-11-29)
Jay: "We're fully and openly embracing AI as part of Spirebound's identity." The tower is run by an in-story AI game master inspired by SAO's world-running AI, with its own original name: **the Arbiter** (Jay, 2026-12-02: "the Arbiter system will be what we be calling it. it sounds friendly enough to be accepted as a manager and guide but challenging enough to fight"). Jay's priority order: 1. a live game wiki with an AI helper; 2. the Arbiter runs world events (design document first); 3. an AI info broker who sells secrets (later); 4. hireable AI companions so solo players can do group content (later). Every AI answer comes only from the game's own data, never reveals secrets, is capped in cost and works offline without a key. Full plan: `docs/design/ai-roadmap.md`; the wiki: `docs/design/wiki.md`. **A floor stays off the wiki until it is unlocked in the game** (Jay, 2026-12-23, of Floor 2: "should be hidden until it's unlocked"; roadmap FB17). The Arbiter's upgrade (Jay, 2026-11-29: "make it stronger. i know ai can do much more for the server"): `docs/superpowers/specs/2026-11-29-arbiter-v2-design.md` (Jay approved it and every open Arbiter question, Q123-Q134, on 2026-12-02: "yes to all your recommendation"; the AI key comes once it is built and running).

**The public challenge (Jay, 2026-12-01: "im thinking about claiming it boldly and issuing it as a challenge ... frame it has AI(gamemaster) vs players"; "i dont plan to issue the challenge until the servers release. not upon alpha or beta phase.").** At public release Spirebound is announced openly as a server built by AI and run by AI, and the Arbiter challenges the players to beat its tower. Alpha, the friends test and beta are recruited quietly. The challenge goes out only when every item in `docs/CHALLENGE_READINESS.md` is ticked.
