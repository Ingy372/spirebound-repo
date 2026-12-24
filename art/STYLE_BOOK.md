# The style book

Every art session reads this first (art/workbench/README.md, docs/superpowers/specs/2026-12-06-pixel-workbench-design.md
section 10). Each entry is one choice Jay approved: the rule it teaches, his words, the before and after pictures in
`art/stylebook/<entry>/` (our art only), and the workbench operations that made it (`entry.json`). An entry marked as
an approved piece can be placed on another figure with `python art/workbench/bench.py book use <entry> <name>`.
Only what Jay approved goes here; the pipeline never invents and stamps a piece by itself. When a lesson becomes
automatic (moved into the model, the pixel cleanup or the lint), its entry says where it went.

Entries: `vanguard_head` (2026-12-07), the Vanguard's head built the way Tibia builds a face, and `class_heads` (2026-12-08), the same face on every other class look. `vanguard_addons` (2026-12-08) is the first approved pair of the redesigned class addons; `class_addons_body` (2026-12-08) is addon 1 of the other three classes, and the Mystic's owl kept as her addon 2. They are at the end of this file, the first with the exact pattern; rules H1 to H10 above it are now approved rules. The older sections in between (F, G) are kept as history: where they disagree with H1 to H10 or the approved pattern, the pattern wins.

## Pending Jay's choice (draft rules, not yet approved)

Drafted 2026-12-07 from drawing three face choices for each of the four class outfits by hand (question Q139; the
operations are in `art/stylebook/pending/<class>_<S|E>_<A|B|C>.json`, the sheets in `art/stylebook/pending/sheets/`
and `ART_FOR_JAY/faces/`). Nothing below is a rule until Jay picks; then the chosen face becomes the first entry
above and the rules that match his pick move up with his words.

What the grids showed (facts, all four classes share one head):
- Facing south the face is rows 39 to 42 (four rows, nine pixels wide, x 30 to 38) with forehead skin above it on
  rows 37 and 38. The eyes were at x 31 and x 35: the left one touching the outline (no skin beside it), the right
  one beside three columns of the darkest skin tone, which is nearly as dark as the eye. So neither read as an eye.
- Facing east the face is a strip three to five pixels wide (x 35 to 39, rows 33 to 41). Its two front columns,
  where the features are, were the darkest skin tone; the far eye sat on the top row under the outline.
- Ranger, south: skin tones 5 to 7 on rows 36 and 37 ABOVE the blond fringe (rows 38 and 39), and blond is as light
  as skin, so four rows read as bare forehead. East: a light skin stripe behind the hair.
- Mystic, south: the leaf band's dark under-row covers the left half of the brow row, and an outline pixel sits in
  the face beside the left eye.

Draft rules:
- F1. An eye needs skin on both sides. Never put an eye against the outline or against skin within two tones of it.
- F2. Eyes sit symmetrically about the middle of the face (south: x 32 and 36 on a face from 30 to 38), on the
  second row of a four-row face.
- F3. One light side and one shadow side, but the shadow side stops at skin tone 1 or 2; tone 0 is for the jaw
  line only. The eye colour must stay at least three tones darker than the skin next to it.
- F4. No bare skin above the eyes for more than one row. The rows above belong to hair, a fringe, a hood's shadow
  or a band, in a colour that differs clearly from skin (blond next to skin needs its darker tones on the lower row).
- F5. Facing east, light the front of the face, shade the back by the hair, and show one eye near the front on the
  upper half with skin in front of it. Two stacked eyes read as dots, not a face.
- F6. Two-pixel-tall eyes survive at game size; a one-pixel eye and a mouth hint only show zoomed in. Choose by
  where players will look (game size first).
- F7. A hand edit to a face never touches the outline or anything below the chin, and uses only the sprite's own
  ramp colours (all 24 pending files: no new lint faults, silhouette identical).
- F8. One head, one face: the four classes share the head's geometry, so the chosen face is drawn once per
  direction and placed on each class, with only the framing (fringe, hood, band) changing per class.

## Pending lesson: eyes are one dark dot each, as Tibia does (Jay, 2026-12-07; drawn on all four class outfits, waiting for Jay's look)

Jay, on the four class outfits as they are in the game: "the face is MUCH closer. i think the eyes are the only thing
still remaining. on a tibia character, it looks like they use 1 black dot to represent the eyes. please replicate
that exactly for our art work."

What Tibia's knight, hunter, mage and druid do (measured on the local references, all four directions and all nine
frames; we copy the convention, never a pixel):
- Facing south: each eye is ONE pixel. Both on the same row, with three skin pixels between them (two on the
  mage's narrow face), on the middle row of the face, plain skin above and below: no brow line, no white, no second
  pixel. The eye on the shadow side sits right against the dark hair edge.
- The dot's colour is their outline colour, a near-black (#020101 to #0a0604), not pure black; the shadow-side
  eye is sometimes a hair lighter (#191715 to #292624).
- Facing east: both eyes show, as two single dots in ONE column, three skin rows apart (two on the mage), one pixel
  in from the front of the face. The upper (far) eye touches the dark hair above it.
- Facing west and north: no eye at all (their west view shows the back of the head).
- Walking: the dots keep the same place in the head in every frame, so they ride the bob. One frame of the eight
  (the fourth) draws both eyes closed, as a darker skin tone: a blink.

How ours is drawn (all four classes, `art/touchups/<class>.json`, one edit per frame anchored to the eye; the lead
looked at the Vanguard first and said to keep our own darkest tone, not a near-black; pictures:
`art/stylebook/pending/sheets/all_four_eyes.png` and `<class>_eyes.png`):
- E1. One pixel per eye in the outline tone (#1e1411, the darkest colour the sprite has; same relation as Tibia's
  eye = outline). Every other eye or brow pixel goes back to the skin tone of its neighbours. Nothing else changes.
- E2. South: the dots sit on one row, 11 rows under the top of the figure, 4 and 8 pixels in from the hair's left
  edge (three skin pixels between), in every frame, so they do not jitter with the render.
- E3. East: two dots in one column, 3 pixels in front of the hair's edge, 4 and 8 rows under the hair's top.
- E4. West: our west view shows a sliver of face, so it keeps its one dot (the rendered eye), brow pixel removed.
  North is untouched.
- E5. The dots follow the head, not the rendered eye: the four classes share one head, so the places are the same
  on each (south 31 and 35 on row 40 of the standing frame, east column 38 on rows 34 and 38), moved in each walk
  frame by the hair's edge (the Ranger's head does not bob, so its dots do not move at all).
- E6. Under a hood, hat or leaf band the shadow-side dot sat on skin almost as dark as itself. There, and only
  there, the skin pixel beside and the one under the dot are lifted to tone 3 (south) or 2 (east), nothing more
  (Ranger, Arcanist, Mystic; the Vanguard was approved without it).
- E7. A frame whose west view shows no eye gets none (Mystic and Arcanist, some walk frames); a brow pixel with no
  skin beside it joins the outline it touches instead of becoming a lone skin pixel.
- E8. After the touch-ups, `python tools/make_creature_sheets.py` packs them for the game.
- Not done: the male and female variants and the addons (separate sprites), and Tibia's blink frame.

## Lead's choice, pending Jay's word: the face around the dots (2026-12-07, round 3, stored on all four classes)

Jay zoomed in on the one-dot eyes above: the dots match Tibia's, "but it looks odd and kinda awkward now", and he
handed the choice to the lead ("im not an art guy. you do what you think will be best and if we cant dial it in,
ill try"). The lead's reading: Tibia's dots sit in a broad, evenly lit patch of skin; ours sat on the hairline and
in deep shadow among other dark pixels, so they read as holes. Of three drafts on the Vanguard (A even light, B
forehead opened, C softer) the lead picked C with two tweaks, looked at all four, asked for a rounded jaw, and
said to store it. It replaces the round-one edits above (their rules E1 to E4 on where the dots sit still hold;
the dot colour and the skin around them are now as below). Touch-ups: `art/touchups/<class>.json`; picture:
`art/stylebook/pending/sheets/all_four_faces_round3.png`.

- G1. Eyes live in an evenly lit patch of skin with skin on every side: the whole face is one light skin tone
  (tone 4), each dot has skin above, below, between (three pixels) and outside it, and no other dark pixel stays in
  the face (no brow, no second eye pixel, no nose highlight).
- G2. Dots are one step lighter than the outline (#382215, the Vanguard's second hair tone, the same on every
  class), so they sit in the face instead of merging with the outline.
- G3. Shape comes from four small things only: a one-pixel shadow row (tone 3) wherever hair, hood, hat or band
  sits directly above skin; a one-pixel chin line (tone 2); one mid pixel (tone 3) under each dot for the cheek; a
  lighter edge (tones 6 and 5) on the lit side of the dot row, and tone 3 on the far edge.
- G4. Facing east: one dot with skin in front of, above and under it; brow and nose one tone lighter; the back
  column by the hair tone 3, the two rows under the ear darker (tones 2 and 3), a tone 2 jaw row.
- G5. Hair, hood, hat and band keep their shapes. They give way by one pixel only where a dot would otherwise have
  no skin above it: the Vanguard's hairline (four pixels), the Ranger's lowest fringe row (four), the Mystic's
  dark under-row of the leaf band (five, plus the outline pixel inside its face).
- G6. The recipe is worked out in each frame from the face's own cells, so it follows the head through the walk.
- G7. A face is never a rectangle: the lowest row of the face gives up one pixel each side to the outline, and the
  row above it ends in the chin tone on both sides, so the jaw is round.
- Stored with: #382215 added to the Ranger, Arcanist and Mystic as an eye colour (`palette add --part eye`; on the
  Vanguard it is the hair's second tone, so the workbench counts each dot as a lone hair pixel, named in the note);
  one edit per frame anchored to the eye; west views keep one dot in the same colour; north untouched. Checked:
  outlines identical, no stale edit, no new lint fault on the other three.

## The head is built first, the way Tibia builds it (Jay, 2026-12-07; study by the lead; APPROVED by Jay on the Vanguard the same day, entry `vanguard_head`)

Jay, on the round-3 faces: "no its still not there. it still looks off. i think we should attempt to build the face
first and construct it EXACTLY the way tibia does. examine 5-6 outfits and look at the face to create a set of rules.
hopefully the face will be the exact same through the sample outfits, but even if its not its fine. then we will build
the outfit around the face."

**The study.** Nine Tibia outfits (citizen, hunter, mage, knight, noble, warrior; female citizen, hunter, knight),
standing, facing south and east, read pixel by pixel from the client files on Jay's PC (`.local/review/face_study/`,
local only, never committed). The face is very nearly the same drawing on all nine (the mage's is a smaller version
under a hat). We copy the construction, never a pixel, and paint it in our own colours.

**Why ours looked off (Vanguard, standing, south):** our face is a flat band 9 pixels wide across the whole head with
one skin tone, bare at both sides, and a 3-pixel chin stuck under it; our hair cap is 8 rows over a 12-wide head.
Tibia's face is a small bright shield 5 to 6 pixels wide inside a 9 to 10 wide head, framed by hair on both sides,
lit down the middle, tapering to the chin. The eye dots were never the problem; the face around them was.

**Facing south (the nine agree):**
- H1. Tibia's head is 11 rows tall and 9 to 10 pixels wide: 6 rows of hair, then 5 rows of face. Ours keeps the
  5-row face exactly but our figure is bigger, so the hair cap keeps its height (about 8 rows; the head is never
  shrunk, lead 2026-12-07 after the first draft). Hair is more than half
  of the head.
- H2. The face is a shield, by row from the top: 4 skin pixels, 5 to 6, the eye row (eye, 3 skin, eye), 5, then a
  3-pixel chin. Under the chin a 3-pixel dark line, darker than the outline's neighbours, separates head and chest.
- H3. Hair comes down BOTH sides of the face to the eye row (2 to 3 hair pixels on the light side, 1 to 2 dark hair
  pixels on the shadow side). Skin never touches the outline on the top three face rows.
- H4. The eyes are one outline-dark pixel each, on the third face row, exactly 3 skin pixels apart (2 under a wide
  hat). The eye on the lean side sits against the dark hair or the dark cheek edge; the other may have 1 or 2 cheek
  pixels beside it (an ear or cheek, two tones down).
- H5. Light: ONE column of the lightest skin tone runs down the middle of the face from the second row to the
  fourth (the nose and brow ridge). The pixels beside it are one tone down, the face's edge two or three tones down.
  Between the eyes the three pixels read mid, light, mid. Four to five skin tones in all, no speckle.
- H6. The face slides with the lean of the body: each of the last two rows starts one pixel further right than the
  row above (chin centre one to two pixels right of the forehead centre). The head is upright otherwise.
- H7. No mouth, no nose pixel, no brow line, no eye white.

**Facing east:**
- H8. The face is a strip at the front of the head, 2 pixels wide at the top, 4 to 5 at the nose row in the middle,
  2 at the chin, 7 to 8 rows tall; the hair takes the back 6 to 7 columns and wraps one pixel under the far eye row.
- H9. Both eyes show as single dark dots in ONE column, 4 rows apart (rows 2 and 6 of the strip), with one skin
  pixel behind them and one or two in front. The front edge of the face is a dark outline column.
- H10. The lightest tone sits in the middle rows between the eyes (two to three pixels, the nose), darker toward the
  hair.

**West and north:** west is the east head mirrored only when a face shows; Tibia's west and north show hair only.
Ours keep what the model shows, with the same hair cap rules.

**Walking:** the whole head moves as one piece with the bob; nothing inside it changes from frame to frame.

**The whole figure:** Tibia's figure leans (head up and to the left of the feet), and so does ours: the lead first
wrote that ours stands straight, which was wrong (checked on the 6x figure, 2026-12-07). Nothing to change there.

**How it is applied:** the head (hair cap, face, chin line, both views) is drawn by hand as ONE piece with the
workbench in our own palette, first on the Vanguard only, standing and all walk frames. The lead looks at it beside
the current head before anything goes to Jay or to the other three classes. This replaces rule F7 for the head: the
head's own outline may change (it gets narrower); nothing below the chin line does. Hoods, hats and leaf bands are
drawn over the same head afterwards.

## vanguard_head (2026-12-07, vanguard)

- Rule: The head is built first, the way Tibia builds a face (rules H1 to H10): a small lit shield of skin framed by hair on both sides, one dark dot per eye on the third face row, a round hair cap of clear locks; the outfit is built around it.
- Jay: "yes!! that is it. we finally got the tibia face down. everything is approved and looking great."
- Pictures: `art/stylebook/vanguard_head/` (before and after, 6x and game size: S_0, E_0)
- A lesson, not a piece

**The approved pattern (stored on the Vanguard, all four directions, standing and the eight walk frames).** Codes as
the workbench prints them: `h` hair and `s` skin with the tone number (0 = darkest), `##` outline, `bb` whatever the
body has there, `..` empty. Every other class's head is this construction in its own hair, hood or hat colours.

Facing south (standing frame, x 27 to 41, rows 30 to 43):

```
 30| .. .. .. .. .. h0 h0 h0 h0 h0 .. .. .. .. ..
 31| .. .. .. h0 h6 h7 h6 h2 h4 h4 h2 h0 .. .. ..
 32| .. .. h0 h7 h7 h6 h6 h2 h4 h4 h2 h1 h0 .. ..
 33| .. h0 h6 h7 h1 h6 h6 h4 h2 h4 h2 h1 h1 ## ..
 34| .. h0 h6 h6 h6 h1 h6 h4 h2 h4 h4 h1 h1 ## bb
 35| bb h0 h4 h6 h6 h6 h1 h4 h4 h2 h2 h1 h1 ## bb
 36| bb h0 h4 h4 h6 h6 h4 h1 h4 h2 h1 h1 h0 ## ##
 37| bb bb h0 h6 h4 h4 h2 h4 h2 h2 h4 h1 ## ## bb
 38| bb bb h0 h4 h2 s5 s6 s6 s5 h2 h4 h0 ## bb bb
 39| bb bb h0 h2 s3 s5 s6 s5 s5 s3 h2 h0 ## bb bb
 40| bb bb bb h0 h6 ## s5 s6 s5 ## s5 s3 ## bb bb
 41| bb bb bb bb ## s3 s5 s6 s5 s5 s3 ## bb bb bb
 42| bb bb bb bb bb ## ## s5 s5 s5 ## ## bb bb ##
 43| ## bb bb bb bb bb ## ## ## ## ## bb bb bb ##
```

- P1. **The face** is rows 38 to 42: 4 skin pixels, then 6, then the eye row, then 6, then a 3-pixel chin. The eyes
  are the two `##` on the third row, three skin pixels apart. Mid skin is tone 5, the ridge down the middle is tone 6
  (ONE tone lighter, so it only shows zoomed in; a two-tone jump reads as a bright stripe for a nose), the face's
  edges are tone 3. No mouth, nose, brow or eye white.
- P2. **Both eye dots must read as dots.** The left dot has a light hair pixel (tone 6) beside it and one shadow-skin
  pixel (tone 3) under it; with dark hair beside it or the outline under it, it sinks into a dark hook. The right
  dot has two cheek pixels (tones 5 and 3) beside it.
- P3. **The hair cap** is seven rows of hair under one row of outline, round, widest just above the face (13 pixels
  with its outline on rows 33 to 36), and it overhangs the face by one pixel on each side. The head is never shrunk
  to Tibia's size: the cap scales with our figure, the face does not.
- P4. **Hair is locks, not a gradient:** lightest at the top left (tones 6 and 7), tone 4 in the middle, 2 and 1 on
  the right, with single darker pixels stepping down diagonally as the gaps between locks, and a fringe one tone
  darker (tone 2) on the row that meets the forehead.
- P5. **The chin line** is the dark row under the chin (row 43); the face slides one pixel right on each of its last
  two rows (rule H6).

Facing east (standing frame, x 28 to 40, rows 30 to 42):

```
 30| .. .. h0 h0 h0 ## bb bb bb bb bb bb bb
 31| .. h0 h4 h6 h4 h4 ## bb bb bb bb bb bb
 32| h0 h4 h6 h6 h6 h4 h2 ## ## ## bb bb bb
 33| h0 h6 h6 h1 h6 h4 h4 h2 h1 ## ## bb bb
 34| h0 h6 h6 h6 h1 h4 h4 h2 s3 h1 ## bb ##
 35| h0 h6 h6 h6 h4 h1 h2 s4 s5 ## ## ## ##
 36| h0 h6 h1 h6 h4 h4 h2 s5 s6 s5 s4 ## ##
 37| h0 h4 h6 h1 h4 h4 h2 s5 s5 s6 s6 s4 ##
 38| h0 h4 h6 h6 h1 h4 h2 s5 s5 s4 s5 s4 ##
 39| h0 h4 h4 h6 h4 h2 h4 h2 s3 ## s5 s4 ##
 40| .. h0 h2 h4 h4 h2 h2 h2 h1 s5 s3 ## ##
 41| .. .. h0 h2 h2 h1 h1 h0 s3 s3 ## ## bb
 42| .. .. .. ## ## ## ## ## ## ## ## bb bb
```

- P6. The face is the strip at the front: both eyes are single dots in one column (x 37, rows 35 and 39), dark
  hair sits directly above the upper dot, the lightest skin (tone 6) is in the two rows between them, and the front
  outline runs unbroken from the brow to the chin. The hair takes the back seven columns, with the same locks.
- P7. **North** is the south cap from behind (same top row, same width, same locks, running down to the collar).
  **West** shows hair with only the little of the face the model shows; it is not a mirrored east.
- P8. **Walking:** the head is one piece. In each walk frame it is the standing head moved by whole pixels with the
  bob (the offsets are measured from the old head in that frame); nothing inside it changes.
- P9. **Stored as touch-ups** (`art/touchups/vanguard.json`, edits 55 to 90, one per frame, anchored to the hair), on
  top of the model's render; nothing below the chin line was changed except where the wider cap covers the collar.
  The top left corner pixel of the cap is light on the figure's edge on purpose (the lint calls it a gap).

## class_heads (2026-12-08: ranger, ranger_f, arcanist, arcanist_m, mystic, mystic_m, vanguard_f)

- Kind: lesson (not a placeable piece: each look's head is its own hand-made piece)
- Rule: every class look carries the approved Vanguard face (pattern P1, P2, P5, P6), and its own hair, hood, band or beard is drawn round that face; headgear frames the face, it never hides it.
- Jay (2026-12-08, on the sheets of all four classes with their second looks): "everything in approval is approved except for the outfit addons for the 4 vocational classes."
- Pictures: `art/stylebook/class_heads/` (before on top, after below, facing south and east for each look, 6x and game size)
- Stored as touch-ups, one edit per frame, facing south and east (the female Vanguard in all four directions):
  `ranger` 55 to 72 and `ranger_f` 1 to 18 (anchored to the hood), `arcanist` 51 to 68, `arcanist_m` 1 to 18,
  `mystic` 43 to 60, `mystic_m` 1 to 18, `vanguard_f` 1 to 36 (anchored to the hair).

What is the same on every look (south): the face is five rows, 4 skin pixels, 6, the eye row, 6, a 3-pixel chin; eyes
are two outline dots three skin pixels apart; mid skin tone 5, the ridge tone 6, the edges tone 3; a dark chin line.
East: the face is the front strip, both eye dots in one column four rows apart, lightest skin between them.

What each look does round it (rules C1 to C8):

- C1. **A hood frames the face (Ranger).** The hood comes down both sides of the face as two columns (dark outside,
  one tone lighter inside), and a fringe of hair one row deep shows under the rim, so the brow is hair, not shadow.
  The hood's outer outline is not changed. Female Ranger: the same, fringe in her red, her braids kept.
- C2. **Dark hair cannot set off the left eye dot (Arcanist).** Where the hair is too dark for P2's light pixel beside
  the left dot, a cheek pixel (skin tone 3) goes there instead, and the dot still has skin under it.
- C3. **A band or wreath moves up, the face does not shrink (Mystic).** The leaf band was one row too low for a
  five-row face; the band moved up one row. Headgear gives way to the face, never the other way round.
- C4. **A beard is drawn over the last face rows (male Arcanist and Mystic):** a moustache row under the eye row and
  the beard over the chin rows, in the hair's own tones; the eye row and the row above it stay as in P1.
- C5. **Second looks keep what makes them theirs:** the female Vanguard has the approved cap in her auburn with one
  side lock by the right cheek and her braid behind; nothing else of a look's hair or headgear is redesigned.
- C6. **Old skin left above a narrower face** is recoloured to the hair or hood beside it, never left as a pale patch.
- C7. **Facing west and north** are untouched on the Ranger, Arcanist and Mystic (hood and hair views); the female
  Vanguard's are the narrowed cap from behind, with her outline closed by hand where the narrower cap opened it.
- C8. **Walking:** as P8, the head is one piece moved by whole pixels with each frame's bob.

Not yet matched to these heads: the eight looks' addon overlays, which were cut for the old heads (new addons are
being designed, brief `docs/superpowers/specs/2026-12-08-class-addons-redesign.md`).

## vanguard_addons (2026-12-08: vanguard, vanguard_f)

- Kind: lesson, and the worked example for every class's addons (the pieces themselves belong to the Vanguard)
- Rule: an addon is a visible step up in rank in the class's own style. Addon 1 is worn on the body and changes the
  outline from every side; addon 2 is the crown of the look. No pets, props or floating things.
- Jay (2026-12-08, withdrawing the first addons of all four classes): "the addons looks kinda dumb or silly. it should
  be a nice a style upgrade that people chase after or are excited about."
- Jay (2026-12-08, on the Vanguard's new pair): "Love it."
- Pictures: `art/stylebook/vanguard_addons/` (the withdrawn pair on top, the approved pair below; rows are base,
  addon 1, addon 2, both; 4x and game size)
- Where it lives: addon 1 is `art/models/vanguard_a1.py` (and `vanguard_f_a1.py`), addon 2 is the hand-drawn patterns
  in `art/addons/vanguard_helm/` with its settings in `art/addons/addons.json`; `art/pipeline/addon_overlay.py`
  builds both overlays. Rules A10 to A13 in `art/OUTFIT_RULES.md`.

What made the pair work:

- V1. **The Commander's Cape (addon 1):** class blue, nine hanging folds with a dark crease between each, flaring
  wider than the shoulders and ending at the calves; a gold border all round; a thick pale fur collar over both
  shoulders with drawn tufts; a gold chain across the chest between two clasps; gold bosses on the pauldrons; a gold
  three-spire mark on the back. Fur and gold embroidery are the richer materials the base does not have.
- V2. **The Plumed Great Helm (addon 2):** a closed steel helm covering the whole head, with a gold crown band, a gold
  cross on the face, dark eye slits, a gold chin rim, and a tall white plume with a blue underside that sways a pixel
  behind the walk. Drawn by hand: the rendered version read as a bird's head.
- V3. **Each reads alone and together:** the cape frames the body and leaves the head alone; the helm changes only the
  head. Together the fur collar sits under the helm's chin rim.
- V4. **The second look wears the same pair;** her braid shows below the helm, her ponytail is hidden by the cape from
  behind.
- V5. **Known limits Jay accepted with the pair:** the cape stops at the calves (the canvas cuts anything longer), the
  pauldron bosses are plain gold at game size, and the west helm is the east one mirrored.

## class_addons_body (2026-12-08: ranger, ranger_f, arcanist, arcanist_m, mystic, mystic_m)

- Kind: lesson (the pieces themselves belong to their classes)
- Rule: Jay judges each piece on its own. The body pieces passed; every new headpiece that was stacked on the head
  was turned down (rule A14 in `art/OUTFIT_RULES.md`), and a piece Jay likes stays even where the brief ruled its
  kind out.
- Jay (2026-12-08, piece by piece): "i like the gold trim and cloak on the ranger but nothing else, i like the cloak
  on the arcanist but nothing else, and the cloak on the mystic and the owl."
- Jay (2026-12-08, on the headpieces): "the hat addon for the ranger is to much headwear. it looks weird. also the
  crown and head piece for the mystic look kinda weird, im not a fan of them."
- Pictures: `art/stylebook/class_addons/<class>_addon1_before_after_4x.png` and `_1x.png` (rows: base, the withdrawn
  addon 1, the approved addon 1; both looks, facing south, east, north, west)
- Where it lives: `art/models/<look>_a1.py` for the six looks, cut against the base's raw render with the head kept
  (`keep_head` in `art/addons/addons.json`); `art/pipeline/addon_overlay.py` builds the overlays.

What Jay approved:

- B1. **The Greenwarden's Cloak (Ranger, addon 1):** a long pine cloak in nine hanging folds with a leaf-point hem and
  a gilt tip on every point, a pine shoulder cape with a gilt edge and a gilt leaf drop at each scallop, a large gilt
  leaf clasp at the throat, and gilt bands on the quiver. The gold trim is what he named first.
- B2. **The Magister's Mantle (Arcanist, addon 1):** a wine-black yoke over the shoulders with low gilt-tipped
  shoulder points and gilt edges, a gold chain with an ember pendant on the chest, and a two-tailed train behind with
  a pale sigil.
- B3. **The Moonkeeper's Stole (Mystic, addon 1):** a jade collar raised over the shoulder leaves with a gilt edge and
  pearl drops, a jade back panel with gilt bars ending in a point, and two jade bands down the front.
- B4. **The Mystic keeps her Owl Companion as addon 2.** This is the one exception to "no pets": Jay asked for it by
  name. Her other first-round piece (the antler crown) is gone. The owl's stored overlay is kept as it was approved in
  November (`"frozen"` in `addons.json`): its render is older than today's walk, so it is never rebuilt from it.
- B5. **The Hawk Cowl (Ranger, addon 2)**, Jay, 2026-12-22: "chimney and hawk cowl are approved". The hood stays up
  and becomes a hawk's head: a pale beak plate with a gilt cere to a dark point over the brow, a gilt eye under a dark
  brow ridge each side, raised crest feathers on the hood and a collar of brown feathers with pale tips. Drawn by hand
  (`art/addons/ranger_hawk/`); nothing stands above the hood (rule A14). It took the Huntsman's Horn's place in the
  game the same day, walking and riding, both looks.
- B6. **Addon 2 for the Arcanist: sketch A, the Ember Gauntlets** (Jay, 2026-12-22: "A for the arcanist.", on the
  approvals page's second round of three sketches worn off the head). The Magister's Sash was sent back ("needs more
  detail") and its drawings are set aside. The gauntlets are being finished (`art/addons/arcanist_gauntlets/`); until
  Jay approves the finished piece, the Floating Grimoire stays in the game.
  Jay on the standing south and east, 2026-12-22: "the fire on the side view is at a forward slant. it should be up
  and down in the hand. other than that i love it". Approved direction: blackened steel plates, ember-red seams with
  a warm core, a thin gilt cuff rim, and the tall hand flame (red rim to a small white-hot core) standing straight up
  and down from the hand in every view; the hand is held clear of the body so the flame is, never a leaning flame.
  **Approved and installed as addon 2**, Jay on the four standing views, 2026-12-22: "gauntlets are good, install
  them". The Floating Grimoire is retired. South and east are hand-drawn; in the walk the flame follows the casting
  hand and flickers through eight frames, and the swinging arm is plated by rule along the arm (fist, plate, glowing
  seam, plate, gilt rim). Riding, the flame is drawn upright again in every view, never turned with the figure.

## chime_hart_east (2026-12-20, the Chime Hart, a mount built on a Tibia base)

- Kind: approved frame (east, standing) and the standard of finish for mounts built on a base
- Rule: a mount is a new animal built on a Tibia mount's east standing frame, never a recolour. Every new part is
  finished to the standard of the base's own untouched pixels beside it, and this frame is what "finished" means:
  later mounts are laid beside it at 6x and at 1x before the lead looks.
- Jay (2026-12-20, round 3): "love it all execpt the chest. why does it have a spikey chest?"
- Jay (2026-12-20, round 4, the chest redrawn): "Yes, approved"
- Pictures: local only (`.local/review/rebase/hart_v4.png`, the base beside ours). The frame holds Tibia pixels, so
  neither it nor its picture is in the repo until Jay decides how these mounts ship.
- Where it lives: `.local/review/rebase/hart4_new.npy`, built by `.local/review/rebase/kit/hart4.py` with the hand
  work in `hart4_hand.py`. Frozen: no pixel changes without Jay's word, the throat patch included.

What Jay approved:

- H1. **Tones come from the base.** New hide, cream and antler pixels use only tones the base's own body already
  uses, in the same number of steps, so new cannot be told from old at 6x.
- H2. **The outline is the base's own near-black, unbroken all round,** including where new parts meet old.
- H3. **Fur edges are one gentle curve.** The bib meets the hide in a single curve blended by one column of a mid
  cream, with two one-pixel soft tufts; no saw-tooth, no tufts poking past the silhouette. The chest is no wider
  than the animal's real one.
- H4. **Antlers are one clear beam each,** three pixels thick with light, mid and shade, and three or four tines of
  different lengths with at least two pixels between them; the far antler is darker, steeper and has fewer tines.
- H5. **Form is shaded, not flat:** a light band down the crest of the neck, a shadow under the jaw, the
  shoulder-blade edge as one darker curve with a lit rim, one of the base's pale ring markings carried onto the
  shoulder.
- H6. **Tack worth owning:** a blue ribbon with a gold bell at the throat, bells on a one-pixel thread under the
  antlers, studded gold trim on both edges of the saddle cloth.
- H7. **Still open:** the walk, the other three directions, the rider on the mount stage, and how a sprite that
  keeps Tibia pixels can ship.

## Tibia's rules for every view (Jay, 2026-12-21, on the Chime Hart's four directions)

Jay: "unless we are creating some TOTALLY unique like a ufo or something that does not pre-exist in tibia, tibias art rules are what we follow."

- V1. Anything with a Tibia counterpart is drawn the way Tibia draws that view. Jay judges each view against the Tibia frame directly above it.
- V2. Before drawing a view, read the base's frame for it feature by feature and write the answers down: how many eyes show, where the head points, where each antler or horn sits and which way its tines go, where the tack lies, how smooth the outline is. Ours does the same.
- V3. Body outline, back and belly lines, all four leg positions and the pose are the base's own frame for that direction, pixel-close, with no stretching. Lay ours over the base (body only) and report the count of pixels that differ.
- V4. Where the base builds its south frame as its east frame turned about the diagonal and its north as its west turned (check it per base), ours is built the same way from our approved east and west frames. A hand-drawn head for south or north was sent back five times on the Chime Hart.
- V5. Never carry over a feature of the base that our animal lacks (a fluffy chest fringe on a short-coated deer). The outline there becomes our animal's own clean line, inside the base's outline, never outside it.
- V6. Outlines of head, neck and shoulder are smooth continuous curves, like the approved east frame's: no steps, notches, hollow corners, lumps or saw-tooth fur.

## hornwater_steer_east (2026-12-21, the Hornwater Steer, a mount built on a Tibia base)

- Kind: approved frame (east, standing), finished to the standard of `chime_hart_east`
- Jay (2026-12-20, earlier rounds): "the horns are drawn wrong and theres some extra fluff coming off its tail";
  "the ox is the furthest off. his horns are drawn facing the camera instead of like the tibia bull and having the
  horns coming out of the head the right way"
- Jay (2026-12-21, round 7): "the steer and the icons look good, approved"
- Pictures: local only (`.local/review/rebase/steer_v7.png`, the base beside ours). The frame holds Tibia pixels, so
  neither it nor its picture is in the repo until Jay decides how these mounts ship.
- Where it lives: `.local/review/rebase/steer7_new.npy`, built by `.local/review/rebase/kit/steer7.py` with the hand
  work in `steer7_hand.py`. Frozen: no pixel changes without Jay's word.

What Jay approved:

- S1. **Horns grow out of the head the way the base animal's do,** seen from the side, thick at the root and
  tapering; the far horn joins the head behind the forelock in darker bone. Never drawn facing the camera.
- S2. **A face that reads at game size:** lighter than the coat round it, a dark eye with one bright catch under a
  heavy brow, the muzzle as its own pale block with nose leather, nostril and mouth line, and a dark jaw line that
  parts the head from the neck.
- S3. **Tack goes round the animal.** The collar comes over the top of the neck, behind the jaw and under the
  throat, with the dewlap hanging in front of it; a band is never a flat shape laid on the side.
- S4. **The back line is the animal's own:** a high rounded hump, a level stretch, a rounded rump.
- S5. **A shaggy coat is masses first, locks second.** Light and shadow masses give the form (lit hump and hip, a
  hollow behind the shoulder, dark belly); locks are drawn on top and follow the form, swept back over the hump and
  hanging at the belly, ending in soft clumps of different lengths. No saw-tooth, no stray tufts on the tail.
- S6. **Legs are finished too:** a lit side and a shadow side, far legs darker, dark hooves with one lit pixel.
- S7. **Still open:** the same as H7.

## horned_grazer_east (2026-12-21, the Horned Grazer, a stocky ram built on a Tibia base)

- Kind: approved frame (east, standing) and approved rider seat, finished to the standard of `chime_hart_east`
- Jay (2026-12-20, earlier rounds): "the sheep looks ok, its way to big and the back half of it is broken. i think for a
  goat/ram it should be smaller to match the real size of it."; "the sitting view on the ram also looks a little funny."
- Jay (2026-12-21, round 4): "is the rider sitting to low on the ram vs the horse?"
- Jay (2026-12-21, round 5): "Yes, approved"
- Pictures: local only (`.local/review/rebase/grazer_v5.png`, the base beside ours; `grazer_v5_rider.png`, two riders
  on it beside the ridden base). Not in the repo until Jay decides how these mounts ship.
- Where it lives: `.local/review/rebase/grazer5_new.npy`, built by `.local/review/rebase/kit/grazer5.py` with the hand
  work in `grazer5_hand.py`; the rider picture by `kit/ride.py`, which uses the mount stage's placement. Frozen: no
  pixel changes without Jay's word.

What Jay approved:

- G1. **The back line at the seat is matched to the base's by measurement.** The client draws the rider at a fixed
  place, so a mount whose back stands higher than its base's swallows him. Measure the mount's top edge under the
  rider's coat in pixels above the ground, beside the base ridden the same way, and bring it within a pixel or so
  (horse 5 px of clearance, ram 4). Take the height out of the top of the body, never the legs.
- G2. **An animal is its real size.** The ram is about four fifths of the horse's height and shorter in the body, deep
  and heavy, with only about six pixels of leg showing under the fleece.
- G3. **Where the base's body does not fit the animal, its legs are drawn new** (short, sturdy, knee and hock, dark
  cloven hooves); the base still gives the ground line, the footfalls and the seat.
- G4. **A whole back half:** rump, hind leg and a short tail as one solid form with an unbroken outline.
- G5. **A curled horn never hides the eye.** It grows from the top of the head, sweeps back, down and forward, and
  the eye sits clear in front of it; the face is lit, with a dark eye, a pale muzzle and a dark jaw.
- G6. **Fleece is masses first, locks second,** each lock one tone with a lit top and a dark lower rim, gentle lumps
  along the back and soft clumps at the hem.
- G7. **The rider must not cover the horn or the face, and his back must not overhang the rump;** the animal is moved
  in its frame, or the rump drawn a pixel further back, until both hold.
- G8. **Still open:** the same as H7.

## armoury_own_pieces (2026-12-20, AR5: the nine Armoury pieces Tibia has no item for)

- Kind: picked directions, finished icons waiting for the lead's look and Jay's approval (not installed, not frozen).
- Jay (2026-12-20, on the sketch sheets, three directions a piece): "it looks cool to me from what im seeing"; whether
  they belong beside Tibia's items he left to the lead: "i dont know tibia items well enough to say if something looks
  like it belongs or whether it looks like its styled from another game".
- The picks (lead, same day): ashwood longbow C (angular bow, moss cord wound round the knee, bone tips), hawkline
  recurve B (blue-black limbs, talon tips, a copper hawk's head for the grip), ironbrace crossbow A (iron brace plate,
  stirrup ring, rust cord), galewind arbalest A (swept silver blade limbs, teal pennons), ranger's hood A (moss hawk
  cowl, leather beak-peak, pinned feather), ranger's cloak A (moss cloak ending in rows of hawk feathers), starweave hat
  A (flat midnight disc with a silver constellation and a star charm), silkweave skirt B (pale jade wrap, woven edge
  band, gold tassels), ember-bound grimoire A (charred tome, two chains and a lock, fire in the cracks).
- Where they live: `art/output/item_<name>/icon.png` (32x32) and `icon_4x.png`; drawn by `art/sketches/ar5_finish.py`
  on `art/sketches/sketchkit.py` (hand-placed shapes and pixels, not a Blender render); the roughs are
  `art/sketches/ar5_sketches.py`. Sheets, with Tibia's neighbours for the lead, are local only (`.local/review/armoury/`).

Working rules these were finished to (the lead's list, 2026-12-20; rules of ours until Jay approves the icons):

- A1. **Sketch three, finish one.** Items follow the sketch-first order too: three rough directions at game size,
  different in outline and colour, and only the pick is finished.
- A2. **Fit the backpack.** A finished icon is looked at at real size in a row of dark backpack slots among the Tibia
  items of its own ladder. It needs their tone count (half-steps between the eight ramp tones), a material texture
  (grain along wood, folds on cloth, a glint on metal) and a slightly muted palette; our colours and outline stay ours.
- A3. **Thin things are drawn pixel by pixel.** Bow limbs, strings and chains are exact one-, two- or three-pixel
  paths (`path`, `thick`), never a thick stroke rounded to pixels; a string has no outline of its own.
- A4. **The outline is a dark tint of the part beside it,** not one flat black, so long thin weapons do not look
  heavy-lined.
- A5. **A wrap is stripes, not a patch:** cord wound on wood is drawn as alternate lit and shadowed turns the width
  of the limb, with bare wood showing at both ends.
- A6. **Sets share their colours:** the ranger's hood and cloak use one moss and one pair of feather colours.

## pl6_custom_items (2026-12-22, drawn by the lead art session; not yet seen by Jay, not installed)

The custom items that still wore a Tibia item (roadmap PL6). Code: `art/sketches/pl6_finish.py` (one function an item,
its first line says the silhouette and how it differs from the Tibia item it borrowed). Rules added while drawing them:

- **P1. Sort before drawing.** An ordinary thing (a letter, an inkwell, a lock, a plain pelt, wool, a cowbell) keeps its
  Tibia item and gets no art (Jay, Q85). Only a thing with a story or a look of its own is drawn.
- **P2. One colour a floor.** Waycrystals and shards share their floor's glass colour (`FLOOR_GLASS`); a crystal of ours
  is a cut prism in a metal cap, never a loose cluster or an orb (those are Tibia's).
- **P3. Say what it is by its outline.** A first try that read as something else was redrawn whole, not patched: the
  chain link (a tyre), the stuffed mole (a pig), the golden scale (a seashell), the plume (a grub), the helm horn (a hat).
  The fix each time was the outline: a second sheared link, paws at the sides, a keel in place of ribs, one soft vane.
- **P4. Three of a kind must differ in pose.** Three horns: one short on its helm plate, one a thick dark bow, one
  standing point-up in gold. Three scales: a dull kite, a snapped wedge, a round sun.
- **P5. Glowing things lose less colour.** Set `s.mute` to 0.03 to 0.06 for fire, glass, venom and gold.

## spell_effects_by_hand (2026-12-23, approved by Jay and installed)

Every spell effect of ours (401 to 423, 448 to 450) is drawn by hand as letters in `art/effects/hand/<name>.txt` and
built by `art/effects/hand/handfx.py`; the laying-in scripts are in `art/effects/hand/layin/`. Jay judged them as in-game
GIFs (`art/workbench/fxcap.py`), sent seven back, and on the second round said "everything else on spells is approved";
Skybrand keeps its first hand-drawn rock fall (409) with the new fire warning. His words are in `art/JAY_SAID.md`.

- **S1. Tibia's language, not another game's.** Lumps, tongues, chips and drops with a dark line round them, few
  frames, a strong outline. No ruled circle, ring, rune or sigil, no thin line, no soft glow (Jay: "very foreign to tibia").
- **S2. Nothing thinner than two pixels and no lone speck.** A fork of lightning is a dark line with a bright core; a
  spark is a square of two pixels a side.
- **S3. Look at Tibia's nearest effect first** (`art/workbench/fxview.py effect <ids>`) and put it beside ours on the strip.
- **S4. Judged in the game, not on grey.** Every look is filmed in a client (`fxcap.py`), one spell to a clip, before
  it goes to the lead; a clip of two casts reads as one spell with a pause.
- **S5. A mark on the ground is the ground changed** (hot ground with flames, rime with ice chips, a spot of light), and
  it grows in, holds and shrinks inside its own time so many can play at once.
- **S6. One meaning to a mark.** Boss marks (448 leave, 449 stand here), the fire and frost spell warnings (417, 418),
  the Ranger's star warning (450) and the heal ground (407) are six different effects; marks that must be told apart
  differ in shape as well as colour (points against round).
- **S7. An effect that sits on a figure is centred 8 pixels up and left of its tile,** where the game draws the figure.
- **S8. Find which piece Jay means before redrawing a whole spell** (Skybrand's fault was its circles, not its rocks).
