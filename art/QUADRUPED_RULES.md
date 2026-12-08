# Rules for four-legged creatures (boar, wolf, ram, mole, and every later one)

Written after the Bristle Boar rework (Jay, 2026-11-15: "create rules that will apply to all 4 legged creatures...
so when I switch to a less expensive model, it's still able to produce premium results"). The boar
(`art/models/boar.py`) is the worked example. Follow the steps in order. Do not skip the checker.

## The recipe

1. **Write the identity first, in the model file's docstring, before any shapes.** Three lines:
   - *Coat:* a colour family that is NOT the Tibia look-alike's (Tibia's boar is orange-brown, ours is charcoal).
   - *Signature:* one or two features Tibia's version does not have, that show from above (ours: an ember-red
     crest down the spine, big ivory tusks sweeping out and up). List them in `SIGNATURE = [...]`.
   - *Attitude:* one pose word and how the body shows it (ours: "about to charge" = head low and forward,
     tall shoulder hump, small hindquarters, ears pinned back, tail straight up).
2. **Build on `art/models/quadruped.py`.** The creature file is a `SPEC` of sizes plus its own extras (see the boar).
   Never copy the leg, walk or tail code into a creature file again.
3. **Find the Tibia look-alike** (`LOOKALIKES` in `tools/art_refs.py`) and set `REFERENCE`. It is for size and
   readability only: never match its colours or pose.
4. **Render, then run the checker until every line passes:**
   `sh art/pipeline/render.sh <name>` then `python art/pipeline/check_creature.py <name>`.
   Each FAIL line says what to change.
5. **Do the refinement pass** in `art/DETAIL_RULES.md` (real anatomy, no plain balls, drawn lines, marks, rims).
6. **Then look.** `python tools/art_review.py <name> 4` (all four directions, standing + walk) and view the
   creature on grass at game size. Fix what the eye catches, re-run the checker, and only then show Jay.

Creatures that are not four-legged (insects, shells, hoppers, plants) also follow `art/CRAWLER_RULES.md`,
which adds the grass-contrast rule and the body-plan settings for the checker.

## The rules, and why each exists

| # | Rule | How it is enforced |
|---|---|---|
| 1 | **Tibia size.** The longest side in the east view is 0.85-1.2x the look-alike's. | checker "size" (`SIZE`) |
| 2 | **Nothing cut off, placed like Tibia.** Each direction sits against the tile's right and bottom edges and spills up-left. | `AUTO_PLACE = (1, 1)`; checker "fits the canvas" |
| 3 | **Legs show from every direction.** Feet are planted wider than the body, so they are visible from above when walking north/south. | `quadruped.spec()` refuses feet inside the body; checker "legs show" |
| 4 | **Legs join the body.** Shoulder and haunch muscles sit over the tops of the legs. Stout animals: thick short legs (`leg_r` 0.035+); runners: long thin ones. | built into `quadruped.build()` |
| 5 | **The head is a separate shape** with its own dark contour where it overlaps the chest, and takes at least a tenth of the sprite. | head is not "soft" with the body; checker "head is big enough" |
| 6 | **Eyes always show** (south, east, west): on the head's surface, bright, 2+ pixels. | `quadruped.on_surface()`; checker "eyes show" |
| 7 | **The face carries the attitude.** Angry: dark brows slanting down toward the snout, head below the shoulders. Calm: head up, no brows. | per creature (boar's brows) |
| 8 | **Signature features show from all four directions.** Put them on top (crest, horns, mane, back markings) or sticking out sideways (tusks), never only on the flanks or belly. | `SIGNATURE`; checker "signature shows" |
| 9 | **Obviously not Tibia's.** At least 35% of our pixels use colours that are nowhere in the look-alike's sprite. | checker "obviously not the Tibia sprite" |
| 10 | **Three values, not one.** Coat, a clearly lighter or darker second area (belly, snout, legs), and one bright accent (crest, eyes, tusks). A sprite that is one brown from nose to tail reads as a blob. | palette; checker "contrast" |
| 11 | **8-tone ramps with grain.** Every coat ramp has 8 colours; `PIXEL_RULES` comes from `quadruped.pixel_rules()` (grain + tone thresholds). Dark coats pass `dark=True`, and their lightest tone must still be mid-grey (~130) or the animal becomes a black hole on grass. | `quadruped.pixel_rules()`; checker "tones" |
| 12 | **North/south length.** `GROUND_STRETCH` 1.0 for stocky animals, up to 1.6 for long lean ones. If the north or south view is over 58 px tall, lower it. | checker "fits the canvas" |
| 13 | **The walk has a second motion.** Besides the legs, something else moves every frame: crest flick, tail, ears, head nod. | `nod`, `bob`, creature extras; checker "walk moves" |
| 14 | **Light lean.** `HEIGHT_SHEAR = 0.30`, `LEAN` 10-18. (Only tiny low animals like the rat use 0.) | copy from the boar |

## What the checker cannot see (look for these yourself)

- The silhouette alone should say which animal it is: squint at the sheet on plain grey.
- Tusks, horns and tails should not merge into one lump with the head in the east/west view.
- On grass, at game size, the animal should not disappear or look like a hole.
- Jay judges feel and looks last; the checker passing is the entry ticket, not the finish line.

## Creatures built to these rules

| Creature | Coat (vs Tibia's) | Signature | Attitude |
|---|---|---|---|
| Bristle Boar | charcoal (Tibia: orange-brown) | ember-red spine crest, big ivory tusks | about to charge |
| Meadow Wolf | tawny ochre (Tibia: grey) | charcoal saddle, black-tipped tail, amber eyes | prowling |
| Grey Alpha | moonlit teal-silver (Tibia war wolf: grey) | near-black mane, cheek scars, ice-blue eyes | dominant |
| Burrow Mole | mouse-grey (Tibia: near-black) | ivory spade-claws, pink snout | hunched digger |
| Stonehorn Ram | russet fleece, charcoal face (Tibia sheep: white) | pale stone curled horns | ready to butt |
| Horn Brute (F2 boss) | dusty blue-slate, rust mane (Tibia water buffalo: warm grey-brown) | one great ivory horn, a snapped stump, a cracked bone brow plate | always about to charge |
| Crowned Aurochs (F2 floor boss) | ox-blood black, cream spine stripe and muzzle ring (Tibia water buffalo: warm grey-brown) | a crown of seven amber horn tines between ivory lyre horns, one tine cracked | a king: head carried level and high |

## Lessons from the rollout

- Grey and brown coats are risky: Tibia's sprites already use whole grey and brown ramps, so a plain grey or
  brown animal fails rule 9. Give the coat a hue (ochre, russet, teal-silver) or a value Tibia's lacks.
- Short-legged animals (moles, badgers) may lower the leg checks in `CHECK`; say why in a comment.
- If a direction is too big for the canvas (pixelize warns "too big"), lower `SIZE` before `GROUND_STRETCH`.
- Horns and tusks must contrast with the face behind them (pale horn on a dark face, or the reverse),
  or they merge into one lump at game size.
- **Big creatures (2x2, e.g. the Gate Hound, 2026-11-25).** The north/south view is set by how TALL the animal stands
  (raised heads, ears, noses at the far end), not only by its length: if it is cut off at the top, lower the heads and
  the stride before touching `GROUND_STRETCH`. A dark coat's lowest tone must stay a deep colour (about 40-50), never
  near-black, or the shading turns into black patches; and on a big body the back tufts get no outline of their own
  (`selout`), or the ridge reads as cow spots.
- **Extra copies of a body part need their own names.** A creature that adds heads, mouths or ears on top of a shared
  coat (wolf.build_fur owns `mouth_l`, `mouth_r`, `brow_l`...) must name its copies differently (`smouth_l`): a clash
  leaves the shared piece at its unit size, a giant shape that fills the frame.
- **Never hide the pixel step's errors.** Run `sh art/pipeline/render.sh <name>` and read its last lines: if
  `pixelize.py` fails, the frames on disk are the OLD ones and the checker happily checks those.
- **A collar or harness sits ON the neck, not round it** (house cat, 2026-11-28). A band the size of the neck is
  swallowed by the fur and the checker finds 0-2 px of it from the back and side. Make it a little wider than the neck
  and lift it so its top shows above the fur; a bell or tag hanging under the chin cannot show from behind, so it is a
  detail, never the signature.
- **One big horn on a side-view animal (Horn Brute, 2026-12-07).** A horn that sweeps OUT sideways lands on the face
  in the view where that side faces the camera (it drops down the screen and reads as a tusk under the snout), and
  climbs off the canvas where it is on the far side. Read the facing the way `art/models/glasswing.py` does and pose
  the horn per view: keep it close to the head and give it the full forward reach where its side faces the camera,
  trim its reach where it climbs (`art/models/horn_brute.py` `_facing`). The front view keeps the wide sweep: that is
  where a party first sees it.
- **A boss fills the canvas; it cannot outgrow it.** A 64x64 look caps every creature: the Horn Brute, Old Tusk and the
  Gate Hound all end up 56-62 px on their long side. Make a boss read bigger by mass (pixel count, a taller hump,
  thicker legs) and by placing the long extras (horn, tail) where each view has room, and set `CHECK["size"]` to what
  the canvas allows (1.15-1.6 against a one-tile look-alike), saying why in a comment.
- **Facing north, a raised head or horn sets the height.** Lower it in that view only (the Horn Brute drops its head
  further facing north) before shrinking the whole animal; `GROUND_STRETCH` barely helps once the horn is the top.
- **Horns and plates take the full dark outline**, never `selout`: the lit-side outline leaves the edge open
  (`bench.py lint` reports it as "gap") and a pale horn without a dark edge melts into a pale face plate.
- **A big quadruped's mane: one mass, four tones, a ragged edge (Horn Brute rounds 2-4, the lead 2026-12-07).**
  Separate shapes read as a caterpillar, a disc, polka dots or boulders (round 2); one smooth shell in one ramp reads
  as a flat brown cap (round 3). What worked (round 4, `art/models/horn_brute.py`):
  - **One mass:** one ellipsoid shell over the FRONT of the hump, rising clearly above the back line, joined to one
    ridge down the back of the neck. The back of the hump stays hide.
  - **Four tones, each its own part and its own `soft` group**, so the pixelizer draws a dark line where they meet:
    deep shadow (`shag`, the gap locks between and behind), base (`mane`, the shell), mid (`lock`, the hanging locks,
    a step lighter) and highlight (`crest`, a few thin strokes from the crest down and back along the fall of the
    hair). Keep the shell's `texture` noise low: the strokes carry the grain, not speckle.
  - **A ragged outline:** about five hanging locks per side, uneven lengths (0.07-0.14), set ON the shell (inside it
    they vanish), the two sides shifted and re-cut, never mirrored; five tufts tossed back and up off the crest so
    the top is never one smooth curve. A small forelock (three cones) falls forward between the horn roots over the
    top of the brow plate.
  - **Sway:** walking, only the lock tips move: each tip hangs where the body was one frame earlier (the body's
    stretch and bob for frame t-1 minus frame t, times about 0.6: one pixel). The shell moves with the body and
    nothing else in it wobbles.
  - **Measure it:** the warm colour was 22-29% of the sprite (from the north to the south view); the face, eyes and
    horn roots stay clear facing south.
- **A crown or second signature needs its own value (Crowned Aurochs, 2026-12-08).** Ivory tines vanished into the ivory
  horns and dark tines into the dark coat; a middle value in a different hue (honey-amber) reads from all four sides.
  Also: a crown on a head carried below the hump is hidden facing south; carry the head up to show it.
- **A gallop is a leg timing, not new code.** `quadruped.spec(phase={...})` sets each foot's moment in the cycle; the
  Horn Brute uses front feet 0.00/0.14 and hind feet 0.50/0.64. With far legs two ramps darker than near legs, the gaps
  between them read as a charge, not a slide.
- **Boss mass.** For a bull's build put the size in a deep chest, thick shoulder muscles (`shoulder_r`) over short
  legs and a towering hump, with a small rump (`hip_r` about 0.6 of `chest_r`): the canvas fills top-to-bottom instead
  of only nose-to-tail.
