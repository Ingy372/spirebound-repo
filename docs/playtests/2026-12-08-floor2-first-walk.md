# Floor 2's first walk in the client (2026-12-08, night)

Walked on Jay's live server (restarted by the lead at 23:55 with main at ccfaa71a), with Pilot test characters in the
real game client. Most of it was driven by the autopilot (`tools/autopilot_routes/f2walk_*.json`); the town, the
secrets, the house purchase and the boss try were played move by move with `tools/claude_play.py`.
About 100 screenshots, named by place, are in `.local/review/f2walk/` (Jay's PC only).

## What was walked

| Place | How | Result |
|---|---|---|
| Arrival | `/pilot jump` to Floor 2's landing, then on foot to the Switchback and the West Gate | Works, but see fault 9: the landing is inside the temple, not on a ledge on the Downs |
| Highrest by day | On foot: temple, square, Wool Hall, Moot, north gate, bank, forge, inn, trading house, quartermaster, outfitter, Ropewalk, winch, shut stable, herders' camp | All 19 townsfolk answer; every building looked into is furnished |
| Runewright | Bought one Verdant Waycrystal from Runewright Tesk (730 gold) | Works |
| Highrest at dusk | Square, temple front, forge lane, Rimside, Switchback, West Gate | Streets warmly lit; the Switchback is dark (fault 6) |
| The eight grounds | Autopilot, each at its own level with its own class where it has one: outside the gate, hub, centre, a crowd spot on each route | See the table below |
| The four party caves | Jumped to the foot of each cave's stairs | The Dry Wells and the Stampede Deeps are pitch dark; the other two are torchlit. Monsters stood near the foot of the stairs in three caves (fixed) |
| Open land | Looked at from each spot: rope bridge, waterfall pool, Falls Mesa lip, lake jetty, bone chime, standing stones, waystation, herders' camp, barn, scorched hollow, winch, grotto | All there and finished-looking |
| Herds | All 11 herd spots | 3 to 5 animals grazing at every spot |
| The Pass | Looked at from each spot: the Pass road, arena, three labyrinth levels and their stairs, the boss hall's way out, the Roost and its rope spot, the brood cellar | All reachable. The Roost was empty when I looked |
| Houses | Walked the lanes to all nine houses; bought Fleecegate Mansion with `!buyhouse` | Bought (780,000 gold) |
| Secrets | Dry Cistern (a shovel on the cracked flagstone), Barn Pedlar (buy from her), Bone Chime (strike it three times) | All three found the way a player would |
| Horn Brute | A Pilot Vanguard and a Pilot Mystic, both level 60 | Not a fair test (see below) |

### The grounds, ground by ground (on the live map, before my fixes)

| Ground | Who walked it | Gate and first screen | Further in |
|---|---|---|---|
| Grazing Downs (training) | Vanguard 38 | Quiet (1 grazer seen from the hub) | 18 grazers in sight, 8 next to it on the way to the Shearing Fold; down to 33% health; no death |
| Strider Flats (Arcanist) | Arcanist 40 | **Not quiet:** 7 Dust Striders reached it 6 tiles past the hub; died in 10 seconds | Not reached |
| Ridgecat Crags (Vanguard) | Vanguard 46 | Quiet | Fine: lowest health 42%, 84 kills |
| Blighthive Gully (Mystic) | Mystic 48, twice | Quiet for the first 12 tiles | Died both times at the Hive Tree: the nest sits across the only way north (fault 3) |
| Hornpath Ridge (mixed) | Vanguard 44 | Quiet | Stepped onto the party cave's stairs mid-fight, fell into the cave and died there (fixed: fault 2) |
| Dustwind Steppe (mixed) | Vanguard 50 | **Not quiet:** 17 in sight, died 7 tiles from the hub | Not reached |
| Cutthroat Mesa (Ranger) | Ranger 52 | **Not quiet:** a Hill Cutthroat attacked at the hub; died 7 tiles out | Not reached |
| Bullrun Canyon (group, walked alone) | Vanguard 56 | **Not quiet:** 16 in sight, died 9 tiles from the hub | Not reached (a group ground, so a solo death deeper in is fair; at the gate it is not) |

Every ground reads as a finished place at eye level: rock, hedges, thickets, bones, nests and the themed things show
up as meant, and nothing looked like a box.

## The faults, worst first

1. **Four of the eight gates were not quiet (fixed, needs a restart).** On Strider Flats, Dustwind Steppe, Cutthroat
   Mesa and Bullrun Canyon a lone climber was attacked within the first screen and died. Groups stood 11 to 13 tiles
   from the hub, and a monster notices anyone on its screen. *Fixed in `maps/floor2_grounds.py`:* no monster now stands
   within 16 tiles across or 13 up or down of any hub or gate. The groups that did are moved to the nearest open spot
   further in, so every ground keeps its monster count, habits and routes; `balance.py --check` passes. Counted on the
   new map: 0 monsters inside that box on all eight grounds (it was 6 to 17 before).
2. **Party-cave stairs in the middle of a path (fixed, needs a restart).** On Hornpath Ridge (2204, 1169) the way down
   lay on the spine path, and the Gully's, the Steppe's and the Canyon's stood in the open too. A player backing up in a
   fight drops into a party cave. *Fixed:* each way down now ends a one-wide passage cut three tiles deep into the rock
   beside a lane (rock or thicket on both sides and behind), with the cave's sign at its mouth. No cave group stands
   within a screen of the foot of the stairs (it was about 6 in sight in three caves), so a wrong step can be climbed
   back. New places: Ridge (2199, 1163), Gully (2264, 1207), Steppe (2101, 1155), Canyon (2071, 1099).
3. **The Hive Tree blocks the Gully for a lone Mystic (bigger, for the lead).** The nest (about 22 Blight Wasps, kept
   thick on purpose for parties) sits across the Gully's only ravine north, near (2266, 1202). A lone Mystic at level
   48 died there twice, with 31 to 34 wasps in sight, so the Gully's northern routes cannot be reached alone. FW2's
   "Done when" (a lone climber walks every loop) cannot be met while the nest stands on the way. The choice is a
   design one: a way round the nest, or a thinner nest.
4. **The training ground is hard (bigger, for the lead).** On Grazing Downs a level 38 Vanguard met 18 Horned Grazers in
   sight and 8 next to it on the way to the Shearing Fold, and fell to 33% health. That is much busier than a training
   ground should be. The gate fix moved three of its groups deeper, which may make the middle busier still. It wants a
   look at the numbers, not only the places.
5. **The hub fires were cold (fixed, needs a restart).** Every hub's fire ring was item 1996, an empty stone ring that
   gives no light, so the hubs were dark at night. *Fixed:* a kettle over a burning fire (2003, gives light, burns no
   one). The ground beyond stays unlit, and the Dry Wells and the Stampede Deeps stay pitch dark.
6. **The Switchback is dark at dusk (for the lead).** Its 10 lamps are the lamplighter's: they are unlit until the
   evening event lights them, so the main road into town was dark when I walked it at dusk. This may be the event
   working as designed; if so, the lamps should already be lit when night falls.
7. **The lighting builder counts the cold stone ring as a light (for the lead).** `maps/lighting.py` lists item 1996 as
   a light of 7, but it gives none. Any road whose only nearby "light" is such a ring is really dark. Fixing the table
   may add lamps on Floor 1 too, so I left it alone.
8. **Shops sent Floor 2 loot to Floor 1 (fixed, needs a restart).** Runewright Tesk and Trader Gethin told a climber
   with creature loot to see Trader Osric "upstairs in the Hearth's bank" on Floor 1. *Fixed:* Highrest's shopkeepers now
   name Outfitter Rhosyn on Winch Lane, and Rhosyn herself just trades (with a new in-game test).
9. **The arrival is not where the plan put it (for the lead).** The plan (section 4) says the stair from Floor 1 arrives
   on a ledge on the Downs with a view to the town. The build puts the landing inside Highrest's temple (2168, 1224),
   so nobody walks the Switchback up on arriving.
10. **Small ones, not fixed:** Taskmaster Doral does not answer "job". Banker Odran's "job" is the stock bank line.
    The Crags' centre point is on the Cat's Tor rock, so the autopilot stops 5 tiles short (not a player problem).
    The Roost was empty when I looked.

## What I fixed (all on main, none live yet)

| Commit | What | Needs a live restart |
|---|---|---|
| 0c00e260 | The quiet round every hub and gate (fault 1); Highrest's shops name Rhosyn (fault 8) | Yes |
| 84a717a4 | The party caves' ways down in dead ends, with a quiet foot of the stairs (fault 2); lit hub fires (fault 5); the quiet zone measured from every monster | Yes |

Each was built from a clean copy of main: walk test 39 grounds, Floor 2 finished check 0 bare / 0 straight / 0 shared,
Floor 2 lighting 0 problems, names clean, records 0 errors, `balance.py --check` passes. Boot test on my own test copy
(`/root/sbtest_f2w`, never the live one): 492 in-game tests, 0 errors.

**Before the restart:** Fleecegate Mansion (house 226) is now owned by Pilot Vanguard, a test character. It can be
given back with a GM command if a real player should have the first chance at it.

## What is left

- A restart of the live server to put the two fixes in, then a second walk of Strider Flats, Dustwind Steppe,
  Cutthroat Mesa and Bullrun Canyon from the gate, and of the Ridge's moved cave entrance.
- Faults 3, 4, 6, 7 and 9 (design choices for the lead).
- R13b still has to pass at every ground's level (it did not tonight: five deaths).

## What I could not test, and why

- **The Horn Brute and the Crowned Aurochs as fair fights.** My two Pilots (a level 60 Vanguard and Mystic) went in.
  The Mystic, with only 430 health, died to the Brute's charges, and the Brute was not beaten. A fair fight needs a
  full party; the tools allow more clients through the second and third autopilot accounts, but I did not get to it.
  The Crowned Aurochs' hall stays shut until the Pass guardian falls, so it could not be reached.
- **Walking from the Pass to the boss hall on foot.** I jumped to each point of the Pass, the labyrinth and the hall
  instead of walking the whole way, so HL4's party walk is still not proven.
- **The fixed map in the client.** The two fixes are not live (no restart allowed), so they are checked by the build,
  the counts and the boot test only.
- **An evening event and full night in town.** I saw Highrest at dusk but no evening event happened while I was there.
- **A herd bolting when one is hurt.** Herds were seen at all 11 spots, and the autopilot killed a few animals in
  passing, but I did not watch the rest of a herd run off.

## Second batch of fixes (after the lead's calls, same night)

All on main in one commit, built from a clean copy and boot-tested on my own test copy. **Needs a live restart.**

- **Blighthive Gully, a way round the Hive Tree (fault 3):** a three-wide ravine now climbs each side wall from the
  middle bays to the high bays, 14 or more tiles from the nest's groups, which now sit round the tree itself. A lone
  Mystic can reach every route without passing the nest; the Hive Tree is a place a party chooses to go into. The nest
  keeps its numbers.
- **Grazing Downs plays like a training ground (fault 4):** measured as the most monsters in any one screen of a
  ground's open floor, Floor 1's three training grounds hold 3, 4 and 6; the Downs held 12. The build now lets a
  training ground's groups go, busiest screen first, until no screen holds more than 5. Horned Grazers on the Downs:
  **28 before, 10 after** (still in pairs, every route keeps a group). `balance.py --check` passes.
- **The Switchback is never dark (fault 6):** the lamplighter now climbs at 17:00 game time, before the light starts to
  fade at 18:00, and the lamps stay lit until 07:00, when it is light again; the herders' fire and the roe at the
  water keep the same hours. A server that starts in those hours has them lit at once. The one-by-one lighting stays.
- **The cold fire ring is no longer counted as a light (fault 7):** item 1996 is out of `maps/lighting.py`'s table; the
  lit fire (2003) is in at its real strength. Floor 1's hub fires (the designed grounds) and its woodcutters' camps now
  burn. Floor 1's lamps: 2 added where a cold ring had stood in for one, 3 no longer needed where a lit fire now covers
  the road (843 in all, was 844; Hearthgate 35 lamp posts, was 34). Floor 1 finished check unchanged (0 bare, 29
  straight), Floor 2 lighting 0 problems. Before and after pictures: `.local/review/f2walk/lamps_before_*` and
  `lamps_after_*` (1185, 1262 and 1235, 1137).
- **The arrival ledge (fault 9):** new `maps/floor2_arrival.py` (a hook of its own, run last). The stair from Floor 1
  now comes out on a rock ledge on the Downs beside the West road (2061, 1239): low stones along its back, a marker
  stone and sign, a herders' lantern, a bench, and a path down to the road. From there the road runs east to the West
  Gate and the Switchback up to the inn (where the Herd Road starts, at the climbers' board) and the temple. The temple
  stays the home point. The first-arrival story (the Calling's first choice) fires anywhere on Floor 2, so it still
  fires on the ledge. Picture: `.local/review/f2walk/arrival_ledge.png`.
- **Small ones (fault 10):** Taskmaster Doral and Banker Odran now answer "job" in their own words. **The Roost is not
  empty:** 31 Mesa Wyrmlings spawn there; the apex point I jumped to is the quiet ramp head, and the nearest lone
  wyrmling on the shelf stands about 14 tiles in, out of sight. Nothing to fix.
- **Fleecegate (226):** the Pilot left the house in the game ("You have successfully left your house."). The database
  still shows owner 823 until the server saves; the restart's save should clear it. If the houses table still shows
  an owner for 226 after the restart, set it to 0 there.

## Second walk (after the 02:22 restart, live at 2f6e799a)

Walked with the autopilot (`tools/autopilot_routes/f2walk2_*.json`), each ground alone with a Pilot at that ground's
middle level, and move by move with `tools/claude_play.py` for the arrival, the herds, the evening and the party.
Screenshots: `.local/review/f2walk/w2_*` (Jay's PC only).

### The grounds (R13b: one lone character per ground at its level)

| Ground | Who | Gate and first screen | Deeper in |
|---|---|---|---|
| Grazing Downs (training) | Vanguard 38 | Quiet | **Passed:** at most 5 in sight, 3 next to it, lowest health 71%, no death |
| Ridgecat Crags (Vanguard) | Vanguard 46 | Quiet | **Passed, twice:** lowest health 40% and 54%, 39 to 157 kills, no death |
| Hornpath Ridge (mixed) | Vanguard 44 | Quiet | Not proven: the autopilot never drank (see below) and died with only 868 damage taken |
| Strider Flats (Arcanist) | Arcanist 40 | Quiet | **Failed:** 6 to 8 Dust Striders on it at the first route; died after 19 to 46 kills |
| Blighthive Gully (Mystic) | Mystic 48 | Quiet | **Failed:** 18 to 34 wasps in sight all the way (they keep their distance and shoot); reached the west way round, died coming back |
| Dustwind Steppe (mixed) | Vanguard 50 | Quiet | Fair: 24 minutes of hunting, 234 kills, then a death deep in the south-east route |
| Cutthroat Mesa (Ranger) | Ranger 52 | Quiet | **Failed:** 4 Hill Cutthroats reached it 12 tiles out on the first route; dead in 10 seconds |
| Bullrun Canyon (group, alone) | Vanguard 56 | Quiet | A group ground walked alone: died at its first route (15 in sight), as expected for one player |

**Every gate is now quiet:** no monster came into sight at any hub, and no death in the first screen on any ground.
The deaths deeper in are about how many monsters stand together, not where. Measured as the most monsters in any one
screen of a ground's open floor: Floor 1's class and mixed grounds hold 4 to 12; the two Floor 2 grounds that walked
fairly hold 6 (Crags) and 9 (Ridge); the Flats held 19, the Gully 24, the Mesa 13, the Steppe 19.
*Fixed on main (05622bf5, needs a restart):* a class ground now lets groups go until no screen outside its nest holds
more than 9, a mixed ground 10, like the Downs' 5. The nests (the Dust Bowl, the Hive Tree) stay thick for parties.
Flats 67 to 41, Gully 78 to 51, Steppe 65 to 38, Mesa 35 to 27 on the ground (its top unchanged). `balance.py --check`
passes.

**A test flaw found and fixed (e8cc470d):** in a fresh client the autopilot's bag stayed shut, so its Pilots reached for
plain potions they did not carry ("Sorry, not possible") and died with 80 strong ones. It now tries the others,
strongest first. The Ridge result above, and the first walk's ground results below level 50, were made without potions.

### The rest

- **The moved cave entrances:** in place in the map (checked in the build and by tile); not walked into in the client.
- **The Gully's way round:** the Mystic walked the west way round to the high west bay; the wasps along the whole
  gully, not the Hive Tree, are what kill a lone Mystic (see the table).
- **The arrival:** walked by day from the ledge at (2061, 1239), along the road to the West Gate, up the Switchback and
  into the inn. The ledge reads well in the client. **For the lead:** the ledge is in an Open PvP zone (the old landing
  by the temple was a safe zone), so a first arrival can be attacked by players there.
- **The Switchback at dusk:** seen lit at dusk, every lamp glowing. At sunrise the herders' fire was cold and the light
  still dim orange: the lamps went out at 07:00 while Canary's light is full only at 08:00. *Fixed on main (e8cc470d,
  needs a restart):* they stay lit until 08:00.
- **A herd bolting:** a Fell Wether hurt among four; "The flock scatters, bleating!" and the whole flock was out of
  sight within 3 seconds. Works.
- **An evening event:** not seen happen. The lamps were already lit when I arrived at dusk, and the herders' supper
  fire was cold at sunrise, so the dusk messages were not caught live.
- **The Pass to the hall on foot:** a Pilot kill never opens the Pass gate (by design: test characters must never
  open a floor), so I jumped just past it and walked the labyrinth. Level 1 (the Byre) was walked to its stairs; the
  landing above them was a one-tile pocket walled on both sides whose only way out was back down the stairs (2172,
  1008, level 6). *Fixed on main (e8cc470d, needs a restart):* the upper levels wall only beside each hole. The second
  and third levels and the hall could not be walked on live because of it.
- **The bosses, with a four-Pilot party at level 58 to 60** (Vanguard, Mystic healer, Ranger, Arcanist): against the
  Horn Brute (36,000 health) and the Crowned Aurochs, the three ranged Pilots died within about a minute each time
  (their 430 to 710 health goes in two of the bosses' charges and horn swings) and the Vanguard stood. The autopilot
  does not spread out or step aside when the boss warns ("Spread out!", "lowers its crown"), so this is **not a fair
  test**; a real party would. Worth a look by the lead: two hits kill a level 58 caster.

### Still failing, and what needs another restart

| What | State | Restart? |
|---|---|---|
| Strider Flats, Blighthive Gully, Cutthroat Mesa alone by their own class | Capped on main (05622bf5) | Yes, then walk again |
| The labyrinth past its first stair | Opened on main (e8cc470d) | Yes, then walk again |
| Switchback lamps until 08:00 | On main (e8cc470d) | Yes |
| The bosses as fair fights | Needs a party that dodges (real players, or autopilot work) | No |
| Hornpath Ridge alone | Rerun with the fixed autopilot | No |
| The arrival ledge in Open PvP | The lead's call | Depends |

## Third walk (after the 05:09 restart, live with the per-screen caps and the open landings)

Screenshots: `.local/review/f2walk/w3_*` (Jay's PC only).

### The grounds, alone, own class, with working potions

| Ground | Who | Result |
|---|---|---|
| Dustwind Steppe (mixed) | Vanguard 50 | **Passed:** 22 minutes, 202 kills, no death, lowest health 37%, at most 9 monsters in sight |
| Hornpath Ridge (mixed) | Vanguard 44 | **Passed:** every route, 45 kills, no death, lowest health 52% |
| Strider Flats (Arcanist) | Arcanist 40 | **Better, still failing:** walked the north-west and north-east routes, died on the south-east one after 45 kills; at most 9 striders in sight now, but 5 to 7 reach an Arcanist at once (a swarm) |
| Blighthive Gully (Mystic) | Mystic 48 | **Failing:** died at the high west bay (2252, 1196) with up to 34 wasps in sight; that bay is about 12 tiles from the Hive Tree, so the nest's wasps (kept thick) see the bay |
| Cutthroat Mesa (Ranger) | Ranger 52 | **Failing differently:** held one spot 8 minutes, 83 potions, but only 5 kills: the Ranger cannot outdamage four Hill Cutthroats |

With the Downs and the Crags from the second walk, five of the eight grounds now pass alone (the Canyon is a group
ground). What is left is the Arcanist against swarms, the Gully's high bays beside the nest, and the Ranger's damage
against Hill Cutthroats: balance and layout calls for the lead, not placement.

### The rest

- **The moved party-cave entrances:** walked into all four through their new passages and down the stairs. At the
  foot: the Ridge's and the Steppe's quiet; in the Canyon, monsters that followed from the surface came down too.
- **The labyrinth:** walked on foot from beyond the Pass gate through all three levels and the fixed landing at
  (2172, 1008, 6) to the boss hall, no stuck spot. (A Pilot kill never opens the Pass gate, so the walk starts beyond it.)
- **The party:** on live only the first Pilot could join a party; every other join was refused as "That party is full
  (8 players)" in a party of two. Fix on main (1a0bedd7, **needs a restart**): the cap counts from the member list and
  logs what it saw on a refusal. If real players hit this, no party bigger than two can form on live today.
- **The bosses, with the dodging autopilot:** the client cannot read the warning smoke off a tile, so the autopilot
  now dodges by the boss's warning yell. Horn Brute: 40 dodges by the Vanguard and 39 by the Ranger, but the casters
  still died, mostly in the "rears up! Spread out!" stamp. **Design finding:** the stamp's biggest hit (220) is under
  the long-warning line (250), so it lands 600 ms after the marks appear, and stepping out of a 3 x 3 square takes two
  steps, about 0.7 s at level 58: no one, player or Pilot, can get out in time. Recommended: give the stamp the long
  warning (1 s) or make it a single tile. Crowned Aurochs: all four Pilots alive after 7 minutes (7 to 8 dodges each),
  but only about 6,000 of its 140,000 health came off: four Pilots cannot kill a raid boss. Not killed.
- **The bosses' numbers beside the Axe-Lord** (the biggest hit as a share of a caster's health at the boss's level):

  | Boss | Caster health | Biggest unwarned hit | Biggest warned hit |
  |---|---|---|---|
  | Axe-Lord (raid, level 30-35) | 300 at 32 | 240 (80%) | 360 (120%) |
  | Horn Brute (level 50) | 390 | 230 (59%) | 380 (97%) |
  | Crowned Aurochs (level 58) | 430 | 290 (67%) | 460 (107%) |

  Two unwarned hits kill a caster on every boss, the Axe-Lord included, and both Floor 2 bosses already sit gentler
  than the Axe-Lord's ratio: by the lead's rule they stay as they are, nothing changed. (The comment in
  `bosses_floor2.lua` that a level 50 caster has about 500 health is out of date: about 390.)
- **An evening event, seen happening:** at the Switchback at game dusk: "Dusk: the lamplighter climbs the Switchback,
  and the lamps come on one by one."
- **The Switchback between 07:00 and 08:00:** not proved. The dawn screenshots never came (the watching client stopped
  taking them), so no picture shows the lamps in that hour. The log does show the dawn line, "Dawn: the lamplighter comes
  back down the Switchback, putting the lamps out." Left open for the next walk.
- **Not run this round:** the labyrinth with the four-Pilot party (the live party cannot grow past two until the party
  fix is live; the Vanguard walked it alone instead) and a Crowned Aurochs kill. Both stay open.
- **The arrival ledge as a safe zone:** built and boot-tested (c5ed8889, new in-game test), **needs a restart**.

## Round 4 (2026-12-08, my own test copy, not live)

Played on my own copy of the server (game port 7962, its own database, its own client copy), built from main plus this
round's changes. Live was not touched. Screenshots: `.local/review/f2walk/autopilot_w4_*`.

**What I changed (the lead's calls)**

- **Warned boss hits wait at least a second.** Every warned attack of the Horn Brute and the Crowned Aurochs now waits
  at least 1 second between its red tiles and the hit (it was 0.6 s for the stamp and the rings). Damage is unchanged.
  The Axe-Lord's lighter cleave (120-220) still gets 0.6 s; his heavier hits get 1 s. **Not changed, for the lead to
  decide.** New in-game test line.
- **The Crowned Aurochs' health: 140,000 to 110,000** (experience 18,500 to 14,700, the Axe-Lord's rate). The numbers:

  | | Raid | Damage a second (balance.py: 4 + level each) | Health | Kill time |
  |---|---|---|---|---|
  | Axe-Lord | about 9 at level 32 (Jay, Q78: "Keep him a raid") | 9 x 36 = 324 | 60,000 | about 3.1 min |
  | Crowned Aurochs, before | about 10 at level 55 | 10 x 59 = 590 | 140,000 | about 4.0 min |
  | Crowned Aurochs, after | about 10 at level 55 | 590 | 110,000 | about 3.1 min |

  The intended party is a raid, as for the Axe-Lord, not four players. Four Pilots cannot be the yardstick. Four level-32
  Pilots wiped on the Axe-Lord within 3 minutes. Four level-58 Pilots took the Aurochs down only 419 health a minute
  (about 7 a second for the whole party). They lose sight of it after every charge, and it heals to full after 60
  seconds unhurt. So the Pilots measure how well the autopilot fights a charging boss, not the boss's health. A new test
  command, `/pilot bossdmg`, reads the damage per minute.
- **Blighthive Gully:** the high bays no longer open onto the Hive Tree. The lone Mystic had walked into the high west
  bay by its mouth beside the nest, with 19 of the nest's wasps on the same screen. The bays now open only onto the side
  ravines (the ways round) and sit far enough out that the nest is never on their screen. Busiest lone-route screen: 9
  wasps (Floor 1's Mystic ground: 9).
- **Strider Flats:** the Dust Bowl's three flocks keep to its north half, so the far scrapes never have the bowl on
  their screen. Busiest lone-route screen: 11 (Floor 1's Arcanist ground: 12).
- **Cutthroat Mesa:** posts of two (one of three) instead of 2, 3, 2, 4, 2, 3. One by one, a Cutthroat is no harder for
  its level than Floor 1's Reed Snapper: about 9 s to kill against 7, and about 3% of a Ranger's health a second
  against 3.5%. The difference is the group: Snappers come in pairs. A post of four cost a lone Ranger about two and a
  half full health bars; a pair costs under one.
- **The first screens of a class ground** (its calm part, within 18 tiles of the hub) hold at most 4 monsters a screen,
  as Floor 1's do. This applies to class grounds only; the mixed grounds walked fairly.
- **Tester fixes (the earlier rounds were unfair to casters and Rangers):**
  - The caster walks carried strong health potions, which only Vanguards and Rangers can drink, so the Arcanist and
    the Mystic had no health potions at all. They now carry plain ones.
  - The Ranger had no arrows (`/pilot kit` was never used). It now does.
  - Every Pilot wore Floor 1 gear. `/pilot gear 3 2` now gives Floor 2's.
  - The dodging autopilot now remembers the stamp's squares until it lands. Before, a charge yelled half a second later
    sent a Sage's second dodge back into the square it had just left. Night self-test line added.

**What the test copy proved**

| Test | Result |
|---|---|
| Strider Flats (Arcanist 40, right potions, Floor 2 gear) | **Much better, still died:** 93 kills in 11 minutes, 82 potions, then death in the far south-east scrape with up to 8 striders on it (third walk: 45 kills, no usable potions) |
| Blighthive Gully (Mystic 48) | **Failing:** died on the first screen. About 12 wasps in sight the whole time, all shooting from range, never more than 2 next to it; no kills in 6 minutes |
| Cutthroat Mesa (Ranger 52, arrows, pairs, calm cap) | **Better, still died:** 23 kills in 9 minutes (third walk: 5 kills in 8 minutes), 84 potions, then up to 8 Cutthroats on it: more follow in from beyond the first screen than stand on it |
| Party of four | **Fixed:** all three joined the Vanguard's party (1a0bedd7 works) |
| Labyrinth with the four-Pilot party | **Half:** the party formed beyond the Pass gate; the Vanguard walked all three levels to the boss hall on foot; the Scout reached level 3; the Sage and the Healer died in the garrison on the way |
| Horn Brute, party of four at level 50, 1 s warnings, new dodge | Vanguard and Scout dodged all 14 stamps and lived; the Sage and the Healer each died to one big hit (183 and 247) from 6 to 7 tiles away (the first try, before the dodge fix: 3 of 4 died) |
| Horn Brute kill | **Killed** (brought to 4% with the test command, then finished by the party); the Boss Sigil was earned |
| Crowned Aurochs kill | **Not killed:** brought to 3%, the party lost its target after its charges and it walked off at 2% |

**Still open**

- The Gully's ranged wasps: about 12 in sight on the first screen, and the Mystic cannot kill them. This needs line
  of sight broken (thorn or rock between bays, or wasps that close in), not more moved groups.
- The Mesa's followers: the map holds 4 on the first screen, but 8 reach the Ranger.
- The Flats' far scrapes: two flocks, 8 at once at the end.
- The autopilot against a charging boss: it loses its target after charges and "vanish" tricks, so neither a full
  Aurochs fight nor a fair kill time can come from Pilots yet.
- Five old clients from my third walk are still logged in to live, started 06:11 to 06:44. They did not answer a stop,
  and closing them by force was refused; they can be closed by hand.

## Round 5 (2026-12-08, live after the 11:06 restart with c5ed8889, 1a0bedd7 and b806c287)

**On record: the Axe-Lord's warnings stay as they are.** His lighter cleave (120 to 220 damage) is marked 0.6 s before
it lands; his heavier hits get 1 s. Jay has fought and approved that fight, so it is left alone (the lead's call,
2026-12-08). Only Floor 2's bosses wait at least 1 s.

**What I changed (49eca056, on main, needs a restart)**

- **The 60-second "recovers" reset, for Floor 2's bosses.** The reset is real, not a Pilot quirk: a boss nobody has
  hit for 60 seconds heals to full and starts over. A charge alone (two seconds) cannot set it off, but a small party
  whose damage dealers are down while the tank holds could lose the whole fight to it. On live this round, five Pilots
  lost the Crowned Aurochs for a minute after its charges, and it came back to full from 3%. Now the Horn Brute and the
  Aurochs count as still fighting while they have a climber in their sights within their hall. They reset only when
  nobody fights them. The Axe-Lord keeps the shared rule. New in-game test.
- **Blighthive Gully, line of sight:**
  - Every bay opens onto the gully floor through a bent neck, 3 wide, instead of a straight 4-wide mouth. Wasps must
    come out to the lane, one at a time, to see a climber.
  - Groups moved out of the quiet round the hub no longer land on a lane. The Gully's mouth-bay groups had been
    dropped onto the gully floor itself.
  - Every screen within 18 tiles of a class ground's hub holds 4 monsters or fewer, in the middle part as well as the
    calm one. Floor 1's Mystic ground holds 1 to 3 there.
  - The Gully's screens near the hub now hold 4 or fewer. Its busy screens are the Hive Tree (the party place) and the
    far high bays (9).
- **Strider Flats:** the far scrapes hold one flock each and the middle scrapes two. The far south-east scrape went from
  12 to 6, and the total is unchanged.
- **Cutthroat Mesa, the sentry habit:** the engine had no leash, and follow behaviour is the same on both floors.
  Speeds are close too: Striders and Cutthroats 110, Floor 1's swarm wasp 130, its bandit 100. The difference was the
  habit. A "sentry" is meant to hold its post, but nothing made it do so. Now a Hill Cutthroat pulled more than 8
  tiles from its spawn gives up the chase and walks home. It never turns its back on a climber standing next to it.
  This is new behaviour for the sentry habit (`monster_sentry.lua`, wired by `tools/gen_monsters.py` HABIT_EVENTS),
  with an in-game test.
- Boot test on a fresh database: 503 passed, 0 errors. Floor 2's finished check: 0/0/0. Lighting: 0 problems. Night
  self-test: ok.

**What the live client proved (round 4's layout; round 5's changes are not live yet)**

| Test | Result |
|---|---|
| Party | **Passed:** a party of five formed on live (the party fix works there) |
| Labyrinth on foot with the party | **Passed:** the Vanguard, the Scout, the Sage and the Healer walked from beyond the Pass gate through all three levels to the boss hall in under 5 minutes, no deaths (the Ranger stood stuck at its start spot). HL4 ticked |
| Strider Flats (Arcanist 40) | **Passed:** the whole route to the far end, 130 kills, 45 potions, lowest health 24%, no death |
| Blighthive Gully (Mystic 48) | **Passed, slowly:** the whole route, every loop and both ways round to the far end, no death, lowest health 35%; at most 16 wasps in sight but never more than 2 next to it, and only 3 kills: the wasps wear a Mystic down rather than kill it |
| Cutthroat Mesa (Ranger 52) | **Better, still died:** 44 kills in 9 minutes (third walk: 5), 86 potions, died at the far north with 8 Cutthroats on it. The sentry leash is the answer and is not live yet |
| Horn Brute, five Pilots at level 50 | 82% to 52% in 4 minutes. The Vanguard lived; three ranged Pilots died. **Killed** after I brought it to 5% with the test command; the Boss Sigil was earned |
| Crowned Aurochs, five Pilots at level 58 | About 1,300 damage a minute (four Pilots in round 4: 419). **Not killed:** set to 3%, it recovered to full when the Pilots lost it for a minute. That is the reset fixed above |
| Raid size | **Five Pilots at most:** three test accounts, two online each, and the third account has one Pilot. A real raid of ten cannot be fielded without more test accounts |

Ticked by the client this round: **HL4** (the party to the boss hall), **FW1** (the Flats by its own class, the Steppe by a lone climber in the third walk), **FW2** (every loop of the Gully alone). Still open: the Mesa (R13b, HL2), and both Floor 2 boss kills from full health by a real-sized party.

## Round 6 (2026-12-08, live after the 12:23 restart with 49eca056), cut short by the usage limit

**The re-walks on round 5's layout all died, so the FW1 and FW2 ticks (earned on round 4's layout) do not hold for it.**

| Ground | Result on the new layout |
|---|---|
| Cutthroat Mesa (Ranger 52) | Died at (2219, 1026), the north-west bend, after 39 kills and 86 potions, with up to 7 on it. The sentry leash did not stop the pile-up there; still to find where they came from |
| Blighthive Gully (Mystic 48) | Died at (2280, 1208), the east bay and east way round, after 11 kills, with up to 19 wasps in sight and never more than 3 next to it: the wasps still stack from range further in |
| Strider Flats (Arcanist 40) | Died at (2217, 1283), the south-west scrape, after 19 kills in 2.5 minutes, drinking only 2 potions (round 4's layout: 130 kills, no death). Why it drank so few needs a look first |

**Raid of ten: accounts made, fights not run.** Ten Pilots can now be online on live: `autopilot4` and `autopilot5`
plus a second Pilot on `autopilot3` (Pilot Bulwark, Archer, Seer, Magus, Mender). They are made the way the other Pilot
accounts were, with the same public local test password and e-mails no player can sign up with. The block lives in
`server/sql/dev_accounts.sql` ("RAID PILOTS"), and `tools/raid_accounts.sh` loads only that block, which is safe on
Jay's server. They are loaded on live. The helper that sets up and runs the raid is not in the repository yet. Neither
boss fight was run, and whether the PC can run ten clients is untested. (The Horn Brute is designed for 3 to 5 players
at about level 45, about 2.5 minutes by the model; the Aurochs for a raid of about ten at 55, 3.1 minutes.)

### Round 6, continued (after the usage limit reset)

**Strider Flats: the tester, not the scrape.** Every drink the Arcanist tried was refused ("Sorry, not possible"), and
it first reached for health at 40% with 5 Striders on it, two seconds before it died. Its first try went on a great
health potion it does not carry. A separate fault showed on my fresh test copy: the walk routes handed out potions
before setting the level, so at level 2 the Pilot could not carry them and they "fell on the floor". On live the
Pilots were already high level, which hid it. Fixed in the tester (7f995845):
- drink at 70% when 3 or more monsters are on you;
- a refused potion costs no turn while another kind is left to try;
- the routes set the level first.

Round 5's Flats change had turned round 4's pass (130 kills, no death) into a death after 19 kills, so round 4's
scrapes are back.

**Cutthroat Mesa: why the leash did not hold.** The sentry script called `Monster:clearTargetList`, which this engine's
Lua does not have. Every time a Cutthroat went past its leash, the script logged the give-up and stopped there with a
script error, so it never did anything. That explains the logs of one Cutthroat "giving up" at 9, 10, 12 and 16 tiles,
a second apart. Two other first tries were wrong as well:
- putting the monster to sleep: an idle monster stops thinking and wakes again with the climber in view;
- walking it home: the engine puts a climber back on its target list each time the climber moves.

Now a Cutthroat or Blight Wasp pulled more than 8 tiles from its post drops the chase and slips back to the free tile
nearest its post. On my test copy that happened 23 times in one Mesa walk, with no script error. The colony habit
(Blight Wasps) uses the same leash: in the Gully's east bay 19 wasps were in sight where only 9 had homes in view, and
the rest had followed the Mystic in. A new in-game test checks every engine method the leash calls on a real Hill
Cutthroat.

**Where the Mesa's 7 and 8 came from:**
- At the north-west bend, three posts stood within 8 tiles of each other: the west flat's north post, the bend's own
  post, and the north flat's west post. The bend's pair now stands on the mesa top's north rim.
- On the north flat, three posts and the north crowd spot stood within 10 tiles of its middle. The flat now has two
  posts at its far ends, and the middle pair stands on the east rim.

With all of this on my test copy the Ranger still died near the bend: at most 6 on it (it was 8), 3 on average, 27
kills in 11 minutes, and 90 potions used. It ran out of potions. A lone Ranger in this autopilot stands and shoots
rather than stepping back, so how hard the Mesa is depends on how the Ranger is played. Still open.

**The raid, on live (with tools/raid_play.py, committed; accounts by tools/raid_accounts.sh)**

| Fight | Party | Result |
|---|---|---|
| Horn Brute, from full health, no test command | 5 Pilots at level 45 (its design: 3 to 5 at about 45) | **Killed in 428 s (7.1 min)** against the model's 2.5 min. One death: the Healer, two hits (149 and 156) right after a warning yell |
| Crowned Aurochs | 10 Pilots at level 55 | **Not killed:** six minutes, and the boss was at full health afterwards. The Vanguard had it out of sight 78% of the time; its charges and its "vanish" trick scatter the Pilots. Deaths: Sage 1 (right after a warning), Healer 1, Magus 1, Mender 1 |

The PC runs ten clients: about 5.3 GB of memory between them (4.6 GB free of 32) and CPU about 57% while idle. The
Pilots, not the PC, are the limit on the Aurochs: they cannot keep a charging, vanishing boss in sight. Its kill time
can only be measured with real players, or with an autopilot that chases the boss across its whole hall.

**Needs a live restart:** 2a1a2dd5. The tester fixes and the raid tool are client-side and need none.

## Round 7 (2026-12-08, live after the 14:57 restart with 2a1a2dd5)

**FW3 passed: all three class grounds walked alone to the far end on the live layout, in the real client.**

| Ground | Result |
|---|---|
| Blighthive Gully (Mystic 48) | **Passed:** full route, 24 kills, no potions needed, lowest health 45% |
| Cutthroat Mesa (Ranger 52, kiting) | **Passed:** full route, 31 kills, 9 potions, lowest health 39%, stepped back 35 times |
| Strider Flats (Arcanist 40, kiting) | **Passed:** full route, 59 kills, 16 potions, lowest health 52%, stepped back 48 times. The first try, with the Arcanist standing to cast, died in the south-west scrape after 114 kills |

**The tester kites (6380c1a4 and the casters' rule after it).** A Ranger shoots from range in every mode; before, it
chased into melee unless on a night run. With 2 or more monsters next to it, a Ranger, an Arcanist or a Mystic steps to
a free tile up to 2 away that it has already stood on, the one farthest from them, then fights on. Because it only uses
tiles it has stood on, it never steps out of the ground or towards a post it has not passed. The night self-test and
the coverage list check it. The Mesa passed with it, so the Mesa was not thinned further.

**The Horn Brute's stamp (ea73b2bf, needs a restart).** The warning gap holds: the yell, the red tiles 1.2 s later,
and the hit 1.0 s after the tiles (the Healer's log: yell, tiles, hit at 2.0 s). But its 149 and 156 landed at the
same instant: where two players' squares overlapped, the tile was listed twice and hit twice. Two stamp hits of up to
220 could kill a level 45 Healer (about 365 health) from full inside one warning. A stamp now hits a climber once,
whatever the overlap. Standing together still costs: the squares join into one wider patch. Boot test on a fresh
database: 504 passed, 0 errors.

**The Aurochs** is left for real players, or a Pilot that chases across the hall: roadmap FW4.

