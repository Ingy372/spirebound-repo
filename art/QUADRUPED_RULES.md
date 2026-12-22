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

## How Tibia builds a horse (measured 2026-12-08 on Horse 435, War Horse 392 and Donkey 387; local references only)

Measured with the extracted references in `.local/artref/` (never shipped; no pixel or colour of theirs is used).

**1. North and south are the side views turned about the diagonal.** In every Tibia creature checked (the three
horses, the Water Buffalo, the Mammoth, the Minotaur and the Behemoth) the south sprite is pixel for pixel the east
sprite transposed (x and y swapped), and north is west transposed, in all nine frames, stand and walk. Tibia's camera
shifts height up-left at 45 degrees and treats east-west and north-south the same, so this is not a trick but the
projection. Consequences: the south view is the horse "rearing" along the diagonal (face lower-left of the body, rump
upper-right), north the same from behind; a south or north view modelled on its own never matches. **Build only east
and west, and set `DIAGONAL_VIEWS = True`** (pixelize writes S = E transposed and N = W transposed, every frame).

**The rule (the lead, 2026-12-08):** `DIAGONAL_VIEWS = True` for the Crowned Aurochs and every new quadruped. Model
and pose only the east and west views; never add per-view poses for north or south. `render.sh` runs
`art/pipeline/diagonal.py` after the workbench touch-ups, so hand edits are made on east and west frames only and carry
to south and north by the same turn (edit S or N frames never). Approved sprites (the Horn Brute) stay as they are
unless Jay asks. Eyes: hide the far eye in each side view in the model (`FAR_E` in `art/models/fell_pony.py`), not with
anchored touch-ups: an anchor on a two-eye cluster jumps between frames and goes stale.

**2. Side view proportions (Horse 435 east, standing, in the 64 px cell).**

| What | Horse 435 | War Horse 392 | Donkey 387 |
|---|---|---|---|
| outline, east (w x h) | 51 x 49 | 51 x 49 | 47 x 45 |
| outline, west (w x h) | 59 x 40 | 58 x 40 | 60 x 43 |
| covered pixels, east | 1,462 | 1,576 | 1,268 |
| rows of daylight under the barrel (east) | 15 | 13 | 10 |
| hind feet, as a share of the east width | 0.35-0.49 | 0.33-0.49 | 0.43-0.53 |
| front feet, as a share of the east width | 0.80-0.96 | 0.80-0.96 | 0.85-0.94 |
| colours | 133 | 258 | 41 |
| outline pixels that are dark | 100% | 100% | 100% |

- The barrel is about 40 px long and 17 deep (about 2.3 to 1); about 14 px of leg shows under it (0.8 of its depth).
- The feet stand at the two ends of the barrel: the hind pair under the rump, the front pair under the chest. A horse
  whose front feet stand at 0.65-0.7 of its width reads as "the back legs come too close to the front" (Jay).
- The neck rises steeply from the withers; the head (about 16 px, 0.4 of the barrel) sits above the front legs, not
  ahead of them, its top about 14 px above the back line, the face angled down. The tail hangs full to the ground.
- Standing, each pair of legs is staggered (one a step ahead of the other), so all four legs show.
- Shading: smooth tone steps with no grain, light from the upper left on the back, croup and face; a one-pixel dark
  outline all the way round and dark lines between the legs and the body. No coloured lit-side outline.

**3. The walk (Horse 435 east, eight frames).** A diagonal trot: the front feet travel about 20 px, from far forward
(x 57-63 at frame 2) to tucked under the barrel (x 34-41 at frames 5-6); the hind feet stay in x 16-36 under the rump;
the body bobs about 4 px (outline height 46-50). Ours: `stride` about 0.09, `lift` 0.056, `bob` 0.024 at the pony's size.

**4. Our Fell Pony to this construction:** `art/models/fell_pony.py` round 4 (east 47 x 46, 13 rows of daylight, hind
feet 0.26-0.36 and front 0.77-0.91 of the width; DIAGONAL_VIEWS).

**5. Hoofed legs and riders (2026-12-08, with the construction study and the mount stage).**
- A horse's foreleg knee bends forward and folds the cannon back when it lifts; its hock points backward. The
  four-legged walk's default bends paws the other way (a dog's elbow and knee), which is what Jay saw as legs "bent in
  awkward angles". Set `hoofed=True` in `quadruped.spec` for every hoofed animal (the Fell Pony, the Aurochs).
- Tibia's horse walk bobs about 4 px and its hind feet travel about 34% of the body length; check with
  `python art/workbench/construct.py compare ours:<name> tibia:435 tibia:392`.
- A mount needs a rider's seat: put it on the stage (`python art/workbench/stage.py show --mount ours:<name>_tacked
  --rider tibia:128 --ref-mount tibia:392`) and find the shift that lands the seat on the saddle cloth. The Fell Pony
  needs `--mount-shift -5 -5` (equal in x and y, so the same shift is right facing every way); set it as the look's
  displacement when it is installed, never by moving the sprite.

**6. Drawn creatures: the model gives the camera, the hand gives the finish (the lead and Jay, 2026-12-08).** Five
hand-drawn rounds of the Fell Pony were side profiles (later with a slant added) and Jay said "the camera angle is wrong
... its still off". Tibia's east view looks down on the animal from above and in front of its near side: the back and
croup are a broad surface, the body is foreshortened (about as tall as it is wide), the far legs stand up and left by
the body's width, the rump sits higher than the chest. A drawn part never starts from a side profile. Its footprint
(shape, position, overlap) comes from a model render in that pose, cut from the renderer's part-ID pass
(`art/puppets/fell_pony_cam/draw.py` shows how), and the finished pixel art is drawn onto it. Lumpy joins are corrected
by hand, keeping where they sit and how they turn. Check with `construct.py compare` that the outline box, width to
height, mass stacking and foot positions show no departure from the Tibia look-alike. The underlay model must already
carry the right silhouette in that camera (its neck, head and body size): the finish cannot fix the form.
Legs above all: drawn legs fall back to plumb posts on one ground line unless each hoof and each knee and hock sit
exactly where the underlay's do (`art/puppets/fell_pony_cam/finish.py` prints the four hooves and joints, underlay
against drawn, and the largest difference; nothing over 1 px). In Tibia's camera the far feet stand up and to the left
of the near feet, fore and hind feet lie along the diagonal, and the legs are angled forms.

## How many legs show (Jay, 2026-12-11)

"count all of the legs on the tibia horse for each direction, then count the legs on our horse and match it."

- Count with the tool, never by eye: `python art/workbench/construct.py legs ours:<name> tibia:<id>` gives the legs
  showing in every direction and frame, ours beside the Tibia look, and a picture with each counted leg coloured
  (under `.local/`). Look at the picture: the count is information, and a tail hanging to the feet can fool it.
- Tibia's horse (435): facing east and south three legs show standing and in six of the eight walk frames (two in the
  other two); facing west and north two show standing and in six walk frames (three in the other two). South is east
  turned about the diagonal, so it has east's count exactly, and north has west's. The War Horse (392) is the same.
- So the far pair is not treated alike in east and west. Facing east the far foreleg shows beside the near one; facing
  west both far legs are behind the near pair and the body and are not drawn, but for the frame or two where a far
  leg swings clear. Which frames: `FAR_HIDDEN` in the creature's `draw.py`, and `FAR_FEET` in its `walk_render.py`
  for a far foot set forward or back so it shows.
- The Fell Pony showed three in every direction; it now has Tibia's count in every direction and frame.

## The camera tool and the sprite studio (2026-12-08)

- **Before drawing:** fit the camera (`python art/workbench/camera.py fit tibia:<closest look> --body quadruped`, once per kind of body; the horse camera is `cameras/horse.json`). Then draw over the block underlay (`camera.py block <body> --camera <name>`), made from the creature's own body file in `art/workbench/bodies/`. Tibia draws its creatures from above and in front, not as a side elevation (Jay, 2026-12-09: "the tibian horse looks like its drawn more from a top view almost. 1 of its legs isnt visable"): one barrel covering the leg tops, no belly line, a far leg hidden, the back and mane seen from on top. The horse camera reads about 60 degrees down given a real horse's build (`cameras/horse.json`; its tilt is not settled by the pixels alone).
- **Before it goes to the lead:** run `camera.py check ours:<name> --camera <name> --body <body>`.
- **Hand work:** draw and pose in the sprite studio (`art/workbench/studio.py`). Lock approved pixels (`lock`), give a turned part that goes ragged its own drawing for that frame (`frame ... swap`), and read Jay's circled notes (`notes`).

## A mount under its rider (Jay, 2026-12-13: "on ours we look like were sitting in it")

- The rider's frames are shared by every mount, so the mount is fitted to the rider. Run `python art/workbench/stage.py seat` beside a Tibia mount: "back over the feet" must be no higher than the Tibia mount's and "rises round him" (neck, head, rump over the back line) about the same. Tibia's west horse carries its head low; so does ours.
- Lower a back by rendering the body on shorter whole legs, never by taking rows out of drawn legs (the one exception is an approved frame that must not be redrawn).
- A body that keeps its height through the walk leaves a reaching leg short of the ground: draw that leg longer so a foot is on the foot line in every frame (`grounded` in `art/studio/fell_pony_c/draw.py`).
- When the rig hides a far leg that the Tibia look shows, draw it by hand as pixels on the exported frame (`HAND`), in the far legs' darker tones, joined under the belly line. Do not push the rig's foot about: it came out at awkward angles.
- Turned for south and north, a far leg is short and falls under the leg count's minimum if every leg is shortened alike: the first columns of the leg band are kept whole (`SN_FAR`) and the near legs give up the length (`SN_LEG`).

### A mount's ends (Jay and the lead, 2026-12-13, on the ridden Fell Pony)

- A lowered head still needs a neck with length, and the muzzle is carried level with the head: a snout tip set well below the head turns the nose into a hooked beak.
- The mane lies along the top of the neck from poll to withers. A mane drawn for an upright neck is never stamped on a neck that lies forward: it stands up as a tuft (west draws its own crest along the neck's top edge).
- The silhouette's last thing behind the rider is tail, not a wall: a rounded croup, and tail hair in the mane's own tone steps from its outer edge inward.
- Hind legs match the forelegs' thickness (about 1.1 times, never 1.3: "the proportions of all the limbs look a little fat"); they get their presence from the hock, the same hoof and feet set a little wider.
- Nothing of the mount may lie along the rider so that it reads as his limb: for south only the mane is cut back from the withers before the turn.
- After the turn, south and north may be touched up by hand (legs with a dark gap between them, the mane along the neck) when a leg or the head does not read; write the fix beside the frame's hand rows.


- **A head, a throat, a neck** (the lead, 2026-12-14, after a slimmer neck still read thick): a neck reads thick when it is a straight wedge as wide as the head where they meet. The underline cuts up two or three pixels behind the jaw (a throat notch), the cheek hangs a row deeper than the muzzle with one darker tone under it, and the underline runs concave into the chest. Tibia's necks measure as thick as ours did and do not read thick, because the head is a separate, bigger shape. On the Fell Pony this is drawn by hand once per view (`THROAT` in `art/studio/fell_pony_c/draw.py`) and carried to every walk frame by where the head lies.
- **One neck thickness in every direction, nearer Tibia's than a pony's** (Jay, 2026-12-14: "its different thickness's at different directions. and its neck is still pretty thick compared to the tibia horse"). Run `python art/workbench/construct.py neck ours:<name> tibia:437 tibia:435` and look at its picture: the mid-neck circle as a share of the body's depth must be the same in all four directions (within about one pixel, 0.06) and near Tibia's west-facing horses (0.66 to 0.73; their east-facing figure carries the face tucked against the neck, so it reads thicker than the neck is). The Fell Pony went from 0.69 to 0.84 by direction to 0.66 to 0.69 with the model's neck at 1.05 of its plain thickness (it had been 1.3).

## A walk built on a Tibia base's walk frames (2026-12-22, the Chime Hart on look 685)
How the eight walk frames of each side view were made from an approved standing frame (`.local/review/rebase/walk/build.py`, local only):
- **Line each walk frame up by the saddle.** The saddle is rigid with the body; 685's moves 0 to 2 px a frame. Work on the lined-up frame, then move the result back: the legs land exactly where Tibia has them.
- **Keep our standing pixels wherever Tibia's lined-up frame has not changed;** take Tibia's walk pixels in our coat only where it has (legs, belly, rump). A pixel our standing frame added outside Tibia's outline goes when the base changes within 2 px of it, or it is left hanging in the air after the leg moves away.
- **Tibia's front swings on its own.** 685's head and chest move fore and aft against the saddle in the stride (east +1 to -3 px, west -2 to +2). Our approved head is moved by that much unchanged, and the neck leans: the move fades to nothing over 6 px toward where the neck joins the back, so no step opens at the withers. The chest bottom moves with the head, because Tibia's leg tops do.
- **The brisket is drawn again for each frame:** one straight slope from the chest's bottom front to the top of that frame's foreleg. Patching the old slope left doubled outlines and notches.
- **The tail follows Tibia's tail,** found as the brightest cluster on the rump, and our approved tail moves by as much as it does. A fixed tail painted on the rump broke apart when the rump turned.
- **A dropped part takes its own edging with it** (Tibia's chest fringe and its dark outline). A dark patch is a speck only if no pixel of it touches coat: a hoof touches its leg.
- **Lining up moves the frame's edge pixels off the 64 px canvas.** Refill the edge strips from Tibia's frame, or a hoof at column 63 is lost.
- **South and north walk frames are the east and west frames turned,** when the base's are (685's are, in all nine frames).
- **Check the legs against the base directly** (below the body, our silhouette against Tibia's, pixel for pixel). The leg counter reads fringes and tails as legs on this base.
- **When our body was redrawn by hand over the base (the Hornwater Steer on 1673, 2026-12-22),** Tibia's body changes are not taken: they would bring its armour back. Each walk frame is our standing body moved by the base's back line (the top edge over the body columns, frame against standing); the head, horns and throat moved as one piece by the base's head bob (never stretched: a horn whose base sits outside the moving part gets squeezed, so the moving part takes in the whole horn); and the legs and tail are the base walk frame's own pixels, shaded as our approved legs are (lit near edge, shadow far edge, far legs darker, dark hooves). The leg zone is the whole width below the belly, or a leg crossing between the fore and hind pair is lost.
- **A second side view of such a body** is the approved front carried pixel for pixel (mirrored), the hump or other body shape of our animal kept, the body coat shaded again with the light still from the top left, and the legs and tail from the base's frame for that direction. The brisket starts at the chest front, not at the nose ring or dewlap tip, and outline is never added outside an approved outline pixel (it doubles).
- **A mount whose legs were drawn by hand away from its base's** (the Horned Grazer: a ram on a rearing horse, 437) cannot take "legs exactly Tibia's" without undoing the approved frame; decide its walk method with the lead before building.
- **Hand-drawn short legs on a mount (the Horned Grazer, 2026-12-22):** posed by whole rows, never turned: at 8 to 9 px a turned leg piece (RotSprite) smears into a blob. Planted, the leg leans by a row shear that puts the hoof on the ground line, stepping back a steady pixel a frame; lifted, the whole leg slides up under the coat by the lift (its length unchanged, the top hidden) and the rows below the knee or hock fold back one pixel, so the fore knee points forward and the hind hock back. Legs are drawn under the body; the head nods whole on the base's head timing, any gap behind it filled from the coat beside it. Planted hooves never move forward between frames (the motion check names it).
