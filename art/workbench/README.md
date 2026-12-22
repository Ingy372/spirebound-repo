# The pixel workbench (`art/workbench/bench.py`)

Exact reading and exact drawing of any sprite, one pixel at a time (roadmap WB1; design
`docs/superpowers/specs/2026-12-06-pixel-workbench-design.md`). The Blender pipeline still makes the body, the pose,
the four directions and every frame; the workbench does the last tenth by hand, keeps those hand edits as a layer
that every render puts back, and refuses edits that break the art rules. Every art session reads
`art/STYLE_BOOK.md` first.

Runs on Windows Python with Pillow and numpy. Every command: `python art/workbench/bench.py <command> ...`.
Pictures for the session to look at go to `.local/bench/<name>/` (local only, never committed).

## The rules it keeps

- **No pixel of Tibia's art can get into ours.** Only `compare` reads `.local/artref`, for a picture and numbers.
  Every colour an edit writes is one of the sprite's own ramp colours (`art/pipeline/palette.json`) or an extra
  colour added with `palette add` and a reason. `copy` and `mirror` take pixels only from frames of the same sprite.
- **Nothing is applied blind.** Each edit remembers the pixels it was drawn over. After a render, if more than a
  fifth of them changed, the edit is left out and reported as stale with a picture (old beside new).
- **Frozen stays frozen.** A sprite in `art/APPROVED.txt` is refused unless `FORCE=1`, as `render.sh` does.
- **An edit that adds a fault is refused** unless its `--note` names the fault (see `lint`).

## Reading

`grid <name> <frame> [--region x y w h | --full]` prints a frame as text. Each pixel is two characters: a letter
for the **part** (from the sprite's ramps; the render's id pass breaks ties when two parts share a colour) and a
digit for the **tone** in that part's ramp (0 = darkest). `..` is empty, `##` the outline, `??` a colour that is in
none of the sprite's ramps, `+0`, `+1`... extra colours added with `palette add`. Rulers give every pixel its x and
y; the legend under the grid names each code, its part, its colour and how many pixels use it. Without `--region`
it shows the figure with one empty pixel round it. Sprites with no part ramps (some icons, effects) get palette
numbers (`00`, `01`... darkest first) instead.

`show <name> <frame> [--region ...]` writes the same frame at 12 times size with grid lines and the same rulers
(blue lines every 8 pixels), to `.local/bench/<name>/show_<frame>.png`.

## Drawing

```
python art/workbench/bench.py edit <name> --frames <which> [--anchor <part>] [--from <frame>]
       (--ops ops.json | --op '{"op": "set", ...}' (repeatable) | --grid edited_grid.txt) --note "why"
```

- `--frames`: one frame (`S_3`), a list (`S_1,S_2`), a whole direction (`S`, every frame 0-8), several (`S,E`),
  or `all`.
- Colours (`"c"`, `"from"`, `"to"`, `"fill"`): a grid code (`s5`), a part and tone (`skin:5`, or
  `{"part": "skin", "tone": 5}`), `outline`, `empty` / `..`, or an extra colour (`+0`).
- Coordinates are the grid's x and y.
- **Anchored edits** (`--anchor head`): the coordinates you give are read from the grid of the first frame in
  `--frames` (or of `--from`), and stored as an offset from the anchor part's top-left pixel in each frame. So a face
  drawn once lands on the head in every frame of the walk, and stays on it when the model moves the head.

The operations (a JSON list for `--ops`, or one object per `--op`):

| op | fields | what it does |
|---|---|---|
| `set` | `x y c` | one pixel |
| `line` | `x0 y0 x1 y1 c` | a straight pixel line |
| `rect` | `x y w h c [fill: false]` | a filled rectangle (or just its border) |
| `fill` | `x y c` | flood fill: every touching pixel of the same colour |
| `replace` | `x y w h from to` | one colour by another inside a region |
| `shift` | `x y w h dx dy [fill]` | move a region by whole pixels (what it leaves behind becomes `fill`, default empty) |
| `copy` | `from x y w h to_x to_y [with_empty]` | pixels from another frame of the same sprite (`"from": "S_3"`), empty pixels skipped unless `with_empty` |
| `mirror` | `from [x y w h] [dx dy]` | east onto west or west onto east (`"from": "E"` on a `W_` frame): the whole figure, or a region of it, lined up on the figure's box |
| `erase` | `x y [w h]` | make pixels empty |

`--grid edited_grid.txt`: print a grid to a file, change the codes you want in a text editor, and give it back:
every changed cell becomes a `set`. The cleanest way to draw a small shape exactly.

`undo <name>` removes the last edit. `history <name>` lists every edit (anchor, frames, operations, note), marks
stale ones, and lists the extra colours.

## The touch-up layer

Edits live in `art/touchups/<name>.json` (in git: our own work). The frames as rendered are kept in
`art/output/<name>/bench_base/`, and `art/output/<name>/bench_state.json` remembers which frames the bench wrote,
so the bench can tell its own output from a fresh render. `art/pipeline/render.sh` ends with
`bench.py apply <name>`: every render puts the touch-ups back on top, rewrites the frames, the sheet and the walk
loops, and reports any stale edit (`STALE edit 3 on S_4 ... NOT applied (picture: ...)`): look at the picture, then
redo the edit on the new render or `undo` it. A sprite with no touch-ups is untouched by `apply`.

## Comparing and checking

- `compare <name> [--ref ref_knight.png]`: ours beside a reference from `.local/artref` (made by
  `tools/art_refs.py`, never committed) at 6x on grey, and the outfit review's numbers side by side
  (`docs/reviews/class-outfits-art-review-2026-12-06.md`): pixels covered facing south, width, colour strength,
  outline share, walk change per direction; plus our tones per part and whether a face reads facing south.
  Default reference: the `ref` in the sprite's `meta.json`.
- `motion <name> <dir>`: for each pair of neighbouring walk frames, the pixels that appeared, vanished, were
  recoloured and stayed, and the share of the figure that changed (Tibia's outfits: 57 to 63%); names any part that
  jumps 3 pixels or more in one step, or never moves at all. Picture: grey stayed, green appeared, red vanished,
  yellow recoloured.
- `sheet <name>`: the sheet on plain grey (3x) and 4x walk loops per direction and all four together, for Jay
  (our art only; the lead session looks first).
- `lint <name> [--strict]`: the guard. Fault names (also the words an edit's `--note` uses to say a fault is meant):
  - `stray`: a lone pixel with no neighbour of its part (eyes, noses and thin parts are allowed);
  - `gap`: a light pixel on the edge of the figure, where the dark outline is open;
  - `off-ramp`: a colour in none of the sprite's ramps; `tones`: more tones in a part than the finish allows
    (4 for the pixel finish);
  - `crossing`: an arm, leg, hand or boot touching the body (or the other side's limb) with no dark line between;
  - `mirror`: east and west views that disagree on more than 15% of the figure part by part;
  - `outline`: a hand edit that changed the figure's outline (allowed, but the note must say so).
  `edit` checks the frames it touches before and after and refuses new faults its note does not name; `apply`
  prints a short count. `"lint": {...}` in a touch-up file can set `max_tones`, `mirror_share`, and lists of parts
  that may be `stray_ok`, `gap_ok` or `tones_ok`.

## Tone smoothing (`smooth`)

```
python art/workbench/bench.py smooth <name> --parts body,neck,muscle --strength 0.5 [--frames all] [--gradient 1.5]
       [--light -1 -1] [--dither none|edges] [--include-edge] [--apply --note "why"]
```

Turns flat shaded planes of the chosen parts into Tibia-like gradients. Each pixel of those parts whose colour is a
tone of its own part's ramp moves toward the average tone around it (inside the chosen parts) plus a slope along the
light (`--gradient` tones across the parts, lighter toward `--light`, default from the upper left), by `--strength`
(0 to 1). Hard steps between flat planes soften into more steps. Tones come only from each part's own ramp. Never
touched: the outline, other parts, colours outside the ramps, and (unless `--include-edge`) the figure's edge pixels.
The slope is measured on the parts' own box and the window is the same everywhere, so the walk does not flicker.
`--dither edges` puts a 2x2 checker only where the new value falls half-way between two tones on a wide plane (never
next to another part or the edge), anchored to the parts' corner so it moves with the body; `none` rounds and folds
back any lone tone. Light from the upper left, the window and the checker are all symmetric about the diagonal, so a
sprite whose south view is its east view turned (art/QUADRUPED_RULES.md) keeps that after smoothing.

It never runs on a guess: the parts and the strength are required, and without `--apply` it only writes
`.local/bench/<name>/smooth_preview.png` (before | after at 6x, stand and walk frame 3 of each direction, with the
number of changed pixels) and prints the tones each part now uses. `--apply --note "why"` stores it as a normal
touch-up (`undo`, `history` and `apply` work as for any edit); the note is extended to name the extra tones for the
lint. A stored smoothing is worked out again from the new pixels after every render, so it is not a blind paste and
is not reported as stale when the model changes.

## Colours and the style book

- `palette add <name> <rrggbb> --reason "why" [--part skin]`: a new colour for this sprite only, stored in its
  touch-up file as `+0`, `+1`... A reason is required, so the colour count cannot creep.
- `book add <entry> --sprite <name> --edits 3,4 --rule "one sentence" --jay "his words" [--piece] [--frames S_0,E_0]`:
  only for what Jay approved. Writes `art/stylebook/<entry>/` (before and after at 6x and game size, our art only,
  and `entry.json` with the operations) and adds the entry to `art/STYLE_BOOK.md`. `--piece` makes it a placeable
  piece; a piece must be anchored.
- `book list`: every entry, piece or lesson, with its rule and Jay's words.
- `book use <entry> <name> --note "why" [--frames S]`: place an approved piece on another figure, by part name and
  tone, anchored the same way, checked by the lint like any edit.

## Self-test

`python art/workbench/bench.py selftest` builds small made-up sprites in a temporary folder and checks: the grid
round trip on every frame, every operation, anchoring through the walk and through 1 and 2 pixel moves of the
model, survival of a re-render, stale detection with its picture, each lint fault when planted, the refusal of an
edit that adds an unnamed fault, the frozen refusal, colours only from the ramps, the style book, and that no edit,
apply, undo, book or grid path opens anything in `.local/artref`. It must print ALL PASS.

## Worked example (2026-12-06, on a copy of the Climbers' Monument)

A real, unfrozen sprite: `art/models/monument.py`, copied to a test name (`bench_demo`) so the real one was not
re-rendered. Rendered with `sh art/pipeline/render.sh bench_demo` (the bench said `no touch-ups for bench_demo`).

1. **Read.** `python art/workbench/bench.py grid bench_demo E_0 --region 20 16 8 9`:

   ```
     x| 20 21 22 23 24 25 26 27
    18| s4 s4 s1 ## g1 ## S1 S1
    19| s4 s4 s1 ## g1 g1 ## S1
    20| s4 s4 s1 ## g2 g1 g0 ##
    21| s4 s4 s1 ## g2 g1 g0 ##
    22| s4 s4 s1 s1 ## g0 g0 ##
   legend:
     g0  gem tone 0    #0a286e      s1  step tone 1   #3c3c42
     g1  gem tone 1    #184793      s4  step tone 4   #7e7e86
     g2  gem tone 2    #2767b8      S1  stone tone 1  #4c4f57
   ```
   The blue crystal is the `g` part; pixel (24, 20) is gem tone 2.
2. **Edit.** A glint on the crystal, anchored to it:
   `python art/workbench/bench.py edit bench_demo --frames E_0 --anchor gem --op '{"op":"set","x":24,"y":20,"c":"g6"}' --note "a glint on the crystal"`
   gave `edit 1 stored in art/touchups/bench_demo.json and drawn on 1 frame(s): E_0`. The grid now reads
   `20| s4 s4 s1 ## g6 g1 g0 ##`. The stored edit is `{"op": "set", "x": 0, "y": 2, "c": "gem:6"}` (measured from
   the crystal's top-left pixel) with the 3x3 patch of pixels it was drawn over.
3. **Re-render.** `sh art/pipeline/render.sh bench_demo` rendered from Blender again and ended with
   `bench: 1 touch-up(s) put back on bench_demo after a new render`; the grid still reads
   `20| s4 s4 s1 ## g6 g1 g0 ##`. The hand edit survived the render.
4. **Model changed.** The crystal was moved lower in the copy's model and rendered again. The new crystal is shaded
   differently, so the bench did not paste the glint blind: `STALE edit 1 on E_0: 2 of 9 pixels under it changed --
   NOT applied (picture: .local/bench/bench_demo/stale_edit1_E_0.png)`, with the old and new pixels side by side.
   The session then redoes the glint on the new crystal or undoes it.

The test copy and its files were deleted afterwards.

## The construction study (`art/workbench/construct.py`) and the mount stage (`art/workbench/stage.py`)

Two measuring tools added for mounts and creatures (Jay, 2026-12-08, after the Fell Pony: "if we need ANY tools to
help dial in accuracy in creating these sprites, animations or anything else. we should build them"). Both write only
under `.local/review/tools/` (their pictures can hold Tibia's sprites, which are for comparison only and never
committed), refuse any other folder, and give numbers as **information for the artist, never a pass or a fail**.

A *look* is `tibia:392` (any look id in the client files on this PC), `tibia:128:mounted` (an outfit's riding pose),
`ours:fell_pony` (our render), `ours:fell_pony@HEAD` or `ours:fell_pony@<commit>` (our render as committed then: study
a sprite another session is reworking without touching its files), or `sheet:path.png` (a 9 x 4 sheet, rows N E S W).

**Construction study.** `python art/workbench/construct.py study <look>` and
`python art/workbench/construct.py compare <ours> <reference> [<reference> ...]`. For each view and every frame:

- the outline box, width to height, pixels covered, and `silhouette.png` (every frame black on white: the readability test);
- the masses: the thick core (body, and the head: through a narrow neck, or else the front quarter of the core along
  the facing) and the thin parts it leaves (legs reaching below the body, top = mane, ears or horns, tail behind,
  front bits), each with its box, share of the figure and tones, and how they stack top to bottom facing S and N;
- the feet in every walk frame (red dot down, blue lifted), fore to hind spacing as a share of body length, how far the
  fore and hind feet travel through the walk, how much the top bobs, and the share of pixels that change per frame;
- colours grouped by clustering (no part tags, so ours and Tibia's are measured the same way), outline share and
  darkness, highlight share, and lone pixels (a colour group no neighbour shares; the brightest pixel around, a glint
  or an eye, is not counted);
- the value check: the brightness range the figure uses (5th to 95th percentile), the body's own light range, how
  much brighter the body's side toward the light (upper left) is than the side away from it, and surface detail (how
  far a pixel's brightness differs from its neighbours'); `compare` adds `compare_grey.png` (every view's stand frame in
  grey, ours beside each reference, with brightness histograms) and words the differences ("it uses 6% to 72% of the
  brightness range; the reference 0% to 52%");
- near and far feet (side views): along the figure's bottom edge, feet standing close together are paired, and the
  higher (far) foot's offset from the lower (near) one is measured (px up, px left), with how far apart the standing
  feet's ground lines are in the stand frame. Only feet within 8 px of the lowest count, so a lifted foot is not taken
  for a far one, and only pairs the silhouette shows can be measured (the number of pairs is given). Compare names it
  when ours stands on one ground line (a side profile) while the reference's far feet are raised, and otherwise lists
  the difference. Measured on Tibia's horses: where a pair shows, their far feet stand about 1 px higher;
- whether the S view is the E view turned about the diagonal (and N the W view), printed as "south = east turned
about the diagonal: yes" or "no, N pixels differ". Run it on our sprites too: the pipeline builds them that way now
(DIAGONAL_VIEWS). **Every Tibia look tested
  (horses, wolves, a demon, the citizen) is 100%:** in Tibia's view height runs up the diagonal, so one drawing
  serves two directions.

**Leg poses** (four-legged looks, side views; Jay, 2026-12-08: "there are a lot of details with which way the leg
needs to be bent as it moving. sometimes its bent in awkward angles and throws it off"). In every east and west frame
each leg is traced from where it comes out of the body's outline down to the foot (row by row, the thin runs under the
body), fitted with one to three straight segments, and recorded in `legs.json`: each segment's angle (degrees from
straight down, plus = toward the way it faces), each joint (knee or hock, then fetlock) with which way it points
(forward, backward, or straight under 12 degrees) and how far it bends, whether the foot is down, and the hoof's
direction. Fore and hind are told apart by the widest gap between the feet; near and far by which foot is lower.
`leg_chart.png` draws every frame with each leg in its own colour (red near fore, orange far fore, blue near hind,
cyan far hind), its segments, and its joints (white = points forward, black = backward); `compare` puts ours in one
row and each reference under it. Compare then lists, once per finding with all its frames: a joint bending the other
way from the reference (in every frame it is traced, or in the matching frame of the step, lined up by where the
fore feet are), a joint bending further than the reference ever does, and a joint that stays straight where the
reference folds. Legs are compared within their group (fore with fore, hind with hind), since a knee or hock bends the
same way on the near and far leg. Where legs run into each other or one hides the other, it says so ("only one fore
leg could be traced ...", "runs into another leg at y 53: traced only that far") and does not guess. The upper leg
inside the body's mass is not seen, and the number of reference frames behind each finding is given: few frames means
weak evidence.

`study` writes `study.png` (every frame at 4x with the boxes and feet drawn on), `silhouette.png`, `study.json`,
`leg_chart.png` and `legs.json`.
`compare` writes the same per look, `compare.png` (stand, walk 2, walk 4 of each look side by side), `leg_chart.png`, and
`compare.txt`/`compare.json`: every departure in plain words, largest first, e.g. "facing W: hind feet stand 41% of
body length behind the fore feet; the reference 52%". Hand-drawn texture makes many colours and lone pixels, so
those count for less in the order than shape, feet and motion.

**Motion check** (Jay, 2026-12-08, sending back a walk in which only the legs moved: "everything moves on the horse in
tibias image. the ears move, snout moves, head bobs as it walks, tail sways"). No session can watch a GIF play, so
no walk goes to the lead or to Jay without this strip and its list:
`python art/workbench/construct.py motion ours:<name> tibia:<id> [--view E|N|S|W|all] [--kind auto|quadruped|biped]
[--regions boxes.json]`.
- `motion_<view>.png`: one row per look. The first cell is the standing frame with its regions boxed. Then come stand
  to walk frame 1, each walk frame over the one before at half strength, and the last back to frame 1. Changed
  pixels are tinted: red new, blue gone, faint yellow recoloured.
- The regions are cut from the standing frame by fixed shares of the outline, so ours and the reference are cut the
  same way.
  - Four-legged side view: head (front third, top 42 %), muzzle, ears, mane and neck, back line, croup, tail (rear
    15 %), fore legs and hind legs (bottom 30 %).
  - Two-legged figure: head, crown (the top of the head, where a head addon sits), torso, front and back arm, cloak,
    left and right leg.
  - Facing south or north, a four-legged figure is cut by its masses.
  - `--regions` takes hand-set boxes on our standing frame for anything the shares miss.
- Each region is followed with the shift that fits it best from frame to frame, plus the share of its pixels that
  still differ after that shift (a change of shape: an ear turning, a tail bending). The back line is followed by its
  top edge.
- `motion.txt` lists, largest first:
  - regions that move in the reference and stand still or move less in ours;
  - regions that move in both by different amounts;
  - pops: a region jumping more than 2 px between two frames, one line per pair of frames naming every region that
    jumps;
  - planted hooves that slide forward or jump (feet are matched by position, so read these beside the strip);
  - how much changes from the stand to walk frame 1, and any region that jumps there.
  It ends with every region's offsets frame by frame, for both looks.
- Limbs swing and change shape, so legs and arms are compared by change of shape only, never by box shift.
- First real use, the Fell Pony's east walk (`fell_pony_cam`) against the brown horse (435):
  - The head, muzzle, ears, mane, back, croup and tail all move in time with Tibia's (high in frame 1, low in frame 3).
  - Ours drops 3 px in one step between frames 4 and 5 and between 8 and 1, where Tibia eases down over two frames.

**Angle check** (Jay, three times on the pony's camera, last "it looks higher from tibias horse image"):
`python art/workbench/construct.py angle ours:<name> tibia:<id>`. Per view, on the standing frame:
- **Back line and belly:** read straight off the columns of the barrel (22–50 % of the width from the rear, clear of
  neck and tail). There a side view shows daylight under the body, and the first run of each column is the body.
- **Lit top band:** how many rows below the back line stay lit before the body darkens most steeply (the
  terminator). A step under 6 levels counts as no top plane drawn.
- **Upper against lower half:** how much lighter the upper half of the body is than the lower half.
- **Leg against body depth:** visible leg length against body depth.
- **Head height:** the head top's height over the back line.
- **Height to length:** the figure's height against its length.
- **Far feet:** how far up and to the side the far feet sit, over every frame.
- **Facing south or north:** only the upper/lower light and height to length are measured (back, belly and legs
  overlap end-on).

`angle.png` draws the lines (cyan back, yellow end of the lit band, blue belly, orange ground, pink head top) for both
looks. `angle.txt` words each difference, largest first, e.g. "ours shows 31% lit top band, the horse 18%: reads as
seen from higher". Where one look draws no top plane at all (Tibia's brown horse is one tone from back to belly), it
says so rather than give a share. Both checks write only under `.local/review/tools/construct/`.

**Mount stage.** `python art/workbench/stage.py show --mount <look> [--rider placeholder|none|tibia:128|ours:<outfit>]
[--ref-mount tibia:392] [--ref-rider tibia:128] [--ground grass,road,dirt,highlands] [--scales 1,2,4] [--mount-shift X Y]`.
Draws the mount and rider as the client does (mount at the tile minus twice the mount's displacement, the rider's
riding pose at the tile minus the mount's displacement; checked against Tibia's War Horse with its citizen, who lands
on the saddle), on our map's own ground tiles, every direction, standing and every walk frame, at each scale:
`sheet_<ground>_<s>x.png` (ours on top, the Tibia mount and rider below at the same scale) and `walk_<ground>_<s>x.gif`.
The placeholder rider is a plain seated stand-in drawn inside the box a Tibia riding pose fills (measured once for its
box only), so it shows where any rider drawn to Tibia's rules would sit on our mount. Our outfits have no riding pose
yet: `ours:<outfit>` shows their standing frames and the sheet says so. `--rider none` shows the mount alone.

Self-tests (made-up sprites only): `python art/workbench/construct.py selftest` and
`python art/workbench/stage.py selftest` must print ALL PASS.

## The 2D puppet rig (`art/workbench/puppet.py`)

For creatures and mounts that read lumpy when rendered from a 3D model (the Fell Pony after five rounds: "rough in
comparison", legs "bent in awkward angles"): each body part is drawn ONCE as finished pixel art at final size, and a
rig poses it for every frame. Worked example: `art/puppets/puppet_demo/` (a plain test animal of simple shapes,
walking with timing seeded from Tibia's Horse 435).

A puppet is a folder `art/puppets/<name>/`:
- `parts/<part>.png`: one part each, drawn in the EAST view as seen in game (lean included): without an outline
  when the rig uses skin groups (below), otherwise with its own closed dark outline. Names the seeder knows: `barrel` (the root), `neck`, `head`, `mane`, `forelock`, `tail`, and each leg
  as `<near|far>_<fore|hind>_<upper|lower|hoof>`; tack and anything else may be added.
- `parts/<part>@<deg>.png`: a hand-drawn replacement used when the part's angle on screen is within
  `replace_tolerance` (10) degrees of `<deg>`, turned only by the difference. Use it where turning looks bad (a folded leg).
- `parts_w/`: an optional WEST part set. Without it west is the east frame flipped, which is only a stand-in:
  Tibia's west is its own drawing (a flip of its east matches 48-60% on the horses, because the lean changes side).
- `rig.json`: per part `image`, `pivot` (the pixel it turns about), `parent`, `at` (where the pivot sits in the
  parent's image; the root uses `root_at` in the 64 px canvas), `z` (draw order, higher on top: far legs under the
  barrel, near legs over it), optional `rest` (the angle it is drawn at) and `darken` (far legs a tone darker from the
  near leg's image). Frames: `stand` and `walk` (8 entries), each `{"root": [dx, dy], "angles": {part: degrees}}`,
  angles relative to the parent, positive = counter-clockwise on screen (a hanging leg swings forward, a neck lifts).

**Outlines on the assembled figure (skin groups).** A closed outline on every part brings back seams between coat
parts (the rendered pony looked strung together), so a rig with `"groups"` draws the outline after the parts are put
together: `"groups": {"coat": {"parts": ["barrel", "neck", "head", "near_fore_upper", "near_hind_upper"],
"outline": [r, g, b]}, ...}`. Parts then come with no outline. The line goes on the figure's silhouette and wherever a
part in front meets a part of a DIFFERENT group behind it (a near lower leg over the upper, the barrel over the far
legs, the tail over the haunch, tack over the coat), in the front group's outline colour; parts of one group join with
no line. A part in no group is a group of its own (default colour `"outline"`). `"outline_side": "inside"` (default:
the line replaces the edge pixel, so the silhouette stays as drawn) or `"outside"` (the line is added next to it).
A part marked `"outline": "own"` (hair, ears drawn with their own line) is kept exactly as drawn and closed again after
turning. Because the line is drawn after every pose, turned parts stay outlined all round. Without `"groups"` every
part keeps its own outline (the first way).

Commands:
- `python art/workbench/puppet.py new <name>`: a starting rig.json. With a `parts.json` layout in the folder (the
  pony's drawing script writes one: each part's top-left `at` and its `pivot` in the standing east frame's canvas,
  and a back-to-front `order`) the rig is made from it: pivots, `at` points, parents (legs chained, neck and tail on
  the barrel, head on the neck, mane on the neck, forelock and ears on the head), draw order, and starting skin
  groups (coat = barrel, neck, head, near upper legs; hair = mane, forelock, tail; one group per remaining leg).
  Without one it guesses pivots from the images; then set pivots and `at` points by hand.
- `python art/workbench/puppet.py seed <name> --from tibia:435`: fills the leg parts' walk angles and the body's bob
  from the reference's traced legs (the construction study's leg view): angles and timing only, never pixels. A near
  leg missing in a frame borrows its group's other traced leg; the far leg runs half a step behind the near one; gaps
  are filled between neighbours. Other parts are left as they are. Adjust by hand afterwards.
- `python art/workbench/puppet.py build <name> [--out DIR]`: writes `art/output/<name>/` exactly like the Blender
  pipeline: `frames/<D>_<i>.png` (S = E turned and N = W turned about the diagonal), `passes/<D>_<i>_id|normal|depth.png`
  (the part map, so the workbench and check_creature.py see parts), `meta.json` (`diagonal_views`, `puppet`),
  `<name>_sheet.png` and the walk loops. It warns when the rig is STALE (a part image no longer the size the rig
  recorded when `new` made it, or a `parts.json` position or part that no longer matches the rig: re-run `new` and set
  the groups again; `view` prints the same), when west is a stand-in, or when a frame touches the canvas edge, and
  writes each part's colours to `art/puppets/<name>/ramps.json`.
- `python art/workbench/puppet.py palette <name>`: adds those colours to `art/pipeline/palette.json` as the
  puppet's own ramp set (check_creature.py needs one; it adds only its own entry).
- `python art/workbench/puppet.py view <name> [--ref tibia:435] [--bones]`: sheet and looping GIF at 1x and 4x under
  `.local/review/tools/puppet/<name>/`, ours above the reference frame by frame, the rig's bones drawn on the east
  view at 4x with `--bones`.

**Volume shading** (Jay, 2026-12-08, on the first hand-drawn pony frame: "tibias horse looks drawn but it somehow
has depth. the horse im seeing looks totally flat"):

```
python art/workbench/puppet.py shade <name> [--strength 0.7] [--roundness barrel=0.95 mane=0.2 ...]
       [--cast 0.22] [--depth 0.12] [--bounce 0.1] [--highlight 0.08] [--light -0.62 -0.78 0.75]
       [--height part=parts/<part>.height.png ...] [--ref tibia:435] [--apply]
python art/workbench/puppet.py height-from <name> --render fell_pony:E_0
```

In every frame, after the parts are put together and before the outline is drawn:
- a height field per skin group (a group is one surface, so no seam of light where the neck meets the barrel): the
  group's whole outline inflated by its roundness (0 flat, 1 round; starting values by name: barrel, haunch and muzzle
  round, hair flat; `--roundness` per part or group), or a hand-painted grey height map per part (`--height`);
- light from Tibia's upper left: normals from the height, a core shadow just inside the edge facing away from the
  light with a thin bounce light on the rim itself, shadows cast by a front part of another group onto the part behind
  it (two pixels down and right of the near leg on the barrel, the jaw on the neck), far parts (z below the barrel)
  darker by `--depth`, a highlight on the top planes;
- each pixel keeps its drawn colour's hue and detail: the drawing's own smooth light is taken out and the volume's
  light put in, around the group's average brightness, and the nearest colour of the group's own palette is used, so
  hair strokes and markings stay and no colour is invented (`"widen"` in the rig's shading settings adds colours to a
  group's palette on purpose).
The same rules in every frame (parts land with consistent rounding), and south = east turned survives.
`shade` without `--apply` only writes `.local/review/tools/puppet/<name>/shade_preview.png` (east frames 0, 3, 6 and
the south stand: before, after, both in grey, and the reference in grey with `--ref`) and prints the brightness used;
`--apply` saves the settings in rig.json under `"shading"`, so every build repeats them.
`height-from` cuts a render's depth pass into per-part height maps (lined up by the figure's box, the overlap
reported: useful only where the render stands like the drawing).

Turning keeps pixel art clean: the part is enlarged 8x with Scale2x (three passes, so diagonal edges stay crisp),
turned by point sampling the enlarged copy (RotSprite's method), so every pixel is one of the part's own colours and
nothing is blended; then the turned part's edge is set to its outline colour, so the outline stays closed.
The output works unchanged with `construct.py`, `stage.py` and `bench.py`. `check_creature.py` also wants
`art/models/<name>.py` for its SIGNATURE and CHECK lines; a puppet without one needs a two-line stub there.
`python art/workbench/puppet.py selftest` must print ALL PASS.

## The camera tool (`art/workbench/camera.py`)

Jay, four times on the Fell Pony: "the camera angle is wrong", "still off", "it looks higher from tibias horse
image". The camera tool answers this in numbers. For a kind of creature, it says what Tibia's camera does, and what a
body of our proportions looks like through it. Design: `docs/superpowers/specs/2026-12-08-sprite-studio-and-camera-tool-design.md`.

**How the tool models Tibia's camera.**
- Tibia's south view is its east view turned about the diagonal, and north is west turned. No single real camera can
  do that, so a camera is fitted to the two side views and south and north are made from them by the same turn.
- Each side view's camera has:
  - a tilt (how far it looks down);
  - a turn (how far round toward the creature's front or rump it sits);
  - a shear (how far height leans sideways on the screen, a drawing cheat);
  - a scale (pixels per body length).

**The commands.**
- `camera.py fit tibia:<id> --body quadruped [--name horse] [--frames 0,3,7]` fits a block figure to several frames at
  once: one body and one camera, with a leg pose per frame.
  - The block figure is a torso, neck, head, four legs and a tail. Its torso width is held at 0.8 of its depth.
  - The fit is held to the far feet the construction study measures.
  - It also reports how well the outline alone fits at 5, 20, 35 and 50 degrees down, and whether one physical camera
    fits both side views.
  - It saves `art/workbench/cameras/<name>.json` (numbers only) and `fit_<name>.png` (local: the block figure outlined
    over the Tibia look).
- `camera.py block <body> --camera <name> [--pose stand|walk:<n>] [--beside tibia:<id>]` draws our creature's block
  figure through the camera, in all four directions, as flat-toned underlays on the 64 canvas.
  - The body comes from `art/workbench/bodies/<body>.json`: lengths in torso lengths, girths, neck, head and tail
    angles.
  - Near limbs are light and far limbs dark. Red dots mark hips and feet; blue dots mark the neck, poll, muzzle and
    tail root.
  - The near and far feet's ground lines are dotted.
  - `block_sheet.png` puts it above the Tibia look.
- `camera.py check ours:<name> --camera <name> --body <body>` measures, on ours, on the Tibia look and on the
  underlay, over every frame:
  - the back line's slope;
  - the rump's height against the chest's;
  - the far feet;
  - height to length;
  - whether the tones light a top plane (the "seen from higher" look);
  - how much of ours a block figure seen through the camera covers.

**The horse camera** (`cameras/horse.json`, refitted 2026-12-09; the tilt is NOT settled):
- **Both Tibia horses (435 and 392), both side views:** about 60 degrees looking down (best tilts 50-70), but only if
  the horse is given a real horse's build (leg 0.9-1.4 times the chest depth; both fits land at 1.02).
- **Facing east:** turned about 20 degrees toward the rump, height leaning about 0.57 px left per px.
- **Facing west:** turned about 6 degrees, leaning 0.09.
- **Without that build,** the pixels cannot tell a high camera from a short-legged horse seen lower.
- **The profile is noisy** (one fit per tilt), so read it as about 60 +/- 10 degrees.
- **Jay's eye agrees with the high reading** (2026-12-09): "the tibian horse looks like its drawn more from a top view
  almost. 1 of its legs isnt visable. where as ours is drawn from a side view. every leg is visible."

**What settles the tilt, and what does not.**
- **The outline alone does not.** A block figure covers 80-83% of Tibia's outline at any tilt.
- **The far feet do not.** The first fit (2026-12-08) took the tilt from far feet about 1 px above the near feet and
  called the horse "nearly level". That was wrong: Tibia's far legs are mostly hidden behind the barrel, so the cue
  measured almost nothing.
- **South and north do not.** In Tibia they are east and west turned about the diagonal, pixel for pixel, so they show
  nothing new.
- **Free leg is the cue that works.** With drawn dark lines treated as gaps, Tibia's horses show only 26-29% of their
  height as leg below the body's mass: the barrel covers the leg tops, there is no belly line, and the far legs hide.
  Our ponies show 33-42% (four full legs under a belly line: a side view).
  - `fit` lines the block figure like a drawing and reads it the same way, and picks the tilt where both match.
  - Each view's profile and range are in the camera file.
- **Counting legs does not work.** Feathering and tone splits break legs into pieces, so the count is not fitted.
- **Not used:** where the mane and tail sit on the outline's top edge. The block figure has no mane, so this needs a
  mane on the figure first.

**What it means for drawing.**
- Draw from above and in front: one barrel that covers the leg tops, the near legs showing only below it, a far leg
  hidden, the back, mane and forehead seen from on top.
- The Fell Pony's body file follows the refitted horse, made a pony (`bodies/fell_pony.json`; real proportions in
  `fell_pony_real.json`).
- `block` draws a body smaller than the camera's scale when it would not fit the 64 canvas, and says so.
- `check` names the side-view fault in words, e.g. "ours shows 33% of its height as free leg below the body (all four
  legs in full under a belly line: a side view); tibia_435 shows 26%: its barrel covers the leg tops and hides the far
  legs (seen from above)".
- **Limits:** only the four-legged figure exists so far; a biped, crawler or flyer needs its own block figure.
  `python art/workbench/camera.py selftest` must print ALL PASS.

**The camera ladder** (Jay, 2026-12-09, after ten hand-drawn rounds drifted back to a side view: "we need to take a
different approach with creating mounts ... the side view is still too dominate"). The camera is picked by eye from
grey renders before anything is drawn. `python art/workbench/camera.py ladder [<model>] [--ref tibia:435,tibia:392]`:
- **What it renders:** one of our 3D models (default `fell_pony`, the art session's model in its own proportions),
  standing, flat grey with a light from above, at game size on the 64 canvas, placed like the pipeline's creatures.
  The renders come from Blender through `art/workbench/ladder_render.py` and take a few seconds.
- **The rungs:**
  - A to E: a tilted camera looking down 35, 45, 55, 65 and 75 degrees;
  - F to H: Tibia's oblique rule (seen from straight above, height pushed up and to the left by 0.5, 0.71 and 1.0).
- **The sheet:** `.local/review/tools/camera/ladder/<model>/ladder_sheet.png`, 4x on plain grey, holds Tibia's pixels
  and stays local. Tibia's horses facing east and south are at the top. Under each rung:
  - how much of the figure is top surface (from the render's surface directions);
  - the free-leg share (as `check` reads it);
  - how many legs show;
  - the outline overlap with each Tibia horse;
  - for south, how far it matches the rung's own east turned about the diagonal (Tibia's are identical).
  Numbers are also in `ladder.json`.
- **What the first ladder showed** (fell_pony, 2026-12-09):
  - Only the oblique rungs give a south view that is the east view turned (86-88%, against 32-69% for the tilted
    cameras), which is how Tibia's south views are made.
  - Rung G (height leaning 0.71) matches both Tibia horses' outlines best, 59% facing east and facing south.
  - The tilted cameras' south views are narrow front-on views that match Tibia's south only 24-32%.
  - The model still shows more free leg (0.33-0.34) than Tibia's horses (0.25-0.26): proportions, not camera.
- **Picking:** `camera.py ladder <model> --pick <rung> [--name horse] [--note "why"]` saves that rung as the kind's
  camera (`cameras/<name>.json`, numbers only; the earlier camera is kept under "previous"). It also writes the
  standing render as silhouette masks, `cameras/<name>_mask_<D>.png`: east and west as rendered, south and north as
  east and west turned.
  `block` and `check` draw through an oblique camera too.
- **The mount camera Jay picked** (2026-12-09: "i think these two are the closest to the camera angles"): rung C (tilted 55 degrees) facing east, rung G (oblique 0.71) facing south. West follows east and north follows south (`--pick E=C S=G`); his eye wins over the diagonal rule here, so the south mask is not the east mask turned.
  - **The pony's build:** the masks use a stocky pony sized per camera: `art/workbench/ladder/fell_pony_stocky.json`, ladder-only settings over the art session's model, passed with `--body-settings`; the model file is unchanged. Its `per_rung` part gives a rung its own size and head carriage.
    - Rung C (east and west): full body length, the neck rising above the back with the head up and forward, size 2.9: east 92% of Tibia's bulk and west 111%, free leg 0.24 and 0.26 (Tibia 0.26 and 0.29).
    - Rung G (south and north): the head and neck lower and shorter, body 0.9 as long, size 2.75, so north fits the canvas: south 89% and north 116%, free leg 0.26 and 0.15 (Tibia 0.18 and 0.15).
  - **The sheet and the feet:** `picked_sheet.png` shows Tibia's 435 in four directions above our four renders, with the masks and hooves marked. The hooves' positions are saved in the camera file (`feet`) for posing the walk.
  - **Near and far legs:** the ladder tells them apart by horizontal distance along the camera's view. The model's own depth rule turns every leg "far" under a steep camera.
- **In the studio:** `studio.py mask <name> --camera <name> [--budget 0.02]` lists every pixel of the standing frame
  drawn more than 1 px outside the silhouette (by box, with a picture), after lining the mask up within 6 px.
  - Once a camera is set, `export` refuses when a view is over budget.
  - `export --override "<why>"` sends it anyway and keeps the note in the project.

## The sprite studio (`art/workbench/studio.py`)

A sprite as a small project of layers, drawn and posed by commands and looked at through pictures, which is how the
art sessions work. Jay uses only the marking page.

A project lives in `art/studio/<name>/`:
- `project.json`: canvas, palette ramps, layers with part tags, pivots and z order, frames with a pose per layer, and
  the locks' proofs;
- `layers/<view>/<layer>.png`;
- `swaps/<view>/<layer>@<frame>.png`: a part's own drawing for one frame;
- `locks/<view>/<layer>.png`: approved pixels;
- `notes.json`: Jay's marks.

Undo history and previews stay in `.local/studio/<name>/`. South and north are east and west turned (Tibia's rule).

**Starting a project**
- `new <name>`: a blank project.
- `new <name> --from ours:<sprite>`: one of our finished sprites, split into layers by part using the pipeline's
  part-id pass. The layers must give back the frame exactly, and it says so.
- `new <name> --from-puppet <puppet>`: a puppet rig. Each part becomes a layer, and each walk frame's parts come in as
  swaps with the rig's exact pixels (the rig's turn and offset kept beside them).

**Drawing** (each command writes a preview, 8x with a grid beside game size, and prints how many pixels changed and
how many locked pixels refused)
- `px`, `line`, `rect`, `ellipse`, `fill` on `--layer` (and `--frame`, which draws on that frame's swap).
- Colours are `#rrggbb`, `<ramp>:<step>` or `clear`.
- `ramp <name> <ramp> --from "#hex"` makes clean steps from one colour: darker steps cooler, lighter ones warmer.
- `outline` draws one dark line round a layer, or round the whole figure with `--all`.
- `shade` lays a ramp over a part's own shape: lit from the upper left, a core shadow band, a little bounce light,
  the outline kept.
- `move`, `nudge`, `flip` and `turn` (the puppet rig's pixel-safe turn) act on a layer or on a `--box` of it.
- `lock` makes a layer's pixels (or a box of them) refuse paint, and prints a proof; `lock --verify` shows every
  locked pixel is as it was.
- `undo` steps back.

**Seeing**
- `view` (scale, grid, `--ground`, `--hide`).
- `onion`: the previous frame in blue and the next in red under the current one.
- `beside --ref tibia:<id>`: written under `.local` only.
- `sheet` and `gif`.
- `info`.

**Animating**
- `frame add|copy|time|pose|swap|unswap|delete`. A pose is an offset and a turn per layer about its pivot; `swap`
  bakes a part as posed into that frame's own drawing for cleaning by hand.
- `seed --ref tibia:<id>` gives walk frames the Tibia look's frame count and its head, mane, back and tail rise and
  fall, as offsets only. The look's leg angles are printed, and applied to layers tagged near_fore, far_fore,
  near_hind and far_hind.

**Out**
- `export <name> --to <sprite>` writes `art/output/<sprite>/` in the form the installers read. It refuses a folder
  another tool wrote unless `--force` is given.
- `check <name> --ref tibia:<id> [--camera horse --body <body>]` exports, then runs the construction study, the
  motion and angle checks and the camera check.

**The marking page**
- `mark <name> --serve` serves the page on port 8096, this PC only; `--tailscale` gives a secret phone address, like
  the approvals page, which links to it.
- Jay drags or taps to circle a spot, types a few words and saves.
- `notes <name>` prints each note, e.g. "#1 facing E frame 0, far_legs, x 46-56 y 44-52: 'looks broken'". Every
  studio command lists the open ones, and `notes --done <id> --fix "..."` closes one.

**The first project:** `art/studio/fell_pony`, round 6's standing frame in six layers, with the head and mane locked.
`python art/workbench/studio.py selftest` must print ALL PASS.

## The seam and proportion checker (`construct.py seams`, `construct.py poses`; code in `art/workbench/seams.py`)

Built 2026-12-22 after ten rounds of the Chime Hart's west view reached Jay with joins and a chest that did not
match ("examine the legs and chest and youi will see a clear ledge in the deers chest ... what can we do to improve
this pipeline"; he agreed to this tool: "Yes, go ahead"). No multi-view sprite goes to the lead or to Jay until it
prints RESULT: PASS.

`python art/workbench/construct.py seams <spec> [--against <approved>] [--base tibia:<id>] [--share 0.15]`, where a
spec is a frame (`.npy` or `.png`) or `ours:<name>[:D]` / `tibia:<id>[:D]` (all four standing frames without `:D`).
It writes `seams.txt` and `seams.png` (6x, red boxes for failures, yellow for spots to look at) under
`.local/review/tools/seams/<name>/`.
- **Ledges (fail):** on any of the four sides of the outline, a flat run of 5 or more pixels with open space beyond
  it, which ends in a wall 3 or more pixels deep: the shelf left where pasted parts meet. Notches (open space less
  than 3 deep, between antler tines) and a hoof's flat top near the ground are not counted. It finds the Chime Hart
  west v16's shelf at row 48, columns 22 to 30; v17, the approved east and all four of look 685's frames pass.
- **Tone seams (look, not a fail):** a straight line of 6 or more pixels where two tones of one colour meet with a
  clear step. Tibia's own frames have some (fringes, saddle edges), so these are for the eye.
- **Proportions against the approved view (fail):** a line per measure, in pixels:
  - collar to chest bottom, back line to chest bottom, chest front to saddle front, collar to saddle front (neck),
    head top above the back line;
  - legs showing (as `construct.py legs` counts them);
  - each marking by colour, in rows, widest width and pixels: the bib (biggest white), the saddle (biggest blue, or a
    big red one) and the collar (second blue).
  South and north are turned back about the diagonal first. A line fails beyond 15% or 2 px, whichever is larger,
  unless the Tibia base frames (`--base`) differ the same way, which it says. West v14 against the approved east:
  back line to chest bottom 21 against 15, and seven more lines.
- **Poses before a mount is started:** `construct.py poses tibia:<id>` says whether the four standing frames share
  one pose: body tilt (rearing), where the head is carried, legs gathered or stretched. It names the directions that
  differ and whether south and north are east and west turned. Look 685: east rears (+30 against +21 degrees) with
  the head a little higher; look 435: east stretched in a stride (feet 80% of the length apart) against west gathered
  (36%). Where they differ, an approved part is never carried to another direction as it is.
`python art/workbench/seams.py selftest` must print ALL PASS; it
uses made-up ponies, plus the Chime Hart frames in `.local/review/rebase/` when they are on this PC.
