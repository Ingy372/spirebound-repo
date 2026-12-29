# How a face is built (measured on Tibia's own people, 2026-12-27)

Jay, 2026-12-27: "get the face back down. take a human npc from tibia and remove everything except their face. record
every rule you can about facial construction from all sides and lets make sure this doesnt happen again."

**How it was measured.** 29 of Tibia's human looks, all four sides, standing and walking, read from the client on Jay's
PC (`python art/workbench/facestudy.py`; pictures stay in `.local/`, never committed). Each was coloured twice: what
changes colour is hair or cloth, what stays is the face. We copy the construction, never a pixel. Where an older note
(style book F, G, H, or "one eye at most facing east") disagrees with this page about a person's open face, this page wins.

## The rules

- **R1. A head is two drawings, not four.** Facing south is facing east flipped corner to corner (across becomes
  down); west is north flipped the same way. The heads of 24 of the 29 match pixel for pixel or within 1 in 100 in
  both pairs; the others have hair, a mask or a hat drawn differently on one side. Our class heads match only 23 to 38
  in 100. South and west are **made by the computer** from east and north, never drawn.
- **R2. Eyes are two single dark dots, always three skin pixels apart.** Facing east they stand one above the other in
  one column; facing south side by side in one row. The first dot sits tight in the corner of hair and outline; the
  second has skin on both sides. (Only a deep hood, the mage's, brings them to two apart; some women's hair hides one.)
- **R3. The face is small.** 22 to 37 skin pixels. Facing east 5 to 6 wide and 7 to 9 tall; facing south the same
  numbers swapped. Hair is more than half of the head: 6 to 7 rows of it above the face facing south.
- **R4. One shape.** Facing east the rows run about 2, 3, 4, 5, 5, 4, 3, 2: narrow at the brow, widest between the
  eyes, narrow at the chin. It widens once and narrows once. Never a block, never a strip of even width.
- **R5. Light.** Four or five skin tones. The lightest lie between the eyes and nowhere else; the face falls darker
  toward the chin and, on most, toward its front edge. The chin itself is in shade.
- **R6. Nothing else is in a face.** No mouth, nose line, brow line, eye white, second eye pixel, blush or freckle.
  What reads as a nose is only the lightest skin. Age, sex and mood are told by hair, beard and hat.
- **R7. North and west are the back of the head.** Never an eye. Hair all over, with at most 7 skin pixels at the edge:
  a sliver of cheek (on the right edge facing north, on the bottom edge facing west). Many have none.
- **R8. The outline** closes the front of the face in one dark line from brow to chin, and one dark row parts the chin
  from the chest.
- **R9. Walking, the head never changes.** It is the standing head moved as one piece along the diagonal: 0, one up
  and left, 0, one down and right, and again (facing north and west some looks use 0, 1, 2, 1). Nothing inside it moves.
- **R10. Every person is the same face.** Between looks only the skin's colour, the hair, and what covers the edge
  change. A hood or fringe may cover the edge of the face, never an eye, and never redraws what it leaves showing.
- **R11. The whole figure follows R1.** On most looks the body flips too, all of it, standing and walking (22 of the 29
  at 97 in 100 or better in both pairs). So a new outfit is also two drawings: east and north. An outfit whose east
  Jay has approved gets its south from that approved picture, not from a new drawing. What must differ (a shield arm) is
  changed on the flipped picture, and said.
- **R12. The head belongs on a leaning body.** The eye dots stand one above the other facing east because the whole
  person leans about 34 degrees. On a body drawn straight up the same head reads as turned on its side (Jay,
  2026-12-29: "look at the person face and head. its drawn sideways"). The body is made to fit the head, never the
  head turned. `tibiacheck.py person` must pass before the face check means anything.

## How it is kept

- `art/heads/face.py` holds our heads as letters: east and north only. "noble" is approved (Jay, 2026-12-27: "you nailed the tibia noble look ... this noble look is approved") and frozen; so is "citizen", the second (approved the same day). No outfit wears a head he has not approved.
- `python art/workbench/facerules.py check` holds that face to R1 to R7 and fails on any break.
- `python art/workbench/facerules.py wears <folder>` fails an outfit whose pictures do not carry that face pixel for
  pixel, in one set of skin colours. Its RESULT line goes in the approvals item. No RESULT ok, no item.
- What neither can judge is whether it looks good: the lead looks at game size beside Tibia's before Jay does.
