# The first custom house set (housing design section 8)

Jay, 2026-11-28: "i think the estates and manors should have custom items. they should have life to them. so maybe a
custom statue, rug, maybeee floor? ... starting with the donation houses." Every piece follows `art/ITEM_RULES.md`
(I0: never a Tibia look-alike; I1: the brief first). None goes on the live map until Jay approves the review sheet
(`ART_FOR_JAY/house_set_review.png`, I11).

## How the pieces are made

- **Flat pieces** (floors, rug, house plate) are drawn by `tools/make_house_set.py`: tiles must repeat without a seam,
  which a render can't promise, so they are built pixel by pixel from the same 8-tone ramps as the items
  (`art/pipeline/outfit_palette.ramp`), with the same dark 1 px outline where a piece has an edge.
- **Standing pieces** (hearth, statue, chandelier, songbird stand) are item models (`art/models/item_house_*.py`,
  `globals().update(STANDING)`), rendered with `sh art/pipeline/render.sh`. Bigger than a tile: they use the full
  64 x 64 canvas, standing on the bottom-right tile and spilling up-left like Tibia's big objects.
- **The house cat** is a creature (`art/models/house_cat.py` on `quadruped.py`, `QUADRUPED_RULES.md`), checked
  with `python art/pipeline/check_creature.py house_cat`.
- **In the game** each piece is drawn on a spare Tibia item number (`tools/install_effects.py`, as the custom corpses
  are). `tools/make_house_set.py --sheet` packs them into `art/houseset/game/`.

## Rules learned on this set (H-rules, added as they come)

- **H1 Tiles repeat.** A floor or rug piece must meet its own copy on every side with no visible seam: draw it on a
  wrapped canvas (every coordinate modulo the tile size) and check it 4 x 4 on the sheet.
- **H2 A floor is quieter than what stands on it.** Floors use a narrow ramp (tones 2-5 of 8) and 1 px seams, so
  furniture and players still read on top; the accent (the gold ring, the dark border) is the only strong line.
- **H3 A rug is laid in nine pieces** (four corners, four edges, a middle) so it can be any size; the motif sits in the
  middle piece and repeats once per tile, the fringe only on the outer edge.
- **H4 Big standing pieces fill the 64 x 64 canvas from the bottom-right tile** (their base on that tile), like Tibia's
  statues and fountains: the item's footprint is that one tile; the rest is drawn up and to the left.
- **H5 Something moves in every paid house** (housing design 8): the hearth's fire and the songbird have 4 frames;
  until the installer animates spare items, the sheet shows the frames side by side and the game gets frame 1.

## The briefs

**Honey parquet (estates' floor).** Silhouette: none (a floor). Basket-weave parquet in honey wood, squares of four
planks turning 90 degrees, each plank a slightly different tone; a separate dark walnut border with a thin gold line
inside, laid round the room's edge in eight pieces (four sides, four corners). Look-alike: Tibia's wooden floors are
straight planks in one direction; ours is a basket weave with a gold-lined border.

**Pale stone with a gold ring (the manor's great hall).** Large pale limestone slabs with fine grey seams; four tiles
together carry a gold ring with a small tower at its centre (the Spire's mark). Look-alike: Tibia's marble floors are
plain or chequered; ours has the inlaid ring and tower.

**The Spire rug, three colourways.** A woven rug: deep border band, a fringe on the outer edge, and in the field a
small tower inside a ring, once per tile. Garden estates: moss green and cream; town estates: wine red and gold;
the grand estate and the manor: midnight blue and gold. Look-alike: Tibia's carpets are plain fields with a simple
border; ours has the tower-and-ring motif and a fringe.

**House plate.** A carved oval of dark wood in a brass rim, hung by the door, with the tower mark at the top and three
carved lines of a name below. Look-alike: Tibia's wall signs are square boards; ours is an oval plate with a rim.

**Hearth.** A stone fireplace two tiles wide: rough grey stones, a dark wood mantel shelf with a candle and a small
pot on it, a deep firebox with a fire of three tongues that moves (4 frames) and an orange glow on the hearthstone.
Look-alike: Tibia's fireplaces and ovens are brick boxes; ours is fieldstone with a wooden mantel and a living fire.

**Keeper's statue.** A robed figure, hood back, standing on a square plinth and holding a small tower in both hands
against the chest; pale stone with a moss line at the plinth. Not a warrior or a beast. Look-alike: Tibia's statues
are heroes, monsters or angels with wings; ours is a robed keeper with a tower.

**Ring chandelier.** A wrought-iron ring hanging on three chains, eight lit candles round it, a gold boss in the
middle; it hangs above the floor, so the sprite floats in the upper half of its canvas. Look-alike: Tibia's
candelabra stand on the floor; ours hangs.

**Songbird stand.** A thin brass perch on a tripod with a tiny water dish, a round yellow-and-teal songbird on the
bar that hops and turns (4 frames). Look-alike: Tibia's birdcage is a closed cage; ours is an open perch with the bird
out.

**Chimney with smoke (HB14, outside).** A fieldstone stack, coursed like the hearth below it, with a slate cap one
pixel wider all round and a dark soot ring round the flue; smoke rolls up and to the left as one soft column of uneven
puffs in three greys, thinning to nothing at the top, 8 frames on one path so the loop never jumps. Stands on the roof
over each hearth (`tools/make_chimney.py`, spare item 33297; placed by `Map.chimneys` in `tools/mapgen.py`).
Look-alike: Tibia has no chimney plume (its "chimneys" are indoor fireplaces and its smoke is ground haze). Sketch A of
three, the lead's pick, 2026-12-22. Approved by Jay the same day: "chimney and hawk cowl are approved".

**House cat.** A small domestic cat, ginger tabby with a white chest and paws, a short blue collar with a gold bell
(its signature, seen from every side), tail held up with a curl at the tip. Attitude: unhurried, a cat at home.
Look-alike: Tibia's cat; ours is ginger tabby with a belled collar and the tail-up walk.
- **H6 A spare item for a custom floor must be a ground with no name that stands nowhere on our map** (the parquet test
  uses 20012). The installer reskins it only when the set is approved (`APPROVED` in `tools/make_house_set.py`);
  `SPIRE_HOUSESET_TEST=1` installs into a throw-away copy of the client files to check the sheets decode.
- **H7 Hanging and big pieces are judged in a dressed room**, not alone: `tools/house_set_review.py` draws Highcrest's
  hall with the real renderer plus the set, because a piece that looks right on grey can drown beside Tibia furniture.
- **H8 A piece drawn after the set's approval waits for Jay's own yes** (`PENDING` in `tools/make_house_set.py`): the
  installer leaves it out and the map build leaves it off the map, so a Tibia stand-in never shows on his server;
  `SPIRE_HOUSESET_TEST=1` takes it into a test copy (map and client) to prove it. His yes empties `PENDING`, then
  `make_house_set.py --sheet` and a map build put it in.
- **H9 Outside pieces go on the topmost tile over what they belong to**: the chimney on the roof over the hearth; where
  that top is a roof terrace, on the railing piece (the terrace walk stays open); where it is an open balcony, against
  the storey's wall. The map build fails if a hearth has none of these above it.
