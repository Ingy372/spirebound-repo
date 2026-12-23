# Floor 3, Rootwell Fogwood: the design (master file, 2026-12-23)

Status: design only, nothing built. Roadmap FX1. Jay gave the go on 2026-12-23: "mostly art work, so lets get to
designing. put a few sessions of opus on it." Everything here is **(Claude's call, Jay can veto)** unless it quotes Jay.
Jay answered Q179 "yes" (the hollow-tree town) and Q180 "yes" (drifting fog, with the setting) on 2026-12-23, and
Q181 with the Crown as the floor's one big sight. No land question is open.

| Part | File |
|---|---|
| Land, town, maps, build order (this file) | `2026-12-23-floor3-design.md` |
| Monsters, bosses, numbers | `2026-12-23-floor3-monsters.md` |
| Pets, quests, people, items, economy | `2026-12-23-floor3-life.md` |
| Every position and shape, as numbers | `maps/floor3_design.py` (nothing in the map build reads it) |
| The pictures and the plan's own checks | `python tools/floor3_draw.py` -> `.local/review/floor3/` |

## 1. The floor in one paragraph

You leave the Highlands, all wind and long views, and step out into grey. The world has shrunk to the few trees round
you. A lantern burns up ahead, then another behind it, and that is the road. Something calls out on the left before you
can see what it was. Then the trees part and there is a root as thick as a house, and you follow it, because every great
root in this forest leads to the same place: Rootwell, a town built in and around one enormous hollow tree, with the
spring that feeds it still bubbling under the floor of its temple.

**Three words to test every place against: root, fog, lantern.** Floor 1 is meadow and ruin, Floor 2 is height and bone.

## 2. Goals, non-goals, anti-goals

**Goals**
- Meets Jay's bar: "damn..... i didnt know AI could do something like this", with players "examining EVERYTHING".
- A new kind of country, not a new colour: Floor 1 rings its town, Floor 2 climbs in three steps, Floor 3 is a **wheel**.
- The best hunting needs a group (Jay, 2026-11-16) and only the gates are quiet (Jay, 2026-11-25).
- One thing worth hurrying for: pets (FU1).

**Not in this design:** Floors 4 and up, any engine change, any art beyond what the build needs asked for.

**Anti-goals:** Floor 2's skeleton in green. Fog that costs a player a fight they could not see coming. A ground, cave or
house that shares a plan with another. A bare box.

## 3. Why the plan's positions change

The eight ground rectangles in `maps/floor3_plan.py` are Floor 2's, nearly tile for tile (the placeholder builder needed
them there). Built like that, a player who knows Floor 2 already knows Floor 3. So the positions, sizes, gates and roads
are new. Kept: every id, title, type, class and level band, because the server and tests use them.

`floor3_plan.py` is **not edited in this round**: the map build reads it today, and moving grounds without the land that
fits them would break every session's build. Task FL2 moves the new numbers in and removes the double copy.

## 4. The fog: what the game can really do

Checked on 2026-12-23 in the game client's files, its sprite file and Canary's own map.

| Idea | What I found | Verdict |
|---|---|---|
| Tibia's own "fog" pieces (10871 to 10875) | bright yellow gas with hard edges, solid pixels, no see-through; Canary's map never uses them | **no**: ugly, and it covers monsters |
| Other smoke pieces (19237 to 19270) | solid grey, and they block the way | no |
| A drifting overlay on the game window | the client ships one ("Map - Fog", `game_shaders`), and its own code sets the map's overlay with one call | **yes**: our own softer version, in a client module like the boss glow's |
| Darker daylight on Floor 3 only | the server sends one light level for the whole world | no: the overlay dims the picture slightly instead |
| Tall plants that hide what is behind | big leaves and bushes are two tiles wide and cover the tiles up and left of them | yes, as Tibia does it |
| Leaf roofs over a path | a level above is hidden only while you stand under it, like any roof | yes, but never over a spawn |
| Sound before sight | no sound files exist in our client; monsters can call out in text, and every Floor 3 monster's voice list is empty today | yes, in text: give each monster two or three calls |

**The rule: fog is weather, never a blindfold.**
- Clear for about three tiles round the player, thicker toward the edge of the screen, never hiding more than half of what
  is there. Lanterns must stand out.
- Three strengths by place: **thin** in Rootwell, Lampfoot and Merebank; **drifting** on roads and most grounds; **thick**
  in the Grey, and in the marked fog pockets where a Fog Lurker waits (Q177, the monsters file).
- None underground, inside buildings, in boss halls, or above ground level: climb out of the fog and the sun is out.
- A client option turns it down or off for weak computers and tired eyes. A player without fog gains only looks: the
  lurker's hiding is the server's rule, with a puff of fog as its tell.
- **Not proven yet:** I have not run the overlay in a client, or checked that names, health bars and lamp light stay
  crisp over it. FL1 proves that before any map work leans on it. If it fails, plants, roots and lamps still carry the look.

Picture: `fog_strengths.png` (a mock-up on real sprites, not a client screenshot).

**Walls, grounds and plants:** the forest floor is jungle grass (same walking speed as ordinary grass), with packed earth
on roads and planks over wet ground. Umbrella plants, jungle bushes and ferns make the walls of the wild. Bright swamp
green is only for the Mire. Mangroves stand in all still water. Fir, thorn and autumn trees stay on the lower floors.

## 5. The country

300 by 300 tiles. Picture: `01_country.png`. Tile numbers are counted from the floor's north-west corner.

**The five great roots.** They run from the tree in the middle to the edge of the floor and cut the forest into five
wedges. Each is a raised ridge about 5 tiles wide, built like Floor 2's cliff lines but faced with root pieces and earth,
throwing off side roots. Roads pass **under** them through root arches, so a player always knows which wedge they are in.

| Wedge | Between | What is in it |
|---|---|---|
| **The Lantern Side** (south-west) | Mire Root and South Root | the arrival, the Lantern Road, Lampfoot, Fogwood Run, Mantis Lea |
| **The Mere Side** (south-east) | South Root and Mere Root | Lantern Mere, Batroost Thicket, Glowcap Dell, Merebank |
| **The Spire Side** (east) | Mere Root and Spire Root | Lurkfog Tangle, the Pass, the Spire, Heartwood Manor |
| **The Cutters' Side** (north) | Spire Root and North Root | Wisplight Glade, the Husk Hollows, the old cutters' camps |
| **The Drowned Side** (west) | North Root and Mire Root | Mosswallow Mire, the Grey, the Hydraling's Grove |

Danger rises clockwise from the arrival, then jumps in the north and north-west: the two easiest grounds are on the road
you arrive by, and the group ground and the apex are the two farthest from it.

**Water.** The Wellwater rises under the temple and runs out to **Lantern Mere**, a lake whose lamps are reflected at
night. Mere Beck leaves it southward past the **Eel Weir**. In the west the drowned grove spills down the **Blackrill**,
through the Grey and into the Mire. Fishing: the Mere jetty, the Eel Weir, the Heron Post in the Mire and the well itself.

**The arrival: Lanternfall** (29, 259), in the far south-west corner. A round clearing of old paving with a ring of
lanterns, a bench, a lamplighter's box and a sign. A root end breaks up through the paving, with eleven notches cut in it. It is a **full protection zone**, as Jay requires on Floors 1 to 5:
"every floor should have at least 1 totally safe area from both monster and players." The road out is lit post by post,
each lantern just in sight of the last. Walking it to town takes under a minute and passes both early hunting grounds.
Rootwell's temple stays the home point for death and the waycrystal.

**The way up** is in the north-east corner: a stretch of the tower's own stone, whole and sealed, with the labyrinth inside. The floor
is inside the tower, so nobody here ever sees the tower from outside (Jay, 2026-12-23: "the broken spire wouldnt fit, according to the
lore player are already in the tower and climbing"). Where this file says "the Spire" as a place, it means this labyrinth. The Pass and the seal work as before.

**The Grey** (18 to 84 across, 91 to 110 down) is open land with the thickest fog and no hunting: standing stones, a
stream you hear before you see it, and two secrets.

**The edge of the floor** is a solid forest wall two trees deep on a wandering line, thickening into fog. Never a straight
row, and never open ground you cannot reach.

### Lantern Mere, the lake of lights

Jay, on the sample: "the lake of lights would be a really cool event fishing area, quest area, or nice area to own a luxury house." The life
file (section 3.4) makes it a weekly fishing evening, the Night of Lamps, and one luxury house. The places:

| What | Where |
|---|---|
| The lake | middle (212, 206), 34 by 16 |
| The jetty | from the west shore at (197, 210), 2 wide, to a cross-piece at (204, 207), 2 by 8. Hask, his lamp box and the name board stand on the cross-piece's middle, off its edges |
| The public shore | the west and south shores: no trees or big plants within 2 tiles of the water, paths in from Mere Road |
| **Merelight** | (219, 195), 15 by 13, about a third of it over the water. Its door is on the north side, on Merebank Lane, so nobody crosses the anglers' shore to reach it |
| Protected ground | (193, 194), 43 by 23: the whole lake, its shore, the jetty and Merelight. It stops short of Mere Road and of Batroost Thicket |

Measured by the drawing tool: more than 300 open water tiles for 60 lamps, and more than 50 public tiles to fish from, for 40 anglers.
Merelight must not repeat Tarnside, Floor 2's grand estate: that one has a stone terrace beside its lake, this one stands in the water on piles.

### Roads: every one ends at something

| Road | From | To |
|---|---|---|
| Lantern Road | Lanternfall | Rootwell's Lantern Gate, past the First Lantern and Lampfoot |
| Fern Lane, Run Lane | Lantern Road | Mantis Lea, Fogwood Run |
| Shrine Path | Lampfoot | the Shrinewalk houses and the Quiet Shrine at the foot of the South Root |
| Mere Road, Roost Path | Mere Gate | Glowcap Dell over Mere Beck's bridge; Batroost Thicket |
| Spire Road | Spire Gate | the Pass, by the Shut Tollhouse |
| Tangle Path, Merebank Lane | Spire Road | Lurkfog Tangle; the lake houses, under the Root Arch |
| Manor Drive, Watch Path | Spire Road | Heartwood Manor; the Leaning Watch, a tilted tower you can climb |
| North Track, Hollows Track | Cutters' Gate | Wisplight Glade; the Husk Hollows, past the Cutters' Camp and five dead lamp-posts |
| Grove Causeway, Cutters' Track | Hollows Track | the Hydraling's Grove; the last cutter's clearing |
| Mire Walk, the Grey Path | Mire Gate | Mosswallow Mire on planks; into the Grey, where it stops at the Blackrill's bank |

**Landmark uses:** the First Lantern (the First Climb's own lamp, cold until the story), the Quiet Shrine (rest fire), the Shut Tollhouse
(a notice board on the Pass), the Cutters' Camp (Charcoaler Gunn, rest fire), the Leaning Watch (a telescope above the fog), the
Eel Weir (Eelwife Marta) and Mere jetty (fishing), the Root Arch (glowcaps to pick).

**Small game** (monsters file, section 3): Fernmice under ferns in the south, Glimmer Moths by lamps and glowcaps at night, Mist
Herons at the edges of Lantern Mere, Mere Beck and the Blackrill. None on roads or near a gate.

## 6. Rootwell

Picture: `02_rootwell.png`. 84 by 76 tiles, in the middle of the floor.

**The town is one living thing.** A hollow tree about 32 by 25 tiles stands in the middle. Its five roots run out through
the town as walls between five quarters, each quarter has one gate and one job, and a ring street joins them all, passing
under every root through an arch. Nobody can get lost: walk to the tree, or follow a root.

**It can be built from what the game has.** Tibia has a full set of hollow-tree walls with archways, windows and knotholes,
trunk and branch pieces, moss roofs and rope bridges. Canary's own map uses them for irregular buildings on several
levels (`ref_treewall_top.png`, `ref_giant2.png`). Our builder has no wall family for them yet; FL3 adds it. **Bark walls and
moss roofs are Rootwell's look**, with lamplight in the windows; the other floors' brick, plaster and stone stay away.

**The Hollow (the tree itself)**

| Level | What it is |
|---|---|
| Ground | **Lantern Hall**, the great hall (south door, stairs, benches, Elder Sefa, the memorial of the eleven); the **Temple of the Well** (west), Keeper Oswin's altar beside the open spring and the way down to Floor 2; the **depot, mail and Banker Ambrose's counter** (east), with room for a crowd |
| One up | the Lamp Gallery round the inner wall: the notice wall, a map table, four doors to the Boughwalk |
| Two up | the lamp loft: spare lanterns on racks, oil, a workbench |
| Three up | **the Crown** (Q181): a deck above the fog, in full sun, with benches and a telescope |

The temple is on the ground level on purpose. Floor 2 tried a raised one and every walk check failed
(`maps/highrest_plan.py`), because they all start from the temple.

**The five quarters**

| Quarter, gate | Buildings (door to the street, a sign on each) | Inside |
|---|---|---|
| **Lantern Quarter**, south-west, Lantern Gate | **The Fosterage** (pets: Ebba, Finch) | a yard about 10 by 8 with eight pens, the hatching hearth, a feed store; first thing everybody passes |
| | **Lampworks** (Hask) | oil vats, lantern racks, a bunk room, the lighting rota |
| | **Quartermaster's store** (Hollin); **trading house** (Juna) | shelves, scales, sacks; rope, rods, a food counter |
| **Mere Quarter**, south-east, Mere Gate | **Runewright** (Oriel); **Outfitter** (Merrin) | rune bench and the floor's waycrystals; buying counter, looms, dye pots |
| | House 1, House 2 | homes |
| **Spire Quarter**, east, Spire Gate | **The forge** (Torben, Calla) | two hearths, quench trough, weapon and armour racks |
| | **Taskmaster Ilsa's lodge** | trophies, a hunt map, benches for a party to meet |
| | **First Climbers' House** | the four who stayed lived here: their packs, their beds, a rope-end in a case |
| **Cutters' Quarter**, north, Cutters' Gate | **Gate lodge** (Scout Davin) | a wall map, a watch bunk, boots by the fire |
| | **The ropewalk** (Tolan) | a long twisting floor, the rope post, willow baskets |
| | House 3 | a home |
| **Low Quarter**, west, Mire Gate | **The Low Lantern**, inn (Padric; two floors) | taproom, kitchen with an oven, cellar hatch, six rooms to let upstairs, a lamp in the window for each guest still out |
| | House 4, House 5 | homes |

**The Boughwalk** is a walk of rope bridges one level up, from the Lamp Gallery to four decks: over the Low Lantern (its
balcony), the ropewalk (a bell and a bench), the forge (a warm lookout) and the runewright (**Bough House**, the sixth home).
Nothing a player needs is only up there: temple, depot, bank, supplies and tasks are all on the ground.

**Rules met:** the four Beacon bowls stand at the tree's south door. The whole town is safe on every level. A bark
palisade runs between the roots. Each street sees a lamp within 3 tiles. The southern gates are the busy ones, so the pets
and the supply shops are there.

**Homes.** Floor 3 needs about three times today's six (QA24's rule).

| Where | What |
|---|---|
| Rootwell | 6 gold houses (ids 300 to 305 kept): five on the ground, Bough House above |
| **Lampfoot** (44, 240) | 9 gold houses on short stilts round a lamp green, for those who light the road |
| **Shrinewalk** (98, 277) | 2 estates and 2 gold mansions along the lane to the shrine; the dearer mansion has a banker |
| **Merelight** (219, 195) | the floor's grand estate, 15 by 13, three storeys, standing in Lantern Mere on piles (below) |
| **Merebank** (239, 186) | 3 estates on the rise behind Merelight, on the same lane |
| **Heartwood Manor** (248, 84) | Floor 3's Spire Manor (11,000 coins), built round a living tree in its hall, with the larger kitchen garden and guest wing of Floors 2 and 3 (DESIGN 7.6) |

No two plans alike and none from Floor 1 or 2. Prices follow the rule in DESIGN 7.3.

## 7. The hunting grounds

The monsters are the monsters file's (section 3 there) and win if the two ever differ. The shapes are mine. Every gate
is 3 wide where its road ends, with a sign, a fire, and the first group out of sight (more than 9 tiles across, 7 up or down).

**Shared table** (M mantis, B bat, L lurker, C crawler, W wisp, H husk, E Moss Elder, K Barkmask Keeper, P Barkmask Piper)

| Ground, id, levels | Type | Groups, gate to deep | Far end | Shape | Walls and ground | Landmark |
|---|---|---|---|---|---|---|
| **Mantis Lea** `f3_lea` 60-66 | training | M1, M2, M2, C1, M2 | the Moulting Hollow: M2 + M2 + C2 | an oval meadow cut into strips by four fallen giants | fern banks; jungle grass, long grass | the Split Giant, a log you walk through |
| **Batroost Thicket** `f3_roost` 62-70 | class, Arcanist | B5, B6, B8, B7 | the Roost Tree: B8 + B8 + B6, overwhelming | a flower: five round clearings on short stems | broadleaf wall; dark earth under the trees | Old Rafters, a dead tree hung with bats |
| **Fogwood Run** `f3_run` 64-72 | mixed | M2, L1, M1 + L1, M2, L1, E1 | the Moss Elder's bend | one long sunken road, folded back on itself | old road walls and oaks; worn paving, moss | the Toppled Mile, a fallen signpost at the hairpin |
| **Lurkfog Tangle** `f3_tangle` 66-75 | class, Vanguard | L1, L1, M2, L1, L1 | two L1 posts, then Hollowgrin | three trails braided over each other, 3 wide | great roots; trodden dirt | the Knot, where all three cross |
| **Mosswallow Mire** `f3_mire` 68-78 | class, Mystic | C2, C3, C3, C6, C9 | the Swallow, above the Rootmire; Old Quagback | nine islands and plank walks round one big nest | open water; mud and swamp grass | the Sunk Chapel, a dry floor to rest on |
| **Glowcap Dell** `f3_dell` 72-82 | mixed | B5, W2, B7, W1 + B3, B6, W3 | the Capvault, below the outer ring's blind end | three broken rings round a mirror pond | umbrella plants; dark earth, glowing caps | the Great Cap, seen from every ring |
| **Wisplight Glade** `f3_glade` 74-84 | class, Ranger | W1, W2, W3, W2, W4 | four W2 posts round the pond; the Ferry Light | two long avenues crossing, 9 wide | pale dead trees; mown grass, old paving | the Lampless Avenue, stone posts the wisps moved into |
| **The Husk Hollows** `f3_hollows` 80-90 | group of 3 to 4 | H3, H3 + W1, H4, H2 + L1 + W1, H3 + C2, E1 + H3 | the Elder's room | eight square clearings on a chain with one loop | felled logs and thorn; sawdust and stumps | the Great Stump, forty steps round |
| **The Hydraling's Grove** `f3_grove` 85-90 | large, 4 to 8 | shelf: C4, B6, W2 | heart: Hydraling + C4, three times | a drowned ring round a heart island | deep water and mangroves; mud | the Heart Tree, alive in dead water |

**How each one plays**
- **Mantis Lea** teaches the floor: long sight, room to sidestep the mantis's marked strike, one crawler that heals if you walk off.
- **Batroost Thicket:** each clearing is about 10 across, so a cloud bunches up in one spell. Going back to the middle is always the way out.
- **Fogwood Run** is the only ground with one way in and one way on. Five fog pockets, all off the straight.
- **Lurkfog Tangle:** hard loners that come to you on narrow trails, and never a dead end: the braid always offers a second way. Six fog pockets.
- **Mosswallow Mire:** the plank walks are 2 wide, so a Mystic is never surrounded between islands and always is on them. (`04_mosswallow_mire.png`)
- **Glowcap Dell:** wisps shoot from the ring you are not on yet. Cross at the gaps or take them from behind.
- **Wisplight Glade:** the longest open lanes on the floor. Each wisp has three posts about 4 tiles apart to blink between.
- **The Husk Hollows:** rooms 9 to 12 across with 3-wide necks, so a tank can turn a pack away from the healer. The loop gives a way back.
- **The Grove** has the four layers of DESIGN 3.5: the outer shelf, the heart island by two causeways, a rope spot behind the
  northern mangroves down to **the Drowned Floor**, and, behind a crack in its wall, **the Spawning Cellar**, easier and denser.
  Contested outside; Deadzone on the heart island and below.

**Measured by the drawing tool:** 760 to 1,260 open tiles each; every tile can be walked to; no two shapes overlap by more
than 42% (Mantis Lea and Glowcap Dell, both round). One flag: Fogwood Run stands where Floor 2 has Ridgecat Crags. The
shapes have nothing in common, and it belongs beside the arrival.

**The recipe (DESIGN 9.4):** 1 training, 4 class (one each), 2 mixed, 1 group, 1 large, plus the caves. The monsters' new
groups must still pass `python tools/balance.py --check` when they move into the plan file (FL2).

## 8. Caves and dungeons

Jay, 2026-12-23: "we dont want every dungeon looking the same". Each has a style of its own in `maps/cave_grounds.py`, so none
comes near the one-third limit. Floors marked "speed ok" are 100 to 125, like today's caves, and are used below ground in Canary's map.

| Place | Under | For | Plan | Floor and walls |
|---|---|---|---|---|
| **The Fog Cellar** | Fogwood Run | party of 3 to 4 | the cellars of a lost roadhouse: a barrel hall, a kitchen, a stable end fallen in; doors to hold | new "roadhouse": grey slabs (429, speed ok) and rot, stone walls |
| **The Rootmire** | Mosswallow Mire | solo at 78, overwhelming at the nest | one flooded cavern with a spiral shore, the nest in the middle | "moss" (194): wet earth, slimed walls |
| **The Capvault** | Glowcap Dell | party of 3 to 4 | one tall vault under the Great Cap, its giant stems as pillars, and four side pockets | new "capvault": dark rock soil (4394 on, speed ok), dressed all over with glowing caps |
| **The Root Deeps** | the Husk Hollows | party of 3 to 4 | inside a root: a long bent tube with side chambers, then a drop to the heart room | new "heartwood": root earth (368, speed ok) with **bark walls** |
| **The Drowned Floor** | the Grove | large group | the old lake bed: a wide hall between standing trunks, two pools | new "silt": grey sand (19271 on, speed ok), mangrove roots, shells |
| **The Spawning Cellar** | the Drowned Floor | large group, easier | tight round cells like a clutch of eggs | "hive" (12851) with pools |
| **The Underwell** | Rootwell | story, no hunting | a stair behind the well to the first climbers' lamp room, where Rootwell's oldest lamp burns | "cut_stone" (499), lamps, water |
| **The Root Tunnel** | the South Root | secret 9 | a short crawl under the root, between the open land beside Mantis Lea and beside Batroost Thicket, with a niche halfway | "roots" (368), under 200 tiles |

Light: the Drowned Floor and the Root Deeps' lower room are pitch dark, and their entrances say so. The Rootmire and the
Capvault are lit only by their own glowing caps. The rest keep wall lamps on north and west walls.

## 9. The way up

**The Pass** (204, 84), 40 by 30 tiles. A hollow where the road runs into the Spire Root. The Mossback Warden lies across it,
grown over. The monsters file asks for a clear middle of at least 14 by 12, so two bound players can get 7 tiles apart, with
solid things only at the edge: this gives 24 by 16, with roots, boulders and a crushed cart round it. The old toll road
goes on north between root walls to the Spire's door, sealed by two boulders until the Warden's first death.

**The labyrinth**, three roofed levels, rooms and passages, never a cell maze. The forest wins more with every floor:

| Level | Idea | Holds |
|---|---|---|
| 1, **the Old Gatehouse** | dressed stone with roots working in between the blocks; the garrison's guardrooms, stores and kitchen | the puzzle below |
| 2, **the Bark Halls** | the Barkmask people live here: drying lofts, a mask-carver's shop, a song room, sleeping nooks | the garrison, a prisoner to talk to |
| 3, **the Heartwood** | you are inside the root: ring-grained floors, bark walls, sap pools, no straight wall | the last landing, a rest fire |

*Puzzle:* six dead lanterns on level 1 light in the order carved beside the doors, and the stair opens. A wrong one puts them all out.
A Keeper and a Piper guard each landing, and the stretch before the boss door is empty, so a raid can gather.

**The Sleeping Trunk's hall.** Round, 34 across, bark walls, an open roof of roots. The monsters file's needs are kept: the
Trunk rooted in the exact middle, clear floor for 9 tiles in all eight directions, no pillar nearer than 10, and
`f3_heartroot_1` to `_4` at (-7,-4), (7,-4), (-7,4) and (7,4) from the middle, open on every side. The lamp in the broken trunk must be there after the fall. The floor is one great slice
of wood, its rings showing how far you stand from the boss. An antechamber south, the sealed stair to Floor 4 north.

## 10. The twelve secrets, as places

The riddles are already written (`tools/gen_floor_content.py`), and each now has a spot it describes truly. What each one does is the life session's.

| # | Secret | Where | Why it fits |
|---|---|---|---|
| 1 | Hollow Baobab | (66, 284), south of Lampfoot, no path | the oldest standing trunk, its scar with seven lines; a round lamp-lit study inside |
| 2 | Canopy Mother | (190, 293), the south edge | the one green rope where the trees give out; a wood above the fog |
| 3 | Firefly Path | (76, 101), into the Grey | 24 tiles of fog where lights walk a path, ending at a still pool |
| 4 | Root Apothecary | (188, 104), under the Spire Root | a curtain of hanging vines |
| 5 | Still Door | (30, 100), deep in the Grey | the one stone the fog never covers |
| 6 | Lost Cutter | (156, 62), end of the Cutters' Track | the axe that rings after dark; you walk him to the Cutters' Camp |
| 7 | Waking Root | (262, 287), the south-east corner | the only seat for a long way |
| 8 | Mushroom Ring | (262, 269), Glowcap Dell's south pocket | a perfect round |
| 9 | Root Tunnel | (164, 246), under the South Root | two grounds that cannot see each other |
| 10 | False Mapper | (88, 240), Lampfoot's edge | every newcomer passes him |
| 11 | Weapon Master | (12, 288), the far corner | where no path bothers to go |
| 12 | Stash Nest | (218, 235), up a tree at a clearing's edge in Batroost Thicket | grey feathers on the ground below |

**Places the quests need** (life file, section 3.2; spots in `QUEST_SPOTS`):

| Place | Where |
|---|---|
| The eleven notches; the First Climb's lamp | Lanternfall; the First Lantern |
| Three cry-hollows | by the edges of Mantis Lea, Mosswallow Mire and Wisplight Glade, outside them |
| The hollow log | the last bend of Fogwood Run |
| The Drowned Camp | (223, 284), on Mere Beck's bank below the Eel Weir |
| Four wisp stones | just inside Wisplight Glade's southern edge |
| Five dead lamp-posts | the last stretch of the Hollows Track |
| Three daily lamps | from twelve posts: four on Lantern Road, three on Mere Road, three on Spire Road, two on the North Track |
| Rootwell's oldest lamp | the Underwell |
| The rope post; the memorial | the ropewalk; Lantern Hall |
| Dewcaps to pick | the verges of Lantern Road |
| A fishing pool for the Mire Otter | (89, 134), outside Mosswallow Mire, near Sorcha's hut |
| Three unlit posts for the Fogmoth | outside Wisplight Glade: (110, 84), (174, 88) and (152, 116) |

**What the secrets' scenes need** (steps in the life file, section 2.4; boxes in `SECRET_ROOMS`):

| Secret | Room | Fits because |
|---|---|---|
| Canopy Mother | boughs 16 by 12, one level up at (182, 280), a nest in the middle, three cocoon spots on the far boughs | over plain forest, off every ground |
| Root Apothecary | 5 by 5 behind the vines, a green lamp | beside the Spire Root, off every ground |
| Still Door | 4 by 4 behind the stone, a shelf | the Grey has no monsters |
| Lost Cutter | 73 tiles from his stump to a chopping block at the Cutters' Camp; three spots beside the track for false lights | the track runs between Wisplight Glade and the Husk Hollows and enters neither |
| Waking Root | five clear tiles all round the stump | open forest corner |
| Root Tunnel | mouths at (160, 246) and (168, 246) | open land on both sides, outside both grounds; the strips are only about 3 tiles wide, so keep them walkable |
| Weapon Master | a hut and a small yard, 12 by 12 at most | the far corner |
| Stash Nest | platform 7 by 5, one level up at (219, 229), three nests, two leafy tiles by the trunk | over the trees beside the clearing, so it hides no monster |

## 11. Lighting

- Rootwell's streets: a light within 3 tiles. Roads: within 4, Lantern Road within 3. Lampfoot and Merebank: within 4.
- **Lanterns are the floor's signature**, so its lamp posts are one design, used nowhere else, and are put on the art list.
- Grounds keep natural light only: glowcaps in the Dell, wisps in the Glade, a fire at every gate.
- The Grey has no lamps at all. Its path is the only unlit one on the floor, and a sign says so.

## 12. Build order

Each is one session's work with its own files (hooked in through `HOOKS[3]` in `maps/layout_floor.py`, as Floor 2's are). Every map task ends
with before and after pictures for the lead and these checks clean: **`finished_check --floor 3`**, **`wall_check`**,
**`underground_check`**, **`cave_floor_check`**, **`balance.py --check`**, `check_names`, `check_records`, and the boot test. The first two map
tasks also widen the checkers that only cover Floors 1 and 2 today. "Checks" below means all of them.

| Task | What | Needs | Done when |
|---|---|---|---|
| **FL1** Fog in the client | the overlay module: three strengths by place, the option, off indoors and underground | none | screenshots in a real client at each strength; names, bars and lamps readable; no slowdown on Jay's PC; the lead has looked |
| **FL2** The new skeleton | rectangles, gates and spurs into `floor3_plan.py`, the monsters' groups with them; `floor3_design.py` retired or read by it | none | `balance.py --check` and the wilds walk test pass; the map builds and boots |
| **FL3** Bark walls and roots | the hollow-tree wall family with moss roofs, the great-root ridge and the root arch, as builder rules | none | a test build shows every corner, door and window right; `wall_check --plant` catches a planted fault in the new family |
| **FL4** The land | five roots, water, Lanternfall, roads, landmarks, the Grey, the floor's edge | FL2, FL3 | Checks; every landmark walkable from the temple; Lanternfall is a protection zone |
| **FL5** Rootwell, the ground | the Hollow, the quarters, streets, gates, furniture | FL3, FL4 | Checks; every building furnished for its job; all town points set |
| **FL6** Rootwell, above | gallery, loft, Crown, Boughwalk, Bough House | FL5 | Checks on every level; no leaf roof hides a street from someone standing in it |
| **FL7** Lea, Roost, Run, Tangle | four grounds, the Fog Cellar | FL2, FL4 | Checks; `hunt_check` budgets; no two plans alike; fog pockets out of sight of the gates |
| **FL8** Mire, Dell, Glade, Hollows | four grounds, the Rootmire, the Capvault, the Root Deeps | FL2, FL4 | as FL7 |
| **FL9** The Grove | four layers, the Drowned Floor, the Spawning Cellar | FL4 | Checks; Contested and Deadzone set; the rope spot works both ways |
| **FL10** The Pass, labyrinth and hall | section 9 | FL3, FL4, the boss scripts' needs | Checks; the seal test; the lantern puzzle opens in game; the hall's clear lanes measured |
| **FL11** Secrets, quest places, the Underwell | twelve secrets and section 10's quest places, with their points | FL4, FL7, FL8 | Checks; each riddle read aloud beside its place still fits |
| **FL12** Homes | Lampfoot, Shrinewalk, Merelight, Merebank, Heartwood Manor | FL4, FL5 | Checks; no two plans alike; every house has a price, a door and a bed |
| **FL13** Light, life and a walk | lamps, small game, people in place; the whole floor walked | all | Checks; `nightrender` shows no dark road; a tester party walks Lanternfall to the Trunk's hall; pictures on the approvals page |

FL1, FL2 and FL3 can start together. After FL4, the grounds, the Grove and the Pass can be designed side by side, but only one session at a time may write the map. FL3 and FL5 carry the
most risk: the lead should look at a first corner of the tree before the rest is built.

**Template parts:** 1 the design (here) and twist (monsters); 2 to 4 here; 5 and 6 monsters, with the rooms here; 7 life; 8 places here,
workings life; 9 and 10 life; 11 homes here, people life; 12 life; 13 section 8 of the monsters file and 7 of the life file, plus FL13; 14 at opening.

## 13. Agreed with the other two sessions

**Monsters** (`2026-12-23-floor3-monsters.md`, as of commit 22405761): section 7's groups are its table; the Pass and the hall
meet its sizes; fog pockets are placed for its lurkers; the Capvault and the small game are in.

**Life** (`2026-12-23-floor3-life.md`): all its buildings and quest places have a spot, and both files use the same names. This file
has the last word on where things stand. Herbwife Sorcha has a hut at (92, 140) if she is built.

**For the lead, from the other two files:** both found that Floor 2 pays more experience than Floor 3 from level 61. It needs a
decision before the monsters are built, and changes nothing on the map.

## 14. Questions for Jay

- Q179, the town's look: **"yes"** (2026-12-23), one giant hollow tree.
- Q180, the fog's look: **"yes"** (2026-12-23), drifting fog with a setting to turn it down or off.
- Q181, the one big sight: **the Crown** (2026-12-23): "WOW nice job on both, thats a hard pick. im going to lean towards A though, you were
  right on your call." The lake of lights is used too, as a place (section 5). The broken Spire is dropped: "the broken spire wouldnt fit,
  according to the lore player are already in the tower and climbing." The pictures he approved are `q181_a_crown.png` and
  `q181_c_lake_of_lights.png` in `.local/review/floor3/`; FL6 and FL4 build to them. What each still needs:
  - *The Crown:* the fog overlay must stay off the deck and lie only on what is below. FL1 has to prove that too.
  - *The lake of lights:* one item of our own, the paper lamp with its reflection. The game's light has no reflections by itself.
