# Rules for player outfits (and any detailed person)

Written after Jay's review of the four class outfits (2026-11-15: "they don't look bad but they are also lacking
a detail refine"). Player outfits are what players look at all day and may pay for, so they get the highest bar.
Worked examples: `art/models/vanguard.py`, `ranger.py`, `arcanist.py`, `mystic.py`, all built on
`art/models/humanoid.py`. Colours live in `art/pipeline/outfit_palettes.py`.

## What was wrong with the first versions (measured against Tibia's own outfits)

- **Bobble-heads:** the head was a third of the figure and a smooth dome. Tibia's is about a fifth, with a hair shape.
- **Sausage bodies:** arms, legs and torso melted together. Tibia draws a dark line wherever a limb crosses the body.
- **No costume:** one colour per garment, no belt, cuffs, hems, clasps or trim.
- **Small:** about 30 px tall against Tibia's 36-38.

## The recipe

1. **Identity in the docstring**, three lines: *Silhouette* (the outline that tells this class from the others at
   a glance: gear, hood, robe shape), *Colours* (2 main colours + 1 metal or accent + hair), *Details* (at least six
   named small things: hem, buckle, cuffs, clasp, emblem...).
2. **Build on `humanoid.py`.** The outfit file is a `SPEC` plus its own garments and gear. Never copy the body code.
3. **Colours as anchors** in `outfit_palettes.py`: each colour is (dark, light, mid); run
   `python art/pipeline/outfit_palettes.py` to rebuild the ramps.
4. **Render, check, look:** `sh art/pipeline/render.sh <name>`, `python art/pipeline/check_creature.py <name>` (ALL PASS),
   then `python tools/art_outfits.py vanguard ranger arcanist mystic` (close-up beside Tibia's outfits) and
   `python tools/art_lineup.py ...` (on grass at game size).

## The rules

| # | Rule | How it is enforced |
|---|---|---|
| O1 | **Head about a fifth of the figure.** `head_r` height stays under 0.140. | `humanoid.spec()` refuses bigger |
| O2 | **Limbs are separate parts** (`arm_a`/`arm_b`, `leg_a`/`leg_b`, `boot_a`/`boot_b`) and are never "soft" with the torso, so dark lines separate them. | built into `humanoid.py` |
| O3 | **Skin shows:** a face with eyes on the surface, a nose highlight and brows; skin-coloured hands below a cuff. A face must not be covered by hair or a hood from the front: keep fringes above the brow. | built in; look at the south view |
| O4 | **Hair has a shape:** the cap plus at least two outfit pieces (fringe, nape, locks, back hair, braid, hood) and 2-3 drawn strand lines. Never a bare dome. Strand lines use the hair's second-darkest tone, not black. | per outfit; `outfit_palette.base()` |
| O5 | **Each class owns a silhouette.** Hold gear OUT from the body and at an angle that is not the figure's lean (a sword forward-and-out, a bow or staff upright at the side). Two classes must never share an outline. | look at the lineup |
| O6 | **Six named details minimum**, in three kinds: edges (hem, cuffs, collar piping, shield rim), fastenings (belt, buckle, clasp, straps), and marks (emblem, runes, beads, fletchings). | docstring "Details:" line |
| O7 | **Trim is a line, never a disc.** Piping, hems and collar edges are thin rings or tubes. A capped ring seen from above becomes a plate or a halo. | lesson from the arcanist's collar |
| O8 | **Tall things go BEHIND the head** (collars, hoods' points, quivers, staff tops), tilted back, so nothing rings or hides the face. | lesson from the arcanist's collar |
| O9 | **Metal, cloth and leather look different.** Metal: widest ramp, near-white top tone, little grain. Cloth: medium ramp, grain 0.3-0.45. Leather: warm, narrow ramp. Light cloth needs a light shadow tone too or it turns grey. | `outfit_palettes.py` anchors |
| O10 | **Robes:** bell shape narrower than the canvas (base radii about 0.15 x 0.18), a contrasting hem, shoes peeking out; the legs check is set to 0 with a comment. | `CHECK` in the model |
| O11 | **Fixed placement.** Every outfit uses `humanoid.CANVAS_OFFSET` (not AUTO_PLACE), so outfits, add-ons and mounts line up. | `CANVAS_OFFSET = H.CANVAS_OFFSET` |
| O12 | **Eyes are small** (about 2 px, dark brown, not black). Jay will judge eyes in the game before more changes. | `humanoid.DEFAULTS["eye_r"]` |
| O13 | **Plan for colour zones.** In the game a player recolours head, body, legs and feet. Keep hair in "hair"; the main garment in torso/arms (or robe); trousers or the second colour in legs; boots in boots. Gear and metal are never recoloured. | part names |
| O14 | **One outline per character, NPCs included.** Before adding a hat, coat or weapon, look at the approved people (`python tools/art_outfits.py <new> vesper priest ...`): if the new figure's outline matches one of them, change the signature, not the colours. Vesper owns coat + wide hat. | lesson from the Bounty Warden (2026-11-25) |
| O15 | **Hats in this view:** a dome crown with a small brim reads as a helmet, a plume pointing backward stands up like a horn in the south view (lay it along the crown), and a red band under a brim reads as glowing eyes. A hat needs a tall flat-topped crown and a brim tipped back about 0.4 (Vesper). | Bounty Warden first render |
| O16 | **Light grey hair reads as a steel helmet.** Grey or white hair uses a darker salt-and-pepper ramp (top tone about 170) and five or more strand lines. | Bounty Warden |
| O17 | **Gear on the back is edge-on from the side.** A crossbow, quiver or shield on the back spans left-right, so facing east or west it hides behind the body: sweep its far ends backward (-X) so it shows from the side, and check the signature count facing E and W. | Bounty Warden's crossbow (1 px facing E before the sweep) |
| O18 | **Neighbouring garments need different colours.** A brown hood over a brown jerkin and brown trousers reads as one blob: change the value or hue of each neighbour (the bandit got a charcoal jerkin). | Road Bandit first render |
| O19 | **Where a big prop goes:** at the hip it reads as a third leg; on the shoulder it hides the face; on the back (O8, O17) it reads from every side. A cap sits ON the crown, smaller than the head and above the brow; a cap the size of the head hides the face. | Quartermaster (three tries) |
| O20 | **A monster must never pass for a player.** Monsters and NPCs never use a class outfit's signature (the Ranger's pointed hood, the Vanguard's kite shield, the Arcanist's high collar, the Mystic's shoulder leaves). | Road Bandit: round hood, not pointed |
| O21 | **Eyes that a helm or hood would hide:** set hoods back so the eyes show; a full helm gets its own glowing eye parts on the visor; a skull needs big dark sockets, cheekbones and a crack line (a smooth skull reads as an egg), and bone must show from behind too (a spine below a short jerkin). | Ruin Sentinel, Ruin Archer |
| O22 | **Touching the canvas's right and bottom edges is normal** (every approved figure does, like Tibia's own sprites, rule A6 is about being CUT there). Only the top and left edges must stay clear. | measured on all approved people |
| O23 | **No bald crowns, no hair balls.** From above the crown is most of the head: bare skin there reads as a pink egg, and big round hair tufts read as a ball that hides the face. Use cropped hair with strand lines, a cap smaller than the head, or a hood set back. | Quartermaster, Runewright, Alchemist first renders |
| O23 | **A boss's big weapon never crosses the face from any side.** Keep a great axe's head at shoulder height, out and a little behind the hand, and turn its blades about 55-60 degrees toward the front so the flats read facing south as well as east/west. Horns on a closed helm start high and back, or the near horn covers the visor in profile. | Axe-Lord (eyes hidden facing west until both moved) |

## The walk (roadmap OA2, 2026-12-06)

Jay's bar: "not just the outfit, the animations for it too". Tibia's own people change 59-64% of the figure between
walk frames facing south and east; the first class outfits changed 29-43%. A first rebuild also shrank the figures to
Tibia's size and flattened their tones, and Jay rejected it: "The original design of what we had is still stronger
... it's lost a lot of detail." So the walk is improved on the approved designs, never by redrawing them.

| # | Rule | How it is enforced |
|---|---|---|
| W1 | **The standing frame never changes.** Every walk setting acts only while walking (`t` is not None), so an approved figure stands exactly as approved. After a walk change, compare every `<dir>_0` frame with git: pixel-identical. | compare with `git show HEAD:art/output/<name>/frames/<dir>_0.png` |
| W2 | **No detail lost in any walk frame.** Emblems, trim, hems, plates, leaves, the scalloped hem and the long sword stay as drawn; only the pose moves. | look at the walk sheet beside the old walk |
| W3 | **A real step without leaving the canvas.** Figures already touch the canvas's right and bottom edges, so a longer step forward is cut off there. Lengthen the step backward instead (`stride_shift`, the step moves toward the free top-left in every direction): the front foot reaches no further than in the approved walk. Count the pixels on the last row and column of each walk frame: no more than the approved walk's. | edge count, walk sheet |
| W4 | **Arms swing; gear rocks, never travels.** `arm_swing` about 0.20-0.30 with `elbow_bend` 0.05-0.07 on a free arm; a hand that holds a shield, sword, bow or staff moves one or two pixels with the step and stays on the hand's path (lead session: a shield swinging out "reads as coming loose from the arm"). `bob` 0.040-0.052 (about one pixel), `sway` 0.010-0.014. Watch the back leg too: a long backward step with a high lift raises the knee beside the shield and reads as loose gear. | look at the S walk |
| W5 | **Cloaks, hair, hoods, braids, quivers, collars and leaves follow one frame late** (`p["lagged"]` in the outfit's pose), by a pixel or two. | look at the GIFs |
| W6 | **A robe moves as ONE bell** (`robe_follow` about 0.35; 1.0 is the old drape that splits into two lobes on a long step and "looks like it is breaking apart"). The hem shifts a pixel or two, the shoe tip peeks out over the stepping foot, the silhouette above the knee barely changes, and the scalloped hem stays one continuous line in every frame. Under a robe keep the step short (`stride` about 0.13) and the shins hidden (`knee_show` 0). | look at the S and E walks |
| W7 | **The motion number is information, not a target.** Tibia's own people change 52-64% between frames; a robed class at 40-50% with a clean, readable step is better than 60% with a broken outline. `PERSON_CHECK = {"motion_report_only": True}` reports it; leave the flag out to enforce 55-65% (S, E) and 50-65% (N, W). | checker info line |

## Addons: base, addon 1, addon 2 (Jay, 2026-11-25)

Jay: "tibia has the base outfit, addon 1 and addon 2. Not every outfit needs one, but it'll give us more content for
quests for certain outfits." The first pairs (the Vanguard's Crested Helm and Knight's Mantle, and the Ranger's, Arcanist's and Mystic's) were
withdrawn by Jay on 2026-12-08: "the addons looks kinda dumb or silly. it should be a nice a style upgrade that people
chase after or are excited about." The worked example now is the Vanguard's Commander's Cape (`vanguard_a1.py`) and
Plumed Great Helm (drawn by hand, `art/addons/vanguard_helm/`), approved by Jay 2026-12-08: "Love it." Rules A10 to
A13 below come from that pair; the brief is `docs/superpowers/specs/2026-12-08-class-addons-redesign.md`. `art/models/addon_kit.py` gives
an addon file the base's moving anchors (head, shoulders, belt, hands).

| # | Rule | How it is enforced |
|---|---|---|
| A1 | **Plan addons with the outfit.** Every new player outfit's docstring says "Addons:" with what addon 1 and addon 2 are, or "none" and why. Player and shop outfits normally get both; NPCs never need them. | docstring |
| A2 | **An addon only adds.** In the client it is an overlay drawn on top of the base, so it can cover the base but never remove or reshape it. Good addons: headgear, a mantle or cloak, shoulder pieces, a back item, a held prop in a free hand. Never: a different weapon in a hand that already holds one, or anything that needs the base's part gone. | `addon_overlay.py` stops if an addon would need to erase more than 12 base pixels |
| A3 | **Addons never touch the frozen base.** The addon file imports the base model, adds its parts after the base's part list (so the base's part numbers stay the same) and renders as `<base>_a1` / `<base>_a2`. Its colours are NEW keys in the base's palette; the base's own keys never change. | `render.sh` still refuses the approved base; compare palette.json before committing |
| A4 | **Each addon reads alone and with the other.** Addon 1 is worn on the body and addon 2 is the crown of the look (A10), so both can be worn together without one hiding the other. Judge `art/output/<base>_addons_preview.png` (base, addon 1, addon 2, both) and the both-on walk loops. | look at the preview |
| A5 | **Checker on each addon render** (`check_creature.py <base>_a1`): its SIGNATURE is the addon's own parts, and headgear counts as the head (put helm parts in HEAD_PARTS). Literal values only in SIGNATURE/CHECK/HEAD_PARTS/LEG_PARTS: the checker reads those lines without importing the model. | ALL PASS before Jay sees it |
| A6 | **Stay inside the canvas.** Addons widen the figure; nothing may be cut by the 64x64 canvas's right edge (the mantle was narrowed for that). | look at the west view |
| A7 | **Into the game only when approved.** `tools/make_creature_sheets.py` packs `<base>_a1` (and `_a2`, only together with `_a1`) as the look's addon rows once they are in `art/APPROVED.txt`; a player then needs the addon itself (`player:addOutfitAddon(look, 1 or 2)`), normally from a quest. | approval list |
| A8 | **Headgear goes over or outside the hair, never inside it.** A circlet and gem on the Arcanist's brow sat under her fringe and showed 0 pixels from every side. Big hair (fringes, buns, hoods) hides anything on the head's surface: rise above it (antlers, a crest) or float beside it (runestones), and check after the first render. Small things (horns, books, owls) need to be bigger than feels right: the first owl, book and antlers all vanished at game size. | lesson from the Arcanist, Mystic and Ranger addons |
| A9 | **Signature parts must face every way; one-sided details are checked only where they face.** An owl's face or a horn at the front hip cannot show from behind: put the whole owl, or the shoulder guard, in SIGNATURE and write why in a comment. A pale animal on a pale-haired figure, or a tan one on sandy hair, merges with the head: give a companion its own colour. | Mystic's owl (tan on sandy hair read as a second head) |

| A10 | **An addon is a step up in rank, never an extra** (Jay, 2026-12-08). Addon 1 is worn on the body and changes the outline from every side (a cape, mantle, stole, pauldrons); addon 2 is the crown of the look (a grand headpiece, or a great item on the back). No pets, no floating things, no props, nothing comic. Each uses the class's colours plus one richer material the base lacks (gold work, fur, embroidery, feathers, a gem). Each class's pair must look unlike the other classes' and unlike Tibia's addons for the matching vocation. | the sheet beside the old addons and Tibia's closest outfit |
| A11 | **A headpiece is drawn by hand, not rendered.** The model-made great helm read as a bird's head at game size. Draw it as text patterns on the head grid (`art/addons/<piece>/S.helm`, `E.helm`, `N.helm`; west is east mirrored unless `W.helm` exists), list it in `art/addons/addons.json` with the head's shift in every frame, and `addon_overlay.py` moves it with the head and closes stragglers. A closed helm covers every skin pixel; a woman's braid may show below it. | `art/addons/addons.json` (`hand`) |
| A12 | **A rendered body addon never repaints the hand-made head.** Its overlay is cut against the base's raw render (`art/output/<base>/bench_base/`), and facing south, east and west no addon pixel lands on the head (`keep_head` in `art/addons/addons.json`). | `addon_overlay.py` |
| A13 | **A cape is as long as the canvas allows, built from separate hanging folds.** The body runs down-right on the 64x64 canvas, so anything behind it heads for the right and bottom edges: the Commander's Cape stops at the calves. Nine fold tubes with a dark crease line between them give cloth the light can draw; a single sheet renders flat. The checker's "legs show" facing north and west fails by design under a long cape; say so when reporting. | look at the north and west views |
| A14 | **A head addon replaces or grows out of what the head already wears; it is never stacked on top.** Jay turned down the Ranger's brimmed hat over the hood ("to much headwear. it looks weird") and the Mystic's tall crescent crown over her leaf band ("look kinda weird, im not a fan"); the Vanguard's helm passed because it takes the place of the head. Stay within about 2 px of the base head's outline: change what fills it (the hood thrown back so the hair shows) or dress the thing already there (the leaf band turned into a flower wreath). A piece that paints over part of the base (hair over a hood) sets `reveals` (the face is never hidden) and `closes` (the hood never shows beside the hair in any walk frame) in `art/addons/addons.json`. | every walk frame of all four views with addon 2 alone |
| A15 | **An addon must change the grey silhouette.** Fill the dressed figure with one grey at game size and put it beside the base filled the same way: if the two outlines look alike, the piece is not done, however rich it is at 4x. Every Tibia second addon we compared (a tall hat, a wand, a ruff) changes the outline with one or two big simple shapes; six drawings of the Arcanist's sash (2026-12-22) added small things inside an already busy outline, and Jay said of the first: "its close, but it looks a little weird rather than cool". | grey silhouette beside the base, 1x |
| A16 | **Pick a sketch by its 1x silhouette before finishing it.** When the three sketches go to Jay (sketch first, CLAUDE.md), each is shown at game size and as a grey silhouette beside the base as well as enlarged, and the lead says which of them change the outline. A sketch that only reads enlarged is named as such before he picks. The sash was picked from enlarged sketches and could not be made both readable and exciting at game size. | the sketch sheet |
| A17 | **A thin thing leaving the body at hip height reads as a limb.** Two sash tails three pixels wide hanging outside the robe read as a second pair of legs, straight down or streaming out. Cloth that hangs is drawn broad (five pixels or more as one shape) or lying on the body along its slant; nothing narrow hangs free below the waist. | look at 1x |
| A18 | **A small object cannot be both on the figure's slant and readable.** A book under about nine pixels drawn as a rhombus on the slant becomes a few short diagonal lines (a smear of its colours); drawn upright it reads as a book and looks pasted on. An object that must read as itself (a book, a lantern, a horn) needs about nine pixels or more each way and room outside the body, or it is the wrong idea for the piece. Parchment is drawn in warm tones with a few dark ticks, never near-white: a pale face becomes the brightest block on the figure. | look at 1x |
| A19 | **Nothing floats, even when it would solve the drawing.** A10 is Jay's rule and a lead's request does not set it aside: the floating open grimoire tried on the sash was withdrawn the same day. | A10 |

How to make them: `FORCE=1 sh art/pipeline/render.sh vanguard_a1` (the rendered piece), the checker on it, then
`python art/pipeline/addon_overlay.py vanguard` (overlays for both addons, preview, walk loops), then
`python tools/make_creature_sheets.py`.

## Still to do

- The town NPCs, bandits, sentinel, archer and the boss still use the old copied body; move each onto `humanoid.py`
  when it is next touched. Done 2026-11-25: the Bounty Warden, Guild Warden, Quartermaster, Brannoch, Road Bandit,
  Bandit Captain, Ruin Archer and Ruin Sentinel.
- The colour-mask layer for player recolouring (rule O13) is not generated yet (roadmap R22 / 6.4).

## The camera tool and the sprite studio (2026-12-08)

- **Hand work:** do faces, addon pieces and small fixes in the sprite studio (`art/workbench/studio.py`). Lock the approved design first (`lock`: approved pixels then refuse paint, and `lock --verify` proves it), so an addon is drawn on top of the approved outfit and never redraws it.
- **Head addons:** run the motion check on the walk (`construct.py motion ... --kind biped`) to see that a head addon follows the head (the crown region).
- **Jay's notes:** send him the marking page (`studio.py mark <name> --serve`) when a note is vague.

## Riding (the pose a class outfit needs on a mount)

Jay, 2026-12-11, on the first in-game pictures of the Fell Pony: "the test character is standing on in the horse, not
riding it." Found the same day, and how it is fixed:

**How the client draws a rider** (OTClient Redemption, the same as Tibia's own client):
1. The mount is drawn first, at the creature's tile, moved up-left by the mount's own shift (ours and Tibia's mounts: none).
2. The outfit is drawn on top of it, always: the whole rider covers the mount wherever they overlap, in every
   direction. It is moved up-left by the outfit's shift (8, 8 for ours and for Tibia's people), so a pixel (x, y) on
   the rider's canvas lies over pixel (x - 8, y - 8) of the mount's.
3. Which outfit frames: an outfit holds two poses, on foot and riding (the file's "pattern depth" of 2). Mounted, the
   client takes the second. **An outfit with only one pose is drawn in its walking frames on top of the mount.**
   That was ours: looks 2001 to 2008 had no riding frames at all. The offsets were right.
4. There is no clipping and nothing of the mount is ever drawn in front of the rider. So what the mount must hide
   (the far leg) is left out of the riding frames, and the rider is placed where the mount's head and neck are not.

**How Tibia's own outfit rides** (outfit 128, measured for its boxes only): the figure is crouched small (about 29 by
31 px against 33 by 37 standing), leaning forward, one leg hanging to a boot at the mount's belly line; it sits well
back on a horse facing east and well forward on one facing west, and its walk frames barely differ from its standing one.

**Our rule**
- The riding pose is built on top of the approved outfit, never beside it: the approved model is posed with its legs
  astride and nothing else moved (`"ride"` in `art/models/humanoid.py`; `art/models/<name>_ride.py`), and every pixel
  the pose did not move is taken from the approved standing frame, hand touch-ups and all (`art/studio/vanguard_ride/ride.py`).
- **Folded, not hanging** (the lead, 2026-12-11, sending back a first pose that "reads as a standing figure laid over
  the pony"): the ankles are set high and forward so the thigh lies along the saddle and the lower leg is short
  against the mount's side; shield and sword are carried up at the body. Nothing of the rider hangs to hoof height.
- **South and north are east and west turned about the diagonal**, exactly as the mount's are. Tibia's own riding
  outfit is built that way (outfit 128: pixel for pixel in all nine frames), and it is what puts the rider on the same
  spot of the animal in every direction. Never pose south and north separately.
- The seat (`SEAT` in `ride.py`, east and west only) is set with the numbers of
  `python art/workbench/stage.py seat --mount ours:<mount> --rider ours:<outfit>`: the rider's height above the back,
  his reach below it and past the belly line, and where he sits along the body, ours beside Tibia's 128 on 435
  (east: 7 above, 23 below, +5 past the belly line; west: 13, 19, +3), with a 6x close-up of the four directions.
- The rider goes up and down with the mount's back through the walk; the legs do not step.
- Addons ride along above the legs (`art/output/<name>_a<k>/ride`).
- Packed as the outfit's second pose by `tools/make_creature_sheets.py` (any look with an `art/output/<name>/ride`
  folder) and written into the client's files by `tools/install_effects.py`.
- Never shown to Jay, in game or on a sheet, until `python art/workbench/stage.py show --mount ours:<mount> --rider
  ours:<outfit>` shows the rider seated in all four directions; then the same in the client.
- Done so far: the male Vanguard (2001). The other seven looks still stand.
- **Reins belong to the mount, and end at one hand point (lead, 2026-12-26, after the Vanguard's reins, drawn to the
  pony's bridle, flew over the Crowned Calf's head).** A riding pose carries no reins of its own. Both of the rider's
  hands close, one above the other, on ONE fixed point in the rider's frame: `HAND = (36, 34)` facing east
  (`art/sketches/hl18_rider_upright.py`), between the two gauntlets. Every mount's tack carries its own reins, two
  straps from its bridle or halter to that point as it falls when the rider is seated on that mount, drawn over the
  mount and under the rider. A new riding pose of any class puts its hands on the same point; a new mount draws its
  reins to it. Other directions get their own hand point when those views are drawn.
- **The hand points in the other directions (measured 2026-12-26 from Tibia's rider 131 on horse 392, standing
  frame, in the rider's own 64 x 64 frame as the mount stage lays it; read by eye from the frames at 8x, good to
  about 2 px).** Where Tibia's two hands meet on the reins: east (36, 38); south (37, 35), the hands side by side at
  x 33 and 41 with the reins running straight down from between them to the horse's head; west (27, 36), the hands
  one above the other at y 33 and 39; north (37, 26), the hands side by side at x 33 and 40 with the reins running
  up to the head. Our Vanguard's east point, (36, 34), sits 4 px above Tibia's because his arms are drawn higher on
  the chest. Until his south, west and north riding views are drawn (they wait for Jay's yes), tack is drawn to
  Tibia's points moved up the same 4 px: south (37, 31), west (27, 32), north (37, 22). The art session corrects
  these lines when those views exist; a mount's reins are then moved to the corrected point, never the hands.
