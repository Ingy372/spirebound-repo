# More houses and rentable inn rooms (roadmap QA24, Q20)

Jay, 2026-12-08, taking the recommendation for Q20: "about 3x more houses on the real maps, plus cheap rentable rooms
in each town's inn that give access to the portal, workshop and Fortune Hall table."

## 1. Where we are

Floor 1 has 59 ordinary homes (Hearthgate 51, counting the estate quarter, the Wallside Cabins and the Fisher's Huts;
Millcross 8). Floor 2's Highrest has 40 and belongs to the Floor 2 sessions; this task builds on Floor 1, as its
Done-when asks. Floors 3 to 10 are placeholders.

## 2. How many and where (Claude's call, Jay can veto)

About 120 new ordinary gold houses on Floor 1, which takes it to about 180. They go in five new hamlets in the open
country, each on a road that already exists, so nobody has to cross a hunting ground to get home:

| Hamlet | Where | Houses | Character |
|---|---|---|---|
| Southfield | along the south road below the town wall | about 30 | the town spilling out: lanes of small houses, a well, kitchen gardens |
| Ferryside | the river's east bank by the west road's bridge | about 20 | boatmen's huts on stilts by the water, a jetty, nets |
| Millcross Lanes | west and south of Millcross village | about 25 | farm cottages along field lanes, barns' worth of hay, orchards |
| Passfoot | along the north road below the Pass | about 20 | stone houses for those who work the Pass, a smithy front |
| East Cross | at the crossroads of the Bandit and Shard Tracks | about 25 | a market hamlet: a trading post front, carts, a waystone |

Each hamlet: a winding lane off the road (the road routine, so it winds and lamps light it), houses on both sides with
their doors to the lane, the six house plans mixed so no two neighbours match, a path from every door, kitchen gardens
where there is room, street trees, a sign naming the hamlet, and its own look (wall styles chosen per hamlet).

**As built (2026-12-21/22):** 113 new houses (`maps/hamlets.py`, numbers 2001-2199): Watchside 29, Southfield 17,
Passfoot 17, Ferryside 12, Millcross Lanes 9, Copse End 8, East Cross 6, and on lanes of their own (QA26) Oldfield 6,
Larkfield 6, Highmeadow 3. Floor 1 goes from 59 homes to 172 plus six inn rooms (178, three times). Houses go first
along the roads that are there, then on open lots near each hamlet with a path to the nearest road, and last along new
winding lanes laid from the nearest road into the open blocks that were left.

## 3. Rules that keep the map stable (Claude's call)

- New house numbers start at **2001** (Floor 1's additions), clear of every existing number, so every saved house, owner
  and door in the database stays exactly where it is. No existing house moves, so no saved house tiles are cleared.
- The hamlets are built late in the Floor 1 build, with their own random numbers, so caves, spawns and scenery drawn
  earlier do not shift. A hamlet goes only where every lot is open country: never in a hunting ground, on a road, within
  four tiles of a spawn, a named point, a sign or a stair, and the walk test and finished-place check must stay clean.
- Rent follows the existing gold prices (DESIGN.md 7.3: small, medium and big = 4, 8 and 16 hours of Floor 1's income,
  through `house_plans.rent_for`); hamlet houses outside the wall are a little cheaper, as the Wallside Cabins are.
- All hamlets are town 1 (Hearthgate) or town 2 (Millcross Lanes) for rent, the house list and `!house`.

## 4. Inn rooms (Claude's call)

- **Hearthgate's inn** (upstairs) and **Millcross's inn** each get **three rooms** (as built: the guest floors hold
  three with a corridor and the stairs' landing left free; `maps/inn_rooms.py`): a small locked room with a bed, a
  chest-less shelf and a window, its own door off a corridor. Each room is an ordinary house in the engine (so renting,
  doors, `!portal`, `!fortune license` and the house list already work), with the new house tier **"room"**.
- **What a room gives** (the point of Q20): one house portal, the Fortune Hall licence and the workshop bench when crafting
  exists. **What it does not:** no mannequins, no trophy stands, no Open House, no oven: those stay with houses, so a
  room is a foothold, not a cheaper house.
- **Rent:** 150 gold a week, about a third of the cheapest house, from the bank with the same grace rules as houses.
  The server already allows one house per character, so a room is that character's one house (nobody stacks a room on
  a house), and the house-buying level (20) applies to rooms too.
- Room numbers 2201-2203 (Hearthgate inn) and 2211-2213 (Millcross inn); the hamlets use 2001-2199.

## 5. Server rules this needs

The map work (rooms as houses with tier "room") is all the engine needs to rent them. Built: the tier "room" in
`lib/spirebound/house_tiers.lua` and `house_portals.lua` (one portal, no mannequin, trophy stands or Open House; the
commands say so in plain words) with in-game tests in `test_housing_rules.lua`. The workshop bench comes with crafting,
as it does for houses.

## 6. Done when

Built on Floor 1 (rendered, walk test, finished-place check and boot test clean, approvals pictures for Jay), and an inn
room rented by a real character in the game (after the next live restart).
