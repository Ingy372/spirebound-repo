# The pixel workbench (2026-12-06)

Status: asked for and approved by Jay, 2026-12-06 ("yes design the workbench and have opus build it"). Roadmap
Step 6c, tasks WB1 and WB2.

## 1. Why

- Jay: outfits must look "as close to real tibia hand drawn art as we can. not just the outfit, the animations for it
  too", and players should think "damn..... i didnt know AI could do something like this".
- Today Claude works on a sprite in two blunt ways: it looks at a picture (and cannot reliably tell one pixel from
  its neighbour at that size), and it changes the sprite by adjusting a 3D model and rendering again. Neither can
  say "make this one pixel darker". The first try at closing the gap (faces stamped on by the pipeline) made the
  outfits worse (`docs/reviews/class-outfits-art-review-2026-12-06.md`; Jay: "it distorted the face heavily").
- Jay, asked whether a tool could give Claude "a much higher level of precision": yes. On taste: "i believe that can
  be acquired through tweaking. im happy to work with you while we get a particular style down or set of
  instructions for how to arrive at the certain image outcome."

## 2. The idea in one paragraph

A small program, `art/workbench/bench.py`, that lets Claude **read** any sprite as an exact grid of named colours
(text, not a picture), **draw** on it pixel by pixel from a fixed set of colours, keep those hand edits as a separate
layer that is put back automatically whenever the 3D model is rendered again, compare any frame with a reference in
numbers, see exactly what moves between two walk frames, and refuse edits that break the art rules. Beside it grows
a **style book**: every choice Jay approves is saved with its before and after and the rule it teaches, so the
style is learned once and reused.

## 3. Goals, non-goals, anti-goals

**Goals**
- Exact reading and exact drawing of any frame of any sprite (outfits, creatures, NPCs, items, effects).
- Hand edits that survive a re-render and follow the body part they belong to through the walk.
- A record of what Jay approved, in a form the next session can apply without him repeating himself.
- Costs nothing: Python and Pillow, already on Jay's PC.

**Non-goals**
- Replacing the Blender pipeline. The model still makes the body, the pose, four directions and every frame.
- A drawing program with a window for Jay. He sees sheets and walk loops, as now.
- Hand work on everything. It is for what players stare at: class outfits, bosses, shop items, rare monsters.

**Anti-goals** (it has failed if any is true)
- A single pixel of Tibia's art can get into ours through the tool. There is no "copy from reference" of any kind.
- An edit is silently applied to a frame it no longer fits after the model changed.
- A hand edit is lost when a sprite is rendered again.
- An approved, frozen sprite (`art/APPROVED.txt`) can be changed without the same override the pipeline needs.
- Anything goes to Jay that the lead session has not looked at first.

## 4. Approaches considered

- **A. Keep improving only the model and the pixel cleanup.** One fix helps every sprite, but it cannot place a
  single pixel, which is exactly where faces, hands, hems and feet are won or lost.
- **B. Draw every frame by hand in the tool.** Most control, but an outfit is 36 frames and a walk drawn by hand
  drifts from frame to frame. Too slow and too easy to make inconsistent.
- **C. Render for the bulk, hand edits as a layer on top, plus a style book (chosen).** The model keeps everything
  consistent; the hand layer does the last tenth; the style book makes each lesson permanent.

## 5. Reading a sprite exactly

`bench.py grid <name> <dir> <frame> [--region x y w h]` prints the frame as text, one cell per pixel:

- a two-character code: a letter for the **part** the pixel belongs to (from the pipeline's own "which part is this
  pixel" pass, `art/output/<name>/passes/*_id.png`: skin, hair, torso, arm, boot, blade...) and a digit for the
  **tone** in that part's colour ramp (0 darkest); `..` for empty; `##` for the outline;
- rulers with x and y along the edges, so every pixel has an address;
- a legend under it: each code, its part name, its colour, and how many pixels use it.

For sprites without a part pass (item icons, effects) the codes are palette numbers. The grid and the picture are
always the same thing: `bench.py show` writes the matching picture at 12 times size with the same rulers.

## 6. Drawing exactly

`bench.py edit <name> --ops file.json --note "why"` applies a list of operations and records them:

- `set` one pixel, `line`, `rect`, `fill` (flood), `replace` one code with another inside a region, `shift` a region
  by whole pixels, `copy` a region from another frame **of the same sprite**, `mirror` between the east and west
  views, `erase`.
- Colours come only from the sprite's own ramps in `art/pipeline/palette.json`. A new colour needs an explicit
  `palette add` with a reason, so the colour count cannot creep.
- **Where an edit applies:** one frame, a list of frames, or every frame of a direction. Edits are **anchored to a
  part** (for example "the head, 3 right and 2 down from its top-left pixel"), measured from the part pass, so a face
  drawn once follows the head through the bob of the walk.
- `undo` and `history` per sprite.

## 7. The touch-up layer

- Edits are stored in `art/touchups/<name>.json` (in git: they are our own work), never baked only into the PNG.
- `art/pipeline/render.sh` ends by calling `bench.py apply <name>`, so every render puts the hand edits back.
- **Stale edits:** each edit remembers the small patch of pixels it was drawn over. If the model has changed and the
  patch underneath no longer matches closely, the edit is not applied; `apply` lists it as stale with a picture of
  old and new, for the session to redo or drop. Nothing is applied blind.
- The frozen list is respected: touching an approved sprite needs `FORCE=1`, as rendering does.

## 8. Seeing differences

- `bench.py compare <name> [--ref ref_knight]`: ours beside the reference at six times size (local only, never
  committed) and the numbers from the outfit review side by side: pixels covered, width, tones per part, outline
  completeness, colour strength, face present facing south.
- `bench.py motion <name> <dir>`: for each pair of neighbouring walk frames, the pixels that appeared, vanished and
  stayed, as a picture and as counts, plus the share of the figure that changed (Tibia's outfits: 57 to 63%). It
  names the part that jumps (a boot that moves 3 pixels in one frame, a hem that does not move at all).
- `bench.py sheet <name>`: the sheet and 4x walk loops on plain grey for Jay (our art only).

## 9. The guard

`bench.py lint <name>` (also run by `edit` and `apply`, and by `art/pipeline/check_creature.py`) reports:
- a stray pixel (one pixel of a tone with no neighbour of its part);
- a gap in the outline;
- a colour outside the sprite's ramps, or more tones in a part than the rules allow;
- a limb crossing the body with no dark line between;
- east and west views that disagree where they should mirror;
- a hand edit that changed the outline of the figure (allowed, but it must be said).
An edit that adds a fault is refused unless the fault is named in its note.

## 10. The style book (how taste is learned)

Jay offered to work on the style with Claude. The book is where that work is kept.

- `art/STYLE_BOOK.md` plus `art/stylebook/<entry>/`: for each lesson, the before and after at six times and at game
  size (our art only), the operations that made the change, one sentence of rule, and Jay's words.
- **How a choice is put to Jay:** two or three variants of one small thing (a face, a boot, a hem, a walk) side by
  side on plain grey, large and at game size. Never more than one question at a time. His pick and his words go in
  the book.
- **Approved pieces:** once Jay approves, say, the front-facing face, it becomes a named piece that can be placed on
  another figure (`bench.py book use`), adjusted, and linted. A piece is only ever something Jay approved; the
  pipeline never invents and stamps one by itself.
- A lesson that can be made automatic (for example "eyes are one dark-brown pixel, never black") moves into the
  model, the pixel cleanup or the lint, and the book says where it went.
- Every art session reads the book first.

## 11. Who does what

- **An Opus session** builds the model, runs the pipeline, and does routine touch-ups by the book.
- **The lead session (Fable)** looks at every round through the grid and the comparison, corrects it with the
  workbench, and decides what is worth asking Jay.
- **Jay** gives the final approval and, when he wants, picks between variants. Nothing reaches him unreviewed.

## 12. For the builder

- New code only in `art/workbench/` (plus `art/touchups/`, `art/stylebook/`, `art/STYLE_BOOK.md`); the single
  change to existing files is the last line of `art/pipeline/render.sh` and a call from `check_creature.py`.
  Another session is changing `art/pipeline/pixelize.py`, `render_creature.py`, `check_creature.py`, the palettes
  and `art/models/humanoid.py` right now: do not edit those; add the `check_creature.py` call last, after checking
  `git status`, or leave it as a named open task.
- Standard library, Pillow and numpy only. Runs on Windows Python (no `tomllib`).
- A self-test (`bench.py selftest`, run by `tools/test_boot.sh` if cheap, otherwise by the name-check step):
  grid to edit to grid is exact; every operation; anchoring follows a part moved by 1 and 2 pixels; a touch-up
  survives a re-render; a changed underlay is reported stale and not applied; each lint fault is caught when
  planted; a frozen sprite is refused; no operation can read from `.local/artref`.
- Document every command in `art/workbench/README.md` with one worked example on a real sprite, and add a short
  section to `art/README.md`.

## 13. Build order

- **WB1 The workbench:** sections 5 to 9 and the style book's files and commands, with the self-test. Done when:
  the self-test passes, and a worked example on a copy of a real sprite (not a frozen one) shows a pixel read,
  edited, re-rendered and still there.
- **WB2 First real use (lead session with Jay):** the Vanguard's face facing south and east, drawn with the
  workbench on top of the rebuilt outfit, as two or three variants for Jay to choose from; the choice becomes the
  book's first entry and first approved piece. Done when: Jay has picked, the entry exists, and the face follows
  the head through all eight walk frames in the client.
