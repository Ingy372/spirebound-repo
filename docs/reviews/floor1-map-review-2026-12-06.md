# Floor 1 map review (2026-12-06)

Asked by Jay: "i would like to do a review of all the mapwork. just because i said im not worried about it looking
hand drawn doesnt mean that it shouldnt be detailed and complete. we have to remember our claim. we are working on
making an AI vs player challenge ... players examining EVERYTHING. we want them to find that the ai world we are
creating is up to their standards."

## How it was done

- The whole of Floor 1 (400 by 400 tiles) drawn with the real sprites by `tools/maprender.py` at ground level in
  sixteen blocks, plus the town from above with its roofs, the town's upper floors, two blocks of the caves one level
  down, and the three deeper levels (boss halls and private rooms).
- Automatic counts from the map itself: gaps in the ground, how much stands in each house and building.
- Evidence pictures (Jay's PC only, never in git): `.local/map_review_2026-12-06/`.
- **Not covered:** nothing was walked in the real client; about half of the cave level was not looked at; Floors 2 to
  10 (paused). Five grounds (Thornsnap Hollow, the Bandit Road, the Old Quarry, Smugglers' Ridge, the Fallen Bastion)
  were being widened by another session during the review and must be looked at again when that lands.

## The short version

The map is **correct but not finished**. Nothing is broken: there is no hole in the ground anywhere on the surface,
walls and corners are right, every building has a roof, the river, bridges and marsh look natural, and the trails
inside the hunting grounds wind well. But a critic walking Floor 1 would find the same three things again and again:

1. **Big flat rectangles with almost nothing in them:** the boss halls, the rock grounds, the public halls, the open
   country.
2. **The same shape repeated:** every hunting ground is a box with a hedge, two grounds share one layout, the caves
   are all the same ring of corridor.
3. **Landmarks that are only outlines:** the labyrinth, the Old Watchtower, Millcross.

Those are exactly what "an AI built this" criticism looks for, so by Jay's new standard most of it has to be fixed
before the public challenge. None of it blocks the friends test.

## Findings, worst first

### High: the places every player sees and remembers

- **F1. The boss halls are empty boxes.** The Gate Hound's hall, the Axe-Lord's hall and the private halls are plain
  rectangles of one floor colour, about 30 by 25 tiles, with a dozen pieces of rubble and a few fires scattered at
  random (`boss_halls.jpg`, `instance_rooms.jpg`). This is the climax of the floor and it is the barest place on it.
  *Fix:* design each hall: an entrance stair, pillars that matter in the fight, a raised dais, braziers along the
  walls, banners, a floor pattern, the boss's own marks (the Hound's kennel chains, the Axe-Lord's trophies).
- **F2. The labyrinth is an open-air maze standing in a field,** joined by a straight corridor to a square boss yard
  (`labyrinth.jpg`). There is no tower foot, no gatehouse, no sense of entering the Spire.
  *Fix:* a gatehouse and the tower's base around the entrance, the maze under a roof with wall lamps, dead ends that
  hold something (a skeleton, a chest, a warning carved on the wall), rooms breaking up the corridors.
- **F3. The Old Watchtower has no tower.** It is one walled square inside another with a dirt yard in the middle
  (`old_watchtower.jpg`). *Fix:* a real tower with storeys you climb, a broken wall, outbuildings, a gate.
- **F4. The rock grounds are flat grey slabs.** In Shard Fields, the Old Quarry and the rock ground north of town,
  the solid rock is drawn as one flat grey floor hundreds of tiles wide with nothing on it and a ruler-straight outer
  edge (`rock_grounds.jpg`, `rock_slab_close.jpg`). It reads as an unfinished floor, not a mountain.
  *Fix:* raise the rock as a mountain top one level up with proper cliff faces, break the outline, and put ledges,
  rubble, scrub, crystal or ore seams and old quarry gear on what can be seen.
- **F5. Public halls are large rooms with little in them.** The big hall north of the Hearth has four benches
  upstairs in about 250 tiles; several upper rooms are completely bare or hold one bed; carpets are solid red
  rectangles that look like paint (`town_inside.jpg`, `town_upstairs.jpg`). *Fix:* furnish each hall for what it is
  (Hunters' Hall: trophies, a map table, weapon racks; the inns: tables, kegs, a kitchen, guest rooms; the Registrar:
  desks, ledgers, shelves), real patterned carpets, and no room left without a purpose.

### Medium: sameness a veteran notices within an hour

- **F6. Every hunting ground is a rectangle with a hedge around it,** fifteen of them (`roads_and_pond_ground.jpg`).
  *Fix:* wandering outlines, rounded corners, borders that fit the place (cliff, river, bramble, ruined wall) instead
  of one hedge everywhere.
- **F7. Smugglers' Ridge and the Fallen Bastion share one layout:** the same four ruined rooms on the same ring of
  trail, one in fir and one in autumn trees (`shard_fields_and_ridge.jpg`). *Fix:* give each its own plan (a ridge
  camp with tents and lookouts; a fallen fortress with a curtain wall, a keep and a breached gate).
- **F8. The caves are all the same ring of corridor,** the same width all the way round, with scattered bones
  (`caves.jpg`). *Fix:* chambers of different sizes, narrow squeezes, side pockets, a feature per cave (a pool, a
  collapsed shaft, a nest, a miner's camp).
- **F9. Roads run ruler-straight with square corners,** and at least one trail south of town stops dead in the grass.
  *Fix:* run every road through the winding routine, and make every road end at something.
- **F10. The open country is bare.** Whole quarters of the floor (most of the south-east, the north-west, the land
  between grounds) are lawn with evenly sprinkled trees; woods grow in rectangular blocks; the lakes are plain ovals
  with nothing on the shore; the roadside camps are a dirt patch with six stones (`southeast_lawn.jpg`).
  *Fix:* give the country things to find: farms, a shepherd's hut, standing stones, a wrecked cart, a hunter's blind,
  a shrine, reeds and a jetty on each lake, woods with natural edges and clearings. Function first: each gets a
  small use (a fishing spot, a herb, a rumour, a rest fire).
- **F11. Millcross is a grid.** Eight near-identical cottages in two rows on a rectangle of dirt road, an oval field,
  and a "mill" that is one small hut (`millcross.jpg`). *Fix:* a real mill on the water with a wheel, a village
  green with a well, fences, gardens, a barn, animals, cottages that differ and face a lane.
- **F12. The town outskirts.** Rows of identical houses stand outside the wall with no paths to their doors, no
  yards and no fences; inside the wall the grass between houses is bare; the diagonal stretches of the town wall
  look like a staircase. *Fix:* paths to every door, small gardens and fences, street trees, and proper diagonal
  wall pieces or a wall that turns in straight runs with towers at the corners.

### Low

- **F13. Homes for sale are nearly empty** (58 homes; typically one object for every four floor tiles: a bed, a
  chest, a table). This is normal for houses players buy and furnish, so it is not a fault, but the ordinary homes
  still differ too little in plan.
- **F14. Black tiles at the edges of the rock grounds** (about 6,900 tiles of the black "nothing" ground on the
  surface). They are meant to be hidden under rock. *Check in the client* that a player never sees a black patch.
- **F15. The edge of the world is a straight line of trees** on all four sides.

## What is good and should be kept

- No gaps in the ground; walls, corners, doors and roofs follow the rules everywhere looked at.
- The river with its banks and three bridges, and Reedmarsh's water and islands.
- The winding trails and clearings inside the forest grounds.
- The town from above: varied roofs, the Hearth at the centre, lit streets, the estates and Spire Manor.
- Grass is varied tile by tile, so nowhere shows a repeating pattern.

## The standard from now on

A place is finished when, standing anywhere in it, a player sees something that belongs to that place and nothing
that looks like an empty box. In practice, for every area:
1. No room or hall without a purpose and the furniture for it.
2. No flat stretch wider than a screen (about 15 by 11 tiles) of one ground with nothing on it.
3. No two grounds, caves or buildings sharing a plan.
4. No straight outline longer than a screen on anything natural.
5. Every road ends at something; every landmark has a use.
6. Function first: detail never blocks a path, a spawn or a fight (the existing map rules still apply).

These go into the builders, not into hand placement, so every later floor inherits them, and a checker measures
rules 2 to 4 so a map cannot be committed while it breaks them.

## Order of work (roadmap Step 6b)

1. **MW1** the boss halls and the labyrinth (F1, F2): what every player ends Floor 1 with.
2. **MW2** the Old Watchtower and the rock grounds (F3, F4).
3. **MW3** the public halls and town outskirts (F5, F12).
4. **MW4** ground outlines and the two twin grounds (F6, F7), after the widening work lands.
5. **MW5** the caves (F8).
6. **MW6** roads and the open country (F9, F10).
7. **MW7** Millcross (F11).
8. **MW8** the finished-place checker and the small items (F13 to F15), then a walk of every area in the client.
