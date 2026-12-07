# The four class outfits against real Tibia art (2026-12-06)

Asked by Jay: "when players examine floor 1. they should think to themselves 'damn..... i didnt know AI could do
something like this' please also examine artwork. specifically the art work of the 4 class outfits. we need them to
look as close to real tibia hand drawn art as we can. not just the outfit, the animations for it too."

## How it was done

The Vanguard, Ranger, Arcanist and Mystic base outfits (`art/output/<class>/frames/`) were put beside Tibia's own
knight, hunter, mage and druid outfits taken from the client files on Jay's PC, at six times size, standing in all
four directions and walking (all eight frames, facing south and east). Then both sets were measured the same way.
Comparison sheets (Jay's PC only, they contain Tibia's sprites and never go in git):
`.local/review/outfits_stand.png`, `.local/review/outfits_walk_S.png`, `.local/review/outfits_walk_E.png`.
Not covered: the female and male variants, the addons, NPCs and monsters, and how the outfits look in the running
client with player colours.

## The verdict

**Not yet.** Each class is easy to tell apart and the gear reads well, but beside Tibia's they look like small 3D
models turned into pixels, not like drawings. A Tibia veteran would see it at a glance. Two of the four (Arcanist and
Mystic) barely move when they walk.

## What was measured

| | Vanguard | Ranger | Arcanist | Mystic | Tibia (all four) |
|---|---|---|---|---|---|
| Size of the figure (pixels covered) | 728 | 613 | 732 | 873 | 598 to 638 |
| Width | 42 | 38 | 38 | 52 | 33 to 36 |
| How much changes from one walk frame to the next | 43% | 35% | 29% | 40% | 57 to 63% |
| Colour strength (0 to 1) | 0.51 | 0.51 | 0.74 | 0.39 | 0.50 to 0.92 |
| Dark outline all the way round | 100% | 92% | 94% | 91% | 98 to 100% |

So ours are bigger and wider than Tibia's (the Mystic by 40%), move about half as much when walking, and the Ranger
and Mystic are much duller in colour than their Tibia counterparts.

## What the eye sees (not measurable, but it is what players judge)

1. **Faces.** Tibia's figures have a clear face from the front: skin, two eyes, hair framing it. Ours: the Vanguard
   has one; the Ranger's is lost in the hood's shadow; the Arcanist's is dark with no features; the Mystic's head
   reads as a smooth beige oval.
2. **Arms, hands, legs and boots.** Tibia draws each limb as its own shape with a dark line where it crosses the
   body, and skin-coloured hands. Ours mostly melt into the torso; the two robed classes show no legs or feet at all.
3. **Shading.** Tibia uses a few flat tones per material placed pixel by pixel. Ours have soft gradients and a
   speckle of grain, which is the main thing that says "rendered".
4. **Shape.** Tibia's figures are compact and chunky. Ours are long: the Arcanist's robe is a tube with a scalloped
   hem, the Mystic is a pale cloud with leaf lumps and a long brown bar for a staff.
5. **The walk.** Tibia's legs clearly step apart and swap, the arms swing, capes and hair shift. Ours: the Vanguard
   and Ranger shuffle; the Arcanist and Mystic glide, with almost nothing changing between frames.
6. **What already works:** four different outlines, readable gear (shield and sword, bow, flame, staff), named
   details (trim, hems, clasps), and correct placement on the tile.

## What has to change

The models are fine as a starting point. The last step, turning the model into pixels, and the walk are what need
rebuilding. In `art/pipeline` and `art/models/humanoid.py`, for people first:

- **A1. Tibia's size and build.** The figure covers 590 to 650 pixels and is no wider than 37; a shorter body, a
  clearer head, robes cut shorter so shoes and a knee show.
- **A2. A pixel-art finish instead of a rendered one.** Three or four flat tones per material, no grain, no soft
  gradients; one unbroken dark outline; a dark line wherever a limb or garment crosses another; stray single pixels
  cleaned away.
- **A3. Faces and hands drawn, not rendered.** A small hand-made face for each direction (skin, two eyes, brow
  shadow, hair edge) and skin-coloured hands, stamped on in the right place, so every class has a readable face from
  the front and side.
- **A4. Stronger, truer colours** for the Ranger and Mystic, checked beside Tibia's on grass and on stone.
- **A5. A real walk.** Legs and boots that separate and swap, arms that swing with the hands showing, a one-pixel
  bob, a robe hem that swings open over the stepping knee, and cloak, hair and gear that lag a frame. Target: 55 to
  65% of the figure changes between frames, as in Tibia.
- **A6. The checker measures all of it** (`art/pipeline/check_creature.py` for people): size, width, outline,
  colour strength, face present facing south, and walk motion, each against the Tibia range above, so an outfit
  cannot be shown to Jay while it fails.
- **A7. The same for the other looks** once the four are approved: the eight male and female variants and the
  addons, then NPCs.

Jay judges the result: a sheet beside Tibia's and the walk loops on plain grey, then in the client.

## After this

Jay: "once we have these details nailed down, i want to start working on the premium shop and some of the special
effects players can purchase." The shop's outfits and effects are built with the same pipeline, so the finish above
must be right first.

## Correction (2026-12-06, later the same day)

Jay rejected the rebuild that followed this review: "The original design of what we had is still stronger than what is being made. It was more detailed even if the color scale wasn't exact. The color on them might be closer but it's lost a lot of detail."
He is right. Sections A1 (Tibia's size) and A2 (three or four flat tones) were the wrong prescription: shrinking the
figures and flattening their shading removed the detail that made the originals good. They are withdrawn. What
stands: A5 (a real walk, on the original designs with standing frames unchanged) and hand finishing of faces with
the pixel workbench on top of the originals. The measurements above are information, not targets.
