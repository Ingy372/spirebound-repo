# The camera tool and the sprite studio

Date: 2026-12-08. Jay: "how hard would it be to build a 'Aseprite' or 'pixel lab' tool ourself ... i need you to have the best tools you can to create strong artwork quickly", then "lets get it built so you have the best tools available to you to build the best art we can."

Both tools live in `art/workbench/`, are used by the art sessions and the lead (Jay uses only the marking page), write anything that holds Tibia pixels under `.local/` only, and each has a selftest. They extend what exists (`bench.py`, `construct.py`, `puppet.py`, `stage.py`); nothing approved is redrawn by them.

## Why

Today's Fell Pony went to Jay eight times. Three of his notes were the camera ("the camera angle is wrong", "still off", "it looks higher", "still looks off compared to the other horse"): ours was drawn as a flat side view while Tibia's horse is drawn three-quarter from above and in front, and nobody could say so in numbers. The rest were things an editor shows at once (a notch at a join, a leg a pixel too thick, parts that never move). Drawing by writing a script per picture is slow and half blind.

## 1. The camera tool (`camera.py`): built first

**What it answers:** for this kind of creature, facing this way, what does Tibia's camera do, and what does a body of our proportions look like through it?

- `camera.py fit tibia:<id> --body quadruped|biped|crawler|flyer`: fits a simple block figure (boxes and ellipsoids for torso, neck, head, each limb, tail) to the Tibia look's four standing views at once, and reports the camera: how far it looks down, how far round to the front it sits, any shear Tibia uses instead of true perspective, and the ground line of near against far feet. The fit is by silhouette and limb positions only. It saves the result as a named camera (`art/workbench/cameras/<name>.json`: numbers only, no pixels) with the fit error per view, and a picture of the block figure over each Tibia view (local).
- `camera.py block <ours> --camera <name> [--pose stand|walk:<n>]`: renders our own creature's block figure (its own proportions, from a small parts file: lengths, girths, joint positions) through that camera in all four directions, as flat-toned underlays on the 64 canvas with joints, ground lines and the far side marked. South and north come out of the same figure, so the diagonal rule holds by construction.
- `camera.py check ours:<name> --camera <name>`: lays our drawn sprite over its block underlay and lists, in plain words, where the drawing leaves the camera (body axis level where it should slope by N degrees, head in profile where it should turn, far feet on the near feet's ground line, hindquarters too large for their distance).
- Cameras are fitted once per kind of body and reused: the horse first (`tibia:435`, checked against 392), then a biped (the class outfits already match by other means; fit one to confirm), then others as creatures need them.
- The existing Blender underlay (`art/models/`) may be driven with the fitted numbers where a model exists; the block figure is the quick path that needs no model.

**Done when:** the horse camera is fitted with its error shown; the Fell Pony's block underlay in four directions is on a sheet beside 435's four views; `check` on today's side-view pony names the faults Jay saw; selftest passes.

## 2. The sprite studio (`studio.py`)

A sprite as a small project file (`art/studio/<name>.json` plus PNG layers): canvas, palette with named ramps, layers (each with a name, a part tag such as `head` or `near_fore`, a pivot, a lock flag), frames, and per-frame layer offsets, turns and swaps.

**Drawing commands** (each one call, each returns a preview picture at 8x and at game size): `px`, `line`, `rect`, `ellipse`, `fill`, `outline` (one dark outline round a layer or the whole figure), `shade` (apply a named ramp along a direction: light from upper left, core shadow, bounce), `ramp` (make a ramp from one colour in clean steps), `select/move/nudge/flip/turn`, `copy-frame`, `swap` (a different drawing of a part for one frame), `lock` (approved pixels refuse paint; the lock list and its proof are printed), `undo`.

**Seeing:** `view` (any frame at any scale, grid on or off, on grey or on our ground), `onion` (previous and next frame under the current one), `beside` (the Tibia look pinned next to ours at the same scale and frame), `sheet` (all frames, all directions), `gif`, and the existing checks run from inside it (`construct compare`, `motion`, `angle`, `camera check`, the mount stage).

**Animating:** frames hold poses of the same layers (the puppet rig's idea, kept); where a turned part goes ragged, that frame takes a `swap` drawing. Timing per frame. A walk can be seeded from a Tibia look's timing (angles and timing only, never pixels).

**Out:** writes the pipeline's own folders in the form the installers already read, so nothing downstream changes. `puppet.py` projects can be opened as studio projects.

**The marking page** (`studio.py mark <name>`): a single local web page (served like the approvals page, linked from it) showing the sprite large with a grid, beside the Tibia look, with play and step for animations. Jay taps or drags to circle a spot and types a few words; the note is saved with the frame and the exact pixel box, and appears to the art session as "frame 5, near fore, x 44-48 y 50-54: 'looks broken'". Works on a phone on the home network; nothing leaves the PC.

**Done when:** the Fell Pony's standing frame is rebuilt as a studio project (layers by part, approved pixels locked) and one change is made, previewed and undone through commands alone; a walk frame is posed with a swap; the marking page saves a note that the next command prints; selftest passes; `art/workbench/README.md` and the art rules say when to use it.

## Not building

- A trained image generator (PixelLab's core): it needs thousands of sprites we have the rights to and a trained model; not practical. If Jay tries PixelLab, its pictures come in as concept sketches only.
- A window-and-mouse editor for people. The studio is driven by commands and looked at through pictures, which is how the art sessions work; the marking page is the only screen.

## Order

1. Camera tool, horse camera, pony underlays (blocks today's pony).
2. Studio core: project file, layers, locks, drawing and seeing commands.
3. Studio animation and output to the pipeline.
4. Marking page.
5. Rules: CLAUDE.md art-tool list, file map, `art/workbench/README.md`, a line in each art rule file.
