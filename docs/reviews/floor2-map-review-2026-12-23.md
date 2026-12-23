# Floor 2 map review (2026-12-23)

Every Floor 2 level was drawn with `tools/maprender.py` and looked at: Highrest, the eight grounds, the caves, the Roost, the
labyrinth, the boss hall, the manor. **All six faults below were fixed the
same day** (`maps/floor2_finish.py`, and `Map.soft_edges` in `tools/mapgen.py`). Still not covered: walking it in the real client, and the
insides of the estates (they are players' own rooms).

**A seventh fault, found while fixing them and worse than the rest: three ramps were missing** (the Bone Chime's hill, the chime estate's hill,
the gorge wall by the rope bridge). The road's dirt ran under a ramp's foot but not under its slope, so `Map.complete_objects` removed the
ramp as half an object. `floor2_finish._ramps` lays one ground under each ramp, and `floor2_country.walk_check` now fails if a planned ramp
is not on the finished map; before, it took every planned ramp for granted.

The four checks (finished, wall, way-up, cave floor) already stood at zero, so none of the faults below is caught by a checker.

## Faults, worst first

1. **Raw square steps where grounds meet, on the whole floor.** Only grass, water and mountain get soft edges. Dry earth, dirt roads, sand,
   rock soil and mud meet in blocks: round the Roost, the Pass arena, the ossuary mire, the hill tops, every dirt road on dry earth, Rimside
   in Highrest, the patches in the Dry Wells.
2. **Labyrinth and boss hall.** Level 7: the feed store (tower cells 21-33, 1-11) and the dipping yard (48-59, 30-38) are bare in the middle.
   Level 6: the wash room, kitchen and barracks are half empty. Level 4: the trampled bands in the boss hall are raw brown rectangles.
3. **Caves.** The Dry Wells (x 77-133, y 143-175) and Hornpath Hollow's eight chambers (x 167-223, y 158-183) are nearly empty; the Brood
   Cellar's store room (x 38-51, y 23-30) holds four things.
4. **The river stops about three tiles short of the lake** (x 240-243, y 139-143), though the plan says the lake feeds it. Join the water and
   keep today's crossing as a plank footbridge.
5. **Highrest.** Forge Lane has a gap near town tiles (65, 53) and Tally Lane near (76, 22). Thin rooms: Moot House, Quartermaster, Merchant,
   Outfitter, the bank and the armoury. A plain lawn between the forge yard and the Ropewalk.
6. **The manor's roof pond** (x 13-17, y 130-133, level 4) has no bank: edges are skipped on house tiles.

Good as it stands: town streets and roofs, the Crown, the houses and estates from outside, the Stampede Deeps, Blighthive's cave, the chapel, the
mess hall, the hall of horns, road lamps (0 problems).

## The plan (done)

**Fault 1 is one rule.** Add these sets to `tools/ground_edges.json` and lay them in `Map.edge_grounds`, under the grass pieces, Floor 2 only
at first (x 2000-2399). Learned from Canary's map; all can be walked over. Order N, E, S, W, dNW, dNE, dSW, dSE, iNW, iNE, iSW, iSE:

| Ground on top | Pieces |
|---|---|
| sand 104 | 4585-4596 |
| rock soil 4394-4410 | 4503-4514 |
| dry earth 970-972 | 994, 1005, 1004, 995, 996-999, 1000-1003 |
| dirt 103 | 4656-4667 |
| cave dirt 351-355 | 4785-4796 |

The upper row lies over the lower; all lie over 280, 4584 and 6388. Some pieces were filled in from the number order, not counted: look at
the corners in a render. `tools/mapgen.py` is shared: the map session was asked on 2026-12-23 and had not answered when this was written.

**Faults 2 to 6** go in one new module, `maps/floor2_finish.py`, called at the end of `maps/floor2_outlines.py` `build`. It runs last with its
own random numbers, so nothing already placed moves. Solid things only where the free tiles round them stay joined, and never in
`dungeon.keep_clear` (points and spawns). In `maps/highrest.py` `_lane`, keep the random draw but always lay the tile: that closes the gaps.

Then: the map checks, a boot test on a separate copy, before and after pictures as `--fyi` items. No spawn, price, drop or boss number changes.

On Jay's PC only: the "before" pictures in `.local/review/f2finish/before/`; `.local/scratch/f2/r.py` builds the map once (about 3.5
minutes) and then draws any view from the saved copy, `before.pkl`.
