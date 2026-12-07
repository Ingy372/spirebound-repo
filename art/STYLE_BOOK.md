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
