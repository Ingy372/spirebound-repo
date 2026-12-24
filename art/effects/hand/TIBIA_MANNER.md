# How Tibia draws a missile and a hit (measured 2026-12-24)

Jay, 2026-12-24, on our first spell looks and weapon roughs: "it looks like its from another game". These are the
measured rules ours are drawn to from now on. Measure again any time with
`python art/effects/hand/tibia_measure.py` (Tibia's) and `python art/effects/hand/tibia_measure.py ours` (ours);
its pictures hold stock sprites and stay under `.local/review/tools/fxview/`.

What we got wrong the first time: ours were a third of the size, flat (two fat tones inside a heavy dark line)
and, for the hits, tucked low on the tile. That chunky, heavily outlined look is what read as another game.

## Missiles (one tile, 32 x 32, nine directions)

| | Tibia's | Ours, first try | Rule |
|---|---|---|---|
| Size of a spell missile (fire, energy, ice, earth) | 22 to 32 px long, 15 to 29 px across, 220 to 520 px drawn | 21 to 25 px long, 8 px across, 75 to 120 px | Fill most of the tile: 24 to 28 px long, 14 to 20 px across, 180 px or more |
| Size of an arrow or bolt | arrow 25 x 7 px (99 px drawn), bolt 20 x 6 | 25 x 9 with a 4 px shaft | Thin: a shaft of two wood pixels inside the line, 26 x 8 |
| The line round it | wood and iron: one pixel of pure black. Fire and energy: one pixel of the darkest tone of their own colour. Ice and light: no dark line at all, the rim is pale | a 1 to 2 px dark line on everything | One pixel only. Near-black on solid things, the colour's own darkest tone on fire, lightning and plants |
| Tones | fire 6 colours; the others 30 to 400 (smooth steps from a lit point) | 4 or 5, in two flat areas | Five or six tones in thin bands from one hot or lit point, brightest off-centre |
| See-through pixels | none | none | none |
| Shape | a body with a point of light, a tail or shed particles behind (1 to 3 px) | a flat lozenge | A clear head, a tail, two or three shed bits |

## Hits (one tile; drawn in the middle of the tile)

| | Tibia's | Ours, first try | Rule |
|---|---|---|---|
| Frames | 6 to 12 (fire attack 8, purple spark 6, hit area 8, blood 6, poff 8, ice attack 12) | 5 or 6 | 6 to 8 |
| Size at its biggest | 24 to 29 px across and high (the big ones, ice attack and hit by fire, 40 to 55) | 22 x 15, in the bottom third of the tile | 24 to 28 px, centred on the tile |
| How it grows | two to four frames up to the peak, which is in the middle of the strip | peak in the second frame | Peak in frame 3 or 4 |
| How it ends | two to four frames: the shape lets go of its centre, breaks into pieces that move outward, then a few 1 to 3 px bits | one frame of bits | Three frames: let go, break, bits |
| Tones and line | 4 to 8 colours at the peak (the painted ones far more); one pixel of the colour's darkest tone | 4 flat tones, heavy line | As for missiles |
| Thin lines | lightning and sparkle rays are 1 px wide | 2 px and up | Jay's own rule (STYLE_BOOK, spell_effects_by_hand) still forbids anything thinner than 2 px and any lone speck, so ours stop at 2 px: a coloured line with its dark line makes 3 to 4 |

## What stays ours

Our own colours and shapes, never Tibia's pixels: the ember bolt is orange-gold with a licking tail (Tibia's fire
is a red teardrop), the violet spark is a zigzag fork (Tibia's energy is pink rings), the ice shard is one cut
crystal (Tibia's is a spray), the thorn is a single bramble claw.

A hit that plays under a rank look: the rank look is delayed (`SECOND_LOOK_MS` and the per-spell delays), so the
hit no longer needs to be small and low; it is drawn at Tibia's size.

## Showing Jay

Jay, 2026-12-24: "i need to see gifs of all spells happening in game. cant judge well from a still image." Nothing
goes to Jay as a still strip. Every look is filmed in the game with `art/workbench/fxcap.py` on a test server (never
live), beside a film of today's look for the same spell, with one plain line saying what it is.
