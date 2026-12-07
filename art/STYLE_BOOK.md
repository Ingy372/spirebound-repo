# The style book

Every art session reads this first (art/workbench/README.md, docs/superpowers/specs/2026-12-06-pixel-workbench-design.md
section 10). Each entry is one choice Jay approved: the rule it teaches, his words, the before and after pictures in
`art/stylebook/<entry>/` (our art only), and the workbench operations that made it (`entry.json`). An entry marked as
an approved piece can be placed on another figure with `python art/workbench/bench.py book use <entry> <name>`.
Only what Jay approved goes here; the pipeline never invents and stamps a piece by itself. When a lesson becomes
automatic (moved into the model, the pixel cleanup or the lint), its entry says where it went.

No entries yet. The first will be the Vanguard's face facing south and east (roadmap WB2, the lead session with Jay).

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
