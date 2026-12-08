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
