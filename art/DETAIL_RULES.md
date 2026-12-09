# Detail rules: how to make a sprite look refined, not "ok"

Written after Jay's second review (2026-11-15): the sprites "look ok, but their detail isn't refined enough...
the wasp wings look too short, the toad looks like a plushy, the reed snapper looks like a mix between a crab
and a turtle". The checker (`art/pipeline/check_creature.py`) cannot see any of this. These rules can.
Apply them to EVERY creature and outfit after the checker passes and before Jay sees it.
Worked examples: `art/models/toad.py`, `wasp.py`, `snapper.py`, `thornsnap.py`.

## The refinement pass (do all seven, in order)

1. **Name the real thing and list its anatomy.** Write, in the model's docstring under "Detail:", the 5-8
   features a child would draw to show what it is. A wasp: three body sections, a thin waist, long veined wings,
   bent antennae, jaws, six jointed legs, a stinger. If the model is missing one, add it.
   *A sprite reads as "plush" or "toy" when it is the idea of the animal without its anatomy.*
2. **One animal, not two.** A hybrid in the brief ("turtle-crab") becomes ONE believable animal that borrows a
   single trait from the other (the snapper is a snapping turtle that scuttles sideways). Never glue two
   animals' parts together. Record the choice in `QUESTIONS.md` so Jay can overrule it.
3. **Break up every ball.** No body, head or limb may be a single smooth ellipsoid:
   - bodies get 2-4 overlapping lumps (flanks, rump, hump, throat);
   - heads get brow ridges, a jaw or beak, a snout;
   - limbs get two segments with a visible joint, and feet with toes or claws.
4. **Draw the lines a pixel artist would draw.** Use thin dark tubes (a part called "line", "seam", "vein" or
   "strand"; weight 2-3.5, thin 2, radius about 0.006-0.008) for: mouth lines, plate seams on shells, wing veins,
   leaf midribs, hair strands, belt and armour edges. Put the part in the same "soft" group as the surface it
   lies on. One or two per region: a cross of lines on a round shape looks like a scar or a stitched ball.
5. **Add surface marks in three sizes.** Big: blotches or bands (flat ellipsoids, darker). Medium: a stripe,
   saddle or rim (lighter or contrasting). Small: warts, knobs, spots, thorns, rivets (tiny raised shapes,
   lighter than the surface, weight 2.5+). A surface with only grain looks unfinished.
6. **Proportions from the real thing, measured.** Look up the real proportion and state it in a comment:
   wasp wings reach past the middle of the abdomen; a toad is wider than it is tall and its eyes sit on top;
   a turtle's shell is most of its body. Then compare your side view against that sentence.
7. **Edges and rims.** Anything with a rim gets one in a second colour: shell rims, jaw lips, shield rims,
   robe hems, cuffs, wing leading edges. Rims are the cheapest way to make a shape look designed.

## Colour refinement

- **Tone down toy colours.** Saturated mid-tones on a smooth shape read as plastic. Keep the hue, but make the
  ramp run from a dark, slightly cool shadow to a light, slightly warm highlight, and mottle it with grain and blotches.
- **Eyes are small and set in.** An eye is 2-4 pixels under a brow or lid, not a big bright disc. Big round eyes
  with big pupils are a cartoon. (Jay will judge eyes in the game before any more eye changes.)
- **Pale parts are for the signature only** (beak, claws, tusks, teeth, horn knobs): everything else stays mid or dark,
  so the pale parts pop.

## How to check your own work (the checker cannot)

- `python tools/art_review.py <name> 4` and ask of each direction: *could I name this animal from the outline alone?*
- Count the details in the east view: there should be at least five different things to look at
  (for the snapper: plates, knobs, reeds, rim, beak, eye, claws).
- Put it beside its Tibia look-alike (`.local/lookalike/board.py <name>`): ours should have about as many
  distinct shapes and lines inside the outline as theirs, never fewer than half.
- Look for the "ball test": squint; if any part turns into a plain circle or sausage, it needs rule 3.

## Before and after (what each fix was)

| Creature | It looked like | The fix |
|---|---|---|
| Hopper Toad | a plush ball with big toy eyes | flat wide body of five lumps, brow ridges over small slit-pupil eyes, a drawn mouth line, warts and blotches, two-part legs with toes, muted mottled colour |
| Meadow Wasp | a bee with stubby wings | wings 2x longer with a dark leading-edge vein, a thin waist, six tapering abdomen bands, jaws, elbowed antennae, two-part legs |
| Reed Snapper | a turtle with crab pincers glued on | one animal: a snapping turtle with plate seams, three rows of horn knobs, a hooked two-part beak, thick clawed legs, a ridged tail |
| Thornsnap | a decent flytrap, plain leaves | a pale midrib on each leaf, a collar of sepals behind the head, a pale lip on each jaw rim |
| The Unfinished (round 1) | smooth lumps, a blank white dome for a head | an empty helm with one lit eye and a crooked jaw plate, flat-faceted plates with pale rims, iron rivets and cramps at the joins, armature rods, a hanging plate, a timber prop for the uncarved shin, a sinewed arm with knuckles, a dragging walk |
| Glasswing (round 1) | a flat butterfly; then a small grey lump under big wings | an upright body of faceted segments with feather shards, a beaked owl head with lit eyes, talons, a bright leading edge and a sliding glint on every pane, a deeper breathing beat |
| Trap Mimic (round 1) | a pale box on spider legs, the mouth hidden | the lid opened about 66 degrees so the red mouth, both rows of teeth and the tongue face the viewer; glowing knot-hole eyes on the lid; darker wood; from behind it stays a plain chest (the trap) |
| Chain Ghoul (rounds 1-2) | a dark purple mass of round lumps; chains the same value as the body | a slim core under eight pale ribs, a spine of knobs, thin jointed limbs with knuckle joints, a skull with black sockets and the green eyes as its brightest pixels, chains as separate light cold-grey links with a highlight each, a dragging gait |

## Lessons from the money monsters (N6, 2026-12-07; the lead session's two review rounds)

Apply these as a self-check on the first render of every creature, BEFORE anyone else looks at it:

1. **The head carries the attitude.** A big creature with a plain round head reads as a toy, however detailed its body.
   Give the head one strong idea (an empty helm with ONE lit eye, a jaw that does not fit, a beak and lit eyes) and
   shade it with a ramp whose dark end is really dark: a light ramp turns a dome into a white blob.
2. **Show how it is made.** Seams, rivets, cramps, straps, bands, rods and props where pieces meet. Construction
   detail is what a veteran reads as "someone thought about this", and it is the cheapest way past "smooth lumps".
3. **Flat planes catch light; balls don't.** Plates, lames and shards built as boxes and low-facet shapes (6 to 8
   segments) get a lit face and a shadow face. Smooth ellipsoids in a pale ramp render as white balls.
4. **A rim highlight on every plate and pane.** A thin pale tube ("rim" or "edge" part, weight 3.5) along the upper or
   leading edge. Glass also needs one glint pixel that moves through the frames.
5. **Hands and feet are pieces, not tubes.** A hand is a palm, knuckles, fingers and a thumb; a foot has toes or
   talons. Check them in `bench.py grid`, not by eye at 3x.
6. **The lower body is darker and more varied than the top.** A light lower body merges the legs into one mass; a
   darker ramp with grain lets each leg read.
7. **A walk with weight is uneven.** Heavy or broken creatures drag one side (that foot lifts less) and the body dips
   onto it. A hover breathes: the wings open and close, the body bobs a pixel, the trailing bits drift.
8. **Side views under the boss camera (HEIGHT_SHEAR 0.30):** anything that sticks up or out to the far side climbs
   the canvas, and anything wide across the body stretches down the face. Keep tall extras (rods, chisels, shoulder
   plates) pointing backward or low, and check the canvas edge in all four directions.
9. **The far eye in side views** sits on the skyline as a stray dot, and both eyes peek over the head facing north.
   Hide them by facing (read the rig's "Facing" empty, as `art/models/glasswing.py` `_far_side` does).
10. **Shared ramps confuse the workbench.** Two parts with identical ramps (eye and glowing marks, two iron parts)
    are told apart only by the id pass, so `motion`'s "jumps" lines can name the wrong part. Give each part that
    matters its own ramp, or read those lines with care.
11. **Value separates parts, not colour.** A chain, strap or limb the same darkness as the body vanishes at game
    size. Gear meant to read goes two or more tones lighter (or darker) than what it lies on, with its own highlight.
12. **Build gaunt things from a frame, not from lumps.** For a starved or skeletal creature, hide the round body
    shapes and build a slim core with ribs, a spine ridge and joint knobs on thin limbs (`art/models/chain_ghoul.py`).
13. **Chains are separate links.** A tube reads as a hose; a run of small flat ellipsoids, every other one turned a
    quarter, with a light cold-grey ramp, reads as iron. Trailing ends follow a frame late in the walk.
14. **Show the face from where players stand.** A mouth or face that opens upward is hidden by the camera's angle:
    open a jaw or lid far enough that its inside faces the viewer (the Trap Mimic's lid at about 66 degrees).
15. **Eyes are the brightest pixels on a dark creature,** set in a darker socket so they glow, not float.
16. **Long trailing parts count toward the canvas.** A dragging chain or tail behind the body sets the north view's
    height; keep it short enough that every direction clears the canvas edge.
17. **A signature in the body's own value is invisible.** Light chains on a pale hide vanished (the lead: "there is no
    chain"); dark iron with one bright highlight tone reads. Put the signature where every view sees it: the Ghoul's
    collar chain swings out on the near side seen from the side and drapes toward the viewer seen from the front.
18. **A long low body seen end-on becomes a standing column.** Lower `GROUND_STRETCH` (the Ghoul uses 0.40, the Gate
    Hound 0.50) and, facing north, sink the head behind the shoulders; facing south, lift it into the shoulders between
    the planted forelegs, so all four views show the same crawling animal.
19. **Joint muscles read as loose balls on a thin frame.** Shrink them and mark the joint with a small sharp bone point.
20. **Small links need gaps and a hand-set ramp.** Model links that touch each other or a leg render as one dark clump.
    Space them a fixed step apart (the Ghoul: 0.10), turn each flat face to the camera, and give the part a ramp set
    by hand (five near-black tones, then three light ones) so a link's lit top is one crisp light pixel, not a
    mid-grey that reads as more dark leg. Measure it: count the links that have a light pixel in every frame.

## Lessons from the Horn Brute (HL9, 2026-12-07)

21. **Parts that share a ramp make false "lone pixels".** The workbench reads part from colour, so with head, hump and
    body on one ramp the lint reported a dozen "strays" that were only head pixels read as body. Give each big part its
    own ramp (a darker face, a dustier hump top) before cleaning strays; then clean the real ones with one `set` per
    pixel to the colour around it, and run the clean-up twice (filling one pixel can leave its neighbour alone).
22. **Clean strays last.** Touch-ups are stored per pixel; any later change to size, ramps or pose makes them stale.
    Undo them all (`bench.py undo`, repeated) before re-rendering a changed model, and redo the clean-up on the final one.

## The camera tool and the sprite studio (2026-12-08)

23. **Hand detail goes in the sprite studio** (`art/workbench/studio.py`): `shade` lays a ramp in clean steps over one part, `outline` closes one dark line round a part or the whole figure, and `lock` keeps approved pixels. When a note from Jay is vague, his circled note on the marking page gives the frame, the part and the exact pixels.
