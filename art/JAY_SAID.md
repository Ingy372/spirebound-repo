# What Jay has sent back: the checklist every art piece is run against

Jay, 2026-12-08, asking for a quicker art workflow: "add the 4 free changes to our work flow." This is one of the four. Read it before starting any art, and go down it, line by line, before anything goes to the lead and again before anything goes from the lead to Jay. A piece that would earn one of these notes a second time is not sent.

When Jay sends something back, the lead adds his words here the same day, under the kind of fault, with the date and what fixed it. Approvals keep the full record (`approvals/items/`); this file keeps the lessons.

## The order of work (sketch first)

For anything Jay judges by eye (an outfit, an addon, a mount, a boss, a shop look): three rough sketches go to him first, south and east views at 3x, and he picks. Only his pick is finished into all views and walk frames. The three body addons he approved on 2026-12-08 were finished in every frame alongside three crowns he rejected; the sketches would have cost a tenth of that.

## Shape and camera

- "the camera angle is wrong for the pony. its still off." (twice, 2026-12-08) and later "it looks higher from tibias horse image." Match Tibia's camera for that kind of creature before drawing detail: run the angle check (`construct.py angle`) against the closest Tibia look and bring top-against-side and leg length within its range.
- "the south image is totally off, so is the north." South is east turned about the diagonal and north is west turned; never a separate invention.
- "it looks like the back legs come to close to the front?" Check where the feet land against the Tibia look.
- "its body looks good but legs and head are distorted." A new camera applied to the body must be applied to the head and legs in the same pass.

- **The answer to the camera question (2026-12-09, after nine rounds):** "the tibian horse looks like its drawn more from a top view almost. 1 of its legs isnt visable. where as ours is drawn from a side view. every leg is visible. this is one detail." Tibia's creatures are drawn from above and in front, not as a side elevation: the body is one mass that covers the tops of the legs, there is no belly line with four full legs hanging under it, a far leg is often hidden, the mane and back are seen from on top, the head shows its forehead. A side view with every leg in full is the fault, whatever a tool's numbers say. (The camera tool's first fit called the horse "nearly level": wrong; trust the eye on this until the tool is corrected.) When Jay says an angle is off and it is not clear which way, show him two rough sketches pushed in opposite directions rather than guessing.

- **A fresh drawing was still not enough (2026-12-09, on the from-above sketch):** "we need to take a different approach with creating mounts. we are on the same issue. the camera angle its being drawn from is still wrong. it looks like its drawn from a slight more of a top down view, but the side view is still too dominate." The camera is no longer left to the artist: Jay picks it from a ladder of grey 3D renders beside Tibia's horse (`camera.py ladder`), and the picked render is the silhouette the drawing must stay inside. No mount is drawn before the pick.

- **Jay's pick from the camera ladder (2026-12-09):** "i think these two are the closest to the camera angles": facing east, rung C (a camera tilted 55 degrees down: back and rump seen from on top, two legs in full); facing south, rung G (Tibia's slanted rule, height leaning 0.71). West follows east and north follows south. These outlines are the mount camera; drawings stay inside them (`studio.py mask`).

- **Staying inside the outline was not enough (2026-12-11, on the third-pass east frame):** "it drew there the same exact camera angle as the last ones youve sent me. the grey render does not match the angle of the horse on the right that was drawn." The outline matched the picked render to half a percent and the horse inside it was still a side view: an artist handed a silhouette fills it with the profile horse they know. From now on the inside comes from the render too: where each part sits and overlaps (the render's part map) and where the light falls (the render's shading) are taken from the picked render, pixel for pixel, and the hand work is finish on top (head, hair, hooves, outline, clean tone steps). A frame is compared with the render part by part, not only by outline, before the lead sees it.

- **The lift is right, the turn is not yet (2026-12-11, on the base built from the render):** "i think the lift on the camera is right but it needs to shift a little now. you can see 3 legs in the tibian horse and only 2 on ours." The 55 degree tilt of rung C stays. The camera (or the horse) turns a little about the upright axis until a third leg shows, as in Tibia's horse. A camera has two numbers, lift and turn: both are picked by Jay from renders before anything is drawn.
- **The turn is picked: T (2026-12-11, from the turn ladder):** "T is actually the closest from what i can see." T is the 55 degree lift, turned 10 degrees toward the viewer, with the far front foot half a stride forward and the far hind foot half a stride back (three legs show). He chose the half step over the full step the lead recommended (V): a quieter stance reads closer to Tibia's horse. The east base is rebuilt from this render before any hand finish.
- **The angle is right; the drawing on it is not yet (2026-12-11, on the east frame at lift C, turn T):** "i believe the angle is about right." The camera is settled: lift C, turn T. Do not reopen it.
- "the eyes are to low." The eye sits high on the head, as on Tibia's horse; check its height against 435 before sending.
- "the left front leg looks weird. it almost looks like its beside the horse instead of under it." The far foreleg must come out from under the chest (its top hidden by the body, its foot below the belly line), never start at the side of the chest or float in front of it.
- "the proportions of all the limbs look a little fat." Legs are slim against the body, as on 435; a stocky pony is stocky in the barrel, not in the legs.
- "there are a few pixels sticking out causing it look a little sloppy. really its just 3 that i can see. the front right leg, the back right leg, and the snout/mouth." No lone pixel or one-pixel bump breaks an outline; go round the whole outline at 12x before sending (the near fore, the near hind and the muzzle were the ones he saw).

## Depth and finish

- "tibias horse looks 'drawn' but it somehow has depth. the horse im seeing looks totally flat." A dark body with bright accents, clear tone steps, a light source; never one flat fill.
- "the tail is weak, arms are weak ... face is weak." No part is left as a placeholder shape because the body is good.
- "the mane isnt comeplete and makes the horses head look a little funny." Hair and manes run their whole length and frame the head.
- "ears are too skinny. compar them, tibias are a lot wider." Measure small features against the Tibia look instead of guessing.

## Legs and joins

- "the legs are choppy and broken. its not a complete leg all the way down." Every limb is one unbroken shape from body to foot, with one outline.
- "This is causing the front leg to look broken" (a notch of background where the chest meets the leg). No background shows through at a shoulder, hip or neck join, in any frame.
- "the very back leg is a little bit to thick." Limbs of a pair match in width unless nearer.
- "sometimes its bent in awkward angles and throws it off." Knees bend forward, hocks back, in every frame.

## Movement

- "everything moves on the horse in tibias image. the ears move, snout moves, head bobs as it walks, tail sways." A walk in which only the legs move is not finished. Run the motion check (`construct.py motion`): every part that moves in the Tibia look must move in ours.
- "3/4 strides look good" (class walks, 2026-12-06): every direction's walk is checked, not just the best one.

## Addons and outfits

- "the addons looks kinda dumb or silly. it should be a nice a style upgrade that people chase after or are excited about." Worn pieces that read as rank.
- "the hat addon for the ranger is to much headwear. it looks weird." / "the crown and head piece for the mystic look kinda weird." Nothing large stacked on top of a head that already wears something. A head piece replaces the head's outline (the Vanguard's helm: "Love it.") or stays close to it.
- He kept: the Ranger's cloak "and the gold trim", the Arcanist's cloak, the Mystic's cloak "and the owl". Cloaks and mantles with a clear trim work; one well-liked old piece can stay.

## Mounts

- "count all of the legs on the tibia horse for each direction, then count the legs on our horse and match it." (2026-12-11.) The number of legs that show is matched to the Tibia look in every direction and every frame, not only east. Lead's count of the standing frames by eye: Tibia 435 south 4, east 3, north 2, west 2; ours 3 in all four. Count with a tool, frame by frame, before sending. Counted with `construct.py legs` the same day: Tibia 435 standing shows south 3, east 3, north 2, west 2 (south is east turned about the diagonal, pixel for pixel, so it cannot show a fourth); run `python art/workbench/construct.py legs ours:<name> tibia:<id>` and look at its picture for every four-legged creature.

- "did you examine the picture that was sent at all? the test character is standing on in the horse, not riding it." (2026-12-11, the Fell Pony's first in-game pictures; the lead had seen it and sent them anyway.) A mount is not shown to Jay, in game or on a sheet, until one of OUR class outfits sits on it in a riding pose in all four directions: seat on the saddle, legs astride, the pony's head and neck in front of the rider and its rump behind. A known fault like this is fixed before the picture goes, never sent with a note.

- "our horse that we made looks rough in comparison ... it needs to be on par with something of this caliber" (premium custom mounts). Compare with his reference picture (`.local/artref/jay/`), not only with Tibia's base horse.

- "no they dont match. when sitting on the tibia [horse] is looks like hes sitting higher 'on' the horse. on ours we look like were sitting in it." (2026-12-13, the same rider on our pony beside Tibia's horses in the game.) The rider frames are shared by every mount, so the mount is what is fixed: its back under the rider must stand no higher over its foot line than a Tibia mount's, and its neck, head and rump must not rise round his body. `python art/workbench/stage.py seat` prints both ("back over the feet", "rises round him") beside a Tibia mount; run it for every mount, stand and walk, before the lead sees it.
- "the character looks much better on the horse. i agree the north and west views of the horse look rough. the neck looks bunched. on all drawing the back leg looks a little smaller than the front leg. on the south drawing the mane almost looks like the characters leg. and the on the east drawing the horse stops almost to abruptly. the characters leg is almost longer than the pony." (2026-12-13, on the ridden Fell Pony) The seat is accepted: keep it. A lowered head still needs a neck with length (withers to poll, a throat under it). Hind legs at least as long and as thick as the forelegs in every view. Nothing of the mount may lie along the rider so that it reads as his limb. A mount carries body behind the saddle: rump and tail, never ending at the rider's back.
- "i still have issue with the thickness of the neck. its different thickness's at different directions. and its neck is still pretty thick compared to the tibia horse. doesnt have to match it exactly but it just looks weird being so thick." (2026-12-14, the pony after the four notes.) A mount's neck is one thickness in every direction and tapers from the shoulder to a narrower throat; measure it beside the Tibia horses with `construct.py neck` (thickness as a share of body depth) before the lead sees it, and aim nearer Tibia's share than ours was.
- "no im not satisfied, the bottom of the jaw/neck now has a big bubble in it where the neck was slimmed but nothing else was moved to match the slim down." And: "why are we struggling so hard on this and spending SO many tokens and prompts?" (2026-12-14) → Never slim or fix a part with a patch stamped over the old shape: redraw the whole region (head, neck, chest front, mane) as one shape, so everything around the change moves with it. One standing frame only, old beside new, until Jay says yes; no walks, other views, riders, installs or new tools before that. Before sending: any bump, lobe, step or streak on the outline from muzzle to chest, top and bottom, means it is not done.
- "now it is a few pixel to skinny." (2026-12-14, the east neck redrawn as one shape) → The clean jaw and the one smooth underline stay; a neck is neither a wedge nor a stalk. When a change overshoots, show Jay the steps between side by side, labelled, so he picks once.
- "ok im done with this pipeline. weve done a million changes on this horse now and it still looks rough. instead i want you to try this. take three different tibia mounts and use the pre existing mount as a the base, then alter it from there. show me the original and then show me the new mount we created from it." Then, on recolours only: "thats not bad but that is literally just a re-color. i had meant for you to use the original mount as a base and construct something new, different, and unique from it." (2026-12-20) → The from-scratch pony pipeline is stopped. A mount is tried by building on a Tibia mount's frames: a new outline (horns, antlers, neck, tail, wool), a head redrawn by hand, new tack and colours, so it is plainly another animal at game size; never a recolour. One east standing frame, base beside ours, until Jay says yes. This work holds Tibia pixels and stays under `.local/`.
- "the deer is ok, the detailing on it is light and there are breaks in the drawing. specifically the front, it looks fat/bloated chest. the shading looks kinda funky as well. the sheep looks ok, its way to big and the back half of it is broken. i think for a goat/ram it should be smaller to match the real size of it. i like the steer the least. the horns are drawn wrong and theres some extra fluff coming off its tail. upon closer inspection outside of that its really not to bad. this seems to be a much better way and have gotten results much quicker." (2026-12-20, the first three mounts built on a base) → The method is approved. New parts are shaded with the same tone steps and light as the base beside them, and joined with no break in the outline; a chest is never wider than the animal's real one; an animal is its real size against a rider, not the size of its base; where a base part is cut away (a tail, a rump) the edge is redrawn, never left; horns are thick at the base and taper; no stray tufts.

## What he liked (keep doing)

- "yes!! that is it. we finally got the tibia face down." Faces built the way Tibia builds them (style book).
- "mane looks good. eyes look good." / "This is much much closer." / "the horse looks nice": hand-drawn finish over a correct underlay, by a Fable session.
- Marked-up close-ups from Jay (a circled notch) fix a thing in one round: when a note is vague, send him a large gridded picture to circle.
